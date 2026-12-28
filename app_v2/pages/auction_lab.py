"""Auction Lab - Design the 2029-30 Dutch Capacity Auction.

Interactive exploration lab for 2029-30 Y-1 auction mechanics:
- Scenario presets and custom design controls
- Live stepped Supply vs. Demand clearing curve with infra-marginal cost vs. margin shading and shortfall gap
- Live Scenario A vs. Scenario B comparison strip against Coordinated 1-yr Y-1 baseline
- Design-lever tornado chart ranking cost drivers in EUR M/yr
"""
from __future__ import annotations

import numpy as np
import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from app_v2 import data_bridge as db
from app_v2 import theme

# --------------------------------------------------------------------------- Presets & defaults
PRESETS: dict[str, dict[str, object]] = {
    "Coordinated Base": {
        "desc": "EU-coordinated 1-yr Y-1, pay-as-cleared, no explicit XB (EUR 514 M/yr)",
        "al_case": "coordinated",
        "al_regime": "1yr_non_bankable",
        "al_pricing": "pay_as_cleared",
        "al_shading": "cost",
        "al_mec": 0.0,
        "al_ipc": 30.0,
        "al_bid_rule": "default",
    },
    "Only-NL 1-yr Y-1 Cliff": {
        "desc": "Only-NL 1-yr Y-1 hits the EUR 1,481 M/yr cap and leaves 1.64 GW short",
        "al_case": "only NL",
        "al_regime": "1yr_non_bankable",
        "al_pricing": "pay_as_cleared",
        "al_shading": "cost",
        "al_mec": 0.0,
        "al_ipc": 30.0,
        "al_bid_rule": "default",
    },
    "Pay-as-Bid + Shading": {
        "desc": "Coordinated pay-as-bid with strategic shading toward expected clearing price",
        "al_case": "coordinated",
        "al_regime": "1yr_non_bankable",
        "al_pricing": "pay_as_bid",
        "al_shading": "shaded",
        "al_mec": 0.0,
        "al_ipc": 30.0,
        "al_bid_rule": "default",
    },
    "Cross-Border Relief": {
        "desc": "Only-NL with 2.5 GW explicit Y-1 cross-border entry removes the 1.64 GW gap",
        "al_case": "only NL",
        "al_regime": "1yr_non_bankable",
        "al_pricing": "pay_as_cleared",
        "al_shading": "cost",
        "al_mec": 2.5,
        "al_ipc": 30.0,
        "al_bid_rule": "default",
    },
}

DEFAULTS: dict[str, object] = {
    "al_case": "coordinated",
    "al_regime": "1yr_non_bankable",
    "al_pricing": "pay_as_cleared",
    "al_shading": "shaded",
    "al_mec": 0.0,
    "al_ipc": 30.0,
    "al_bid_rule": "default",
    "al_active_preset": "Coordinated Base",
}


def _init_state() -> None:
    for k, v in DEFAULTS.items():
        if k not in st.session_state:
            st.session_state[k] = v


def _apply_preset(preset_name: str) -> None:
    cfg = PRESETS[preset_name]
    for k, v in cfg.items():
        if k.startswith("al_"):
            st.session_state[k] = v
    st.session_state["al_active_preset"] = preset_name


def _resolve_bids_mode(pricing: str, shading: str) -> str:
    if pricing == "pay_as_cleared":
        return "clear"
    return "shaded" if shading == "shaded" else "cost"


def _build_clearing_figure(
    sc: dict[str, object],
    case: str,
    y1_regime: str,
    bids: str,
    mec_gw: float,
) -> go.Figure:
    """Build the interactive stepped Supply vs. Demand clearing curve."""
    curve: pd.DataFrame = sc["curve"]
    domestic_cap_gw = float(sc["domestic_cap_gw"])
    target_gw = float(sc["target_gw"])
    cleared_gw = float(sc["cleared_gw"])
    unserved_gw = float(sc["unserved_gw"])
    clearing_price = float(sc["clearing_price_keur"])
    avg_price = float(sc["avg_price_keur"])
    net_cone = float(sc["net_cone_keur"])
    global_cap = float(sc["global_cap_keur"])
    ipc = float(sc["ipc_keur"])

    # Clip domestic curve cleanly at domestic_cap_gw (truncating the straddling closing-gas block)
    clipped_rows: list[dict[str, float]] = []
    prev_cum = 0.0
    for _, r in curve.iterrows():
        gw_i = float(r["gw"])
        bid_i = float(r["bid"])
        if prev_cum >= domestic_cap_gw - 1e-9:
            break
        take_gw = min(gw_i, domestic_cap_gw - prev_cum)
        if take_gw > 1e-9:
            prev_cum += take_gw
            clipped_rows.append({"gw": take_gw, "bid": bid_i, "cum_gw": prev_cum})
    c_dom = pd.DataFrame(clipped_rows) if clipped_rows else curve.copy()

    # Build stepped supply stack (x = cumulative GW, y = bid in kEUR/MW/yr)
    x_steps = [0.0]
    y_steps = [float(c_dom["bid"].iat[0])]
    for _, r in c_dom.iterrows():
        x_steps.append(float(r["cum_gw"]))
        y_steps.append(float(r["bid"]))

    # Include cross-border Y-1 entry block at 14.01 kEUR/MW/yr if active in 1-yr regime
    eff_mec = float(mec_gw) if (y1_regime == "1yr_non_bankable" and float(mec_gw) > 0.0) else 0.0
    if eff_mec > 0.0:
        xb_bid = 14.01
        # Insert XB block into merit order by sorting all tranches
        tranches = [(float(r["gw"]), float(r["bid"])) for _, r in c_dom.iterrows()]
        tranches.append((eff_mec, xb_bid))
        tranches.sort(key=lambda t: t[1])
        x_steps = [0.0]
        y_steps = [tranches[0][1]]
        cum = 0.0
        for gw_i, bid_i in tranches:
            cum += gw_i
            x_steps.append(cum)
            y_steps.append(bid_i)

    max_supply_x = x_steps[-1]

    # Add multi-year new-build plateau at net CONE if multi-year backstop is enabled
    if y1_regime == "multiyear_backstop":
        extend_to = max(target_gw + 2.5, max_supply_x + 4.0)
        x_steps.append(extend_to)
        y_steps.append(net_cone)
    else:
        # In 1-yr non-bankable, vertical wall at max_supply_x up to global cap
        if target_gw > max_supply_x:
            x_steps.append(max_supply_x)
            y_steps.append(global_cap)

    xs = np.array(x_steps, dtype=float)
    ys = np.array(y_steps, dtype=float)

    # Create dense step coordinates up to cleared_gw for clean area shading
    def _step_poly(x_arr: np.ndarray, y_arr: np.ndarray, x_end: float) -> tuple[list[float], list[float]]:
        px: list[float] = []
        py: list[float] = []
        for i in range(len(x_arr) - 1):
            x0, x1 = float(x_arr[i]), float(x_arr[i + 1])
            yv = float(y_arr[i + 1])
            if x0 >= x_end:
                break
            seg_end = min(x1, x_end)
            if seg_end > x0:
                px.extend([x0, seg_end])
                py.extend([yv, yv])
        return px, py

    fig = go.Figure()
    px, py = _step_poly(xs, ys, cleared_gw)

    if len(px) >= 2:
        # Shaded infra-marginal bid cost under supply curve
        fig.add_trace(go.Scatter(
            x=px + [px[-1], px[0]],
            y=py + [0.0, 0.0],
            fill="toself",
            fillcolor="rgba(27, 138, 90, 0.22)",
            line=dict(width=0),
            name="Underlying plant bids",
            hoverinfo="skip",
        ))

        if bids == "clear":
            # Shaded clearing-price margin between supply curve and clearing price
            top_y = [max(clearing_price, yv) for yv in py]
            fig.add_trace(go.Scatter(
                x=px + px[::-1],
                y=top_y + py[::-1],
                fill="toself",
                fillcolor="rgba(0, 166, 214, 0.20)",
                line=dict(width=0),
                name="Clearing-price margin (transfer)",
                hoverinfo="skip",
            ))
        elif bids == "shaded":
            # Shaded bid-shading uplift between cost-based bids and average shaded price
            shade_top = [max(avg_price, yv) for yv in py]
            fig.add_trace(go.Scatter(
                x=px + px[::-1],
                y=shade_top + py[::-1],
                fill="toself",
                fillcolor="rgba(217, 130, 43, 0.22)",
                line=dict(width=0),
                name="Strategic bid-shading uplift",
                hoverinfo="skip",
            ))

    # Shortfall gap shading when 1-yr Y-1 hits cap
    if unserved_gw > 0.01:
        fig.add_shape(
            type="rect",
            x0=cleared_gw,
            x1=target_gw,
            y0=0.0,
            y1=global_cap,
            fillcolor="rgba(217, 78, 78, 0.22)",
            line=dict(color=theme.CORAL, width=1.5, dash="dot"),
        )
        fig.add_annotation(
            x=(cleared_gw + target_gw) / 2.0,
            y=global_cap * 0.80,
            ax=-92,
            ay=0,
            text=f"<b>{unserved_gw:.2f} GW shortfall</b><br>({theme.fmt_eur_m(float(sc['shortfall_value_meur']))}/yr)",
            showarrow=True,
            arrowhead=2,
            arrowcolor=theme.CORAL,
            font=dict(size=11, color="#991B1B"),
            bgcolor="rgba(255,255,255,0.94)",
            bordercolor=theme.CORAL,
            borderwidth=1,
            borderpad=4,
        )

    # Stepped supply curve line
    fig.add_trace(go.Scatter(
        x=xs,
        y=ys,
        mode="lines",
        name="Supply stack (derated bids)",
        line=dict(shape="vh", color=theme.NAVY, width=2.8),
        hovertemplate="Cumulative capacity: %{x:.2f} GW<br>Marginal bid: %{y:.1f} kEUR/MW/yr<extra></extra>",
    ))

    # Demand target vertical line
    fig.add_vline(
        x=target_gw,
        line=dict(color=theme.CORAL if unserved_gw > 0.01 else theme.NAVY, width=2.4, dash="dash"),
    )
    fig.add_annotation(
        x=target_gw,
        y=0.97,
        yref="paper",
        text=f"<b>Target: {target_gw:.2f} GW</b>",
        showarrow=False,
        xanchor="right" if target_gw > max_supply_x - 2.0 else "left",
        xshift=-6 if target_gw > max_supply_x - 2.0 else 6,
        font=dict(size=11, color=theme.CORAL if unserved_gw > 0.01 else theme.NAVY),
        bgcolor="rgba(255,255,255,0.92)",
        borderpad=3,
    )

    # Clearing price or average paid price horizontal line
    active_price_y = clearing_price if bids == "clear" else avg_price
    if bids == "clear":
        fig.add_hline(
            y=clearing_price,
            line=dict(color=theme.CYAN, width=2.2, dash="dot"),
        )
        fig.add_annotation(
            x=0.01,
            xref="paper",
            y=clearing_price,
            yshift=13,
            text=f"<b>Clearing price: {clearing_price:.1f} kEUR/MW/yr</b>",
            showarrow=False,
            xanchor="left",
            font=dict(size=11, color=theme.NAVY),
            bgcolor="rgba(255,255,255,0.90)",
            borderpad=2,
        )
    else:
        fig.add_hline(
            y=avg_price,
            line=dict(color=theme.AMBER, width=2.2, dash="dot"),
        )
        fig.add_annotation(
            x=0.01,
            xref="paper",
            y=avg_price,
            yshift=13,
            text=f"<b>Avg. pay-as-bid: {avg_price:.1f} kEUR/MW/yr</b>",
            showarrow=False,
            xanchor="left",
            font=dict(size=11, color="#92400E"),
            bgcolor="rgba(255,255,255,0.90)",
            borderpad=2,
        )

    # Reference lines for IPC (clear left side, shifted away from active price) and Net CONE
    fig.add_hline(
        y=ipc,
        line=dict(color=theme.SLATE, width=1.1, dash="longdash"),
        opacity=0.55,
    )
    ipc_yshift = -14 if abs(active_price_y - ipc) < 10.0 else 12
    fig.add_annotation(
        x=0.4,
        y=ipc,
        yshift=ipc_yshift,
        xanchor="left",
        text=f"IPC ref: {ipc:.0f} kEUR/MW",
        showarrow=False,
        font=dict(size=11, color=theme.SLATE),
        bgcolor="rgba(255,255,255,0.95)",
        borderpad=2,
    )

    if y1_regime == "multiyear_backstop" or unserved_gw > 0.01:
        fig.add_hline(
            y=net_cone,
            line=dict(color=theme.EMERALD, width=1.1, dash="longdash"),
            opacity=0.6,
        )
        cone_yshift = -13 if abs(active_price_y - net_cone) < 9.0 else 11
        fig.add_annotation(
            x=0.99,
            xref="paper",
            y=net_cone,
            yshift=cone_yshift,
            xanchor="right",
            text=f"Net CONE: {net_cone:.1f} kEUR/MW",
            showarrow=False,
            font=dict(size=11, color=theme.EMERALD),
            bgcolor="rgba(255,255,255,0.86)",
        )

    x_hi = max(target_gw, max_supply_x) + 1.8
    y_hi = max(float(ys.max()), clearing_price, global_cap if unserved_gw > 0.01 else net_cone) * 1.18
    case_label = "Coordinated (EU)" if case == "coordinated" else "Only NL"
    regime_label = "1-yr Y-1 (existing only)" if y1_regime == "1yr_non_bankable" else "15-yr multi-year backstop"
    rule_label = {
        "clear": "Pay-as-cleared",
        "cost": "Pay-as-bid (cost-based)",
        "shaded": "Pay-as-bid (shaded)",
    }[bids]

    theme.plotly_layout(
        fig,
        title="",
        height=460,
        legend=True,
        x_title="Derated firm capacity (GW)",
        y_title="Capacity price / bid<br>(kEUR/MW/yr)",
    )
    fig.update_layout(
        margin=dict(l=64, r=28, t=24, b=88),
        legend=dict(orientation="h", yanchor="top", y=-0.20, xanchor="left", x=0.0),
    )
    fig.update_xaxes(range=[0.0, x_hi], automargin=True)
    fig.update_yaxes(range=[0.0, y_hi], automargin=True)
    return fig


def _build_tornado_figure(
    grid: dict[str, object],
    case: str,
    ipc: float,
    bids: str,
    bid_rule: str,
    mec_gw: float,
) -> tuple[go.Figure, pd.DataFrame]:
    """Build horizontal tornado chart ranking design levers by annual cost impact (EUR M/yr)."""
    dd: pd.DataFrame = grid["dd_costs"]
    hm = db.headline_metrics()

    # Base subset at active case, IPC, bid_rule, 1-yr Y-1
    sub = dd[
        (dd["case"] == case)
        & np.isclose(dd["ipc"], ipc)
        & (dd["bid_rule"] == bid_rule)
        & (dd["y1_regime"] == "1yr_non_bankable")
    ]
    c_clear = float(sub[sub["bids"] == "clear"]["cost_mvz_high"].iloc[0])
    c_shaded = float(sub[sub["bids"] == "shaded"]["cost_mvz_high"].iloc[0])
    c_cost = float(sub[sub["bids"] == "cost"]["cost_mvz_high"].iloc[0])
    over_sel = float(sub[sub["bids"] == bids]["over_cost"].iloc[0])

    # Pull bankability, cross-border, RO, and regulatory levers from data_bridge tornado
    lt_df: pd.DataFrame = grid["levers_tornado"].copy()
    lt = lt_df.set_index("lever_id")
    bank_delta = float(lt.loc["y1_multiyear_backstop", "social_delta_meur"])
    xb_id = "nov18_explicit_y1_xb" if case == "coordinated" else "only_nl_xb_relief"
    xb_delta = float(lt.loc[xb_id, "social_delta_meur"])
    ro_delta = float(lt.loc["ro_endogenous_exempt", "social_delta_meur"])

    rows = [
        dict(
            lever="Pricing rule: Pay-as-bid (cost) vs Pay-as-cleared",
            delta_meur=c_cost - c_clear,
            category="Pricing & bidding",
            note=(
                f"Maximum pricing-rule swing in Coordinated is up to EUR {hm['pricing_swing_max_meur']:.0f} M/yr "
                "when bidders submit truthful costs."
            ),
        ),
        dict(
            lever="Bid shading: Cost-based to shaded pay-as-bid",
            delta_meur=c_shaded - c_cost,
            category="Pricing & bidding",
            note=(
                f"Strategic shading moves pay-as-bid cost by EUR {hm['shading_swing_low_meur']:.0f}-"
                f"{hm['shading_swing_high_meur']:.0f} M/yr in Coordinated, narrowing the gap to pay-as-cleared."
            ),
        ),
        dict(
            lever="Contract length: 15-yr multi-year backstop vs 1-yr Y-1",
            delta_meur=bank_delta,
            category="Contract bankability",
            note="Enables bankable new build at net CONE (60.2 kEUR/MW/yr) and removes the Only-NL 1.64 GW shortfall.",
        ),
        dict(
            lever=f"Cross-border Y-1 participation (MEC {mec_gw:g} GW)",
            delta_meur=xb_delta,
            category="Cross-border",
            note=(
                "Art. 26 target gross-up in Coordinated; direct shortfall relief in Only NL at MEC >= 2.5 GW."
            ),
        ),
        dict(
            lever="Demand sizing: Visible-routes floor vs MVZ high",
            delta_meur=-over_sel,
            category="Demand forecast",
            note="Sizing the Y-1 target to the visible-routes floor (9.4 TWh P50) instead of MVZ high.",
        ),
        dict(
            lever="Endogenous Reliability Option pass-through (IPC 30)",
            delta_meur=ro_delta,
            category="Reliability Option",
            note="Generators price expected RO payback into capacity bids when exempt from IPC.",
        ),
    ]

    reg_rows = lt_df[lt_df["category"] == "Regulatory & curve"].copy()
    reg_rows["abs_d"] = reg_rows["social_delta_meur"].abs()
    for _, rr in reg_rows.sort_values("abs_d", ascending=False).head(3).iterrows():
        rows.append(dict(
            lever=f"Regulatory: {rr['label']}",
            delta_meur=float(rr["social_delta_meur"]),
            category="Regulatory & curve",
            note=str(rr["note"]),
        ))

    tdf = pd.DataFrame(rows)
    tdf["abs_delta"] = tdf["delta_meur"].abs()
    tdf = tdf.sort_values("abs_delta", ascending=False).reset_index(drop=True)

    colors = [theme.EMERALD if v < -0.5 else (theme.CORAL if v > 0.5 else theme.SLATE) for v in tdf["delta_meur"]]
    labels_txt = [f"{v:+,.0f} M" for v in tdf["delta_meur"]]

    fig = go.Figure(go.Bar(
        y=tdf["lever"],
        x=tdf["delta_meur"],
        orientation="h",
        marker=dict(color=colors, opacity=0.88),
        text=labels_txt,
        textposition="outside",
        cliponaxis=False,
        customdata=np.column_stack([tdf["category"], tdf["note"]]),
        hovertemplate=(
            "<b>%{y}</b><br>"
            "Category: %{customdata[0]}<br>"
            "Annual social/auction cost impact: EUR %{x:+,.0f} M/yr<br>"
            "%{customdata[1]}<extra></extra>"
        ),
    ))
    fig.add_vline(x=0.0, line=dict(color=theme.NAVY, width=1.4))
    fig.update_yaxes(autorange="reversed")

    lo_x = min(0.0, float(tdf["delta_meur"].min()))
    hi_x = max(0.0, float(tdf["delta_meur"].max()))
    span = max(hi_x - lo_x, 120.0)
    case_label = "Coordinated (EU)" if case == "coordinated" else "Only NL"
    theme.plotly_layout(
        fig,
        title="",
        height=440,
        legend=False,
        x_title="Annual cost impact vs baseline (EUR M/yr)",
    )
    fig.update_layout(margin=dict(l=20, r=42, t=20, b=52))
    fig.update_xaxes(range=[lo_x - 0.36 * span, hi_x + 0.36 * span], automargin=True)
    fig.update_yaxes(automargin=True)
    return fig, tdf


def render() -> None:
    _init_state()
    tech = theme.is_technical()
    hm = db.headline_metrics()

    theme.hero_banner(
        kicker="Interactive Lab 1 - Auction Mechanics",
        title="Auction Lab: Design the 2029-30 Capacity Auction",
        subtitle=(
            "Test how scenario coordination, contract length, pricing rule, bid shading, and cross-border "
            "participation reshape the 2029-30 Dutch capacity clearing curve and annual system cost."
        ),
        badges=[
            f"Coordinated Base: {theme.fmt_eur_m(hm['coord_pac_meur'])}/yr",
            f"Only-NL 1-yr Cap: {theme.fmt_eur_m(hm['only_nl_1yr_pac_meur'])}/yr ({hm['only_nl_1yr_shortfall_gw']:.2f} GW short)",
            f"Pricing Swing: up to {theme.fmt_eur_m(hm['pricing_swing_max_meur'])}/yr",
        ],
    )

    # ------------------------------------------------------------------ Preset Scenario Buttons
    theme.section_header(
        "Step 1",
        "Pick a Preset or Customize Your Auction Design",
        "Start from one of four policy configurations, then fine-tune individual design levers below.",
    )

    p_cols = st.columns(4)
    for col, (pname, pcfg) in zip(p_cols, PRESETS.items()):
        with col:
            is_active = st.session_state.get("al_active_preset") == pname
            st.button(
                pname,
                key=f"al_btn_{pname}",
                on_click=_apply_preset,
                args=(pname,),
                type="primary" if is_active else "secondary",
                width="stretch",
                help=str(pcfg["desc"]),
            )

    # ------------------------------------------------------------------ Interactive Controls
    with st.container(border=True):
        c1, c2, c3, c4 = st.columns([1.2, 1.4, 1.4, 1.2])
        with c1:
            case = st.radio(
                "Adequacy scenario",
                options=["coordinated", "only NL"],
                format_func=lambda v: "Coordinated" if v == "coordinated" else "Only NL",
                key="al_case",
                horizontal=True,
                help="Coordinated = EU neighbors also add capacity; Only NL = only the Netherlands adds capacity.",
            )
        with c2:
            y1_regime = st.radio(
                "Contract length at Y-1",
                options=["1yr_non_bankable", "multiyear_backstop"],
                format_func=lambda v: "1-yr Y-1" if v == "1yr_non_bankable" else "15-yr backstop",
                key="al_regime",
                horizontal=True,
                help="1-yr Y-1 limits entry to existing units; 15-yr backstop enables bankable new build at net CONE.",
            )
        with c3:
            pricing = st.radio(
                "Pricing rule",
                options=["pay_as_cleared", "pay_as_bid"],
                format_func=lambda v: "Pay-as-cleared" if v == "pay_as_cleared" else "Pay-as-bid",
                key="al_pricing",
                horizontal=True,
            )
        with c4:
            if pricing == "pay_as_bid":
                shading = st.radio(
                    "Bid shading",
                    options=["cost", "shaded"],
                    format_func=lambda v: "Cost-based" if v == "cost" else "Shaded",
                    key="al_shading",
                    horizontal=True,
                    help="Cost-based = truthful fixed-cost bids; Shaded = strategic bidding toward expected clearing price.",
                )
            else:
                st.radio(
                    "Bid shading",
                    options=["cost", "shaded"],
                    format_func=lambda v: "Cost-based" if v == "cost" else "Shaded",
                    key="al_shading",
                    horizontal=True,
                    disabled=True,
                    help="Bid shading applies under Pay-as-bid; Pay-as-cleared pays every winner the uniform clearing price.",
                )
                shading = str(st.session_state["al_shading"])

        c5, c6, c7 = st.columns([2.2, 1.2, 1.4])
        with c5:
            mec_gw = float(st.select_slider(
                "Cross-border capacity (MEC, GW derated)",
                options=[0.0, 1.5, 2.5, 3.7],
                key="al_mec",
                format_func=lambda v: (
                    "0.0 GW (none)"
                    if v == 0.0
                    else (f"{v:.1f} GW (closes Only-NL gap)" if v == 2.5 else f"{v:.1f} GW")
                ),
                help=(
                    "Exact precomputed Y-1 cross-border grid points from dd_cross_border.csv (applies in 1-yr Y-1). "
                    "TenneT's Nov 18 indicative MEC is 2.22 GW; 2.5 GW is the nearest modelled grid point and "
                    "closes the Only-NL 1.64 GW shortfall."
                ),
            ))
        with c6:
            ipc = float(st.segmented_control(
                "Existing-unit IPC cap (kEUR/MW)",
                options=[30.0, 25.0],
                key="al_ipc",
                format_func=lambda v: f"{v:.0f}",
            ) or 30.0)
        with c7:
            bid_rule = str(st.segmented_control(
                "Cost-bid calibration",
                options=["default", "Belgian-calibrated"],
                key="al_bid_rule",
                format_func=lambda v: "Default" if v == "default" else "Belgian-cal.",
            ) or "default")

    if y1_regime == "multiyear_backstop" and mec_gw > 0.0:
        st.caption(
            "Note: Cross-border Y-1 entry (`dd_cross_border.csv`) is modelled for the 1-yr Y-1 regime. "
            "Under the 15-yr multi-year backstop, new domestic capacity already clears at net CONE (60.2 kEUR/MW/yr) with 0.00 GW shortfall."
        )

    bids = _resolve_bids_mode(pricing, shading)
    sc = db.supply_curve_data(
        case=case,
        y1_regime=y1_regime,
        bids=bids,
        ipc=ipc,
        bid_rule=bid_rule,
        mec_gw=mec_gw,
    )
    grid = db.auction_grid_data(
        case=case,
        ipc=ipc,
        y1_regime=y1_regime,
        bid_rule=bid_rule,
        bids=bids,
        mec_gw=mec_gw if mec_gw > 0.0 else 2.5,
    )
    base_row = grid["baseline_row"]

    # ------------------------------------------------------------------ Scenario A vs Scenario B Comparison
    theme.section_header(
        "Step 2",
        "Scenario A (Your Design) vs. Scenario B (Coordinated 1-yr Y-1 Baseline)",
        (
            "Live side-by-side comparison against the Coordinated 1-yr Y-1 Pay-as-Cleared reference "
            "(EUR 514 M/yr; 343 to 686 M/yr across closing-gas income, 0.00 GW shortfall). "
            "MVZ high volume is a modelling assumption (Minister decides on ACM's proposal)."
        ),
    )

    cur_auc = float(sc["auction_cost_meur"])
    cur_soc = float(sc["total_social_cost_meur"])
    cur_unserved = float(sc["unserved_gw"])
    cur_price = float(sc["clearing_price_keur"]) if bids == "clear" else float(sc["avg_price_keur"])

    base_auc = float(base_row["cost_mvz_high"])
    base_soc = float(base_row["total_social_cost_mvz_high"])
    base_unserved = float(base_row["unserved_gw_mvz_high"])

    d_auc = cur_auc - base_auc
    d_soc = cur_soc - base_soc
    d_unserved = cur_unserved - base_unserved

    k1, k2, k3, k4 = st.columns(4)
    with k1:
        theme.kpi_card(
            "Annual Auction Cost (Scenario A)",
            f"{theme.fmt_eur_m(cur_auc)}/yr",
            f"Delta vs Baseline ({theme.fmt_eur_m(base_auc)}): {theme.fmt_eur_m(d_auc, signed=True)}/yr",
            accent="coral" if d_auc > 100 else ("emerald" if d_auc < -20 else "navy"),
        )
    with k2:
        theme.kpi_card(
            "Total Social Cost (incl. shortfall)",
            f"{theme.fmt_eur_m(cur_soc)}/yr",
            f"Delta vs Baseline ({theme.fmt_eur_m(base_soc)}): {theme.fmt_eur_m(d_soc, signed=True)}/yr",
            accent="coral" if cur_unserved > 0.01 else ("emerald" if d_soc < -20 else "cyan"),
        )
    with k3:
        theme.kpi_card(
            "Capacity Shortfall (Unserved)",
            theme.fmt_gw(cur_unserved),
            (
                f"Delta vs Baseline ({base_unserved:.2f} GW): +{d_unserved:.2f} GW "
                f"({theme.fmt_eur_m(float(sc['shortfall_value_meur']))}/yr at 4 h x VoLL)"
                if cur_unserved > 0.01
                else f"Meets full {float(sc['target_gw']):.2f} GW target (0.00 GW gap)"
            ),
            accent="coral" if cur_unserved > 0.01 else "emerald",
        )
    with k4:
        price_lbl = "Uniform Clearing Price" if bids == "clear" else "Average Pay-as-Bid Price"
        theme.kpi_card(
            price_lbl,
            f"EUR {cur_price:.1f} k/MW/yr",
            f"Cleared {float(sc['cleared_gw']):.2f} GW of {float(sc['target_gw']):.2f} GW target",
            accent="amber" if bids != "clear" else "navy",
        )

    # ------------------------------------------------------------------ HERO VISUAL: Clearing Curve
    theme.section_header(
        "Step 3",
        "Supply vs. Demand Auction Clearing Curve",
        "Follow the stepped supply stack from left to right until it meets the vertical demand target line.",
    )

    case_lbl = "Coordinated (EU)" if case == "coordinated" else "Only NL"
    reg_lbl = "1-yr Y-1 (existing only)" if y1_regime == "1yr_non_bankable" else "15-yr multi-year backstop"
    rule_lbl = {"clear": "Pay-as-cleared", "cost": "Pay-as-bid (cost-based)", "shaded": "Pay-as-bid (shaded)"}[bids]
    theme.chart_header(
        f"2029-30 Auction Clearing Curve: {case_lbl} | {reg_lbl}",
        f"Active pricing mode: {rule_lbl}. Shaded areas separate underlying plant bids from clearing-price margin or shading.",
    )
    fig_clear = _build_clearing_figure(sc, case, y1_regime, bids, mec_gw)
    st.plotly_chart(fig_clear, width="stretch", config=theme.PLOTLY_CONFIG)

    if cur_unserved > 0.01:
        theme.insight_box(
            "Why 1-yr Y-1 hits the EUR 1,481 M/yr price cap in Only NL",
            (
                "One year ahead is too short to finance and build new power plants. When Only-NL demand exceeds the "
                "16.40 GW existing domestic fleet by 1.64 GW, a pay-as-cleared auction hits the global price cap "
                "(90.3 kEUR/MW/yr -> EUR 1,481 M/yr) while still leaving 1.64 GW unserved (EUR 452 M/yr shortfall value). "
                "Switching to a 15-yr multi-year backstop (EUR 1,086 M/yr at net CONE) or adding 2.5 GW of cross-border "
                "Y-1 capacity removes the shortfall."
            ),
            tone="alert",
        )
    elif not tech:
        c_an1, c_an2 = st.columns(2)
        with c_an1:
            theme.analogy_box(
                "Plain English: Pay-as-Cleared vs. Pay-as-Bid",
                (
                    "In a pay-as-cleared auction, every winning power plant receives the same price set by the last "
                    "plant needed to meet the target. In pay-as-bid, each plant receives only what it asked for. "
                    "If plants bid their true fixed costs, pay-as-bid saves up to EUR 290 M/yr in the coordinated case."
                ),
            )
        with c_an2:
            theme.analogy_box(
                "Plain English: What is Bid Shading?",
                (
                    "Under pay-as-bid, low-cost plants have an incentive to guess the final clearing price and bid "
                    "higher ('bid shading') so they do not leave money on the table. Strategic shading moves "
                    "coordinated pay-as-bid cost by EUR 134-222 M/yr, shrinking the gap to pay-as-cleared to EUR 64-69 M/yr."
                ),
            )
            st.caption(
                "Outside check: in Belgium's pay-as-bid capacity auctions, average selected bids of existing units "
                "ranged from about 14 to 26 kEUR/MW/yr (Elia, 2025-2026), against 15 to 30 kEUR/MW/yr in our coordinated range."
            )
    else:
        theme.insight_box(
            "Technical Clearing Notes (DY 2029-30): EVA Income, ACER Dutch CONE, SDAC Cap & 1.3 GW Gas Sensitivity",
            (
                f"Modeled with symmetric 30% mothballing, IPC = {ipc:.0f} kEUR/MW/yr (with proven-cost exemption), "
                f"ERAA net CONE = {hm['net_cone_keur_mw_yr']:.1f} kEUR/MW/yr, global cap = {hm['global_cap_keur_mw_yr']:.1f} kEUR/MW/yr, "
                f"SDAC price cap = 4,000 EUR/MWh (ENTSO-E 13 Sept 2022; 6,500 EUR/MWh MVZ p. 85 sensitivity in dd_payback.csv), "
                f"and VoLL = {hm['voll_keur_mwh']:.1f} kEUR/MWh (4 h LOLE standard -> EUR 275.6 M per GW unserved). "
                f"Active bid rule: {bid_rule}. MVZ high volume is our modelling assumption (Minister decides on ACM's proposal; "
                f"MVZ p. 62 notes Only-NL is 'very likely an overestimate'). "
                f"Under TenneT's 1.3 GW closing-gas sensitivity (MVZ p. 80), Only-NL shortfall rises to 2.6-2.9 GW (2.88 GW at 30% mothballing). "
                f"Coordinated pay-as-cleared spans EUR 514 M (343 to 686 M/yr) over closing-gas income; jointly varying TenneT's MVZ 2026 "
                f"EVA - Detailed gas income (50% low to 70-100% central) and fixed costs (39.7/53.4/67.1 kEUR/MW) with closing-gas income "
                f"(0-50%) shifts both cost-based and cleared bounds (eva_gas_income_sensitivity.csv). Using consistent ACER NL Gas OCGT "
                f"parameters (CAPEX 956.41 EUR/kW, FOM 31.39, WACC 3.53% real, 30 yr -> net CONE 77.4 kEUR/MW/yr) raises Only-NL "
                f"pay-as-cleared to EUR 1,396 M/yr (multi-year) and EUR 1,904 M/yr (1-yr cap) while leaving Coordinated unchanged."
            ),
            tone="info",
        )

    # ------------------------------------------------------------------ Design-Lever Tornado Chart
    theme.section_header(
        "Step 4",
        "Design-Lever Tornado: Which Choice Moves Cost Most?",
        "Ranked annual cost impact (EUR M/yr) across pricing rule, bid shading, contract bankability, cross-border entry, and regulatory levers.",
    )

    theme.chart_header(
        f"Design-Lever Tornado: Ranked 2029-30 Cost Drivers ({case_lbl})",
        "Green bars lower annual social/auction cost; coral bars raise cost or shortfall risk.",
    )
    fig_tornado, tornado_df = _build_tornado_figure(
        grid=grid,
        case=case,
        ipc=ipc,
        bids=bids,
        bid_rule=bid_rule,
        mec_gw=mec_gw if mec_gw > 0.0 else 2.5,
    )
    st.plotly_chart(fig_tornado, width="stretch", config=theme.PLOTLY_CONFIG)

    if tech:
        with st.expander("Technical deep-dive: underlying 2029-30 Y-1 auction & lever tables", expanded=False):
            st.markdown("**Design-lever impact table (EUR M/yr)**")
            st.dataframe(
                tornado_df[["category", "lever", "delta_meur", "note"]].rename(
                    columns={
                        "category": "Category",
                        "lever": "Design lever",
                        "delta_meur": "Impact (EUR M/yr)",
                        "note": "Model note",
                    }
                ),
                hide_index=True,
                width="stretch",
                column_config={"Impact (EUR M/yr)": st.column_config.NumberColumn(format="%+.0f")},
            )

            st.markdown("**2029-30 Y-1 cost grid (`results/dd_costs.csv`, 30% mothballing)**")
            dd_disp = grid["dd_costs"][
                [
                    "y1_regime",
                    "case",
                    "ipc",
                    "bid_rule",
                    "bids",
                    "cost_mvz_high",
                    "unserved_gw_mvz_high",
                    "total_social_cost_mvz_high",
                    "over_cost",
                ]
            ].rename(
                columns={
                    "y1_regime": "Regime",
                    "case": "Case",
                    "ipc": "IPC (kEUR/MW)",
                    "bid_rule": "Bid rule",
                    "bids": "Bidding mode",
                    "cost_mvz_high": "Auction cost (EUR M/yr)",
                    "unserved_gw_mvz_high": "Unserved (GW)",
                    "total_social_cost_mvz_high": "Social cost (EUR M/yr)",
                    "over_cost": "Sizing saving (EUR M/yr)",
                }
            )
            st.dataframe(
                dd_disp,
                hide_index=True,
                width="stretch",
                column_config={
                    "IPC (kEUR/MW)": st.column_config.NumberColumn(format="%.0f"),
                    "Auction cost (EUR M/yr)": st.column_config.NumberColumn(format="%.0f"),
                    "Unserved (GW)": st.column_config.NumberColumn(format="%.2f"),
                    "Social cost (EUR M/yr)": st.column_config.NumberColumn(format="%.0f"),
                    "Sizing saving (EUR M/yr)": st.column_config.NumberColumn(format="%.0f"),
                },
            )

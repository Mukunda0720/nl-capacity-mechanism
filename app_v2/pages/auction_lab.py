"""Auction Lab - Design the 2029-30 Dutch Capacity Auction.

Interactive exploration lab for 2029-30 Y-1 auction mechanics:
- Scenario presets and custom design controls
- Live stepped Supply vs. Demand clearing curve with infra-marginal cost vs. margin shading and shortfall gap
- Live comparison strip against the coordinated pay-as-cleared reference
- Design-lever chart (one measure, one change at a time) and a separate stress-test chart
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
        "desc": "Neighbours also add capacity. Pay-as-cleared, 1-year contracts, no cross-border entry (EUR 514 M/yr)",
        "al_case": "coordinated",
        "al_regime": "1yr_non_bankable",
        "al_pricing": "pay_as_cleared",
        "al_shading": "cost",
        "al_mec": 0.0,
        "al_ipc": 30.0,
        "al_bid_rule": "default",
    },
    "Only-NL 1-yr Y-1 Cliff": {
        "desc": "Only the Netherlands adds capacity: 1.64 GW short, and EUR 1,481 M/yr with the price at its cap",
        "al_case": "only NL",
        "al_regime": "1yr_non_bankable",
        "al_pricing": "pay_as_cleared",
        "al_shading": "cost",
        "al_mec": 0.0,
        "al_ipc": 30.0,
        "al_bid_rule": "default",
    },
    "Pay-as-Bid + Shading": {
        "desc": "The published design direction (pay-as-bid), with plants bidding up toward the expected clearing price",
        "al_case": "coordinated",
        "al_regime": "1yr_non_bankable",
        "al_pricing": "pay_as_bid",
        "al_shading": "shaded",
        "al_mec": 0.0,
        "al_ipc": 30.0,
        "al_bid_rule": "default",
    },
    "Cross-Border Relief": {
        "desc": "Only NL with 2.5 GW of foreign capacity. Closes the 1.64 GW gap only if it comes on top of the imports already in TenneT's run",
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
    "al_pricing": "pay_as_bid",
    "al_shading": "shaded",
    "al_mec": 0.0,
    "al_ipc": 30.0,
    "al_bid_rule": "default",
    "al_active_preset": "Pay-as-Bid + Shading",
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
    """Stepped supply stack against the volume bought, with what each plant is paid shaded above its bid."""
    curve: pd.DataFrame = sc["curve"]
    target_gw = float(sc["target_gw"])
    cleared_gw = float(sc["cleared_gw"])
    unserved_gw = float(sc["unserved_gw"])
    new_gw = float(sc["new_build_gw"])
    clearing_price = float(sc["clearing_price_keur"])
    avg_price = float(sc["avg_price_keur"])
    net_cone = float(sc["net_cone_keur"])
    global_cap = float(sc["global_cap_keur"])
    ipc = float(sc["ipc_keur"])
    supply_gw = float(curve["cum_gw"].iat[-1])

    # Block edges: (from GW, to GW, bid, price paid, label)
    segs = [
        (float(r.cum_gw - r.gw), float(r.cum_gw), float(r.bid), float(r.shaded_bid), str(r.label))
        for r in curve.itertuples()
    ]
    if y1_regime == "multiyear_backstop":
        # New build is offered at net CONE beyond the existing stack; show a little more than is needed
        segs.append((supply_gw, max(target_gw, supply_gw) + 1.0, net_cone, net_cone, "New gas turbine (OCGT)"))

    fig = go.Figure()
    base_x: list[float] = []
    base_y: list[float] = []
    paid_y: list[float] = []
    for x0, x1, bid, shaded, _ in segs:
        x1 = min(x1, cleared_gw)
        if x1 <= x0:
            break
        paid = clearing_price if bids == "clear" else (shaded if bids == "shaded" else bid)
        base_x += [x0, x1]
        base_y += [bid, bid]
        paid_y += [max(paid, bid), max(paid, bid)]

    fig.add_trace(go.Scatter(
        x=base_x + base_x[::-1],
        y=base_y + [0.0] * len(base_y),
        fill="toself",
        fillcolor="rgba(27, 138, 90, 0.22)",
        line=dict(width=0),
        mode="lines",
        name="Plants' own cost-based bids",
        hoverinfo="skip",
    ))
    if bids in ("clear", "shaded"):
        fig.add_trace(go.Scatter(
            x=base_x + base_x[::-1],
            y=paid_y + base_y[::-1],
            fill="toself",
            fillcolor="rgba(0, 166, 214, 0.20)" if bids == "clear" else "rgba(217, 130, 43, 0.24)",
            line=dict(width=0),
            mode="lines",
            name="Paid above cost: uniform price" if bids == "clear" else "Paid above cost: bid shading",
            hoverinfo="skip",
        ))

    if unserved_gw > 0.01:
        fig.add_shape(
            type="rect",
            x0=cleared_gw, x1=target_gw, y0=0.0, y1=global_cap,
            fillcolor="rgba(217, 78, 78, 0.22)",
            line=dict(color=theme.CORAL, width=1.5, dash="dot"),
        )
        fig.add_annotation(
            x=(cleared_gw + target_gw) / 2.0,
            y=global_cap * 0.80,
            ax=-110,
            ay=0,
            text=f"<b>{unserved_gw:.2f} GW short</b><br>(valued at {theme.fmt_eur_m(float(sc['shortfall_value_meur']))}/yr)",
            showarrow=True,
            arrowhead=2,
            arrowcolor=theme.CORAL,
            font=dict(size=11, color="#991B1B"),
            bgcolor="rgba(255,255,255,0.94)",
            bordercolor=theme.CORAL,
            borderwidth=1,
            borderpad=4,
        )

    line_x: list[float] = []
    line_y: list[float] = []
    line_lab: list[str] = []
    for x0, x1, bid, _, label in segs:
        line_x += [x0, x1]
        line_y += [bid, bid]
        line_lab += [label, label]
    fig.add_trace(go.Scatter(
        x=line_x,
        y=line_y,
        mode="lines",
        name="Supply stack (derated bids)",
        line=dict(color=theme.NAVY, width=2.8),
        customdata=line_lab,
        hovertemplate="<b>%{customdata}</b><br>Up to %{x:.2f} GW<br>Cost-based bid: %{y:.1f} kEUR/MW/yr<extra></extra>",
    ))

    target_col = theme.CORAL if unserved_gw > 0.01 else theme.NAVY
    fig.add_vline(x=target_gw, line=dict(color=target_col, width=2.4, dash="dash"))
    fig.add_annotation(
        x=target_gw, y=0.97, yref="paper",
        text=f"<b>Volume bought: {target_gw:.2f} GW</b>",
        showarrow=False, xanchor="right", xshift=-6,
        font=dict(size=11, color=target_col),
        bgcolor="rgba(255,255,255,0.92)", borderpad=3,
    )

    price_y = clearing_price if bids == "clear" else avg_price
    fig.add_hline(y=price_y, line=dict(color=theme.CYAN if bids == "clear" else theme.AMBER, width=2.2, dash="dot"))
    fig.add_annotation(
        x=0.01, xref="paper", y=price_y, yshift=13, xanchor="left", showarrow=False,
        text=(
            f"<b>Clearing price: {price_y:.1f} kEUR/MW/yr</b>"
            if bids == "clear"
            else f"<b>Average price paid: {price_y:.1f} kEUR/MW/yr</b>"
        ),
        font=dict(size=11, color=theme.NAVY if bids == "clear" else "#92400E"),
        bgcolor="rgba(255,255,255,0.90)", borderpad=2,
    )
    fig.add_hline(y=ipc, line=dict(color=theme.SLATE, width=1.1, dash="longdash"), opacity=0.55)
    fig.add_annotation(
        x=0.42, xref="paper", y=ipc, yshift=-12 if price_y > ipc - 0.5 else 12, xanchor="left", showarrow=False,
        text=f"IPC, cap for existing plants: {ipc:.0f}",
        font=dict(size=11, color=theme.SLATE),
        bgcolor="rgba(255,255,255,0.95)", borderpad=2,
    )
    if new_gw > 0.01 or unserved_gw > 0.01:
        fig.add_hline(y=net_cone, line=dict(color=theme.EMERALD, width=1.1, dash="longdash"), opacity=0.6)
        fig.add_annotation(
            x=0.42, xref="paper", y=net_cone, yshift=-13, xanchor="left", showarrow=False,
            text=f"Net CONE, cost of a new plant: {net_cone:.1f}",
            font=dict(size=11, color=theme.EMERALD),
            bgcolor="rgba(255,255,255,0.86)",
        )

    x_hi = max(target_gw, max(s[1] for s in segs)) + 0.8
    y_hi = max([max(line_y), price_y] + ([global_cap] if unserved_gw > 0.01 else [])) * 1.22
    theme.plotly_layout(
        fig,
        title="",
        height=460,
        legend=True,
        x_title="Firm capacity after derating (GW)",
        y_title="Bid or price<br>(kEUR/MW/yr)",
    )
    fig.update_layout(
        margin=dict(l=64, r=28, t=24, b=88),
        legend=dict(orientation="h", yanchor="top", y=-0.20, xanchor="left", x=0.0),
    )
    fig.update_xaxes(range=[0.0, x_hi], automargin=True)
    fig.update_yaxes(range=[0.0, y_hi], automargin=True)
    return fig


def _build_delta_figure(d: pd.DataFrame, height: int) -> go.Figure:
    """Horizontal bars: change in total cost against the selected design, EUR M/yr."""
    colors = [theme.EMERALD if v < -0.5 else (theme.CORAL if v > 0.5 else theme.SLATE) for v in d["delta_meur"]]
    fig = go.Figure(go.Bar(
        y=[lab.replace(": ", ":<br>", 1) for lab in d["lever"]],
        x=d["delta_meur"],
        orientation="h",
        marker=dict(color=colors, opacity=0.88),
        text=[f"{v:+,.0f} M" if abs(v) >= 0.5 else "no change" for v in d["delta_meur"]],
        textposition="outside",
        cliponaxis=False,
        customdata=np.column_stack([d["auction_delta_meur"], d["shortfall_gw"], d["note"]]),
        hovertemplate=(
            "<b>%{y}</b><br>"
            "Total cost: EUR %{x:+,.0f} M/yr<br>"
            "of which auction cost: EUR %{customdata[0]:+,.0f} M/yr<br>"
            "Capacity still missing: %{customdata[1]:.2f} GW<br>"
            "%{customdata[2]}<extra></extra>"
        ),
    ))
    fig.add_vline(x=0.0, line=dict(color=theme.NAVY, width=1.4))
    lo_x, hi_x = min(0.0, float(d["delta_meur"].min())), max(0.0, float(d["delta_meur"].max()))
    span = max(hi_x - lo_x, 120.0)
    theme.plotly_layout(
        fig, title="", height=height, legend=False, x_title="Change in total cost against your design (EUR M/yr)"
    )
    fig.update_layout(margin=dict(l=20, r=42, t=20, b=52))
    fig.update_xaxes(range=[lo_x - 0.22 * span, hi_x + 0.22 * span], automargin=True)
    fig.update_yaxes(autorange="reversed", automargin=True)
    return fig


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
            f"Coordinated: {theme.fmt_eur_m(hm['coord_pab_low_meur'])} to {hm['coord_pab_high_meur']:.0f} M pay-as-bid, {hm['coord_pac_meur']:.0f} M pay-as-cleared",
            f"Only NL, 1-year: {theme.fmt_eur_m(hm['only_nl_1yr_pac_meur'])}/yr and {hm['only_nl_1yr_shortfall_gw']:.2f} GW short",
            f"Pricing rule: up to {theme.fmt_eur_m(hm['pricing_swing_max_meur'])}/yr",
        ],
    )

    # ------------------------------------------------------------------ Preset Scenario Buttons
    theme.section_header(
        "Step 1",
        "Pick a Preset or Customize Your Auction Design",
        "Start from one of four designs, then change the settings below. The page opens on the published design direction "
        "(pay-as-bid), with plants shading their bids.",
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
                help="Coordinated: neighbouring countries also add capacity (about 12.8 GW in TenneT's run). Only NL: only the Netherlands does, which TenneT calls very likely an overestimate of the need (MVZ 2026, p. 62).",
            )
        with c2:
            y1_regime = st.radio(
                "Contract length at Y-1",
                options=["1yr_non_bankable", "multiyear_backstop"],
                format_func=lambda v: "1-yr Y-1" if v == "1yr_non_bankable" else "Long contracts",
                key="al_regime",
                horizontal=True,
                help="Our assumption: with 1-year contracts one year ahead no new plant is built. With long contracts new plants enter at net CONE (60.2 kEUR/MW/yr, a gas turbine). TenneT's sounding board material caps contracts at 8 years for fossil and 15 years for new non-fossil plants, so a real gas turbine could need a higher price.",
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
                disabled=y1_regime == "multiyear_backstop",
                format_func=lambda v: (
                    "0.0 GW (none)"
                    if v == 0.0
                    else f"{v:.1f} GW"
                ),
                help=(
                    "Foreign capacity allowed into the auction, after derating. Modelled for 1-year contracts only. TenneT's "
                    "indicative figure of 18 November is 2.22 GW; 2.5 GW is the nearest level we ran."
                ),
            ))
        with c6:
            ipc = float(st.segmented_control(
                "Price cap, existing plants (IPC)",
                options=[30.0, 25.0],
                key="al_ipc",
                format_func=lambda v: f"{v:.0f}",
                help="kEUR/MW/yr. Our working values: no Dutch level has been published.",
            ) or 30.0)
        with c7:
            bid_rule = str(st.segmented_control(
                "Bid assumption",
                options=["default", "Belgian-calibrated"],
                key="al_bid_rule",
                format_func=lambda v: "Default" if v == "default" else "Belgian-cal.",
            ) or "default")

    if y1_regime == "multiyear_backstop":
        mec_gw = 0.0
        st.caption(
            "Cross-border entry is only modelled for 1-year contracts, so that slider is switched off. "
            "With long contracts, new plants fill the gap at net CONE."
        )

    bids = _resolve_bids_mode(pricing, shading)
    sc = db.supply_curve_data(case=case, y1_regime=y1_regime, bids=bids, ipc=ipc, bid_rule=bid_rule, mec_gw=mec_gw)
    grid = db.auction_grid_data()
    base_row = grid["baseline_row"]

    # ------------------------------------------------------------------ Scenario A vs Scenario B Comparison
    theme.section_header(
        "Step 2",
        "Your Design vs. the Coordinated Pay-as-Cleared Reference",
        (
            "The reference costs EUR 514 M/yr (343 to 686 across closing-gas income) with no shortfall. It is a yardstick, "
            "not the proposed design: the published direction is pay-as-bid. All costs assume the volume of MVZ high. That "
            "is our assumption; the Minister decides, on ACM's proposal."
        ),
    )

    cur_auc = float(sc["auction_cost_meur"])
    cur_soc = float(sc["total_social_cost_meur"])
    cur_unserved = float(sc["unserved_gw"])
    cur_price = float(sc["clearing_price_keur"]) if bids == "clear" else float(sc["avg_price_keur"])

    base_auc = float(base_row["cost_mvz_high"])
    base_soc = float(base_row["total_social_cost_mvz_high"])

    d_auc = cur_auc - base_auc
    d_soc = cur_soc - base_soc

    k1, k2, k3, k4 = st.columns(4)
    with k1:
        theme.kpi_card(
            "Auction Cost, Your Design",
            f"{theme.fmt_eur_m(cur_auc)}/yr",
            f"Against the reference ({theme.fmt_eur_m(base_auc)}): {theme.fmt_eur_m(d_auc, signed=True)}/yr",
            accent="coral" if d_auc > 100 else ("emerald" if d_auc < -20 else "navy"),
        )
    with k2:
        theme.kpi_card(
            "Total Cost Incl. Missing Capacity",
            f"{theme.fmt_eur_m(cur_soc)}/yr",
            f"Against the reference ({theme.fmt_eur_m(base_soc)}): {theme.fmt_eur_m(d_soc, signed=True)}/yr",
            accent="coral" if cur_unserved > 0.01 else ("emerald" if d_soc < -20 else "cyan"),
        )
    with k3:
        theme.kpi_card(
            "Capacity Shortfall",
            theme.fmt_gw(cur_unserved),
            (
                f"Valued at {theme.fmt_eur_m(float(sc['shortfall_value_meur']))}/yr: 4 hours a year at the Dutch value of "
                f"lost load (68.9 kEUR/MWh). A low estimate: hours rise above 4 when capacity is missing"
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
            (
                f"Cleared {float(sc['cleared_gw']):.2f} GW of {float(sc['target_gw']):.2f} GW target"
                + (". Above the IPC on average because closing gas is exempt from it" if bids != "clear" and cur_price > ipc else "")
            ),
            accent="amber" if bids != "clear" else "navy",
        )

    # ------------------------------------------------------------------ HERO VISUAL: Clearing Curve
    theme.section_header(
        "Step 3",
        "Supply vs. Demand Auction Clearing Curve",
        "Plants are lined up from cheapest to most expensive bid. The dashed line is the volume bought.",
    )

    case_lbl = "Coordinated (EU)" if case == "coordinated" else "Only NL"
    reg_lbl = "1-year contracts, existing plants only" if y1_regime == "1yr_non_bankable" else "long contracts, new plants allowed"
    rule_lbl = {"clear": "Pay-as-cleared", "cost": "Pay-as-bid (cost-based)", "shaded": "Pay-as-bid (shaded)"}[bids]
    theme.chart_header(
        f"2029-30 Auction Clearing Curve: {case_lbl} | {reg_lbl}",
        f"{rule_lbl}. Green is what plants need; the second colour is what they are paid on top.",
    )
    fig_clear = _build_clearing_figure(sc, case, y1_regime, bids, mec_gw)
    st.plotly_chart(fig_clear, width="stretch", config=theme.PLOTLY_CONFIG)

    if cur_unserved > 0.01:
        cap_txt = (
            f"Under pay-as-cleared every plant then gets the global price cap ({hm['global_cap_keur_mw_yr']:.1f} kEUR/MW/yr), "
            f"so the auction costs {theme.fmt_eur_m(cur_auc)}/yr and is still {cur_unserved:.2f} GW short."
            if bids == "clear"
            else f"Under pay-as-bid plants are paid their own bids, so the auction costs {theme.fmt_eur_m(cur_auc)}/yr, but it is "
            f"just as short: {cur_unserved:.2f} GW."
        )
        theme.insight_box(
            f"Why this design is {cur_unserved:.2f} GW short",
            f"We assume no new plant is built on a 1-year contract bought one year ahead. The volume needed is then "
            f"{cur_unserved:.2f} GW more than what is on offer ({float(sc['cleared_gw']):.2f} GW). {cap_txt} In our model, "
            f"long contracts (EUR {hm['only_nl_multiyear_pab_low_meur']:.0f}-{hm['only_nl_multiyear_pab_high_meur']:.0f} M/yr "
            f"pay-as-bid, {hm['only_nl_multiyear_pac_meur']:,.0f} pay-as-cleared) remove the shortfall. So would 2.5 GW of "
            f"cross-border entry, but only on top of the 3.7 GW of imports already in TenneT's run. TenneT calls the Only-NL need 'very likely an overestimate' (MVZ 2026, p. 62).",
            tone="alert",
        )
    if not tech:
        c_an1, c_an2 = st.columns(2)
        with c_an1:
            theme.analogy_box(
                "Plain English: Pay-as-Cleared vs. Pay-as-Bid",
                (
                    "In a pay-as-cleared auction, every winning plant gets the same price, set by the last "
                    "plant needed. In pay-as-bid, each plant gets what it asked for. "
                    f"In the coordinated case, pay-as-bid costs EUR {hm['pricing_swing_cost_low_meur']:.0f}-"
                    f"{hm['pricing_swing_max_meur']:.0f} M/yr less if plants bid only their costs."
                ),
            )
        with c_an2:
            theme.analogy_box(
                "Plain English: What is Bid Shading?",
                (
                    "Under pay-as-bid, cheap plants have a reason to guess the final price and bid higher, so they do not "
                    f"leave money on the table. In the coordinated case this adds EUR {hm['shading_swing_low_meur']:.0f}-"
                    f"{hm['shading_swing_high_meur']:.0f} M/yr and shrinks the gap to pay-as-cleared to EUR "
                    f"{hm['pricing_swing_shaded_low_meur']:.0f}-{hm['pricing_swing_shaded_high_meur']:.0f} M/yr. How far Dutch "
                    "plants would shade is not known."
                ),
            )
    else:
        theme.insight_box(
            "Technical notes (delivery year 2029-30)",
            (
                f"30% of closing gas mothballed; IPC = {ipc:.0f} kEUR/MW/yr with a proven-cost exemption; ERAA net CONE = "
                f"{hm['net_cone_keur_mw_yr']:.1f} and global cap = {hm['global_cap_keur_mw_yr']:.1f} kEUR/MW/yr; VoLL = "
                f"{hm['voll_keur_mwh']:.1f} kEUR/MWh (Ecorys and SEO for ACM, 2022), so 1 GW short for 4 h is EUR 275.5 M. "
                f"Bid assumption in use: {bid_rule}. Closing gas sets the coordinated pay-as-cleared price, so its assumed market "
                f"income matters most: EUR 514 M becomes {hm['coord_pac_sweep_low_meur']:.0f} to "
                f"{hm['coord_pac_sweep_high_meur']:.0f} across that income, and up to EUR {hm['coord_pac_eva_high_meur']:,.0f} M "
                f"when TenneT's own range of gas-plant fixed costs (39.7 / 53.4 / 67.1 kEUR/MW) is added "
                f"(results/eva_gas_income_sensitivity.csv). The gap between pay-as-cleared and fully shaded pay-as-bid "
                f"is zero once the IPC is at or above 34.8, the closing-gas bid. If only 1.3 GW of closing gas can still be kept "
                f"(our case, from MVZ Table B3-2, p. 80), the Only-NL shortfall rises to 2.6-2.9 GW. With ACER's Dutch gas-turbine cost data (net CONE 77.4) Only-NL "
                f"pay-as-cleared is EUR 1,396 M/yr (multi-year) or 1,904 (1-year); coordinated costs do not change. The payback "
                f"calculation uses the day-ahead price cap of 4,000 EUR/MWh (ACER Decision 02/2026)."
            ),
            tone="info",
        )
    st.caption(
        "Outside check: in Belgium's pay-as-bid capacity auctions, average selected bids of existing units "
        "ranged from about 14 to 26 kEUR/MW/yr (Elia, 2025-2026), against 15 to 30 kEUR/MW/yr in our coordinated range. "
        "The two Belgian one-year-ahead auctions, the closest match, averaged about 14 and 16. So the upper end of our range "
        "is high by that measure, partly because the Dutch volume reaches closing gas."
    )

    # ------------------------------------------------------------------ Design levers and stress tests
    theme.section_header(
        "Step 4",
        "What Moves Cost Most?",
        "Each bar changes one thing in your design and keeps the rest the same. All bars use one measure: auction cost plus "
        "the value of any capacity that is missing.",
    )
    lv = db.design_levers_data(
        case=case, y1_regime=y1_regime, ipc=ipc, bid_rule=bid_rule, bids=bids, mec_gw=mec_gw if mec_gw > 0.0 else 2.5
    )
    theme.chart_header(
        f"One Change at a Time: {case_lbl}, {reg_lbl}",
        f"Starting point: {rule_lbl}, {theme.fmt_eur_m(float(lv['base_social_meur']))}/yr, without cross-border entry. "
        "Green lowers total cost, red raises it.",
    )
    st.plotly_chart(_build_delta_figure(lv["levers"], 440), width="stretch", config=theme.PLOTLY_CONFIG)
    if len(lv["stress"]):
        theme.chart_header(
            "Stress Tests: What If the Gas Fleet Turns Out Differently?",
            "Not design choices. Same measure and starting point as above.",
        )
        st.plotly_chart(_build_delta_figure(lv["stress"], 300), width="stretch", config=theme.PLOTLY_CONFIG)
    else:
        st.caption("The gas-fleet stress tests were only run for 1-year contracts.")

    if tech:
        with st.expander("Technical deep-dive: underlying 2029-30 Y-1 auction & lever tables", expanded=False):
            st.markdown("**Design choices and stress tests (EUR M/yr against your design)**")
            both = lv["levers"].assign(kind="Design choice")
            if len(lv["stress"]):
                both = pd.concat([both, lv["stress"].assign(kind="Stress test")])
            st.dataframe(
                both[["kind", "lever", "delta_meur", "auction_delta_meur", "shortfall_gw", "note"]].rename(
                    columns={
                        "kind": "Type",
                        "lever": "Change",
                        "delta_meur": "Total cost",
                        "auction_delta_meur": "Of which auction cost",
                        "shortfall_gw": "Capacity missing (GW)",
                        "note": "Note",
                    }
                ),
                hide_index=True,
                width="stretch",
                column_config={
                    "Total cost": st.column_config.NumberColumn(format="%+.0f"),
                    "Of which auction cost": st.column_config.NumberColumn(format="%+.0f"),
                    "Capacity missing (GW)": st.column_config.NumberColumn(format="%.2f"),
                },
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

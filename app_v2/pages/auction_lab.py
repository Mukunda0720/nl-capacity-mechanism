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
        "plain": "One price for all",
        "plain_desc": "Neighbours build too, and every plant gets the same price.",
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
        "plain": "Netherlands alone",
        "plain_desc": "Only the Netherlands builds, with 1-year contracts and one price. A worst case.",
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
        "plain": "The current plan",
        "plain_desc": "Neighbours build too. Each plant gets the price it asks for, and asks for more than it needs.",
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
        "plain": "Alone, with foreign plants",
        "plain_desc": "Only the Netherlands builds, but 2.5 GW of foreign plants may take part. Works only on top of normal imports.",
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
    tech = theme.is_technical()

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
        name="Cost-based bids" if tech else "What plants need",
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
            name=("Above cost: uniform price" if bids == "clear" else "Above cost: bid shading") if tech else "Paid on top",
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
            text=f"<b>{unserved_gw:.2f} GW {'short' if tech else 'missing'}</b>",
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
        name="Supply stack (derated bids)" if tech else "Plants, cheapest first",
        line=dict(color=theme.NAVY, width=2.8),
        customdata=line_lab,
        hovertemplate="<b>%{customdata}</b><br>Up to %{x:.1f} GW<br>Needs EUR %{y:.1f} thousand per MW a year<extra></extra>",
    ))

    target_col = theme.CORAL if unserved_gw > 0.01 else theme.NAVY
    fig.add_vline(x=target_gw, line=dict(color=target_col, width=2.4, dash="dash"))
    fig.add_annotation(
        x=target_gw, y=0.97, yref="paper",
        text=f"<b>Volume to buy: {target_gw:.2f} GW</b>" if tech else f"<b>To buy: {target_gw:.1f} GW</b>",
        showarrow=False, xanchor="right", xshift=-6,
        font=dict(size=11, color=target_col),
        bgcolor="rgba(255,255,255,0.92)", borderpad=3,
    )

    price_y = clearing_price if bids == "clear" else avg_price
    fig.add_hline(y=price_y, line=dict(color=theme.CYAN if bids == "clear" else theme.AMBER, width=2.2, dash="dot"))
    fig.add_annotation(
        x=0.01, xref="paper", y=price_y, yshift=13, xanchor="left", showarrow=False,
        text=(
            f"<b>{'Clearing price' if bids == 'clear' else 'Average price paid'}: {price_y:.1f}</b>"
            if tech
            else f"<b>{'Price for all' if bids == 'clear' else 'Average price'}: {price_y:.0f}</b>"
        ),
        font=dict(size=11, color=theme.NAVY if bids == "clear" else "#92400E"),
        bgcolor="rgba(255,255,255,0.90)", borderpad=2,
    )
    fig.add_hline(y=ipc, line=dict(color=theme.SLATE, width=1.1, dash="longdash"), opacity=0.55)
    fig.add_annotation(
        x=0.42, xref="paper", y=ipc, yshift=-12 if price_y > ipc - 0.5 else 12, xanchor="left", showarrow=False,
        text=f"IPC: {ipc:.0f}" if tech else f"Price cap, existing plants: {ipc:.0f}",
        font=dict(size=11, color=theme.SLATE),
        bgcolor="rgba(255,255,255,0.95)", borderpad=2,
    )
    if new_gw > 0.01 or unserved_gw > 0.01:
        fig.add_hline(y=net_cone, line=dict(color=theme.EMERALD, width=1.1, dash="longdash"), opacity=0.6)
        fig.add_annotation(
            x=0.42, xref="paper", y=net_cone, yshift=-13, xanchor="left", showarrow=False,
            text=f"Net CONE: {net_cone:.1f}" if tech else f"A new plant needs: {net_cone:.0f}",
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
        x_title="Derated capacity (GW)" if tech else "Backup power, cheapest first (GW)",
        y_title="kEUR/MW/yr" if tech else "EUR thousand per MW a year",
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
            "Total cost: EUR %{x:+,.0f} million a year<br>"
            "of which auction cost: EUR %{customdata[0]:+,.0f} million<br>"
            "Auction still short by: %{customdata[1]:.2f} GW<br>"
            "%{customdata[2]}<extra></extra>"
        ),
    ))
    fig.add_vline(x=0.0, line=dict(color=theme.NAVY, width=1.4))
    lo_x, hi_x = min(0.0, float(d["delta_meur"].min())), max(0.0, float(d["delta_meur"].max()))
    span = max(hi_x - lo_x, 120.0)
    theme.plotly_layout(
        fig, title="", height=height, legend=False, x_title="Change against your design (EUR M/yr)" if theme.is_technical() else "Change in yearly cost (EUR million)"
    )
    fig.update_layout(margin=dict(l=20, r=42, t=20, b=52))
    fig.update_xaxes(range=[lo_x - 0.22 * span, hi_x + 0.22 * span], automargin=True)
    fig.update_yaxes(autorange="reversed", automargin=True)
    return fig


PLAIN_LEVERS = {
    "Pricing rule: pay-as-cleared": "Pay every plant one price",
    "Pricing rule: pay-as-bid, if plants bid only their costs": "Own price, plants ask what they need",
    "Pricing rule: pay-as-bid, if plants shade their bids up": "Own price, plants ask for more",
    "Bidders, not a choice: plants bid only their costs": "If plants ask only what they need",
    "Bidders, not a choice: plants shade their bids up": "If plants ask for more",
    "Contracts: allow long contracts for new plants": "Allow long contracts for new plants",
    "Contracts: 1 year only": "Allow only 1-year contracts",
    "Price cap for existing plants (IPC): 25 instead of 30": "Lower the price cap for existing plants",
    "Price cap for existing plants (IPC): 30 instead of 25": "Raise the price cap for existing plants",
    "Volume: size to our visible-routes floor, not MVZ high": "Buy less: plan for our low demand estimate",
    "Eligibility: no payment to subsidised (SDE++) units": "Do not pay plants that already get a subsidy",
}


def _plain_lever(name: str) -> str:
    return "Let foreign plants take part" if name.startswith("Cross-border") else PLAIN_LEVERS.get(name, name)


def _controls(tech: bool) -> tuple[str, str, str, str, float, float, str]:
    """Design settings. Plain-English mode keeps the expert settings in a closed expander."""
    with st.container(border=True):
        cols = st.columns(4) if tech else st.columns(3)
        with cols[0]:
            case = st.radio(
                "Adequacy case" if tech else "Who builds backup power?",
                options=["coordinated", "only NL"], key="al_case",
                format_func=lambda v: (
                    ("Coordinated" if v == "coordinated" else "Only NL") if tech
                    else ("Neighbours too" if v == "coordinated" else "Netherlands alone")
                ),
                help="Coordinated: about 12.8 GW is also added abroad. Only NL: only the Netherlands adds capacity. TenneT calls that amount "
                "very likely an overestimate (MVZ 2026, p. 62)." if tech
                else "TenneT ran both. It says the 'Netherlands alone' amount is very likely too high.",
            )
        with cols[1]:
            pricing = st.radio(
                "Pricing rule" if tech else "What is each plant paid?",
                options=["pay_as_bid", "pay_as_cleared"], key="al_pricing",
                format_func=lambda v: (
                    ("Pay-as-bid" if v == "pay_as_bid" else "Pay-as-cleared") if tech
                    else ("The price it asked for" if v == "pay_as_bid" else "One price for all")
                ),
                help="Pay-as-bid is the published design direction." if tech else "The current plan is: the price it asked for.",
            )
        with cols[2]:
            shading = st.radio(
                "Bid shading" if tech else "What do plants ask?",
                options=["cost", "shaded"], key="al_shading", disabled=pricing == "pay_as_cleared",
                format_func=lambda v: (
                    ("Cost-based" if v == "cost" else "Shaded") if tech
                    else ("What they need" if v == "cost" else "More than they need")
                ),
                help="Only matters under pay-as-bid. Shaded: each unit bids up to the expected clearing price or its cap." if tech
                else "Only matters if plants are paid the price they asked for.",
            )

        def regime_radio() -> str:
            return st.radio(
                "Contract length at Y-1" if tech else "How long are contracts?",
                options=["1yr_non_bankable", "multiyear_backstop"], key="al_regime", horizontal=not tech,
                format_func=lambda v: "1 year" if v == "1yr_non_bankable" else "Long, for new plants",
                help="Assumption: no new plant on a 1-year contract. Long contracts let new plants in at net CONE (60.2 kEUR/MW/yr, a gas "
                "turbine). ACM's proposal in the 8 October sounding board caps contracts at 8 years for existing "
                "plants and 15 for new non-fossil ones. Its preparatory paper suggests 8 for new fossil plants, so a new gas turbine could need more." if tech
                else "We assume nobody builds a new plant for a 1-year contract: that is too little certainty.",
            )

        def expert_settings(regime: str) -> tuple[float, float, str]:
            c1, c2, c3 = st.columns([2.0, 1.2, 1.4])
            with c1:
                mec = float(st.select_slider(
                    "Cross-border capacity (GW, derated)" if tech else "Foreign plants allowed in (GW)",
                    options=[0.0, 1.5, 2.5, 3.7], key="al_mec", disabled=regime == "multiyear_backstop",
                    format_func=lambda v: "none" if v == 0.0 else f"{v:.1f} GW",
                    help="Modelled for 1-year contracts only. TenneT's indicative maximum entry capacity of 18 November is 2.22 GW; 2.5 is the nearest level "
                    "we ran." if tech else "Only works with 1-year contracts in our model.",
                ))
            with c2:
                ipc_v = float(st.radio(
                    "IPC (kEUR/MW/yr)" if tech else "Price cap, existing plants", options=[30.0, 25.0], key="al_ipc", horizontal=True,
                    format_func=lambda v: f"{v:.0f}", help="In thousand EUR per MW a year. Our working values: no Dutch level is published.",
                ))
            with c3:
                rule = str(st.radio(
                    "Bid rule" if tech else "Cost assumption", options=["default", "Belgian-calibrated"], key="al_bid_rule", horizontal=True,
                    format_func=lambda v: "Default" if v == "default" else "Belgian",
                    help="Share of fixed cost that existing gas earns in the market: 50% (default) or 28% (fits the Belgian Y-4 auction)." if tech
                    else "How much plants need from the auction: our default, or what Belgian bids suggest.",
                ))
            return (0.0 if regime == "multiyear_backstop" else mec), ipc_v, rule

        if tech:
            with cols[3]:
                regime = regime_radio()
            mec, ipc, bid_rule = expert_settings(regime)
        else:
            regime = regime_radio()
            with st.expander("More settings", expanded=False):
                mec, ipc, bid_rule = expert_settings(regime)
    return str(case), str(regime), str(pricing), str(shading), mec, ipc, bid_rule


def render() -> None:
    """Render the Auction Lab."""
    theme.restore_choices("auction_lab", DEFAULTS)
    tech = theme.is_technical()
    hm = db.headline_metrics()

    def money(v: float) -> str:
        return f"EUR {v:,.0f} " + ("M/yr" if tech else "million a year")

    theme.hero_banner(
        kicker="Auction Lab",
        title="Design the Auction and See What It Costs",
        subtitle="Change the 2029-30 design and see cost, shortfall and the supply curve. All results are precomputed in results/." if tech
        else "Pick a design. The page shows what it costs, whether enough backup power is bought, and what would change the bill most.",
        badges=["DY 2029-30, Y-1", "Volume: MVZ high", "30% mothballing"] if tech else ["Opens on the current plan", "Cost for the whole country"],
    )

    theme.section_header(
        "Step 1", "Choose a Design",
        "Presets set all levers at once. The page opens on the published direction, pay-as-bid, with shaded bids." if tech
        else "Start with a ready-made design, or change the settings yourself. Nobody knows yet what plants will ask, so try both options there.",
    )
    for col, (name, cfg) in zip(st.columns(4), PRESETS.items()):
        with col:
            st.button(
                name if tech else str(cfg["plain"]), key=f"al_btn_{name}", on_click=_apply_preset, args=(name,), width="stretch",
                type="primary" if st.session_state.get("al_active_preset") == name else "secondary",
                help=str(cfg["desc"] if tech else cfg["plain_desc"]),
            )
    case, regime, pricing, shading, mec, ipc, bid_rule = _controls(tech)
    theme.remember_choices("auction_lab", DEFAULTS)

    bids = _resolve_bids_mode(pricing, shading)
    sc = db.supply_curve_data(case=case, y1_regime=regime, bids=bids, ipc=ipc, bid_rule=bid_rule, mec_gw=mec)
    grid = db.auction_grid_data()
    cost, total, missing = (float(sc[k]) for k in ("auction_cost_meur", "total_social_cost_meur", "unserved_gw"))
    price = float(sc["clearing_price_keur"] if bids == "clear" else sc["avg_price_keur"])
    ref = float(grid["baseline_row"]["cost_mvz_high"])

    # ---------------------------------------------------------------- Step 2: result
    theme.section_header(
        "Step 2",
        f"Your Design Costs {money(cost)}" + (f" and Is {missing:.2f} GW Short" if missing > 0.01 else ""),
        f"Reference: coordinated pay-as-cleared, EUR {ref:.0f} M/yr ({hm['coord_pac_sweep_low_meur']:.0f}-{hm['coord_pac_sweep_high_meur']:.0f} "
        "across closing-gas income). It is a yardstick, not the proposed design." if tech
        else f"This pays for all plants, old and new. For comparison: if neighbours build too and every plant gets one price, the bill is EUR {ref:.0f} "
        f"million. Under the current plan it is EUR {hm['coord_pab_low_meur']:.0f}-{hm['coord_pab_high_meur']:.0f} million.",
    )
    diff = cost - ref
    k1, k2, k3, k4 = st.columns(4)
    with k1:
        theme.kpi_card(
            "Auction cost", money(cost),
            f"{diff:+,.0f} M/yr against the reference" if tech
            else ("The same as the comparison" if abs(diff) < 0.5 else f"EUR {abs(diff):,.0f} million {'more' if diff > 0 else 'less'} than the comparison"),
            accent="coral" if diff > 100 else ("emerald" if diff < -20 else "navy"),
        )
    with k2:
        theme.kpi_card(
            "Capacity shortfall" if tech else "Missing backup power",
            theme.fmt_gw(missing) if tech or missing > 0.01 else "None",
            (f"{sc['cleared_gw']:.2f} of {sc['target_gw']:.2f} GW bought" if tech else (f"The auction aims to buy {sc['target_gw']:.1f} GW and gets {sc['cleared_gw']:.1f}" if missing > 0.01
                else f"It buys {sc['cleared_gw']:.1f} GW, mostly from plants that already exist")),
            accent="coral" if missing > 0.01 else "emerald",
        )
    with k3:
        theme.kpi_card(
            "Total cost incl. shortfall" if tech else "Cost including the shortage", money(total),
            "Adds shortfall (GW) x 4 h x VoLL (value of lost load, 68.9 kEUR/MWh). A low estimate: shortage hours rise above 4 when the auction falls short" if tech
            else ("Adds the damage from the missing power. The real damage could be higher" if missing > 0.01
                  else "Nothing is missing, so this equals the auction cost"),
            accent="coral" if missing > 0.01 else "cyan",
        )
    with k4:
        above = bids != "clear" and price > ipc
        theme.kpi_card(
            ("Uniform clearing price" if bids == "clear" else "Average Pay-as-Bid Price") if tech else "Average price paid",
            f"{price:.1f} kEUR/MW/yr" if tech else f"EUR {round(price * 10) * 100:,.0f} per MW",
            ("Above the IPC because closing gas is exempt" if above else "Existing units are capped at the IPC, unless exempt") if tech
            else "Per MW of backup power, for a year",
            accent="amber",
        )
    if missing > 0.01:
        fix = (
            f"Long contracts (EUR {hm['only_nl_multiyear_pab_low_meur']:.0f}-{hm['only_nl_multiyear_pab_high_meur']:.0f} M/yr pay-as-bid, "
            f"{hm['only_nl_multiyear_pac_meur']:,.0f} pay-as-cleared) close the gap. So does 2.5 GW of cross-border entry, but only on top of the "
            "3.7 GW of imports already in TenneT's run."
            if tech else "In our model, longer contracts for new plants close the gap."
        )
        if tech:
            body = (
                f"No new plant is assumed on a 1-year contract at Y-1, so supply stops at {sc['cleared_gw']:.2f} GW. "
                + (f"Pay-as-cleared then pays every unit the global cap of {hm['global_cap_keur_mw_yr']:.1f} kEUR/MW/yr. " if bids == "clear" else "")
                + fix + " TenneT calls the Only-NL missing capacity 'very likely an overestimate' (MVZ 2026, p. 62)."
            )
        else:
            body = (
                "We assume nobody builds a new plant for a 1-year contract, so the auction runs out of plants. "
                + ("Every plant then gets the highest price allowed. That is why this design is so expensive. " if bids == "clear" else "")
                + fix
            )
        theme.insight_box(f"Why the auction is {missing:.2f} GW short", body, tone="alert")

    # ---------------------------------------------------------------- Step 3: supply curve
    theme.section_header(
        "Step 3",
        "How the Price Is Set",
        "Derated supply stack in merit order against the volume bought. Hover for the technology." if tech
        else "Plants are lined up from cheapest to most expensive. The auction buys from the left until it reaches the dashed line.",
    )
    theme.chart_header(
        f"Supply Stack: {'Coordinated' if case == 'coordinated' else 'Only NL'}, "
        f"{ {'clear': 'pay-as-cleared', 'cost': 'pay-as-bid, cost-based', 'shaded': 'pay-as-bid, shaded'}[bids] }" if tech
        else "What Plants Need, and What They Get",
        "Green: cost-based bids. Second colour: paid above cost" if tech else "Green is what plants need. The other colour is what they are paid on top.",
    )
    st.plotly_chart(_build_clearing_figure(sc, case, regime, bids, mec), width="stretch", config=theme.PLOTLY_CONFIG)
    if tech:
        theme.notes([
            f"**Stack:** existing fleet plus 70% of closing gas. IPC {ipc:.0f} kEUR/MW/yr (our working value, no Dutch level is published) with a proven-cost exemption. Net CONE "
            f"{hm['net_cone_keur_mw_yr']:.1f}, global cap {hm['global_cap_keur_mw_yr']:.1f} (1.5 x net CONE). VoLL 68.9 kEUR/MWh (Ecorys and SEO for "
            "ACM, 2022).",
            f"**Closing gas sets the coordinated price** at 34.8 kEUR/MW/yr. These plants would otherwise close. Other assumptions about their income turn EUR 514 M into "
            f"{hm['coord_pac_sweep_low_meur']:.0f}-{hm['coord_pac_sweep_high_meur']:.0f} M, and up to EUR {hm['coord_pac_eva_high_meur']:,.0f} M with "
            "TenneT's range of gas-plant fixed costs. Pay-as-bid runs from EUR 9 to 581 M in the same cases (`results/eva_gas_income_sensitivity.csv`). With an IPC of 34.8 or more, shaded pay-as-bid costs "
            "the same as pay-as-cleared.",
            "**Belgian check:** existing units in pay-as-bid auctions averaged about 14 to 26 kEUR/MW/yr (Elia, 2025-2026), against 15 to 30 here. "
            "Of the three Y-1 auctions, the closest match, two bought capacity, at about 14 and 16. The third bought none; its bids averaged 10.1. So our "
            "upper end is high by that measure.",
            "**Market power:** the largest owner is pivotal in every draw. Under pay-as-bid it could add EUR 16 to 53 M/yr with an IPC of 30, and EUR 113 "
            "to 201 M/yr without one (`results/dd_market_power.csv`).",
            "**ACER cost data** (net CONE 77.4): Only-NL pay-as-cleared is EUR 1,396 M/yr with long contracts and 1,904 M/yr with 1-year contracts.",
            "**Payback obligation:** not included here. We test it separately with the 4,000 EUR/MWh day-ahead cap (ACER Decision 02/2026).",
        ], label="Assumptions and checks")
    else:
        theme.insight_box(
            "Why this matters",
            "Cheap plants need little money to stay ready. If every plant gets one price, they get far more than that. If each gets its own price, they "
            "are tempted to ask for more. Both can make the bill higher than it needs to be.",
        )
        theme.notes([
            "**What plants will ask is our assumption.** Belgium already runs this kind of auction. Existing plants there got about EUR 14,000 to "
            "26,000 per MW. Our range is 15,000 to 30,000, so our high end may be too high.",
            f"**With one price, a few old gas plants set it for everyone.** With other assumptions about gas plants, that bill runs from EUR "
            f"{hm['coord_pac_sweep_low_meur']:.0f} to {hm['coord_pac_eva_high_meur']:,.0f} million a year.",
            "**We assume TenneT buys enough for its highest forecast of demand.** The energy minister decides that.",
        ])

    # ---------------------------------------------------------------- Step 4: what moves cost
    lv = db.design_levers_data(case=case, y1_regime=regime, ipc=ipc, bid_rule=bid_rule, bids=bids, mec_gw=mec if mec > 0.0 else 2.5)
    theme.section_header(
        "Step 4",
        "What Moves Cost Most?" if tech else "What Would Change the Bill Most?",
        "One change at a time from your design. Measure: auction cost plus the value of the shortfall (4 h x VoLL)." if tech
        else "Each bar changes one thing and keeps the rest of your design the same. Green makes it cheaper, red more expensive.",
    )
    levers, stress = lv["levers"], lv["stress"]
    if not tech:
        levers = levers.assign(lever=levers["lever"].map(_plain_lever))
        levers = levers[levers["delta_meur"].abs() >= 0.5]
        stress = stress.iloc[0:0]  # expert question: only shown in Technical mode
    theme.chart_header(
        "Design Choices and Bidder Behaviour" if tech else "One Change at a Time",
        f"Start: EUR {float(lv['base_social_meur']):,.0f} M/yr, without cross-border entry" if tech else "Missing backup power is counted as a cost too",
    )
    st.plotly_chart(_build_delta_figure(levers, 90 + 50 * len(levers)), width="stretch", config=theme.PLOTLY_CONFIG)
    if not tech and case == "coordinated" and regime == "1yr_non_bankable":
        st.caption(
            "Why do foreign plants make it more expensive? In our model the auction then also has to buy more: the target goes up by the same amount."
        )
    if len(stress):
        theme.chart_header(
            "Stress Tests on the Gas Fleet",
            "Not design choices. Same measure and start",
        )
        st.plotly_chart(_build_delta_figure(stress, 300), width="stretch", config=theme.PLOTLY_CONFIG)
    elif tech:
        st.caption("The gas-fleet stress tests were only run for 1-year contracts.")

    if tech:
        with st.expander("Tables: levers, stress tests and the full cost grid", expanded=False):
            both = levers.assign(kind="Lever")
            if len(stress):
                both = pd.concat([both, stress.assign(kind="Stress test")])
            st.dataframe(
                both[["kind", "lever", "delta_meur", "auction_delta_meur", "shortfall_gw", "note"]].rename(columns={
                    "kind": "Type", "lever": "Change", "delta_meur": "Total cost (EUR M/yr)",
                    "auction_delta_meur": "Of which auction cost", "shortfall_gw": "Shortfall (GW)", "note": "Note",
                }),
                hide_index=True, width="stretch",
                column_config={
                    "Total cost (EUR M/yr)": st.column_config.NumberColumn(format="%+.0f"),
                    "Of which auction cost": st.column_config.NumberColumn(format="%+.0f"),
                    "Shortfall (GW)": st.column_config.NumberColumn(format="%.2f"),
                },
            )
            st.markdown("**All 2029-30 designs** (`results/dd_costs.csv`, 30% mothballing)")
            cols = {
                "y1_regime": "Regime", "case": "Case", "ipc": "IPC", "bid_rule": "Bid rule", "bids": "Bids",
                "cost_mvz_high": "Auction cost (EUR M/yr)", "unserved_gw_mvz_high": "Shortfall (GW)",
                "total_social_cost_mvz_high": "Total cost (EUR M/yr)", "over_cost": "Saving if sized to our floor (EUR M/yr)",
            }
            st.dataframe(grid["dd_costs"][list(cols)].rename(columns=cols).round(2), hide_index=True, width="stretch")

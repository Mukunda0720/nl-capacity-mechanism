"""Fairness & Flex Contracts - Who Pays and Which Flexibility Fits.

Interactive exploration lab for:
1. Who pays: cost allocation by sector, and how much of the scarcity signal small users would still see if they
   paid through ACM's draft network tariff windows (R3). No per-household EUR/yr figures.
2. Interruptible contracts: break-even value of lost computing against curtailment hours, with published values to
   compare and the yearly spread of shortage hours in TenneT's runs.
3. Primary Data Sources & Model Scope.
"""
from __future__ import annotations

import numpy as np
import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from app_v2 import data_bridge as db
from app_v2 import theme

SECTOR_DISPLAY: dict[str, str] = {
    "households": "Households",
    "other small users": "Commercial / SME",
    "industry": "Industry / EHV",
    "data centres": "Data Centres",
}

ALLOCATION_RULES: list[tuple[str, str]] = [
    ("Planned (90% R2 + 10% R0)", "Scarcity rule (90/10)"),
    ("R3", "Small users on ACM windows (R3)"),
    ("R2 combined", "All on scarce hours (R2)"),
    ("R0 per kWh", "Per kWh (R0)"),
]

FLEX_DISPLAY: dict[str, str] = {
    "Smart EV charging (evening-avoiding)": "Smart EV<br>(evening-avoiding)",
    "Flexible heat pump (daytime-shifted)": "Flexible heat pump<br>(daytime-shifted)",
    "Storage dispatch (battery)": "Battery storage<br>dispatch",
}


def _hex_to_rgba(hex_color: str, alpha: float) -> str:
    h = hex_color.lstrip("#")
    r, g, b = int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16)
    return f"rgba({r},{g},{b},{alpha:.2f})"


def _build_sankey_figure(
    sectors_df: pd.DataFrame,
    rule_key: str,
    rule_label: str,
    cost_meur: float,
) -> go.Figure:
    """Build Sankey diagram from Total Modelled Auction Cost -> Sector Cost Pools (EUR M/yr)."""
    sub = sectors_df[sectors_df["rule"] == rule_key].copy()
    order = ["households", "other small users", "industry", "data centres"]
    sub = sub.set_index("sector").loc[order].reset_index()

    node_labels = [f"Total Cost<br>{theme.fmt_eur_m(cost_meur)}"]
    node_colors = [theme.NAVY]
    link_sources: list[int] = []
    link_targets: list[int] = []
    link_values: list[float] = []
    link_colors: list[str] = []
    link_custom: list[str] = []

    for idx, r in sub.iterrows():
        sec = str(r["sector"])
        disp = SECTOR_DISPLAY[sec]
        val = float(r["cost_meur"])
        sh = float(r["share"])
        col = theme.SECTOR_COLORS[sec]
        node_labels.append(f"{disp}<br>{theme.fmt_eur_m(val)} ({sh * 100:.0f}%)")
        node_colors.append(col)
        link_sources.append(0)
        link_targets.append(idx + 1)
        link_values.append(max(val, 0.1))
        link_colors.append(_hex_to_rgba(col, 0.38))
        link_custom.append(f"{disp}: {theme.fmt_eur_m(val, 1)}/yr ({sh * 100:.1f}% share)")

    fig = go.Figure(go.Sankey(
        arrangement="snap",
        node=dict(
            pad=22,
            thickness=18,
            line=dict(color="#FFFFFF", width=1.2),
            label=node_labels,
            color=node_colors,
            x=[0.01, 0.98, 0.98, 0.98, 0.98],
            y=[0.50, 0.13, 0.42, 0.69, 0.89],
            hovertemplate="%{label}<extra></extra>",
        ),
        link=dict(
            source=link_sources,
            target=link_targets,
            value=link_values,
            color=link_colors,
            customdata=link_custom,
            hovertemplate="%{customdata}<extra></extra>",
        ),
    ))
    theme.plotly_layout(
        fig,
        title="",
        height=420,
        legend=False,
    )
    fig.update_layout(margin=dict(l=12, r=14, t=16, b=36), font=dict(size=12, color=theme.INK))
    return fig


def _build_share_comparison_figure(sectors_df: pd.DataFrame) -> go.Figure:
    """Proportional stacked bar comparing Electricity Use Share vs Cost Shares across rules."""
    piv_sh = sectors_df.pivot(index="rule", columns="sector", values="share")
    piv_m = sectors_df.pivot(index="rule", columns="sector", values="cost_meur")

    bar_rows = [
        ("R0 per kWh", "Electricity use (R0)"),
        ("R3", "ACM windows (R3)"),
        ("Planned (90% R2 + 10% R0)", "Scarcity rule (90/10)"),
        ("R2 combined", "Scarcity (R2)"),
    ]
    y_labels = [lab for _, lab in bar_rows]
    order = ["households", "other small users", "industry", "data centres"]

    fig = go.Figure()
    for sec in order:
        vals = [float(piv_sh.loc[k, sec]) * 100.0 for k, _ in bar_rows]
        pools = [float(piv_m.loc[k, sec]) for k, _ in bar_rows]
        fig.add_trace(go.Bar(
            y=y_labels,
            x=vals,
            orientation="h",
            name=SECTOR_DISPLAY[sec],
            marker=dict(
                color=theme.SECTOR_COLORS[sec],
                line=dict(color="#FFFFFF", width=1.5),
                opacity=1.0 if sec == "households" else 0.78,
            ),
            text=[f"{v:.0f}%" if v >= 11.0 else "" for v in vals],
            textposition="inside",
            insidetextanchor="middle",
            customdata=pools,
            hovertemplate=(
                f"<b>{SECTOR_DISPLAY[sec]}</b><br>"
                "%{y}<br>Share: %{x:.1f}%<br>Sector pool: EUR %{customdata:,.1f} M/yr<extra></extra>"
            ),
        ))

    fig.update_layout(barmode="stack", bargap=0.30)
    fig.update_yaxes(autorange="reversed", automargin=True)
    theme.plotly_layout(
        fig,
        title="",
        height=390,
        legend=True,
        x_title="Sector share (%)",
    )
    fig.update_layout(
        margin=dict(l=16, r=20, t=16, b=92),
        legend=dict(orientation="h", yanchor="top", y=-0.24, xanchor="left", x=0.0),
    )
    fig.update_xaxes(range=[0.0, 100.0], ticksuffix="%", automargin=True)
    return fig


def _build_peak_distortion_figure(peak_df: pd.DataFrame) -> go.Figure:
    """Horizontal stacked bar: share of the R2 reward for shifting that is left under the ACM windows (R3)."""
    df = peak_df.copy()
    df["label"] = df["flexibility"].map(lambda x: FLEX_DISPLAY.get(x, x))

    fig = go.Figure()
    fig.add_trace(go.Bar(
        y=df["label"],
        x=df["signal_retained_pct"],
        orientation="h",
        name="Reward kept (%)",
        marker_color=theme.CYAN,
        text=[f"{v:.0f}% kept" if v >= 14.0 else "" for v in df["signal_retained_pct"]],
        textposition="inside",
        insidetextanchor="middle",
        hovertemplate="%{y}: %{x:.1f}% of the R2 reward kept<extra></extra>",
    ))
    fig.add_trace(go.Bar(
        y=df["label"],
        x=df["signal_blunted_pct"],
        orientation="h",
        name="Reward lost under R3 (%)",
        marker_color=theme.CORAL,
        opacity=0.45,
        text=[f"{v:.0f}% lost" if v >= 14.0 else "" for v in df["signal_blunted_pct"]],
        textposition="inside",
        insidetextanchor="middle",
        hovertemplate="%{y}: %{x:.1f}% of the R2 reward lost<extra></extra>",
    ))
    fig.update_layout(barmode="stack", bargap=0.36)
    fig.update_yaxes(autorange="reversed", automargin=True)
    theme.plotly_layout(
        fig,
        title="",
        height=310,
        legend=True,
        x_title="Share of the reward under our scarcity rule (R2), %",
    )
    fig.update_layout(
        margin=dict(l=16, r=24, t=16, b=82),
        legend=dict(orientation="h", yanchor="top", y=-0.28, xanchor="left", x=0.0),
    )
    fig.update_xaxes(range=[0.0, 100.0], ticksuffix="%", automargin=True)
    return fig


def _build_flex_breakeven_figure(
    flex: dict[str, object],
    selected_hours: int,
) -> go.Figure:
    """Build log-scale break-even curve (EUR/MWh vs curtailment hours/yr)."""
    curve: pd.DataFrame = flex["curve"]
    anchors: dict[str, float] = flex["anchors"]
    net_cone = float(flex["net_cone_eur_mw_yr"])

    sel_be = net_cone / float(selected_hours)
    tdtr_h = float(anchors["tdtr85_hours_yr"])
    tdtr_be = float(anchors["tdtr85_breakeven_eur_mwh"])
    scar_h = float(anchors["scarcity_hours_yr"])
    scar_lo = float(anchors["scarcity_breakeven_low_eur_mwh"])
    scar_hi = float(anchors["scarcity_breakeven_high_eur_mwh"])
    scar_mid = (scar_lo + scar_hi) / 2.0

    fig = go.Figure()

    # Main break-even curve
    fig.add_trace(go.Scatter(
        x=curve["hours_yr"],
        y=curve["breakeven_eur_mwh"],
        mode="lines",
        name="Break-even: cost of new firm capacity / hours",
        line=dict(color=theme.NAVY, width=3.0),
        hovertemplate="Curtailment: %{x:,.0f} h/yr<br>Break-even value: EUR %{y:,.0f}/MWh<extra></extra>",
    ))

    # Anchor 1: scarcity-only adequacy contract (hypothetical, about 4 h/yr on average)
    fig.add_trace(go.Scatter(
        x=[scar_h],
        y=[scar_mid],
        mode="markers",
        name="Scarcity-only contract (about 4 h/yr on average)",
        marker=dict(size=13, color=theme.AMBER, symbol="circle", line=dict(color=theme.NAVY, width=2)),
        hovertemplate=(
            "<b>Scarcity-only adequacy contract</b><br>"
            "4.1 to 4.4 h/yr on average in our model, no yearly cap<br>"
            f"Break-even: EUR {scar_lo:,.0f} to {scar_hi:,.0f}/MWh<extra></extra>"
        ),
    ))
    fig.add_annotation(
        x=float(np.log10(scar_h)),
        y=float(np.log10(scar_mid)),
        ax=96,
        ay=16,
        text=f"<b>Scarcity-only contract (hypothetical)</b><br>EUR {scar_lo:,.0f}-{scar_hi:,.0f}/MWh",
        showarrow=True,
        arrowhead=2,
        arrowcolor=theme.AMBER,
        font=dict(size=11, color="#92400E"),
        bgcolor="rgba(255,255,255,0.94)",
        bordercolor=theme.AMBER,
        borderwidth=1,
        borderpad=3,
    )

    # Anchor 2: Existing TDTR85 (~1,310 h/yr)
    fig.add_trace(go.Scatter(
        x=[tdtr_h],
        y=[tdtr_be],
        mode="markers",
        name="Existing transport right, TDTR85 (up to ~1,310 h/yr)",
        marker=dict(size=13, color=theme.EMERALD, symbol="square", line=dict(color=theme.NAVY, width=2)),
        hovertemplate=(
            "<b>Existing TDTR85 (non-firm transport right)</b><br>"
            "Up to ~1,310 h/yr (15% of hours). A congestion product<br>"
            f"Break-even if used for adequacy: ~EUR {tdtr_be:.0f}/MWh<extra></extra>"
        ),
    ))
    fig.add_annotation(
        x=float(np.log10(tdtr_h)),
        y=float(np.log10(tdtr_be)),
        ax=-120,
        ay=-42,
        text=f"<b>Existing transport right, if used for adequacy</b><br>~EUR {tdtr_be:.0f}/MWh",
        showarrow=True,
        arrowhead=2,
        arrowcolor=theme.EMERALD,
        font=dict(size=11, color="#065F46"),
        bgcolor="rgba(255,255,255,0.94)",
        bordercolor=theme.EMERALD,
        borderwidth=1,
        borderpad=3,
    )

    # Active slider position marker
    fig.add_trace(go.Scatter(
        x=[float(selected_hours)],
        y=[sel_be],
        mode="markers",
        name=f"Your selection ({selected_hours:,} h/yr)",
        marker=dict(size=16, color=theme.CORAL, symbol="diamond", line=dict(color="#FFFFFF", width=2)),
        hovertemplate=(
            "<b>Your contract setting</b><br>"
            "Curtailment: %{x:,.0f} h/yr<br>"
            "Break-even value: EUR %{y:,.0f}/MWh<extra></extra>"
        ),
    ))

    theme.plotly_layout(
        fig,
        title="",
        height=480,
        legend=True,
        x_title="Annual curtailment (h/yr, log)",
        y_title="Break-even value<br>(EUR/MWh, log)",
    )
    fig.update_layout(
        margin=dict(l=64, r=28, t=20, b=92),
        legend=dict(orientation="h", yanchor="top", y=-0.20, xanchor="left", x=0.0),
    )
    fig.update_xaxes(type="log", range=[np.log10(3.0), np.log10(2150.0)], dtick=1, automargin=True)
    fig.update_yaxes(type="log", range=[np.log10(20.0), np.log10(55000.0)], automargin=True)
    return fig


def render() -> None:
    tech = theme.is_technical()
    hm = db.headline_metrics()

    theme.hero_banner(
        kicker="Interactive Lab 2 - Cost Allocation & Flexibility",
        title="Fairness & Flex Contracts",
        subtitle=(
            "See how the modelled cost of the capacity mechanism falls on each sector, what would change if small users "
            "paid through ACM's draft network tariff windows, and when an interruptible contract makes sense for a data centre."
        ),
        badges=[
            f"Households: {hm['hh_energy_share'] * 100:.0f}% of electricity use, {hm['hh_cost_share_r3'] * 100:.1f}-{hm['hh_cost_share_planned'] * 100:.0f}% of the cost",
            f"Transport right, if used for adequacy: ~EUR {hm['tdtr85_breakeven_eur_mwh']:.0f}/MWh",
            f"Scarcity-only contract: EUR {hm['scarcity_breakeven_low_eur_mwh']:,.0f}-{hm['scarcity_breakeven_high_eur_mwh']:,.0f}/MWh",
        ],
    )

    # ================================================================== SECTION 1: WHO PAYS?
    theme.section_header(
        "Section 1",
        "Who Pays?",
        "The design direction of TenneT, the ministry and ACM puts at least 90% of the cost on the scarcest 1-5% of hours. It is "
        "still being designed. We model it as 90% on the hours when our model sees shortage risk, and 10% per kWh. Counting the "
        "tightest 100 or 500 hours instead gives households 25% or 23%, not 27%.",
    )

    cost_scenarios = {
        "Coordinated, pay-as-cleared (EUR 514 M)": hm["coord_pac_meur"],
        "Coordinated, pay-as-bid high (EUR 450 M)": hm["coord_pab_high_meur"],
        "Coordinated, pay-as-bid low (EUR 224 M)": hm["coord_pab_low_meur"],
        "Only NL, long contracts, pay-as-cleared (EUR 1,086 M)": hm["only_nl_multiyear_pac_meur"],
        "Only NL, 1-year, pay-as-cleared (EUR 1,481 M)": hm["only_nl_1yr_pac_meur"],
    }

    with st.container(border=True):
        c1, c2, c3 = st.columns([1.5, 1.9, 1.3])
        with c1:
            rule_keys = [k for k, _ in ALLOCATION_RULES]
            rule_map = dict(ALLOCATION_RULES)
            alloc_rule = str(st.selectbox(
                "Cost-allocation basis",
                options=rule_keys,
                index=0,
                format_func=lambda k: rule_map[k],
                key="ff_alloc_rule",
            ))
        with c2:
            cost_choice = str(st.selectbox(
                "Modelled 2029-30 auction cost pool",
                options=list(cost_scenarios.keys()),
                index=0,
                key="ff_cost_choice",
                help="The published design direction is pay-as-bid. Pay-as-cleared spans EUR 343-686 M/yr across closing-gas income. Shares do not depend on this choice.",
            ))
            cost_meur = float(cost_scenarios[cost_choice])
        with c3:
            dc_twh = float(st.slider(
                "Data-centre use (TWh, CBS definition)",
                min_value=5.7,
                max_value=20.0,
                value=float(round(hm["model_2030_p50_twh"], 1)),
                step=0.1,
                key="ff_dc_twh",
                help="On the CBS definition. The model adds 2.8 TWh to match MVZ's broader 'Datacenters & ICT' category.",
            ))

    alloc = db.allocation_data(cost_meur=cost_meur, dc_twh=dc_twh)
    sec_df: pd.DataFrame = alloc["sectors"]
    peak_df: pd.DataFrame = alloc["peak_distortion"]
    asum: dict[str, float] = alloc["summary"]

    piv_sh = sec_df.pivot(index="rule", columns="sector", values="share")
    piv_m = sec_df.pivot(index="rule", columns="sector", values="cost_meur")

    hh_sh = float(piv_sh.loc[alloc_rule, "households"])
    hh_pool = float(piv_m.loc[alloc_rule, "households"])
    sme_sh = float(piv_sh.loc[alloc_rule, "other small users"])
    sme_pool = float(piv_m.loc[alloc_rule, "other small users"])
    ind_dc_sh = float(piv_sh.loc[alloc_rule, "industry"]) + float(piv_sh.loc[alloc_rule, "data centres"])
    ind_dc_pool = float(piv_m.loc[alloc_rule, "industry"]) + float(piv_m.loc[alloc_rule, "data centres"])

    k1, k2, k3 = st.columns(3)
    with k1:
        theme.kpi_card(
            "Total Modelled Auction Cost",
            f"{theme.fmt_eur_m(cost_meur)}/yr",
            f"Split by: {rule_map[alloc_rule]}, at {dc_twh:.1f} TWh of data-centre use.",
            accent="navy",
        )
    with k2:
        theme.kpi_card(
            "Households Sector Pool",
            f"{theme.fmt_eur_m(hh_pool)}/yr ({hh_sh * 100:.1f}%)",
            (
                f"Against {asum['hh_energy_share'] * 100:.0f}% electricity consumption share "
                f"({asum['hh_r3_share'] * 100:.1f}% if small users pay through ACM's draft windows, "
                f"{asum['hh_planned_share'] * 100:.0f}% under the scarcity rule). Pay-as-bid, the published direction, costs EUR "
                f"{hm['coord_pab_low_meur']:.0f}-{hm['coord_pab_high_meur']:.0f} M/yr in total."
            ),
            accent="coral" if hh_sh > asum["hh_energy_share"] + 0.04 else "cyan",
        )
    with k3:
        theme.kpi_card(
            "Commercial / SME & Industry / DC Pools",
            f"{theme.fmt_eur_m(sme_pool + ind_dc_pool)}/yr ({(sme_sh + ind_dc_sh) * 100:.1f}%)",
            (
                f"Commercial/SME: {theme.fmt_eur_m(sme_pool)}/yr ({sme_sh * 100:.1f}%) | "
                f"Industry & DC: {theme.fmt_eur_m(ind_dc_pool)}/yr ({ind_dc_sh * 100:.1f}%)."
            ),
            accent="emerald",
        )

    col_sankey, col_bar = st.columns([1.2, 1.0])
    with col_sankey:
        theme.chart_header(
            f"Systemic Cost Flow ({rule_map[alloc_rule]})",
            f"Total {theme.fmt_eur_m(cost_meur)}/yr split into national sector pools.",
        )
        fig_sankey = _build_sankey_figure(sec_df, alloc_rule, rule_map[alloc_rule], cost_meur)
        st.plotly_chart(fig_sankey, width="stretch", config=theme.PLOTLY_CONFIG)
    with col_bar:
        theme.chart_header(
            "Share of Electricity Use and Share of Cost (%)",
            (
                f"Households use {asum['hh_energy_share'] * 100:.0f}% of power (PBL KEV 2026 base) "
                f"but would carry {asum['hh_r3_share'] * 100:.1f}-{asum['hh_planned_share'] * 100:.0f}% of the cost."
            ),
        )
        fig_shares = _build_share_comparison_figure(sec_df)
        st.plotly_chart(fig_shares, width="stretch", config=theme.PLOTLY_CONFIG)

    # ACM R3 Winter Peak Window Distortion
    col_dist_chart, col_dist_text = st.columns([1.35, 1.0])
    with col_dist_chart:
        theme.chart_header(
            "What Shifting Load Would Still Earn Under Fixed Tariff Windows",
            "R3: small users pay capacity costs through ACM's draft network tariff windows. 100% = our scarcity rule (R2). Capacity cost only.",
        )
        fig_dist = _build_peak_distortion_figure(peak_df)
        st.plotly_chart(fig_dist, width="stretch", config=theme.PLOTLY_CONFIG)
    with col_dist_text:
        ev_ret = asum["ev_retained_pct"]
        hp_ret = asum["hp_retained_pct"]
        bat_ret = asum["battery_retained_pct"]
        if not tech:
            theme.analogy_box(
                "Why fixed windows weaken the reward for shifting",
                (
                    "Shortages are most likely in a small number of cold, windless winter hours, mostly in the evening but also "
                    "in the morning. The cabinet wants small users' capacity costs to follow ACM's time-based network tariff; how "
                    "is still open. ACM's draft windows follow a fixed calendar. If capacity costs were charged through them, "
                    f"charging an electric car outside the evening would earn about {ev_ret:.0f}% of the capacity-cost saving it "
                    f"earns under our scarcity rule, a shifted heat pump {hp_ret:.0f}% and a home battery {bat_ret:.0f}%. "
                    "Savings on the network tariff itself and on energy are not counted. This is our test, not a statement by ACM."
                ),
            )
        else:
            theme.insight_box(
                "R3 against R2 (36 ERAA 2025 weather scenarios)",
                (
                    f"R3 applies ACM's 8 October draft network tariff weights (0 / 0.31 / 0.48 / 0.65 / 1.00) to small users' "
                    f"capacity costs. The cabinet wants small users to pay through that tariff, but the grid operators' proposal is "
                    f"still to come, so this is our test. It shifts "
                    f"{(asum['hh_r2_share'] - asum['hh_r3_share']) * 100:.1f} pp "
                    "of cost from households to other small users, and keeps only "
                    f"{ev_ret:.1f}% of the R2 reward for EV charging that avoids the evening and {hp_ret:.1f}% "
                    f"for shifted heat pumps ({bat_ret:.1f}% for a home battery). Capacity cost only. Measured against the literal top 100 or "
                    f"top 500 hours, EV charging keeps 12% or 21%. Large users stay on R2."
                ),
                tone="warning",
            )

    # ================================================================== SECTION 2: FLEX EXPLORER
    theme.section_header(
        "Section 2",
        "When Does an Interruptible Contract Make Sense?",
        "Suppose a data centre had to cover its own use in a shortage. That is not a Dutch rule today, but Ireland asks it of large "
        "new sites. It could buy firm capacity, or agree to switch off. Switching off is worth it only if the computing it loses is "
        "worth less than the break-even value below.",
    )

    flex = db.flex_contract_data()
    net_cone = float(flex["net_cone_eur_mw_yr"])

    sel_hours = int(st.slider(
        "Hours switched off per year",
        min_value=4,
        max_value=1314,
        value=4,
        step=1,
        key="ff_curtail_hours",
        help="About 4 hours is the long-run average for a contract called only in shortages. About 1,310 hours (15%) is the most the existing time-duration-linked transport right (TDTR85) allows.",
    ))

    sel_breakeven = net_cone / float(sel_hours)
    spread = db.shortage_spread_data()

    fk1, fk2, fk3 = st.columns(3)
    with fk1:
        theme.kpi_card(
            "Break-Even Value of Lost Computing",
            f"EUR {sel_breakeven:,.0f}/MWh",
            (
                f"Yearly cost of new firm capacity (net CONE, EUR {net_cone:,.0f} per MW) divided by {sel_hours:,} hours. Our model "
                f"finds 4.1 to 4.4 hours for a contract called only in shortages: EUR 13,800-14,700."
            ),
            accent="coral" if sel_hours <= 20 else ("cyan" if sel_hours <= 400 else "emerald"),
        )
    with fk2:
        theme.kpi_card(
            "What This Means",
            f"Below EUR {sel_breakeven:,.0f}: switch off",
            "If the lost computing is worth more than that per MWh, own firm capacity is the cheaper choice.",
            accent="navy",
        )
    with fk3:
        theme.kpi_card(
            "4 Hours Is an Average, Not a Cap",
            f"1 year in {spread['one_in_gt_30h']} above 30 h",
            (
                f"TenneT's 2030 low-demand run, before capacity is added (mean {spread['mean_h']:.1f} h): "
                f"{spread['share_zero']:.0%} of simulated years have no shortage, the worst has {spread['max_h']:.0f} hours. "
                f"In the high-demand run it is 1 in {spread['high_one_in_gt_30h']}. A system that meets the 4-hour norm would have fewer."
            ),
            accent="amber",
        )

    theme.chart_header(
        "Break-Even Value Against Hours Switched Off (Log Scales)",
        "Below the line, switching off is cheaper than own firm capacity. Above it, own firm capacity is cheaper.",
    )
    fig_flex = _build_flex_breakeven_figure(flex, sel_hours)
    st.plotly_chart(fig_flex, width="stretch", config=theme.PLOTLY_CONFIG)

    st.markdown(
        """
| Published value to compare | Per MWh | Source |
|---|---|---|
| Computing delayed by 4 hours | USD 183 | Tselentis et al., 2026 |
| Computing lost to a year's delay in connection | about USD 913 | Tselentis et al., 2026 |
| Rental price of AI chips, counting chip power only (lower per MWh for a whole site) | USD 4,300 to 7,100 | Mishra et al., 2026 |
| Dutch average value of lost load, all users | EUR 68,887 | Ecorys and SEO for ACM, 2022 |
| Dutch commercial and service sector, including ICT | EUR 84,942 | Ecorys and SEO for ACM, 2022 |
"""
    )
    st.caption(
        "US dollar values are as published, not converted. We found no published value for Dutch data centres, and the range is "
        "wide. We expect work that can be paused to sit near the top rows, but that is our judgement: a Dutch "
        "study found no shifting of work today and put the potential at a few percent at most (Magnus Energy, 2026). Banks, hospitals and payment systems "
        "could sit far higher."
    )
    theme.insight_box(
        "Congestion and shortage are different problems",
        (
            "The existing time-duration-linked transport right (TDTR85) manages a crowded grid, not a shortage of power. It can cut "
            "a user for up to about 1,310 hours a year, at times set by the grid. So it is not an adequacy product. If it were used as "
            "one and all those hours were called, break-even would be only about EUR 46/MWh. A contract called only in shortages would break even at about EUR 14,000/MWh "
            "(13,800-14,700). It does not exist in the Netherlands today. Ireland has related rules for large "
            "energy users (CRU/2025236, pp. 60-61, 82)."
        ),
        tone="positive",
    )
    if tech:
        with st.expander("Technical notes: savings by option, shortage-hour spread and backup generators", expanded=False):
            st.markdown(
                "**Own firm capacity or an interruptible contract** (EUR M/yr, every new site joins, coordinated case, later "
                "delivery years, `results/v3_c2_firmness.csv`). Ranges cover our two bid rules. A negative saving is a cost. "
                "Calculated with pay-as-cleared pricing and a sloped demand curve, not the published pay-as-bid direction."
            )
            st.dataframe(flex["c2_summary"], hide_index=True, width="stretch")
            st.markdown(
                "**Shortage hours per simulated year** (TenneT MVZ 2026, before capacity is added, "
                "`results/shortage_hours_spread.csv`)"
            )
            st.dataframe(
                spread["table"],
                hide_index=True,
                width="stretch",
                column_config={
                    "Mean (h)": st.column_config.NumberColumn(format="%.1f"),
                    "Maximum (h)": st.column_config.NumberColumn(format="%.0f"),
                },
            )
            st.caption(
                "Note: Counting existing backup diesel gensets as firm capacity requires a permit change under "
                "Bal article 4.54 (emergency exemption applies only below 500 h/yr for emergencies). "
                "Motion Kamerstuk 29023 nr. 739 was held (aangehouden) and is not enacted policy."
            )

    # ================================================================== SECTION 3: SOURCES & SCOPE
    theme.section_header(
        "Section 3",
        "Data Sources and Scope",
        "Modelled values come from the files in results/. Working assumptions without a public source are listed in the report's appendix.",
    )

    with st.expander("View primary data sources and model scope", expanded=False):
        st.markdown(
            """
            **Primary public data sources**
            - **TenneT MVZ 2026** (*Monitor Voorzieningszekerheid 2026* & `EVA - Detailed` datasets): Dutch capacity adequacy scenarios
              (Coordinated and Only-NL added-capacity runs), fleet derating factors, gas-plant income and the definition of firm capacity (fn. 20).
              MVZ high is our modelling assumption; the Minister decides the reliability scenario on ACM's proposal.
            - **PBL KEV 2026** (*Klimaat- en Energieverkenning 2026*): 2030 Dutch data-centre demand benchmark
              (`56 [29-70] PJ` = `15.6 [8.1-19.4] TWh`, p. 112) and 2030 household electricity base (`82 [72-92] PJ` = `22.8 TWh`, p. 107).
            - **ENTSO-E ERAA 2025, SDAC & ACER**: 36 weather scenarios (from climate models), costs behind our net CONE (60.2 kEUR/MW/yr),
              SDAC price cap (4,000 EUR/MWh, ACER Decision 02/2026; 6,500 EUR/MWh MVZ p. 85 sensitivity), and consistent ACER NL Gas OCGT CONE
              (`956.41 EUR/kW`, FOM `31.39`, WACC `3.53%` real, 30 yr -> net CONE `77.4 kEUR/MW/yr`).
            - **Ecorys and SEO for ACM (2022)**: Dutch value of lost load (68.9 kEUR/MWh).
            - **Elia auction reports (2025, 2026)**: Belgian capacity prices, used as an outside check.
            - **ACM 8 October draft network tariff weights** (`0 / 0.31 / 0.48 / 0.65 / 1.00`), which our R3 case applies to capacity costs,
              and **MFFBAS / ElaadNL** load and EV charging profiles.
            - **JAO Core Flow-Based Market Coupling (FBMC)**: Empirical 2024-2026 winter commercial import headroom
              (`maxNetPos`, `netPos`, `shadowPrices`) cross-check.
            - **CBS StatLine**: Measured Dutch data-centre electricity consumption (2018-2025, 5.7 TWh in 2025).
            - **Staatscourant 2024, 23594**: Time-duration-linked transport right (TDTR85, up to 15% non-firm hours).
            """
        )

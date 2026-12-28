"""Fairness & Flex Contracts - Who Pays and Which Flexibility Fits.

Interactive exploration lab for:
1. Who Pays? Systemic cost-allocation flow (Sankey + proportional stacked bar)
   and ACM R3 winter peak tariff-window signal distortion (strictly zero per-household EUR/yr figures).
2. Flex-Contract Break-Even Explorer: live log-scale break-even curve (EUR/MWh vs curtailment hours/yr)
   contrasting existing TDTR85 (~1,310 h/yr -> ~46 EUR/MWh) with a scarcity-only adequacy contract
   (~4 h/yr -> ~13,800-14,700 EUR/MWh) across asset classes.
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
    ("Planned (90% R2 + 10% R0)", "Planned (90/10)"),
    ("R3", "ACM windows (R3)"),
    ("R2 combined", "Scarcity (R2)"),
    ("R0 per kWh", "Energy share (R0)"),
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
        ("Planned (90% R2 + 10% R0)", "Planned (90/10)"),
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
    """Horizontal stacked bar of scarcity price signal retained vs blunted under ACM R3 windows."""
    df = peak_df.copy()
    df["label"] = df["flexibility"].map(lambda x: FLEX_DISPLAY.get(x, x))

    fig = go.Figure()
    fig.add_trace(go.Bar(
        y=df["label"],
        x=df["signal_retained_pct"],
        orientation="h",
        name="Signal retained (%)",
        marker_color=theme.CYAN,
        text=[f"{v:.0f}% kept" if v >= 14.0 else "" for v in df["signal_retained_pct"]],
        textposition="inside",
        insidetextanchor="middle",
        hovertemplate="%{y}: %{x:.1f}% of cost-reflective scarcity signal retained<extra></extra>",
    ))
    fig.add_trace(go.Bar(
        y=df["label"],
        x=df["signal_blunted_pct"],
        orientation="h",
        name="Signal blunted by R3 (%)",
        marker_color=theme.CORAL,
        opacity=0.45,
        text=[f"{v:.0f}% blunted" if v >= 14.0 else "" for v in df["signal_blunted_pct"]],
        textposition="inside",
        insidetextanchor="middle",
        hovertemplate="%{y}: %{x:.1f}% of scarcity signal blunted by ACM windows<extra></extra>",
    ))
    fig.update_layout(barmode="stack", bargap=0.36)
    fig.update_yaxes(autorange="reversed", automargin=True)
    theme.plotly_layout(
        fig,
        title="",
        height=310,
        legend=True,
        x_title="Share of R2 winter scarcity signal (%)",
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
    """Build log-scale break-even curve (EUR/MWh vs curtailment hours/yr) with asset-class bands."""
    curve: pd.DataFrame = flex["curve"]
    anchors: dict[str, float] = flex["anchors"]
    net_cone = float(flex["net_cone_eur_mw_yr"])
    bands: list[dict[str, object]] = flex["asset_bands"]

    sel_be = net_cone / float(selected_hours)
    tdtr_h = float(anchors["tdtr85_hours_yr"])
    tdtr_be = float(anchors["tdtr85_breakeven_eur_mwh"])
    scar_h = float(anchors["scarcity_hours_yr"])
    scar_lo = float(anchors["scarcity_breakeven_low_eur_mwh"])
    scar_hi = float(anchors["scarcity_breakeven_high_eur_mwh"])
    scar_mid = (scar_lo + scar_hi) / 2.0

    fig = go.Figure()

    # Horizontal asset-class reference bands placed in empty corners opposite the diagonal curve
    # Plotly log-scale axes require log10(val) for annotation data coordinates
    band_styles = [
        ("rgba(27, 138, 90, 0.13)", theme.EMERALD, 0.02, "left"),
        ("rgba(0, 166, 214, 0.12)", theme.CYAN, 0.02, "left"),
        ("rgba(217, 130, 43, 0.13)", theme.AMBER, 0.98, "right"),
    ]
    for band, (fill_c, text_c, x_paper, x_anc) in zip(bands, band_styles):
        lo_y = float(band["low_eur_mwh"])
        hi_y = float(band["high_eur_mwh"])
        fig.add_hrect(
            y0=lo_y,
            y1=hi_y,
            fillcolor=fill_c,
            line_width=0,
        )
        fig.add_annotation(
            xref="paper",
            x=x_paper,
            y=float(np.log10(np.sqrt(lo_y * hi_y))),
            text=f"<b>{band['name']}</b> ({lo_y:,.0f}-{hi_y:,.0f} EUR/MWh)",
            showarrow=False,
            xanchor=x_anc,
            font=dict(size=11, color=text_c),
            bgcolor="rgba(255,255,255,0.82)",
            borderpad=2,
        )

    # Main break-even curve
    fig.add_trace(go.Scatter(
        x=curve["hours_yr"],
        y=curve["breakeven_eur_mwh"],
        mode="lines",
        name="Break-even curve (Net CONE / h)",
        line=dict(color=theme.NAVY, width=3.0),
        hovertemplate="Curtailment: %{x:,.0f} h/yr<br>Break-even value: EUR %{y:,.0f}/MWh<extra></extra>",
    ))

    # Anchor 1: Scarcity-only adequacy contract (~4 h/yr, average, not a cap)
    fig.add_trace(go.Scatter(
        x=[scar_h],
        y=[scar_mid],
        mode="markers",
        name="Scarcity-only (~4 h/yr, average, not a cap)",
        marker=dict(size=13, color=theme.AMBER, symbol="circle", line=dict(color=theme.NAVY, width=2)),
        hovertemplate=(
            "<b>Scarcity-only adequacy contract</b><br>"
            "~4 h/yr curtailment (average, not a cap)<br>"
            f"Break-even: EUR {scar_lo:,.0f} to {scar_hi:,.0f}/MWh<extra></extra>"
        ),
    ))
    fig.add_annotation(
        x=float(np.log10(scar_h)),
        y=float(np.log10(scar_mid)),
        ax=96,
        ay=16,
        text=f"<b>Scarcity-only (~4 h/yr avg, not a cap)</b><br>EUR {scar_lo:,.0f}-{scar_hi:,.0f}/MWh",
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
        name="TDTR85 (~1,310 h/yr)",
        marker=dict(size=13, color=theme.EMERALD, symbol="square", line=dict(color=theme.NAVY, width=2)),
        hovertemplate=(
            "<b>Existing TDTR85 (non-firm transport right)</b><br>"
            "~1,310 h/yr (15% of hours)<br>"
            f"Break-even: ~EUR {tdtr_be:.0f}/MWh<extra></extra>"
        ),
    ))
    fig.add_annotation(
        x=float(np.log10(tdtr_h)),
        y=float(np.log10(tdtr_be)),
        ax=-98,
        ay=-42,
        text=f"<b>Existing TDTR85 (~1,310 h/yr)</b><br>~EUR {tdtr_be:.0f}/MWh",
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


def _asset_fit_label(breakeven_eur_mwh: float) -> tuple[str, str]:
    if breakeven_eur_mwh >= 5000.0:
        return (
            "Data centres & critical compute",
            "Low annual curtailment hours keep the break-even value high enough for high-value compute loads.",
        )
    if breakeven_eur_mwh >= 150.0:
        return (
            "Grid-scale BESS & flexible industrial storage",
            "Medium curtailment frequency fits batteries, cold storage, and shiftable industrial processes.",
        )
    return (
        "Industrial DSR & hybrid e-boilers",
        "High annual curtailment hours match low-interruption-cost industrial loads and e-boilers (similar to TDTR85).",
    )


def render() -> None:
    tech = theme.is_technical()
    hm = db.headline_metrics()

    theme.hero_banner(
        kicker="Interactive Lab 2 - Cost Allocation & Flexibility",
        title="Fairness & Flex Contracts",
        subtitle=(
            "Explore how modelled Dutch capacity costs flow across sectors in EUR M/yr, why ACM's winter peak "
            "tariff windows weaken smart-EV shifting, and which flexibility contracts match which energy assets."
        ),
        badges=[
            f"Households: {hm['hh_energy_share'] * 100:.0f}% electricity use vs {hm['hh_cost_share_r3'] * 100:.0f}-{hm['hh_cost_share_planned'] * 100:.0f}% CRM cost",
            f"TDTR85 (~1,310 h/yr): ~EUR {hm['tdtr85_breakeven_eur_mwh']:.0f}/MWh",
            f"Scarcity-Only (~4 h/yr, average, not a cap): EUR {hm['scarcity_breakeven_low_eur_mwh']:,.0f}-{hm['scarcity_breakeven_high_eur_mwh']:,.0f}/MWh",
        ],
    )

    # ================================================================== SECTION 1: WHO PAYS?
    theme.section_header(
        "Section 1",
        "Who Pays? Sector Cost Allocation & ACM Peak Windows",
        "All figures are expressed strictly as national sector pools (EUR M/yr) and percentage shares of modelled system cost.",
    )

    cost_scenarios = {
        "Coord. PAC (EUR 514 M)": hm["coord_pac_meur"],
        "Coord. PAB (EUR 450 M)": hm["coord_pab_high_meur"],
        "Only-NL 15-yr (EUR 1,086 M)": hm["only_nl_multiyear_pac_meur"],
        "Only-NL 1-yr (EUR 1,481 M)": hm["only_nl_1yr_pac_meur"],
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
                help="Coordinated PAC spans 343-686 M/yr across the closing-gas energy-income sweep.",
            ))
            cost_meur = float(cost_scenarios[cost_choice])
        with c3:
            dc_twh = float(st.slider(
                "2030 data-centre load (TWh)",
                min_value=5.7,
                max_value=20.0,
                value=float(round(hm["model_2030_p50_twh"], 1)),
                step=0.1,
                key="ff_dc_twh",
                help="Adjusts the data-centre sector share in national electricity consumption and peak demand.",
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
            f"Allocated via {rule_map[alloc_rule]} at {dc_twh:.1f} TWh DC load.",
            accent="navy",
        )
    with k2:
        theme.kpi_card(
            "Households Sector Pool",
            f"{theme.fmt_eur_m(hh_pool)}/yr ({hh_sh * 100:.1f}%)",
            (
                f"Against {asum['hh_energy_share'] * 100:.0f}% electricity consumption share "
                f"({asum['hh_r3_share'] * 100:.0f}% under ACM 8 Oct draft R3, "
                f"{asum['hh_planned_share'] * 100:.0f}% under planned 90/10)."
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
            "Electricity Use vs. CRM Cost Share (%)",
            (
                f"Households use {asum['hh_energy_share'] * 100:.0f}% of power (PBL KEV 2026 base) "
                f"but carry {asum['hh_r3_share'] * 100:.0f}-{asum['hh_planned_share'] * 100:.0f}% of CRM cost."
            ),
        )
        fig_shares = _build_share_comparison_figure(sec_df)
        st.plotly_chart(fig_shares, width="stretch", config=theme.PLOTLY_CONFIG)

    # ACM R3 Winter Peak Window Distortion
    col_dist_chart, col_dist_text = st.columns([1.35, 1.0])
    with col_dist_chart:
        theme.chart_header(
            "ACM Time-of-Use (R3) Peak-Signal Retention",
            "Share of cost-reflective R2 winter scarcity signal kept vs. blunted under fixed R3 windows.",
        )
        fig_dist = _build_peak_distortion_figure(peak_df)
        st.plotly_chart(fig_dist, width="stretch", config=theme.PLOTLY_CONFIG)
    with col_dist_text:
        ev_ret = asum["ev_retained_pct"]
        hp_ret = asum["hp_retained_pct"]
        bat_ret = asum["battery_retained_pct"]
        if not tech:
            theme.analogy_box(
                "Why fixed tariff windows blur scarcity signals",
                (
                    "Real grid scarcity occurs during a few cold, windless winter evenings. ACM's proposed R3 "
                    "time-of-use windows spread capacity charges across broad daytime and evening blocks. "
                    f"As a result, evening-avoiding smart EV charging keeps only {ev_ret:.1f}% of its true "
                    f"scarcity price signal, and shifted heat pumps keep {hp_ret:.1f}%, compared with "
                    f"{bat_ret:.1f}% for battery storage dispatch."
                ),
            )
        else:
            theme.insight_box(
                "R3 vs. R2 Scarcity Signal Retention (ERAA 36-Weather-Year Model)",
                (
                    f"Under ACM's published 8 Oct draft R3 window weights (0 / 0.31 / 0.48 / 0.65 / 1.00), R3 shifts "
                    f"{(asum['hh_r2_share'] - asum['hh_r3_share']) * 100:.1f} pp "
                    "of small-user cost from households onto commercial/SME profiles, while retaining only "
                    f"{ev_ret:.1f}% of the R2 scarcity signal for evening-avoiding EV load and {hp_ret:.1f}% "
                    f"for daytime-shifted heat pumps (vs {bat_ret:.1f}% for battery storage). Large users remain on R2."
                ),
                tone="warning",
            )

    # ================================================================== SECTION 2: FLEX EXPLORER
    theme.section_header(
        "Section 2",
        "Interactive Flex-Contract Break-Even Explorer",
        "Slide annual curtailment hours from a 4 h/yr (average, not a cap) scarcity-only contract to the 1,314 h/yr TDTR85 transport right to see which assets fit.",
    )

    flex = db.flex_contract_data()
    anchors = flex["anchors"]
    net_cone = float(flex["net_cone_eur_mw_yr"])

    sel_hours = int(st.slider(
        "Annual curtailment duration (hours per year)",
        min_value=4,
        max_value=1314,
        value=4,
        step=1,
        key="ff_curtail_hours",
        help="4 h/yr (average, not a cap) = scarcity-only adequacy contract. ~1,310 h/yr (15% of hours) = existing TDTR85 non-firm transport right.",
    ))

    sel_breakeven = net_cone / float(sel_hours)
    fit_asset, fit_desc = _asset_fit_label(sel_breakeven)

    fk1, fk2, fk3 = st.columns(3)
    with fk1:
        theme.kpi_card(
            "Break-Even Interruption Value",
            f"EUR {sel_breakeven:,.0f}/MWh",
            f"At {sel_hours:,} h/yr curtailment against Net CONE (EUR {net_cone:,.0f}/MW/yr).",
            accent="coral" if sel_hours <= 20 else ("cyan" if sel_hours <= 400 else "emerald"),
        )
    with fk2:
        theme.kpi_card(
            "Best-Fit Asset Class",
            fit_asset,
            fit_desc,
            accent="navy",
        )
    with fk3:
        theme.kpi_card(
            "Scarcity-Only vs. TDTR85 Gap",
            f"~{int(anchors['ratio_multiple'])}x",
            (
                f"~EUR {anchors['tdtr85_breakeven_eur_mwh']:.0f}/MWh at 1,310 h/yr (TDTR85) vs "
                f"EUR {anchors['scarcity_breakeven_low_eur_mwh']:,.0f}-{anchors['scarcity_breakeven_high_eur_mwh']:,.0f}/MWh at 4 h/yr (average, not a cap)."
            ),
            accent="amber",
        )

    theme.chart_header(
        "Flex-Contract Break-Even Value vs. Curtailment Hours (Log-Log)",
        "Compare TDTR85 (~1,310 h/yr, ~EUR 46/MWh) against a scarcity-only contract (~4 h/yr, average, not a cap, ~EUR 14,000/MWh).",
    )
    fig_flex = _build_flex_breakeven_figure(flex, sel_hours)
    st.plotly_chart(fig_flex, width="stretch", config=theme.PLOTLY_CONFIG)

    if not tech:
        theme.insight_box(
            "Key takeaway: congestion contracts and adequacy contracts serve different assets",
            (
                "The existing Dutch non-firm transport right (TDTR85, up to 15% of hours or ~1,310 h/yr) is a grid "
                "congestion tool. It fits industrial DSR and e-boilers with low interruption costs (~EUR 46/MWh break-even). "
                "Data centres can only participate economically in a scarcity-only adequacy contract (~4 h/yr, average, not a cap, "
                "EUR 13,800-14,700/MWh break-even), which does not yet exist in the Netherlands."
            ),
            tone="positive",
        )
    else:
        with st.expander("Technical deep-dive: C2 data-centre firmness options & Bal Art. 4.54 note", expanded=False):
            c2 = flex["c2_options"]
            c2_disp = c2[(c2["case"] == "coordinated") & (c2["design"] == "sloped")][
                ["variant", "bid_rule", "level", "consumer_saving_cisaf", "dc_cost", "system_saving_cisaf"]
            ].rename(
                columns={
                    "variant": "Firmness option",
                    "bid_rule": "Bid rule",
                    "level": "Adoption level",
                    "consumer_saving_cisaf": "Consumer saving (EUR M/yr)",
                    "dc_cost": "Paid by DCs (EUR M/yr)",
                    "system_saving_cisaf": "System saving (EUR M/yr)",
                }
            )
            st.dataframe(
                c2_disp,
                hide_index=True,
                width="stretch",
                column_config={
                    "Adoption level": st.column_config.NumberColumn(format="%.2f"),
                    "Consumer saving (EUR M/yr)": st.column_config.NumberColumn(format="%.1f"),
                    "Paid by DCs (EUR M/yr)": st.column_config.NumberColumn(format="%.1f"),
                    "System saving (EUR M/yr)": st.column_config.NumberColumn(format="%.1f"),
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
        "Primary Data Sources & Model Scope",
        "All modelled values trace directly to public datasets and precomputed CSV outputs in results/.",
    )

    with st.expander("View primary data sources and model scope", expanded=False):
        st.markdown(
            """
            **Primary public data sources**
            - **TenneT MVZ 2026** (*Monitor Voorzieningszekerheid 2026* & `EVA - Detailed` datasets): Dutch capacity adequacy scenarios
              (Coordinated and Only-NL added-capacity runs), fleet derating factors, gas-plant income profiles, and 1:1 flat-load identity (fn. 20).
              MVZ high is our modelling assumption; the Minister decides the reliability scenario on ACM's proposal.
            - **PBL KEV 2026** (*Klimaat- en Energieverkenning 2026*): 2030 Dutch data-centre demand benchmark
              (`56 [29-70] PJ` = `15.6 [8.1-19.4] TWh`, p. 112) and 2030 household electricity base (`82 [72-92] PJ` = `22.8 TWh`, p. 107).
            - **ENTSO-E ERAA 2025, SDAC & ACER**: 36 historical climate years, ERAA net CONE (60.2 kEUR/MW/yr), VoLL (68.9 kEUR/MWh),
              SDAC price cap (4,000 EUR/MWh base; 6,500 EUR/MWh MVZ p. 85 sensitivity), and consistent ACER NL Gas OCGT CONE
              (`956.41 EUR/kW`, FOM `31.39`, WACC `3.53%` real, 30 yr -> net CONE `77.4 kEUR/MW/yr`).
            - **ACM 8 Oct Draft Tariff Structure & MFFBAS / ElaadNL**: Published R3 winter time-of-use tariff weights
              (`0 / 0.31 / 0.48 / 0.65 / 1.00`), sector load profiles, and EV / heat-pump flexibility curves.
            - **JAO Core Flow-Based Market Coupling (FBMC)**: Empirical 2024-2026 winter commercial import headroom
              (`maxNetPos`, `netPos`, `shadowPrices`) cross-check.
            - **CBS StatLine**: Measured Dutch data-centre electricity consumption (2018-2025, 5.7 TWh in 2025).
            - **Staatscourant 2024, 23594**: Time-duration-linked transport right (TDTR85, up to 15% non-firm hours).
            """
        )

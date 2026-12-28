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
    "other small users": "Other small users",
    "industry": "Industry",
    "data centres": "Data centres",
}

ALLOCATION_RULES: list[tuple[str, str]] = [
    ("Planned (90% R2 + 10% R0)", "Scarcity rule (90/10)"),
    ("R3", "Small users on ACM windows (R3)"),
    ("R2 combined", "All on scarce hours (R2)"),
    ("R0 per kWh", "Per kWh (R0)"),
]

FLEX_DISPLAY: dict[str, str] = {
    "Smart EV charging (evening-avoiding)": "Car charging<br>outside the evening",
    "Flexible heat pump (daytime-shifted)": "Heat pump shifted<br>to the day",
    "Storage dispatch (battery)": "Home battery",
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

    tech = theme.is_technical()
    bar_rows = [
        ("R0 per kWh", "Electricity use (R0)"),
        ("R3", "ACM windows (R3)"),
        ("Planned (90% R2 + 10% R0)", "Scarcity rule (90/10)"),
        ("R2 combined", "All on scarce hours (R2)"),
    ] if tech else [
        ("R0 per kWh", "Share of electricity use"),
        ("R3", "Bill: homes by fixed time slots"),
        ("Planned (90% R2 + 10% R0)", "Bill: in the scarcest hours"),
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
            text=[(f"{v:.1f}%" if sec == "households" and k == "R3" else f"{v:.0f}%") if v >= 11.0 else "" for v, (k, _) in zip(vals, bar_rows)],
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
        name="Kept",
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
        name="Lost",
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
        x_title="",
    )
    fig.update_layout(
        margin=dict(l=16, r=24, t=16, b=82),
        legend=dict(orientation="h", yanchor="top", y=-0.28, xanchor="left", x=0.0),
    )
    fig.update_xaxes(range=[0.0, 100.0], ticksuffix="%", automargin=True)
    return fig


def _build_flex_breakeven_figure(
    flex: dict[str, object],
    selected_hours: float,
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
        name="Break-even (net CONE / hours)" if theme.is_technical() else "The limit",
        line=dict(color=theme.NAVY, width=3.0),
        hovertemplate="Curtailment: %{x:,.0f} h/yr<br>Break-even value: EUR %{y:,.0f}/MWh<extra></extra>",
    ))

    # Anchor 1: scarcity-only adequacy contract (hypothetical, about 4 h/yr on average)
    fig.add_trace(go.Scatter(
        x=[scar_h],
        y=[scar_mid],
        mode="markers",
        name="Shortage-only contract (does not exist yet)",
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
        text=f"<b>Shortage-only contract (does not exist yet)</b><br>EUR {scar_lo:,.0f}-{scar_hi:,.0f}/MWh",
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
        name="Existing transport right (TDTR85)" if theme.is_technical() else "Today's grid contract, at its maximum",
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
        text=("<b>TDTR85, if used for adequacy</b>" if theme.is_technical() else "<b>Today's grid contract</b>") + f"<br>~EUR {tdtr_be:.0f}/MWh",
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
        name=f"Your choice ({selected_hours:,g} hours)",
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
        x_title="Hours switched off per year",
        y_title="EUR per MWh",
    )
    fig.update_layout(
        margin=dict(l=64, r=28, t=20, b=92),
        legend=dict(orientation="h", yanchor="top", y=-0.20, xanchor="left", x=0.0),
    )
    fig.update_xaxes(type="log", range=[np.log10(3.0), np.log10(2150.0)], dtick=1, automargin=True)
    fig.update_yaxes(type="log", range=[np.log10(20.0), np.log10(55000.0)], automargin=True)
    return fig


PLAIN_RULES = {
    "Planned (90% R2 + 10% R0)": "In the scarcest hours",
    "R3": "Homes by fixed time slots",
    "R0 per kWh": "By total use",
}


def _cost_options(hm: dict[str, float], tech: bool) -> list[tuple[str, float]]:
    rows = (
        ("Coordinated, pay-as-cleared", "Neighbours too, one price", hm["coord_pac_meur"]),
        ("Coordinated, pay-as-bid (high)", "Neighbours too, own price (high)", hm["coord_pab_high_meur"]),
        ("Coordinated, pay-as-bid (low)", "Neighbours too, own price (low)", hm["coord_pab_low_meur"]),
        ("Only NL, long contracts, pay-as-cleared", "Netherlands alone, new plants, one price", hm["only_nl_multiyear_pac_meur"]),
        ("Only NL, 1-year, pay-as-cleared", "Netherlands alone, one price", hm["only_nl_1yr_pac_meur"]),
    )
    return [(f"{t if tech else p}: EUR {v:,.0f} " + ("M/yr" if tech else "million"), v) for t, p, v in rows]


def _render_who_pays(hm: dict[str, float], tech: bool) -> None:
    base = db.allocation_data(cost_meur=hm["coord_pac_meur"], dc_twh=hm["model_2030_p50_twh"])["summary"]
    use, low, high = (base[k] * 100 for k in ("hh_energy_share", "hh_r3_share", "hh_planned_share"))
    theme.section_header(
        "Section 1",
        f"Households: {use:.0f}% of Use, 23-27% of Cost" if tech else "Homes Pay More Than Their Share, Factories Less",
        "Design direction of TenneT, the ministry and ACM: at least 90% of the cost on the scarcest 1-5% of hours. We model 90% on loss-of-load "
        "weight (R2) and 10% per kWh." if tech
        else "The plan is to charge the cost when power is scarcest. Choose a way to split the bill and see who pays what.",
    )
    rules = dict(ALLOCATION_RULES) if tech else PLAIN_RULES
    costs = _cost_options(hm, tech)
    with st.container(border=True):
        c1, c2, c3 = st.columns([1.4, 1.9, 1.3])
        with c1:
            rule = str(st.selectbox(
                "Allocation rule" if tech else "How is the bill split?", options=list(rules), format_func=lambda k: rules[k],
                key="ff_alloc_rule",
            ))
        with c2:
            cost_meur = float(costs[int(st.selectbox(
                "Cost to allocate" if tech else "How big is the bill?", options=list(range(len(costs))), format_func=lambda i: costs[i][0], key="ff_cost_choice",
                help="The shares do not depend on this choice. The published direction is pay-as-bid." if tech
                else "The shares stay the same. Only the amounts change. The current plan is 'own price'.",
            ))][1])
        with c3:
            dc_twh = float(st.slider(
                "Data-centre use, CBS definition (TWh)" if tech else "Data-centre use (TWh a year)", min_value=5.7, max_value=20.0,
                step=0.1, key="ff_dc_twh",
                help="The model adds 2.8 TWh to match MVZ's wider 'Datacenters & ICT' category." if tech else "In 2025 it was 5.7. Our low estimate for 2030 is 9.4.",
            ))

    alloc = db.allocation_data(cost_meur=cost_meur, dc_twh=dc_twh)
    sec: pd.DataFrame = alloc["sectors"]
    share = sec.pivot(index="rule", columns="sector", values="share")
    pool = sec.pivot(index="rule", columns="sector", values="cost_meur")
    unit = "M/yr" if tech else "million a year"

    cols = st.columns(4)
    for col, (key, tname, pname, accent) in zip(cols, (
        ("households", "Households", "Homes", "navy"), ("other small users", "Other small users", "Small businesses and others", "cyan"),
        ("industry", "Industry", "Industry", "emerald"), ("data centres", "Data centres", "Data centres", "amber"),
    )):
        s, u = float(share.loc[rule, key]) * 100, float(share.loc["R0 per kWh", key]) * 100
        with col:
            theme.kpi_card(
                tname if tech else pname, f"{s:.1f}% of cost" if tech else (f"{s:.1f}% of the bill" if key == "households" and rule == "R3" else f"{s:.0f}% of the bill"),
                f"EUR {float(pool.loc[rule, key]):,.0f} of {cost_meur:,.0f} {unit}. Uses {u:.0f}% of electricity.", accent=accent,
            )
    st.markdown("<div style='height:0.5rem;'></div>", unsafe_allow_html=True)

    def share_chart() -> None:
        theme.chart_header("Share of Use and of Cost, by Rule" if tech else "Who Pays Under Each Way of Splitting", "Each bar adds up to 100%")
        st.plotly_chart(_build_share_comparison_figure(sec), width="stretch", config=theme.PLOTLY_CONFIG)

    if tech:
        a, b = st.columns([1.2, 1.0])
        with a:
            theme.chart_header(f"Cost Flow: {rules[rule]}", f"EUR {cost_meur:,.0f} M/yr by sector")
            st.plotly_chart(_build_sankey_figure(sec, rule, rules[rule], cost_meur), width="stretch", config=theme.PLOTLY_CONFIG)
        with b:
            share_chart()
        theme.notes([
            "**Our reading of the rule.** The published text says at least 90%, and is still in the design phase. The 10% per kWh is our choice.",
            "**Hour count:** the published rule is the scarcest 1-5% of hours. Our R2 weight falls almost entirely in about 50 hours a year (0.6%). 90% on the "
            "tightest 100 hours (1.1%) gives 25.2%, on 500 hours (5.7%) 23.2%. R3 is shown without the 10% per kWh.",
            "**R3:** small users pay through ACM's 8 October draft network tariff weights (0 / 0.31 / 0.48 / 0.65 / 1.00). Large users stay on R2. The "
            "cabinet wants small users to pay through that tariff. The grid operators' proposal is still to come.",
            "**Household base:** 22.8 TWh in 2030 (PBL KEV 2026, p. 107).",
        ], label="Method and checks")
    else:
        a, b = st.columns([1.5, 1.0])
        with a:
            share_chart()
        with b:
            theme.insight_box(
                "What this means",
                f"Homes use {use:.0f}% of the electricity. If the bill is charged in the scarcest hours, they pay about 23-{high:.0f}%, depending on how many "
                f"hours count. With fixed times of day, about {low:.1f}%. Factories and data centres pay less than their share, because they use the same amount all day.",
            )
        theme.notes([
            "**The rule is not final.** The government wants homes to pay through the new time-based network tariff. How is still open.",
            "**The more hours count as scarce, the less homes pay.** The chart uses about 50 hours a year. With 100 hours homes pay 25%, with 500 hours 23%.",
        ])


def _render_shifting(hm: dict[str, float], tech: bool) -> None:
    alloc = db.allocation_data(cost_meur=hm["coord_pac_meur"], dc_twh=hm["model_2030_p50_twh"])
    s = alloc["summary"]
    ev, hp, bat = s["ev_retained_pct"], s["hp_retained_pct"], s["battery_retained_pct"]
    theme.section_header(
        "Section 2",
        f"Fixed Windows Keep {ev:.0f}% of the Capacity-Cost Reward for Smart EV Charging" if tech
        else "Fixed Time Slots Give Homes Little Reward for Shifting Their Use",
        "Capacity-cost part only. R3 (ACM draft windows) against R2 (our scarcity weights)." if tech
        else "Charging a car later than the evening helps when power is scarce. How much of that saving is left if homes pay by fixed time slots "
        "instead of the scarcest hours?",
    )
    a, b = st.columns([1.35, 1.0])
    with a:
        theme.chart_header(
            "Reward Kept Under R3, as a Share of R2" if tech else "How Much of the Saving Is Left",
            "100% = the saving under R2" if tech else "100% = the saving if costs are charged in the scarcest hours",
        )
        st.plotly_chart(_build_peak_distortion_figure(alloc["peak_distortion"]), width="stretch", config=theme.PLOTLY_CONFIG)
    with b:
        theme.insight_box(
            "What this means",
            f"R3 keeps {ev:.1f}% of the R2 reward for EV charging that avoids the evening, {hp:.1f}% for shifted heat pumps and {bat:.1f}% for a home "
            f"battery. It also moves {(s['hh_r2_share'] - s['hh_r3_share']) * 100:.1f} percentage points of cost from households to other small users." if tech
            else f"If homes paid by the scarcest hours, charging a car later would save the full amount. With fixed times of day they keep only about {ev:.0f}% "
            f"of that saving. With a home battery it is about {bat:.0f}%. The reason: the times are set in advance and cannot follow the weather.",
            tone="warning",
        )
    theme.notes([
        "**Capacity cost only.** Savings on the network tariff itself and on energy are not counted.",
        "**Depends on the yardstick.** Against the literal top 100 or 500 hours, EV charging keeps 12% or 21%.",
        "**Our test, not ACM's plan.** ACM's draft weights are for the network tariff. Source: `results/v3_r1_nl_levers.csv`.",
    ] if tech else [
        "**This is only one part of the bill.** Shifting use also saves on the network tariff and on energy. We did not count that.",
        "**This is our test, not a plan by the regulator ACM.** ACM made the time slots for the network tariff, not for this bill.",
    ], label="Method and limits" if tech else "How sure are we?")


def _render_switch_off(hm: dict[str, float], tech: bool) -> None:
    flex, spread = db.flex_contract_data(), db.shortage_spread_data()
    net_cone = float(flex["net_cone_eur_mw_yr"])
    theme.section_header(
        "Section 3",
        "An Interruptible Contract Pays Only for Computing Below the Break-Even Value" if tech else "Should a Data Centre Switch Off in a Shortage?",
        "Net CONE divided by curtailed hours. Assumes a data centre must cover its own load in a shortage, as Ireland asks of large new sites "
        "(CRU/2025236, pp. 60-61, 82). The Netherlands has no such rule." if tech
        else "Suppose a data centre had to take care of itself in a shortage. The Netherlands does not ask this today, but Ireland does for large new "
        "sites. It could pay for backup power, or switch off.",
    )
    hours = float(st.select_slider(
        "Curtailed hours per year" if tech else "Hours switched off in a year",
        options=[4.2, 10, 20, 30, 50, 100, 200, 500, 1000, 1310], key="ff_curtail_hours",
        help="Shortage-only contract: 4.1 to 4.4 h on average in our model. TDTR85: up to 15% of hours, about 1,310." if tech
        else "4.2 is the average for a contract used only in shortages. 1,310 is the most today's grid contract allows.",
    ))
    even = net_cone / hours
    shown = f"{even:,.0f}" if tech or even < 100 else f"{round(even, -3 if even >= 10_000 else -2):,.0f}"
    k1, k2, k3 = st.columns(3)
    with k1:
        theme.kpi_card(
            "Break-even value of lost computing" if tech else "Switching off is cheaper if the lost work is worth less than", f"EUR {shown}/MWh",
            f"Net CONE EUR {net_cone:,.0f}/MW/yr over {hours:,g} h. At 4.1 to 4.4 h: EUR 13,800-14,700." if tech
            else f"For each MWh not used. Backup power costs about EUR 60,000 a year per MW, spread here over {hours:,g} hours.",
            accent="coral" if hours <= 20 else ("cyan" if hours <= 400 else "emerald"),
        )
    with k2:
        theme.kpi_card(
            "Above that value" if tech else "If it is worth more", "Own firm capacity" if tech else "Pay for backup power",
            "Cheaper than losing the computing." if tech else "Losing the work would then cost more than the backup power.", accent="navy",
        )
    with k3:
        theme.kpi_card(
            "Spread of shortage hours" if tech else "4 hours is only an average", f"1 year in {spread['one_in_gt_30h']} above 30 h" if tech
            else f"1 year in {spread['one_in_gt_30h']} is over 30 hours",
            f"LOLE norm: 4 h. TenneT 2030 low-demand run, before capacity is added: mean {spread['mean_h']:.1f} h, {spread['share_zero']:.0%} of years at zero, maximum "
            f"{spread['max_h']:.0f} h. High run: 1 in {spread['high_one_in_gt_30h']}." if tech
            else f"In TenneT's low-demand runs for 2030, {spread['share_zero']:.0%} of years have no shortage and the worst has {spread['max_h']:.0f} hours. "
            "That is before any backup is added.",
            accent="amber",
        )
    theme.chart_header(
        "Break-Even Value by Curtailed Hours (Log Scales)" if tech else "More Hours Off, Lower the Limit",
        "Below the line: curtailment is cheaper. Above it: own firm capacity" if tech else "Below the line, switching off is cheaper. Above it, backup power is cheaper",
    )
    st.plotly_chart(_build_flex_breakeven_figure(flex, hours), width="stretch", config=theme.PLOTLY_CONFIG)

    a, b = st.columns([1.25, 1.0], gap="medium")
    with a:
        st.markdown("**What is computing worth?** " + ("Published values, not converted." if tech else "Nobody has published this for Dutch data centres. These are the closest numbers."))
        st.markdown(
            """
| Per MWh | What it measures | Source |
|---|---|---|
| USD 183 | Computing delayed by 4 hours | Tselentis et al., 2026 |
| about USD 913 | Computing lost while waiting a year for a connection | Tselentis et al., 2026 |
| USD 4,300 to 7,100 | Rent of AI chips, counting chip power only | Mishra et al., 2026 |
| EUR 68,887 | A power cut, average Dutch user | Ecorys and SEO for ACM, 2022 |
| EUR 84,942 | A power cut, Dutch services including IT | Ecorys and SEO for ACM, 2022 |
"""
        )
    with b:
        theme.insight_box(
            "What this means",
            "A shortage-only contract breaks even at about EUR 14,000/MWh (13,800-14,700). It does not exist in the Netherlands. TDTR85 follows grid "
            "capacity, not shortages, so it is not an adequacy product. If it were used as one and all its hours were called, break-even would be about "
            "EUR 46/MWh." if tech
            else "Work that can wait, such as training an AI model, may be worth less than EUR 14,000/MWh. Switching it off a few hours could then pay off. "
            "For banks and hospitals an outage could cost far more than that. The contract for this does not exist yet. Today's grid contract can cut power for up to 1,310 "
            "hours, which only pays below about EUR 46/MWh.",
            tone="positive",
        )
    if tech:
        theme.notes([
            "**Chip rent** is lower per MWh for a whole site, once servers and cooling are counted.",
            "**Willingness to shift is low today.** A Dutch study found no workload shifting now and a potential of a few percent at most (Magnus Energy, 2026).",
            "**Backup generators:** counting existing diesel sets as firm capacity needs a permit change (Bal article 4.54, emergency use under 500 h/yr).",
            "**Politics:** the motion asking new data centres to add no load at peak (Kamerstuk 29023 nr. 739) was held, so it is not policy.",
        ], label="Notes and limits")
        with st.expander("Tables: savings by option, and shortage hours per year", expanded=False):
            st.markdown(
                "**Own firm capacity or a contract** (EUR M/yr, every new site joins, coordinated, later delivery years, `results/v3_c2_firmness.csv`). "
                "Ranges cover two bid rules. A negative saving is a cost. Uses pay-as-cleared pricing and a sloped demand curve, not the published "
                "pay-as-bid direction."
            )
            st.dataframe(flex["c2_summary"], hide_index=True, width="stretch")
            st.markdown("**Shortage hours per simulated year** (MVZ 2026, before capacity is added, `results/shortage_hours_spread.csv`)")
            st.dataframe(spread["table"], hide_index=True, width="stretch", column_config={
                "Mean (h)": st.column_config.NumberColumn(format="%.1f"), "Maximum (h)": st.column_config.NumberColumn(format="%.0f"),
            })
    else:
        theme.notes([
            "**The value of computing is the big unknown.** The published numbers run from under EUR 200 to almost EUR 85,000 per MWh.",
            "**Dutch data centres do not shift work today.** One study expects a few percent at most.",
            "**Some years are far worse than 4 hours.** A real contract would need a clear agreement about that.",
        ])


def _render_sources() -> None:
    theme.section_header("Section 4", "Where the Numbers Come From", "Everything is public. Assumptions without a public source are listed in the report's appendix.")
    with st.expander("Show all sources", expanded=False):
        st.markdown(
            """
| Source | What we use it for |
|---|---|
| TenneT, MVZ 2026 and its datasets | Dutch need with and without neighbours, plant fleet, gas-plant income |
| CBS StatLine | Measured data-centre use, 2018-2025 |
| PBL, KEV 2026 (pp. 107, 112) | Government projections: data centres 15.6 [8.1-19.4] TWh, households 22.8 TWh |
| ENTSO-E, ERAA 2025 | 36 weather scenarios from climate models, plant costs behind net CONE (60.2 kEUR/MW/yr) |
| ACER | Dutch gas-turbine costs (net CONE 77.4), day-ahead price cap (Decision 02/2026) |
| Elia, auction reports 2025 and 2026 | Belgian capacity prices, as an outside check |
| Ecorys and SEO for ACM (2022) | Dutch value of lost load, 68.9 kEUR/MWh |
| ACM, 8 October draft weights | Time slots of the new network tariff (0 / 0.31 / 0.48 / 0.65 / 1.00) |
| MFFBAS and ElaadNL | Load profiles and car-charging patterns |
| JAO | Import room on the Core grid, 2024-2026 |
| Staatscourant 2024, 23594 | The existing time-duration-linked transport right (TDTR85) |

Buying for TenneT's high-demand case is our assumption. The Minister decides, on ACM's proposal.
"""
        )


def render() -> None:
    """Render the Fairness & Flex page."""
    tech = theme.is_technical()
    hm = db.headline_metrics()
    theme.hero_banner(
        kicker="Fairness and flexibility",
        title="Who Pays, and Who Can Switch Off?",
        subtitle="Cost allocation by sector, the reward for shifting under fixed windows, and the break-even value of interruptible contracts." if tech
        else "How the bill is split between homes, businesses and data centres, and when it makes sense to switch off instead of paying.",
        badges=["Rule: 90% scarce hours, 10% per kWh", "R3: ACM draft weights", "Net CONE 60.2"] if tech else ["Totals for the whole country", "The rules are not final"],
    )
    choices = {
        "ff_alloc_rule": "Planned (90% R2 + 10% R0)", "ff_cost_choice": 1, "ff_dc_twh": round(hm["model_2030_p50_twh"], 1), "ff_curtail_hours": 4.2,
    }
    theme.restore_choices("fairness_flex", choices)
    if not tech and st.session_state["ff_alloc_rule"] not in PLAIN_RULES:
        st.session_state["ff_alloc_rule"] = choices["ff_alloc_rule"]  # one rule is only offered in Technical mode
    _render_who_pays(hm, tech)
    _render_shifting(hm, tech)
    _render_switch_off(hm, tech)
    theme.remember_choices("fairness_flex", choices)
    _render_sources()

"""Executive Story (Default landing page for Dashboard v2).

A scannable 5-Act visual scrollytelling experience designed for both a TenneT
Design manager and a non-technical reader. All figures trace to data_bridge.py
and precomputed results/. Strictly zero per-household EUR/yr bill or savings
numbers.
"""
from __future__ import annotations

import plotly.graph_objects as go
import streamlit as st

from app_v2 import data_bridge, theme


def _render_act1_tipping_point(hm: dict[str, float], tech: bool) -> None:
    """Act 1: Interactive 2030 DC demand slider + visual trigger gauge + analogy."""
    theme.section_header(
        1,
        "The Tipping Point: When Does Dutch Capacity Need Return?",
        (
            "Move the slider to test how 2030 Dutch data-centre electricity demand "
            "compares against the 10.8-13.7 TWh zone where a coordinated Dutch need starts to return. 'Coordinated' is "
            "TenneT's run in which other European countries also add capacity (about 12.8 GW). 'Only NL' means only the "
            "Netherlands does."
            if not tech
            else "1:1 flat-load identity (report section 4.4) applied to TenneT's coordinated (0.40 GW) and "
            "only-NL (3.70 GW) runs for 2030, on the CBS 2025 base (5.7 TWh)."
        ),
    )

    dc_twh = st.slider(
        "Test 2030 Dutch data-centre electricity demand, CBS definition (TWh/yr)",
        min_value=5.7,
        max_value=25.0,
        value=round(hm["model_2030_p50_twh"], 1),
        step=0.1,
        key="story_dc_slider",
        help=(
            "CBS measured 5.7 TWh in 2025. Our visible-routes floor median is 9.4 TWh. "
            "PBL KEV 2026 projects 15.6 [8.1-19.4] TWh. MVZ high is 17.2 TWh on this CBS-rebased axis "
            "(20.0 TWh on MVZ's broader 'Datacenters & ICT' definition)."
        ),
    )
    ev = data_bridge.evaluate_demand_point(dc_twh)

    lo = hm["trigger_low_twh"]
    hi = hm["trigger_high_twh"]
    cbs25 = hm["cbs_2025_twh"]
    mod50 = hm["model_2030_p50_twh"]
    bt50 = hm["backtest_2030_p50_twh"]
    mvz_cbs = hm["mvz_high_cbs_equiv_2030_twh"]
    mvz_def = hm["mvz_high_2030_twh"]
    kev_mid = hm["pbl_kev_2030_twh"]
    kev_lo = hm["pbl_kev_2030_low_twh"]
    kev_hi = hm["pbl_kev_2030_high_twh"]

    # Clean visual Threshold Bar / Gauge (generous vertical spacing, zero overlaps)
    fig = go.Figure()
    fig.add_shape(
        type="rect", x0=5.0, x1=lo, y0=0.30, y1=0.68,
        fillcolor="rgba(27, 138, 90, 0.14)", line_width=0,
    )
    fig.add_shape(
        type="rect", x0=lo, x1=hi, y0=0.30, y1=0.68,
        fillcolor="rgba(217, 130, 43, 0.24)", line_width=0,
    )
    fig.add_shape(
        type="rect", x0=hi, x1=25.5, y0=0.30, y1=0.68,
        fillcolor="rgba(217, 78, 78, 0.15)", line_width=0,
    )

    # Zone labels cleanly above bar (y=1.08)
    fig.add_annotation(
        x=(5.0 + lo) / 2.0, y=1.08, text="<b>Below trigger</b>",
        showarrow=False, font=dict(color=theme.EMERALD, size=12),
    )
    fig.add_annotation(
        x=(lo + hi) / 2.0, y=1.08, text=f"<b>Trigger: {lo:.1f}-{hi:.1f} TWh</b>",
        showarrow=False, font=dict(color=theme.AMBER, size=12),
    )
    fig.add_annotation(
        x=(hi + 25.5) / 2.0, y=1.08, text="<b>Coordinated need above zero</b>",
        showarrow=False, font=dict(color=theme.CORAL, size=12),
    )

    # PBL KEV 2026 official projection band (8.1-19.4 TWh, central 15.6 TWh) on its own lower track
    kev_y = -0.22
    fig.add_trace(
        go.Scatter(
            x=[kev_lo, kev_hi],
            y=[kev_y, kev_y],
            mode="lines",
            line=dict(color="#6B46C1", width=4),
            showlegend=False,
            hovertemplate=f"PBL KEV 2026 range: {kev_lo:.1f}-{kev_hi:.1f} TWh (56 [29-70] PJ)<extra></extra>",
        )
    )
    for cap_x in (kev_lo, kev_hi):
        fig.add_shape(
            type="line",
            x0=cap_x, x1=cap_x, y0=kev_y - 0.05, y1=kev_y + 0.05,
            line=dict(color="#6B46C1", width=2.5),
        )
    fig.add_trace(
        go.Scatter(
            x=[kev_mid],
            y=[kev_y],
            mode="markers",
            marker=dict(color="#6B46C1", size=12, symbol="star", line=dict(width=1.2, color="#FFFFFF")),
            showlegend=False,
            hovertemplate=f"PBL KEV 2026 (2030): {kev_mid:.1f} [{kev_lo:.1f}-{kev_hi:.1f}] TWh<extra></extra>",
        )
    )
    fig.add_annotation(
        x=kev_mid,
        y=-0.40,
        showarrow=False,
        xanchor="center",
        text=f"PBL KEV 2026 (government projection): {kev_mid:.1f} [{kev_lo:.1f}-{kev_hi:.1f}] TWh",
        font=dict(size=11, color="#553C9A"),
    )

    # Reference benchmarks on CBS-definition axis with staggered 2-tier leader annotations
    refs = [
        (cbs25, f"CBS 2025: {cbs25:.1f}", theme.SLATE, "square", -8, 22, "right"),
        (mod50, f"Visible-routes floor: {mod50:.1f}", theme.NAVY, "circle", 0, 32, "center"),
        (bt50, f"Back-test P50: {bt50:.1f}", theme.CYAN, "circle-open", 14, 22, "left"),
        (
            mvz_cbs,
            f"MVZ High (CBS-rebased): {mvz_cbs:.1f}",
            theme.CORAL,
            "triangle-up",
            34,
            -26,
            "left",
        ),
    ]
    for rx, rlab, rcol, rsym, ax_off, ay_off, xanc in refs:
        hover_extra = (
            f"<br>(MVZ's own 'Datacenters & ICT' definition is {mvz_def:.1f} TWh)"
            if rx == mvz_cbs
            else ""
        )
        fig.add_trace(
            go.Scatter(
                x=[rx],
                y=[0.30],
                mode="markers",
                marker=dict(color=rcol, size=10, symbol=rsym, line=dict(width=1.8, color=rcol)),
                showlegend=False,
                hovertemplate=f"{rlab} TWh{hover_extra}<extra></extra>",
            )
        )
        fig.add_annotation(
            x=rx,
            y=0.30,
            ax=ax_off,
            ay=ay_off,
            arrowhead=0,
            arrowwidth=1,
            arrowcolor=theme.BORDER,
            xanchor=xanc,
            text=rlab,
            font=dict(size=11, color=theme.SLATE),
        )

    # Selected scenario marker centered on bar with boxed callout cleanly below zone labels
    # Use bounded vertical line (y0=0.22..y1=0.74) so it never cuts through text annotations
    sel_color = {
        "below": theme.EMERALD,
        "uncertainty": theme.AMBER,
        "above": theme.CORAL,
    }[str(ev["zone"])]
    fig.add_shape(
        type="line",
        x0=dc_twh, x1=dc_twh, y0=0.22, y1=0.74,
        line=dict(color=sel_color, width=2.2, dash="dash"),
    )
    fig.add_trace(
        go.Scatter(
            x=[dc_twh],
            y=[0.49],
            mode="markers",
            marker=dict(color=sel_color, size=17, symbol="diamond", line=dict(color="#FFFFFF", width=2)),
            showlegend=False,
            hovertemplate=f"Selected 2030 demand: {dc_twh:.1f} TWh/yr<extra></extra>",
        )
    )
    sel_xanchor = "left" if dc_twh < 8.0 else ("right" if dc_twh > 22.0 else "center")
    fig.add_annotation(
        x=dc_twh,
        y=0.86,
        showarrow=False,
        xanchor=sel_xanchor,
        text=f"<b>Selected: {dc_twh:.1f} TWh</b>",
        font=dict(size=12, color=theme.NAVY),
        bgcolor="rgba(255, 255, 255, 0.96)",
        bordercolor=sel_color,
        borderwidth=1.2,
        borderpad=4,
    )

    fig.update_yaxes(visible=False, range=[-0.54, 1.24])
    fig.update_xaxes(range=[2.8, 25.8], dtick=2.5, automargin=True)
    theme.plotly_layout(
        fig,
        title="",
        height=355,
        legend=False,
        x_title="2030 DC electricity demand, CBS definition (TWh/yr)",
    )
    fig.update_layout(margin=dict(l=20, r=24, t=16, b=46))
    theme.chart_header(
        "2030 Dutch Data-Centre Demand (CBS Axis) vs. Coordinated Capacity Trigger",
        (
            "Trigger band (10.8-13.7 TWh) on CBS basis; MVZ High is 17.2 TWh CBS-rebased "
            "(20.0 TWh on MVZ's broader 'Datacenters & ICT' definition); PBL KEV 2026 is 15.6 [8.1-19.4] TWh"
        ),
    )
    st.plotly_chart(fig, config=theme.PLOTLY_CONFIG, width="stretch")

    col_left, col_right = st.columns([1.15, 1.0], gap="medium")
    with col_left:
        tone = {"below": "positive", "uncertainty": "warning", "above": "alert"}[str(ev["zone"])]
        c0 = float(ev["coord_need_ict0_gw"])
        c25 = float(ev["coord_need_ict25_gw"])
        nl_gw = float(ev["only_nl_need_gw"])
        if ev["zone"] == "below":
            body = (
                f"At {dc_twh:.1f} TWh/yr, Dutch demand stays below both ends of the 10.8-13.7 TWh trigger "
                f"(arithmetic on TenneT's 2030 high-demand run). So the coordinated Dutch need is zero here, as long as "
                f"neighbours add about 12.8 GW. The margin is smaller than the uncertainty (our rough estimate: at least "
                f"+/-4 TWh). The 9.4 TWh starting point is our floor, not a forecast: on PBL's central projection of "
                f"15.6 TWh the need does return. If only the Netherlands "
                f"adds capacity (Only NL), the 2030 need is about {nl_gw:.2f} GW here, against "
                f"{hm['only_nl_need_mvz_high_2030_gw']:.2f} GW at MVZ high: 1 MW less flat load means 1 MW less firm "
                f"capacity. So it stays large even at lower demand."
            )
        elif ev["zone"] == "uncertainty":
            body = (
                f"At {dc_twh:.1f} TWh/yr, demand sits inside the 10.8-13.7 TWh uncertainty zone "
                f"(arithmetic on TenneT's 2030 high-demand run; the level also depends on the 2025 base and MVZ sampling "
                f"uncertainty). Coordinated Dutch need is 0.00 GW if none of MVZ's 'Datacenters & ICT' growth is ICT, "
                f"or {c25:.2f} GW if 25% is ICT. Only-NL need in 2030 is about {nl_gw:.2f} GW."
            )
        else:
            body = (
                f"At {dc_twh:.1f} TWh/yr, demand clears the trigger (10.8-13.7 TWh; "
                f"arithmetic on TenneT's 2030 high-demand run; the level also depends on the 2025 base and MVZ sampling "
                f"uncertainty) under both ICT splits. "
                f"Coordinated Dutch firm capacity need is {c0:.2f} to {c25:.2f} GW, and Only-NL need in 2030 reaches "
                f"about {nl_gw:.2f} GW."
            )
        theme.insight_box(str(ev["zone_label"]), body, tone=tone)

    with col_right:
        delta_gw = float(ev["delta_gw_flat"])
        turbines_added = delta_gw * 1000.0 / 400.0
        nl_share = float(ev["nl_share_pct"])
        theme.analogy_box(
            "What this scale means in plain English",
            f"{dc_twh:.1f} TWh/yr equals roughly {nl_share:.1f}% of today's total Dutch electricity consumption "
            f"(about 120 TWh/yr). Compared with CBS 2025 (5.7 TWh), that adds {float(ev['delta_vs_2025_twh']):.1f} TWh "
            f"or {delta_gw:.2f} GW of round-the-clock load, about the output of {turbines_added:.1f} gas power "
            f"stations of 400 MW running non-stop.",
        )

    if tech:
        with st.expander("Technical notes: 1:1 identity, trigger caveats & definition boundary", expanded=False):
            st.markdown(
                f"- **Trigger derivation (`results/v3_cbs_trigger.csv`):** 2030 CBS-measured trigger is "
                f"**{lo:.2f} TWh** (25% ICT share of MVZ 'Datacenters & ICT' growth) to **{hi:.2f} TWh** (0% ICT share). "
                f"This band is **arithmetic on TenneT's 2030 high-demand run**, the only 2030 scenario with a published "
                f"added-capacity run. It assumes about 12.8 GW is added abroad and keeps every other sector at TenneT's high "
                f"scenario; with lower demand elsewhere the need would return later. The level depends on the 2025 base "
                f"(**15.4 TWh** if the 2023 base gap is held constant), ICT share (**9.8 TWh** at 33% ICT), and MVZ "
                f"Monte Carlo sampling uncertainty (our rough estimate: at least +/-4 TWh).\n"
                f"- **CBS vs. MVZ definitions, PBL KEV 2026 & contracted-capacity case:** The x-axis uses CBS StatLine's "
                f"data-centre definition (5.7 TWh in 2025). Rebased to CBS 2025, MVZ high growth reaches **{mvz_cbs:.1f} TWh** "
                f"(0% ICT), whereas MVZ's own broader 'Datacenters & ICT' series reaches **{mvz_def:.1f} TWh** (from ~8.5 TWh "
                f"in 2025). PBL KEV 2026 (p. 112) projects **56 [29-70] PJ = {kev_mid:.1f} [{kev_lo:.1f}-{kev_hi:.1f}] TWh** "
                f"in 2030. A second contracted-capacity sensitivity (`results/dc_demand_sweeps.csv`, 4 GW contracted in 2026) "
                f"yields **10.6 TWh** (or **9.9 TWh** with 36-51% used share) alongside the **9.4 TWh** visible-routes floor.\n"
                f"- **1:1 flat-load identity (Tindemans et al., 2019; our proof in report section 4.4):** 1 MW of flat "
                f"8,760 h/yr load needs 1 MW of perfectly firm capacity, under both NTC and flow-based coupling. MVZ 2026 "
                f"footnote 20 defines firm capacity as always available. Only-NL need moves from 3.70 to about 2.81 GW "
                f"for 2030, or from 3.64 to 2.79 GW for delivery year 2029-30 (the brief's numbers).\n"
                f"- **2030 against the 2029-30 auction:** the band is for calendar 2030. TenneT published no run for the delivery "
                f"year. With interpolated demand and the 0.40 GW unchanged it would be 10.4 to 13.1 TWh.\n"
                f"- **Monte Carlo crossing rate (`results/v3_backtest_corrected.csv`):** The **9.4 TWh visible-routes floor** "
                f"(not an unqualified forecast) crosses the trigger in 6% of draws at 25% ICT (0% at 0% ICT). Scaled by "
                f"the 9-pair historical CBS back-test ratio (P50 **{bt50:.1f} TWh**), it crosses in **80%** of draws at "
                f"25% ICT and **21%** at 0% ICT."
            )


def _render_act2_design_choices(hm: dict[str, float], tech: bool) -> None:
    """Act 2: Coordinated vs Only-NL (1-yr Y-1) + Pricing rule & bid-shading waterfall."""
    theme.section_header(
        2,
        "Auction Rules and Bidding Can Matter as Much as Demand",
        (
            "The published design direction (July 2026, still in the design phase) is pay-as-bid, with a price cap for "
            "existing plants (IPC) and an exemption for plants that prove higher costs. For the first three delivery years all "
            "capacity is bought one year ahead (Y-1). Pay-as-cleared, where every plant gets the same price, is shown to compare."
            if not tech
            else "Published direction (July 2026, design phase): pay-as-bid, IPC with proven-cost exemption, 100% at Y-1 for the "
            "first three delivery years. Pay-as-cleared is a comparison. DY 2029-30 outcomes (IPC 30 kEUR/MW/yr, 30% symmetric mothballing, MVZ high volume) "
            "across coordination regimes, contract length, pricing rules, and bid shading."
        ),
    )

    show_multiyear = st.toggle(
        "Also show Only NL with long contracts, so new plants can be built",
        value=False,
        key="story_multiyear_toggle",
    )

    col_left, col_right = st.columns([1.15, 1.0], gap="medium")

    with col_left:
        # Left chart: Horizontal bars prevent label collisions across 5-7 scenarios
        categories = [
            "Coordinated (Pay-as-Bid, low end)",
            "Coordinated (Pay-as-Bid, high end)",
            "Coordinated (Pay-as-Cleared)",
            "Only NL, 1-year (Pay-as-Bid)",
            "Only NL, 1-year (Pay-as-Cleared)",
        ]
        vals = [
            hm["coord_pab_low_meur"],
            hm["coord_pab_high_meur"],
            hm["coord_pac_meur"],
            hm["only_nl_1yr_pab_high_meur"],
            hm["only_nl_1yr_pac_meur"],
        ]
        colors = [theme.CYAN, theme.NAVY, theme.SLATE, theme.AMBER, theme.CORAL]
        labels = [
            f"EUR {hm['coord_pab_low_meur']:.0f} M",
            f"EUR {hm['coord_pab_high_meur']:.0f} M",
            f"EUR {hm['coord_pac_meur']:.0f} M",
            f"EUR {hm['only_nl_1yr_pab_low_meur']:.0f}-{hm['only_nl_1yr_pab_high_meur']:.0f} M<br>(1.64 GW short)",
            f"EUR {hm['only_nl_1yr_pac_meur']:,.0f} M<br>(1.64 GW short)",
        ]
        text_pos = ["outside", "outside", "outside", "outside", "inside"]

        if show_multiyear:
            categories.extend([
                "Only NL, long contracts (Pay-as-Bid)",
                "Only NL, long contracts (Pay-as-Cleared)",
            ])
            vals.extend([
                hm["only_nl_multiyear_pab_high_meur"],
                hm["only_nl_multiyear_pac_meur"],
            ])
            colors.extend([theme.EMERALD, "#2B6CB0"])
            labels.extend([
                f"EUR {hm['only_nl_multiyear_pab_low_meur']:.0f}-{hm['only_nl_multiyear_pab_high_meur']:.0f} M (no shortfall)",
                f"EUR {hm['only_nl_multiyear_pac_meur']:,.0f} M (no shortfall)",
            ])
            text_pos.extend(["outside", "inside"])

        fig_cmp = go.Figure(
            go.Bar(
                y=categories,
                x=vals,
                orientation="h",
                marker_color=colors,
                text=labels,
                textposition=text_pos,
                insidetextanchor="middle",
                cliponaxis=False,
                hovertemplate="%{y}<br>Annual auction cost: EUR %{x:,.0f} M/yr<extra></extra>",
            )
        )
        fig_cmp.update_yaxes(autorange="reversed", automargin=True)
        fig_cmp.update_xaxes(range=[0, max(vals) * 1.58], automargin=True)
        theme.plotly_layout(
            fig_cmp,
            title="",
            height=405 if show_multiyear else 365,
            legend=False,
            x_title="Annual auction cost (EUR M/yr)",
        )
        fig_cmp.update_layout(margin=dict(l=16, r=32, t=18, b=44))
        theme.chart_header(
            "2029-30 Y-1 Auction Cost: Coordinated vs. Only NL",
            "Annual cost, EUR M/yr. With 1-year contracts, Only NL also leaves 1.64 GW unfilled",
        )
        st.plotly_chart(fig_cmp, config=theme.PLOTLY_CONFIG, width="stretch")

    with col_right:
        # Right chart: Waterfall of pricing rule & bid shading (Coordinated), one bid rule throughout
        base_cost = hm["coord_default_cost_meur"]
        shade_step = hm["coord_default_shaded_meur"] - base_cost
        rule_step = hm["coord_pac_meur"] - hm["coord_default_shaded_meur"]
        pac_total = hm["coord_pac_meur"]

        fig_wf = go.Figure(
            go.Waterfall(
                orientation="v",
                measure=["absolute", "relative", "relative", "total"],
                x=[
                    "Pay-as-Bid<br>(cost-based)",
                    "Bid shading<br>behaviour",
                    "Remaining<br>rule gap",
                    "Pay-as-Cleared<br>(uniform)",
                ],
                y=[base_cost, shade_step, rule_step, pac_total],
                text=[
                    f"EUR {base_cost:.0f} M",
                    f"+EUR {shade_step:.0f} M",
                    f"+EUR {rule_step:.0f} M",
                    f"EUR {pac_total:.0f} M",
                ],
                textposition="outside",
                cliponaxis=False,
                connector=dict(line=dict(color=theme.BORDER, width=1.5)),
                increasing=dict(marker=dict(color=theme.AMBER)),
                totals=dict(marker=dict(color=theme.NAVY)),
                hovertemplate="%{x}<br>EUR %{y:,.0f} M/yr<extra></extra>",
            )
        )
        fig_wf.update_yaxes(range=[0, pac_total * 1.28], automargin=True)
        fig_wf.update_xaxes(automargin=True)
        theme.plotly_layout(
            fig_wf,
            title="",
            height=405 if show_multiyear else 365,
            legend=False,
            y_title="Annual cost (EUR M/yr)",
        )
        fig_wf.update_layout(margin=dict(l=20, r=20, t=18, b=48))
        theme.chart_header(
            "Coordinated Case: From Pay-as-Bid to Pay-as-Cleared",
            (
                f"Same volume, default bid rule, rounded. With Belgian-calibrated bids the steps are "
                f"{hm['coord_belgian_cost_meur']:.0f}, +{hm['shading_swing_low_meur']:.0f}, "
                f"+{hm['pricing_swing_shaded_low_meur']:.0f}, {hm['coord_pac_meur']:.0f}"
            ),
        )
        st.plotly_chart(fig_wf, config=theme.PLOTLY_CONFIG, width="stretch")

    if not tech:
        theme.insight_box(
            "Key takeaway: what matters depends on the case",
            f"If only the Netherlands adds capacity, contract length matters most. On a 1-year contract bought one year "
            f"ahead, new plants are assumed not to be built, so {hm['only_nl_1yr_shortfall_gw']:.2f} GW is missing. "
            f"We value that at EUR {hm['only_nl_1yr_shortfall_value_meur']:.0f} M/yr, a low estimate because it assumes only 4 "
            f"shortage hours a year. Under pay-as-cleared the price "
            f"then goes to its cap of {hm['global_cap_keur_mw_yr']:.1f} kEUR/MW and the auction costs EUR "
            f"{hm['only_nl_1yr_pac_meur']:,.0f} M/yr, against EUR {hm['only_nl_1yr_pab_low_meur']:.0f}-"
            f"{hm['only_nl_1yr_pab_high_meur']:.0f} M/yr under pay-as-bid. TenneT itself calls the Only-NL need 'very "
            f"likely an overestimate' (MVZ 2026, p. 62). In the coordinated case, how plants bid matters most: "
            f"pay-as-cleared (EUR {hm['coord_pac_meur']:.0f} M/yr, or {hm['coord_pac_sweep_low_meur']:.0f} to "
            f"{hm['coord_pac_sweep_high_meur']:.0f} across closing-gas income) costs EUR "
            f"{hm['pricing_swing_cost_low_meur']:.0f}-{hm['pricing_swing_max_meur']:.0f} M/yr more if plants bid their "
            f"costs, but only EUR {hm['pricing_swing_shaded_low_meur']:.0f}-{hm['pricing_swing_shaded_high_meur']:.0f} M/yr "
            f"more if they shade. By comparison, sizing to our demand floor instead of MVZ high saves EUR "
            f"{hm['sizing_saving_pab_low_meur']:.0f}-{hm['sizing_saving_pab_high_meur']:.0f} M/yr under pay-as-bid. "
            f"Buying for MVZ high is our assumption: the Minister decides, on ACM's proposal.",
            tone="info",
        )
    else:
        with st.expander("Technical notes: Y-1 bankability, IPC 30, EVA income & ACER Dutch CONE", expanded=False):
            st.markdown(
                f"- **Source & scenario assumption (`results/dd_costs.csv`):** DY 2029-30 Y-1 procurement, 30% symmetric "
                f"mothballing, IPC = {hm['default_ipc_keur_mw_yr']:.0f} kEUR/MW/yr, global cap = {hm['global_cap_keur_mw_yr']:.1f} kEUR/MW/yr, "
                f"ERAA net CONE = {hm['net_cone_keur_mw_yr']:.1f} kEUR/MW/yr. **MVZ high is our modelling assumption** "
                f"(the Minister decides the scenario on ACM's proposal, TenneT 18 Nov slides, slide 12; MVZ 2026 p. 62 "
                f"notes the Only-NL figure is 'very likely an overestimate').\n"
                f"- **Only-NL 1-yr Y-1 shortfall & 1.3 GW closing-gas sensitivity:** {hm['only_nl_1yr_shortfall_gw']:.2f} GW "
                f"unserved (valued at EUR {hm['only_nl_1yr_shortfall_value_meur']:.0f} M/yr at 4 h x VoLL of {hm['voll_keur_mwh']:.1f} kEUR/MWh). "
                f"If only 1.3 GW of closing gas can still be kept (our case: the fall in the gas fleet from 2028 to 2030 in MVZ "
                f"Table B3-2, p. 80), the shortfall rises to **2.6-2.9 GW** (2.88 GW at 30% mothballing). Long contracts are "
                f"priced at a gas turbine's net CONE. TenneT's sounding board material caps contracts at 8 years for fossil and "
                f"15 years for new non-fossil plants, so a real gas turbine could need a higher price.\n"
                f"- **Pricing, shading & TenneT EVA gas-plant income/fixed costs:** Coordinated pay-as-cleared is "
                f"**EUR {hm['coord_pac_meur']:.0f} M ({hm['coord_pac_sweep_low_meur']:.0f} to {hm['coord_pac_sweep_high_meur']:.0f} M/yr)** "
                f"over the closing-gas income sweep. Varying TenneT's MVZ 2026 `EVA - Detailed` gas-plant income (50% low to "
                f"70-100% central) jointly with EVA fixed costs (39.7 / 53.4 / 67.1 kEUR/MW) and closing-gas income (0-50%) "
                f"widens pay-as-cleared to **EUR {hm['coord_pac_sweep_low_meur']:.0f} to {hm['coord_pac_eva_high_meur']:,.0f} M/yr** "
                f"across 31 cases (`results/eva_gas_income_sensitivity.csv`). The EUR {hm['pricing_swing_shaded_low_meur']:.0f}-"
                f"{hm['pricing_swing_shaded_high_meur']:.0f} M/yr gap between pay-as-cleared and shaded pay-as-bid exists "
                f"only because IPC 30 sits below the 34.8 kEUR/MW closing-gas bid (gap = 0 at cap >= 34.8).\n"
                f"- **ACER consistent Dutch CONE sensitivity (`956.41 EUR/kW`, `results/dutch_cone_sensitivity.csv`):** Using "
                f"consistent ACER NL Gas OCGT parameters (CAPEX 956.41 EUR/kW, FOM 31.39, WACC 3.53% real, 30 yr -> Net CONE "
                f"**77.4 kEUR/MW/yr** vs ERAA 60.2) raises Only-NL pay-as-cleared costs to **EUR 1,396 M/yr** (multi-year) "
                f"and **EUR 1,904 M/yr** (1-yr cap), while leaving Coordinated unchanged."
            )


def _render_act3_who_pays(hm: dict[str, float], tech: bool) -> None:
    """Act 3: Side-by-side proportional visual of electricity use vs CRM cost (EUR M/yr pools)."""
    theme.section_header(
        3,
        "Who Uses Electricity vs. Who Pays",
        (
            "The design direction of TenneT, the ministry and ACM, following the EU state-aid rules (CISAF), puts at least 90% "
            "of the cost on the scarcest hours. We spread the other 10% per kWh. The cabinet wants small users to pay through "
            "ACM's new time-based network tariff. How is still open, so we show households both ways. "
            "Because households use a larger share of electricity on dark winter evenings, their share of cost "
            "rises above their share of annual electricity use."
            if not tech
            else "Sector cost pools (EUR M/yr) and shares on a EUR 514 M/yr coordinated pay-as-cleared reference. The shares "
            "are the same under pay-as-bid; the pools scale with the cost (results/allocation_group_shares.csv)."
        ),
    )

    alloc = data_bridge.allocation_data(cost_meur=hm["coord_pac_meur"], dc_twh=hm["model_2030_p50_twh"])
    sec_df = alloc["sectors"]

    rule_map = [
        ("R0 per kWh", "Electricity Use<br>(Flat kWh)"),
        ("R3", "Small users on<br>ACM windows (R3)"),
        ("Planned (90% R2 + 10% R0)", "Scarcity rule<br>(90/10)"),
    ]
    sector_order = [
        ("households", "Households"),
        ("other small users", "SME & Commercial"),
        ("industry", "Industry"),
        ("data centres", "Data Centres"),
    ]

    fig_alloc = go.Figure()
    for sec_key, sec_label in sector_order:
        y_vals = []
        custom_meur = []
        txt_vals = []
        for r_key, _ in rule_map:
            row = sec_df[(sec_df["rule"] == r_key) & (sec_df["sector"] == sec_key)].iloc[0]
            pct = float(row["share"]) * 100.0
            meur = float(row["cost_meur"])
            y_vals.append(pct)
            custom_meur.append(meur)
            if pct >= 18.0:
                txt_vals.append(f"{pct:.0f}%<br>(EUR {meur:.0f} M)")
            elif pct >= 10.0:
                txt_vals.append(f"{pct:.0f}% ({meur:.0f}M)")
            elif pct >= 6.0:
                txt_vals.append(f"{pct:.0f}%")
            else:
                txt_vals.append("")

        fig_alloc.add_trace(
            go.Bar(
                name=sec_label,
                x=[lbl for _, lbl in rule_map],
                y=y_vals,
                marker_color=theme.SECTOR_COLORS[sec_key],
                text=txt_vals,
                textposition="inside",
                insidetextanchor="middle",
                textfont=dict(color="#FFFFFF", size=11),
                customdata=custom_meur,
                hovertemplate=(
                    f"<b>{sec_label}</b><br>"
                    "Share: %{y:.1f}%<br>"
                    "Sector pool (on EUR 514 M ref): EUR %{customdata:,.0f} M/yr<extra></extra>"
                ),
            )
        )

    fig_alloc.update_layout(barmode="stack", bargap=0.35, uniformtext=dict(minsize=10, mode="hide"))
    fig_alloc.update_yaxes(range=[0, 102], ticksuffix="%", automargin=True)
    fig_alloc.update_xaxes(tickangle=0, automargin=True)
    theme.plotly_layout(
        fig_alloc,
        title="",
        height=410,
        legend=True,
        y_title="Share of national total (%)",
    )
    fig_alloc.update_layout(
        margin=dict(l=20, r=20, t=18, b=105),
        legend=dict(orientation="h", yanchor="top", y=-0.28, xanchor="left", x=0.0),
    )

    c1, c2 = st.columns([1.45, 1.0], gap="medium")
    with c1:
        theme.chart_header(
            "Electricity Use vs. Capacity Cost Share",
            "Sector shares (%) and EUR M/yr pools on EUR 514 M coordinated reference",
        )
        st.plotly_chart(fig_alloc, config=theme.PLOTLY_CONFIG, width="stretch")
    with c2:
        hh_e = alloc["summary"]["hh_energy_share"] * 100.0
        hh_r3 = alloc["summary"]["hh_r3_share"] * 100.0
        hh_pl = alloc["summary"]["hh_planned_share"] * 100.0
        hh_e_meur = hm["coord_pac_meur"] * alloc["summary"]["hh_energy_share"]
        hh_r3_meur = hm["coord_pac_meur"] * alloc["summary"]["hh_r3_share"]
        hh_pl_meur = hm["coord_pac_meur"] * alloc["summary"]["hh_planned_share"]

        theme.kpi_card(
            "Household Sector Share",
            f"{hh_e:.0f}% use -> {hh_r3:.1f}-{hh_pl:.0f}% cost",
            f"On a EUR {hm['coord_pac_meur']:.0f} M/yr auction, the national household pool moves from "
            f"EUR {hh_e_meur:.0f} M/yr (flat kWh) to EUR {hh_r3_meur:.0f}-{hh_pl_meur:.0f} M/yr. The low end is if "
            f"households pay through ACM's draft tariff windows. EUR {hm['coord_pac_meur']:.0f} M is the pay-as-cleared case; "
            f"under pay-as-bid the scarcity rule would give EUR "
            f"{hm['coord_pab_low_meur'] * hh_pl / 100:.0f}-{hm['coord_pab_high_meur'] * hh_pl / 100:.0f} M/yr.",
            accent="navy",
        )
        st.markdown("<div style='height:0.65rem;'></div>", unsafe_allow_html=True)
        theme.analogy_box(
            "Why does this shift happen?",
            "Factories and data centres draw power steadily 24 hours a day. Households draw a much higher "
            "share between 17:00 and 22:00 on cold, windless winter evenings, when the system is often tightest.",
        )

    if tech:
        with st.expander("Technical notes: sector pool breakdown (EUR M/yr)", expanded=False):
            piv_share = sec_df.pivot(index="rule", columns="sector", values="share") * 100.0
            piv_meur = sec_df.pivot(index="rule", columns="sector", values="cost_meur")
            st.markdown("**Sector shares (%) across allocation rules**")
            st.dataframe(piv_share.round(1), width="stretch")
            st.markdown(f"**Sector pools (EUR M/yr on EUR {hm['coord_pac_meur']:.0f} M/yr coordinated pay-as-cleared reference)**")
            st.dataframe(piv_meur.round(1), width="stretch")


def _render_act4_flex_gap(hm: dict[str, float], tech: bool) -> None:
    """Act 4: the existing transport right against a hypothetical scarcity-only contract."""
    theme.section_header(
        4,
        "4 Hours vs. 1,310 Hours: Two Very Different Contracts",
        (
            "The existing time-duration-linked transport right (TDTR85) allows up to about 1,310 hours of curtailment a "
            "year, to manage grid congestion. A contract used only when the country is short of power would be called "
            "about 4 hours a year on average. That is an average, not a cap."
            if not tech
            else "The existing TDTR85 transport right (a congestion product, up to 15% of hours) against a hypothetical "
            "scarcity-only adequacy contract (about 4 h/yr, a long-run average and not a cap), both priced at net CONE "
            "(60,194 EUR/MW/yr)."
        ),
    )

    flex = data_bridge.flex_contract_data()
    spread = data_bridge.shortage_spread_data()
    anc = flex["anchors"]
    tdtr_h = anc["tdtr85_hours_yr"]
    scar_h = anc["scarcity_hours_yr"]
    tdtr_be = anc["tdtr85_breakeven_eur_mwh"]
    scar_mid = (anc["scarcity_breakeven_low_eur_mwh"] + anc["scarcity_breakeven_high_eur_mwh"]) / 2.0
    mult = anc["ratio_multiple"]

    c_left, c_right = st.columns(2, gap="medium")

    with c_left:
        fig_hrs = go.Figure(
            go.Bar(
                y=["Existing TDTR85<br>(non-firm right)", "Scarcity-only<br>(adequacy product)"],
                x=[tdtr_h, scar_h],
                orientation="h",
                marker_color=[theme.CORAL, theme.EMERALD],
                text=[f"up to {tdtr_h:,.0f} h/yr (~55 days)", f"about {scar_h:.0f} h/yr on average"],
                textposition=["inside", "outside"],
                insidetextanchor="middle",
                textfont=dict(size=12),
                cliponaxis=False,
                hovertemplate="%{y}<br>Curtailment exposure: %{x:,.0f} hours/yr<extra></extra>",
            )
        )
        fig_hrs.update_yaxes(autorange="reversed", automargin=True)
        fig_hrs.update_xaxes(range=[0, tdtr_h * 1.15], automargin=True)
        theme.plotly_layout(
            fig_hrs,
            title="",
            height=245,
            legend=False,
            x_title="Hours per year",
        )
        fig_hrs.update_layout(margin=dict(l=16, r=28, t=16, b=44))
        theme.chart_header(
            "Curtailment Hours per Year",
            "Yearly maximum for the transport right, long-run average for the scarcity contract",
        )
        st.plotly_chart(fig_hrs, config=theme.PLOTLY_CONFIG, width="stretch")

    with c_right:
        fig_be = go.Figure(
            go.Bar(
                y=["Existing TDTR85<br>(~1,310 h/yr)", "Scarcity-only<br>(~4 h/yr)"],
                x=[tdtr_be, scar_mid],
                orientation="h",
                marker_color=[theme.AMBER, theme.NAVY],
                text=[
                    f"~EUR {tdtr_be:,.0f}/MWh",
                    f"~EUR {anc['scarcity_breakeven_low_eur_mwh']/1000:.1f}k-{anc['scarcity_breakeven_high_eur_mwh']/1000:.1f}k/MWh (~{mult}x)",
                ],
                textposition=["outside", "inside"],
                insidetextanchor="middle",
                textfont=dict(size=12),
                cliponaxis=False,
                hovertemplate="%{y}<br>Break-even value: EUR %{x:,.0f}/MWh<extra></extra>",
            )
        )
        fig_be.update_yaxes(autorange="reversed", automargin=True)
        fig_be.update_xaxes(type="log", range=[1.0, 4.55], automargin=True)
        theme.plotly_layout(
            fig_be,
            title="",
            height=245,
            legend=False,
            x_title="Break-even value (EUR/MWh, log)",
        )
        fig_be.update_layout(margin=dict(l=16, r=28, t=16, b=44))
        theme.chart_header(
            "Break-Even Value of Curtailed Load",
            "Log scale comparing TDTR85 (~EUR 46/MWh) vs. scarcity-only (~EUR 14k/MWh)",
        )
        st.plotly_chart(fig_be, config=theme.PLOTLY_CONFIG, width="stretch")

    theme.analogy_box(
        "What this means for Dutch data centres",
        f"Break-even here means: the most a MWh of lost computing can be worth before building or buying firm capacity "
        f"(net CONE) is the cheaper choice. If a data centre used the existing transport right as its adequacy product, "
        f"break-even would be about EUR {tdtr_be:.0f}/MWh, if all 1,310 hours were used. With a "
        f"scarcity-only contract it would be about EUR 14,000/MWh ({anc['scarcity_breakeven_low_eur_mwh']:,.0f} to "
        f"{anc['scarcity_breakeven_high_eur_mwh']:,.0f}). No such contract exists in the Netherlands today. Bad years "
        f"would be much worse than the average: in TenneT's 2030 low-demand run, before capacity is added (mean "
        f"{spread['mean_h']:.1f} hours), {spread['share_zero']:.0%} of simulated years have no shortage, but 1 in "
        f"{spread['one_in_gt_30h']} has more than 30 hours (1 in {spread['high_one_in_gt_30h']} in the high-demand run). With "
        f"enough capacity to meet the 4-hour norm there would be fewer.",
    )

    if tech:
        with st.expander("Technical notes: C2 firmness options & break-even arithmetic", expanded=False):
            st.markdown(
                f"- **Arithmetic:** Annual firm capacity replacement cost (Net CONE = EUR {flex['net_cone_eur_mw_yr']:,.0f}/MW/yr) "
                f"divided by annual curtailment hours gives EUR {tdtr_be:.1f}/MWh at 1,314 h/yr vs. "
                f"EUR {anc['scarcity_breakeven_low_eur_mwh']:,.0f}-{anc['scarcity_breakeven_high_eur_mwh']:,.0f}/MWh at 4.1 to 4.4 h/yr.\n"
                f"- **Table (`results/v3_c2_firmness.csv`):** EUR M/yr if every new site joins, coordinated case, later "
                f"delivery years. Negative means a cost. Ranges cover our two bid rules. Calculated with pay-as-cleared pricing "
                f"and a sloped demand curve, not the published pay-as-bid direction."
            )
            st.dataframe(flex["c2_summary"], hide_index=True, width="stretch")


def _render_act5_takeaways(hm: dict[str, float]) -> None:
    """Act 5: 4 open questions for market design with jump buttons to the 3 deep-dive pages."""
    theme.section_header(
        5,
        "Four Open Questions for Market Design",
        "Where further public evidence or design clarity would move the numbers most. Each card links to the interactive lab.",
    )

    pages = st.session_state.get("_v2_pages", {})

    r1c1, r1c2 = st.columns(2, gap="medium")
    with r1c1, st.container(border=True, height="stretch"):
        st.markdown(theme.badge_pill("1. Forecast Transparency", "cyan"), unsafe_allow_html=True)
        st.markdown("#### Could the 'Datacenters & ICT' split be shared or published?")
        st.markdown(
            "Whether a coordinated Dutch capacity need returns in 2030 depends largely on a split that is "
            "not public: how much of MVZ's 'Datacenters & ICT' growth is ICT. Knowing it would narrow the "
            "10.8-13.7 TWh trigger band directly."
        )
        if st.button("Explore Demand & Grid Reality", key="jump_demand_grid", width="stretch"):
            if "demand_grid" in pages:
                st.switch_page(pages["demand_grid"])

    with r1c2, st.container(border=True, height="stretch"):
        st.markdown(theme.badge_pill("2. Contract Bankability", "coral"), unsafe_allow_html=True)
        st.markdown("#### Can new capacity or cross-border entry clear at Y-1?")
        st.markdown(
            "If the Netherlands acts alone with 1-year contracts at Y-1, we assume no new plants, so 1.64 GW is "
            "missing and pay-as-cleared costs EUR 1,481 M/yr at the price cap. In our model long contracts remove that "
            "shortfall. So would 2.5 GW of cross-border entry, but only on top of the imports already in TenneT's run."
        )
        if st.button("Open the Auction Lab", key="jump_auction_1", width="stretch"):
            if "auction_lab" in pages:
                st.switch_page(pages["auction_lab"])

    st.markdown("<div style='height:0.5rem;'></div>", unsafe_allow_html=True)

    r2c1, r2c2 = st.columns(2, gap="medium")
    with r2c1, st.container(border=True, height="stretch"):
        st.markdown(theme.badge_pill("3. Auction Pricing Rule", "amber"), unsafe_allow_html=True)
        st.markdown("#### How far would bidders shade under pay-as-bid?")
        st.markdown(
            "Pay-as-bid costs up to EUR 290 M/yr less if plants bid their going-forward costs, "
            "but if they shade up toward the expected clearing price, the gap to pay-as-cleared (EUR 514 M/yr; "
            "343 to 686 across closing-gas income) falls to EUR 64-69 M/yr."
        )
        if st.button("Test Pricing Rules in Auction Lab", key="jump_auction_2", width="stretch"):
            if "auction_lab" in pages:
                st.switch_page(pages["auction_lab"])

    with r2c2, st.container(border=True, height="stretch"):
        st.markdown(theme.badge_pill("4. Fairness & Flexibility", "emerald"), unsafe_allow_html=True)
        st.markdown("#### How should peak allocation and scarcity flexibility fit together?")
        hh_use_pct = hm["hh_energy_share"] * 100.0
        hh_r3_pct = hm["hh_cost_share_r3"] * 100.0
        hh_pl_pct = hm["hh_cost_share_planned"] * 100.0
        st.markdown(
            f"Households use about {hh_use_pct:.0f}% of electricity. Charging on scarce hours raises their share of the cost to "
            f"about {hh_pl_pct:.0f}%, or {hh_r3_pct:.1f}% if they pay through ACM's draft tariff windows. Meanwhile, "
            f"a contract called only in shortages (about 4 h/yr on average) breaks even around EUR 14,000/MWh, "
            f"against about EUR 46/MWh if the existing transport right were used for adequacy."
        )
        if st.button("Explore Fairness & Flex Contracts", key="jump_fairness_flex", width="stretch"):
            if "fairness_flex" in pages:
                st.switch_page(pages["fairness_flex"])


def render() -> None:
    """Render the default Executive Story landing page."""
    hm = data_bridge.headline_metrics()
    tech = theme.is_technical()

    theme.hero_banner(
        kicker="Dutch Capacity Mechanism (2029-30) | Executive Story",
        title="How Data-Centre Growth and Auction Design Shape Dutch Power Reliability",
        subtitle=(
            "A clear visual guide to the Netherlands' first 2029-30 capacity auction. Explore when "
            "data-centre growth triggers a Dutch capacity need, why auction rules can move annual costs "
            "as much as demand forecasts, who pays across sectors, and why flexibility contract design matters."
            if not tech
            else "Systemic market-design analysis of TenneT's DY 2029-30 Y-1 capacity mechanism "
            "(TenneT MVZ 2026, ERAA 2025, CBS StatLine, PBL KEV 2026, ACM draft network tariffs). "
            "All monetary figures are systemic (EUR M/yr or EUR/MWh)."
        ),
        badges=[
            "DY 2029-30 Y-1 Auction",
            "10,000 Monte Carlo Draws",
            "Systemic Metrics (EUR M/yr & GW)",
        ],
    )

    # 3 Big-Number KPI Cards (EUR M/yr and GW only - zero per-household EUR/yr)
    k1, k2, k3 = st.columns(3, gap="medium")
    with k1:
        theme.kpi_card(
            label="Coordinated Trigger Band (2030)",
            value=f"{hm['trigger_low_twh']:.1f}-{hm['trigger_high_twh']:.1f} TWh",
            subtext=(
                f"What this means: with everything else as in TenneT's high run, a coordinated Dutch need starts to return "
                f"at about 1.9 to 2.4 times the {hm['cbs_2025_twh']:.1f} TWh of 2025. It reaches {hm['coord_need_gw']:.2f} GW at "
                f"14.3 to 17.2 TWh. PBL's central projection is 15.6."
            ),
            accent="cyan",
        )
    with k2:
        theme.kpi_card(
            label="Stress Case: Only NL, 1-Year Contracts",
            value=f"EUR {hm['only_nl_1yr_pac_meur']:,.0f} M/yr, {hm['only_nl_1yr_shortfall_gw']:.2f} GW short",
            subtext=(
                f"Not the proposed design. If only the Netherlands adds capacity and no new plant is built, "
                f"{hm['only_nl_1yr_shortfall_gw']:.2f} GW is missing. This is the cost under pay-as-cleared, at the "
                f"{hm['global_cap_keur_mw_yr']:.1f} kEUR/MW price cap. Pay-as-bid, the published direction, costs EUR "
                f"{hm['only_nl_1yr_pab_low_meur']:.0f}-{hm['only_nl_1yr_pab_high_meur']:.0f} M/yr, equally short. TenneT calls "
                f"this need very likely an overestimate."
            ),
            accent="coral",
        )
    with k3:
        theme.kpi_card(
            label="Pricing & Bid-Shading Swing",
            value=f"Up to EUR {hm['pricing_swing_max_meur']:.0f} M/yr",
            subtext=(
                f"What this means: Coordinated auction cost moves from EUR {hm['coord_pab_low_meur']:.0f}-"
                f"{hm['coord_pab_high_meur']:.0f} M/yr (pay-as-bid) to EUR {hm['coord_pac_meur']:.0f} M/yr "
                f"(pay-as-cleared) on the same capacity. If plants shade their bids, the gap is only EUR "
                f"{hm['pricing_swing_shaded_low_meur']:.0f}-{hm['pricing_swing_shaded_high_meur']:.0f} M/yr."
            ),
            accent="amber",
        )

    _render_act1_tipping_point(hm, tech)
    _render_act2_design_choices(hm, tech)
    _render_act3_who_pays(hm, tech)
    _render_act4_flex_gap(hm, tech)
    _render_act5_takeaways(hm)

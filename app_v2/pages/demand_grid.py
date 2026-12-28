"""Demand & Grid Reality page for Dashboard v2.

Combines:
1. Interactive 10,000-path Monte Carlo demand fan chart + 2030 scenario presets.
2. When the tightest hours fall, over the 36 ERAA 2025 weather scenarios (timing only, no LOLE levels).
3. Empirical JAO Core FBMC winter cross-border check (clearly badged Exploratory
   with honest caveats).
"""
from __future__ import annotations

import numpy as np
import plotly.graph_objects as go
import streamlit as st

from app_v2 import data_bridge, theme


def _render_demand_fan_section(tech: bool) -> None:
    """Section 1: Scenario preset selector + 10,000-path Monte Carlo fan chart."""
    theme.section_header(
        "Section 1",
        "2030 Dutch Data-Centre Demand: 10,000 Monte Carlo Paths",
        (
            "Pick a 2030 demand case to see how often our model crosses the 10.8-13.7 TWh trigger band, where a "
            "coordinated capacity need starts to return (0.40 GW at MVZ high). These are shares of model draws, not real-world odds."
            if not tech
            else "10,000-draw Monte Carlo floor built from public connection queues and CBS StatLine history "
            "(2018-2025), compared against back-test correction and TenneT MVZ 2026 paths."
        ),
    )

    dp = data_bridge.demand_paths_data(extra_mw=0, ict_share=0.0)
    presets = dp["scenario_presets"]
    preset_names = list(presets.keys())

    c_sel, c_tog = st.columns([2.6, 1.0], gap="medium")
    with c_sel:
        selected_name = st.radio(
            "Test a 2030 Scenario",
            options=preset_names,
            index=0,
            horizontal=True,
            key="dg_scenario_preset",
        )
    with c_tog:
        show_2035 = st.toggle(
            "Show 2031-2035 (queue outside the congested areas)",
            value=False,
            key="dg_show_2035",
        )

    sel = presets[selected_name]
    lo_t = float(dp["trigger_low_twh"])
    hi_t = float(dp["trigger_high_twh"])

    k1, k2, k3 = st.columns(3, gap="medium")
    with k1:
        theme.kpi_card(
            label="Selected 2030 Median (P50)",
            value=f"{float(sel['dc_2030_twh']):.1f} TWh/yr",
            subtext=f"P10 to P90 range: {float(sel['p10_twh']):.1f} to {float(sel['p90_twh']):.1f} TWh/yr.",
            accent="navy",
        )
    with k2:
        p25 = float(sel["prob_cross_ict25"])
        theme.kpi_card(
            label=f"Draws Above {lo_t:.1f} TWh (25% ICT)",
            value=theme.fmt_pct(p25, 0),
            subtext="Share of model draws where the coordinated need returns, if 25% of MVZ's growth is ICT.",
            accent="amber" if 0.15 <= p25 <= 0.75 else ("coral" if p25 > 0.75 else "emerald"),
        )
    with k3:
        p0 = float(sel["prob_cross_ict0"])
        theme.kpi_card(
            label=f"Draws Above {hi_t:.1f} TWh (0% ICT)",
            value=theme.fmt_pct(p0, 0),
            subtext="Share of model draws where the coordinated need returns, if none of MVZ's growth is ICT.",
            accent="amber" if 0.15 <= p0 <= 0.75 else ("coral" if p0 > 0.75 else "emerald"),
        )

    st.markdown("<div style='height:0.5rem;'></div>", unsafe_allow_html=True)

    fan = dp["fan"]
    cbs = dp["cbs_history"]
    mvz = dp["mvz_paths"]
    bt = dp["backtest"]
    last_year = 2035 if show_2035 else 2030

    fig = go.Figure()

    # Highlighted 10.8-13.7 TWh trigger band
    fig.add_hrect(
        y0=lo_t,
        y1=hi_t,
        fillcolor="rgba(217, 130, 43, 0.16)",
        line_width=0,
        layer="below",
    )
    fig.add_hline(y=lo_t, line=dict(color=theme.AMBER, width=1.2, dash="dot"))
    fig.add_hline(y=hi_t, line=dict(color=theme.AMBER, width=1.2, dash="dot"))
    fig.add_annotation(
        x=2018.2,
        y=(lo_t + hi_t) / 2.0,
        xanchor="left",
        showarrow=False,
        text=f"<b>Coordinated trigger band: {lo_t:.1f}-{hi_t:.1f} TWh (2030)</b>",
        font=dict(color="#92400E", size=12),
        bgcolor="rgba(255, 251, 235, 0.85)",
    )

    # Optional 2031-2035 queue scenario
    if show_2035:
        sc = dp["scenario_2035"]
        fig.add_vrect(x0=2030.5, x1=2035.4, fillcolor="rgba(100, 116, 139, 0.08)", line_width=0, layer="below")
        fig.add_annotation(
            x=2033.0, y=0.98, yref="paper", text="Scenario: queue outside congested areas",
            showarrow=False, font=dict(color=theme.MUTED, size=12),
        )
        fig.add_trace(
            go.Scatter(
                x=np.r_[sc.year, sc.year[::-1]],
                y=np.r_[sc.p90, sc.p10[::-1]],
                fill="toself",
                mode="lines",
                line_width=0,
                fillcolor="rgba(100, 116, 139, 0.16)",
                name="2031-2035 scenario P10-P90 (4 to 6 year lead time)",
                hoverinfo="skip",
            )
        )
        fig.add_trace(
            go.Scatter(
                x=sc.year,
                y=sc.p50,
                mode="lines",
                line=dict(color=theme.SLATE, width=2, dash="dash"),
                name="2031-2035 scenario P50",
                hovertemplate="%{x}: %{y:.1f} TWh (scenario P50)<extra></extra>",
            )
        )

    # Visible routes Monte Carlo fan (P10-P90 and P25-P75)
    yrs = fan.year.to_numpy()
    fig.add_trace(
        go.Scatter(
            x=np.r_[yrs, yrs[::-1]],
            y=np.r_[fan.p90, fan.p10[::-1]],
            fill="toself",
            mode="lines",
            line_width=0,
            fillcolor="rgba(0, 166, 214, 0.18)",
            name="Visible-routes floor P10-P90 (10,000 draws)",
            hoverinfo="skip",
        )
    )
    fig.add_trace(
        go.Scatter(
            x=np.r_[yrs, yrs[::-1]],
            y=np.r_[fan.p75, fan.p25[::-1]],
            fill="toself",
            mode="lines",
            line_width=0,
            fillcolor="rgba(0, 166, 214, 0.32)",
            name="Visible-routes floor P25-P75",
            showlegend=False,
            hoverinfo="skip",
        )
    )
    fig.add_trace(
        go.Scatter(
            x=yrs,
            y=fan.p50,
            mode="lines",
            line=dict(color=theme.NAVY, width=3),
            name="Visible-routes floor P50 (9.4 TWh in 2030)",
            customdata=np.c_[fan.p10, fan.p90],
            hovertemplate="%{x}: Floor P50 %{y:.1f} TWh (P10 %{customdata[0]:.1f}, P90 %{customdata[1]:.1f})<extra></extra>",
        )
    )

    # CBS historical anchor (2018-2025)
    fig.add_trace(
        go.Scatter(
            x=cbs.year,
            y=cbs.twh,
            mode="lines+markers",
            line=dict(color=theme.INK, width=2),
            marker=dict(color=theme.INK, size=8),
            name="CBS measured (2018-2025)",
            hovertemplate="CBS %{x}: %{y:.2f} TWh<extra></extra>",
        )
    )
    cbs_2025 = float(cbs[cbs.year == 2025].twh.iloc[0])
    fig.add_annotation(
        x=2025,
        y=cbs_2025,
        ax=-52,
        ay=-36,
        arrowhead=2,
        arrowcolor=theme.INK,
        text=f"<b>CBS 2025 anchor: {cbs_2025:.1f} TWh</b>",
        font=dict(color=theme.INK, size=12),
        bgcolor="rgba(255, 255, 255, 0.88)",
    )

    # MVZ high and low reference paths (explicitly CBS-rebased growth onto CBS 2025 anchor)
    mvz_def_2030 = float(dp["mvz_high_mvz_def_twh"])
    for sc_key, sc_label, col in (
        ("high", "MVZ 2026 High (CBS-rebased: 17.2 in 2030)", theme.CORAL),
        ("low", "MVZ 2026 Low (CBS-rebased: 13.1 in 2030)", theme.AMBER),
    ):
        pth = mvz[(mvz.scenario == sc_key) & (mvz.year <= last_year) & (mvz.year >= 2025)]
        extra_note = (
            f"<br>(MVZ's own 'Datacenters & ICT' definition is {mvz_def_2030:.1f} TWh in 2030)"
            if sc_key == "high"
            else ""
        )
        fig.add_trace(
            go.Scatter(
                x=pth.year,
                y=pth.twh,
                mode="lines+markers",
                line=dict(color=col, width=1.6, dash="dot"),
                marker=dict(size=8, color=col),
                name=sc_label,
                hovertemplate=f"{sc_label} %{{x}}: %{{y:.1f}} TWh{extra_note}<extra></extra>",
            )
        )

    # PBL KEV 2026 benchmark marker + uncertainty band in 2030 (15.6 [8.1-19.4] TWh)
    kev = dp["pbl_kev_2030"]
    fig.add_trace(
        go.Scatter(
            x=[2029.85],
            y=[float(kev["mid"])],
            mode="markers",
            name=f"PBL KEV 2026 ({float(kev['mid']):.1f} [{float(kev['low']):.1f}-{float(kev['high']):.1f}] TWh)",
            marker=dict(color="#6B46C1", size=13, symbol="star", line=dict(color="#FFFFFF", width=1.5)),
            error_y=dict(
                type="data",
                symmetric=False,
                array=[float(kev["high"]) - float(kev["mid"])],
                arrayminus=[float(kev["mid"]) - float(kev["low"])],
                color="#6B46C1",
                thickness=2.5,
                width=6,
            ),
            hovertemplate=(
                "<b>PBL KEV 2026 (2030, p. 112)</b><br>"
                f"Central: {float(kev['mid']):.1f} TWh (56 PJ)<br>"
                f"Range: {float(kev['low']):.1f}-{float(kev['high']):.1f} TWh (29-70 PJ)<extra></extra>"
            ),
        )
    )

    # Selected scenario 2030 marker with P10-P90 range
    fig.add_trace(
        go.Scatter(
            x=[2030.15],
            y=[float(sel["dc_2030_twh"])],
            mode="markers",
            name=f"Selected: {selected_name}",
            marker=dict(color=theme.EMERALD, size=15, symbol="diamond", line=dict(color="#FFFFFF", width=2)),
            error_y=dict(
                type="data",
                symmetric=False,
                array=[float(sel["p90_twh"]) - float(sel["dc_2030_twh"])],
                arrayminus=[float(sel["dc_2030_twh"]) - float(sel["p10_twh"])],
                color=theme.EMERALD,
                thickness=3,
                width=6,
            ),
            hovertemplate=(
                f"<b>{selected_name} (2030)</b><br>"
                f"P50: {float(sel['dc_2030_twh']):.1f} TWh<br>"
                f"P10-P90: {float(sel['p10_twh']):.1f}-{float(sel['p90_twh']):.1f} TWh<extra></extra>"
            ),
        )
    )

    fig.update_xaxes(dtick=1, range=[2017.6, last_year + 0.8], automargin=True)
    fig.update_yaxes(rangemode="tozero", automargin=True)
    theme.plotly_layout(
        fig,
        title="",
        height=485,
        legend=True,
        x_title="Year",
        y_title="Demand, CBS definition (TWh/yr)",
    )
    fig.update_layout(
        margin=dict(l=20, r=24, t=22, b=112),
        legend=dict(orientation="h", yanchor="top", y=-0.18, xanchor="left", x=0.0),
    )
    theme.chart_header(
        "Dutch Data-Centre Electricity Demand Paths (2018 to 2030+, CBS Definition)",
        (
            "Visible-routes floor (9.4 TWh P50), PBL KEV 2026 (15.6 [8.1-19.4] TWh), and CBS-rebased MVZ paths "
            "(MVZ High = 17.2 TWh CBS-rebased vs. 20.0 TWh on MVZ's broader 'Datacenters & ICT' definition)"
        ),
    )
    st.plotly_chart(fig, config=theme.PLOTLY_CONFIG, width="stretch")

    theme.insight_box(
        f"Scenario takeaway: {selected_name}",
        str(sel["note"])
        + f" {p25:.0%} of draws are above {lo_t:.1f} TWh (25% ICT share) and {p0:.0%} are above {hi_t:.1f} TWh (0% ICT share). "
        f"For comparison, the government's projection (PBL KEV 2026) is 15.6 TWh, above the band, so on that path the need "
        f"returns. With 4 GW of contracted capacity in 2026 our model gives 9.9 to 10.6 TWh. "
        f"Caveat: the {lo_t:.1f}-{hi_t:.1f} TWh trigger is arithmetic on TenneT's 2030 high-demand run; its level is "
        f"sensitive to the 2025 base (15.4 TWh if the 2023 base gap is held constant), ICT share (9.8 TWh at 33% ICT), "
        f"and MVZ sampling uncertainty (our rough estimate: at least +/-4 TWh).",
        tone="info",
    )

    if tech:
        with st.expander("Technical notes: Monte Carlo floor, contracted-capacity case, PBL KEV 2026 & definitions", expanded=False):
            st.markdown(
                f"- **Visible-routes floor median (2030):** {bt['published_p50']:.2f} TWh (strictly a visible-routes "
                f"floor from public queues, not an unqualified forecast).\n"
                f"- **Contracted-capacity sensitivity (`results/dc_demand_sweeps.csv`):** Adding a second case with "
                f"4 GW contracted in 2026 yields **10.6 TWh** (base utilisation) or **9.9 TWh** (36-51% used share) in 2030.\n"
                f"- **Back-test-corrected median (2030):** {bt['p50']:.2f} TWh "
                f"(P10 {bt['p10']:.2f} TWh, P90 {bt['p90']:.2f} TWh). Based on 9 pairs of past CBS years, mean error -25.3%, range "
                f"-11.3% to -46.0%. It probably over-corrects, because the back-test leaves out new sites while the model adds them.\n"
                f"- **PBL KEV 2026 benchmark (2030, p. 112):** 56 [29-70] PJ = **15.6 [8.1-19.4] TWh**.\n"
                f"- **Trigger sensitivities (`results/v3_cbs_trigger.csv`):** 10.8-13.7 TWh (25%-0% ICT), "
                f"**9.8 TWh** at 33% ICT share, and **15.4 TWh** if the 2023 base gap is held constant.\n"
                f"- **CBS vs. MVZ definition:** All series on this chart are on the CBS data-centre definition "
                f"(5.7 TWh in 2025). MVZ High adds +11.5 TWh growth to reach 17.2 TWh on this CBS axis; on MVZ's own "
                f"broader 'Datacenters & ICT' definition (8.5 TWh in 2025), MVZ High is 20.0 TWh.\n"
                f"- **Sources:** `results/dash_dc_fan.csv`, `results/dash_mvz_paths.csv`, `results/dc_demand_sweeps.csv`, "
                f"`results/v3_backtest_corrected.csv`, `results/v3_cbs_trigger.csv`, CBS StatLine, PBL KEV 2026."
            )
            st.dataframe(fan, hide_index=True, width="stretch")


def _render_scarcity_timing_section(tech: bool) -> None:
    """Section 2: when the tightest hours fall (timing only)."""
    theme.section_header(
        "Section 2",
        "When the Tightest Hours Fall",
        (
            "Across 36 weather scenarios, nearly all of the tightest hours in the Netherlands and its neighbours fall "
            "between October and March, and about half to 60% fall in the evening."
            if not tech
            else "Hours with the highest residual load (demand minus wind and solar), summed over NL, BE, DE, GB and DK, for "
            "the 36 ERAA 2025 weather scenarios (R1 combined). Timing only: capacity needs come from TenneT's own runs."
        ),
    )

    scar = data_bridge.jao_fbmc_data()["scarcity_hours"]

    with st.container():
        sub_s = scar[scar["rule"] == "R1 combined"].copy()
        sub_s["label"] = [f"Tightest {int(r.top_n)}<br>hours a year" for _, r in sub_s.iterrows()]
        fig_s = go.Figure()
        fig_s.add_trace(
            go.Bar(
                name="Winter (Oct-Mar)",
                x=sub_s["label"],
                y=sub_s["share_oct_mar"] * 100.0,
                marker_color=theme.NAVY,
                text=[f"{v * 100:.0f}%" for v in sub_s["share_oct_mar"]],
                textposition="outside",
                cliponaxis=False,
                hovertemplate="%{x}<br>Winter (Oct-Mar): %{y:.1f}%<extra></extra>",
            )
        )
        fig_s.add_trace(
            go.Bar(
                name="Evening (17:00-22:00)",
                x=sub_s["label"],
                y=sub_s["share_17_22h"] * 100.0,
                marker_color=theme.CYAN,
                text=[f"{v * 100:.0f}%" for v in sub_s["share_17_22h"]],
                textposition="outside",
                cliponaxis=False,
                hovertemplate="%{x}<br>Evening (17-22h): %{y:.1f}%<extra></extra>",
            )
        )
        fig_s.add_trace(
            go.Bar(
                name="Morning (07:00-10:00)",
                x=sub_s["label"],
                y=sub_s["share_7_10h"] * 100.0,
                marker_color=theme.AMBER,
                text=[f"{v * 100:.0f}%" for v in sub_s["share_7_10h"]],
                textposition="outside",
                cliponaxis=False,
                hovertemplate="%{x}<br>Morning (07-10h): %{y:.1f}%<extra></extra>",
            )
        )
        fig_s.update_layout(barmode="group", bargap=0.28, bargroupgap=0.08)
        fig_s.update_yaxes(range=[0, 116], ticksuffix="%", automargin=True)
        fig_s.update_xaxes(automargin=True)
        theme.plotly_layout(
            fig_s,
            title="",
            height=375,
            legend=True,
            y_title="Share of tightest hours (%)",
        )
        fig_s.update_layout(
            margin=dict(l=20, r=20, t=20, b=84),
            legend=dict(orientation="h", yanchor="top", y=-0.20, xanchor="left", x=0.0),
        )
        theme.chart_header(
            "Where the Tightest Hours Fall",
            "Share in winter, evening and morning. NL, BE, DE, GB and DK combined, 36 ERAA 2025 weather scenarios",
        )
        st.plotly_chart(fig_s, config=theme.PLOTLY_CONFIG, width="stretch")

    if not tech:
        theme.analogy_box(
            "What this means",
            "The system is tightest in winter, most often in the evening and also in the morning, when demand is high and there "
            "is little or no sun. TenneT's own runs show the same two peaks (MVZ 2026, p. 29). That is why cost rules based on the scarcest hours weigh more on households than on steady users.",
        )
    else:
        with st.expander("Technical notes: tightest-hours data", expanded=False):
            st.markdown(
                "- Source: `results/scarcity_hours_comparison.csv`, rule R1 combined.\n"
                "- The ERAA 2025 weather scenarios come from three climate models (ENTSO-E data note). They are not measured "
                "historical years.\n"
                "- We also built a Netherlands-only adequacy model as a check. It is about seven times too sensitive to added "
                "capacity compared with TenneT's European model, so its shortage levels are not used or shown here. See "
                "report sections 4.5 and 6.2."
            )


def _render_jao_fbmc_section(tech: bool) -> None:
    """Section 3: Empirical JAO Core FBMC winter cross-border check (Exploratory)."""
    theme.section_header(
        "Section 3",
        "Empirical JAO Core Flow-Based Winter Cross-Border Check",
        "How much import the Core grid would have allowed in the 2024-2026 winters. Grid room only: it does not show that "
        "neighbours had power to spare.",
    )

    st.markdown(
        theme.badge_pill("Exploratory: Core commercial grid domain only", "amber"),
        unsafe_allow_html=True,
    )
    st.markdown("<div style='height:0.35rem;'></div>", unsafe_allow_html=True)

    fbmc = data_bridge.jao_fbmc_data()
    hl = fbmc["highlights"]
    summary = fbmc["summary"]
    dunkel = hl["dunkelflaute_realized_imports_gw"]

    # Honest caveats upfront
    dunkel_str = ", ".join(f"{k}: {v:.2f} GW" for k, v in dunkel.items())
    theme.insight_box(
        "Important Exploratory Caveats - Read Before Interpreting",
        f"1. 'Congested' is not 'short of power': a grid shadow price of 50 EUR/MWh or more covers {hl['stressed_hours']:,} of "
        f"{hl['total_winter_hours']:,} sampled winter hours ({hl['stressed_share_pct']:.0f}%), which is routine Core "
        f"grid congestion, not system-wide scarcity (only {hl['importing_hours']:,} hours had "
        f"NL both net importing and congested). "
        f"2. On average the Netherlands exported to the Core region in all three 2024-25 cold or low-wind episodes "
        f"({dunkel_str}). Cables to Norway, Denmark and Great Britain (up to 2.4 GW) are not included. "
        f"3. Import room is the most the Netherlands could import if other countries' positions allowed it. Neighbours that "
        f"are short at the same time compete for the same grid. For comparison, TenneT's 2030 runs have on average 2.7 to "
        f"3.7 GW of net import in Dutch shortage hours, over all borders (MVZ 2026, Table 4-3). "
        f"4. The sample is 122 days in six chosen windows, not full winters, and not the 2029-30 grid. The three figures "
        f"below leave out Nov-Dec 2026, when import room was more than double ({hl['latest_p10_gw']:.1f}-"
        f"{hl['latest_p50_gw']:.1f} GW) for a reason we have not established.",
        tone="warning",
    )

    k1, k2, k3 = st.columns(3, gap="medium")
    with k1:
        theme.kpi_card(
            label="Import Room, NL Importing & Congested",
            value=f"{hl['p10_import_headroom_gw']:.2f}-{hl['p50_import_headroom_gw']:.2f} GW",
            subtext=f"P10 to P50 of the largest import the Core grid allowed (-minNL), {hl['importing_hours_earlier']:,} hours in the 2024-25 and 2025-26 samples.",
            accent="cyan",
        )
    with k2:
        theme.kpi_card(
            label="Hours With Room for 2.5 GW",
            value=f"{hl['share_ge_2_5_gw_pct']:.1f}%",
            subtext="Share of the hours with NL importing and the grid congested.",
            accent="emerald",
        )
    with k3:
        theme.kpi_card(
            label="Hours With Room for 3.7 GW",
            value=f"{hl['share_ge_3_7_gw_pct']:.1f}%",
            subtext="Same hours. In the other hours the Core grid alone would limit imports below 3.7 GW.",
            accent="amber",
        )

    st.markdown("<div style='height:0.5rem;'></div>", unsafe_allow_html=True)

    c_left, c_right = st.columns([1.45, 1.0], gap="medium")

    with c_left:
        short_map = {
            "All winter hours (2024-2026)": "All sampled winter hours",
            "Stressed (shadowPrice >= 50 EUR/MWh)": "Congested (>=50 EUR/MWh)",
            "Severe stress (shadowPrice >= 100 EUR/MWh)": "Congested (>=100 EUR/MWh)",
            "NL net importing & stressed": "NL importing & congested",
            "NL >= 2 GW net import & stressed": "NL importing >=2 GW & congested",
            "Nov 2024 Dunkelflaute (Nov 5-8)": "Nov 2024 Dunkelflaute",
            "Dec 2024 Dunkelflaute (Dec 10-14)": "Dec 2024 Dunkelflaute",
            "Jan 2025 Cold Spell (Jan 14-22)": "Jan 2025 Cold Spell",
            "Winter 2025-26 Stressed": "Winter 2025-26 congested",
            "Nov-Dec 2026 Stressed": "Nov-Dec 2026 congested",
        }
        disp_slices = [short_map.get(s, s) for s in summary["slice"]]
        fig_j = go.Figure()
        fig_j.add_trace(
            go.Bar(
                y=disp_slices,
                x=summary["p50_gw"] - summary["p10_gw"],
                base=summary["p10_gw"],
                orientation="h",
                name="P10 to P50 -minNL headroom (GW)",
                marker_color=theme.CYAN,
                opacity=0.65,
                customdata=np.c_[
                    summary["slice"],
                    summary["p10_gw"],
                    summary["p50_gw"],
                    summary["share_ge_2_5_gw"] * 100.0,
                    summary["share_ge_3_7_gw"] * 100.0,
                    summary["n_hours"],
                ],
                hovertemplate=(
                    "<b>%{customdata[0]}</b> (n=%{customdata[5]:.0f} h)<br>"
                    "P10-P50 -minNL: %{customdata[1]:.2f} to %{customdata[2]:.2f} GW<br>"
                    ">= 2.5 GW: %{customdata[3]:.1f}% | >= 3.7 GW: %{customdata[4]:.1f}%<extra></extra>"
                ),
            )
        )
        fig_j.add_trace(
            go.Scatter(
                y=disp_slices,
                x=summary["p50_gw"],
                mode="markers+text",
                name="Median (P50)",
                marker=dict(color=theme.NAVY, size=9),
                text=[f"  {v:.2f} GW" for v in summary["p50_gw"]],
                textposition="middle right",
                cliponaxis=False,
                hoverinfo="skip",
            )
        )
        fig_j.add_vline(x=2.5, line=dict(color=theme.EMERALD, width=1.8, dash="dash"))
        fig_j.add_vline(x=3.7, line=dict(color=theme.CORAL, width=1.8, dash="dot"))
        fig_j.add_annotation(
            x=2.5, y=1.07, yref="paper", xanchor="right", xshift=-4, showarrow=False,
            text="<b>2.5 GW</b>", font=dict(color=theme.EMERALD, size=11),
        )
        fig_j.add_annotation(
            x=3.7, y=1.07, yref="paper", xanchor="left", xshift=4, showarrow=False,
            text="<b>3.7 GW</b>", font=dict(color=theme.CORAL, size=11),
        )
        fig_j.update_yaxes(autorange="reversed", automargin=True)
        fig_j.update_xaxes(range=[0, max(float(summary["p50_gw"].max()) * 1.28, 12.8)], automargin=True)
        theme.plotly_layout(
            fig_j,
            title="",
            height=435,
            legend=True,
            x_title="Grid domain corner -minNL (GW)",
        )
        fig_j.update_layout(
            margin=dict(l=16, r=36, t=46, b=82),
            legend=dict(orientation="h", yanchor="top", y=-0.18, xanchor="left", x=0.0),
        )
        theme.chart_header(
            "Largest Import the Core Grid Allowed (-minNL)",
            "P10 to P50 by type of hour. The rows for all hours include Nov-Dec 2026",
        )
        st.plotly_chart(fig_j, config=theme.PLOTLY_CONFIG, width="stretch")

    with c_right:
        ep_names = list(dunkel.keys())
        ep_short = [
            k.replace(" Dunkelflaute", "<br>Dunkelflaute").replace(" Cold Spell", "<br>Cold Spell")
            for k in ep_names
        ]
        ep_vals = [dunkel[k] for k in ep_names]
        fig_dk = go.Figure(
            go.Bar(
                x=ep_short,
                y=ep_vals,
                marker_color=theme.SLATE,
                text=[f"<b>{v:.2f} GW</b><br>exporting" for v in ep_vals],
                textposition="inside",
                insidetextanchor="middle",
                textfont=dict(color="#FFFFFF", size=12),
                customdata=ep_names,
                hovertemplate="%{customdata}<br>Mean Core net position, shown as net import: %{y:.2f} GW<extra></extra>",
            )
        )
        fig_dk.add_hline(y=0.0, line=dict(color=theme.INK, width=1.5))
        fig_dk.update_yaxes(range=[min(ep_vals) * 1.18, 0.5], automargin=True, showgrid=False)
        fig_dk.update_xaxes(automargin=True, tickfont=dict(size=10.5))
        theme.plotly_layout(
            fig_dk,
            title="",
            height=425,
            legend=False,
            y_title="Mean net import (GW)<br>(negative = export)",
        )
        fig_dk.update_layout(margin=dict(l=18, r=18, t=34, b=72))
        theme.chart_header(
            "Dutch Position in the Core Region, Three Cold or Low-Wind Episodes",
            "Averages. Negative means exporting to the Core region. Cables to Norway, Denmark and Great Britain not included",
        )
        st.plotly_chart(fig_dk, config=theme.PLOTLY_CONFIG, width="stretch")

    if tech:
        with st.expander("Technical notes: top binding Core CNECs (JAO API)", expanded=False):
            st.markdown("Sources: `results/jao_fbmc_summary.csv` and `results/jao_fbmc_binding_cnecs.csv`.")
            st.dataframe(fbmc["binding_cnecs"], hide_index=True, width="stretch")


def render() -> None:
    """Render the Demand & Grid Reality page."""
    tech = theme.is_technical()

    theme.hero_banner(
        kicker="Demand Forecasts & Physical Grid Reality",
        title="Can Dutch Data Centres Cross the Trigger, and How Much Can the Grid Import in Winter?",
        subtitle=(
            "Explore 10,000 Monte Carlo demand paths, when the tightest hours fall across 36 weather scenarios, and an "
            "exploratory check of how much import the European grid allowed in recent winters."
            if not tech
            else "Monte Carlo connection-queue demand floor (10,000 draws), timing of the tightest hours over 36 ERAA 2025 "
            "weather scenarios, and an exploratory JAO Core FBMC winter domain analysis (2,928 hours)."
        ),
        badges=[
            "10,000 Demand Paths",
            "36 Weather Scenarios",
            "JAO Core FBMC (Exploratory)",
        ],
    )

    _render_demand_fan_section(tech)
    _render_scarcity_timing_section(tech)
    _render_jao_fbmc_section(tech)

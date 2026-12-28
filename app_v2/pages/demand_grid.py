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


PLAIN_CASES = {
    "Low / Visible-routes floor": "Our low estimate",
    "Back-test corrected": "Corrected for past misses",
    "What if: +500 MW extra load": "What if: 500 MW more",
}


def _render_demand_fan_section(tech: bool) -> None:
    """Section 1: 2030 demand cases against the trigger range."""
    theme.section_header(
        "Section 1",
        "Floor Median Below the Trigger, Corrected Median Inside It, PBL's Central Value Above It" if tech
        else "Our Low Estimate Is Below the Line for Extra Backup. The Government's Projection Is Above It",
        "10,000 Monte Carlo draws from public connection data, on the CBS base, against the coordinated trigger of 10.8-13.7 TWh." if tech
        else "The orange band is where extra backup starts to be needed: 10.8-13.7 TWh a year. Pick a case and see where it ends in 2030.",
    )

    dp = data_bridge.demand_paths_data(extra_mw=0, ict_share=0.0)
    presets = dp["scenario_presets"]

    c_sel, c_tog = st.columns([2.6, 1.0], gap="medium")
    with c_sel:
        selected_name = st.radio(
            "2030 case" if tech else "Which case?",
            options=list(presets.keys()),
            horizontal=True,
            key="dg_scenario_preset",
            format_func=lambda k: k if tech else PLAIN_CASES[k],
        )
    with c_tog:
        show_2035 = st.toggle(
            "Show 2031-2035 (outside-queue scenario)" if tech else "Show 2031 to 2035",
            key="dg_show_2035",
        )

    sel = presets[selected_name]
    lo_t = float(dp["trigger_low_twh"])
    hi_t = float(dp["trigger_high_twh"])
    p25, p0 = float(sel["prob_cross_ict25"]), float(sel["prob_cross_ict0"])
    p_accent = "emerald" if p25 < 0.15 else ("coral" if p0 > 0.75 else "amber")

    k1, k2, k3 = st.columns(3, gap="medium")
    with k1:
        theme.kpi_card(
            "Selected 2030 median" if tech else "Data centres would use",
            f"{float(sel['dc_2030_twh']):.1f} TWh" + ("/yr" if tech else " in 2030"),
            f"P10 to P90: {float(sel['p10_twh']):.1f} to {float(sel['p90_twh']):.1f}." if tech
            else f"Most of our model runs end between {float(sel['p10_twh']):.1f} and {float(sel['p90_twh']):.1f}. In 2025 it was 5.7.",
            accent="navy",
        )
    with k2:
        theme.kpi_card(
            "Draws above the trigger" if tech else "Model runs that need extra backup",
            f"{p0:.0%}" if round(p0, 2) == round(p25, 2) else f"{p0:.0%} to {p25:.0%}",
            f"{p0:.0%} above {hi_t:.1f} TWh (0% ICT), {p25:.0%} above {lo_t:.1f} TWh (25% ICT)." if tech
            else "We ran our model 10,000 times with different assumptions. There are two numbers because TenneT's forecast also includes other IT, and "
            "nobody outside knows how much.",
            accent=p_accent,
        )
    with k3:
        theme.kpi_card(
            "PBL KEV 2026" if tech else "The government expects",
            "15.6 TWh" + ("/yr" if tech else " in 2030"),
            "Range 8.1 to 19.4 (56 [29-70] PJ, p. 112). Central value is above the trigger." if tech
            else "Between 8.1 and 19.4, says its planning agency PBL. At 15.6, our sum says extra backup is needed.",
            accent="slate",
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
        text=f"<b>Coordinated trigger, 2030: {lo_t:.1f}-{hi_t:.1f}</b>" if tech else "<b>Extra backup starts here</b>",
        font=dict(color="#92400E", size=12),
        bgcolor="rgba(255, 251, 235, 0.85)",
    )

    # Optional 2031-2035 queue scenario
    if show_2035:
        sc = dp["scenario_2035"]
        fig.add_vrect(x0=2030.5, x1=2035.4, fillcolor="rgba(100, 116, 139, 0.08)", line_width=0, layer="below")
        fig.add_annotation(
            x=2033.0, y=0.98, yref="paper", text="Outside-queue scenario" if tech else "A what-if, not a forecast",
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
                name="2031-2035 scenario P10-P90 (4 to 6 year lead time)" if tech else "If more sites get connected after 2030",
                hoverinfo="skip",
            )
        )
        fig.add_trace(
            go.Scatter(
                x=sc.year,
                y=sc.p50,
                mode="lines",
                line=dict(color=theme.SLATE, width=2, dash="dash"),
                name="2031-2035 scenario P50" if tech else "Middle of that what-if",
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
            name="Visible-routes floor P10-P90 (10,000 draws)" if tech else "Our low estimate, likely range",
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
            name="Visible-routes floor P50 (9.4 TWh in 2030)" if tech else "Our low estimate (9.4 in 2030)",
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
            name="CBS measured (2018-2025)" if tech else "Measured",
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
        text=f"<b>CBS 2025: {cbs_2025:.1f}</b>" if tech else f"<b>2025: {cbs_2025:.1f}</b>",
        font=dict(color=theme.INK, size=12),
        bgcolor="rgba(255, 255, 255, 0.88)",
    )

    # MVZ high and low reference paths (explicitly CBS-rebased growth onto CBS 2025 anchor)
    mvz_def_2030 = float(dp["mvz_high_mvz_def_twh"])
    for sc_key, sc_label, col in (
        ("high", "MVZ 2026 high (CBS base: 17.2 in 2030)" if tech else "TenneT's high case (17.2)", theme.CORAL),
        ("low", "MVZ 2026 low (CBS base: 13.1 in 2030)" if tech else "TenneT's low case (13.1)", theme.AMBER),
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
            name=(
                f"PBL KEV 2026 ({float(kev['mid']):.1f} [{float(kev['low']):.1f}-{float(kev['high']):.1f}])" if tech
                else f"Government projection ({float(kev['mid']):.1f})"
            ),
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
            name=f"Selected: {selected_name}" if tech else f"Your case: {PLAIN_CASES[selected_name]}",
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
        x_title="",
        y_title="CBS definition (TWh/yr)" if tech else "TWh a year",
    )
    fig.update_layout(
        margin=dict(l=20, r=24, t=22, b=112),
        legend=dict(orientation="h", yanchor="top", y=-0.18, xanchor="left", x=0.0),
    )
    theme.chart_header(
        "Data-Centre Use, 2018 to 2030" if tech else "How Much Electricity Data Centres Use",
        "All series on the CBS definition. MVZ growth is put on the CBS 2025 base" if tech
        else "Measured up to 2025. After that, estimates by us, TenneT and the government",
    )
    st.plotly_chart(fig, config=theme.PLOTLY_CONFIG, width="stretch")

    if tech:
        theme.insight_box(
            f"Selected: {selected_name}",
            str(sel["note"]) + f" {p25:.0%} of draws are above {lo_t:.1f} TWh and {p0:.0%} above {hi_t:.1f} TWh. These are shares of model "
            "draws, not real-world odds.",
        )
        theme.notes([
            f"**Floor:** median {bt['published_p50']:.2f} TWh in 2030. It counts public connection routes only, so it is not a forecast.",
            "**More contracted capacity:** with 4 GW contracted in 2026 the median is 10.6 TWh, or 9.9 TWh at 36-51% use of contracts "
            "(`results/dc_demand_sweeps.csv`).",
            f"**Back-test:** 9 pairs of past CBS years, mean error -25.3% (-11.3% to -46.0%). Corrected median {bt['p50']:.2f} TWh (P10 "
            f"{bt['p10']:.2f}, P90 {bt['p90']:.2f}). It probably over-corrects, because the back-test leaves out new sites and the model adds them.",
            "**Trigger:** arithmetic on TenneT's 2030 high-demand run. 9.8 TWh at 33% ICT, 15.4 TWh with the 2023 base gap held constant, and at "
            "least +/-4 TWh of MVZ sampling uncertainty (our rough estimate).",
            "**Two definitions:** CBS counts data centres (5.7 TWh in 2025). MVZ counts 'Datacenters & ICT' (8.5 in 2025, 20.0 in 2030 high). "
            "MVZ high adds 11.5 TWh, which gives 17.2 on the CBS base.",
            "**Files:** `dash_dc_fan.csv`, `dash_mvz_paths.csv`, `v3_backtest_corrected.csv`, `v3_cbs_trigger.csv`.",
        ], label="Method and sensitivities")
        with st.expander("Table: model percentiles by year", expanded=False):
            st.dataframe(fan, hide_index=True, width="stretch")
    else:
        body = {
            "Low / Visible-routes floor": "This counts only growth that already shows up in public data. It ends below the orange band, so no extra "
            "backup is needed if neighbours build too. Real growth could well be higher.",
            "Back-test corrected": "When we tested our method on past years, it came out about 25% too low. This case scales it up to make up for that. "
            "It ends inside the orange band. It may go too far, so read it as a second view, not the truth.",
            "What if: +500 MW extra load": "This adds 500 MW of data centres running day and night by 2030, on top of the corrected case. It ends "
            "above the orange band. It shows how much a few very large sites can change.",
        }[selected_name]
        theme.insight_box("What this means", body)
        theme.notes([
            "**These are shares of our model runs, not real-world odds.** We ran the model 10,000 times with different assumptions.",
            "**The orange band is our own sum** from TenneT's published numbers. It could be off by 4 TWh or more.",
            "**TenneT counts more than we do.** Its category also includes other IT, so it starts higher. We moved its lines to our starting point, so "
            "you can compare the growth.",
        ])


def _render_scarcity_timing_section(tech: bool) -> None:
    """Section 2: when the tightest hours fall (timing only)."""
    theme.section_header(
        "Section 2",
        "Almost All of the Tightest Hours Fall in October to March" if tech
        else "Power Is Tightest on Winter Evenings, and in the Morning Too",
        "Highest residual load (demand minus wind and solar) summed over NL, BE, DE, GB and DK. 36 ERAA 2025 weather scenarios (R1 combined)." if tech
        else "We looked at 36 possible weather years and picked the hours when power is hardest to come by. This is when they fall.",
    )

    scar = data_bridge.jao_fbmc_data()["scarcity_hours"]

    with st.container():
        sub_s = scar[scar["rule"] == "R1 combined"].copy()
        sub_s["label"] = [f"Tightest {int(r.top_n)}<br>hours a year" for _, r in sub_s.iterrows()]
        fig_s = go.Figure()
        fig_s.add_trace(
            go.Bar(
                name="Winter (October to March)",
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
                name="Evening (17:00 to 22:00)",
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
                name="Morning (07:00 to 10:00)",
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
            y_title="Share of those hours",
        )
        fig_s.update_layout(
            margin=dict(l=20, r=20, t=20, b=84),
            legend=dict(orientation="h", yanchor="top", y=-0.20, xanchor="left", x=0.0),
        )
        theme.chart_header(
            "Timing of the Tightest Hours" if tech else "When Are the Tightest Hours?",
            "Share in winter, evening and morning" if tech else "For the Netherlands and its neighbours together",
        )
        st.plotly_chart(fig_s, config=theme.PLOTLY_CONFIG, width="stretch")

    if tech:
        theme.notes([
            "**Timing only.** Capacity needs come from TenneT's own runs. Source: `results/scarcity_hours_comparison.csv`.",
            "**Weather scenarios** come from three climate models (ENTSO-E data note). They are not measured years.",
            "**MVZ agrees on timing:** shortages are largest in the morning and the evening (MVZ 2026, p. 29).",
            "**A model we do not use:** our Netherlands-only adequacy check is about seven times too sensitive to added capacity compared with "
            "TenneT's European model. Its shortage levels are not shown here. See report sections 4.5 and 6.2.",
        ], label="Method and checks")
    else:
        theme.insight_box(
            "What this means",
            "In winter, homes and offices need a lot of power in the evening and the early morning, and there is little or no sun. If there is also "
            "little wind, power gets scarce. That is why charging the cost in scarce hours weighs more on homes than on factories.",
        )


def _render_jao_fbmc_section(tech: bool) -> None:
    """Section 3: Empirical JAO Core FBMC winter cross-border check (Exploratory)."""
    fbmc = data_bridge.jao_fbmc_data()
    hl = fbmc["highlights"]
    summary = fbmc["summary"]
    dunkel = hl["dunkelflaute_realized_imports_gw"]
    share25, share37 = hl["share_ge_2_5_gw_pct"], hl["share_ge_3_7_gw_pct"]

    theme.section_header(
        "Section 3",
        f"The Core Grid Had Room for 3.7 GW of Imports in {share37:.0f}% of {hl['importing_hours_earlier']} Congested Import Hours" if tech
        else "The Grid Often Has Room for Imports, but Neighbours Need Power to Spare",
        "JAO Core flow-based data, 2024-25 and 2025-26 winter samples. These are not shortage hours. Exploratory." if tech
        else "In a shortage, the Netherlands leans on imports. We checked how much the power lines could have brought in during recent winters.",
    )
    st.markdown(
        theme.badge_pill("Exploratory: Core region only" if tech else "A first look, not a firm result", "amber"),
        unsafe_allow_html=True,
    )
    st.markdown("<div style='height:0.35rem;'></div>", unsafe_allow_html=True)

    k1, k2, k3 = st.columns(3, gap="medium")
    with k1:
        theme.kpi_card(
            "Import room (-minNL), P10-P50" if tech else "Room on the lines",
            f"{hl['p10_import_headroom_gw']:.2f}-{hl['p50_import_headroom_gw']:.2f} GW" if tech
            else f"{hl['p10_import_headroom_gw']:.1f}-{hl['p50_import_headroom_gw']:.1f} GW",
            f"{hl['importing_hours_earlier']:,} hours. Largest import the Core domain allowed." if tech
            else f"The most the lines could bring in, in a bad hour and in a normal hour. Based on {hl['importing_hours_earlier']} winter hours.",
            accent="cyan",
        )
    with k2:
        theme.kpi_card(
            "Hours with room for 2.5 GW" if tech else "Room for 2.5 GW", f"{share25:.1f}%" if tech else f"{share25:.0f}% of hours",
            "Total Core room. Closing the Only-NL gap needs this on top of the 3.7 GW already in TenneT's run, so this does not show it can be closed."
            if tech else "About six large gas plants' worth. TenneT already counts on more than this, so it is not extra.", accent="emerald",
        )
    with k3:
        theme.kpi_card(
            "Hours with room for 3.7 GW" if tech else "Room for 3.7 GW", f"{share37:.1f}%" if tech else f"{share37:.0f}% of hours",
            "TenneT's average net import in shortage hours, 2030 high run, all borders." if tech
            else "What TenneT expects to import during shortages in 2030, in its high case.",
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
        if not tech:
            keep = {
                "All winter hours (2024-2026)": "All hours in our sample",
                "NL net importing & stressed": "Netherlands importing, lines busy",
                "Nov 2024 Dunkelflaute (Nov 5-8)": "Little wind and sun, Nov 2024",
                "Dec 2024 Dunkelflaute (Dec 10-14)": "Little wind and sun, Dec 2024",
                "Jan 2025 Cold Spell (Jan 14-22)": "Cold spell, Jan 2025",
            }
            summary = summary[summary["slice"].isin(keep)].reset_index(drop=True)
            short_map = keep
        disp_slices = [short_map.get(s, s) for s in summary["slice"]]
        fig_j = go.Figure()
        fig_j.add_trace(
            go.Bar(
                y=disp_slices,
                x=summary["p50_gw"] - summary["p10_gw"],
                base=summary["p10_gw"],
                orientation="h",
                name="P10 to P50 import room (GW)" if tech else "From a bad to a normal hour",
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
                name="Median (P50)" if tech else "A normal hour",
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
            "Import Room by Type of Hour (-minNL)" if tech else "How Much Could Have Come In?",
            "P10 to P50. Rows for all hours include Nov-Dec 2026" if tech else "Bar: from a bad hour to a normal hour. Dot: a normal hour. The first two rows include November and December 2026",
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
            "Core Net Position in Three Cold or Low-Wind Spells" if tech else "In Three Cold or Windless Spells, the Netherlands Sent Power Out",
            "Averages, shown as net import. Cables to NO, DK and GB not included" if tech
            else "Average during each spell. Below zero means more went out than came in. Sea cables not included",
        )
        st.plotly_chart(fig_dk, config=theme.PLOTLY_CONFIG, width="stretch")

    if tech:
        theme.notes([
            f"**Congested is not short of power.** A shadow price of 50 EUR/MWh or more covers {hl['stressed_hours']:,} of "
            f"{hl['total_winter_hours']:,} sampled hours ({hl['stressed_share_pct']:.0f}%). Only {hl['importing_hours']:,} hours had NL both importing "
            "and congested.",
            "**Room is a one-country maximum.** Neighbours short at the same time compete for the same grid. It says nothing about their spare "
            "generation. TenneT's 2030 runs average 2.7 to 3.7 GW of net import in shortage hours, over all borders (MVZ 2026, Table 4-3).",
            f"**Sample:** 122 days in six chosen windows, not the 2029-30 grid. The figures above leave out Nov-Dec 2026, when room was more than "
            f"double ({hl['latest_p10_gw']:.1f}-{hl['latest_p50_gw']:.1f} GW) for a reason we have not established.",
            "**Core only.** Cables to Norway, Denmark and Great Britain (up to 2.4 GW) are not included in room or net position.",
        ], label="Limits of this check")
        with st.expander("Table: top binding Core network elements (JAO)", expanded=False):
            st.dataframe(fbmc["binding_cnecs"], hide_index=True, width="stretch")
    else:
        theme.insight_box(
            "What this means",
            "The lines usually had enough room. But room on the line is not the same as power to buy. In a cold week without wind, Germany and Belgium "
            "may be short too. So imports help, but the Netherlands cannot simply count on them.",
        )
        theme.notes([
            "**Small sample.** We used 122 winter days, not full winters, and today's grid, not that of 2030.",
            "**We left November and December 2026 out of the three figures at the top.** Room was more than double then, and we do not know why.",
            "**Sea cables are missing.** The data does not cover the cables to Norway, Denmark and Great Britain.",
        ])


def render() -> None:
    """Render the Demand & Grid Reality page."""
    tech = theme.is_technical()

    theme.hero_banner(
        kicker="Demand and grid",
        title="How Fast Will Data Centres Grow, and Can the Netherlands Import Enough?",
        subtitle=(
            "Demand model against MVZ and PBL, timing of the tightest hours, and an exploratory check of Core import room."
            if tech
            else "Three questions: how much power will data centres use, when is power hardest to come by, and how much can come from abroad?"
        ),
        badges=["10,000 draws", "36 weather scenarios", "JAO Core (exploratory)"] if tech else ["Our estimate against the government's", "Recent winters checked"],
    )

    choices = {"dg_scenario_preset": "Low / Visible-routes floor", "dg_show_2035": False}
    theme.restore_choices("demand_grid", choices)
    _render_demand_fan_section(tech)
    theme.remember_choices("demand_grid", choices)
    _render_scarcity_timing_section(tech)
    _render_jao_fbmc_section(tech)

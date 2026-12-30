"""Demand & Grid Reality page for Dashboard v2.

Combines:
1. Interactive 10,000-path Monte Carlo demand fan chart + 2030 scenario presets.
2. When the tightest hours fall, over the 36 ERAA 2025 weather scenarios (timing only, no LOLE levels).
3. Trade balance now and around 2030, with an exploratory check of import room (Exploratory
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
        "10,000 Monte Carlo draws from public connection data (our visible-routes floor, a low estimate), on the CBS base. The coordinated trigger, 10.8-13.7 TWh, is the use at which Dutch missing capacity rises above zero if all of Europe adds capacity." if tech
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
            "Show 2031-2035 (if the queue outside the congested areas connects)" if tech else "Show 2031 to 2035",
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
            "PBL KEV 2026" if tech else "The planning agency expects",
            "15.6 TWh" + ("/yr" if tech else " in 2030"),
            "Range 8.1 to 19.4 (56 [29-70] PJ, p. 112). Central value is above the trigger." if tech
            else "Between 8.1 and 19.4, says PBL, the government's planning agency. At 15.6, our calculation says extra backup is needed.",
            accent="slate",
        )

    st.markdown("<div style='height:0.5rem;'></div>", unsafe_allow_html=True)

    fan = dp["fan"]
    cbs = dp["cbs_history"]
    mvz = dp["mvz_paths"]
    bt = dp["backtest"]
    last_year = 2035 if show_2035 else 2030

    fig = go.Figure()

    # The trigger is a 2030 value, so the band is only drawn around 2030
    fig.add_shape(
        type="rect", x0=2029.4, x1=2030.6, y0=lo_t, y1=hi_t, layer="below",
        fillcolor="rgba(217, 130, 43, 0.24)", line=dict(color=theme.AMBER, width=1.2, dash="dot"),
    )
    fig.add_annotation(
        x=2029.4, y=(lo_t + hi_t) / 2.0, ax=-70, ay=-58, xanchor="right", showarrow=True, arrowhead=0, arrowcolor=theme.AMBER,
        text=f"<b>Coordinated trigger, 2030: {lo_t:.1f}-{hi_t:.1f}</b>" if tech else "<b>In 2030, extra backup starts here</b>",
        font=dict(color="#92400E", size=12), bgcolor="rgba(255, 251, 235, 0.95)",
    )

    # Optional 2031-2035 queue scenario
    if show_2035:
        sc = dp["scenario_2035"]
        fig.add_vrect(x0=2030.5, x1=2035.4, fillcolor="rgba(100, 116, 139, 0.08)", line_width=0, layer="below")
        fig.add_annotation(
            x=2033.0, y=0.98, yref="paper", text="Queue outside congested areas connects" if tech else "A what-if, not a forecast",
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
                hovertemplate="%{x}: %{y:.1f} TWh (scenario P50)<extra></extra>" if tech else "%{x}: %{y:.1f} TWh (middle of the what-if)<extra></extra>",
            )
        )

    # Visible routes Monte Carlo fan (P10-P90)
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
            x=yrs,
            y=fan.p50,
            mode="lines",
            line=dict(color=theme.NAVY, width=3),
            name="Visible-routes floor P50 (9.4 TWh in 2030)" if tech else "Our low estimate (9.4 in 2030)",
            customdata=np.c_[fan.p10, fan.p90],
            hovertemplate="%{x}: Floor P50 %{y:.1f} TWh (P10 %{customdata[0]:.1f}, P90 %{customdata[1]:.1f})<extra></extra>" if tech
            else "%{x}: %{y:.1f} TWh (most model runs: %{customdata[0]:.1f} to %{customdata[1]:.1f})<extra></extra>",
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
    )[: 2 if tech else 1]:
        pth = mvz[(mvz.scenario == sc_key) & (mvz.year <= last_year) & (mvz.year >= 2025)]
        extra_note = (
            f"<br>({'MVZ' if tech else 'TenneT'}'s own data-centre category, which we read as including other IT, is {mvz_def_2030:.1f} TWh in 2030)"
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
                f"<b>{'PBL KEV 2026 (2030, p. 112)' if tech else 'Government planning agency, 2030'}</b><br>"
                f"{'Central' if tech else 'Expected'}: {float(kev['mid']):.1f} TWh{' (56 PJ)' if tech else ''}<br>"
                f"Range: {float(kev['low']):.1f}-{float(kev['high']):.1f} TWh{' (29-70 PJ)' if tech else ''}<extra></extra>"
            ),
        )
    )

    # Selected case in 2030, only when it differs from the floor that is already drawn
    if selected_name != "Low / Visible-routes floor":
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
                    f"<b>{selected_name if tech else PLAIN_CASES[selected_name]} (2030)</b><br>"
                    f"{'P50' if tech else 'Middle'}: {float(sel['dc_2030_twh']):.1f} TWh<br>"
                    f"{'P10-P90' if tech else 'Most model runs'}: {float(sel['p10_twh']):.1f}-{float(sel['p90_twh']):.1f} TWh<extra></extra>"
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
            "**Trigger:** arithmetic on TenneT's 2030 high-demand run. 9.8 TWh at 33% ICT, 15.4 TWh with the 2023 base gap held constant, and "
            "about +/-4 to 6 TWh from TenneT's choice of simulated years (90% range, `results/trigger_uncertainty.csv`).",
            "**Two definitions:** CBS counts data centres (5.7 TWh in 2025). MVZ's 'Datacenters' has the same values as Netbeheer Nederland's 'Datacenters & ICT' (8.5 in 2025, 20.0 in 2030 high). "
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
            "**The orange band is our own calculation** from TenneT's published numbers. It could be off by about 4 to 6 TWh.",
            "**TenneT counts more than we do.** Its category also includes other IT, so it starts higher. We moved its lines to our starting point, so "
            "you can compare the growth.",
        ])


def _render_ict_split_section(tech: bool) -> None:
    """Section 2: what the unpublished split between data centres and other ICT does to the trigger."""
    theme.section_header(
        "Section 2",
        "The Unpublished ICT Split Moves the Trigger" if tech else "One Missing Number Changes the Answer",
        "TenneT's 'Datacenters' has the same values as Netbeheer Nederland's 'Datacenters & ICT'. No public source says how much is other "
        "ICT. The more there is, the lower the data-centre use at which Dutch missing capacity rises above zero." if tech
        else "TenneT's forecast seems to mix data centres with other computer equipment. Nobody has published how much is which. The more "
        "other equipment there is, the sooner extra backup is needed.",
    )
    d = data_bridge.ict_split_data()
    t = d["table"]
    x, y = t.ict_share * 100, t.trigger_twh
    fig = go.Figure()
    fig.add_trace(go.Scatter(x=x, y=[18] * len(x), mode="lines", line=dict(width=0), hoverinfo="skip", showlegend=False))
    fig.add_trace(go.Scatter(
        x=x, y=y, mode="lines", name="Trigger", fill="tonexty", fillcolor="rgba(217,119,6,0.13)",
        line=dict(color=theme.AMBER, width=3.5), showlegend=False,
        hovertemplate=("Other ICT: %{x:.0f}% of the growth<br>Trigger: %{y:.1f} TWh<extra></extra>" if tech
                       else "If %{x:.0f}% of the growth is other equipment,<br>extra backup starts at %{y:.1f} TWh<extra></extra>"),
    ))
    names = (("PBL", "pbl", theme.EMERALD, "Government projection"), ("Back-test corrected", "corrected", theme.NAVY, "Our corrected estimate"),
             ("Visible-routes floor", "floor", theme.CYAN, "Our low estimate"))
    for tech_name, key, col, plain_name in names:
        v = float(d[key])
        fig.add_trace(go.Scatter(x=[0, 50], y=[v, v], mode="lines", line=dict(color=col, width=2, dash="dash"), showlegend=False,
                                 hovertemplate=f"{tech_name if tech else plain_name}: {v:.1f} TWh<extra></extra>"))
        fig.add_annotation(x=50, y=v, text=f"<b>{tech_name if tech else plain_name}: {v:.1f}</b>", showarrow=False, xanchor="right",
                           yanchor="bottom", font=dict(size=12, color=col))
    fig.add_annotation(x=50, y=17.4, text="<b>Dutch missing capacity</b>" if tech else "<b>Extra backup needed</b>", showarrow=False,
                       xanchor="right", font=dict(size=13, color=theme.AMBER))
    fig.add_annotation(x=1, y=7, text="<b>No missing capacity</b>" if tech else "<b>No extra backup needed</b>", showarrow=False, xanchor="left",
                       font=dict(size=13, color=theme.MUTED))
    fig.update_xaxes(range=[0, 50.5], ticksuffix="%", automargin=True)
    fig.update_yaxes(range=[6, 18], automargin=True)
    theme.plotly_layout(fig, height=400, legend=False, x_title="Share of the growth that is other ICT" if tech
                        else "How much of TenneT's growth is other computer equipment", y_title="TWh in 2030")
    theme.chart_header(
        "Trigger Against the Share of Other ICT" if tech else "When Does Extra Backup Start to Be Needed?",
        "Where a dashed estimate enters the shaded area, coordinated missing capacity is above zero" if tech
        else "Follow a dashed line to the right. Where it enters the orange area, extra backup is needed",
    )
    st.plotly_chart(fig, config=theme.PLOTLY_CONFIG, width="stretch")
    r25 = t[(t.ict_share - 0.25).abs() < 1e-9].iloc[0]
    r0 = t.iloc[0]
    theme.insight_box(
        "What the split decides" if tech else "What this means",
        f"The corrected estimate crosses the trigger once about 10% of the growth is other ICT, the floor at about 37%. PBL's central 15.6 TWh "
        f"is above it at any share. With 0% ICT, {r0.share_corrected_above:.0%} of corrected draws are above the trigger, with 25% it is "
        f"{r25.share_corrected_above:.0%}." if tech
        else "If about a tenth of the growth is other equipment, our corrected estimate already means extra backup is needed. With our low "
        "estimate it would have to be more than a third. This assumes neighbouring countries add backup too.",
    )


def _render_scarcity_timing_section(tech: bool) -> None:
    """Section 3: when the tightest hours fall (timing only)."""
    theme.section_header(
        "Section 3",
        "Almost All of the Tightest Hours Fall in October to March" if tech
        else "Power Is Tightest on Winter Evenings, and in the Morning Too",
        "Highest residual load (demand minus wind and solar) summed over NL, BE, DE, GB and DK. 36 ERAA 2025 weather scenarios (our rule R1, all five countries together)." if tech
        else "We looked at 36 possible weather years and picked the hours when power is hardest to come by. This is when they fall.",
    )

    scar = data_bridge.jao_fbmc_data()["scarcity_hours"]

    row = scar[(scar["rule"] == "R1 combined") & (scar["top_n"] == 100)].iloc[0]
    names = ["In winter (October to March)", "In the evening (17:00 to 22:00)", "In the morning (07:00 to 10:00)"]
    vals = [float(row[k]) * 100.0 for k in ("share_oct_mar", "share_17_22h", "share_7_10h")]
    fig_s = go.Figure(go.Bar(
        y=names, x=vals, orientation="h", marker_color=[theme.NAVY, theme.CYAN, theme.AMBER], text=[f"{v:.0f}%" for v in vals],
        textposition="outside", cliponaxis=False, hovertemplate="%{y}: %{x:.0f}%<extra></extra>",
    ))
    fig_s.update_xaxes(range=[0, 112], ticksuffix="%", automargin=True)
    fig_s.update_yaxes(autorange="reversed", automargin=True)
    theme.plotly_layout(fig_s, title="", height=250, legend=False, x_title="Share of the 100 tightest hours a year")
    fig_s.update_layout(margin=dict(l=16, r=36, t=14, b=44))
    theme.chart_header(
        "Timing of the 100 Tightest Hours" if tech else "When Are the 100 Tightest Hours of the Year?",
        "NL, BE, DE, GB and DK combined. The shares overlap: an evening hour can also be a winter hour" if tech
        else "For the Netherlands and its neighbours together. One hour can count twice, for example a winter evening",
    )
    st.plotly_chart(fig_s, config=theme.PLOTLY_CONFIG, width="stretch")

    if tech:
        theme.notes([
            "**Other cut-offs:** evening share 61% for the tightest 50 hours and 50% for 250. Winter 96-100%, morning 17-19%.",
            "**Timing only.** The missing-capacity figures come from TenneT's own runs. Source: `results/scarcity_hours_comparison.csv`.",
            "**Weather scenarios** come from three climate models (ENTSO-E data note). They are not measured years.",
            "**MVZ agrees on timing:** shortages are largest in the morning and the evening (MVZ 2026, p. 29).",
            "**A model we do not use:** our Netherlands-only adequacy check is about seven times too sensitive to added capacity compared with "
            "TenneT's European model. Its shortage levels are not shown here.",
        ], label="Method and checks")
    else:
        theme.insight_box(
            "What this means",
            "In winter, homes and offices need a lot of power in the evening and the early morning, and there is little or no sun. If there is also "
            "little wind, power gets scarce. That is why charging the cost in scarce hours weighs more on homes than on factories.",
        )


def _render_import_section(tech: bool) -> None:
    """Section 4: net exporter now, net importer around 2030, and what the grid can carry."""
    trade = data_bridge.trade_balance_data()
    fbmc = data_bridge.jao_fbmc_data()
    hl = fbmc["highlights"]
    last = trade.iloc[-1]
    room = f"{hl['share_ge_3_7_gw_pct']:.0f}% of hours"

    theme.section_header(
        "Section 4",
        "Net Exporter in 2025, Expected Net Importer Around 2030" if tech
        else "Today the Netherlands Exports Power. Around 2030 That Is Expected to Change",
        "CBS trade balance against PBL KEV 2026 (pp. 92, 95) and TenneT's MVZ 2026 runs. Room on the Core grid is an exploratory check." if tech
        else "The country sells more power to its neighbours than it buys. Demand is growing fast, so TenneT and the government's planning agency both "
        "expect it to need imports by about 2030.",
    )
    k1, k2, k3 = st.columns(3, gap="medium")
    with k1:
        theme.kpi_card(
            "Net exports, 2025" if tech else "Now: exporting", f"{float(last.net_export_twh):.0f} TWh",
            "CBS, provisional, all borders." if tech else "More sold abroad than bought, in 2025. That is more than twice what Dutch data centres used.",
            accent="emerald",
        )
    with k2:
        theme.kpi_card(
            "Net import in shortage hours, 2030" if tech else "2030: importing in a shortage", "2.7-3.7 GW",
            "MVZ 2026, Table 4-3, low to high demand. Other hours: 3.0-4.1 GW." if tech
            else "What TenneT expects on average. That is about seven to nine large gas plants.",
            accent="coral",
        )
    with k3:
        theme.kpi_card(
            "Core import room of 3.7 GW or more" if tech else "Room on the lines for that", room,
            f"Largest import the Core grid allows (-minNL in JAO's data), over {hl['sampled_hours_earlier']:,} sampled winter hours, 2024-25 and 2025-26. P10-P50: "
            f"{hl['p10_import_headroom_gw']:.1f}-{hl['p50_import_headroom_gw']:.1f} GW." if tech
            else "On the mainland lines, in recent winters. Sea cables come on top. In the other hours these lines alone could not carry 3.7 GW.",
            accent="amber",
        )
    st.markdown("<div style='height:0.5rem;'></div>", unsafe_allow_html=True)

    vals = trade["net_export_twh"].astype(float)
    fig = go.Figure(go.Bar(
        x=trade["year"], y=vals, marker_color=[theme.EMERALD if v > 0 else theme.CORAL for v in vals], text=[f"{v:+.0f}" if abs(v) >= 1 else f"{v:+.1f}" for v in vals],
        textposition="outside", cliponaxis=False, hovertemplate="%{x}: %{y:+.1f} TWh<extra></extra>",
    ))
    fig.add_hline(y=0.0, line=dict(color=theme.INK, width=1.4))
    fig.add_vrect(x0=2028.5, x1=2031.5, fillcolor="rgba(217, 78, 78, 0.10)", line_width=0, layer="below")
    fig.add_annotation(
        x=2030, y=-5.0, showarrow=False, font=dict(color="#991B1B", size=12),
        text="<b>Around 2030</b><br>net importer<br>(expected)" if tech else "<b>Around 2030</b><br>buying more<br>than selling<br>(expected)",
    )
    fig.update_xaxes(dtick=1, range=[2014.4, 2031.6], automargin=True)
    fig.update_yaxes(range=[-11, 17.5], automargin=True)
    theme.plotly_layout(fig, title="", height=340, legend=False, y_title="Net exports (TWh)" if tech else "TWh a year")
    fig.update_layout(margin=dict(l=20, r=24, t=16, b=36))
    theme.chart_header(
        "Dutch Net Electricity Exports, 2015-2025" if tech else "From Buying to Selling, and Probably Back Again",
        "CBS, all borders. 2025 is provisional. No number is drawn for 2030, because PBL gives a direction, not an amount here" if tech
        else "Green: the Netherlands sold more power abroad than it bought. Red: it bought more",
    )
    st.plotly_chart(fig, config=theme.PLOTLY_CONFIG, width="stretch")

    if tech:
        theme.insight_box(
            "What this means",
            "PBL expects the switch around 2030, mainly because demand grows faster than supply. Data centres are one of the drivers it names. TenneT's 2030 "
            "runs show net imports in every case. The Core grid could often carry them, but room says nothing about spare generation next door.",
        )
        theme.notes([
            "**Timing is a projection.** PBL says 'around 2030'. If data-centre use follows our floor, the switch could come later or be smaller.",
            "**Room is a one-country maximum.** Neighbours short at the same time compete for the same grid. In MVZ's 2035 run Germany is also short in "
            "98% of Dutch shortage hours.",
            f"**Sample:** 99 days in five chosen winter windows, not shortage hours and not the 2029-30 grid. Nov-Dec 2026 is left out: room was then "
            f"{hl['latest_p10_gw']:.1f}-{hl['latest_p50_gw']:.1f} GW (P10-P50), for a reason we have not established.",
            "**Core only.** Cables to Norway, Denmark and Great Britain (up to 2.4 GW) are not in the room figure. The CBS balance includes them.",
        ], label="Sources and limits")
        with st.expander("Tables: import room by type of hour, and top binding network elements (JAO)", expanded=False):
            st.dataframe(
                fbmc["summary"][["slice", "n_hours", "p10_gw", "p50_gw", "share_ge_3_7_gw", "mean_realized_import_gw"]].rename(columns={
                    "slice": "Type of hour", "n_hours": "Hours", "p10_gw": "Room P10 (GW)", "p50_gw": "Room P50 (GW)",
                    "share_ge_3_7_gw": "Share with 3.7 GW or more", "mean_realized_import_gw": "Mean net import, Core (GW)",
                }).round(2),
                hide_index=True, width="stretch",
            )
            st.dataframe(fbmc["binding_cnecs"], hide_index=True, width="stretch")
    else:
        theme.insight_box(
            "What this means",
            "Buying power abroad is normal. The risk is a cold week without wind, when Germany and Belgium may be short too. The lines may have "
            "room, but there may be little power to buy. That is one reason to have backup at home.",
        )
        theme.notes([
            "**The change around 2030 is a forecast.** It depends on demand growing as expected. If data centres grow slowly, it could come later.",
            "**The check of the lines is small.** We looked at 99 winter days, on today's grid, not that of 2030.",
            "**We left out November and December 2026.** The lines had more than double the room then, and we do not know why.",
        ])


def render() -> None:
    """Render the Demand & Grid Reality page."""
    tech = theme.is_technical()

    theme.hero_banner(
        kicker="Demand and grid",
        title="How Fast Will Data Centres Grow, and Will There Be Enough Power?",
        subtitle=(
            "Demand model against MVZ and PBL, timing of the tightest hours, and the switch from net exporter to net importer."
            if tech
            else "Three questions: how much power will data centres use, when is power hardest to come by, and can it come from abroad?"
        ),
        badges=["10,000 draws", "36 weather scenarios", "CBS trade balance"] if tech else ["Our estimate against the government's", "Ten years of imports and exports"],
    )

    choices = {"dg_scenario_preset": "Low / Visible-routes floor", "dg_show_2035": False}
    theme.restore_choices("demand_grid", choices)
    _render_demand_fan_section(tech)
    theme.remember_choices("demand_grid", choices)
    _render_ict_split_section(tech)
    _render_scarcity_timing_section(tech)
    _render_import_section(tech)

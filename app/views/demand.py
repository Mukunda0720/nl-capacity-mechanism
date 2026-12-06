"""Page 1. Data-centre demand against MVZ high."""
from __future__ import annotations

import numpy as np
import pandas as pd
import plotly.graph_objects as go
import streamlit as st

import calc
import ui
from src.backtest_demand import CBS_GWH


def render() -> None:
    nd0 = calc.needs(float(st.session_state["ict"]))
    ui.headline(f"MVZ high needs either about {ui.mw(nd0['high'])} of new connections by 2030 or the existing "
                "contracted capacity filling faster than the CBS trend", robust="demand")
    c = st.columns([3, 2, 2, 2, 1.3])
    with c[0]:
        extra = ui.control("slider", "extra", "Extra new data-centre load by 2030 (MW)", min_value=0,
                           max_value=1000, step=50, help="Beyond existing contracts and the time-bound headroom "
                                                         "sites. 0 MW is the floor.")
    with c[1]:
        ict = ui.control("seg", "ict", "Share of MVZ growth that is ICT", [0.0, 0.25], fmt=lambda v: f"{v:.0%}",
                         help="No public split of 'Datacenters & ICT' exists. The two values bracket it.")
    with c[2]:
        basis = ui.control("seg", "basis", "Basis", ["growth", "level"], fmt=lambda v: v.capitalize(),
                           help="Growth: change from each source's own 2025 value. Level: TWh a year.")
    with c[3]:
        scen = ui.control("toggle", "scen35", "Show 2031 to 2035 (scenario)")
    with c[4]:
        ui.terms("MVZ high and low", "Identity")
    ui.showing(f"ICT share {ict:.0%}", f"{basis} basis", ui.extra_text(extra),
               "2025 to 2035 with scenario" if scen else "2025 to 2030")

    nd = calc.needs(ict)
    vis = nd["headroom"] + extra
    ui.metrics([
        ("New load needed by 2030, MVZ high", ui.mw(nd["high"]), "P50, average MW, beyond existing-contract growth."),
        ("New load needed by 2030, MVZ low", ui.mw(nd["low"]), "P50, average MW, beyond existing-contract growth."),
        ("Visible routes" + (" plus your extra" if extra else ""), ui.mw(vis),
         "Time-bound headroom sites in the congested areas" + (f", plus {extra:,} MW extra." if extra else ".")),
    ])

    # hero: needed versus visible
    ratio = nd["low"] / vis if vis > 0 else np.inf
    title = (f"MVZ low needs {calc.times_word(ratio)} what visible routes give" if ratio >= 1.25 else
             "Visible routes plus your extra connections cover MVZ low")
    rows = ["Visible routes", "MVZ low needs", "MVZ high needs"]
    fig = go.Figure()
    fig.add_trace(go.Bar(y=rows, x=[nd["existing"]] * 3, orientation="h", marker_color=ui.LIGHT_GREY,
                         hovertemplate="Existing-contract growth: %{x:,.0f} MW<extra></extra>"))
    fig.add_trace(go.Bar(y=rows, x=[nd["headroom"], nd["low"], nd["high"]], orientation="h",
                         marker_color=[ui.BLUE, ui.MVZ_LOW, ui.MVZ_HIGH],
                         text=[ui.mw(nd["headroom"]), ui.mw(nd["low"]), ui.mw(nd["high"])], textposition="inside",
                         textangle=0, constraintext="none",
                         hovertemplate="%{y}: %{x:,.0f} MW new load<extra></extra>"))
    fig.add_trace(go.Bar(y=rows, x=[extra, 0, 0], orientation="h", marker_color=ui.SKY,
                         text=[ui.mw(extra) if extra else "", "", ""], textposition="inside",
                         hovertemplate="Your extra connections: %{x:,.0f} MW<extra></extra>"))
    fig.update_layout(barmode="stack", bargap=0.35)
    fig.update_xaxes(title_text="Data-centre load growth by 2030 (average MW)")
    tot_vis = nd["existing"] + vis
    if nd["low"] > vis:
        fig.add_shape(type="line", x0=tot_vis, x1=nd["existing"] + nd["low"], y0=0.45, y1=0.45,
                      line=dict(color=ui.INK, width=1.5, dash="dot"))
        fig.add_annotation(x=(tot_vis + nd["existing"] + nd["low"]) / 2, y=0.45, yshift=12, showarrow=False,
                           text=f"Gap to MVZ low: {ui.mw(nd['low'] - vis)}", font=dict(size=13))
    left, right = st.columns([3, 2], gap="large")
    with left:
        ui.hero(fig, title, "New data-centre load running by 2030 (average MW, P50). Grey: growth the existing "
                            "contracts already cover. Coloured: what each path needs on top, against what visible "
                            "connection routes give. This is the floor.",
                "This study, 10,000 draws. MVZ 2026 'Datacenters & ICT' growth, CBS StatLine 2025 base.", height=320)
    with right:
        pool_chart(ict)

    # second chart: the fan
    fan_all = ui.csv("dash_dc_fan.csv")
    paths = ui.csv("dash_mvz_paths.csv")
    off = calc.CBS_2025 if basis == "growth" else 0.0

    def shifted(view: str, last: int) -> pd.DataFrame:
        f = fan_all[(fan_all.view == view) & (fan_all.year <= last)].copy()
        add = extra * 8.76 / 1000 * np.clip((f.year.to_numpy() - 2026) / 4, 0, 1)
        for k in (10, 25, 50, 75, 90):
            f[f"p{k}"] = f[f"p{k}"] + add - off
        return f

    vis_fan = shifted("visible", 2030)
    fig = go.Figure()
    if scen:
        sc = shifted("queue 4-6 yr", 2035)
        fig.add_vrect(x0=2030.5, x1=2035.4, fillcolor="#f2f2f2", line_width=0, layer="below")
        fig.add_annotation(x=2033, y=1, yref="paper", text="Scenario, not a forecast", showarrow=False,
                           font=dict(color=ui.GREY, size=13))
        fig.add_trace(go.Scatter(x=np.r_[sc.year, sc.year[::-1]], y=np.r_[sc.p90, sc.p10[::-1]], fill="toself",
                                 mode="lines", line_width=0, fillcolor="rgba(140,140,140,0.18)", hoverinfo="skip"))
        fig.add_trace(go.Scatter(x=sc.year, y=sc.p50, mode="lines", line=dict(color=ui.GREY, width=2, dash="dash"),
                                 hovertemplate="%{x}: %{y:.1f} TWh (scenario P50)<extra></extra>"))
        ui.end_label(fig, 2035, float(sc.p50.iat[-1]), "Scenario: queue outside the 7 areas,<br>4 to 6 year lead",
                     ui.GREY)
    y = vis_fan.year.to_numpy()
    fig.add_trace(go.Scatter(x=np.r_[y, y[::-1]], y=np.r_[vis_fan.p90, vis_fan.p10[::-1]], fill="toself",
                             mode="lines", line_width=0, fillcolor=ui.BAND, hoverinfo="skip"))
    fig.add_trace(go.Scatter(x=np.r_[y, y[::-1]], y=np.r_[vis_fan.p75, vis_fan.p25[::-1]], fill="toself",
                             mode="lines", line_width=0, fillcolor=ui.BAND_INNER, hoverinfo="skip"))
    fig.add_trace(go.Scatter(x=y, y=vis_fan.p50, mode="lines", line=dict(color=ui.MODEL, width=3),
                             customdata=np.c_[vis_fan.p10, vis_fan.p90],
                             hovertemplate="%{x}: P50 %{y:.1f} TWh (P10 %{customdata[0]:.1f}, "
                                           "P90 %{customdata[1]:.1f})<extra></extra>"))
    ui.end_label(fig, 2030, float(vis_fan.p50.iat[-1]), "Model P50<br>(band P10 to P90)", ui.MODEL)
    last = 2035 if scen else 2030
    for sc_name, col in (("high", ui.MVZ_HIGH), ("low", ui.MVZ_LOW)):
        pth = paths[(paths.scenario == sc_name) & (paths.year <= last) & (paths.year > 2025)]
        g = (pth.twh - calc.CBS_2025)
        vals = g * (1 - ict) if basis == "growth" else calc.MVZ_REF_2025 + g
        fig.add_trace(go.Scatter(x=pth.year, y=vals, mode="markers+lines", line=dict(color=col, width=1, dash="dot"),
                                 marker=dict(size=11, color=col),
                                 hovertemplate=f"MVZ {sc_name} " + "%{x}: %{y:.1f} TWh<extra></extra>"))
        ui.end_label(fig, float(pth.year.iat[-1]), float(vals.iat[-1]), f"MVZ {sc_name}", col)
        if sc_name == "high":
            v30 = float(vals[pth.year == 2030].iat[0])
            fig.add_annotation(x=2030, y=v30, ax=-90, ay=-10, arrowhead=2, arrowcolor=col,
                               text=(f"MVZ high: +{v30:.1f} TWh by 2030" if basis == "growth"
                                     else f"MVZ high: {v30:.1f} TWh in 2030"), font=dict(color=col, size=13))
    bt = ui.csv("v3_backtest_corrected.csv").set_index("correction").loc["mean"]
    add30 = extra * 8.76 / 1000
    c10, c50, c90 = (float(bt[f"dc_2030_p{k}"]) + add30 - off for k in (10, 50, 90))
    fig.add_trace(go.Scatter(x=[2030.3], y=[c50], mode="markers",
                             marker=dict(color=ui.SKY, size=12, symbol="diamond", line=dict(color="white", width=2)),
                             error_y=dict(type="data", symmetric=False, array=[c90 - c50], arrayminus=[c50 - c10],
                                          color=ui.SKY, thickness=6, width=0),
                             hovertemplate=f"Back-test-corrected 2030: P50 {c50:.1f} TWh (P10 {c10:.1f}, "
                                           f"P90 {c90:.1f})<extra></extra>"))
    cbs_y = sorted(y_ for y_ in CBS_GWH if 2018 <= y_ <= 2025)
    cbs_v = np.array([CBS_GWH[y_] / 1000 for y_ in cbs_y]) - off
    fig.add_trace(go.Scatter(x=cbs_y, y=cbs_v, mode="markers", marker=dict(color=ui.INK, size=9),
                             hovertemplate="CBS measured %{x}: %{y:.1f} TWh<extra></extra>"))
    ui.end_label(fig, 2018, float(cbs_v[0]), "CBS measured", ui.INK, xshift=8)
    fig.update_xaxes(dtick=1, range=[2017.6, last + 1.3], title_text="Year")
    fig.update_yaxes(title_text=("Growth from 2025 (TWh a year)" if basis == "growth"
                                 else "Data-centre electricity use (TWh a year)"))
    ui.hero(fig, "Visible connection routes only: existing contracts, time-bound headroom, congested areas from 2034",
            ("Data-centre electricity use, " + ("growth from each source's own 2025 value" if basis == "growth"
                                                else "levels (MVZ includes ICT, CBS counts data centres only)")
             + ", TWh a year. This is a floor, not a forecast. The slider adds load, ramped in from 2027 to 2030. "
               "Light blue diamond and bar: the model scaled by the mean back-test error against CBS, 2030 P50 "
               "and P10 to P90. MVZ paths: published values for 2028 and 2030" + (", 2033 and 2035" if scen else "")
             + " only, straight lines between."),
            "This study, 10,000 draws. MVZ 2026 'Datacenters & ICT'. CBS StatLine.", height=440)

    ps = calc.pool_sweep()
    big = ps.iloc[-1]
    ui.means([
        f"To follow MVZ high, about {ui.mw(nd['high'])} of new data-centre load must run by 2030 on top of existing "
        f"contracts. Visible routes give about {ui.mw(nd['headroom'])}.",
        f"The other route is the contracted but unused pool. At the CBS pace a 2.1 to 3.0 GW pool adds only "
        f"{ui.rng(ps.existing_growth_2030_mw_p50.iloc[1], big.existing_growth_2030_mw_p50, 'MW')} by 2030. "
        + fill_text(ps),
        f"Even MVZ low needs about {ui.mw(nd['low'])}, above the model's P90 for 2030. New connections outside the "
        "congested areas could close the gap, but their timing is not public.",
    ])

    run = ui.csv("dc_required_running_2030.csv")
    run = run[run.year == "2030"]
    names = {("high", "avg_mw"): "MVZ high, average load", ("high", "contracted_mw"): "MVZ high, contracted capacity",
             ("low", "avg_mw"): "MVZ low, average load", ("low", "contracted_mw"): "MVZ low, contracted capacity",
             ("model base: time-bound headroom sites", "avg_mw"): "Visible: time-bound headroom sites",
             ("existing-fleet growth since 2025", "avg_mw"): "Existing-contract growth since 2025"}
    t1 = pd.DataFrame({"Path": [names[(a, b)] for a, b in zip(run.scenario, run.metric)],
                       "P10 (MW)": (run.p10 / 10).round() * 10, "P50 (MW)": (run.p50 / 10).round() * 10,
                       "P90 (MW)": (run.p90 / 10).round() * 10})
    fan_t = fan_all[fan_all.view == "visible"]
    t2 = pd.DataFrame({"Year": fan_t.year, "P10 (TWh)": fan_t.p10, "P50 (TWh)": fan_t.p50, "P90 (TWh)": fan_t.p90})
    t3 = pd.DataFrame({
        "Contracted but unused pool": ps.pool,
        "Growth 2025 to 2030, P10 (MW)": ps.growth_2030_mw_p10, "P50 (MW)": ps.growth_2030_mw_p50,
        "P90 (MW)": ps.growth_2030_mw_p90, "Growth, P50 (TWh)": ps.growth_2030_twh_p50,
        "Of which existing fleet, P50 (MW)": ps.existing_growth_2030_mw_p50,
        "Draws reaching MVZ low (%)": ps.share_draws_reach_mvz_low_visible * 100,
        "Draws reaching MVZ high (%)": ps.share_draws_reach_mvz_high_visible * 100,
        "New load needed, MVZ high, P50 (MW)": ps.new_load_needed_mvz_high_mw_p50,
        "Year-one fill needed, MVZ low (%)": ps.year_one_growth_needed_mvz_low * 100,
        "Year-one fill needed, MVZ high (%)": ps.year_one_growth_needed_mvz_high * 100})
    for col in t3.columns[1:]:
        if "(MW)" in col:
            t3[col] = (t3[col] / 10).round() * 10
    ui.numbers([("New load needed by 2030 (ICT share 0%)", t1, {c: "%.0f" for c in t1.columns[1:]}),
                ("Contracted-pool sensitivity, visible routes only, ICT share 0%", t3,
                 {**{c: "%.0f" for c in t3.columns[1:]}, "Growth, P50 (TWh)": "%.1f"}),
                ("Demand fan, visible routes, before the slider", t2,
                 {"Year": "%d", "P10 (TWh)": "%.1f", "P50 (TWh)": "%.1f", "P90 (TWh)": "%.1f"})])
    ui.caveats([
        "Growth basis counts all MVZ 'Datacenters & ICT' growth as data centres unless you set the ICT share.",
        "Needs are P50 values. Existing-contract growth (about "
        f"{ui.mw(nd['existing'])}) is netted out of every bar, so the bars compare like with like.",
        "The visible routes are a floor. They leave out the queue outside the seven congested areas, whose "
        "connection dates are not public.",
        "With an ICT share of 25%, MVZ growth is cut by a quarter. Existing-contract growth is not.",
        "Contracted pool: the base is a working range of 0.5 to 1.2 GW. TenneT's 2025 Noord-Holland congestion "
        "study counts 2,100 MW contracted but not in service in that region alone. The 3.0 GW national figure is a "
        "working assumption. Every pool keeps the existing-fleet ramp calibrated to CBS (+12% in 2025).",
        "Year-one fill: how much the existing fleet would have to grow from 2025 to 2026, as a share of 2025 load, "
        "for the P50 to reach the MVZ path with visible routes only. Blank means not reachable at any speed at the "
        "drawn utilisation.",
    ])


def fill_text(ps: pd.DataFrame) -> str:
    """Plain sentence on how fast the pool would have to fill, from the pool sweep."""
    nh, big = ps.iloc[1], ps.iloc[-1]
    cbs = 12
    hi = big.year_one_growth_needed_mvz_high
    parts = []
    if pd.notna(hi):
        parts.append(f"To reach MVZ high, a 3.0 GW pool would have to fill about {round(hi * 100 / cbs)} times "
                     f"faster than the CBS trend ({hi:.0%} growth in the first year, against {cbs}%).")
    if pd.isna(nh.year_one_growth_needed_mvz_high):
        parts.append("A 2.1 GW pool cannot reach MVZ high at any speed.")
    return " ".join(parts)


def pool_chart(ict: float = 0.0) -> None:
    """The contracted-pool sweep, beside the visible-routes floor."""
    ps = calc.pool_sweep()
    labels = ["Base pool", "2.1 GW pool", "3.0 GW pool"]
    fig = go.Figure(go.Bar(
        y=labels, x=ps.growth_2030_mw_p50, orientation="h", marker_color=ui.MODEL,
        error_x=dict(type="data", symmetric=False, array=ps.growth_2030_mw_p90 - ps.growth_2030_mw_p50,
                     arrayminus=ps.growth_2030_mw_p50 - ps.growth_2030_mw_p10, color=ui.GREY, thickness=1.5),
        text=[ui.mw(v) for v in ps.growth_2030_mw_p50], textposition="inside", textangle=0,
        insidetextanchor="middle", constraintext="none", textfont=dict(size=12),
        customdata=np.c_[ps.growth_2030_mw_p10, ps.growth_2030_mw_p90],
        hovertemplate="%{y}: P50 %{x:,.0f} MW (P10 %{customdata[0]:,.0f}, P90 %{customdata[1]:,.0f})<extra></extra>"))
    low_target = float(ps.mvz_low_growth_mw.iat[0]) * (1 - ict)
    for s, col in (("low", ui.MVZ_LOW), ("high", ui.MVZ_HIGH)):
        v = float(ps[f"mvz_{s}_growth_mw"].iat[0]) * (1 - ict)
        fig.add_vline(x=v, line=dict(color=col, width=2, dash="dot"))
        fig.add_annotation(x=v, y=1.02, yref="paper", text=f"MVZ {s}", showarrow=False, yanchor="bottom",
                           xanchor="right", font=dict(color=col, size=13))
    reach = float((ps.growth_2030_mw_p90 >= low_target).max())
    fig.update_yaxes(autorange="reversed")
    fig.update_xaxes(title_text="Growth 2025 to 2030 (average MW)", range=[0, 1400])
    title = ("No pool size reaches MVZ low by 2030 at the CBS pace" if not reach else
             "A bigger contracted pool still falls short of MVZ high at the CBS pace")
    ui.hero(fig, title,
            "Data-centre load growth from 2025 to 2030 with visible routes only, by size of the contracted but unused "
            "pool: base 0.5 to 1.2 GW, 2.1 GW (TenneT Noord-Holland study), 3.0 GW (national). Average MW, P50, "
            f"whiskers P10 to P90, ICT share {ict:.0%}. Dotted: growth each MVZ path needs.",
            "This study, 10,000 draws per pool. 2.1 GW: TenneT congestion study Noord-Holland 2025. "
            "3.0 GW: working assumption.", height=320)

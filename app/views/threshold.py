"""Page 2. The Dutch 400 MW and threshold X."""
from __future__ import annotations

import numpy as np
import pandas as pd
import plotly.graph_objects as go
import streamlit as st

import calc
import ui
from views import overview


def render() -> None:
    trig = ui.csv("v3_cbs_trigger.csv")
    t = trig[(trig.year.astype(str) == "2030") & (trig.basis == "growth")].set_index("ict_share").cbs_trigger_twh
    ui.headline("In TenneT's coordinated run, the Dutch 400 MW returns when CBS-measured data-centre use passes "
                f"about {float(t.loc[0.25]):.1f} to {float(t.loc[0.0]):.1f} TWh in 2030", robust="threshold")
    st.caption("The trigger rests only on TenneT's two runs and the identity below. CBS measured 5.7 TWh in 2025. "
               "The lower end applies if a quarter of MVZ's 'Datacenters & ICT' growth is ICT, the upper end if none "
               "is. If a split of this category is published, it would settle the question.")
    overview.cbs_gauge(extra=int(st.session_state["extra"]))

    st.subheader("Room left on our model")
    st.markdown(ui.badge_md("x") + " Threshold X is how much extra new data-centre load, beyond a draw of our "
                "demand model, fits before the coordinated need returns. It is measured from our median draw, so it "
                "is only as good as that model.")
    c = st.columns([2, 2.8, 2, 2.4, 1])
    with c[0]:
        case = ui.control("seg", "case", "Case", list(ui.CASE_SHORT),
                          fmt=lambda v: "Coordinated" if v == "coordinated" else "Only NL")
    with c[1]:
        extra = ui.control("slider", "extra", "Extra DC load, 2030 (MW)", min_value=0, max_value=1000, step=50)
    with c[2]:
        ict = ui.control("seg", "ict", "ICT share of MVZ growth", [0.0, 0.25], fmt=lambda v: f"{v:.0%}")
    with c[3]:
        year = ui.control("seg", "year", "Year", ["2030", "DY2029-30"],
                          fmt=lambda v: "Delivery year 2029-30" if v == "DY2029-30" else "Calendar 2030")
    with c[4]:
        ui.terms("Coordinated case", "Only-NL case", "Threshold X", "Identity", "Firm capacity")
    ylab = "delivery year 2029-30" if year == "DY2029-30" else "calendar 2030"
    ui.showing(ui.CASE_SHORT[case], ylab, f"ICT share {ict:.0%}", ui.extra_text(extra), "P50 of 10,000 draws")

    xr = calc.x_row(year, ict)
    xa, xb = calc.x_range(year)
    nc = calc.need_curves(year, ict)
    xc = calc.corrected_x(year, ict)
    share_c = calc.corrected_need_share(year, ict)
    coord_at = float(np.interp(extra, nc.extra_mw, nc.coordinated))
    only_nl_at = float(np.interp(extra, nc.extra_mw, nc.only_nl))
    if case == "coordinated":
        active_metric = (
            "Active case (Coordinated): Dutch need at P50",
            ui.gw(coord_at, 2),
            f"At {ui.extra_text(extra)} (Only NL: {ui.gw(only_nl_at, 2)}).",
        )
    else:
        active_metric = (
            "Active case (Only NL): Dutch need at P50",
            ui.gw(only_nl_at, 2),
            f"At {ui.extra_text(extra)} (Coordinated: {ui.gw(coord_at, 2)}). At 0 MW extra: {ui.gw(float(nc.only_nl.iat[0]), 1)}.",
        )
    ui.metrics([
        ("Room left, model as published (X, P50)", ui.mw(float(xr.x_p50)),
         f"At ICT share {ict:.0%}. Across ICT shares 25% and 0%: {ui.rng(xa, xb, 'MW')}. " + ui.tip("Threshold X")),
        ("Room left, back-test-corrected median", ui.mw(xc) if xc > 0 else "none: the need returns",
         f"Draws scaled by the mean back-test error against CBS, ICT share {ict:.0%}. The coordinated need returns "
         f"in {share_c:.0%} of corrected draws."),
        active_metric,
    ])

    zero_end = float(nc[nc.coordinated <= 1e-9].extra_mw.max()) if (nc.coordinated <= 1e-9).any() else 0.0
    fig = go.Figure()
    fig.add_vrect(x0=0, x1=zero_end, fillcolor="rgba(0,158,115,0.08)", line_width=0, layer="below")
    fig.add_annotation(x=zero_end / 2, y=4.15, text="Coordinated need is zero", showarrow=False,
                       font=dict(color=ui.GREEN, size=13))
    fig.add_vrect(x0=xr.x_p10, x1=min(xr.x_p90, 1000), fillcolor="rgba(0,114,178,0.10)", line_width=0, layer="below")
    fig.add_vline(x=xr.x_p50, line=dict(color=ui.BLUE, width=1.5, dash="dash"))
    fig.add_trace(go.Scatter(
        x=nc.extra_mw, y=nc.only_nl, mode="lines",
        line=dict(color=ui.VERMILLION if case == "only NL" else ui.GREY, width=4.0 if case == "only NL" else 2.5),
        hovertemplate="%{x:,.0f} MW extra: only NL needs %{y:.2f} GW<extra></extra>",
    ))
    fig.add_trace(go.Scatter(
        x=nc.extra_mw, y=nc.coordinated, mode="lines",
        line=dict(color=ui.BLUE, width=4.0 if case == "coordinated" else 2.5),
        hovertemplate="%{x:,.0f} MW extra: coordinated needs %{y:.2f} GW<extra></extra>",
    ))
    fig.add_vline(x=extra, line=dict(color=ui.INK, width=1.2, dash="dot"))
    fig.add_trace(go.Scatter(
        x=[extra, extra], y=[coord_at, only_nl_at], mode="markers",
        marker=dict(
            size=[13 if case == "coordinated" else 9, 13 if case == "only NL" else 9],
            color=[ui.BLUE, ui.VERMILLION if case == "only NL" else ui.GREY],
            line=dict(color=ui.INK, width=2),
        ),
        hovertemplate=f"Active ({extra:,} MW): %{{y:.2f}} GW<extra></extra>",
    ))
    act_y = coord_at if case == "coordinated" else only_nl_at
    fig.add_annotation(
        x=extra, y=act_y, ax=55 if extra < 750 else -80, ay=-35, arrowhead=2, arrowcolor=ui.INK,
        text=f"<b>Active ({extra:,} MW)</b><br>Coord: {coord_at:.2f} GW · Only NL: {only_nl_at:.2f} GW",
        font=dict(color=ui.INK, size=12), bgcolor="rgba(255,255,255,0.85)",
    )
    ui.end_label(fig, 1000, float(nc.only_nl.iat[-1]), "Only NL", ui.VERMILLION if case == "only NL" else ui.GREY)
    ui.end_label(fig, 1000, float(nc.coordinated.iat[-1]), "Coordinated", ui.BLUE)
    fig.add_annotation(x=xr.x_p50, y=0.4, ax=60, ay=-60, arrowhead=2, arrowcolor=ui.BLUE,
                       text=f"Model as published: {ui.mw(xr.x_p50)}<br>(band P10 to P90)",
                       font=dict(color=ui.BLUE, size=13))
    fig.add_vline(x=max(xc, 0), line=dict(color=ui.VERMILLION, width=2, dash="dot"))
    fig.add_annotation(x=max(xc, 0), y=1.3, ax=70, ay=-30, arrowhead=2, arrowcolor=ui.VERMILLION,
                       text=("Back-test-corrected median: " + (ui.mw(xc) if xc > 0 else "need already returns")),
                       font=dict(color=ui.VERMILLION, size=13), xanchor="left")
    fig.update_xaxes(title_text="Extra new data-centre load by 2030 (average MW)", range=[0, 1130])
    fig.update_yaxes(title_text="Dutch firm capacity to add (GW)", range=[0, 4.4])
    ui.hero(fig, "Room left on our model before the coordinated need returns. Alone, the Netherlands needs about "
                 f"{ui.gw(float(nc.only_nl.iat[0]), 1)} either way",
            f"P50 Dutch firm capacity to add ({ylab}, GW) against extra new data-centre load by 2030 (MW). "
            "Blue band: X from P10 to P90 on the model as published. Dotted line: X for the back-test-corrected median.",
            "TenneT MVZ 2026 table 4-4 (0.4 and 3.7 GW), the identity, 10,000 data-centre draws.", height=420)

    a, b = st.columns([2, 3])
    with a:
        fig = go.Figure(go.Bar(x=["Flat data-centre load", "Perfectly firm capacity"], y=[1, 1],
                               marker_color=[ui.YELLOW, ui.BLUE], text=["1 MW less", "1 MW less"],
                               textposition="inside", hovertemplate="%{x}: 1 MW<extra></extra>"))
        fig.update_yaxes(visible=False)
        st.plotly_chart(ui.style(fig, 200), config={"displayModeBar": False}, width="stretch")
    with b:
        st.markdown("#### The identity behind the volumes")
        st.markdown("1 MW less flat data-centre load means 1 MW less perfectly firm capacity (MVZ 2026 "
                    "footnote 20). Flat load and firm capacity cancel in every hour. So each draw moves TenneT's "
                    "published need one for one.")

    ps = calc.pool_sweep()
    yk = "2030" if year == "2030" else "dy"
    pool_txt = " ".join(f"A {lab} pool gives {ui.rng(r[f'x_{yk}_ict25_p50'], r[f'x_{yk}_ict0_p50'], 'MW')}."
                        for lab, (_, r) in zip(("2.1 GW", "3.0 GW"), list(ps.iterrows())[1:]))
    st.caption(f"Contracted-pool sensitivity: a bigger unused pool lowers X. {pool_txt} The coordinated need stays "
               f"zero at 0 MW extra in {ps[f'share_draws_coord_zero_{yk}'].min():.0%} of draws for every pool size.")
    ui.means([
        f"The Dutch share of a coordinated solution (0.4 GW) is smaller than the uncertainty in one demand "
        f"category. X alone spans {ui.rng(xr.x_p10, xr.x_p90, 'MW')} from P10 to P90.",
        f"Alone, the Netherlands still needs about {ui.gw(float(nc.only_nl.iat[0]), 1)}, because part of what it "
        "adds leaks to its neighbours.",
        "So whether neighbours act matters more for the Dutch volume than the data-centre forecast does.",
    ])
    x = ui.csv("volume_threshold_x.csv")
    t1 = pd.DataFrame({"Year": x.year, "ICT share (%)": x.ict_share * 100, "X P10 (MW)": (x.x_p10 / 10).round() * 10,
                       "X P50 (MW)": (x.x_p50 / 10).round() * 10, "X P90 (MW)": (x.x_p90 / 10).round() * 10,
                       "X below 0 (% draws)": x.share_draws_x_below_0 * 100})
    t2 = pd.DataFrame({"Extra DC load (MW)": nc.extra_mw, "Only NL need, P50 (GW)": nc.only_nl,
                       "Coordinated need, P50 (GW)": nc.coordinated})
    ui.numbers([("Threshold X", t1, {"ICT share (%)": "%.0f%%", "X P10 (MW)": "%.0f", "X P50 (MW)": "%.0f",
                                     "X P90 (MW)": "%.0f", "X below 0 (% draws)": "%.1f%%"}),
                ("Contracted-pool sensitivity (threshold X P50, MW)", pd.DataFrame({
                    "Contracted but unused pool": ps.pool,
                    "Calendar 2030, ICT 0%": ps.x_2030_ict0_p50.round(-1),
                    "Calendar 2030, ICT 25%": ps.x_2030_ict25_p50.round(-1),
                    "Delivery year 2029-30, ICT 0%": ps.x_dy_ict0_p50.round(-1),
                    "Delivery year 2029-30, ICT 25%": ps.x_dy_ict25_p50.round(-1),
                    "Coordinated need at 0 MW extra, P50 (GW)": ps.coord_need_2030_gw_p50,
                    "Only NL need at 0 MW extra, P50 (GW)": ps.only_nl_need_2030_gw_p50}),
                 {"Coordinated need at 0 MW extra, P50 (GW)": "%.1f", "Only NL need at 0 MW extra, P50 (GW)": "%.1f",
                  **{c: "%.0f" for c in ("Calendar 2030, ICT 0%", "Calendar 2030, ICT 25%",
                                         "Delivery year 2029-30, ICT 0%", "Delivery year 2029-30, ICT 25%")}}),
                (f"Dutch need against extra load ({ylab}, ICT share {ict:.0%})", t2,
                 {"Extra DC load (MW)": "%.0f", "Only NL need, P50 (GW)": "%.2f",
                  "Coordinated need, P50 (GW)": "%.2f"})])
    ui.caveats([
        "Volumes come from TenneT's published runs plus the identity, not from this study's adequacy model.",
        "The 3.7 GW only-NL run for 2030 is unchanged by the October 2026 correction.",
        "Extra load is new data-centre load beyond existing contracts and the time-bound headroom sites.",
        "No public split of 'Datacenters & ICT' exists. The two ICT shares bracket it.",
    ])

"""Page 2. The Dutch 400 MW and threshold X."""
from __future__ import annotations

import pandas as pd
import plotly.graph_objects as go
import streamlit as st

import calc
import ui


def render() -> None:
    x25, x0 = calc.x_range("2030")
    ui.headline("In TenneT's coordinated run, the Dutch 400 MW disappears unless new data-centre load passes about "
                f"{ui.rng(x25, x0, 'MW')} by 2030", robust="threshold")
    c = st.columns([2, 3, 1])
    with c[0]:
        ict = ui.control("seg", "ict", "Share of MVZ growth that is ICT", [0.0, 0.25], fmt=lambda v: f"{v:.0%}")
    with c[1]:
        year = ui.control("seg", "year", "Year", ["2030", "DY2029-30"],
                          fmt=lambda v: "Delivery year 2029-30" if v == "DY2029-30" else "Calendar 2030")
    with c[2]:
        ui.terms("Coordinated case", "Only-NL case", "Threshold X", "Identity", "Firm capacity")
    ylab = "delivery year 2029-30" if year == "DY2029-30" else "calendar 2030"
    ui.showing(ylab, f"ICT share {ict:.0%}", "P50 of 10,000 draws")

    xr = calc.x_row(year, ict)
    xa, xb = calc.x_range(year)
    nc = calc.need_curves(year, ict)
    ui.metrics([
        ("Threshold X, P50 (ICT share 25% to 0%)", ui.rng(xa, xb, "MW"), ui.tip("Threshold X")),
        ("Only NL: Dutch need at P50", ui.gw(float(nc.only_nl.iat[0]), 1), "At 0 MW extra connections."),
        ("Coordinated: Dutch need at P50", ui.gw(float(nc.coordinated.iat[0]), 1), "At 0 MW extra connections."),
    ])

    zero_end = float(nc[nc.coordinated <= 1e-9].extra_mw.max()) if (nc.coordinated <= 1e-9).any() else 0.0
    fig = go.Figure()
    fig.add_vrect(x0=0, x1=zero_end, fillcolor="rgba(0,158,115,0.08)", line_width=0, layer="below")
    fig.add_annotation(x=zero_end / 2, y=4.15, text="Coordinated need is zero", showarrow=False,
                       font=dict(color=ui.GREEN, size=13))
    fig.add_vrect(x0=xr.x_p10, x1=min(xr.x_p90, 1000), fillcolor="rgba(0,114,178,0.10)", line_width=0, layer="below")
    fig.add_vline(x=xr.x_p50, line=dict(color=ui.BLUE, width=1.5, dash="dash"))
    fig.add_trace(go.Scatter(x=nc.extra_mw, y=nc.only_nl, mode="lines", line=dict(color=ui.GREY, width=2.5),
                             hovertemplate="%{x:,.0f} MW extra: only NL needs %{y:.2f} GW<extra></extra>"))
    fig.add_trace(go.Scatter(x=nc.extra_mw, y=nc.coordinated, mode="lines", line=dict(color=ui.BLUE, width=3.5),
                             hovertemplate="%{x:,.0f} MW extra: coordinated needs %{y:.2f} GW<extra></extra>"))
    ui.end_label(fig, 1000, float(nc.only_nl.iat[-1]), "Only NL", ui.GREY)
    ui.end_label(fig, 1000, float(nc.coordinated.iat[-1]), "Coordinated", ui.BLUE)
    fig.add_annotation(x=xr.x_p50, y=0.4, ax=60, ay=-60, arrowhead=2, arrowcolor=ui.BLUE,
                       text=f"X P50: {ui.mw(xr.x_p50)}<br>(band P10 to P90)", font=dict(color=ui.BLUE, size=13))
    fig.update_xaxes(title_text="Extra new data-centre load by 2030 (average MW)", range=[0, 1130])
    fig.update_yaxes(title_text="Dutch firm capacity to add (GW)", range=[0, 4.4])
    ui.hero(fig, "Below X the coordinated need is zero. Alone, the Netherlands needs about "
                 f"{ui.gw(float(nc.only_nl.iat[0]), 1)} either way",
            f"P50 Dutch firm capacity to add ({ylab}, GW) against extra new data-centre load by 2030 (MW). "
            "Blue band: X from P10 to P90.",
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

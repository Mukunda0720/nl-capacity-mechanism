"""Page: procurement policy under the Commission's band (CISAF), data centres that cover their own load (C2) and a
queue charge (C3). Every euro figure is shown at both ends of the bid rule. Transfers are shown apart from system
savings.
"""
from __future__ import annotations

import numpy as np
import pandas as pd
import plotly.graph_objects as go
import streamlit as st

import ui

RULES = ("default", "Belgian-calibrated")
RULE_LAB = {"default": "Default bid rule (r = 0.5)", "Belgian-calibrated": "Belgian-calibrated (r = 0.28)"}
BASE = "MVZ high target, 90.0% at T-4, top-up to MVZ high"
REF = "Buy MVZ high at T-4 (100%, not compliant)"
POLICY_LAB = {
    REF: "Reference: all of MVZ high at T-4 (not compliant)",
    BASE: "Baseline: 90% at T-4, top-up to MVZ high",
    "MVZ high target, 87.5% at T-4, top-up to MVZ high": "87.5% at T-4, top-up to MVZ high",
    "MVZ high target, 75.0% at T-4, top-up to MVZ high": "75% at T-4, top-up to MVZ high",
    "MVZ high target, 90.0% at T-4, top-up to the evidence": "90% at T-4, top-up to the evidence",
    "MVZ high target, 87.5% at T-4, top-up to the evidence": "87.5% at T-4, top-up to the evidence",
    "MVZ high target, 75.0% at T-4, top-up to the evidence": "75% at T-4, top-up to the evidence",
    "Best compliant T-4 share, top-up to the evidence": "Best share in the band, top-up to the evidence",
}
C2_LAB = {"V1 bring your own firmness": "Own firm capacity (Irish-style rule)",
          "V2 adequacy-only interruptible contract (proposal)": "Adequacy-only interruptible contract (proposal)",
          "V3 existing backup counts": "Existing backup counts"}
DESIGN = {"sloped": "sloped", "stepped": "clear"}


def _r(a: float, b: float, unit: str) -> str:
    """Bid-rule range, default first and Belgian-calibrated second, or one value when both round the same."""
    return ui.bid(a, b, unit)


def _signed(a: float, b: float, unit: str) -> str:
    """A change as 'falls by X to Y' or 'rises by'."""
    if a <= 0 and b <= 0:
        return "falls by " + _r(-a, -b, unit)
    if a >= 0 and b >= 0:
        return "rises by " + _r(a, b, unit)
    return (f"changes by EUR {a:+,.0f} to {b:+,.0f} M" if unit == "EUR M" else f"changes by {a:+,.1f} to {b:+,.1f}")


def _ends(df: pd.DataFrame, col: str) -> tuple[float, float]:
    d = df.set_index("bid_rule")[col]
    return float(d["default"]), float(d["Belgian-calibrated"])


def _dumbbell(rows: list[tuple[str, float, float, bool]], xlab: str, base_x: float | None = None) -> go.Figure:
    fig = go.Figure()
    ys = [r[0] for r in rows][::-1]
    for lab, a, b, hl in rows:
        col = ui.BLUE if hl else ui.GREY
        fig.add_trace(go.Scatter(x=[min(a, b), max(a, b)], y=[lab, lab], mode="lines", line=dict(color=col, width=6),
                                 opacity=0.35, hoverinfo="skip"))
        fig.add_trace(go.Scatter(x=[a], y=[lab], mode="markers", marker=dict(color=ui.BLUE, size=12, symbol="circle"),
                                 name=RULE_LAB["default"], hovertemplate=f"{lab}<br>Default rule: EUR %{{x:,.0f}} M<extra></extra>"))
        fig.add_trace(go.Scatter(x=[b], y=[lab], mode="markers", marker=dict(color=ui.ORANGE, size=12, symbol="diamond"),
                                 name=RULE_LAB["Belgian-calibrated"],
                                 hovertemplate=f"{lab}<br>Belgian-calibrated: EUR %{{x:,.0f}} M<extra></extra>"))
    if base_x is not None:
        fig.add_vline(x=base_x, line=dict(color=ui.INK, width=1, dash="dot"))
    names = set()
    for t in fig.data:
        if t.name in names or t.name is None:
            t.showlegend = False
        else:
            names.add(t.name)
    xs = [v for _, a, b, _ in rows for v in (a, b)]
    pad = max(15.0, (max(xs) - min(xs)) * 0.15) if xs else 20.0
    fig.update_yaxes(categoryorder="array", categoryarray=ys)
    fig.update_xaxes(title_text=xlab, range=[max(0.0, min(xs) - pad), max(xs) + pad] if xs else None)
    return fig


def render() -> None:
    ui.headline("Under the Commission's band, the choice is what the T-1 top-up is sized to", robust="price")
    st.info("**Design for later delivery years.** Under the design direction of TenneT, the ministry and ACM the first "
            "three delivery years buy 100% at Y-1, and the 75% to 90% band at Y-4 applies from 2032-33. This page "
            "shows that later design on the 2029-30 system, with pay-as-clear. The Overview gives the design "
            "direction for 2029-30.")
    st.caption("The Commission's target model sets the main auction, four to six years ahead, at 75% to 90% of the "
               "target demand (CISAF, C/2025/3602, Annex I, criterion 10). A T-1 auction is therefore part of any "
               "compliant design. Every euro figure is shown at both ends of the bid rule: our default and a rule "
               "calibrated to Belgian bids.")
    c = st.columns([2, 2, 3, 3])
    with c[0]:
        case = ui.control("seg", "case", "Case", list(ui.CASE_SHORT),
                          fmt=lambda v: "Coordinated" if v == "coordinated" else "Only NL")
    with c[1]:
        design = st.segmented_control("Pricing design", ["sloped", "stepped"], default="sloped",
                                      format_func=lambda v: {"sloped": "Clear, sloped", "stepped": "Clear, vertical"}[v],
                                      key="pol_design") or "sloped"
    with c[2]:
        view = st.segmented_control("Show", ["volume", "c2", "c3"], default="volume", key="pol_view",
                                    format_func=lambda v: {"volume": "Volume policy", "c2": "Data centres cover load",
                                                           "c3": "Queue charge"}[v]) or "volume"
    with c[3]:
        new_t1 = st.toggle("New batteries and demand response can bid at T-1", value=True, key="pol_t1new",
                           help="CISAF expects adjustment auctions to take into account the lead time for demand "
                                "response and storage. Priced at net CONE (working assumption).")
    a, b = st.columns([7, 1])
    with a:
        ui.showing(ui.CASE_SHORT[case], "pay-as-clear with " + ("sloped" if design == "sloped" else "vertical") +
                   " demand", "mothball rate 30%", "baseline: 90% of MVZ high at T-4, top-up to MVZ high")
    with b:
        ui.terms("CISAF band", "Compliant baseline", "Bid rule", "System resource cost", "Transfer",
                 "Cross-border Y-1 (Nov 18)")
    if view == "volume":
        _volume(case, DESIGN[design], new_t1)
    elif view == "c2":
        _c2(case, DESIGN[design])
    else:
        _c3(case, DESIGN[design])
    _diagnostics(case, DESIGN[design])
    ui.about()


def _volume(case: str, design: str, new_t1: bool) -> None:
    d = ui.csv("v3_cisaf_policies.csv")
    d = d[(d.case == case) & (d.design == design) & (d.t1_new == new_t1)]
    get = lambda pol, col: _ends(d[d.policy == pol], col)
    base = get(BASE, "total")
    ev = get("MVZ high target, 90.0% at T-4, top-up to the evidence", "total")
    sav = (base[0] - ev[0], base[1] - ev[1])
    best = get("Best compliant T-4 share, top-up to the evidence", "saving_vs_compliant_base")
    sav_pct = (sav[0] / base[0], sav[1] / base[1])
    meet = get("MVZ high target, 90.0% at T-4, top-up to the evidence", "share_meeting")
    ref = get(REF, "total")
    ui.metrics([
        ("Compliant baseline, cost a year", _r(*base, "EUR M"),
         "90% of MVZ high at T-4, top-up to MVZ high at T-1. Default bid rule to Belgian-calibrated."),
        ("System saving: size the top-up to the evidence", _r(*sav, "EUR M") + " a year",
         "Same T-4 share (90%), same reliability. This is a saving in resource cost, not a transfer."),
        ("System saving (% of baseline)", _r(*sav_pct, "%"),
         "Evidence-sized Y-1 top-up saving as a share of the compliant baseline cost."),
        ("Draws meeting the standard", _r(*meet, "%"), "Shortfall measured against each draw's own need."),
    ])
    rows = []
    for pol, lab in POLICY_LAB.items():
        x = d[d.policy == pol]
        if len(x):
            a, b = _ends(x, "total")
            rows.append((lab, a, b, pol == BASE))
    fig = _dumbbell(rows, "Expected cost, EUR M a year", base_x=None)
    ui.hero(fig, "Cost of each policy at both ends of the bid rule",
            "Circles: default bid rule. Diamonds: Belgian-calibrated rule. The highlighted row is the compliant "
            "baseline. The reference row is not compliant.",
            "own model, results/v3_cisaf_policies.csv", height=430, legend=True)
    if case == "only NL" and not new_t1:
        st.warning("Without new resources at T-1, a 90% main auction leaves too little existing capacity for the "
                   "top-up. The standard is then met in only " + ui.pct(meet[0]) + " of draws.")
    ui.means([
        f"**The band does most of the work.** Ninety percent of MVZ high lies below the median need the evidence "
        f"supports. The compliant baseline costs {_r(ref[0] - base[0], ref[1] - base[1], 'EUR M')} less than "
        "buying all of MVZ high at T-4, if T-1 bids are competitive.",
        f"**The open choice.** Sizing the T-1 top-up to the evidence saves {_r(*sav, 'EUR M')} a year at equal "
        f"reliability. Choosing the T-4 share within the band as well saves {_r(*best, 'EUR M')}.",
        "**The bid rule matters less here.** Both ends buy the top-up from the same units left over at T-4, so the "
        "range is narrow in the coordinated case.",
    ])

    xb = ui.v3_cisaf_xb(case=case, design=design)
    st.subheader("Cross-border Y-4 / Y-1 reservation (CISAF Annex I fn. 6)")
    st.caption(
        "When cross-border capacity cannot bid at Y-4, CISAF fn. 6 requires reserving at least 10% of target "
        "demand plus MEC for Y-1. At MEC = 2.22 GW (15% of coordinated target), Y-4 is capped at 75% (25% Y-1 "
        "reservation, matching TenneT's 18 Nov 2026 default). In coordinated runs, Art. 26 target gross-up prices "
        "explicit cross-border imports. In Only NL, foreign Y-1 entry replaces domestic new build."
    )
    mec = float(ui.control(
        "select_slider", "mec", "Cross-border MEC (GW)", [0.0, 1.5, 2.22, 2.5, 3.7],
        fmt=lambda v: f"{v:.2f}" if v == 2.22 else f"{v:.1f}",
    ))
    xb_p_mask = xb.p_xb_keur.isna() if np.isclose(mec, 0.0) else np.isclose(xb.p_xb_keur, 14.01)
    xb_sel = xb[np.isclose(xb.mec_gw, mec) & xb_p_mask]
    xb_mvz = _ends(xb_sel[xb_sel.sized == "MVZ high"], "total")
    xb_ev = _ends(xb_sel[xb_sel.sized == "evidence"], "total")
    t4_sel = float(xb_sel.t4_max_share.iloc[0])
    piv_mvz = float(xb_sel[xb_sel.sized == "MVZ high"].pivotal_share_t1.mean())
    piv_ev = float(xb_sel[xb_sel.sized == "evidence"].pivotal_share_t1.mean())
    ui.metrics([
        (f"Y-4 cap at MEC = {mec:g} GW", ui.pct(t4_sel, 1), f"Reserves {1 - t4_sel:.1%} for Y-1 (CISAF fn. 6)."),
        (f"Total cost at MEC = {mec:g} GW (MVZ high)", _r(*xb_mvz, "EUR M") + "/yr",
         f"Evidence-sized Y-1: {_r(*xb_ev, 'EUR M')}/yr."),
        (f"Y-1 pivotal share at MEC = {mec:g} GW", f"{piv_mvz:.0%} to {piv_ev:.0%}",
         "MVZ high vs evidence-sized Y-1 top-up (all-plants ownership)."),
    ])
    xb_plot = xb[xb.p_xb_keur.isna() | np.isclose(xb.p_xb_keur, 14.01)].sort_values("mec_gw")
    fig_xb = go.Figure()
    for sz, dash in (("MVZ high", "solid"), ("evidence", "dot")):
        for rule, col, sym in (("default", ui.BLUE, "circle"), ("Belgian-calibrated", ui.ORANGE, "diamond")):
            sub_x = xb_plot[(xb_plot.sized == sz) & (xb_plot.bid_rule == rule)]
            fig_xb.add_trace(go.Scatter(
                x=sub_x.mec_gw, y=sub_x.total, mode="lines+markers",
                name=f"{RULE_LAB[rule]}, {sz}",
                line=dict(color=col, width=2.5, dash=dash), marker=dict(size=9, symbol=sym),
                hovertemplate=f"{rule} ({sz})<br>MEC %{{x:.2f}} GW: EUR %{{y:,.0f}} M<extra></extra>",
            ))
            act_x = sub_x[np.isclose(sub_x.mec_gw, mec)]
            if len(act_x):
                fig_xb.add_trace(go.Scatter(
                    x=act_x.mec_gw, y=act_x.total, mode="markers", showlegend=False,
                    marker=dict(size=15, symbol=sym, color=col, line=dict(color=ui.INK, width=2.5)),
                    hoverinfo="skip",
                ))
    fig_xb.add_vline(x=mec, line=dict(color=ui.VERMILLION, width=1.8, dash="dash"))
    fig_xb.add_annotation(x=mec, y=1.02, yref="paper",
                          text=f"Active MEC = {mec:g} GW ({1 - t4_sel:.0%} Y-1)",
                          showarrow=False, font=dict(color=ui.VERMILLION, size=12))
    fig_xb.update_xaxes(title_text="Maximum Entry Capacity, MEC (GW derated)")
    fig_xb.update_yaxes(title_text="Expected annual cost (EUR M/yr)", rangemode="tozero")
    ui.hero(fig_xb, "CISAF fn. 6 Y-4 / Y-1 reservation across MEC and Art. 26 gross-up",
            "Expected total cost across MEC = 0 to 3.7 GW (lower foreign bid 14.01 kEUR/MW/yr shown). Solid: Y-1 "
            "sized to MVZ high. Dotted: Y-1 sized to evidence.",
            "own model, results/v3_cisaf_xb.csv", height=360, legend=True)

    ui.numbers([
        ("CISAF policies", d[["policy", "bid_rule", "t4_share", "t4_gw", "t1_gw", "t1_new_gw", "total",
                              "share_meeting", "saving_vs_compliant_base"]],
         {"total": "%.0f", "t4_share": "%.3f", "t4_gw": "%.2f", "t1_gw": "%.2f", "t1_new_gw": "%.2f",
          "share_meeting": "%.3f", "saving_vs_compliant_base": "%.0f"}),
        ("CISAF fn. 6 cross-border Y-4 / Y-1 reservation", xb[["bid_rule", "mec_gw", "p_xb_keur", "t4_max_share",
                                                               "sized", "t4_gw", "t1_dom_gw", "t1_xb_gw", "t1_new_gw",
                                                               "total", "pivotal_share_t1",
                                                               "saving_vs_compliant_base"]],
         {"mec_gw": "%.2f", "p_xb_keur": "%.2f", "t4_max_share": "%.3f", "t4_gw": "%.2f", "t1_dom_gw": "%.2f",
          "t1_xb_gw": "%.2f", "t1_new_gw": "%.2f", "total": "%.0f", "pivotal_share_t1": "%.2f",
          "saving_vs_compliant_base": "%+.0f"}),
    ])
    ui.caveats(["Exploratory: the euros depend on our public supply curve.",
                "T-1 buys from existing units left at T-4 at their own costs. Market power at T-1 would raise the "
                "baseline's cost. On the baseline an owner is pivotal in 20% to 80% of coordinated draws, depending on the "
                "plant list. Once the top-up is sized to the evidence, in at most 8%.",
                "CISAF fn. 6 cross-border runs apply Art. 26 gross-up in coordinated runs and un-grossed relief in "
                "Only NL, with fragmented foreign entry (top foreign owner capped at 20% of MEC).",
                "New short-lead resources at T-1 are priced at net CONE (working assumption)."])


def _c2(case: str, design: str) -> None:
    d = ui.csv("v3_c2_firmness.csv")
    d = d[(d.case == case) & (d.design == design)]
    c = st.columns([3, 2, 3])
    with c[0]:
        var = st.selectbox("Rule for data centres", list(C2_LAB), format_func=C2_LAB.get, key="pol_c2var")
    with c[1]:
        levels = sorted(d[d.variant == var].level.unique())
        lvl = st.select_slider("Share of new sites / GW of backup", levels, value=levels[-1], key="pol_c2lvl",
                               format_func=lambda v: f"{v:.2f} GW" if var.startswith("V3") else f"{v:.0%} of new sites")
    with c[2]:
        against = st.segmented_control("Compared with", ["cisaf", "cisaf_ev", "h"], default="cisaf", key="pol_c2ref",
                                       format_func=lambda v: {"cisaf": "Compliant baseline",
                                                              "cisaf_ev": "Top-up sized to evidence",
                                                              "h": "Reference (not compliant)"}[v]) or "cisaf"
    x = d[(d.variant == var) & (d.level == lvl)]
    cons = _ends(x, f"consumer_saving_{against}")
    syst = _ends(x, f"system_saving_{against}")
    dcc = _ends(x, "dc_cost")
    transfer = (min(dcc[0], max(cons[0], 0)), min(dcc[1], max(cons[1], 0)))
    ui.metrics([
        ("Consumer cost", _signed(-cons[0], -cons[1], "EUR M"), "Auction cost recovered through tariffs."),
        ("Paid by data centres", _r(*dcc, "EUR M") + " a year",
         "Own firm capacity at net CONE, or lost computing at 15,000 EUR/MWh (our working value) for the interruptible contract."),
        ("Of which a transfer from consumers", _r(*transfer, "EUR M"),
         "The part of the consumer saving that data centres now pay instead."),
        ("System resource cost", _signed(-syst[0], -syst[1], "EUR M"),
         "Consumer cost plus the cost borne by data centres. This is the real saving or loss."),
    ])
    rows = []
    for v in C2_LAB:
        lv = lvl if v == var else d[d.variant == v].level.max()
        y = d[(d.variant == v) & (d.level == lv)]
        lbl = f"{C2_LAB[v]} ({lv:.2f} GW)" if v.startswith("V3") else f"{C2_LAB[v]} ({lv:.0%})"
        rows.append((lbl, y))
    fig = go.Figure()
    for lab, col, colr in (("Consumer cost saving", f"consumer_saving_{against}", ui.GREEN),
                           ("Paid by data centres", "dc_cost", ui.VERMILLION),
                           ("System resource cost saving", f"system_saving_{against}", ui.BLUE)):
        lo = [min(_ends(y, col)) for _, y in rows]
        hi = [max(_ends(y, col)) for _, y in rows]
        fig.add_trace(go.Bar(name=lab, x=[r[0] for r in rows], y=hi, marker_color=colr, opacity=0.65,
                             error_y=dict(type="data", symmetric=False, array=[0.0] * len(hi),
                                          arrayminus=[h - l for h, l in zip(hi, lo)], color=ui.INK, thickness=2, width=6),
                             customdata=list(zip(lo, hi)),
                             hovertemplate=lab + ": EUR %{customdata[0]:,.0f} to %{customdata[1]:,.0f} M<extra></extra>"))
    fig.update_layout(barmode="group")
    v3_lbl = rows[-1][0]
    fig.add_annotation(x=v3_lbl, y=max(max(t.y) for t in fig.data), yshift=28,
                       showarrow=False, font=dict(size=12, color=ui.INK),
                       text="Counting gensets as capacity needs a<br>permit change under Bal article 4.54")
    fig.update_yaxes(title_text="EUR M a year (bar: higher bid-rule end; whisker: lower end)")
    ui.hero(fig, "Who saves and who pays across the data-centre options",
            "Selected level for the active rule; maximum setting shown for the other two rules. Bars show the "
            "higher bid-rule end and whiskers extend to the lower end.",
            "own model, results/v3_c2_firmness.csv", height=420, legend=True)
    if var.startswith("V2"):
        st.info("This contract does not exist in the Netherlands today. The existing time-duration-linked transport "
                "right (Staatscourant 2024, 23594) is a congestion product with up to 15% of hours curtailed, so its "
                "break-even value of lost computing is about 46 EUR/MWh. An adequacy-only contract, curtailed about "
                "4 hours a year, breaks even at about 13,800 to 14,700 EUR/MWh.")
    o = ui.csv("v3_c2_firmness.csv")
    o = o[(o.case == "coordinated") & (o.design == design) & (o.variant == "V1 bring your own firmness")
          & (o.level == 1.0)]
    k = ui.csv("v3_c2_firmness_corrected.csv")
    k = k[(k.case == "coordinated") & (k.design == design)]
    k1 = k[(k.variant == "V1 bring your own firmness") & (k.level == 1.0)]
    kneed = float(k[(k.variant == "V3 existing backup counts") & (k.level == 0.0)].share_need_positive.iat[0])
    ks = _ends(k1, "system_saving_cisaf_ev")
    ui.means([
        "**Coordinated case, our model as published.** Against the compliant baseline, consumer cost falls by "
        f"{_r(*_ends(o, 'consumer_saving_cisaf'), 'EUR M')}, mostly because the auction no longer buys for forecast load. "
        "Against a top-up already sized to the evidence, own firm capacity saves only "
        f"{_r(*_ends(o, 'system_saving_cisaf_ev'), 'EUR M')} of system cost, because the coordinated need is zero "
        "on our model up to the trigger.",
        f"**If the need returns.** Corrected for the back-test error, with a quarter of MVZ's 'Datacenters & ICT' "
        f"growth as ICT, the coordinated need returns in {kneed:.0%} of draws. Against the evidence-sized top-up, own "
        f"firm capacity then cuts consumer cost by {_r(*_ends(k1, 'consumer_saving_cisaf_ev'), 'EUR M')}, and "
        f"system cost {_signed(-ks[0], -ks[1], 'EUR M')} a year. It roughly breaks even for the system. "
        "Source: results/v3_c2_firmness_corrected.csv.",
        "**Transfers are not savings.** What data centres pay instead of consumers is a transfer. Only the change in "
        "system resource cost is a saving.",
        "**Existing backup** is the cheapest MW, but under Bal article 4.54 an emergency genset keeps its emission "
        "exemption only if its permit lists it for emergencies and it runs under 500 hours a year.",
    ])
    ui.caveats(["Exploratory. Data-centre costs are working values: net CONE for own capacity, a value of lost "
                "computing of 15,000 EUR/MWh (our working value, no source) for the contract.",
                "The Irish rule pays the onsite asset through the capacity market. A Dutch rule that did the same "
                "would shrink the consumer saving towards the transfer.",
                "Motion Kamerstuk 29023 nr. 739 was held (aangehouden) and not voted on. It is not policy."])


def _c3(case: str, design: str) -> None:
    d = ui.csv("v3_c3_reservation.csv")
    d = d[(d.case == case) & (d.design == design)].sort_values("e")
    exits = list(dict.fromkeys(d.exit))
    ex = st.select_slider("Share of queued new-site MW that leaves", exits, value="AEP share leaves", key="pol_c3",
                          format_func=lambda v: {"no exit": "None", "a quarter leaves": "25%",
                                                 "AEP share leaves": "57% (AEP Ohio)",
                                                 "counterpoint: forecast rises": "Forecast rises (Ohio counterpoint)"}[v])
    x = d[d.exit == ex]
    x0 = d[d.exit == "no exit"]
    oc = _ends(x, "over_cost")
    oc0 = _ends(x0, "over_cost")
    ps_share = _ends(x, "price_share")
    ui.metrics([
        ("Over-forecast cost, reference policy", _r(*oc, "EUR M") + " a year",
         "Buying all of MVZ high at T-4, against each draw's own need."),
        ("Change from no exit", _signed(oc[0] - oc0[0], oc[1] - oc0[1], "EUR M"), None),
        ("Price-step share of over-forecast cost", _r(*ps_share, "%"),
         "Share of over-forecast cost from the clearing-price step on MW bought anyway."),
    ])
    fig = go.Figure()
    for rule, col, sym in (("default", ui.BLUE, "circle"), ("Belgian-calibrated", ui.ORANGE, "diamond")):
        y = d[d.bid_rule == rule]
        fig.add_trace(go.Scatter(x=y.e * 100, y=y.over_cost, mode="lines+markers", name=RULE_LAB[rule],
                                 line=dict(color=col, width=3), marker=dict(size=10, symbol=sym),
                                 hovertemplate="%{x:.0f}% leave: EUR %{y:,.0f} M<extra></extra>"))
    fig.update_xaxes(title_text="Change in queued new-site MW behind MVZ high (% removed; negative = increase)")
    fig.update_yaxes(title_text="Over-forecast cost, EUR M a year", rangemode="tozero")
    ui.hero(fig, "A queue charge cleans the queue but barely moves the over-forecast cost",
            "The auction is sized on MVZ, not on the queue. The lever is the target that sizes the auction.",
            "own model, results/v3_c3_reservation.csv. Exit share: AEP Ohio press release, 13 February 2026.",
            height=380, legend=True)
    ui.means(["**Evidence.** Spain charges demand-permit holders a monthly advance on tolls (Royal Decree-law "
              "7/2026, art. 11). 16 facilities gave up 1,040 MW before it applied (Red Eléctrica). In Ohio 57% of "
              "requested MW left once a take-or-pay tariff applied.",
              "**Assumption.** Those who leave would not have built, so only the forecast falls.",
              "**Counterpoint.** If contracted MW then enter the forecast at a higher factor, as in Ohio, the "
              "over-forecast cost rises."])


def _diagnostics(case: str = "coordinated", design: str = "sloped") -> None:
    """High-leverage systemic diagnostics: Value of Information, CISAF fn. 6 XB reservation, sensitivity, and flip curve."""
    with st.expander("Strategic diagnostics: Value of Information, CISAF fn. 6 & sensitivity"):
        voi = ui.csv("v3_value_of_information.csv")
        v = voi[(voi.design == "sloped") & (voi.mothball == 0.3)]
        c_row = v[v.case == "coordinated"].iloc[0]
        fig = go.Figure(go.Bar(
            x=["Scenario gap (MVZ high vs. floor)", "T-4 / T-1 segmentation", "Pure demand uncertainty"],
            y=[float(c_row.bias), float(c_row.segmentation), float(c_row.uncertainty_reliable)],
            marker_color=[ui.VERMILLION, ui.BLUE, ui.SKY],
            text=[ui.meur(float(c_row.bias)), ui.meur(float(c_row.segmentation)),
                  ui.meur(float(c_row.uncertainty_reliable))],
            textposition="outside",
        ))
        fig.update_yaxes(title_text="EUR M a year (coordinated, sloped, 30% mothball)",
                         range=[0, float(c_row.bias) * 1.2])
        ui.hero(fig,
                f"Systematic bias dwarfs pure demand uncertainty ({ui.meur(float(c_row.bias))} vs "
                f"EUR {float(c_row.uncertainty_reliable):.1f} M)",
                "Value-of-information decomposition of the coordinated two-stage saving at equal reliability. "
                "Eliminating structural demand bias yields ~100x more value than refining stochastic dispersion.",
                "own model, results/v3_value_of_information.csv", height=320)
        xb = ui.v3_cisaf_xb(case=case, design=design)
        mecs = sorted({0.0, 2.22, 3.7, float(st.session_state["mec"])})
        xb_diag = xb[(xb.mec_gw.isin(mecs)) & (xb.p_xb_keur.isna() | np.isclose(xb.p_xb_keur, 14.01))]
        st.markdown(f"**CISAF fn. 6 Y-4 / Y-1 reservation diagnostic ({ui.CASE_SHORT[case]}, {design})**")
        st.dataframe(
            xb_diag[["bid_rule", "mec_gw", "t4_max_share", "sized", "t4_gw", "t1_dom_gw", "t1_xb_gw",
                     "t1_new_gw", "total", "pivotal_share_t1", "saving_vs_compliant_base"]],
            hide_index=True, width="stretch",
            column_config={
                "mec_gw": st.column_config.NumberColumn("MEC (GW)", format="%.2f"),
                "t4_max_share": st.column_config.NumberColumn("Y-4 cap", format="%.3f"),
                "t4_gw": st.column_config.NumberColumn("Y-4 (GW)", format="%.2f"),
                "t1_dom_gw": st.column_config.NumberColumn("Y-1 dom (GW)", format="%.2f"),
                "t1_xb_gw": st.column_config.NumberColumn("Y-1 XB (GW)", format="%.2f"),
                "t1_new_gw": st.column_config.NumberColumn("Y-1 new (GW)", format="%.2f"),
                "total": st.column_config.NumberColumn("Total (EUR M)", format="%.0f"),
                "pivotal_share_t1": st.column_config.NumberColumn("Y-1 pivotal", format="%.2f"),
                "saving_vs_compliant_base": st.column_config.NumberColumn("Saving vs MEC=0", format="%+.0f"),
            },
        )
        figs_dir = ui.ROOT / "report" / "figures"
        col1, col2 = st.columns(2)
        tornado = figs_dir / "fig_7_1_tornado.png"
        flip = figs_dir / "fig_cp3_c4_flip_demand.png"
        if tornado.exists():
            col1.image(str(tornado), caption="One-at-a-time supply & demand sensitivities (report Figure 7.1).")
        if flip.exists():
            col2.image(str(flip), caption="Regime-flip S-curve: coordinated vs Only-NL need (report Figure C4).")

"""Page 3. Over-forecasting costs most through the price."""
from __future__ import annotations

import numpy as np
import pandas as pd
import plotly.graph_objects as go
import streamlit as st

import calc
import ui
from src import dashboard_model as dm

DESIGN_ROWS = [("pay-as-clear, stepped supply", "Pay-as-clear, vertical demand"),
               ("pay-as-clear, stepped supply, existing capped at 25", "Pay-as-clear, vertical, cap 25"),
               ("pay-as-clear, sloped demand", "Pay-as-clear, sloped demand"),
               ("pay-as-clear, sloped demand, existing capped at 25", "Pay-as-clear, sloped, cap 25"),
               ("pay-as-bid", "Pay-as-bid (truthful bids, lower bound)")]


def render() -> None:
    ui.headline("Over-forecasting costs most through the price, and the auction design decides how much",
                robust="price")
    ddc = ui.dd_costs("coordinated")
    clc = ui.dd_costs("coordinated", cleared=True)
    st.info("**2029-30, like for like.** With the whole volume at Y-1 and an IPC of 30 kEUR/MW a year, the "
            "coordinated case bought for MVZ high costs "
            f"{ui.rng(float(ddc.cost_mvz_high.min()), float(ddc.cost_mvz_high.max()), 'EUR M')} a year under "
            "pay-as-bid (the published design direction), from cost-based to shaded bids, and "
            f"{ui.meur(float(clc.cost_mvz_high.mean()))} under pay-as-cleared (the CISAF fast-track design and the "
            "position argued by Energie-Nederland). Sizing the Y-1 volume to the evidence saves "
            f"{ui.rng(float(ddc.over_cost.min()), float(ddc.over_cost.max()), 'EUR M')} and "
            f"{ui.rng(float(clc.over_cost.min()), float(clc.over_cost.max()), 'EUR M')}. This page shows the price "
            "effect on the pay-as-clear reference for later years, where it is clearest, with pay-as-bid at "
            "cost-based bids beside it.")
    c = st.columns([2, 3, 2.6, 2.6, 3])
    with c[0]:
        case = ui.control("seg", "case", "Case", list(ui.CASE_SHORT),
                          fmt=lambda v: "Coordinated" if v == "coordinated" else "Only NL")
    with c[1]:
        design = ui.control("seg", "design", "Pricing design", list(ui.DESIGN_KEYS),
                            fmt=lambda v: {"sloped": "Clear, sloped", "stepped": "Clear, vertical",
                                           "bid": "Pay-as-bid"}[v])
    with c[2]:
        cap = ui.control("seg", "cap", "Cap on existing units", list(ui.CAP_KEYS),
                         fmt=lambda v: "None" if v == "none" else f"{v} kEUR/MW")
    with c[3]:
        pol = ui.control("seg", "policy", "Volume policy", list(dm.POLICIES),
                         fmt=lambda v: "MVZ high" if v == dm.POLICIES[0] else "MVZ low DC path")
    with c[4]:
        extra = ui.control("slider", "extra", "Extra DC load, 2030 (MW)", min_value=0, max_value=1000, step=50)
    s = calc.state()
    a, b = st.columns([7, 1])
    with a:
        ui.showing(ui.CASE_SHORT[case], ui.DESIGN_SHORT[design], ui.CAP_SHORT[cap], ui.POLICY_SHORT[pol],
                   ui.extra_text(extra), f"ICT share {s['ict']:.0%}")
    with b:
        ui.terms("Pay-as-clear", "Pay-as-bid", "Demand curve", "Derating", "Over-forecast cost")

    p = ui.policy(case, design, cap, s["ict"], pol, extra)
    ws = calc.width_saving(case, cap)
    z = ui.csv("v3_cisaf_sizing.csv")
    z = z[(z.case == case) & (z.design == ("sloped" if design == "sloped" else "clear")) & z.t1_new
          & (z.t4_share == 0.9)].set_index("bid_rule").saving_sizing
    st.info("This page explains the mechanism on the **reference of buying all of MVZ high at T-4, which is not "
            "CISAF-compliant**. It isolates the over-forecast cost and shows what the band protects against. "
            "Under the compliant baseline (90% at T-4, top-up to MVZ high at T-1) the remaining forecast cost is "
            f"the saving from sizing the top-up to the evidence: "
            f"{ui.bid(float(z['default']), float(z['Belgian-calibrated']), 'EUR M')} a year in this case, default "
            "bid rule first and Belgian-calibrated second. Euros on this page use the default bid rule. "
            "The procurement policy page gives both ends.")
    floor_note = ("At 0 MW extra connections (the floor). " if extra == 0 else f"At {extra:,} MW extra. ") + \
        "It is close to zero above about 500 MW."
    ui.metrics([
        ("Total cost, reference", f"{ui.meur(p.cost)} a year", "100% at T-4, not CISAF-compliant. Mean over 2,000 "
                                                                "draws, default bid rule."),
        ("Over-forecast cost, reference", f"{ui.meur(p.over)} a year", "Cost of the policy minus the cost of each "
                                                                        "draw's own need. " + floor_note),
        ("Saving a year from MVZ low's DC path", ui.rng(ws.saving_meur.min(), ws.saving_meur.max(), 'EUR M'), "Range across the demand curves below."),
    ])

    sp = calc.supply_points(design, cap, s["ict"], pol, extra, case)
    curve = sp["curve"]
    xs = np.r_[0.0, curve.cum_gw.to_numpy(), curve.cum_gw.iat[-1] + 4]
    ys = np.r_[curve.bid.iat[0], curve.bid.to_numpy(), sp["net_cone"]]
    q0, p0, q1, p1 = sp["q_own"], sp["p_own"], sp["q_b"], sp["p_b"]
    fig = go.Figure()
    if q1 > q0 + 1e-6 and p1 > p0 + 1e-6:
        fig.add_shape(type="rect", x0=0, x1=q0, y0=p0, y1=p1, fillcolor="rgba(0,114,178,0.35)", line_width=0)
        fig.add_annotation(x=(max(0, q0 - 8) + q0) / 2, y=(p0 + p1) / 2, showarrow=False,
                           text="<b>(c) Step on MW<br>bought anyway</b>:<br>a transfer, no extra MW", font=dict(size=13, color=ui.INK))
        fig.add_shape(type="rect", x0=q0, x1=q1, y0=p0, y1=p1, fillcolor="rgba(213,94,0,0.75)", line_width=0)
    if q1 > q0 + 1e-6:
        fig.add_shape(type="rect", x0=q0, x1=q1, y0=0, y1=p0, fillcolor="rgba(213,94,0,0.45)", line_width=0)
        fig.add_annotation(x=q1, y=p0 * 0.5, ax=90, ay=0, arrowhead=2, xanchor="left",
                           text="<b>Extra MW</b>: a + b",
                           font=dict(size=13, color=ui.MVZ_HIGH), arrowcolor=ui.MVZ_HIGH)
    fig.add_trace(go.Scatter(x=xs, y=ys, mode="lines", line=dict(shape="vh", color=ui.INK, width=2),
                             hovertemplate="%{x:.1f} GW: bid %{y:.1f} kEUR/MW/yr<extra></extra>"))
    fig.add_vline(x=q0, line=dict(color=ui.BLUE, width=2))
    fig.add_vline(x=q1, line=dict(color=ui.MVZ_HIGH, width=2, dash="dash"))
    fig.add_annotation(x=q0, y=1.02, yref="paper", text=f"Own need, P50 draw: target {sp['t_own']:.1f}, cleared {q0:.1f} GW", showarrow=False,
                       xanchor="right", font=dict(color=ui.BLUE, size=13))
    fig.add_annotation(x=q1, y=1.02, yref="paper", text=f"Bought for MVZ high: target {sp['t_b']:.1f}, cleared {q1:.1f} GW", showarrow=False, xanchor="left",
                       font=dict(color=ui.MVZ_HIGH, size=13))
    fig.update_xaxes(title_text="Derated firm capacity (GW)", range=[max(0, q0 - 8), xs[-1]])
    fig.update_yaxes(title_text="Price (kEUR per derated MW a year)", range=[0, max(ys.max(), p1) * 1.12])
    share = p.step_on_need / p.over if p.over > 1 else None
    ttl = (f"{ui.pct(share)} of the over-forecast cost is a price step on MW that would be bought anyway: "
           + (ui.step_ratio(case, design) if design != "bid" else
              f"about {ui.ratio_txt(p.step_on_need / (p.volume_part + p.step_on_extra))} euros per euro of extra "
              "capacity") if share is not None
           else "At this connection level there is almost no over-forecast cost")
    ui.hero(fig, ttl, "Supply curve (bids, kEUR per derated MW a year) against derated firm capacity (GW). Lines: "
                      "the P50 draw's own need and the volume bought, delivery year 2029-30. Target is the volume asked for. "
                      "Cleared is what the sloped demand curve buys, which runs past the target while the price is "
                      "below net CONE. Prices are averages paid per MW"
                      + (" (pay-as-bid pays each bid)." if design == "bid" else "."),
            "MVZ 2026 fleet and shortage contributions, Elia CRM fixed costs, ERAA 2025 CONE. P50 draw.", height=430)

    ins = ui.csv("v3_insurance.csv")

    def be(rule: str) -> str:
        r = ins[ins.bid_rule == rule]
        return (f"{r.breakeven_voll_consumer_upper_keur.min():.0f} to "
                f"{r.breakeven_voll_consumer_curve_keur.max():.0f}")
    d = ui.csv("procurement_designs.csv")
    d = d[(d.extra_mw == 0) & (d.case == case)].set_index("market")
    rows = [(lab, float(d.loc[m, "volume_part_mean"]), float(d.loc[m, "step_on_extra_mean"]),
             float(d.loc[m, "step_on_need_mean"])) for m, lab in DESIGN_ROWS]
    tot = [a + b + c for _, a, b, c in rows]
    fig = go.Figure()
    fig.add_trace(go.Bar(y=[r[0] for r in rows], x=[r[3] for r in rows], orientation="h", marker_color=ui.BLUE,
                         name="(c) Step on MW bought anyway",
                         hovertemplate="%{y}: step on MW bought anyway EUR %{x:,.0f} M<extra></extra>"))
    fig.add_trace(go.Bar(y=[r[0] for r in rows], x=[r[2] for r in rows], orientation="h", marker_color=ui.SKY,
                         name="(b) Step on the extra MW",
                         hovertemplate="%{y}: step on the extra MW EUR %{x:,.0f} M<extra></extra>"))
    fig.add_trace(go.Bar(y=[r[0] for r in rows], x=[r[1] for r in rows], orientation="h", marker_color=ui.LIGHT_GREY,
                         name="(a) Extra MW at the old price", text=[ui.meur(t) for t in tot], textposition="outside",
                         hovertemplate="%{y}: extra MW at the old price EUR %{x:,.0f} M<extra></extra>"))
    fig.update_layout(barmode="stack")
    fig.update_yaxes(autorange="reversed")
    fig.update_xaxes(title_text="Over-forecast cost (EUR M a year)", range=[0, max(tot) * 1.25])
    ui.hero(fig, f"On the reference, the auction design puts the over-forecast cost at "
                 f"{ui.rng(min(tot), max(tot), 'EUR M')} a year",
            f"Over-forecast cost of buying for MVZ high ({ui.CASE_SHORT[case]}, 0 MW extra), EUR M a year, in three "
            "parts: (a) the extra MW at the old price (grey), (b) the price step on the extra MW (light blue) and "
            "(c) the price step on MW that would be bought anyway (blue). The extra capacity costs a + b. In the "
            f"coordinated case it costs {ui.rng(ins.extra_capacity.min(), ins.extra_capacity.max(), 'EUR M')} a "
            "year and, on TenneT's LOLE response, avoids unserved energy worth "
            f"{ui.rng(ins.eens_curve_value_meur.min(), ins.eens_upper_value_meur.max(), 'EUR M')} a year at VoLL, "
            "several times its own cost. Part c buys no extra MW. It is a transfer to plant owners, a question of who "
            "pays rather than of reliability. In a single pay-as-clear auction a + b cannot be bought without c. "
            "Counting c, consumers break even at a VoLL of "
            f"{be('default')} kEUR/MWh with default bids and {be('Belgian-calibrated')} kEUR/MWh with "
            "Belgian-calibrated bids, against the published 68.9. These multiples are arithmetic from the published "
            "VoLL and CONE, not a view on the 4-hour standard, which the government has still to set.",
            "This study, 10,000 draws. Belgium pays each unit its own bid (Elia Y-4 2029-30 auction report). The "
            "Dutch rule is not yet decided.", height=330)

    wt = ws.copy()
    fig = go.Figure(go.Bar(y=wt.curve, x=wt.saving_meur, orientation="h",
                           marker_color=[ui.BLUE if "Vertical" in c else ui.SKY for c in wt.curve],
                           text=[ui.meur(v) for v in wt.saving_meur], textposition="outside",
                           hovertemplate="%{y}: saving EUR %{x:,.0f} M a year<extra></extra>"))
    fig.update_yaxes(autorange="reversed")
    fig.update_xaxes(title_text="Saving from MVZ low's data-centre path (EUR M a year)",
                     range=[0, wt.saving_meur.max() * 1.3])
    ui.hero(fig, "The shape of the demand curve decides whether a better forecast saves money",
            "Saving from sizing on MVZ low's data-centre path instead of MVZ high, by demand curve. The sloped "
            "curve's width either side of the target is a working assumption (0.5 GW default).",
            "This study, 2,000 draws, 0 MW extra connections.", height=260)

    ui.means([
        "On the reference, buying for MVZ high when demand comes in lower costs mostly through the price. One "
        "higher clearing price is paid on every MW, also on the MW that would be bought anyway. That part is a "
        "transfer to plant owners, a question of who pays rather than of reliability. The step rule says when it "
        "is large.",
        "On the reference, a cap on existing units, or paying each unit its bid, cuts that cost sharply. Under the "
        "compliant baseline a cap with the cost-based exception saves nothing. Truthful pay-as-bid is a "
        "lower bound, because real bidders bid up towards the expected price.",
        "A sloped demand curve keeps buying closing gas beyond the target, so a lower target barely lowers the "
        "price. With vertical demand a better forecast saves far more.",
    ])

    rows_p = []
    for pp in dm.POLICIES:
        r = ui.policy(case, design, cap, s["ict"], pp, extra)
        rows_p.append({"Policy": ui.POLICY_SHORT[pp].capitalize(), "Volume (GW)": r.volume_gw, "Cost (EUR M)": r.cost,
                       "Own need (EUR M)": r.cost_own_need, "Over-forecast (EUR M)": r.over,
                       "Extra capacity, a + b (EUR M)": r.volume_part + r.step_on_extra,
                       "Step on MW bought anyway, c (EUR M)": r.step_on_need, "Top-up draws (%)": r.topup_share * 100,
                       "Over-forecast per household (EUR)": calc.hh_eur(r.over, s["rule"])})
    t1 = pd.DataFrame(rows_p)
    t2 = pd.DataFrame({"Design": [lab for _, lab in DESIGN_ROWS],
                       "Cost at MVZ high (EUR M)": [float(d.loc[m, "cost_h_meur"]) for m, _ in DESIGN_ROWS],
                       "Over-forecast (EUR M)": tot, "Price share (%)": [float(d.loc[m, "price_share"]) * 100
                                                                         for m, _ in DESIGN_ROWS]})
    t3 = pd.DataFrame({"Demand curve": wt.curve, "Saving (EUR M)": wt.saving_meur})

    def unconstrained() -> None:
        st.markdown("**Unconstrained cost-minimising rule**")
        st.warning("This rule minimises expected cost with shortfalls valued at 4 h x VoLL. It deliberately stays "
                   "short of the 4-hour standard when the next MW would tip the price on every MW. It is shown for "
                   "insight, not as a policy.")
        pp = ui.csv("procurement_policies.csv")
        pp = pp[(pp.mothball == 0.3) & (pp.policy == "Two-stage optimum (T-4 then T-1)")]
        ut = pd.DataFrame({"Extra DC load (MW)": pp.extra_mw, "Case": pp.case, "Bought at T-4 (GW)": pp.q4,
                           "Expected cost (EUR M)": pp.total, "Expected shortfall (GW)": pp.unserved_gw,
                           "Shortfall chance (%)": pp.p_unserved * 100})
        st.dataframe(ut, hide_index=True, width="stretch", column_config={
            "Extra DC load (MW)": st.column_config.NumberColumn(format="%.0f"),
            "Bought at T-4 (GW)": st.column_config.NumberColumn(format="%.2f"),
            "Expected cost (EUR M)": st.column_config.NumberColumn(format="%.0f"),
            "Expected shortfall (GW)": st.column_config.NumberColumn(format="%.2f"),
            "Shortfall chance (%)": st.column_config.NumberColumn(format="%.0f%%")})
        st.caption("10,000 draws. The closed-form newsvendor matches the simulated optimum (validation item 5).")

    ui.numbers([("Volume policies that meet the 4-hour standard (2,000 draws)", t1,
                 {"Volume (GW)": "%.2f", "Cost (EUR M)": "%.0f", "Own need (EUR M)": "%.0f",
                  "Over-forecast (EUR M)": "%.0f", "Extra capacity, a + b (EUR M)": "%.0f",
                  "Step on MW bought anyway, c (EUR M)": "%.0f", "Top-up draws (%)": "%.0f%%",
                  "Over-forecast per household (EUR)": "%.1f"}),
                ("Over-forecast cost by design (10,000 draws, 0 MW extra)", t2,
                 {"Cost at MVZ high (EUR M)": "%.0f", "Over-forecast (EUR M)": "%.0f", "Price share (%)": "%.0f%%"}),
                ("Demand-curve width sweep", t3, {"Saving (EUR M)": "%.0f"})], extra=unconstrained)
    st.caption(f"Over-forecast cost per household: {floor_note}")
    ui.caveats([
        "Every policy meets the 4-hour standard. Where a draw needs more, the policy tops up to that need.",
        "Truthful pay-as-bid is a lower bound.",
        "The sloped curve's width (0.5 GW either side) and its cap (1.5 times net-CONE) are working assumptions.",
        "The supply chart uses the P50 draw. The big numbers are means over draws.",
        "Cross-border participation in the Dutch auction is not modelled.",
    ])

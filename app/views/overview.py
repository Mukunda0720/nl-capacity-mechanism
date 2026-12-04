"""Page 0. Five findings in two minutes."""
from __future__ import annotations

import plotly.graph_objects as go
import streamlit as st

import calc
import ui
from src import dashboard_model as dm


def _mini(fig: go.Figure, height: int = 130) -> None:
    fig.update_layout(template="plotly_white", height=height, margin=dict(l=0, r=10, t=4, b=0), showlegend=False,
                      font=dict(size=13, color=ui.INK), hoverlabel=dict(font_size=13))
    st.plotly_chart(fig, config={"displayModeBar": False}, width="stretch")


def cbs_gauge() -> None:
    """The CBS trigger as a gauge: measured use, our model, the back-test-corrected model, and the trigger band."""
    trig = ui.csv("v3_cbs_trigger.csv")
    t = trig[(trig.year.astype(str) == "2030") & (trig.basis == "growth")].set_index("ict_share").cbs_trigger_twh
    lo, hi = float(t.loc[0.25]), float(t.loc[0.0])
    bt = ui.csv("v3_backtest_corrected.csv").set_index("correction")
    m0, m1 = float(bt.loc["model as published", "dc_2030_p50"]), float(bt.loc["mean", "dc_2030_p50"])
    b10, b90 = float(bt.loc["mean", "dc_2030_p10"]), float(bt.loc["mean", "dc_2030_p90"])
    cbs25, mvz = 5.664, 20.0
    with st.container(border=True):
        st.markdown(ui.badge_md("threshold") + " **The first thing to watch: CBS data-centre use against the trigger**")
        fig = go.Figure()
        fig.add_shape(type="rect", x0=lo, x1=hi, y0=0, y1=1, fillcolor="rgba(213,94,0,0.18)", line_width=0)
        fig.add_annotation(x=(lo + hi) / 2, y=1.0, yanchor="bottom", showarrow=False,
                           text=f"<b>Trigger {lo:.1f} to {hi:.1f} TWh</b>", font=dict(color=ui.VERMILLION, size=13))
        fig.add_shape(type="line", x0=b10, x1=b90, y0=0.35, y1=0.35, line=dict(color=ui.SKY, width=8))
        pts = [(cbs25, 0.7, "CBS 2025: 5.7", ui.INK, "square"), (m0, 0.35, f"Model 2030: {m0:.1f}", ui.BLUE, "circle"),
               (m1, 0.35, f"Back-test-corrected: {m1:.1f}", ui.SKY, "diamond"),
               (mvz, 0.7, "MVZ high 2030: 20.0", ui.MVZ_HIGH, "triangle-up")]
        for x, y, lab, col, sym in pts:
            fig.add_trace(go.Scatter(x=[x], y=[y], mode="markers+text", marker=dict(color=col, size=13, symbol=sym),
                                     text=[lab], textposition="bottom center", textfont=dict(size=12, color=ui.INK),
                                     hovertemplate=lab + " TWh<extra></extra>"))
        fig.update_yaxes(visible=False, range=[-0.15, 1.25])
        fig.update_xaxes(title_text="Data-centre electricity use (TWh a year)", range=[4, 21.5], title_font_size=12)
        _mini(fig, 190)
        bt0 = ui.csv("v3_backtest_corrected.csv").set_index("correction")
        n0 = float(bt0.loc["model as published", "share_need_2030_ict25"])
        n25 = float(bt0.loc["mean", "share_need_2030_ict25"])
        n00 = float(bt0.loc["mean", "share_need_2030_ict0"])
        x25, x0 = calc.x_range("2030")
        st.caption(f"In TenneT's coordinated run the Dutch need of 0.4 GW returns only when CBS-measured use passes "
                   f"about {lo:.1f} TWh in 2030 if a quarter of MVZ's 'Datacenters & ICT' growth is ICT, or "
                   f"{hi:.1f} TWh if none is. The trigger rests only on TenneT's runs and the identity. "
                   f"On our model as published the need stays at zero if none of the category is ICT, and returns "
                   f"in {n0:.0%} of draws if a quarter is. Corrected for the back-test error (light bar, P10 to P90 "
                   f"{b10:.1f} to {b90:.1f} TWh), it returns in {n25:.0%} of draws if a quarter is ICT and in "
                   f"{n00:.0%} if none is. The split of that category decides it. "
                   f"If a split of this category is published, it would settle the question. "
                   f"Room left on our model before the need returns (Conditional): {ui.rng(x25, x0, 'MW')}.")


def render() -> None:
    s = calc.state()
    ui.headline("Five findings in two minutes", ui.SCOPE)
    st.caption(ui.DD_NOTE)
    st.markdown("#### a. The trigger to watch")
    cbs_gauge()

    dc0 = dm.dc_twh(0)
    e0 = dm.energy_shares(dc0)
    z = ui.csv("v3_cisaf_sizing.csv")
    z = z[(z.design == "sloped") & z.t1_new & (z.t4_share == 0.9)]
    sz_c = z[z.case == "coordinated"].set_index("bid_rule").saving_sizing
    nc = calc.need_curves("DY2029-30", 0.0)
    ddc, ddn = ui.dd_costs("coordinated"), ui.dd_costs("only NL")
    clc, cln = ui.dd_costs("coordinated", cleared=True), ui.dd_costs("only NL", cleared=True)
    stk = clc.set_index(["bid_rule"]).cost_mvz_high.reindex(ddc.bid_rule).to_numpy() - ddc.cost_mvz_high.to_numpy()
    shd = ddc[ddc.bids == "shaded"]
    stk_s = clc.set_index("bid_rule").cost_mvz_high.reindex(shd.bid_rule).to_numpy() - shd.cost_mvz_high.to_numpy()
    hh = ui.dd_household()
    hw = ui.dd_household(rule=ui.ACM_WINDOWS)
    shp = ui.csv("dd_household_shares.csv").set_index("rule").household_share
    bat = ui.rng(float(hh.battery_saving.min()), float(hh.battery_saving.max()), "EUR")
    sev = ui.rng(float(hh.smart_ev_saving.min()), float(hh.smart_ev_saving.max()), "EUR")
    sev_w = ui.rng(float(hw.smart_ev_saving.min()), float(hw.smart_ev_saving.max()), "EUR")

    c1, c2, c3, c4 = st.columns(4)
    with c1, st.container(border=True, height="stretch"):
        st.markdown("**b. The identity**")
        st.markdown(ui.badge_md("threshold"))
        st.metric("Only-NL need, delivery year", f"falls from 3.64 to {float(nc.only_nl.iat[0]):.2f} GW",
                  help="At MVZ high, then at our median draw.")
        st.caption("1 MW of flat load equals 1 MW of perfectly firm capacity in TenneT's model, under transfer "
                   "limits and under flow-based coupling. It moves TenneT's published need with any demand level.")
        if st.button("See why", key="why_b"):
            st.switch_page(ui.PAGES["threshold"])
    with c2, st.container(border=True, height="stretch"):
        st.markdown("**c. The pricing rule for 2029-30, like for like**")
        st.markdown(ui.badge_md("price"))
        m1, m2 = st.columns(2)
        m1.metric("Pay-as-bid", ui.rng(float(ddc.cost_mvz_high.min()), float(ddc.cost_mvz_high.max()), "EUR M"),
                  help="The published design direction (TenneT, 6 July 2026). Coordinated case, bought for MVZ high, "
                       "a year, from cost-based to shaded bids.")
        m2.metric("Pay-as-cleared", ui.meur(float(clc.cost_mvz_high.mean())),
                  help="The CISAF fast-track design and the position argued by Energie-Nederland. Same volumes, "
                       "IPC of 30 kEUR/MW and exemption.")
        st.caption(f"The stake in the pricing decision is {ui.rng(float(stk.min()), float(stk.max()), 'EUR M')} a "
                   f"year, {ui.rng(float(stk_s.min()), float(stk_s.max()), 'EUR M')} with fully shaded bids, so "
                   "with full shading the two cost about the same. Only NL: pay-as-bid "
                   f"{ui.rng(float(ddn.cost_mvz_high.min()), float(ddn.cost_mvz_high.max()), 'EUR M')}, "
                   f"pay-as-cleared {ui.meur(float(cln.cost_mvz_high.mean()))}. Still in the design phase.")
        if st.button("See why", key="why_c"):
            st.switch_page(ui.PAGES["policy"])
    with c3, st.container(border=True, height="stretch"):
        st.markdown("**d. Policy options for data-centre load**")
        st.markdown(ui.badge_md("price"))
        st.markdown("Break-even value of lost computing")
        st.markdown("**Existing non-firm right:** EUR 46 per MWh  " + chr(10) +
                    "**Adequacy-only contract:** EUR 13,800 to 14,700 per MWh",
                    help="The existing right curtails up to about 1,310 hours a year. The adequacy-only "
                         "interruptible contract, about 4 hours a year, is a proposal.")
        st.caption("The existing non-firm right is no adequacy product. An adequacy-only contract is the missing "
                   "product. Own firm capacity saves little in a coordinated Netherlands. A queue charge barely moves "
                   "the over-forecast cost.")
        if st.button("See why", key="why_d"):
            st.switch_page(ui.PAGES["policy"])
    with c4, st.container(border=True, height="stretch"):
        st.markdown("**e. Who pays**")
        st.markdown(ui.badge_md("households"))
        st.metric("Households' share of cost, planned rule", ui.pct(float(shp[ui.PLANNED])),
                  help=f"Against {ui.pct(e0['households'])} of electricity use. At least 90% of the cost on the "
                       "scarcest hours, with R2 combined as the proxy.")
        st.caption(f"Households use {ui.pct(e0['households'])} of electricity. A home battery saves its owner "
                   f"{bat} a year and smart EV charging {sev} under the planned rule, against {sev_w} for smart "
                   "charging under the ACM windows.")
        if st.button("See why", key="why_e"):
            st.switch_page(ui.PAGES["households"])

    ui.showing(ui.CASE_SHORT[s["case"]], "design direction for 2029-30", "planned rule",
               ui.extra_text(s["extra"]))
    case = s["case"]
    dcase = ui.dd_costs(case)
    hcase = ui.dd_household(case)
    gap = calc.gap_p50(s["extra"], s["ict"])
    vol = float(dcase.v_h.iat[0])
    price = f"{float(dcase.avg_price_mvz_high.min()):.0f} to {float(dcase.avg_price_mvz_high.max()):.0f} kEUR/MW/yr"
    bill_c = ui.rng(float(hcase.eur_per_household.min()), float(hcase.eur_per_household.max()), "EUR")
    st.subheader("From a data-centre forecast to a household bill")
    ui.chain([
        ("1. Data-centre forecast", f"{gap:.2f} GW", "P50 data-centre demand in 2029-30 sits this far below MVZ "
                                                     "high, as flat load."),
        ("2. Capacity volume", f"{vol:.1f} GW", "Derated firm capacity bought at Y-1 for MVZ high, the whole "
                                                "volume of the first delivery year."),
        ("3. Auction price", price, "Average paid per derated MW a year, pay-as-bid with an IPC of 30, from "
                                    "cost-based to shaded bids."),
        ("4. Household bill", f"{bill_c} a year", "Average household, planned rule, excluding VAT."),
    ])
    st.caption("Steps 2 to 4 use pay-as-bid, the published design direction for 2029-30, for the case in the "
               "sidebar. Shaded bids move towards the expected clearing price, so buying more lifts what most MW are "
               "paid. The allocation rule then decides the household's share.")

    d25 = ui.dd_costs("coordinated", 25.0)
    ui.means([
        f"**Volume setting.** {ui.badge_md('price')} For 2029-30 the whole volume is bought at Y-1. Sizing it to "
        "the evidence instead of MVZ high saves "
        f"{ui.rng(float(ddc.over_cost.min()), float(ddc.over_cost.max()), 'EUR M')} a year in the coordinated "
        f"case under pay-as-bid and {ui.rng(float(clc.over_cost.min()), float(clc.over_cost.max()), 'EUR M')} "
        "under pay-as-cleared. For later delivery years, with 90% at Y-4, sizing the top-up to the evidence saves "
        f"{ui.bid(float(sz_c['default']), float(sz_c['Belgian-calibrated']), 'EUR M')}.",
        f"**Pricing rule.** {ui.badge_md('price')} Most of the pay-as-bid range is the bid-shading assumption. "
        "With cost-based bids pay-as-bid costs far less than pay-as-cleared. With full shading the two cost about "
        "the same, and what is left is the IPC holding shaded bids below the price that exempt closing gas sets. "
        f"An IPC of 25 instead of 30 cuts the upper end of the pay-as-bid saving from sizing from "
        f"{ui.meur(float(ddc.over_cost.max()))} to {ui.meur(float(d25.over_cost.max()))}.",
        f"**Tariff design.** {ui.badge_md('households')} Under the planned rule a home battery saves {bat} a year "
        f"for the household that owns it and smart EV charging {sev}. If small users pay through the ACM windows "
        f"instead, smart charging earns {sev_w}.",
    ])
    ui.caveats([
        "The finding cards use the default view (coordinated, design direction for 2029-30, planned rule, "
        "0 MW extra connections). The chain above follows the case in the sidebar.",
        "Euros exclude VAT. Costs are means over the data-centre draws (Monte Carlo draws of data-centre demand).",
        ui.DD_NOTE,
    ])
    ui.about()

"""Page 0. Three findings in one minute."""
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
        st.caption(f"In TenneT's coordinated run the Dutch need of 0.4 GW returns only when CBS-measured use passes "
                   f"about {lo:.1f} to {hi:.1f} TWh in 2030. The light bar is the back-test-corrected P10 to P90 "
                   f"({b10:.1f} to {b90:.1f} TWh). The trigger rests only on TenneT's runs and the identity.")


def render() -> None:
    s = calc.state()
    p = calc.current()
    ui.headline("Three findings in one minute", ui.SCOPE)
    cbs_gauge()
    ui.showing(ui.CASE_SHORT[s["case"]], ui.DESIGN_SHORT[s["design"]], ui.CAP_SHORT[s["cap"]],
               ui.RULE_SHORT[s["rule"]], ui.POLICY_SHORT[s["policy"]], ui.extra_text(s["extra"]))

    gap = calc.gap_p50(s["extra"], s["ict"])
    price = p.cost / p.volume_gw
    cb = calc.compliant_baseline()
    bill_c = calc.eur_range([calc.hh_eur(c, s["rule"]) for c in cb])
    st.subheader("From a data-centre forecast to a household bill")
    ui.chain([
        ("1. Data-centre forecast", f"{gap:.2f} GW", "P50 data-centre demand in 2029-30 sits this far below MVZ "
                                                     "high, as flat load."),
        ("2. Capacity volume", f"{p.volume_gw:.1f} GW", f"Derated firm capacity in the target "
                                                         f"({ui.POLICY_SHORT[s['policy']]}). Under CISAF at most 90% "
                                                         "of it is bought at T-4."),
        ("3. Auction price", f"{price:.0f} kEUR/MW/yr", "Average paid per derated MW a year, on the reference of "
                                                        "100% at T-4 (not CISAF-compliant), default bid rule."),
        ("4. Household bill", f"{bill_c} a year", f"Average household, {ui.RULE_SHORT[s['rule']]}, excluding VAT. "
                                                  "CISAF-compliant baseline, coordinated, default to "
                                                  "Belgian-calibrated bid rule."),
    ])
    st.caption("The household bill is the compliant baseline: 90% of MVZ high at T-4 and a T-1 top-up to MVZ high. "
               "Steps 1 to 3 follow the preset in the sidebar. Buying more lifts the clearing price on every MW. "
               "The allocation rule then decides the household's share.")

    nd = calc.needs(0.0)
    x25, x0 = calc.x_range("2030")
    dc0 = dm.dc_twh(0)
    e0 = dm.energy_shares(dc0)
    s3, s2 = dm.shares("R3", dc0), dm.shares("R2 combined", dc0)
    base_p = ui.policy("coordinated", "sloped", "none", 0.0, dm.POLICIES[0], 0)
    base_hh = calc.eur_range([dm.eur_archetype(c, "R3", dc0, dm.archetypes()[0]) for c in calc.compliant_baseline()])

    c1, c2, c3 = st.columns(3)
    with c1, st.container(border=True):
        st.markdown(ui.badge_md("demand"))
        st.markdown(f"**MVZ high needs either about {ui.mw(nd['high'])} of new connections by 2030 or the existing "
                    "contracted capacity filling faster than the CBS trend.**")
        st.metric("New load needed for MVZ high, 2030", ui.mw(nd["high"]))
        fig = go.Figure(go.Bar(y=["Visible", "Needed"], x=[nd["headroom"], nd["high"]], orientation="h",
                               marker_color=[ui.BLUE, ui.MVZ_HIGH], text=[ui.mw(nd["headroom"]), ui.mw(nd["high"])],
                               textposition="outside", textangle=0, cliponaxis=False,
                               hovertemplate="%{y}: %{x:,.0f} MW<extra></extra>"))
        fig.update_xaxes(visible=False, range=[0, nd["high"] * 1.6])
        _mini(fig)
        ps = calc.pool_sweep()
        st.caption(f"Beyond growth existing contracts already cover. Visible routes are the floor. A 2.1 to 3.0 GW "
                   f"contracted pool adds {ui.rng(ps.existing_growth_2030_mw_p50.iloc[1], ps.existing_growth_2030_mw_p50.iloc[-1], 'MW')} "
                   "at the CBS pace. P50 of 10,000 draws.")
        if st.button("See why", key="why1"):
            st.switch_page(ui.PAGES["demand"])
    with c2, st.container(border=True):
        st.markdown(ui.badge_md("threshold"))
        st.markdown("**The Dutch 400 MW in TenneT's coordinated run depends on data-centre demand.**")
        st.metric("Threshold X, P50 (ICT share 25% to 0%)", ui.rng(x25, x0, "MW"), help=ui.tip("Threshold X"))
        nc = calc.need_curves("2030", 0.0)
        fig = go.Figure(go.Scatter(x=nc.extra_mw, y=nc.coordinated * 1000, mode="lines",
                                   line=dict(color=ui.BLUE, width=3),
                                   hovertemplate="%{x:,.0f} MW extra: Dutch need %{y:,.0f} MW<extra></extra>"))
        fig.update_xaxes(title_text="Extra new DC load by 2030 (MW)", title_font_size=12)
        fig.update_yaxes(title_text="Dutch need (MW)", title_font_size=12)
        _mini(fig, 150)
        st.caption("Coordinated case, P50 Dutch need. It stays at zero until X.")
        if st.button("See why", key="why2"):
            st.switch_page(ui.PAGES["threshold"])
    with c3, st.container(border=True):
        st.markdown(ui.badge_md("households"))
        st.markdown(f"**Households use {ui.pct(e0['households'])} of electricity but would pay "
                    f"{ui.rng(s3['households'], s2['households'], '%')} of the cost.**")
        st.metric("Households' share of cost", ui.rng(s3["households"], s2["households"], "%"))
        rows = [("Energy", e0), ("Planned windows", s3), ("Cost-reflective", s2)]
        fig = go.Figure()
        for g, col in ui.GROUPS.items():
            fig.add_trace(go.Bar(y=[r[0] for r in rows], x=[r[1][g] for r in rows], orientation="h", name=g,
                                 marker=dict(color=col if g == "households" else ui.LIGHT_GREY,
                                             line=dict(color="white", width=1)),
                                 text=[ui.pct(r[1][g]) if g == "households" else "" for r in rows],
                                 textposition="inside", insidetextanchor="start", textangle=0,
                                 constraintext="none",
                                 hovertemplate=f"{g}: " + "%{x:.0%}<extra></extra>"))
        fig.update_layout(barmode="stack")
        fig.update_xaxes(visible=False, range=[0, 1])
        _mini(fig)
        st.caption(f"About {base_hh} a year for a household without heat pump or EV, on the compliant baseline "
                   "from the default to the Belgian-calibrated bid rule. The average includes heat pumps and EVs.")
        if st.button("See why", key="why3"):
            st.switch_page(ui.PAGES["households"])

    levs = [calc.lever_savings(c, "R3") for c in calc.compliant_baseline()]
    bat = calc.eur_range([x["Home battery (with PV)"] for x in levs])
    sev = calc.eur_range([x["Smart EV charging"] for x in levs])
    z = ui.csv("v3_cisaf_sizing.csv")
    sz = z[(z.case == "coordinated") & (z.design == "sloped") & z.t1_new & (z.t4_share == 0.9)].saving_sizing
    ui.means([
        f"**Volume setting.** {ui.badge_md('price')} Under the Commission's band a T-1 auction is mandatory. Sizing "
        f"the T-1 top-up to the evidence instead of MVZ high saves {ui.rng(sz.min(), sz.max(), 'EUR M')} a year in the "
        "coordinated case, from the Belgian-calibrated bid rule to our default. See the procurement policy page.",
        f"**Auction design.** {ui.badge_md('price')} Under pay-as-clear, a forecast error lifts the price on every "
        "MW. The step rule says when that is expensive. On the reference of 100% at T-4 (not CISAF-compliant) the "
        f"price effect is {ui.pct(base_p.price_part / base_p.over)} of the over-forecast cost at our default bid "
        "rule. Under the compliant baseline a cap with the cost-based exception saves nothing.",
        f"**Tariff design.** {ui.badge_md('households')} The planned windows move {ui.pct(s2['households'] - s3['households'], 1)} of the cost "
        f"from households to other small users. Under them a home battery saves {bat} a year for the household "
        f"that owns it, smart EV charging only {sev}. Both on the compliant baseline.",
    ])
    ui.caveats([
        "The finding cards use the default view (coordinated, pay-as-clear with sloped demand, no cap, "
        "0 MW extra connections). The chain above follows the preset in the sidebar.",
        "Euros exclude VAT. Costs are means over 2,000 of the 10,000 data-centre draws.",
        "Over-forecast cost is shown at 0 MW extra connections (the floor). It is close to zero above about 500 MW.",
        "Euro ranges run from our default bid rule to the Belgian-calibrated rule.",
    ])
    ui.about()

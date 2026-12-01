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


def render() -> None:
    s = calc.state()
    p = calc.current()
    ui.headline("Three findings in one minute", ui.SCOPE)
    ui.showing(ui.CASE_SHORT[s["case"]], ui.DESIGN_SHORT[s["design"]], ui.CAP_SHORT[s["cap"]],
               ui.RULE_SHORT[s["rule"]], ui.POLICY_SHORT[s["policy"]], ui.extra_text(s["extra"]))

    gap = calc.gap_p50(s["extra"], s["ict"])
    price = p.cost / p.volume_gw
    bill = calc.hh_eur(p.cost, s["rule"])
    st.subheader("From a data-centre forecast to a household bill")
    ui.chain([
        ("1. Data-centre forecast", f"{gap:.2f} GW", "P50 data-centre demand in 2029-30 sits this far below MVZ "
                                                     "high, as flat load."),
        ("2. Capacity volume", f"{p.volume_gw:.1f} GW", f"Derated firm capacity bought ({ui.POLICY_SHORT[s['policy']]})."),
        ("3. Auction price", f"{price:.0f} kEUR/MW/yr", "Average paid per derated MW a year."),
        ("4. Household bill", f"{ui.eur(bill)} a year", f"Average household, {ui.RULE_SHORT[s['rule']]}, "
                                                        "excluding VAT."),
    ])
    st.caption("TenneT buys the volume a year ahead of the forecast. Buying more lifts the clearing price on every "
               "MW. The allocation rule then decides the household's share.")

    nd = calc.needs(0.0)
    x25, x0 = calc.x_range("2030")
    dc0 = dm.dc_twh(0)
    e0 = dm.energy_shares(dc0)
    s3, s2 = dm.shares("R3", dc0), dm.shares("R2 combined", dc0)
    base_p = ui.policy("coordinated", "sloped", "none", 0.0, dm.POLICIES[0], 0)
    base_hh = dm.eur_archetype(base_p.cost, "R3", dc0, dm.archetypes()[0])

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
        st.caption(f"About {ui.eur(base_hh)} a year for a household without heat pump or EV. The average includes "
                   "heat pumps and EVs.")
        if st.button("See why", key="why3"):
            st.switch_page(ui.PAGES["households"])

    ws = calc.width_saving("coordinated", "none")
    lev3 = calc.lever_savings(base_p.cost, "R3")
    ui.means([
        f"**Volume setting.** {ui.badge_md('price')} Sizing on MVZ low's data-centre path instead of MVZ high saves about "
        f"{ui.rng(ws.saving_meur.min(), ws.saving_meur.max(), 'EUR M')} a year in the coordinated case. "
        "TenneT's actual volume rule is not public.",
        f"**Auction design.** {ui.badge_md('price')} Under pay-as-clear, a forecast error lifts the price on every MW. The price effect is "
        f"{ui.pct(base_p.price_part / base_p.over)} of the over-forecast cost. A cap on existing units cuts that "
        "cost by up to three quarters.",
        f"**Tariff design.** {ui.badge_md('households')} The planned windows move {ui.pct(s2['households'] - s3['households'], 1)} of the cost "
        f"from households to other small users. Under them a home battery saves about "
        f"{ui.eur(lev3['Home battery (with PV)'])} a year, smart EV charging only {ui.eur(lev3['Smart EV charging'])}.",
    ])
    ui.caveats([
        "The finding cards use the default view (coordinated, pay-as-clear with sloped demand, no cap, "
        "0 MW extra connections). The chain above follows the preset in the sidebar.",
        "Euros exclude VAT. Costs are means over 2,000 of the 10,000 data-centre draws.",
        "Over-forecast cost is shown at 0 MW extra connections (the floor). It is close to zero above about 500 MW.",
    ])
    ui.about()

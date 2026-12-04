"""Page 4. Who pays."""
from __future__ import annotations

import pandas as pd
import plotly.graph_objects as go
import streamlit as st

import calc
import ui
from src import dashboard_model as dm

RULES = [("Energy share", "R0 per kWh"), ("ACM tariff windows", "R3"),
         ("Cost-reflective scarcity", "R2 combined"), ("Sensitivity, timing from the single-node model (unreliable)", "R2 NL single node")]


def compliant_costs(s: dict, p: pd.Series) -> tuple[tuple[float, ...], str]:
    """Cost basis for the euros on this page. The compliant baseline (90% of MVZ high at T-4, top-up to MVZ high at
    T-1) at both ends of the bid rule, when the view allows it. Otherwise the grid's reference cost."""
    basis = st.session_state.get("hh_basis", "compliant")
    ok = (s["design"] in ("sloped", "stepped") and s["cap"] == "none" and s["extra"] == 0 and s["ict"] == 0.0
          and s["policy"] == dm.POLICIES[0])
    if basis == "compliant" and ok:
        d = ui.csv("v3_cisaf_policies.csv")
        d = d[(d.case == s["case"]) & (d.design == ("sloped" if s["design"] == "sloped" else "clear")) & d.t1_new
              & (d.policy == "MVZ high target, 90.0% at T-4, top-up to MVZ high")].set_index("bid_rule").total
        return (float(d["default"]), float(d["Belgian-calibrated"])),             "compliant baseline, default to Belgian-calibrated bid rule"
    note = "reference: all of MVZ high at T-4" + ("" if basis != "compliant" else
                                                  " (the compliant baseline is shown only for the default view)")
    return (float(p.cost),), note


def two(f, costs) -> str:
    v = [f(c) for c in costs]
    return ui.eur(v[0]) if len(v) == 1 else ui.bid(v[0], v[-1], "EUR")


def render() -> None:
    ui.headline("Households would pay more than their share of electricity, and the tariff rule decides which "
                "flexibility pays", robust="households")
    c = st.columns([3, 2, 1])
    with c[0]:
        rule = ui.control("seg", "rule", "Household rule", ["R3", "R2 combined"],
                          fmt=lambda v: "ACM tariff windows" if v == "R3" else "Cost-reflective scarcity")
    with c[1]:
        vat = ui.control("toggle", "vat", "Include 21% VAT")
        st.segmented_control("Cost basis", ["compliant", "reference"], default="compliant", key="hh_basis",
                             format_func=lambda v: "CISAF-compliant" if v == "compliant" else "Reference (all at T-4)")
    with c[2]:
        ui.terms("R2", "R3", "Over-forecast cost", "Compliant baseline", "Bid rule")
    hh, hw = ui.dd_household(), ui.dd_household(rule=ui.ACM_WINDOWS)
    shp = ui.csv("dd_household_shares.csv").set_index("rule").household_share
    st.info(f"**Default of the study: the planned rule.** The design direction of TenneT, the ministry and ACM puts "
            "at least 90% of the cost on the scarcest 1% to 5% of hours. With R2 combined as the proxy for those "
            f"hours, households pay {ui.pct(float(shp[ui.PLANNED]))} of the cost. Under the design direction for "
            f"2029-30 the average household pays "
            f"{ui.rng(float(hh.eur_per_household.min()), float(hh.eur_per_household.max()), 'EUR')} a year, a home "
            f"battery saves {ui.rng(float(hh.battery_saving.min()), float(hh.battery_saving.max()), 'EUR')} and smart "
            f"EV charging {ui.rng(float(hh.smart_ev_saving.min()), float(hh.smart_ev_saving.max()), 'EUR')}, "
            f"against {ui.rng(float(hw.smart_ev_saving.min()), float(hw.smart_ev_saving.max()), 'EUR')} for smart "
            "charging under the ACM windows. The planned rule sits close to cost-reflective scarcity below. This page "
            "compares the ACM windows and cost-reflective scarcity on the pay-as-clear cost bases.")
    s = calc.state()
    p = calc.current()
    costs, basis = compliant_costs(s, p)
    vtxt = "including VAT" if vat else "excluding VAT"
    ui.showing(ui.CASE_SHORT[s["case"]], ui.DESIGN_SHORT[s["design"]], ui.CAP_SHORT[s["cap"]],
               ui.RULE_SHORT[rule], ui.extra_text(s["extra"]), vtxt, basis)

    dc = calc.dc_twh()
    sh = {k: dm.shares(k, dc) for _, k in RULES}
    e, s3, s2 = sh["R0 per kWh"]["households"], sh["R3"]["households"], sh["R2 combined"]["households"]
    base = dm.archetypes()[0]
    ui.metrics([
        ("Average household", f"{two(lambda c: calc.hh_eur(c, rule, vat), costs)} a year",
         f"{ui.RULE_SHORT[rule].capitalize()}, {vtxt}. The average includes heat pumps and EVs."),
        ("Household without heat pump or EV", f"{two(lambda c: calc.arch_eur(c, rule, base, vat), costs)} a year",
         "2,650 kWh a year, standard profile."),
        ("Households' share of cost", ui.rng(s3, s2, "%"), f"Energy share {ui.pct(e)}."),
    ])

    fig = go.Figure()
    labels = [lab for lab, _ in RULES]
    for g, col in ui.GROUPS.items():
        vals = [sh[k][g] for _, k in RULES]
        fig.add_trace(go.Bar(y=labels, x=vals, orientation="h", name=g,
                             marker=dict(color=col, line=dict(color="white", width=2),
                                         opacity=1.0 if g == "households" else 0.55),
                             text=[("" if v < 0.08 else f"{g}<br>{ui.pct(v)}") if i == 0 else ui.pct(v)
                                   for i, v in enumerate(vals)],
                             textposition="inside", insidetextanchor="middle",
                             hovertemplate=f"{g}, " + "%{y}: %{x:.1%}<extra></extra>"))
    fig.update_layout(barmode="stack", bargap=0.3)
    fig.update_yaxes(autorange="reversed")
    fig.update_xaxes(tickformat=".0%", range=[0, 1.12], title_text="Share of total capacity cost (%)")
    for (lab_a, a), (lab_b, b) in ((("Energy share", e), ("ACM tariff windows", s3)),
                                   (("ACM tariff windows", s3), ("Cost-reflective scarcity", s2))):
        fig.add_annotation(x=1.01, y=lab_b, xanchor="left", showarrow=False, font=dict(color=ui.BLUE, size=13),
                           text=f"<b>{(b - a) * 100:+.1f} points</b>")
    moved = s2 - s3
    to = max(("other small users", "industry", "data centres"), key=lambda g: sh["R3"][g] - sh["R2 combined"][g])
    ui.hero(fig, f"The ACM windows move {moved * 100:.1f} points of the cost from households to {to}",
            "Share of total capacity cost per group under each allocation rule (%). Point changes are for "
            "households, against the bar above.",
            "This study: ERAA 2025 demand and 36 weather years, MFFBAS profiles, ElaadNL, ACM tariff windows, "
            "MVZ 2026 sectors.", height=360)

    st.subheader("Your household")
    with st.container(border=True):
        a, b = st.columns([1, 2])
        with a:
            arch = ui.control("select", "arch", "Household", dm.archetypes())
            st.metric(f"Pays a year, {ui.RULE_SHORT[rule]}", two(lambda c: calc.arch_eur(c, rule, arch, vat), costs),
                      help=vtxt.capitalize() + ".")
        with b:
            sv = calc.lever_savings(costs[0], rule, vat)
            sv_b = calc.lever_savings(costs[-1], rule, vat)
            best = max(sv, key=sv.get)
            fig = go.Figure(go.Bar(y=list(sv), x=list(sv.values()), orientation="h",
                                   marker_color=[ui.BLUE if k == best else ui.LIGHT_GREY for k in sv],
                                   text=[two(lambda c, k=k: c, (sv[k], sv_b[k])) for k in sv], textposition="outside",
                                   hovertemplate="%{y}: saves EUR %{x:.1f} a year<extra></extra>"))
            fig.update_yaxes(autorange="reversed")
            fig.update_xaxes(title_text=f"Saving a year (EUR, {vtxt}), default bid rule. Label shows both ends",
                             range=[0, max(max(sv.values()), max(sv_b.values())) * 1.6 + 0.5])
            st.markdown(f"**Under {ui.RULE_SHORT[rule]}, {best[0].lower() + best[1:]} saves the most**")
            st.plotly_chart(ui.style(fig, 220), config=ui.PLOTLY_CONFIG, width="stretch")
    l3 = [calc.lever_savings(c, "R3", vat) for c in costs]
    st.markdown(f"Under the ACM windows a home battery saves about "
                f"{two(lambda x: x, [l['Home battery (with PV)'] for l in l3])} a year, smart EV charging only "
                f"{two(lambda x: x, [l['Smart EV charging'] for l in l3])}.")
    bt = ui.csv("allocation_bootstrap_ranking.csv").set_index("rule")
    st.caption(f"Robustness: across 10,000 resamples of the 36 weather years, the battery beats smart EV charging in "
               f"{bt.loc['R2 combined'].share_resamples_battery_wins * 100:.2f}% under cost-reflective scarcity and "
               f"{bt.loc['R2 NL single node'].share_resamples_battery_wins:.0%} on the NL single node. "
               "Cost-reflective scarcity does not model storage running empty in long cold spells, so it may flatter "
               "the battery.")

    ui.means([
        f"Households use {ui.pct(e)} of electricity but carry {ui.rng(s3, s2, '%')} of the cost, because they use "
        "more power in the winter evening peak.",
        "The ACM windows shift part of that to other small users. They also blunt the reward for smart EV "
        "charging, which already avoids 17 to 23 h.",
        "A home battery pays under either rule. How much depends on the rule.",
    ])
    t1 = pd.DataFrame({"Rule": labels, **{f"{g.capitalize()} (%)": [sh[k][g] * 100 for _, k in RULES]
                                          for g in ui.GROUPS}})
    arch_rows = {"Household": dm.archetypes()}
    for lab, k in RULES:
        arch_rows[f"{lab} (EUR)"] = [calc.arch_eur(costs[0], k, x, vat) for x in dm.archetypes()]
    t2 = pd.DataFrame(arch_rows)
    ui.numbers([("Group shares", t1, {c: "%.1f%%" for c in t1.columns[1:]}),
                (f"Euros a year per household ({vtxt})", t2, {c: "%.1f" for c in t2.columns[1:]})])
    ui.caveats([
        "The compliant baseline buys 90% of MVZ high at T-4 and tops up to MVZ high at T-1. The reference buys all "
        "of it at T-4, which the Commission's band does not allow, but it isolates the over-forecast cost.",
        "ACM's window weights are not yet public. The ACM-windows rule uses linear weights 1 to 5.",
        "Large users stay on cost-reflective scarcity under the ACM windows.",
        "Costs are means over 2,000 data-centre draws for the view in the Showing line.",
        "Over-forecast cost per household is shown at 0 MW extra connections (the floor). It is close to zero above "
        "about 500 MW.",
    ])

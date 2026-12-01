"""Page 4. Who pays."""
from __future__ import annotations

import pandas as pd
import plotly.graph_objects as go
import streamlit as st

import calc
import ui
from src import dashboard_model as dm

RULES = [("Energy share", "R0 per kWh"), ("Planned tariff windows", "R3"),
         ("Cost-reflective scarcity", "R2 combined"), ("NL single node", "R2 NL single node")]


def render() -> None:
    ui.headline("Households would pay more than their share of electricity, and the tariff rule decides which "
                "flexibility pays", robust="households")
    c = st.columns([3, 2, 1])
    with c[0]:
        rule = ui.control("seg", "rule", "Household rule", ["R3", "R2 combined"],
                          fmt=lambda v: "Planned tariff windows" if v == "R3" else "Cost-reflective scarcity")
    with c[1]:
        vat = ui.control("toggle", "vat", "Include 21% VAT")
    with c[2]:
        ui.terms("R2", "R3", "Over-forecast cost")
    s = calc.state()
    p = calc.current()
    vtxt = "including VAT" if vat else "excluding VAT"
    ui.showing(ui.CASE_SHORT[s["case"]], ui.DESIGN_SHORT[s["design"]], ui.CAP_SHORT[s["cap"]],
               ui.RULE_SHORT[rule], ui.extra_text(s["extra"]), vtxt)

    dc = calc.dc_twh()
    sh = {k: dm.shares(k, dc) for _, k in RULES}
    e, s3, s2 = sh["R0 per kWh"]["households"], sh["R3"]["households"], sh["R2 combined"]["households"]
    base = dm.archetypes()[0]
    ui.metrics([
        ("Average household", f"{ui.eur(calc.hh_eur(p.cost, rule, vat))} a year",
         f"{ui.RULE_SHORT[rule].capitalize()}, {vtxt}. The average includes heat pumps and EVs."),
        ("Household without heat pump or EV", f"{ui.eur(calc.arch_eur(p.cost, rule, base, vat))} a year",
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
    for (lab_a, a), (lab_b, b) in ((("Energy share", e), ("Planned tariff windows", s3)),
                                   (("Planned tariff windows", s3), ("Cost-reflective scarcity", s2))):
        fig.add_annotation(x=1.01, y=lab_b, xanchor="left", showarrow=False, font=dict(color=ui.BLUE, size=13),
                           text=f"<b>{(b - a) * 100:+.1f} points</b>")
    moved = s2 - s3
    to = max(("other small users", "industry", "data centres"), key=lambda g: sh["R3"][g] - sh["R2 combined"][g])
    ui.hero(fig, f"The planned windows move {ui.pct(moved, 1)} of the cost from households to {to}",
            "Share of total capacity cost per group under each allocation rule (%). Point changes are for "
            "households, against the bar above.",
            "This study: ERAA 2025 demand and 36 weather years, MFFBAS profiles, ElaadNL, ACM tariff windows, "
            "MVZ 2026 sectors.", height=360)

    st.subheader("Your household")
    with st.container(border=True):
        a, b = st.columns([1, 2])
        with a:
            arch = ui.control("select", "arch", "Household", dm.archetypes())
            st.metric(f"Pays a year, {ui.RULE_SHORT[rule]}", ui.eur(calc.arch_eur(p.cost, rule, arch, vat)),
                      help=vtxt.capitalize() + ".")
        with b:
            sv = calc.lever_savings(p.cost, rule, vat)
            best = max(sv, key=sv.get)
            fig = go.Figure(go.Bar(y=list(sv), x=list(sv.values()), orientation="h",
                                   marker_color=[ui.BLUE if k == best else ui.LIGHT_GREY for k in sv],
                                   text=[ui.eur(v) for v in sv.values()], textposition="outside",
                                   hovertemplate="%{y}: saves EUR %{x:.1f} a year<extra></extra>"))
            fig.update_yaxes(autorange="reversed")
            fig.update_xaxes(title_text=f"Saving a year (EUR, {vtxt})", range=[0, max(sv.values()) * 1.35 + 0.5])
            st.markdown(f"**Under {ui.RULE_SHORT[rule]}, {best[0].lower() + best[1:]} saves the most**")
            st.plotly_chart(ui.style(fig, 220), config=ui.PLOTLY_CONFIG, width="stretch")
    l3 = calc.lever_savings(p.cost, "R3", vat)
    st.markdown(f"Under the planned windows a home battery saves about {ui.eur(l3['Home battery (with PV)'])} a "
                f"year, smart EV charging only {ui.eur(l3['Smart EV charging'])}.")
    bt = ui.csv("allocation_bootstrap_ranking.csv").set_index("rule")
    st.caption(f"Robustness: across 10,000 resamples of the 36 weather years, the battery beats smart EV charging in "
               f"{bt.loc['R2 combined'].share_resamples_battery_wins * 100:.2f}% under cost-reflective scarcity and "
               f"{bt.loc['R2 NL single node'].share_resamples_battery_wins:.0%} on the NL single node. "
               "Cost-reflective scarcity does not model storage running empty in long cold spells, so it may flatter "
               "the battery.")

    ui.means([
        f"Households use {ui.pct(e)} of electricity but carry {ui.rng(s3, s2, '%')} of the cost, because they use "
        "more power in the winter evening peak.",
        "The planned windows shift part of that to other small users. They also blunt the reward for smart EV "
        "charging, which already avoids 17 to 23 h.",
        "A home battery pays under either rule. How much depends on the rule.",
    ])
    t1 = pd.DataFrame({"Rule": labels, **{f"{g.capitalize()} (%)": [sh[k][g] * 100 for _, k in RULES]
                                          for g in ui.GROUPS}})
    arch_rows = {"Household": dm.archetypes()}
    for lab, k in RULES:
        arch_rows[f"{lab} (EUR)"] = [calc.arch_eur(p.cost, k, x, vat) for x in dm.archetypes()]
    t2 = pd.DataFrame(arch_rows)
    ui.numbers([("Group shares", t1, {c: "%.1f%%" for c in t1.columns[1:]}),
                (f"Euros a year per household ({vtxt})", t2, {c: "%.1f" for c in t2.columns[1:]})])
    ui.caveats([
        "ACM's window weights are not yet public. The planned-windows rule uses linear weights 1 to 5.",
        "Large users stay on cost-reflective scarcity under the planned windows.",
        "Costs are means over 2,000 data-centre draws for the view in the Showing line.",
        "Over-forecast cost per household is shown at 0 MW extra connections (the floor). It is close to zero above "
        "about 500 MW.",
    ])

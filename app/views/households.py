"""Page 5. Systemic cost allocation & ACM tariff-window distortion."""
from __future__ import annotations

import numpy as np
import pandas as pd
import plotly.graph_objects as go
import streamlit as st

import calc
import ui
from src import dashboard_model as dm

RULE_LABELS = [
    ("Energy share (R0 per kWh)", "R0 per kWh"),
    ("ACM tariff windows (R3)", "R3"),
    ("Planned (90% R2 + 10% R0)", "Planned (90% R2 + 10% R0)"),
    ("Cost-reflective scarcity (R2 combined)", "R2 combined"),
    ("Single-node sensitivity (R2 NL single node)", "R2 NL single node"),
]

FLEX_DISPLAY = {
    "Smart EV charging (evening-avoiding)": "Evening-avoiding EV load",
    "Flexible heat pump (daytime-shifted)": "Shifted heat-pump load",
    "Storage dispatch (battery)": "Storage dispatch",
}


def resolve_costs(s: dict, p: pd.Series, basis: str, extra: int) -> tuple[tuple[float, ...], str]:
    """Resolve active systemic CRM cost basis (EUR M/yr): compliant, 100% T-4 reference, or 2029-30 Y-1."""
    if basis == "y1_2029":
        dc_df = ui.csv("dd_costs.csv")
        sub = dc_df[
            (dc_df.y1_regime == "1yr_non_bankable")
            & (dc_df.mothball == 0.3)
            & (dc_df.case == s["case"])
            & np.isclose(dc_df.ipc, float(s["dd_ipc"]))
            & (dc_df.bid_rule == s["dd_bid_rule"])
            & (dc_df.bids == s["dd_bids"])
        ]
        row = sub.iloc[0]
        note = (
            f"2029-30 Y-1 ({ui.BIDS_LABELS[s['dd_bids']]}, IPC {float(s['dd_ipc']):.0f}, "
            f"{s['dd_bid_rule']} bid rule; evaluated at 0 MW extra connections for MVZ high target"
            + (", excludes Only-NL 1.64 GW / EUR 452 M/yr shortfall" if s["case"] == "only NL" else "")
            + ")"
        )
        return (float(row.cost_mvz_high),), note

    ok = (
        s["design"] in ("sloped", "stepped")
        and s["cap"] == "none"
        and extra == 0
        and s["ict"] == 0.0
        and s["policy"] == dm.POLICIES[0]
    )
    if basis == "compliant" and ok:
        d = ui.csv("v3_cisaf_policies.csv")
        d = d[
            (d.case == s["case"])
            & (d.design == ("sloped" if s["design"] == "sloped" else "clear"))
            & d.t1_new
            & (d.policy == "MVZ high target, 90.0% at T-4, top-up to MVZ high")
        ].set_index("bid_rule").total
        return (float(d["default"]), float(d["Belgian-calibrated"])), (
            "CISAF-compliant baseline (90% T-4 + T-1 top-up, default to Belgian-calibrated bid rule)"
        )

    note = "100% T-4 reference" + (
        "" if basis != "compliant" else " (CISAF-compliant baseline applies to default 0 MW view)"
    )
    return (float(p.cost),), note


def _fmt_pool(costs: tuple[float, ...], share: float) -> str:
    vals = [c * share for c in costs]
    return ui.meur(vals[0]) if len(vals) == 1 else ui.bid(vals[0], vals[-1], "EUR M")


def render() -> None:
    s = calc.state()
    dc = dm.dc_twh(float(s["extra"]))
    alloc_init = calc.sector_allocation_df(100.0, dc)
    planned_share = float(
        alloc_init[(alloc_init.rule == "Planned (90% R2 + 10% R0)") & (alloc_init.sector == "households")].share.iat[0]
    )
    energy_share = float(
        alloc_init[(alloc_init.rule == "R0 per kWh") & (alloc_init.sector == "households")].share.iat[0]
    )
    r2_share = float(
        alloc_init[(alloc_init.rule == "R2 combined") & (alloc_init.sector == "households")].share.iat[0]
    )

    ui.headline(
        f"Cost allocation & tariff distortion: households carry {ui.pct(planned_share)} of CRM cost on "
        f"{ui.pct(energy_share)} of electricity use",
        robust="households",
    )
    st.caption(
        f"Planned rule (90% R2 + 10% R0) puts {planned_share:.1%} on households ({r2_share:.1%} under pure "
        f"cost-reflective scarcity R2 combined) against {energy_share:.1%} of electricity consumption (`R0 per kWh`). "
        "ACM tariff windows (`R3`) shift burden between small-user groups while blunting evening peak price signals."
    )

    # Inline synced controls
    c = st.columns([2.4, 3.0, 2.6, 1.0])
    with c[0]:
        rule = ui.control(
            "seg", "rule", "Allocation rule", ["R3", "R2 combined"],
            fmt=lambda v: "ACM windows (R3)" if v == "R3" else "Scarcity (R2)",
        )
    with c[1]:
        basis = st.segmented_control(
            "Cost basis", ["compliant", "reference", "y1_2029"], default="compliant", key="hh_basis",
            format_func=lambda v: {
                "compliant": "CISAF-compliant",
                "reference": "100% T-4 ref.",
                "y1_2029": "2029-30 Y-1",
            }[v],
        ) or "compliant"
    with c[2]:
        extra = int(ui.control(
            "slider", "extra", "Extra DC load, 2030 (MW)", min_value=0, max_value=1000, step=50,
        ))
    with c[3]:
        ui.terms("R2", "R3", "Compliant baseline", "Bid rule")

    # Recompute after inline slider update
    s = calc.state()
    dc = dm.dc_twh(float(extra))
    p = ui.policy(s["case"], s["design"], s["cap"], s["ict"], s["policy"], extra)
    costs, basis_note = resolve_costs(s, p, basis, extra)
    mid_cost = sum(costs) / len(costs)

    alloc = calc.sector_allocation_df(mid_cost, dc)
    piv_sh = alloc.pivot(index="rule", columns="sector", values="share")
    piv_m = alloc.pivot(index="rule", columns="sector", values="cost_meur")

    ui.showing(
        ui.CASE_SHORT[s["case"]],
        ui.RULE_SHORT[rule],
        "0 MW extra connections (MVZ high target)" if basis == "y1_2029" else ui.extra_text(extra),
        f"DC load {dc:.1f} TWh",
        basis_note,
    )

    # 1. 3-KPI Systemic Strip (% and EUR M/yr only)
    sys_cost_txt = (ui.meur(costs[0]) if len(costs) == 1 else ui.bid(costs[0], costs[-1], "EUR M")) + " a year"
    hh_sh = float(piv_sh.loc[rule, "households"])
    e_sh = float(piv_sh.loc["R0 per kWh", "households"])
    pl_sh = float(piv_sh.loc["Planned (90% R2 + 10% R0)", "households"])
    r3_sh = float(piv_sh.loc["R3", "households"])
    r2_sh = float(piv_sh.loc["R2 combined", "households"])

    ind_sh = float(piv_sh.loc[rule, "industry"])
    dc_sh = float(piv_sh.loc[rule, "data centres"])
    large_sh = ind_sh + dc_sh

    ui.metrics([
        (
            "System CRM Cost (EUR M/yr)",
            sys_cost_txt,
            f"Active basis: {basis_note}.",
        ),
        (
            f"Households' Sector Burden ({rule})",
            f"{hh_sh:.1%} ({_fmt_pool(costs, hh_sh)}/yr)",
            f"Against {e_sh:.1%} energy share (R0 per kWh) and {pl_sh:.1%} under the planned 90/10 rule.",
        ),
        (
            "Industry & Data Centres Combined",
            f"{large_sh:.1%} ({_fmt_pool(costs, large_sh)}/yr)",
            f"Industry {ind_sh:.1%} ({_fmt_pool(costs, ind_sh)}/yr) + Data centres {dc_sh:.1%} "
            f"({_fmt_pool(costs, dc_sh)}/yr) at {dc:.1f} TWh DC load.",
        ),
    ])

    # 2. Hero Chart 1 — Sector Cost-Share Stacked Bar Chart
    fig1 = go.Figure()
    labels = [lab for lab, _ in RULE_LABELS]
    for g, col in ui.GROUPS.items():
        vals = [float(piv_sh.loc[k, g]) for _, k in RULE_LABELS]
        pools = [float(piv_m.loc[k, g]) for _, k in RULE_LABELS]
        fig1.add_trace(go.Bar(
            y=labels,
            x=vals,
            orientation="h",
            name=g,
            marker=dict(
                color=col,
                line=dict(color="white", width=2),
                opacity=1.0 if g == "households" else 0.65,
            ),
            text=[
                ("" if v < 0.08 else f"{g}<br>{ui.pct(v)}") if i == 0 else ui.pct(v)
                for i, v in enumerate(vals)
            ],
            textposition="inside",
            insidetextanchor="middle",
            customdata=pools,
            hovertemplate=f"<b>{g}</b><br>%{{y}}<br>Share: %{{x:.1%}}<br>Cost pool: EUR %{{customdata:,.1f}} M/yr<extra></extra>",
        ))
    fig1.update_layout(barmode="stack", bargap=0.28)
    fig1.update_yaxes(autorange="reversed")
    fig1.update_xaxes(tickformat=".0%", range=[0, 1.15], title_text="Share of systemic capacity cost (%)")
    fig1.add_annotation(
        x=1.01, y="ACM tariff windows (R3)", xanchor="left", showarrow=False,
        font=dict(color=ui.BLUE, size=13), text=f"<b>{(r3_sh - e_sh) * 100:+.1f} pp vs R0</b>",
    )
    fig1.add_annotation(
        x=1.01, y="Cost-reflective scarcity (R2 combined)", xanchor="left", showarrow=False,
        font=dict(color=ui.BLUE, size=13), text=f"<b>{(r2_sh - r3_sh) * 100:+.1f} pp vs R3</b>",
    )
    moved = r2_sh - r3_sh
    to_grp = max(
        ("other small users", "industry", "data centres"),
        key=lambda g: float(piv_sh.loc["R3", g]) - float(piv_sh.loc["R2 combined", g]),
    )
    ui.hero(
        fig1,
        f"ACM tariff windows shift {moved * 100:.1f} percentage points from households to {to_grp}",
        f"Share of total CRM cost (%) and implied EUR M/yr pool at {dc:.1f} TWh data-centre load ({ui.meur(mid_cost)}/yr basis).",
        "ERAA 2025 demand & 36 weather years, MFFBAS profiles, ElaadNL, ACM tariff windows, MVZ 2026 sectors.",
        height=370,
        legend=True,
    )

    # 3. Hero Chart 2 — Side-by-side: Sector EUR M/yr Allocation & ACM Peak Signal Distortion
    left, right = st.columns([1.2, 1.0])
    with left:
        comp_rules = [
            ("Energy share (R0)", "R0 per kWh", ui.LIGHT_GREY),
            ("ACM windows (R3)", "R3", ui.SKY),
            ("Scarcity (R2 combined)", "R2 combined", ui.BLUE),
        ]
        sectors = list(ui.GROUPS)
        fig2 = go.Figure()
        for r_lab, r_key, col in comp_rules:
            y_vals = [float(piv_m.loc[r_key, sec]) for sec in sectors]
            sh_vals = [float(piv_sh.loc[r_key, sec]) for sec in sectors]
            fig2.add_trace(go.Bar(
                name=r_lab,
                x=[sec.capitalize() for sec in sectors],
                y=y_vals,
                marker_color=col,
                text=[f"{v:,.0f} M" for v in y_vals],
                textposition="outside",
                textfont=dict(size=11),
                customdata=sh_vals,
                hovertemplate=f"<b>{r_lab}</b><br>%{{x}}: EUR %{{y:,.1f}} M/yr (%{{customdata:.1%}})<extra></extra>",
            ))
        fig2.update_layout(barmode="group", bargroupgap=0.18)
        fig2.update_yaxes(
            title_text="Sector cost pool (EUR M/yr)",
            range=[0, max(float(piv_m.loc[["R0 per kWh", "R3", "R2 combined"]].max().max()), 10.0) * 1.24],
        )
        ui.hero(
            fig2,
            "Sector CRM cost allocation (EUR M/yr)",
            f"Implied annual sector burden at {ui.meur(mid_cost)}/yr system cost ({dc:.1f} TWh DC load).",
            "ERAA 2025 demand & 36 weather years, MFFBAS profiles, ElaadNL, ACM tariff windows, MVZ 2026 sectors.",
            height=350,
            legend=True,
        )

    with right:
        dist = calc.peak_signal_distortion_df().copy()
        dist["label"] = dist["flexibility"].map(lambda x: FLEX_DISPLAY.get(x, x))
        fig3 = go.Figure()
        fig3.add_trace(go.Bar(
            y=dist["label"],
            x=dist["signal_retained_pct"],
            name="Peak signal retained (%)",
            orientation="h",
            marker_color=ui.BLUE,
            text=[f"{v:.1f}% retained" if v >= 15.0 else "" for v in dist["signal_retained_pct"]],
            textposition="inside",
            hovertemplate="%{y}: %{x:.1f}% of R2 scarcity signal retained under R3<extra></extra>",
        ))
        fig3.add_trace(go.Bar(
            y=dist["label"],
            x=dist["signal_blunted_pct"],
            name="Signal blunted by R3 (%)",
            orientation="h",
            marker_color=ui.VERMILLION,
            opacity=0.35,
            text=[
                f"{ret:.1f}% retained · {blunt:.1f}% blunted" if ret < 15.0 else f"{blunt:.1f}% blunted"
                for ret, blunt in zip(dist["signal_retained_pct"], dist["signal_blunted_pct"])
            ],
            textposition="inside",
            hovertemplate="%{y}: %{x:.1f}% of R2 scarcity signal blunted by ACM windows<extra></extra>",
        ))
        fig3.update_layout(barmode="stack")
        fig3.update_yaxes(autorange="reversed")
        fig3.update_xaxes(title_text="% of cost-reflective R2 scarcity signal", range=[0, 100])
        ev_ret = float(dist.loc[dist["flexibility"].str.contains("EV"), "signal_retained_pct"].iat[0])
        hp_ret = float(dist.loc[dist["flexibility"].str.contains("heat pump"), "signal_retained_pct"].iat[0])
        bat_ret = float(dist.loc[dist["flexibility"].str.contains("Storage"), "signal_retained_pct"].iat[0])
        ui.hero(
            fig3,
            "ACM tariff-window peak signal distortion (%)",
            f"R3 ACM windows retain only {ev_ret:.1f}% of evening-avoiding EV and {hp_ret:.1f}% of shifted "
            f"heat-pump scarcity signals (vs {bat_ret:.1f}% for storage dispatch).",
            "results/v3_r1_nl_levers.csv (R3 vs R2 combined)",
            height=350,
            legend=True,
        )

    # 4. Systemic takeaways & data tables (zero household EUR/yr figures)
    ui.means([
        f"**Disproportionate household share.** Households consume {ui.pct(energy_share)} of electricity (`R0 per kWh`) "
        f"but carry {pl_sh:.1%} under the planned 90/10 rule ({r2_sh:.1%} under `R2 combined`), because residential "
        "demand peaks on winter evenings.",
        f"**Tariff-window distortion.** ACM tariff windows (`R3`) reduce households' headline share to {r3_sh:.1%} by "
        f"shifting {moved * 100:.1f} percentage points onto {to_grp}, while retaining only {ev_ret:.1f}% of the "
        f"peak-scarcity price signal for evening-avoiding EV load and {hp_ret:.1f}% for shifted heat-pump load.",
        f"**Large users.** Industry and data centres carry {large_sh:.1%} ({_fmt_pool(costs, large_sh)}/yr) under "
        f"`{rule}`, with data centres carrying {dc_sh:.1%} ({_fmt_pool(costs, dc_sh)}/yr) at {dc:.1f} TWh.",
    ])

    t1 = alloc.copy()
    t1["Share (%)"] = t1["share"] * 100.0
    t1 = t1.rename(columns={"rule": "Rule", "sector": "Sector", "cost_meur": "Sector pool (EUR M/yr)"})[
        ["Rule", "Sector", "Share (%)", "Sector pool (EUR M/yr)"]
    ]

    t2 = dist[["label", "signal_retained_pct", "signal_blunted_pct"]].rename(columns={
        "label": "Flexibility profile",
        "signal_retained_pct": "Scarcity signal retained (%)",
        "signal_blunted_pct": "Signal blunted by R3 (%)",
    })

    dc_rows = ui.csv("dd_costs.csv")
    dc_rows = dc_rows[
        (dc_rows.y1_regime == "1yr_non_bankable")
        & (dc_rows.mothball == 0.3)
        & (dc_rows.case == s["case"])
    ][["ipc", "bid_rule", "bids", "cost_mvz_high", "unserved_gw_mvz_high", "shortfall_value_mvz_high"]].copy()
    dc_rows["Households pool (EUR M/yr)"] = dc_rows["cost_mvz_high"] * hh_sh
    dc_rows["Large users pool (EUR M/yr)"] = dc_rows["cost_mvz_high"] * large_sh
    dc_rows = dc_rows.rename(columns={
        "ipc": "IPC (kEUR/MW)",
        "bid_rule": "Bid rule",
        "bids": "Bids",
        "cost_mvz_high": "System cost (EUR M/yr)",
        "unserved_gw_mvz_high": "Unserved (GW)",
        "shortfall_value_mvz_high": "Shortfall value (EUR M/yr)",
    })

    ui.numbers([
        (
            f"Systemic sector allocation ({dc:.1f} TWh DC load, {ui.meur(mid_cost)}/yr basis)",
            t1,
            {"Share (%)": "%.1f%%", "Sector pool (EUR M/yr)": "%.1f"},
        ),
        (
            "ACM tariff-window peak signal distortion (R3 vs R2 combined)",
            t2,
            {"Scarcity signal retained (%)": "%.1f%%", "Signal blunted by R3 (%)": "%.1f%%"},
        ),
        (
            f"2029-30 Y-1 systemic cost pools ({ui.CASE_SHORT[s['case']]}, {rule} shares)",
            dc_rows,
            {
                "IPC (kEUR/MW)": "%.0f",
                "System cost (EUR M/yr)": "%.0f",
                "Unserved (GW)": "%.2f",
                "Shortfall value (EUR M/yr)": "%.0f",
                "Households pool (EUR M/yr)": "%.1f",
                "Large users pool (EUR M/yr)": "%.1f",
            },
        ),
    ])

    ui.caveats([
        "The CISAF-compliant baseline buys 90% of MVZ high at T-4 and tops up to MVZ high at T-1 (default 0 MW view). "
        "The 100% T-4 reference isolates over-forecast cost and varies dynamically with extra DC load.",
        "The `2029-30 Y-1` basis (`y1_2029`) uses symmetric 30% mothballing and a 1-year non-bankable Y-1 contract, "
        "evaluated at 0 MW extra connections (MVZ high target); in Only NL it excludes the 1.64 GW (EUR 452 M/yr "
        "at 4 h x VoLL) shortfall from tariff recovery.",
        "ACM's window weights are not yet public. The `R3` ACM-windows rule uses linear weights 1 to 5.",
        "Large users stay on cost-reflective scarcity (`R2 combined`) under the ACM windows.",
        "System costs are means over Monte Carlo data-centre demand draws.",
    ])
    ui.about()

"""Dutch capacity mechanism: data-centre demand, volume, price and who pays. Streamlit dashboard.

Run locally: streamlit run app/streamlit_app.py
Reads only results/ (no raw data needed).
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from src import dashboard_model as dm  # noqa: E402

RES = ROOT / "results"
REPO_URL = "https://github.com/Mukunda0720/nl-capacity-mechanism"
LINKEDIN_URL = "https://www.linkedin.com/in/mukunda-badarinath-79b282213"
# Reference categorical palette (dataviz skill, light mode), fixed order by entity
COLORS = {"households": "#2a78d6", "other small users": "#eb6834", "industry": "#1baf7a", "data centres": "#eda100"}
SERIES = ["#2a78d6", "#eb6834", "#1baf7a"]
LAYOUT = dict(template="plotly_white", height=380, margin=dict(l=10, r=10, t=30, b=10),
              legend=dict(orientation="h", yanchor="bottom", y=1.02, x=0, title=None))
PAGES = ["Overview", "Data-centre demand", "Volume", "Procurement", "Who pays", "Caveats and sources"]
DRAWS_NOTE = f"{dm.N_DRAWS:,} of the 10,000 data-centre draws"

st.set_page_config(page_title="NL capacity mechanism", layout="wide")


def show(fig, source: str) -> None:
    fig.update_layout(**LAYOUT)
    st.plotly_chart(fig, width="stretch")
    st.caption(f"Source: {source}")


def table(df: pd.DataFrame, fmt: dict[str, str]) -> None:
    """Readable table: no index, fixed number formats per column (printf style)."""
    cfg = {c: st.column_config.NumberColumn(c, format=f) for c, f in fmt.items()}
    st.dataframe(df, hide_index=True, width="stretch", column_config=cfg)


def eur(x: float) -> str:
    return f"EUR {x:,.0f} M"


def sig2(x: float) -> str:
    """Round to two significant figures for headline text."""
    return f"{float(f'{x:.2g}'):,.0f}"


@st.cache_data(show_spinner=False)
def policy(case, pol, extra, ict, design, cap, width=0.5):
    return dm.policy_eval(case, pol, float(extra), float(ict), design, cap, float(width))


@st.cache_data(show_spinner=False)
def saving(case, design, cap, width=0.5):
    return dm.mvz_low_saving(case, design, cap, float(width))


@st.cache_data(show_spinner="Computing the phantom-cost curve")
def curve(case, pol, ict, design, cap):
    return dm.phantom_curve(case, pol, float(ict), design, cap)


@st.cache_data(show_spinner=False)
def csv(name: str) -> pd.DataFrame:
    return pd.read_csv(RES / name)


# ------------------------------------------------------------------ navigation and controls
qp = st.query_params
start = qp.get("tab", "Overview")
page = st.sidebar.radio("Page", PAGES, index=PAGES.index(start) if start in PAGES else 0)
qp["tab"] = page

st.sidebar.header("Controls")
extra = st.sidebar.slider("Extra new data-centre load running by 2030 (MW average)", 0, 1000, 0, 50,
                          help="Beyond the existing contracted pool and the time-bound headroom sites. 0 is a floor.")
ict = st.sidebar.select_slider("Share of MVZ 'Datacenters & ICT' growth that is not data centres", [0.0, 0.25], 0.0,
                               format_func=lambda x: f"{x:.0%}",
                               help="No public split found. The two values bracket the range.")
design = st.sidebar.selectbox("Pricing design", list(dm.DESIGNS))
cap = st.sidebar.selectbox("Price cap for existing units", list(dm.CAPS))
case_label = st.sidebar.selectbox("Case", list(dm.CASES))
pol = st.sidebar.selectbox("Volume policy (headline)", dm.POLICIES)
rule_label = st.sidebar.selectbox("Allocation rule (households)", list(dm.RULES))
arch = st.sidebar.selectbox("Household archetype", dm.archetypes())
vat = st.sidebar.toggle("Include 21% VAT", False)

with st.sidebar.expander("About", expanded=True):
    st.markdown(f"""
**Mukunda Badarinath**, MSc Sustainable Energy Technology (TU Delft). December 2026.

Built from public data only.

[Repository]({REPO_URL}) · [LinkedIn]({LINKEDIN_URL})

Comments welcome.
""")

case, rule = dm.CASES[case_label], dm.RULES[rule_label]
dc = dm.dc_twh(extra)
p_sel = policy(case, pol, extra, ict, design, cap)
vat_note = "incl. VAT" if vat else "excl. VAT"
DEFAULT = list(dm.DESIGNS)[0]
STEPPED = "Pay-as-clear, stepped supply"


# ------------------------------------------------------------------ pages
def overview() -> None:
    st.title("The Dutch capacity mechanism and data-centre demand")
    st.caption("Delivery year 2029-30. A transparent public study built on TenneT's published MVZ 2026 runs and "
               "public data. Not a substitute for TenneT's own models.")
    run = csv("dc_required_running_2030.csv")
    r = lambda sc: run[(run.year == "2030") & (run.scenario == sc) & (run.metric == "avg_mw")].p50.iat[0]
    base = run[(run.year == "2030") & (run.scenario.str.startswith("model base"))].p50.iat[0]
    x = dm.threshold_x()
    x30 = x[(x.year == "2030")]
    x0, x25 = x30[x30.ict_share == 0].iloc[0], x30[x30.ict_share == 0.25].iloc[0]
    h_def = policy("coordinated", dm.POLICIES[0], 0, 0.0, DEFAULT, "No cap")
    sav_slope, sav_step = saving("coordinated", DEFAULT, "No cap"), saving("coordinated", STEPPED, "No cap")
    dc0 = dm.dc_twh(0)
    e0 = dm.energy_shares(dc0)["households"]
    s3, s2 = dm.shares("R3", dc0)["households"], dm.shares("R2 combined", dc0)["households"]
    eur3 = dm.eur_household(h_def["cost"], "R3", dc0)
    eur2 = dm.eur_household(h_def["cost"], "R2 combined", dc0)
    a3 = {a: dm.eur_archetype(h_def["cost"], "R3", dc0, a) for a in dm.archetypes()}
    arch_base, arch_ev, arch_ev_smart = dm.archetypes()[0], dm.archetypes()[1], dm.archetypes()[2]
    batt = a3["+ PV"] - a3["+ PV and home battery"]
    ev = a3[arch_ev] - a3[arch_ev_smart]

    c1, c2, c3 = st.columns(3)
    with c1:
        st.subheader("1. The queue against MVZ")
        st.metric("New DC load MVZ high needs running by 2030", f"{r('high'):,.0f} MW")
        st.write(f"Visible routes give about **{base:,.0f} MW**. MVZ low needs about **{r('low'):,.0f} MW**, "
                 "three times what visible routes give.")
        st.caption("Caveat: beyond today's contracts. Growth basis counts all MVZ 'Datacenters & ICT' growth "
                   "as data centres.")
    with c2:
        st.subheader("2. The 400 MW")
        st.metric("Threshold X, new DC load by 2030", f"{sig2(x25.x_p50)} to {sig2(x0.x_p50)} MW",
                  help=f"P50, ICT share 25% to 0%. At 0%: P10 {x0.x_p10:,.0f}, P90 {x0.x_p90:,.0f} MW.")
        st.write("In TenneT's coordinated run, the Dutch 400 MW disappears if new data-centre load running by 2030 "
                 "stays below this (P50, ICT share 25% to 0%). Sizing on MVZ low's data-centre path saves about "
                 f"**EUR {sig2(sav_slope)} M to {sig2(sav_step)} M** a year in the coordinated case, depending on "
                 "the auction's demand curve.")
        st.caption("Why the range: a sloped demand curve keeps buying closing gas beyond the target, so the price "
                   "does not fall. With vertical demand it does.")
    with c3:
        st.subheader("3. Who pays")
        st.metric("Households' share of cost", f"{s3:.0%} to {s2:.0%}", help=f"Energy share {e0:.0%}")
        st.write(f"Households use **{e0:.0%}** of electricity but would pay about **{s3:.0%}** (planned tariff "
                 f"windows) to **{s2:.0%}** (cost-reflective scarcity) of the cost. That is about "
                 f"**EUR {eur3:.0f} to {eur2:.0f}** a year per household in the coordinated case, excluding VAT. "
                 f"The average includes heat pumps and EVs. A household without them pays about "
                 f"**EUR {a3[arch_base]:.0f}**.")
        st.write(f"Under the planned windows a home battery saves about **EUR {batt:.1f}** a year, smart EV "
                 f"charging only **EUR {ev:.1f}**.")
        st.caption("Caveat: buying for MVZ high, default pricing design, no extra connections. ACM window weights "
                   "are not yet public.")
    st.info("**Design note.** Under pay-as-clear, forecast errors are paid on every MW, not only on the extra MW. "
            "A price cap for existing units cuts that cost by up to three quarters in the coordinated case.")

    st.subheader("Your selection")
    h_eur = dm.eur_household(p_sel["cost"], rule, dc, vat)
    cols = st.columns(4)
    cols[0].metric("Total cost a year", eur(p_sel["cost"]))
    cols[1].metric(f"Per household ({vat_note})", f"EUR {h_eur:.1f}")
    cols[2].metric("Phantom part per household", f"EUR {dm.eur_household(p_sel['over'], rule, dc, vat):.1f}")
    cols[2].caption(("At zero extra connections (the floor)." if extra == 0 else f"At {extra} MW extra connections.")
                    + " It is close to zero above about 500 MW.")
    cols[3].metric("Price effect in the phantom cost",
                   f"{p_sel['price_part'] / p_sel['over']:.0%}" if p_sel["over"] > 1 else "none")
    st.caption(f"{case_label}, {pol}, {design}, {cap}, {extra} MW extra, ICT share {ict:.0%}, {rule_label}. "
               f"Mean over {DRAWS_NOTE}.")


def demand() -> None:
    st.title("Data-centre demand against the MVZ paths")
    view = st.radio("View", ["2025 to 2030: visible connection routes only",
                             "2025 to 2035: scenario with the queue outside the seven areas (4 to 6 year lead time)"],
                    horizontal=True)
    scen = view.startswith("2025 to 2035")
    fan = csv("dash_dc_fan.csv")
    fan = fan[fan.view == ("queue 4-6 yr" if scen else "visible")]
    if not scen:
        fan = fan[fan.year <= 2030]
    # extra connections: ramp in linearly from 2027 to full in 2030, flat after
    add = extra * 8.76 / 1000 * np.clip((fan.year.to_numpy() - 2026) / 4, 0, 1)
    q = {k: fan[f"p{k}"].to_numpy() + add for k in (10, 25, 50, 75, 90)}
    yrs = fan.year.to_numpy()
    paths = csv("dash_mvz_paths.csv")
    if not scen:
        paths = paths[paths.year <= 2030]

    fig = go.Figure()
    band = "rgba(42,120,214,{a})"
    fig.add_trace(go.Scatter(x=np.r_[yrs, yrs[::-1]], y=np.r_[q[90], q[10][::-1]], fill="toself", mode="lines", line_width=0,
                             fillcolor=band.format(a=0.15), name="Model P10 to P90", hoverinfo="skip"))
    fig.add_trace(go.Scatter(x=np.r_[yrs, yrs[::-1]], y=np.r_[q[75], q[25][::-1]], fill="toself", mode="lines", line_width=0,
                             fillcolor=band.format(a=0.30), name="Model P25 to P75", hoverinfo="skip"))
    fig.add_trace(go.Scatter(x=yrs, y=q[50], mode="lines", line=dict(color=SERIES[0], width=2), name="Model P50",
                             customdata=np.c_[q[10], q[90]],
                             hovertemplate="%{x}: P50 %{y:.1f} TWh (P10 %{customdata[0]:.1f}, P90 %{customdata[1]:.1f})"))
    for sc, col, label in (("high", SERIES[1], "MVZ 2026 high"), ("low", SERIES[2], "MVZ 2026 low")):
        p = paths[paths.scenario == sc]
        fig.add_trace(go.Scatter(x=p.year, y=p.twh, mode="lines+markers", line=dict(color=col, width=2),
                                 marker_size=8, name=label, hovertemplate="%{x}: %{y:.1f} TWh"))
    cbs = paths[paths.scenario == "CBS actual"]
    fig.add_trace(go.Scatter(x=cbs.year, y=cbs.twh, mode="markers", marker=dict(color="#3d3d3d", size=9),
                             name="CBS actual", hovertemplate="%{x}: %{y:.2f} TWh"))
    fig.update_layout(xaxis_title="Year", yaxis_title="Data-centre electricity use (TWh a year)",
                      xaxis=dict(dtick=1))
    if scen:
        st.subheader("Scenario: queue outside the seven congested areas connects after 4 to 6 years")
        st.warning("This is a scenario, not a forecast. It assumes every data-centre request outside the seven "
                   "congested areas gets a connection 4 to 6 years after it joins the queue.")
    else:
        st.subheader("Visible connection routes only (existing contracts, time-bound headroom, congested areas "
                     "from 2034)")
        st.caption("This is a floor, not a forecast that demand stays flat. Use the extra-connections slider to add "
                   "load outside these routes.")
    show(fig, f"This study, 10,000 draws. Extra connections slider adds {extra} MW, ramped in from 2027 to 2030. "
              "MVZ 2026 'Datacenters & ICT' growth re-based to CBS 2025 (growth basis). CBS StatLine actuals.")

    run = csv("dc_required_running_2030.csv")
    run = run[run.year == "2030"].copy()
    names = {("high", "avg_mw"): "MVZ high, average load", ("high", "contracted_mw"): "MVZ high, contracted capacity",
             ("low", "avg_mw"): "MVZ low, average load", ("low", "contracted_mw"): "MVZ low, contracted capacity",
             ("model base: time-bound headroom sites", "avg_mw"): "Visible: time-bound headroom sites",
             ("existing-fleet growth since 2025", "avg_mw"): "Visible: existing-fleet growth since 2025"}
    run["Path"] = [names.get((s, m), f"{s}, {m}") for s, m in zip(run.scenario, run.metric)]
    st.subheader("New data-centre load that must run by 2030 for each MVZ path")
    table(run[["Path", "p10", "p50", "p90"]].rename(columns={"p10": "P10 (MW)", "p50": "P50 (MW)", "p90": "P90 (MW)"}),
          {"P10 (MW)": "%.0f", "P50 (MW)": "%.0f", "P90 (MW)": "%.0f"})
    st.caption("Growth basis. Beyond the existing fleet's contracted pool. Contracted MW divides by each draw's "
               "utilisation. 10,000 draws.")
    st.subheader("Demand fan (before the slider)")
    t = fan[["year", "p10", "p50", "p90"]].rename(columns={"year": "Year", "p10": "P10 (TWh)", "p50": "P50 (TWh)",
                                                         "p90": "P90 (TWh)"})
    table(t, {"Year": "%d", "P10 (TWh)": "%.1f", "P50 (TWh)": "%.1f", "P90 (TWh)": "%.1f"})


def volume() -> None:
    st.title("Volume: the coordinated and only-NL cases")
    st.write("Volumes come from TenneT's published missing-capacity runs plus one identity: 1 GW less flat "
             "data-centre load means 1 GW less perfectly firm capacity (MVZ 2026 footnote 20).")
    v = csv("volume_summary.csv")
    v = pd.DataFrame({"Year": v.year, "Case": v.case, "Gap P50 (GW)": v.gap_p50,
                      "Need at MVZ high (GW)": v.need_at_mvz_high, "Need P10 (GW)": v.need_p10,
                      "Need P50 (GW)": v.need_p50, "Need P90 (GW)": v.need_p90,
                      "No Dutch need (% draws)": v.share_draws_no_nl_need * 100})
    table(v, {c: "%.2f" for c in v.columns if "(GW)" in c} | {"No Dutch need (% draws)": "%.0f%%"})
    st.caption("Delivery year 2029-30 and calendar 2030. 10,000 draws.")

    x = dm.threshold_x()
    st.subheader("Threshold X: new data-centre load before the coordinated 400 MW comes back")
    xt = pd.DataFrame({"Year": x.year, "ICT share (%)": x.ict_share * 100, "X P10 (MW)": x.x_p10,
                       "X P50 (MW)": x.x_p50, "X P90 (MW)": x.x_p90,
                       "X below 0 (% draws)": x.share_draws_x_below_0 * 100})
    table(xt, {"ICT share (%)": "%.0f%%", "X P10 (MW)": "%.0f", "X P50 (MW)": "%.0f", "X P90 (MW)": "%.0f",
               "X below 0 (% draws)": "%.1f%%"})

    cs = csv("procurement_connection_sweep.csv")
    cs = cs[cs.ict_share == ict]
    long = cs.melt(id_vars="extra_mw", value_vars=["only_nl_need_p50", "coord_need_p50"], var_name="case",
                   value_name="GW").replace({"only_nl_need_p50": "Only NL", "coord_need_p50": "Coordinated"})
    fig = px.line(long, x="extra_mw", y="GW", color="case", markers=True, color_discrete_sequence=SERIES,
                  labels={"extra_mw": "Extra new data-centre load by 2030 (MW)",
                          "GW": "Dutch firm capacity to add, P50 (GW)"})
    fig.update_traces(line_width=2, marker_size=8, hovertemplate="%{x} MW: %{y:.2f} GW")
    show(fig, "TenneT MVZ 2026 table 4-4 (3.7 and 0.4 GW), identity, 10,000 data-centre draws.")

    st.subheader("Need left if delivery-year demand is below MVZ high")
    q5 = csv("volume_question5.csv")
    q5 = pd.DataFrame({"Gap below MVZ high (GW)": q5.gap_gw, "Only NL: need (GW)": q5.only_nl_need_gw,
                       "Only NL: gone (%)": q5.only_nl_share_gone * 100,
                       "Coordinated: need (GW)": q5.coordinated_need_gw,
                       "Coordinated: gone (%)": q5.coordinated_share_gone * 100})
    table(q5, {c: ("%.0f%%" if "%" in c else "%.2f") for c in q5.columns})


def procurement() -> None:
    st.title("Procurement: price, policies and the phantom cost")
    sc = csv("procurement_supply_curve.csv")
    sc["start"] = sc.cum_gw - sc.gw
    xs = np.r_[sc.start.to_numpy(), sc.cum_gw.iat[-1], sc.cum_gw.iat[-1] + 3]
    ys = np.r_[sc.bid.to_numpy(), 60.2, 60.2]
    fig = go.Figure(go.Scatter(x=xs, y=ys, mode="lines", line=dict(shape="hv", width=2, color=SERIES[0]),
                               hovertemplate="%{x:.1f} GW: %{y:.1f} kEUR/MW/yr", name="supply"))
    fig.update_layout(xaxis_title="Cumulative derated capacity (GW)",
                      yaxis_title="Bid (kEUR per derated MW a year)", showlegend=False)
    st.subheader("Dutch capacity supply curve (base, before any cap)")
    show(fig, "MVZ 2026 fleet and in-shortage contributions, Elia CRM fixed costs, ERAA 2025 CONE. "
              "New OCGT enters at net-CONE 60.2 (the last step).")

    st.subheader("Volume policies that meet the 4-hour standard")
    rows = []
    for p in dm.POLICIES:
        r = policy(case, p, extra, ict, design, cap)
        rows.append({"Policy": p, "Volume (GW)": r["volume_gw"], "Cost (EUR M)": r["cost"],
                     "Own need (EUR M)": r["cost_own_need"], "Phantom (EUR M)": r["over"],
                     "Price effect (EUR M)": r["price_part"],
                     "Top-up draws (%)": r["topup_share"] * 100,
                     "Top-up new build (%)": r["topup_needs_new_build"] * 100})
    table(pd.DataFrame(rows), {"Volume (GW)": "%.2f", "Cost (EUR M)": "%.0f", "Own need (EUR M)": "%.0f",
                               "Phantom (EUR M)": "%.0f", "Price effect (EUR M)": "%.0f",
                               "Top-up draws (%)": "%.0f%%", "Top-up new build (%)": "%.0f%%"})
    st.caption(f"Where the real need is above the policy volume, the policy tops up to the need, so every policy "
               f"meets the standard. A top-up that needs new build cannot happen at T-1, so read that column as a "
               f"warning. Mean over {DRAWS_NOTE}.")

    st.subheader("How wide is the sloped demand curve?")
    st.write("The sloped curve runs from the price cap at A to zero at C, with net-CONE at the target. Its width "
             "either side of the target is a working assumption (0.5 GW), so it is swept here.")
    wrows = []
    for w in dm.WIDTHS:
        wrows.append({"Demand curve": f"Sloped, {w:g} GW either side",
                      "Cost, coordinated (EUR M)": policy("coordinated", dm.POLICIES[0], 0, 0.0, DEFAULT,
                                                                      cap, w)["cost"],
                      "Saving, coordinated (EUR M)": saving("coordinated", DEFAULT, cap, w),
                      "Saving, only NL (EUR M)": saving("only NL", DEFAULT, cap, w)})
    wrows.append({"Demand curve": "Vertical (stepped supply)",
                  "Cost, coordinated (EUR M)": policy("coordinated", dm.POLICIES[0], 0, 0.0, STEPPED,
                                                                  cap)["cost"],
                  "Saving, coordinated (EUR M)": saving("coordinated", STEPPED, cap),
                  "Saving, only NL (EUR M)": saving("only NL", STEPPED, cap)})
    wt = pd.DataFrame(wrows)
    table(wt, {c: "%.0f" for c in wt.columns[1:]})
    st.caption(f"No extra connections, {cap.lower()}, mean over {DRAWS_NOTE}. A narrower curve sits closer to "
               "vertical demand, so a lower target lowers the price more.")

    st.subheader("Phantom cost against extra data-centre load by 2030")
    data = pd.concat([curve(case, p, ict, design, cap).assign(policy=p) for p in dm.POLICIES])
    fig = px.line(data, x="extra_mw", y="over", color="policy", markers=True, color_discrete_sequence=SERIES,
                  custom_data=["price_part"],
                  labels={"extra_mw": "Extra new data-centre load by 2030 (MW)",
                          "over": "Phantom cost (EUR M a year)"})
    fig.update_traces(line_width=2, marker_size=8,
                      hovertemplate="%{x} MW: EUR %{y:,.0f} M, of which price effect %{customdata[0]:,.0f} M")
    show(fig, f"This study: cost of each policy minus the cost of each draw's own need, mean over {DRAWS_NOTE}.")
    x = dm.threshold_x()
    x0 = x[(x.year == "2030") & (x.ict_share == ict)].iloc[0]
    st.write(f"Threshold X (ICT share {ict:.0%}): P50 **{x0.x_p50:,.0f} MW** (P10 {x0.x_p10:,.0f}, "
             f"P90 {x0.x_p90:,.0f}). No single central value is assumed.")

    st.subheader("Over-forecast cost under each pricing design (no extra connections)")
    d = csv("procurement_designs.csv")
    d = d[d.extra_mw == 0]
    dt = pd.DataFrame({"Design": d.market, "Case": d.case, "Cost at MVZ high (EUR M)": d.cost_h_meur,
                       "Over-forecast (EUR M)": d.over_cost_mean, "Volume part (EUR M)": d.volume_part_mean,
                       "Price part (EUR M)": d.price_part_mean, "Price share (%)": d.price_share * 100})
    table(dt, {"Cost at MVZ high (EUR M)": "%.0f", "Over-forecast (EUR M)": "%.0f",
               "Volume part (EUR M)": "%.0f", "Price part (EUR M)": "%.0f", "Price share (%)": "%.0f%%"})
    st.caption("Belgium pays each unit its own bid (Elia Y-4 2029-30 auction report). The Dutch pricing rule is not "
               "yet decided. Truthful pay-as-bid is a lower bound. 10,000 draws.")

    st.subheader("Unconstrained cost-minimising rule")
    st.warning("This rule minimises expected cost with shortfalls valued at 4 h x VoLL. It deliberately stays short "
               "of the 4-hour standard when the next MW would tip the price on every MW. It is shown for insight, "
               "not as a policy.")
    pp = csv("procurement_policies.csv")
    pp = pp[(pp.mothball == 0.3) & (pp.policy == "Two-stage optimum (T-4 then T-1)")]
    ut = pd.DataFrame({"Extra DC load (MW)": pp.extra_mw, "Case": pp.case, "Bought at T-4 (GW)": pp.q4,
                       "Expected cost (EUR M)": pp.total, "Expected shortfall (GW)": pp.unserved_gw,
                       "Shortfall chance (%)": pp.p_unserved * 100})
    table(ut, {"Extra DC load (MW)": "%.0f", "Bought at T-4 (GW)": "%.2f", "Expected cost (EUR M)": "%.0f",
               "Expected shortfall (GW)": "%.2f", "Shortfall chance (%)": "%.0f%%"})
    nv = csv("procurement_newsvendor_check.csv")
    st.caption(f"10,000 draws. Validation: closed-form newsvendor {nv.q_closed.round(3).tolist()} GW equals the "
               f"simulated optimum {nv.q_simulated.round(3).tolist()} GW.")


def who_pays() -> None:
    st.title("Who pays")
    rows = []
    for name, key in (("Energy share", "R0 per kWh"), ("R3 tariff windows (planned)", "R3"),
                      ("R2 combined scarcity", "R2 combined"), ("R2 NL single node", "R2 NL single node")):
        for g, v in dm.shares(key, dc).items():
            rows.append({"rule": name, "group": g, "share": v})
    df = pd.DataFrame(rows)
    fig = px.bar(df, y="rule", x="share", color="group", orientation="h", color_discrete_map=COLORS,
                 category_orders={"group": list(COLORS), "rule": list(dict.fromkeys(df.rule))},
                 labels={"share": "Share of total cost (%)", "rule": ""})
    fig.update_traces(marker_line_color="white", marker_line_width=2, offsetgroup="all",
                      hovertemplate="%{y}: %{x:.1%}")
    fig.update_layout(barmode="stack", xaxis_tickformat=".0%")
    show(fig, "This study: ERAA 2025 demand and 36 weather years, MFFBAS E1A, ElaadNL, ACM tariff windows, "
              "MVZ 2026 sectors.")
    s3, s2 = dm.shares("R3", dc), dm.shares("R2 combined", dc)
    gap = s2["households"] - s3["households"]
    to = max(("other small users", "industry", "data centres"), key=lambda g: s3[g] - s2[g])
    st.write(f"Households pay **{s3['households']:.1%}** under the planned tariff windows and **{s2['households']:.1%}** "
             f"under cost-reflective scarcity. The windows move **{gap:.1%}** of the cost away from households, "
             f"almost all of it to **{to}**.")

    st.subheader(f"Euros a year per archetype ({vat_note}), {case_label}, {pol}")
    rules = (("R3 windows", "R3"), ("R2 combined", "R2 combined"), ("R2 NL single node", "R2 NL single node"),
             ("R0 per kWh", "R0 per kWh"))
    at = pd.DataFrame({"Archetype": dm.archetypes()})
    for name, key in rules:
        at[f"{name} (EUR)"] = [dm.eur_archetype(p_sel["cost"], key, dc, a, vat) for a in dm.archetypes()]
    table(at, {c: "%.1f" for c in at.columns[1:]})
    st.write(f"Selected: **{arch}** pays **EUR {dm.eur_archetype(p_sel['cost'], rule, dc, arch, vat):.1f}** "
             f"a year under {rule_label}.")

    st.subheader("Savings from each household lever")
    lev = at.set_index("Archetype")
    ev_smart = dm.archetypes()[2]
    sv = pd.DataFrame({"Rule": [n for n, _ in rules],
                       "Smart EV charging (EUR)": (lev.loc["+ EV unmanaged"] - lev.loc[ev_smart]).to_numpy(),
                       "Flexible heat pump (EUR)": (lev.loc["+ heat pump"] - lev.loc["+ heat pump, flexible"]).to_numpy(),
                       "Home battery, on top of PV (EUR)": (lev.loc["+ PV"] - lev.loc["+ PV and home battery"]).to_numpy()})
    table(sv, {c: "%.1f" for c in sv.columns[1:]})
    b = csv("allocation_bootstrap_ranking.csv").set_index("rule")
    bc = b.loc["R2 combined"]
    st.write(f"**Weather robustness.** Resampling the 36 weather years 10,000 times, the home battery saves more "
             f"than smart EV charging in **{bc.share_resamples_battery_wins:.2%}** of resamples under R2 combined "
             f"({int(bc.weather_years_battery_wins)} of 36 single years). Under the NL single node it does in "
             f"{b.loc['R2 NL single node'].share_resamples_battery_wins:.0%}.")
    st.caption("R2 combined rests on about 16 scarce hours a year and does not model storage running empty in "
               f"long cold spells, so it may flatter the battery. Costs are means over {DRAWS_NOTE}.")


def caveats() -> None:
    st.title("Caveats and sources")
    st.markdown("""
- **Single node, timing only.** The single-node adequacy model is used only for the timing of scarcity. Its LOLE
  levels are not reported. It overstates Dutch sensitivity to the margin about sevenfold, because shortages are
  shared across Europe.
- **Volumes are TenneT's.** Volumes come from TenneT's published MVZ 2026 runs plus the identity, not from our own
  adequacy model.
- **MVZ correction.** The October 2026 MVZ corrigendum re-ran only the European variant for 2035. The 2035 only-NL
  run (15.1 GW, start LOLE 46.0 h) and the 2028 and 2035 shortage contributions predate it. 2035 is left out. The
  2030 runs used here are unchanged by the correction.
- **Reliability standard.** With these inputs the cost-based standard (CONE divided by VoLL) comes out near 1 hour,
  not 4. If the 2027 standard tightens, the volume effect would be far larger than the data-centre effect.
- **Pay-as-bid.** Truthful pay-as-bid is a lower bound. Real bidders raise bids towards the expected price.
- **Sloped demand curve.** Its width (0.5 GW either side of the target) is a working assumption. It is swept in the
  procurement tab.
- **Combined R2.** It does not model storage running empty in long cold spells.
- **Data centres vs ICT.** No public split of MVZ 'Datacenters & ICT' was found, so X is shown as a range.
- **Demand fan.** The default view covers visible connection routes only. It is a floor, not a forecast. The view to
  2035 with the outside queue is a scenario.
- **Only data-centre demand is uncertain** here. Weather, other demand and imports stay at the MVZ values.
- **Cross-border participation** in the Dutch mechanism is not modelled.
""")
    st.subheader("Main sources")
    st.markdown("""
- TenneT, Monitor Voorzieningszekerheid 2026 (MVZ 2026), datasets and October 2026 corrigendum
- ENTSO-E, ERAA 2025 (demand, PECD, capacities, economic parameters)
- Elia, CRM auction reports 2025-26 and explanatory note DY2029 Y-4
- Guidehouse and Frontier Economics, capacity mechanism study for the Netherlands (Jan 2026)
- ACM, VoLL 68,887 EUR/MWh and the small-user tariff windows (July 2026)
- CBS StatLine (households, electricity use, data centres)
- MFFBAS standard profiles 2026, ElaadNL Charging Profiles Generator
""")
    st.caption(f"Full list with links and licences: DATA_SOURCES.md in the [repository]({REPO_URL}).")


{"Overview": overview, "Data-centre demand": demand, "Volume": volume, "Procurement": procurement,
 "Who pays": who_pays, "Caveats and sources": caveats}[page]()

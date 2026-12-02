"""Small derived numbers shared by several pages. All inputs are precomputed results."""
from __future__ import annotations

import numpy as np
import pandas as pd
import streamlit as st

import ui
from src import dashboard_model as dm
from src import procurement as pr
from src import volume as vol

CBS_2025 = 5.664   # TWh, CBS StatLine
MVZ_REF_2025 = 8.5  # TWh, MVZ 2026 reference year, Datacenters & ICT
H = 8760.0


@st.cache_data(show_spinner=False)
def needs(ict: float) -> dict[str, float]:
    """P50 new data-centre load (average MW) each MVZ path needs by 2030, beyond existing-contract growth.

    The results file holds the ICT share 0% case. MVZ growth scales by (1 - ICT share), existing growth does not.
    """
    run = ui.csv("dc_required_running_2030.csv")
    run = run[run.year == "2030"]
    get = lambda sc: float(run[(run.scenario == sc) & (run.metric == "avg_mw")].p50.iat[0])
    exist = get("existing-fleet growth since 2025")
    paths = ui.csv("dash_mvz_paths.csv")
    growth = {sc: (float(paths[(paths.scenario == sc) & (paths.year == 2030)].twh.iat[0]) - CBS_2025) * 1e6 / H
              for sc in ("high", "low")}
    return dict(high=growth["high"] * (1 - ict) - exist, low=growth["low"] * (1 - ict) - exist, existing=exist,
                headroom=get("model base: time-bound headroom sites"))


def x_row(year: str, ict: float) -> pd.Series:
    x = dm.threshold_x()
    return x[(x.year == year) & (x.ict_share == ict)].iloc[0]


def x_range(year: str = "2030") -> tuple[float, float]:
    """Threshold X, P50 at ICT share 25% and 0%."""
    return float(x_row(year, 0.25).x_p50), float(x_row(year, 0.0).x_p50)


@st.cache_data(show_spinner=False)
def need_curves(year: str, ict: float) -> pd.DataFrame:
    """P50 Dutch need (GW) in both cases against extra new data-centre load, over all 10,000 draws."""
    d = dm.draws()
    twh = (d.dc_twh if year == "DY2029-30" else d.dc_2030_twh).to_numpy()
    yk = 2030 if year == "2030" else year
    base = vol.gap_gw(twh, yk, ict)
    rows = []
    for extra in range(0, 1001, 25):
        g = base - extra / 1000
        rows.append(dict(extra_mw=extra, only_nl=float(np.median(vol.need_only_nl(g, yk))),
                         coordinated=float(np.median(vol.need_coordinated(g)))))
    return pd.DataFrame(rows)


def gap_p50(extra: int, ict: float) -> float:
    return float(np.median(dm.gaps(float(extra), float(ict))))


@st.cache_data(show_spinner=False)
def supply_points(design: str, cap: str, ict: float, pol: str, extra: int, case: str) -> dict:
    """Cleared volume and average price for the P50 draw's own need and for the policy volume."""
    m = dm.market(ui.DESIGN_KEYS[design], ui.CAP_KEYS[cap])
    need = float(np.median(pr.target_volume(dm.gaps(float(extra), float(ict)), case, m)))
    vp = dm.policy_volume(case, pol, m)
    q_own, c_own = pr.settle(np.array([need]), m)
    q_b, c_b = pr.settle(np.array([max(vp, need)]), m)
    s = pr.supply_curve(m)
    return dict(t_own=need, t_b=max(vp, need), q_own=float(q_own[0]), p_own=float(c_own[0] / q_own[0]), q_b=float(q_b[0]),
                p_b=float(c_b[0] / q_b[0]), curve=s[["gw", "bid", "cum_gw"]].copy(), net_cone=float(pr.net_cone(m)))


def state() -> dict:
    return {k: st.session_state[k] for k in ui.DEFAULTS}


def current() -> pd.Series:
    s = state()
    return ui.policy(s["case"], s["design"], s["cap"], s["ict"], s["policy"], s["extra"])


def dc_twh() -> float:
    return dm.dc_twh(float(st.session_state["extra"]))


def hh_eur(cost: float, rule: str, vat: bool = False) -> float:
    return dm.eur_household(cost, rule, dc_twh(), vat)


def arch_eur(cost: float, rule: str, arch: str, vat: bool = False) -> float:
    return dm.eur_archetype(cost, rule, dc_twh(), arch, vat)


def lever_savings(cost: float, rule: str, vat: bool = False) -> dict[str, float]:
    a = {x: arch_eur(cost, rule, x, vat) for x in dm.archetypes()}
    smart = dm.archetypes()[2]
    return {"Smart EV charging": a["+ EV unmanaged"] - a[smart],
            "Flexible heat pump": a["+ heat pump"] - a["+ heat pump, flexible"],
            "Home battery (with PV)": a["+ PV"] - a["+ PV and home battery"]}


def width_saving(case: str, cap: str) -> pd.DataFrame:
    w = ui.csv("dash_width_sweep.csv")
    return w[(w.case == case) & (w.cap == ui.CAP_KEYS[cap])]


def times_word(r: float) -> str:
    n = round(r)
    return {1: "about the same as", 2: "about twice", 3: "about three times", 4: "about four times",
            5: "about five times"}.get(n, f"about {n} times")


def pool_sweep() -> pd.DataFrame:
    """Contracted-pool sensitivity (results/dc_pool_sweep.csv, 10,000 draws per pool size)."""
    return ui.csv("dc_pool_sweep.csv")


def compliant_baseline(case: str = "coordinated", design: str = "sloped") -> tuple[float, float]:
    """CISAF-compliant baseline cost (90% of MVZ high at T-4, top-up to MVZ high at T-1), EUR M a year, at the
    default and the Belgian-calibrated bid rule."""
    d = ui.csv("v3_cisaf_policies.csv")
    d = d[(d.case == case) & (d.design == ("sloped" if design == "sloped" else "clear")) & d.t1_new
          & (d.policy == "MVZ high target, 90.0% at T-4, top-up to MVZ high")].set_index("bid_rule").total
    return float(d["default"]), float(d["Belgian-calibrated"])


def eur_range(vals) -> str:
    """EUR per household, default bid rule first and Belgian-calibrated second."""
    return ui.bid(vals[0], vals[-1], "EUR")


def compliant_volume(case: str = "coordinated", design: str = "sloped") -> tuple[float, float]:
    """Mean GW bought by the compliant baseline (T-4 plus T-1, existing and new), default and Belgian-calibrated."""
    d = ui.csv("v3_cisaf_policies.csv")
    d = d[(d.case == case) & (d.design == ("sloped" if design == "sloped" else "clear")) & d.t1_new
          & (d.policy == "MVZ high target, 90.0% at T-4, top-up to MVZ high")].set_index("bid_rule")
    tot = d.t4_gw + d.t1_gw + d.t1_new_gw
    return float(tot["default"]), float(tot["Belgian-calibrated"])


def corrected_x(year: str, ict: float) -> float:
    """Threshold X (MW) for the back-test-corrected median draw. Negative: the need has already returned."""
    bt = ui.csv("v3_backtest_corrected.csv").set_index("correction")
    scale = float(bt.loc["mean", "scale"])
    d = dm.draws()
    x = d.dc_2030_twh.to_numpy() if year == "2030" else d.dc_twh.to_numpy()
    yr = 2030 if year == "2030" else "DY2029-30"
    gap = float(np.median(vol.gap_gw(x * scale, yr, ict)))
    return (gap - vol.COORD_NL_GW) * 1000


def corrected_need_share(year: str, ict: float) -> float:
    """Share of back-test-corrected draws in which the coordinated need returns."""
    bt = ui.csv("v3_backtest_corrected.csv").set_index("correction")
    tag = f"{'2030' if year == '2030' else 'DY2029-30'}_ict{int(ict * 100)}"
    return float(bt.loc["mean", f"share_need_{tag}"])

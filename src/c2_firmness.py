"""C2. Data centres that cover their own scarcity load (Phase 3, v3). Tier: Exploratory.

Three variants, all read through the identity (1 MW of flat load = 1 MW of perfectly firm capacity):

V1  Bring your own firmness. New data centres connect only with dispatchable onsite or nearby capacity that matches
    their load on a derated basis, as in the CRU decision of 12 December 2025 (CRU/2025236). TenneT then leaves
    that load out of the target volume. The data centre pays for the asset. Working cost: net CONE (an OCGT), per
    derated MW. Note: the CRU rule also asks the asset to take part in the capacity market. If the Dutch rule did the
    same, the asset would be paid the clearing price and the saving to consumers would be smaller. We show netting.
V2  Adequacy-only interruptible contract (a PROPOSAL, no such product exists in the Netherlands today). New data
    centres connect on a contract that TenneT may curtail only in adequacy scarcity events, a few hours a year. This
    is the product the identity needs. It differs from the existing time-duration-linked transport right (TDTR,
    Netcode art. 7.1c, ACM 16 July 2024, Staatscourant 2024, 23594), a congestion product that guarantees transport
    in at least 85% of the hours of a year, so up to 1,314 curtailed hours, decided day-ahead on grid capacity, not
    on adequacy. The TDTR break-even is reported for comparison. The curtailable MW leave the target volume. The data centre bears the lost
    compute: MW x hours curtailed x value of lost compute. Hours curtailed: the LOLE of a system that holds b GW less
    firm capacity, on the exponential shape through TenneT's two only-NL points (Section on insurance), with the
    linear shape as a check.
V3  Existing backup counts. Diesel gensets at existing sites count as firm. Legal default 0: under the Bal an
    emergency genset may run only when the public grid is not available (TNO-2026-18185). Working sweep 0.25 and
    0.5 GW derated.

For each: the change in need (coordinated and only NL), the share of draws above the CBS trigger, the auction cost
at MVZ high and under the two-stage policy, at both ends of the bid rule and both designs, the household bill, the
data-centre cost against the consumer saving, and the share of draws meeting the standard.

Run: python -m src.c2_firmness
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from src import checkpoint2_v3 as c2
from src import cisaf_v3 as cs
from src import dc_demand as dc
from src import procurement as pr
from src import procurement_review as rv
from src import volume as vol

RESULTS = pr.RESULTS
K_EXP = np.log(10.8 / pr.LOLE_STD) / vol.ONLY_NL_GW        # per GW, TenneT only-NL 2030 points (10.8 h, 4.0 h at +3.7 GW)
K_LIN = (10.8 - pr.LOLE_STD) / vol.ONLY_NL_GW
VALUES = (1_000.0, 2_000.0, 5_000.0, 15_000.0, pr.VOLL)          # EUR/MWh of lost compute. Sweep up to VoLL; 15,000 is WORKING (no source)
TDTR_MAX_HOURS = 0.15 * vol.H                                  # SOURCED: Netcode art. 7.1c, at least 85% of hours (1,314 h/yr)
LEVELS = {"V1 bring your own firmness": (0.5, 1.0), "V2 adequacy-only interruptible contract (proposal)": (0.5, 1.0),
          "V3 existing backup counts": (0.0, 0.25, 0.5)}


def new_site_mw() -> dict:
    """Per-draw new-site load (GW) in the delivery year and 2030, and the MVZ high new-site load (GW, median)."""
    s = dc.simulate()
    yrs = list(range(2025, 2036))
    i29, i30 = yrs.index(2029), yrs.index(2030)
    new_dy = (0.25 * s["new_mw"][:, i29] + 0.75 * s["new_mw"][:, i30]) / 1e3
    req = pd.read_csv(RESULTS / "dc_required_running_2030.csv")      # growth basis, as gap_gw
    pick = lambda y: float(req[(req.year == y) & (req.scenario == "high") & (req.metric == "avg_mw")].p50.iat[0]) / 1e3
    new_30 = s["new_mw"][:, i30] / 1e3
    return dict(new_dy=new_dy, new_30=new_30, twh_30=s["twh"][:, i30],
                new_h_dy=pick("DY2029-30"), new_h_30=pick("2030"))


def _netted(variant: str, level: float, ns: dict) -> tuple[float, np.ndarray, np.ndarray]:
    """GW taken out of the target at MVZ high (b_h), per draw (b_i), and per draw in calendar 2030."""
    if variant.startswith("V3"):
        n = len(ns["new_dy"])
        return level, np.full(n, level), np.full(n, level)
    return level * ns["new_h_dy"], level * ns["new_dy"], level * ns["new_30"]


def _with_case(case: str, b_h: float, fn):
    """Run fn(key) with a temporary case whose need at MVZ high is lower by b_h."""
    key = f"{case} netted"
    pr.CASES[key] = pr.CASES[case] - b_h
    try:
        return fn(key)
    finally:
        pr.CASES.pop(key, None)


def dc_cost(variant: str, b_i: np.ndarray, m: pr.Market) -> dict:
    """Mean yearly cost borne by data centres (EUR M)."""
    if variant.startswith("V1"):
        return {"dc_cost": float(b_i.mean() * pr.net_cone(m))}
    if variant.startswith("V3"):
        return {"dc_cost": 0.0}
    out = {}
    for shape, hrs in (("exp", pr.LOLE_STD * np.exp(K_EXP * b_i)), ("lin", pr.LOLE_STD + K_LIN * b_i)):
        out[f"hours_{shape}"] = float(hrs.mean())
        for val in VALUES:
            out[f"dc_cost_{shape}_{int(val)}"] = float((b_i * 1e3 * hrs * val).mean() / 1e6)
        out[f"break_even_value_{shape}"] = float(pr.net_cone(m) * 1e3 / hrs.mean())
    out["break_even_value_tdtr_max"] = float(pr.net_cone(m) * 1e3 / TDTR_MAX_HOURS)
    out["dc_cost"] = out[f"dc_cost_exp_{int(15_000)}"]          # WORKING, no source (kept for v1 page & existing tests)
    return out


def run(gaps: np.ndarray, ns: dict) -> pd.DataFrame:
    s_r3 = c2.household_share()
    trig = pd.read_csv(RESULTS / "v3_cbs_trigger.csv")
    t_lo = float(trig[(trig.year == "2030") & (trig.basis == "growth") & (trig.ict_share == 0.25)].cbs_trigger_twh.iat[0])
    t_hi = float(trig[(trig.year == "2030") & (trig.basis == "growth") & (trig.ict_share == 0.0)].cbs_trigger_twh.iat[0])
    rows = []
    for variant, levels in LEVELS.items():
        for level in levels:
            b_h, b_i, b_30 = _netted(variant, level, ns)
            g = gaps - (b_h - b_i)                 # the draw's distance below the (netted) MVZ high target
            seen_30 = ns["twh_30"] - b_30 * vol.H / 1e3   # TWh the trigger still sees as firm-needing load
            for rule, r in c2.BID_RULES.items():
                for design in ("clear", "sloped"):
                    m = pr.Market(pricing=design, r_exist=r)
                    for case in pr.CASES:
                        def go(key):
                            df = pr.cost_split(g, key, m)
                            _, dec = rv.policies(key, g, m, pr.MOTHBALL)
                            v = pr.target_volume(g, key, m)
                            v_h = float(pr.target_volume(np.zeros(1), key, m)[0])
                            dec["c_cisaf"] = cs.run_policy(cs.BASE_SHARE * v_h, v, v_h, m, "MVZ high")["total"]
                            dec["c_cisaf_ev"] = cs.run_policy(cs.BASE_SHARE * v_h, v, v_h, m, "evidence")["total"]
                            return pr.summarise(df, key), dec
                        sm, dec = _with_case(case, b_h, go)
                        need_h = pr.CASES[case] - b_h
                        need_i = np.maximum(need_h - g, 0.0)
                        row = dict(variant=variant, level=level, bid_rule=rule, r_exist=r, design=design, case=case,
                                   b_h_gw=b_h, b_mean_gw=float(b_i.mean()), need_h_gw=need_h,
                                   need_mean_gw=float(need_i.mean()), share_need_positive=float((need_i > 1e-9).mean()),
                                   share_above_trigger_low=float((seen_30 > t_lo).mean()),
                                   share_above_trigger_high=float((seen_30 > t_hi).mean()),
                                   trigger_low_equiv_twh=t_lo + float(np.median(b_30)) * vol.H / 1e3,
                                   cost_h=sm["cost_h_meur"], over_cost=sm["over_cost_mean"], c_2=dec["c_2"],
                                   c_cisaf=dec["c_cisaf"], c_cisaf_ev=dec["c_cisaf_ev"],
                                   c_2_share_meeting=dec["c_2_share_meeting"],
                                   hh_cost_h=c2.per_household(sm["cost_h_meur"], s_r3),
                                   hh_c_2=c2.per_household(dec["c_2"], s_r3))
                        row.update(dc_cost(variant, b_i, m))
                        rows.append(row)
    df = pd.DataFrame(rows)
    keys = ["bid_rule", "design", "case"]
    base = df[(df.variant.str.startswith("V3")) & (df.level == 0.0)].set_index(keys)[
        ["cost_h", "c_2", "over_cost", "c_cisaf", "c_cisaf_ev"]]
    j = df.join(base, on=keys, rsuffix="_base")
    # consumer cost = auction cost. System resource cost = auction cost + cost borne by data centres.
    for pol in ("cisaf", "cisaf_ev"):
        df[f"consumer_saving_{pol}"] = j[f"c_{pol}_base"] - j[f"c_{pol}"]
        df[f"system_saving_{pol}"] = df[f"consumer_saving_{pol}"] - df.dc_cost
        df[f"transfer_{pol}"] = np.minimum(df.dc_cost, df[f"consumer_saving_{pol}"].clip(lower=0))
    df["consumer_saving_h"] = j.cost_h_base - j.cost_h
    df["consumer_saving_c2"] = j.c_2_base - j.c_2
    df["over_cost_change"] = j.over_cost - j.over_cost_base
    df["hh_saving_c2"] = [c2.per_household(x, s_r3) for x in df.consumer_saving_c2]
    df["system_net_c2"] = df.consumer_saving_c2 - df.dc_cost          # > 0: cheaper for the system than the auction
    df["system_saving_h"] = df.consumer_saving_h - df.dc_cost
    return df


def corrected_case() -> pd.DataFrame:
    """C2 when the coordinated need comes back: draws scaled by the mean back-test error (src.checkpoint2_v3) and a
    quarter of MVZ's 'Datacenters & ICT' growth read as ICT (WORKING). Writes results/v3_c2_firmness_corrected.csv."""
    bt = pd.read_csv(RESULTS / "v3_backtest_corrected.csv").set_index("correction")
    scale = float(bt.loc["mean", "scale"])
    ns = new_site_mw()
    # with a quarter of the category read as ICT, MVZ high's new data-centre load is lower by that quarter of growth
    ict = {y: 0.25 * (vol.MVZ_HIGH_TWH[y] - vol.MVZ_REF_2025) * 1e6 / vol.H / 1e3 for y in ("DY2029-30", 2030)}
    ns = dict(ns, new_dy=ns["new_dy"] * scale, new_30=ns["new_30"] * scale, twh_30=ns["twh_30"] * scale,
              new_h_dy=max(ns["new_h_dy"] - ict["DY2029-30"], 0.0), new_h_30=max(ns["new_h_30"] - ict[2030], 0.0))
    d = pd.read_csv(RESULTS / "volume_draws_dy2029_30.csv.gz")
    gaps = vol.gap_gw(d.dc_twh.to_numpy() * scale, "DY2029-30", 0.25)
    global LEVELS
    keep = LEVELS
    LEVELS = {"V1 bring your own firmness": (1.0,), "V2 adequacy-only interruptible contract (proposal)": (1.0,),
              "V3 existing backup counts": (0.0, 0.5)}
    try:
        df = run(gaps, ns)
    finally:
        LEVELS = keep
    df.insert(0, "demand_case", "back-test corrected (mean error), ICT share 25%")
    df.to_csv(RESULTS / "v3_c2_firmness_corrected.csv", index=False)
    return df


def main() -> None:
    pd.set_option("display.width", 250)
    ns = new_site_mw()
    gaps = pr.load_gaps()
    print(f"new-site load at MVZ high DY {ns['new_h_dy']:.3f} GW, draw mean {ns['new_dy'].mean():.3f} GW")
    df = run(gaps, ns)
    df.to_csv(RESULTS / "v3_c2_firmness.csv", index=False)
    cols = ["variant", "level", "bid_rule", "design", "case", "b_h_gw", "need_mean_gw", "share_above_trigger_low",
            "cost_h", "over_cost", "c_2", "consumer_saving_c2", "hh_saving_c2", "dc_cost", "system_net_c2",
            "c_2_share_meeting"]
    print(df[df.design == "sloped"][cols].round(2).to_string(index=False))
    v2 = df[df.variant.str.startswith("V2") & (df.design == "sloped") & (df.case == "coordinated")]
    print(v2.filter(regex="variant|level|bid_rule|hours|break_even|dc_cost").round(1).to_string(index=False))


if __name__ == "__main__":
    main()

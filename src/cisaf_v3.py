"""CISAF-compliant procurement policies (after Checkpoint 3, change 1). Tier: Range (it rests on the bid rule).

Commission Communication C/2025/3602 (CISAF, OJ C 4 July 2025), Annex I, criterion 10 (market-wide mechanisms):
"One main competitive bidding process for 75 %-90 % of the estimated target demand for the delivery window should
take place 4-6 years ahead of the delivery window." Adjustment auctions may follow closer to delivery. Footnote 6:
if cross-border capacity cannot take part in the main auctions, at least 10% of the estimated volume plus the
maximum entry capacity must go to the adjustment auctions. Point 111: a target-model mechanism is compatible if it
meets all Annex I criteria. Footnote 5 (criterion 9): Member States are free to procure a lesser volume than the
maximum target demand.

So the T-4 share of the target is both a floor (75%) and a ceiling (90%), and some T-1 volume is mandatory. The open
choice is which demand the T-1 top-up is sized to:
  'MVZ high'  T-1 tops up to the MVZ high volume in every draw, whatever the evidence shows at T-1.
  'evidence'  T-1 tops up to the draw's own need (the volume the evidence supports at T-1).
Shortfall is always measured against the draw's own need and valued at SHORT_COST, as in src.procurement_review.

Run: python -m src.cisaf_v3
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from src import checkpoint2_v3 as c2
from src import procurement as pr
from src import procurement_review as rv
from src import t1_ownership as own

RESULTS = pr.RESULTS
SHARES = (0.75, 0.875, 0.90)
BASE_SHARE = 0.90                     # baseline: the CISAF ceiling, the compliant policy closest to buying MVZ high at T-4
XB_MEC_GRID = (0.0, 1.5, 2.22, 2.5, 3.7)
XB_PRICES = (14.01, 25.39)


def run_policy(t4_target: float, v: np.ndarray, v_h: float, m: pr.Market, sized: str,
               mothball: float = pr.MOTHBALL, t1_new: bool = True) -> dict:
    """t1_new: the T-1 auction also admits new short-lead resources (batteries, demand response) at net CONE, as
    CISAF criterion 10 expects ('taking into account the lead time for developing demand response and storage').
    WORKING: their price is net CONE and their volume is not limited."""
    goal = np.full_like(v, v_h) if sized == "MVZ high" else v
    r = rv.two_stage(t4_target, goal, m, True, mothball)
    new = np.maximum(goal - (r["q4"] + r["y"]), 0.0) if t1_new else np.zeros_like(v)
    short = np.maximum(v - (r["q4"] + r["y"] + new), 0.0)
    total = r["c4"] + r["t1_cost"] + new * pr.net_cone(m) + short * pr.SHORT_COST
    return dict(t4_gw=float(r["q4"].mean()), t1_gw=float(r["y"].mean()), t1_new_gw=float(new.mean()),
                t4_cost=float(r["c4"].mean()), t1_cost=float(r["t1_cost"].mean() + (new * pr.net_cone(m)).mean()),
                total=float(total.mean()), share_meeting=float((short <= 1e-6).mean()),
                shortfall_mw=float(short.mean() * 1e3))


def table(gaps: np.ndarray) -> pd.DataFrame:
    s_r3, s_r2 = c2.household_share(), c2.household_share("R2 combined")
    rows = []
    for rule, r in c2.BID_RULES.items():
        for design in ("clear", "sloped"):
            m = pr.Market(pricing=design, r_exist=r)
            for case in pr.CASES:
                v = pr.target_volume(gaps, case, m)
                v_h = float(pr.target_volume(np.zeros(1), case, m)[0])
                _, dec = rv.policies(case, gaps, m, pr.MOTHBALL)
                opt = dec["t4_target_opt"]
                grid = np.round(np.arange(0.75, 0.9001, 0.005), 3)
                best = min(grid, key=lambda s: run_policy(s * v_h, v, v_h, m, "evidence")["total"])
                pols = [("Buy MVZ high at T-4 (100%, not compliant)", v_h, "MVZ high", 1.0)]
                pols += [(f"MVZ high target, {s:.1%} at T-4, top-up to MVZ high", s * v_h, "MVZ high", s) for s in SHARES]
                pols += [(f"MVZ high target, {s:.1%} at T-4, top-up to the evidence", s * v_h, "evidence", s) for s in SHARES]
                pols += [("Two-stage optimum, uncapped", opt, "evidence", opt / v_h),
                         ("Two-stage optimum capped at 90% at T-4", min(opt, 0.9 * v_h), "evidence", min(opt / v_h, 0.9)),
                         ("Best compliant T-4 share, top-up to the evidence", best * v_h, "evidence", best)]
                for name, t4, sized, share in pols:
                    for t1_new in (True, False):
                        out = run_policy(t4, v, v_h, m, sized, t1_new=t1_new)
                        rows.append(dict(bid_rule=rule, r_exist=r, design=design, case=case, policy=name, sized=sized,
                                         t1_new=t1_new, t4_share=share,
                                         compliant=bool(0.75 - 1e-9 <= share <= 0.90 + 1e-9), **out))
    df = pd.DataFrame(rows)
    keys = ["bid_rule", "design", "case", "t1_new"]
    base = df[df.policy == f"MVZ high target, {BASE_SHARE:.1%} at T-4, top-up to MVZ high"].set_index(keys).total
    df["saving_vs_compliant_base"] = df.total - df.join(base, on=keys, rsuffix="_b").total_b
    df["saving_vs_compliant_base"] *= -1
    for lab, s in (("r3", s_r3), ("r2", s_r2)):
        df[f"hh_total_{lab}"] = [c2.per_household(x, s) for x in df.total]
        df[f"hh_saving_{lab}"] = [c2.per_household(x, s) for x in df.saving_vs_compliant_base]
    return df


def sizing_saving(df: pd.DataFrame) -> pd.DataFrame:
    """Saving from sizing the T-1 top-up to the evidence instead of MVZ high, same T-4 share."""
    a = df[df.sized == "MVZ high"].copy()
    a = a[a.policy.str.startswith("MVZ high target")]
    a["share_key"] = a.t4_share
    b = df[(df.sized == "evidence") & df.policy.str.startswith("MVZ high target")]
    j = a.merge(b, on=["bid_rule", "design", "case", "t1_new", "t4_share"], suffixes=("_mvz", "_ev"))
    j["saving_sizing"] = j.total_mvz - j.total_ev
    s_r3 = c2.household_share()
    j["hh_saving_sizing_r3"] = [c2.per_household(x, s_r3) for x in j.saving_sizing]
    return j[["bid_rule", "design", "case", "t1_new", "t4_share", "total_mvz", "total_ev", "share_meeting_mvz",
              "share_meeting_ev", "saving_sizing", "hh_saving_sizing_r3"]]


def xb_reservation(gaps: np.ndarray, mothball: float = pr.MOTHBALL) -> pd.DataFrame:
    """Later delivery years Y-4 / Y-1 reservation under CISAF Annex I fn. 6 and Art. 26 gross-up."""
    top_share = float(own.owner_shares(True).iloc[0])
    rows = []
    for rule, r in c2.BID_RULES.items():
        for design in ("clear", "sloped"):
            m = pr.Market(pricing=design, r_exist=r)
            s_dom = pr.supply_curve(m)
            lo_dom = np.r_[0.0, s_dom.cum_gw.to_numpy()[:-1]]
            hi_dom = s_dom.cum_gw.to_numpy()
            bid_dom = s_dom.bid.to_numpy()
            gas_dom = (s_dom.block.str.startswith("Gas") | (s_dom.block == "Retiring gas kept")).to_numpy(bool)
            nc = pr.net_cone(m)
            for case in pr.CASES:
                v = pr.target_volume(gaps, case, m)
                v_h = float(pr.target_volume(np.zeros(1), case, m)[0])
                specs = [(0.0, np.nan)] + [(mec, p_xb) for mec in XB_MEC_GRID if mec > 0.0 for p_xb in XB_PRICES]
                for mec_gw, p_xb in specs:
                    t4_max_share = max(0.0, 0.90 - mec_gw / v_h)
                    t4_target = t4_max_share * v_h
                    q4_arr, c4_arr = rv.t4_stage(np.array([t4_target]), m)
                    q4, c4 = float(q4_arr[0]), float(c4_arr[0])

                    # Art. 26: gross up coordinated target by MEC to avoid import double-counting
                    v_gross = v + mec_gw if case == "coordinated" else v
                    v_h_gross = v_h + mec_gw if case == "coordinated" else v_h

                    # Uncontracted domestic slices above q4, scaled by (1 - mothball)
                    rem_gw = np.maximum(hi_dom - np.maximum(lo_dom, q4), 0.0) * (1.0 - mothball)
                    keep = rem_gw > 1e-12
                    blocks = [(float(g), float(b), False, bool(gs))
                              for g, b, gs in zip(rem_gw[keep], bid_dom[keep], gas_dom[keep])]
                    if mec_gw > 0.0:
                        blocks.append((float(mec_gw), float(p_xb), True, False))
                    y1_df = pd.DataFrame(blocks, columns=["gw", "bid", "is_xb", "is_gas"])
                    y1_df = y1_df.sort_values("bid", kind="stable").reset_index(drop=True)

                    y_gw = y1_df.gw.to_numpy(float)
                    y_bid = y1_df.bid.to_numpy(float)
                    y_xb = y1_df.is_xb.to_numpy(bool)
                    y_gas = y1_df.is_gas.to_numpy(bool)
                    y_lo = np.r_[0.0, np.cumsum(y_gw)[:-1]] if len(y_gw) else np.zeros(0)
                    y_cap = float(y_gw.sum())
                    A_dom = float(y_gw[~y_xb].sum()) if len(y_gw) else 0.0
                    dom_gas_gw = float(y_gw[y_gas].sum()) if len(y_gw) else 0.0
                    A_total = A_dom + mec_gw
                    top_dom = top_share * dom_gas_gw
                    top_y1 = max(top_dom, 0.20 * mec_gw)

                    for sized in ("MVZ high", "evidence"):
                        target_tot = np.full_like(v_gross, v_h_gross) if sized == "MVZ high" else v_gross
                        goal_t1 = np.maximum(target_tot - q4, 0.0)
                        if len(y_gw):
                            y_taken = np.clip(goal_t1[:, None] - y_lo[None, :], 0.0, y_gw[None, :])
                            t1_dom = y_taken[:, ~y_xb].sum(1)
                            t1_xb = y_taken[:, y_xb].sum(1) if y_xb.any() else np.zeros_like(goal_t1)
                            y_acc = y_taken > 1e-12
                            y_last = np.where(y_acc.any(1), y_acc.shape[1] - 1 - np.argmax(y_acc[:, ::-1], axis=1), 0)
                            t1_existing = t1_dom + t1_xb
                            p1 = np.where(t1_existing > 1e-12, y_bid[y_last], 0.0)
                        else:
                            t1_dom = np.zeros_like(goal_t1)
                            t1_xb = np.zeros_like(goal_t1)
                            t1_existing = np.zeros_like(goal_t1)
                            p1 = np.zeros_like(goal_t1)

                        t1_new = np.maximum(goal_t1 - y_cap, 0.0)
                        short = np.maximum(v_gross - (q4 + t1_existing + t1_new), 0.0)
                        total = c4 + t1_existing * p1 + t1_new * nc + short * pr.SHORT_COST
                        need = t1_existing > 1e-9
                        piv = need & ((A_total - top_y1) < (t1_existing - 1e-9))

                        rows.append(dict(
                            bid_rule=rule,
                            design=design,
                            case=case,
                            mec_gw=float(mec_gw),
                            p_xb_keur=p_xb,
                            t4_max_share=t4_max_share,
                            sized=sized,
                            t4_gw=q4,
                            t1_dom_gw=float(t1_dom.mean()),
                            t1_xb_gw=float(t1_xb.mean()),
                            t1_new_gw=float(t1_new.mean()),
                            total=float(total.mean()),
                            share_meeting=float((short <= 1e-6).mean()),
                            pivotal_share_t1=float(piv.mean()),
                        ))
    df = pd.DataFrame(rows)
    keys = ["bid_rule", "design", "case"]
    base = df[(df.mec_gw == 0.0) & (df.sized == "MVZ high")].set_index(keys).total
    df["saving_vs_compliant_base"] = df.join(base, on=keys, rsuffix="_b").total_b - df.total
    cols = [
        "bid_rule", "design", "case", "mec_gw", "p_xb_keur", "t4_max_share", "sized",
        "t4_gw", "t1_dom_gw", "t1_xb_gw", "t1_new_gw", "total", "share_meeting",
        "pivotal_share_t1", "saving_vs_compliant_base",
    ]
    return df[cols]


def main() -> None:
    pd.set_option("display.width", 250)
    gaps = pr.load_gaps()
    df = table(gaps)
    df.to_csv(RESULTS / "v3_cisaf_policies.csv", index=False)
    print(df[(df.design == "sloped") & df.t1_new][["bid_rule", "case", "policy", "t4_share", "t4_gw", "t1_gw", "t1_new_gw", "total",
                                      "share_meeting", "shortfall_mw", "saving_vs_compliant_base", "hh_saving_r3"]].round(3).to_string(index=False))
    s = sizing_saving(df)
    s.to_csv(RESULTS / "v3_cisaf_sizing.csv", index=False)
    print(s.round(2).to_string(index=False))
    xb = xb_reservation(gaps)
    xb.to_csv(RESULTS / "v3_cisaf_xb.csv", index=False)
    print(xb[xb.design == "sloped"].round(3).to_string(index=False))


if __name__ == "__main__":
    main()

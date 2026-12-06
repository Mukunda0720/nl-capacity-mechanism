"""Review of the T-4 / T-1 results: segmentation versus uncertainty, T-1 bidding bound, reliability, sloped design.

Definitions (all expected values over the 10,000 delivery-year draws, EUR M a year):
  C_H    buy the MVZ high volume at T-4 (covers every draw).
  PF1    perfect foresight, one auction: each draw buys its own need at T-4.
  C_2    two-stage optimum under uncertainty: best T-4 target, then T-1 tops up from uncontracted existing units.
  PF2    perfect foresight in the same two-stage design: each draw knows its need and picks its own best T-4 target
         from the same grid, then tops up at T-1 under the same rules. It must meet the standard (no shortfall).
         PF2_free drops that condition. Since the uncertain policy's single target is one of the choices open to every
         draw, C_2 >= PF2_free and C_2 (meeting the standard) >= PF2 always hold. (Before December 2026 PF2 bought a
         fixed share alpha of each draw's need at T-4. That benchmark is not an optimum and could exceed C_2.)
  Two-stage saving = C_H - C_2 = segmentation part (PF1 - PF2) + uncertainty part (the remainder).

T-1 pricing rules:
  "bid"   base: uncontracted existing units bid their own costs, pay-as-clear on what is left (assumes no market power).
  "t4"    T-1 units are paid at least the average T-4 price.
  "single" bound: every MW bought at T-4 and T-1 is paid one price, as in a single auction for the total volume,
          so splitting the auction cannot lower the price that existing units receive (no segmentation gain).

Run: python -m src.procurement_review
"""
from __future__ import annotations

from functools import lru_cache

import numpy as np
import pandas as pd

from src import procurement as pr
from src import volume as vol

RESULTS = pr.RESULTS
TOL = 1e-9

# the supply curve is read from CSV on every call in src.procurement; cache it per Market for this grid search
_curve = pr.supply_curve
pr.supply_curve = lru_cache(maxsize=None)(lambda m: _curve(m))


def t4_stage(target: np.ndarray, m: pr.Market) -> tuple[np.ndarray, np.ndarray]:
    """Cleared T-4 volume (GW) and cost (EUR M) for T-4 target volumes, under the market's pricing design."""
    target = np.atleast_1d(np.asarray(target, float))
    if m.pricing in ("sloped", "voll_sloped"):
        return pr.settle(target, m)
    return target, target * pr.clear(target, m)[0]


def two_stage(target, v: np.ndarray, m: pr.Market, t1: bool = True, mothball: float = pr.MOTHBALL,
              t1_rule: str = "bid") -> dict:
    """Per-draw cost of a T-4 target (scalar, or one per draw) followed by a T-1 top-up."""
    s = pr.supply_curve(m)
    cum, bid = s.cum_gw.to_numpy(), s.bid.to_numpy()
    target = np.broadcast_to(np.asarray(target, float), v.shape)
    uniq, inv = np.unique(target, return_inverse=True)
    q_u, c_u = t4_stage(uniq, m)
    q4, c4 = q_u[inv], c_u[inv]
    p4 = c4 / np.maximum(q4, TOL)
    short = np.maximum(v - q4, 0.0)
    cap = np.maximum(cum[-1] - q4, 0.0) * (1 - mothball) if t1 else np.zeros_like(q4)
    y = np.minimum(short, cap)
    pos = q4 + y / max(1 - mothball, TOL)
    p1 = np.where(y > 0, bid[np.minimum(np.searchsorted(cum, pos - TOL), len(cum) - 1)], 0.0)
    t1_cost = y * p1
    if t1_rule == "t4":            # T-1 units paid at least the T-4 average price
        t1_cost = y * np.where(y > 0, np.maximum(p1, p4), 0.0)
    elif t1_rule == "single":      # no segmentation: every MW bought is paid one price, as in a single auction
        pu = np.maximum(p1, p4)
        t1_cost = np.where(y > 0, (q4 + y) * pu - c4, 0.0)
    unserved = short - y
    return dict(q4=q4, c4=c4, y=y, t1_cost=t1_cost, unserved=unserved,
                total=c4 + t1_cost + unserved * pr.SHORT_COST)


def summary(name: str, r: dict) -> dict:
    un = r["unserved"]
    return dict(policy=name, q4_cleared=float(r["q4"].mean()), t1_gw=float(r["y"].mean()),
                t4_cost=float(r["c4"].mean()), t1_cost=float(r["t1_cost"].mean()),
                shortfall_value=float((un * pr.SHORT_COST).mean()), total=float(r["total"].mean()),
                share_meeting_standard=float((un <= 1e-6).mean()), expected_shortfall_mw=float(un.mean() * 1000),
                shortfall_mw_given_short=float(un[un > 1e-6].mean() * 1000) if (un > 1e-6).any() else 0.0)


def split_at_step(u: dict, pf: dict, v: np.ndarray, m: pr.Market) -> dict:
    """Split the uncertainty part (policy u under uncertainty less perfect foresight pf, both meeting the standard)
    per draw into a volume part (MW_u - MW_pf) x avg_pf and a price part MW_u x (avg_u - avg_pf), as in
    pr.cost_split. The price-step effect is the price part in draws whose own need lies below the step to new build
    (the end of the existing and closing fleet) while the T-4 auction under uncertainty clears above it, so that net
    CONE sets the price on every MW. Everything else is the remainder."""
    end = float(pr.supply_curve(m).cum_gw.iat[-1])
    mw_u, mw_p = u["q4"] + u["y"], pf["q4"] + pf["y"]
    c_u, c_p = u["c4"] + u["t1_cost"], pf["c4"] + pf["t1_cost"]
    a_u, a_p = c_u / np.maximum(mw_u, TOL), c_p / np.maximum(mw_p, TOL)
    price = mw_u * (a_u - a_p)
    hit = (v <= end) & (u["q4"] > end + TOL)
    total = float((u["total"] - pf["total"]).mean())
    return dict(unc_price_step=float(np.where(hit, price, 0.0).mean()),
                unc_remainder=total - float(np.where(hit, price, 0.0).mean()),
                unc_share_draws_step=float(hit.mean()), fleet_end_gw=end)


def policies(case: str, gaps: np.ndarray, m: pr.Market, mothball: float = pr.MOTHBALL,
             t1_rule: str = "bid") -> tuple[pd.DataFrame, dict]:
    v = pr.target_volume(gaps, case, m)
    v_h = float(pr.target_volume(np.zeros(1), case, m)[0])
    # the grid reaches above the largest draw, so a target that meets the standard in every draw always exists, also
    # when draws exceed MVZ high (negative gaps). Real draws all sit below MVZ high, so this changes no published result.
    grid = np.round(np.arange(v.min() - 1.0, max(v_h, float(v.max())) + 0.5, 0.01), 3)
    run = lambda tgt, t1=True: two_stage(tgt, v, m, t1, mothball, t1_rule)
    r2 = [run(g) for g in grid]
    tot2 = np.array([r["total"].mean() for r in r2])
    ok2 = np.array([(r["unserved"] <= 1e-6).all() for r in r2])
    per_draw = np.stack([r["total"] for r in r2])                       # grid x draws
    met = np.stack([r["unserved"] <= 1e-6 for r in r2])
    tot1 = np.array([run(g, False)["total"].mean() for g in grid])
    g2, g1 = float(grid[tot2.argmin()]), float(grid[tot1.argmin()])
    assert ok2.any(), "no T-4 target on the grid meets the standard in every draw"
    g2r = float(grid[np.where(ok2, tot2, np.inf).argmin()])
    rows = {"Buy MVZ high at T-4": run(v_h),
            "MVZ high system with the MVZ low data-centre path, at T-4": run(v_h - vol.mvz_low_path_gw("DY2029-30")),
            "Buy P50 need at T-4, rest at T-1": run(float(np.median(v))),
            "Newsvendor at T-4, no T-1": run(g1, False),
            "Single T-4 auction meeting the standard in every draw": run(float(v.max()), False),
            "Two-stage optimum (T-4 then T-1)": run(g2),
            "Two-stage optimum meeting the standard in every draw": run(g2r)}
    out = pd.DataFrame([summary(k, r) for k, r in rows.items()])
    # perfect foresight, one auction, and with the two-stage optimum's split
    pf1 = run(v, False)
    opt = rows["Two-stage optimum (T-4 then T-1)"]
    alpha = float(opt["q4"].mean() / (opt["q4"] + opt["y"]).mean())
    # perfect foresight in the same two-stage design: each draw takes its cheapest grid target that meets the standard
    # (the draw's own need, bought at T-4, is one more option, so PF2 <= PF1 holds exactly, not only up to the grid)
    own = run(v)["total"]
    best = np.where(met, per_draw, np.inf).argmin(axis=0)
    tgt = np.where(own <= np.where(met, per_draw, np.inf).min(axis=0), v, grid[best])
    pf2 = run(tgt)
    pf2_free_c = float(np.minimum(per_draw.min(axis=0), own).mean())
    out = pd.concat([out, pd.DataFrame([summary("Perfect foresight, one auction", pf1),
                                        summary("Perfect foresight, same T-4/T-1 split", pf2)])], ignore_index=True)
    step = split_at_step(rows["Two-stage optimum meeting the standard in every draw"], pf2, v, m)
    t = out.set_index("policy").total
    c_h, c_2 = t["Buy MVZ high at T-4"], t["Two-stage optimum (T-4 then T-1)"]
    pf1_c, pf2_c = t["Perfect foresight, one auction"], t["Perfect foresight, same T-4/T-1 split"]
    rel = out.set_index("policy").share_meeting_standard
    dec = dict(case=case, design=m.pricing, mothball=mothball, t1_rule=t1_rule, alpha=alpha, t4_target_opt=g2,
               c_h=c_h, c_2=c_2, c_2_share_meeting=rel["Two-stage optimum (T-4 then T-1)"],
               c_2_reliable=t["Two-stage optimum meeting the standard in every draw"], t4_target_reliable=g2r,
               newsvendor=t["Newsvendor at T-4, no T-1"],
               single_reliable=t["Single T-4 auction meeting the standard in every draw"], pf1=pf1_c, pf2=pf2_c, saving=c_h - c_2,
               segmentation=pf1_c - pf2_c, uncertainty=(c_h - c_2) - (pf1_c - pf2_c), over_forecast=c_h - pf1_c,
               cost_of_uncertainty=c_2 - pf2_c, pf2_free=pf2_free_c, cost_of_uncertainty_free=c_2 - pf2_free_c,
               cost_of_uncertainty_reliable=t["Two-stage optimum meeting the standard in every draw"] - pf2_c,
               saving_reliable=c_h - t["Two-stage optimum meeting the standard in every draw"],
               **step)
    return out.assign(case=case, design=m.pricing, mothball=mothball, t1_rule=t1_rule), dec


def main() -> None:
    gaps = pr.load_gaps()
    tabs, decs = [], []
    for design in ("clear", "sloped"):
        m = pr.Market(pricing=design)
        for case in pr.CASES:
            for rule in ("bid", "t4", "single"):
                for mb in ((0.0, pr.MOTHBALL, 0.6) if rule == "bid" else (pr.MOTHBALL,)):
                    t, d = policies(case, gaps, m, mb, rule)
                    tabs.append(t)
                    decs.append(d)
    tab, dec = pd.concat(tabs, ignore_index=True), pd.DataFrame(decs)
    tab.to_csv(RESULTS / "procurement_policies_review.csv", index=False)
    dec.to_csv(RESULTS / "procurement_saving_decomposition.csv", index=False)
    pd.set_option("display.width", 250)
    print(dec.round(2).to_string(index=False))
    print(tab[(tab.mothball == pr.MOTHBALL)].round(3).to_string(index=False))


if __name__ == "__main__":
    main()

"""T-1 market power on the CISAF-compliant baseline (after Phase 4, change 1). Tier: Range.

Under CISAF the main T-4 auction buys at most 90% of the target, so the T-1 auction carries part of every result.
This reruns the D4 test of src.t1_ownership on the compliant baseline (90% of MVZ high at T-4, T-1 top-up to MVZ high)
and on the same T-4 share with the top-up sized to the evidence.

Ownership: the plant list of src.t1_ownership (owner and source per plant). Uncertain Engie plants are assigned to
Engie ('all plants'), removed ('no Engie'), or all uncertain plants are removed ('confirmed only').
Which plants are left uncontracted at T-4 depends on bids that are not public, so we draw 2,000 random merit orders
of the plants (each plant one block) and read off what each owner holds of the uncontracted existing MW.

For each draw with T-1 volume from existing units:
  pivotal              the largest owner of the uncontracted MW is needed to meet the T-1 volume
  residual supply index (uncontracted existing MW less the largest owner's holding) / T-1 volume from existing units

Saving at the bounds (saving from sizing the top-up to the evidence instead of MVZ high, same T-4 share):
  'cost bids'          T-1 units bid their own going-forward cost, as in the main model
  'T-4 price'          every existing unit at T-1 is paid at least the T-4 clearing price (rv.two_stage t1_rule 't4')
  'pivotal at cap'     cost bids, but in draws with a pivotal owner the T-1 existing volume clears at net CONE
New short-lead resources at T-1 are paid net CONE in every case (src.cisaf_v3).

Limitation: existing units might hold back from T-4 to sell at T-1. That is not modelled here.

Run: python -m src.t1_power_cisaf
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from src import checkpoint2_v3 as c2
from src import procurement as pr
from src import procurement_review as rv
from src import t1_ownership as own

RESULTS = pr.RESULTS
SHARE = 0.90
OWNERSHIP = (("all plants", True), ("uncertain Engie plants removed", "no Engie"), ("confirmed only", False))


def _policy_cost(t4: float, goal: np.ndarray, v: np.ndarray, m: pr.Market, t1_rule: str, mothball: float,
                 piv: np.ndarray | None = None) -> tuple[np.ndarray, dict]:
    r = rv.two_stage(t4, goal, m, True, mothball, t1_rule)
    new = np.maximum(goal - (r["q4"] + r["y"]), 0.0)
    short = np.maximum(v - (r["q4"] + r["y"] + new), 0.0)
    t1 = r["t1_cost"]
    if piv is not None:                     # pivotal draws: existing T-1 volume clears at net CONE
        t1 = np.where(piv, np.maximum(t1, r["y"] * pr.net_cone(m)), t1)
    total = r["c4"] + t1 + new * pr.net_cone(m) + short * pr.SHORT_COST
    return total, r


def run(rule: str, design: str, case: str, mothball: float, gaps: np.ndarray, label: str, inc,
        n_perm: int = 2000, seed: int = 20261202) -> dict:
    m = pr.Market(pricing=design, r_exist=c2.BID_RULES[rule])
    v = pr.target_volume(gaps, case, m)
    v_h = float(pr.target_volume(np.zeros(1), case, m)[0])
    t4 = SHARE * v_h
    goal_h = np.full_like(v, v_h)
    s = pr.supply_curve(m)
    cum_end = float(s.cum_gw.iat[-1])
    gas_gw = float(s[s.block.str.startswith("Gas") | (s.block == "Retiring gas kept")].gw.sum())
    pt = own.plant_table(inc)
    mw = pt.mw.to_numpy(float) / pt.mw.sum() * gas_gw
    owner = pt.owner.to_numpy()
    owners = sorted(set(owner))
    rng = np.random.default_rng(seed)
    out = dict(bid_rule=rule, design=design, case=case, mothball=mothball, ownership=label)
    for sized, goal in (("MVZ high", goal_h), ("evidence", v)):
        r = rv.two_stage(t4, goal, m, True, mothball)
        depth = np.maximum(cum_end - r["q4"], 0.0)
        A = depth * (1 - mothball)
        y = r["y"]
        need = y > 1e-9
        dn, an, yn = depth[need], A[need], y[need]
        piv_share, rsi_med, piv_any = [], [], np.zeros(len(v))
        rsi_all = []
        for _ in range(n_perm):
            o = rng.permutation(len(mw))
            top = own._depth_holdings(mw[o], owner[o], owners, dn).max(axis=0) * (1 - mothball)
            piv = (an - top) < yn - 1e-9
            piv_share.append(piv.sum() / len(v))
            piv_any[np.flatnonzero(need)[piv]] += 1
            rsi = (an - top) / yn
            rsi_all.append(rsi)
            rsi_med.append(np.median(rsi) if len(rsi) else np.nan)
        piv_share = np.array(piv_share)
        rsi_all = np.concatenate(rsi_all) if need.any() else np.array([np.nan])
        piv_prob = piv_any / n_perm                       # per-draw probability of a pivotal owner
        out.update({f"{sized}: share draws with T-1 existing volume": float(need.mean()),
                    f"{sized}: mean T-1 existing GW": float(y.mean()),
                    f"{sized}: mean uncontracted existing GW": float(A.mean()),
                    f"{sized}: pivotal share mean": float(piv_share.mean()),
                    f"{sized}: pivotal share p10": float(np.percentile(piv_share, 10)),
                    f"{sized}: pivotal share p90": float(np.percentile(piv_share, 90)),
                    f"{sized}: RSI median": float(np.nanmedian(rsi_all)),
                    f"{sized}: RSI p10": float(np.nanpercentile(rsi_all, 10)),
                    f"{sized}: share draws RSI below 1.1": float((rsi_all < 1.1).mean() * need.mean())})
        out[f"{sized}: _piv_prob"] = piv_prob
    for bound, t1_rule in (("cost bids", "bid"), ("T-4 price", "t4")):
        th, _ = _policy_cost(t4, goal_h, v, m, t1_rule, mothball)
        te, _ = _policy_cost(t4, v, v, m, t1_rule, mothball)
        out[f"total MVZ high, {bound}"] = float(th.mean())
        out[f"total evidence, {bound}"] = float(te.mean())
        out[f"sizing saving, {bound}"] = float(th.mean() - te.mean())
    # pivotal at cap: expected cost over the per-draw pivotal probability
    ph, pe = out.pop("MVZ high: _piv_prob"), out.pop("evidence: _piv_prob")
    th0, _ = _policy_cost(t4, goal_h, v, m, "bid", mothball)
    th1, _ = _policy_cost(t4, goal_h, v, m, "bid", mothball, piv=np.ones(len(v), bool))
    te0, _ = _policy_cost(t4, v, v, m, "bid", mothball)
    te1, _ = _policy_cost(t4, v, v, m, "bid", mothball, piv=np.ones(len(v), bool))
    th = th0 + ph * (th1 - th0)
    te = te0 + pe * (te1 - te0)
    out["total MVZ high, pivotal at cap"] = float(th.mean())
    out["total evidence, pivotal at cap"] = float(te.mean())
    out["sizing saving, pivotal at cap"] = float(th.mean() - te.mean())
    return out


def main() -> None:
    pd.set_option("display.width", 250)
    gaps = pr.load_gaps()
    rows = [run(rule, d, c, mb, gaps, lab, inc) for rule in c2.BID_RULES for d in ("sloped", "clear") for c in pr.CASES
            for mb in (0.0, pr.MOTHBALL, 0.6) for lab, inc in OWNERSHIP]
    df = pd.DataFrame(rows)
    df.to_csv(RESULTS / "v3_t1_power_cisaf.csv", index=False)
    show = df[(df.design == "sloped") & (df.mothball == pr.MOTHBALL)]
    print(show.T.to_string())


if __name__ == "__main__":
    main()

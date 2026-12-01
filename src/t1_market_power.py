"""D4. Market power in the T-1 top-up auction: pivotal-supplier test and residual supply index (RSI) per draw.

Ownership. Dutch gas units by owner from Open Power System Data, conventional power plants, version 2020-10-01
(data/raw/opsd, CC-BY 4.0; its NL entries come from TenneT's published generation unit list). We map trading
subsidiaries to parent groups (PARENT below). The snapshot predates later sales and closures, so the shares are a
WORKING approximation, swept between pro-rata and worst-case placement.

T-1 segment per draw (two-stage optimum, src.procurement_review): supply = existing units not contracted at T-4,
after mothballing, A = (cum_end - q4) x (1 - mothball). Demand = the top-up y (vertical, no new build at T-1).
  pro-rata    each owner holds the same share of the uncontracted MW as of the whole gas fleet
  worst case  the largest owner's units are the dearest, so they are the last left after T-4:
              its uncontracted MW = min(its derated MW, A)
Owner k is pivotal if A - a_k < y. RSI = (A - max_k a_k) / y. RSI < 1 means a pivotal supplier.

If owners are often pivotal, the T-1 saving is given as a range: cost bids (base), and pivotal draws cleared at the
T-1 price cap (WORKING: net-CONE, the price of the new build that T-1 excludes).

Run: python -m src.t1_market_power
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from src import procurement as pr
from src import procurement_review as rv

RESULTS = pr.RESULTS
OPSD = pr.ROOT / "data" / "raw" / "opsd" / "conventional_power_plants_EU.csv"
PARENT = {"NUON": "Vattenfall", "NUONENW": "Vattenfall", "VATTENFALL": "Vattenfall",
          "VATTENFALL ENERGY TRADING": "Vattenfall", "ESSENT ENERGY TRADING B.V.": "RWE",
          "RWE SUPPLY & TRADING NL B.V.": "RWE", "ELECTRABEL NEDERLAND NV": "Engie",
          "UNIPER BENELUX N.V.": "Uniper", "EON BENELUX": "Uniper", "EPZ": "EPZ", "DELTA ENERGY B.V.": "Delta",
          "PVNED": "PVNED"}


def owner_shares() -> pd.Series:
    d = pd.read_csv(OPSD)
    g = d[(d.country == "NL") & (d.energy_source == "Natural gas")].copy()
    g["parent"] = g.company.map(PARENT).fillna("Other")
    s = g.groupby("parent").capacity.sum().sort_values(ascending=False)
    return s / s.sum()


def run(case: str, design: str, mothball: float, gaps: np.ndarray, shares: pd.Series) -> dict:
    m = pr.Market(pricing=design)
    v = pr.target_volume(gaps, case, m)
    _, dec = rv.policies(case, gaps, m, mothball)
    r = rv.two_stage(dec["t4_target_opt"], v, m, True, mothball)
    s = pr.supply_curve(m)
    cum_end = float(s.cum_gw.iat[-1])
    gas_gw = float(s[s.block.str.startswith("Gas") | (s.block == "Retiring gas kept")].gw.sum())
    A = np.maximum(cum_end - r["q4"], 0.0) * (1 - mothball)
    y = r["y"]
    top = shares.iloc[0]
    a_pro = top * A
    a_worst = np.minimum(top * gas_gw, A)
    need = y > 1e-9
    out = dict(case=case, design=design, mothball=mothball, t4_target=dec["t4_target_opt"],
               share_draws_t1_used=float(need.mean()), mean_t1_gw=float(y.mean()), mean_t1_supply_gw=float(A.mean()),
               largest_owner=shares.index[0], largest_owner_share=float(top))
    for lab, a in (("pro_rata", a_pro), ("worst", a_worst)):
        piv = need & (A - a < y - 1e-9)
        rsi = np.where(need, (A - a) / np.maximum(y, 1e-9), np.inf)
        out[f"pivotal_share_{lab}"] = float(piv.mean())
        out[f"pivotal_share_given_t1_{lab}"] = float(piv[need].mean()) if need.any() else 0.0
        out[f"rsi_p10_{lab}"] = float(np.percentile(rsi[need], 10)) if need.any() else np.nan
        # saving range: pivotal draws pay the T-1 cap (net-CONE) on all T-1 MW
        extra = np.where(piv, y * np.maximum(pr.net_cone(m) - np.where(y > 0, r["t1_cost"] / np.maximum(y, 1e-9), 0), 0), 0)
        out[f"saving_cost_bids"] = dec["saving"]
        out[f"saving_pivotal_at_cap_{lab}"] = float(dec["saving"] - extra.mean())
    return out


def main() -> None:
    gaps = pr.load_gaps()
    sh = owner_shares()
    sh.rename("share").to_csv(RESULTS / "v3_gas_owner_shares.csv")
    rows = [run(c, d, mb, gaps, sh) for c in pr.CASES for d in ("clear", "sloped") for mb in (0.0, pr.MOTHBALL, 0.6)]
    df = pd.DataFrame(rows)
    df.to_csv(RESULTS / "v3_t1_market_power.csv", index=False)
    pd.set_option("display.width", 250)
    print(sh.round(3).to_string())
    print(df.round(3).T.to_string())


if __name__ == "__main__":
    main()

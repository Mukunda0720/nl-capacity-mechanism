"""Phase 4d: euros per household per year, delivery year 2029-30, with its decomposition.

EUR per household = total cost x household share / number of households.
  total cost       pay-as-clear cost of buying for MVZ high (what the MVZ volume implies), src.procurement
  over-forecast part     that cost minus the mean cost of buying each draw's own need
  volume decision  that cost minus the expected cost of the two-stage optimum (T-4 then T-1)
  flexibility      archetype savings, src.allocation

Run: python -m src.headline   (after src.procurement and src.allocation)
"""
from __future__ import annotations

from pathlib import Path

import pandas as pd

from src import allocation as al
from src import procurement as pr

RESULTS = Path(__file__).resolve().parents[1] / "results"
RULES = ["R0 per kWh", "R1 top 100 NL", "R1 top 100 combined", "R2 combined", "R2 combined, outage spread x3",
         "R2 NL single node", "R3 windows linear 1-5, large on R2 combined"]
MAIN_RULE = "R2 combined"


def headline() -> pd.DataFrame:
    cs = pd.read_csv(RESULTS / "procurement_cost_split.csv")
    cs = cs[cs.market == "base"].set_index("case")
    pol = pd.read_csv(RESULTS / "procurement_policies.csv")
    best = pol[(pol.mothball == pr.MOTHBALL) & (pol.extra_mw == 0) & (pol.policy == "Two-stage optimum (T-4 then T-1)")].set_index("case")
    sh = pd.read_csv(RESULTS / "allocation_group_shares.csv")
    sh = sh[sh.dc == "P50 draw"].set_index("rule")
    rows = []
    for case in cs.index:
        c_plan = float(cs.loc[case, "cost_h_meur"])
        c_need = c_plan - float(cs.loc[case, "over_cost_mean"])
        c_best = float(best.loc[case, "total"])
        for rule in RULES:
            s = float(sh.loc[rule, "households"])
            per = lambda c: c * 1e6 * s / al.HOUSEHOLDS
            rows.append(dict(case=case, rule=rule, total_cost_meur=c_plan, volume_gw=float(cs.loc[case, "v_h_gw"]),
                             price_keur_mw=float(cs.loc[case, "p_h"]), household_share=s,
                             eur_per_household=per(c_plan), eur_incl_vat=per(c_plan) * (1 + al.VAT),
                             over_forecast_eur=per(c_plan - c_need), over_forecast_volume_eur=per(float(cs.loc[case, "volume_part_mean"])),
                             over_forecast_price_eur=per(float(cs.loc[case, "price_part_mean"])),
                             saving_two_stage_eur=per(c_plan - c_best)))
    return pd.DataFrame(rows)


def main() -> None:
    h = headline()
    h.to_csv(RESULTS / "headline.csv", index=False)
    print(h.round(2).to_string(index=False))


if __name__ == "__main__":
    main()

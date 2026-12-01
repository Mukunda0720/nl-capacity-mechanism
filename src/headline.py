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

import numpy as np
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


def connection_sweep() -> pd.DataFrame:
    """EUR per household (main rule) per connection level and pricing design. TenneT buys for MVZ high in all rows.
    The data-centre group carries the P50 draw plus the extra MW."""
    d = pd.read_csv(RESULTS / "procurement_designs.csv")
    draws = pd.read_csv(RESULTS / "volume_draws_dy2029_30.csv.gz")
    dc0 = pr.vol.MVZ_REF_2025 + (float(draws.dc_twh.median()) - pr.vol.CBS_2025_TWH)
    rows = []
    for extra, grp in d.groupby("extra_mw"):
        s = al.household_share(dc0 + extra * 8.76 / 1000, MAIN_RULE)
        per = lambda c: c * 1e6 * s / al.HOUSEHOLDS
        for _, r in grp.iterrows():
            rows.append(dict(extra_mw=extra, design=r.market, case=r.case, household_share=s,
                             eur_buy_mvz_high=per(r.cost_h_meur), eur_own_need_p50=per(r.cost_i_p50),
                             over_forecast_eur=per(r.over_cost_mean), price_share=r.price_share))
    return pd.DataFrame(rows)


def flex_savings() -> pd.DataFrame:
    e = pd.read_csv(RESULTS / "allocation_eur_per_archetype.csv")
    e = e[e.rule.isin(RULES)].pivot_table(index=["case", "rule"], columns="archetype", values="eur")
    out = pd.DataFrame(index=e.index)
    out["EV: smart vs unmanaged"] = e["+ EV unmanaged"] - e["+ EV smart (avoids 17 to 23 h)"]
    out["HP: flexible vs not"] = e["+ heat pump"] - e["+ heat pump, flexible"]
    out["battery: PV+battery vs PV"] = e["+ PV"] - e["+ PV and home battery"]
    out["ranking"] = np.where(out["battery: PV+battery vs PV"] > out["EV: smart vs unmanaged"],
                              "battery saves more", "smart EV saves more")
    return out.reset_index()


def main() -> None:
    h = headline()
    h.to_csv(RESULTS / "headline.csv", index=False)
    f = flex_savings()
    f.to_csv(RESULTS / "headline_flex_savings.csv", index=False)
    print(h.round(2).to_string(index=False))
    print(f.round(2).to_string(index=False))
    c = connection_sweep()
    c.to_csv(RESULTS / "headline_connection_sweep.csv", index=False)
    print(c[c.design.isin(["pay-as-clear, stepped supply", "pay-as-bid", "pay-as-clear, sloped demand"])].round(2)
          .to_string(index=False))


if __name__ == "__main__":
    main()

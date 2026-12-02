"""Household headline numbers on the compliant baseline that are derived, not read, from other results files.

The household levers and the all-electric renter's bill scale linearly with the cost recovered. This script applies
the dashboard's own functions (src.dashboard_model) to the compliant baseline cost at each end of the bid rule, so
that tests/numbers.yaml can trace these numbers to one file.

  lever_*        saving for a household that has the device (EUR a year, excl. VAT), R3 planned windows and R2 combined
  renter_shift   all-electric renter (results/v3_low_income.csv): bill under R2 combined less the bill per kWh (R0)

Run: python -m src.headline_numbers   (after src.cisaf_v3 and src.review_v3)
"""
from __future__ import annotations

import pandas as pd

from src import dashboard_model as dm

RESULTS = dm.RESULTS
POLICY = "MVZ high target, 90.0% at T-4, top-up to MVZ high"
LEVERS = {"lever_battery": ("+ PV", "+ PV and home battery"), "lever_heat_pump": ("+ heat pump", "+ heat pump, flexible")}


def compliant_costs() -> dict[str, float]:
    p = pd.read_csv(RESULTS / "v3_cisaf_policies.csv")
    p = p[(p.policy == POLICY) & (p.design == "sloped") & p.t1_new & (p.case == "coordinated")]
    return dict(zip(p.bid_rule, p.total))


def table() -> pd.DataFrame:
    dc = dm.dc_twh(0)
    smart = dm.archetypes()[2]
    li = pd.read_csv(RESULTS / "v3_low_income.csv").set_index("rule")
    renter_ref = float(li.loc["R2 combined", "bill_no_flex"] - li.loc["R0 per kWh", "bill_no_flex"])
    ref_cost = float(li.loc["R2 combined", "cost_meur"])
    rows = []
    for bid_rule, cost in compliant_costs().items():
        for rule in ("R3", "R2 combined"):
            a = lambda x: dm.eur_archetype(cost, rule, dc, x)
            vals = {k: a(hi) - a(lo) for k, (hi, lo) in LEVERS.items()}
            vals["lever_smart_ev"] = a("+ EV unmanaged") - a(smart)
            vals["household_avg"] = dm.eur_household(cost, rule, dc)
            for metric, v in vals.items():
                rows.append(dict(metric=metric, bid_rule=bid_rule, rule=rule, cost_meur=cost, value=v))
        rows.append(dict(metric="renter_shift", bid_rule=bid_rule, rule="R2 combined less R0", cost_meur=cost,
                         value=renter_ref * cost / ref_cost))
    return pd.DataFrame(rows)


def main() -> None:
    df = table()
    df.to_csv(RESULTS / "headline_derived.csv", index=False)
    print(df.round(3).to_string(index=False))


if __name__ == "__main__":
    main()

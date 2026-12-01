"""C3 (a forecast-risk charge on queue holders) and C4 (what you would have to believe). Phase 3, v3.

C3. Tier: Exploratory.
  Evidence: Spain's Royal Decree-law 7/2026 (BOE-A-2026-6544, art. 11) charges holders of demand access permits at
  1 kV or more a monthly 'prestacion por reserva de capacidad' from the permit until the access contract, as an
  advance on network tolls (offset later). Red Electrica (1 July 2026): 16 facilities gave up 1,040 MW before the
  charge applied. AEP Ohio (press release, 13 February 2026): 5,642 MW signed under the take-or-pay tariff against
  13,023 MW of load studies before it, so 57% left. Ohio Manufacturers' Association: AEP's forecast to PJM rose by
  about 3.3 GW because contracted MW now count at the 85% minimum demand instead of 60%.
  Assumptions (Working): (a) a Dutch charge makes a share e of the queued new-site MW behind the MVZ high path leave.
  (b) those that leave would not have built (the AEP case was a holdout test of our build-chance model), so the
  demand draws do not change and only the forecast falls. (c) the counterpoint: the forecast rises by the ratio
  85/60 on the new-site part, e = -(85/60 - 1).
  The charge that recovers the over-forecast cost = over-forecast cost / MW reserved and unused. Two bases: the
  2,100 MW contracted at TenneT but not in service in Noord-Holland (TenneT, 2025b) and the 1,690 MW of new-site
  contracted capacity the MVZ high path needs in the delivery year (results/dc_required_running_2030.csv).

C4. For each headline, the smallest change that flips it, from scans of one input at a time.

Run: python -m src.c3_c4_v3
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from src import c2_firmness as cf
from src import checkpoint2_v3 as c2
from src import procurement as pr
from src import procurement_review as rv
from src import volume as vol

RESULTS = pr.RESULTS
AEP_EXIT = 1 - 5642 / 13023                       # SOURCED: AEP Ohio (2025, 2026)
OMA_RISE = -(0.85 / 0.60 - 1)                     # SOURCED ratio: Ohio Manufacturers' Association (2026)
EXITS = {"no exit": 0.0, "a quarter leaves": 0.25, "AEP share leaves": AEP_EXIT,
         "counterpoint: forecast rises": OMA_RISE}
BASE_NH_MW = 2100.0                                # SOURCED: TenneT (2025b), contracted not in service, Noord-Holland


def _contracted_h_mw() -> float:
    req = pd.read_csv(RESULTS / "dc_required_running_2030.csv")
    return float(req[(req.year == "DY2029-30") & (req.scenario == "high") & (req.metric == "contracted_mw")].p50.iat[0])


def c3(gaps: np.ndarray) -> pd.DataFrame:
    new_h = cf.new_site_mw()["new_h_dy"]
    con_h = _contracted_h_mw()
    s_r3 = c2.household_share()
    rows = []
    for lab, e in EXITS.items():
        b_h = e * new_h
        g = gaps - b_h
        for rule, r in c2.BID_RULES.items():
            for design in ("clear", "sloped"):
                m = pr.Market(pricing=design, r_exist=r)
                for case in pr.CASES:
                    def go(key):
                        sm = pr.summarise(pr.cost_split(g, key, m), key)
                        _, dec = rv.policies(key, g, m, pr.MOTHBALL)
                        return sm, dec
                    sm, dec = cf._with_case(case, b_h, go)
                    over = sm["over_cost_mean"]
                    rows.append(dict(exit=lab, e=e, bid_rule=rule, design=design, case=case, forecast_cut_gw=b_h,
                                     cost_h=sm["cost_h_meur"], over_cost=over, price_share=sm["price_share"],
                                     saving=dec["saving"], uncertainty=dec["uncertainty"], over_forecast_pf=dec["over_forecast"],
                                     cost_of_uncertainty=dec["cost_of_uncertainty"],
                                     segmentation=dec["segmentation"], c_2=dec["c_2"],
                                     hh_cost_h=c2.per_household(sm["cost_h_meur"], s_r3),
                                     hh_over=c2.per_household(over, s_r3),
                                     charge_nh_keur_mw=over * 1e3 / BASE_NH_MW,
                                     charge_mvz_keur_mw=over * 1e3 / (con_h * max(1 - e, 1e-9)),
                                     charge_mvz_keur_mw_no_exit_base=over * 1e3 / con_h))
    df = pd.DataFrame(rows)
    keys = ["bid_rule", "design", "case"]
    base = df[df.e == 0].set_index(keys)[["cost_h", "over_cost"]]
    j = df.join(base, on=keys, rsuffix="_base")
    df["consumer_saving_h"] = j.cost_h_base - j.cost_h
    df["hh_saving_h"] = [c2.per_household(x, s_r3) for x in df.consumer_saving_h]
    return df


def c4_scans(gaps: np.ndarray) -> pd.DataFrame:
    rows = []
    # 1. bid rule: over-forecast cost, price share, two-stage saving
    for r in np.round(np.arange(0.10, 0.91, 0.05), 2):
        m = pr.Market(pricing="sloped", r_exist=float(r))
        sm = pr.summarise(pr.cost_split(gaps, "coordinated", m), "coordinated")
        _, dec = rv.policies("coordinated", gaps, m, pr.MOTHBALL)
        rows.append(dict(scan="bid rule r_exist", x=float(r), over_cost=sm["over_cost_mean"],
                         price_share=sm["price_share"], saving=dec["saving"]))
    # 2. demand level: scale every DY draw by k (the back-test correction is k = 1.25)
    d = vol.load_draws()
    for k in np.round(np.arange(1.0, 2.31, 0.1), 2):
        g = vol.gap_gw(d["DY2029-30"] * k, "DY2029-30")
        x30 = d[2030] * k
        m = pr.Market(pricing="sloped")
        sm = pr.summarise(pr.cost_split(g, "coordinated", m), "coordinated")
        _, dec = rv.policies("coordinated", g, m, pr.MOTHBALL)
        rows.append(dict(scan="demand scale", x=float(k), dc_2030_p50=float(np.median(x30)),
                         dc_2030_p90=float(np.percentile(x30, 90)),
                         share_reach_mvz_high=float((x30 >= vol.MVZ_HIGH_TWH[2030]).mean()),
                         share_coord_need=float((vol.need_coordinated(g) > 1e-9).mean()),
                         over_cost=sm["over_cost_mean"], saving=dec["saving"]))
    # 3. mothballing before T-1
    for mb in (0.0, 0.3, 0.6, 0.8, 1.0):
        _, dec = rv.policies("coordinated", gaps, pr.Market(pricing="sloped"), mb)
        rows.append(dict(scan="mothball share", x=mb, saving=dec["saving"],
                         share_meeting=dec["c_2_share_meeting"]))
    return pd.DataFrame(rows)


def main() -> None:
    pd.set_option("display.width", 250)
    gaps = pr.load_gaps()
    a = c3(gaps)
    a.to_csv(RESULTS / "v3_c3_reservation.csv", index=False)
    print(a[a.design == "sloped"].drop(columns=["design"]).round(2).to_string(index=False))
    b = c4_scans(gaps)
    b.to_csv(RESULTS / "v3_c4_scans.csv", index=False)
    print(b.round(3).to_string(index=False))


if __name__ == "__main__":
    main()

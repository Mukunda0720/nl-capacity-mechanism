"""Numbers for the report review: household levers on one design, and new-load figures for 2030.

Writes results/review_levers.csv and results/review_new_load_2030.csv.
Run after src.procurement_review: python -m src.review_numbers
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from src import dashboard_model as dm
from src import dc_demand as dc
from src import volume as vol

RESULTS = dm.RESULTS
H = 8.76


def levers() -> pd.DataFrame:
    dc0 = dm.dc_twh(0)
    per = lambda meur, rule: dm.eur_household(meur, rule, dc0)
    dec = pd.read_csv(RESULTS / "procurement_saving_decomposition.csv")
    pol = pd.read_csv(RESULTS / "procurement_policies_review.csv")
    rows = []
    for design, dname, label in (("sloped", "Pay-as-clear, sloped demand (default)", "sloped"),
                                 ("clear", "Pay-as-clear, stepped supply", "stepped")):
        base = dm.policy_eval("coordinated", dm.POLICIES[0], 0.0, 0.0, dname, "No cap")["cost"]
        d = dec[(dec.case == "coordinated") & (dec.design == design)]
        b = d[(d.mothball == 0.3) & (d.t1_rule == "bid")].iloc[0]
        s = d[(d.mothball == 0.3) & (d.t1_rule == "single")].iloc[0]
        p = pol[(pol.case == "coordinated") & (pol.design == design) & (pol.mothball == 0.3) & (pol.t1_rule == "bid")]
        p = p.set_index("policy").total
        items = [
            ("Bill, buy for MVZ high (2,000 draws)", base, None),
            ("Two-stage optimum, base T-1 bidding", b.saving, "saving"),
            ("  of which segmentation", b.segmentation, "saving"),
            ("Two-stage optimum, single-price bound", s.saving, "saving"),
            ("P50 at T-4, rest at T-1", b.c_h - p["Buy P50 need at T-4, rest at T-1"], "saving"),
            ("Single T-4 auction meeting the standard", b.c_h - p["Single T-4 auction meeting the standard in every draw"], "saving"),
            ("Buy for MVZ low's data-centre path", dm.mvz_low_saving("coordinated", dname, "No cap"), "saving"),
            ("Cap existing units at 25", base - dm.policy_eval("coordinated", dm.POLICIES[0], 0.0, 0.0, dname,
                                                               "Existing units capped at 25 kEUR/MW")["cost"], "saving"),
        ]
        for name, meur, kind in items:
            rows.append(dict(design=label, lever=name, meur=meur, eur_r3=per(meur, "R3"),
                             eur_r2=per(meur, "R2 combined")))
    bid = dm.policy_eval("coordinated", dm.POLICIES[0], 0.0, 0.0, [k for k, v in dm.DESIGNS.items() if v == "bid"][0],
                         "No cap")["cost"]
    sl = dm.policy_eval("coordinated", dm.POLICIES[0], 0.0, 0.0, "Pay-as-clear, sloped demand (default)", "No cap")["cost"]
    rows.append(dict(design="sloped", lever="Pay-as-bid instead of sloped pay-as-clear (bound)", meur=sl - bid,
                     eur_r3=per(sl - bid, "R3"), eur_r2=per(sl - bid, "R2 combined")))
    return pd.DataFrame(rows)


def new_load() -> pd.DataFrame:
    """MVZ growth 2030 against the draws, and the queue share of new-site load (growth basis, ICT share 0)."""
    req = pd.read_csv(RESULTS / "dc_required_running_2030.csv")
    cmp_ = pd.read_csv(RESULTS / "dc_mvz_comparison.csv").set_index("year")
    pool = pd.read_csv(RESULTS / "dc_pool_sweep.csv").iloc[0]
    g = lambda twh: twh * 1000 / H
    hi, lo = g(cmp_.loc["2030", "mvz_high_growth"]), g(cmp_.loc["2030", "mvz_low_growth"])
    med = g(cmp_.loc["2030", "model_growth_p50"])
    get = lambda sc, met, q: float(req[(req.year == "2030") & (req.scenario == sc) & (req.metric == met)][q].iat[0])
    rows = []
    for sc, mvz in (("high", hi), ("low", lo)):
        new_site = get(sc, "avg_mw", "p50")
        for u in (0.44, 0.60, 0.80):
            rows.append(dict(scenario=sc, mvz_growth_mw=mvz, median_draw_growth_mw=med, beyond_median_mw=mvz - med,
                             existing_growth_p50_mw=float(pool.existing_growth_2030_mw_p50),
                             visible_sites_p50_mw=get("model base: time-bound headroom sites", "avg_mw", "p50"),
                             new_site_load_p50_mw=new_site, utilisation=u, new_site_contracted_mw=new_site / u,
                             queue_gw=dc.QUEUE_GW if hasattr(dc, "QUEUE_GW") else 15.0,
                             share_of_queue=new_site / u / 15000,
                             old_total_growth_contracted_mw=mvz / u, old_share_of_queue=mvz / u / 15000))
    return pd.DataFrame(rows)


def main() -> None:
    lv, nl = levers(), new_load()
    lv.to_csv(RESULTS / "review_levers.csv", index=False)
    nl.to_csv(RESULTS / "review_new_load_2030.csv", index=False)
    pd.set_option("display.width", 250)
    print(lv.round(2).to_string(index=False))
    print(nl.round(3).to_string(index=False))


if __name__ == "__main__":
    main()

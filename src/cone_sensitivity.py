"""CONE sensitivity: new-OCGT investment cost +30% and +50% over the ERAA 2025 value (536 EUR/kW). Tier: Range.

Turbine prices have risen since the ERAA 2025 inputs were set, so the published CONE may be low. For each multiplier
we report gross and net CONE, the CONE/VoLL ratio in hours (the economic reliability standard arithmetic of ACER
Decision 23/2020 in its simplest form), and the cost of the compliant baseline policy (90% of MVZ high at T-4, top-up
to MVZ high, sloped demand curve, new short-lead resources at T-1) in both volume cases and at both ends of the bid
rule. VoLL is held at ACM's 68,887 EUR/MWh, which may also have risen.

Run: python -m src.cone_sensitivity
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from src import checkpoint2_v3 as c2
from src import cisaf_v3 as cv
from src import procurement as pr
from src import procurement_review as rv

SCALES = (1.0, 1.3, 1.5)
POLICY = "MVZ high target, 90.0% at T-4, top-up to MVZ high"


def table(gaps: np.ndarray) -> pd.DataFrame:
    s_r3 = c2.household_share()
    rows = []
    for k in SCALES:
        g = pr.gross_cone(k)
        for rule, r in c2.BID_RULES.items():
            m = pr.Market(pricing="sloped", r_exist=r, capex_scale=k)
            nc = pr.net_cone(m)
            for case in pr.CASES:
                v = pr.target_volume(gaps, case, m)
                v_h = float(pr.target_volume(np.zeros(1), case, m)[0])
                out = cv.run_policy(cv.BASE_SHARE * v_h, v, v_h, m, "MVZ high")
                rows.append(dict(capex_scale=k, capex_eur_per_kw=pr.OCGT_CAPEX * k, gross_cone=g, net_cone=nc,
                                 hours_gross=g * 1e3 / pr.VOLL, hours_net=nc * 1e3 / pr.VOLL, bid_rule=rule,
                                 case=case, policy=POLICY, total=out["total"],
                                 hh_total_r3=c2.per_household(out["total"], s_r3)))
    df = pd.DataFrame(rows)
    base = df[df.capex_scale == 1.0].set_index(["bid_rule", "case"]).total
    df["change_vs_base"] = df.total - df.join(base, on=["bid_rule", "case"], rsuffix="_b").total_b
    return df


def main() -> None:
    pd.set_option("display.width", 250)
    df = table(pr.load_gaps())
    df.to_csv(pr.RESULTS / "v3_cone_sensitivity.csv", index=False)
    print(df.round(3).to_string(index=False))


if __name__ == "__main__":
    main()

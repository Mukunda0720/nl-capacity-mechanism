"""D5. Back-test of the demand model against the CBS series.

CBS data-centre electricity use, GWh (CBS news release 2026/47, 18 Nov 2026, table "by category", sum of both groups;
2025 provisional): 2017 1,653 | 2018 2,367 | 2019 2,747 | 2020 3,183 | 2021 3,730 | 2022 4,306 | 2023 4,489 |
2024 5,060 | 2025 5,663.

The full model cannot be rebuilt for an earlier year: there is no public data-centre queue, clean-up or capacity map
before 2022. So we test only the fleet-growth mechanism (src.dc_demand.existing_load): a fleet grows into its unused
contracted MW, at a rate fixed by its first observed year of growth. For each base year B we
  1. scale the unused pool with the fleet (same ratio to load as the 2025 base: U(0.5, 1.2) GW on 647 MW),
  2. set first-year growth to CBS growth from B to B+1 (the same calibration as the 2025 model),
  3. predict B+2 .. 2025 without using those years, and report the error against CBS.
This mechanism has no new sites, so before 2024 (when congestion did not yet stop new connections) it should
under-predict. That under-prediction is the size of new-site growth the mechanism leaves out.

Run: python -m src.backtest_demand
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from src import dc_demand as dc

RESULTS = dc.RESULTS
CBS_GWH = {2017: 1653, 2018: 2367, 2019: 2747, 2020: 3183, 2021: 3730, 2022: 4306, 2023: 4489, 2024: 5060, 2025: 5663}


def fleet_path(base_year: int, n: int = 10_000, seed: int = 20261203) -> pd.DataFrame:
    rng = np.random.default_rng(seed)
    p = dc.Params()
    lb = CBS_GWH[base_year] / 8.76                                # MW average
    unused = rng.uniform(*p.unused_mw, n) * lb / dc.L25_MW
    util = rng.uniform(*p.util, n)
    g1 = CBS_GWH[base_year + 1] / CBS_GWH[base_year] - 1
    contracted = lb + unused
    gap = np.maximum(contracted * util - lb, 0.0)
    step = g1 * lb
    with np.errstate(divide="ignore", invalid="ignore"):
        k = np.where(gap > step, -np.log1p(-step / np.where(gap > 0, gap, 1.0)), np.inf)
    rows = []
    for y in range(base_year + 1, 2026):
        t = y - base_year
        filled = np.where(np.isinf(k), 1.0, 1 - np.exp(-np.where(np.isinf(k), 0, k) * t))
        gwh = (lb + gap * filled) * 8.76
        rows.append(dict(base_year=base_year, year=y, used_in_fit=(t == 1), cbs_gwh=CBS_GWH[y],
                         p10=np.percentile(gwh, 10), p50=np.percentile(gwh, 50), p90=np.percentile(gwh, 90),
                         cbs_within_p10_p90=bool(np.percentile(gwh, 10) <= CBS_GWH[y] <= np.percentile(gwh, 90)),
                         error_p50_pct=float((np.percentile(gwh, 50) - CBS_GWH[y]) / CBS_GWH[y] * 100)))
    return pd.DataFrame(rows)


def main() -> None:
    df = pd.concat([fleet_path(b) for b in (2017, 2018, 2019, 2020, 2021, 2022, 2023)], ignore_index=True)
    df.to_csv(RESULTS / "v3_backtest_demand.csv", index=False)
    pd.set_option("display.width", 200)
    print(df[~df.used_in_fit].round(1).to_string(index=False))


if __name__ == "__main__":
    main()

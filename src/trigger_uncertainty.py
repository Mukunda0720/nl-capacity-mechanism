"""How far the data-centre trigger could move because TenneT simulated 360 years and not others.

Follows TenneT's own bootstrap (MVZ 2026, p. 58): redraw the 360 simulated years with replacement and take the 90% range
of the mean shortage hours. Two variants show what that method leaves out: other random outages in the same weather, and
other sets of 36 weather scenarios.

Conversion to TWh a year of flat load:
  half-width of the 90% range (h), scaled to a run at 3.95 h  /  effect of 1 GW near the norm (h per GW)  x  8.76
The effect per GW comes from TenneT's only-NL run (10.8 h to 4.0 h with 3.7 GW): 1.84 h as a straight line, 1.07 h if each
GW cuts the same share. TenneT published no simulated years for the runs with added capacity, so the 2028 high run
(4.5 h, before the October 2026 correction) is used for its spread only.

Raw MVZ extracts are not committed; without them the script skips and the saved result stays.
Run: python -m src.trigger_uncertainty
"""
from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
LOLE = ROOT / "data" / "processed" / "mvz2026_lole_by_weather.csv"
OUT = ROOT / "results" / "trigger_uncertainty.csv"
DRAWS, SEED = 20_000, 20261228
RUNS = ((2028, "High demand"), (2030, "Low demand"), (2030, "High demand"), (2035, "High demand"))
BASE = (2028, "High demand")
LOLE_AT_NEED = 3.95                                   # mean of the two added-capacity runs (4.0 and 3.9 h, MVZ table 4-4)
STRAIGHT = (10.8 - 4.0) / 3.7                         # h per GW
CURVED = np.log(10.8 / 4.0) / 3.7 * 4.0               # h per GW at the 4-hour norm


def bootstrap(a: np.ndarray, rng: np.random.Generator) -> dict[str, np.ndarray]:
    """a: weather scenarios x outage draws. Bootstrapped means under three ideas of what could have been different."""
    w, k = a.shape
    flat = a.ravel()
    same = np.zeros(DRAWS)
    for row in a:
        same += row[rng.integers(0, k, (DRAWS, k))].mean(axis=1)
    return {
        "TenneT method: all 360 years redrawn": flat[rng.integers(0, flat.size, (DRAWS, flat.size))].mean(axis=1),
        "Same weather, other outages": same / w,
        "Other weather scenarios": a.mean(axis=1)[rng.integers(0, w, (DRAWS, w))].mean(axis=1),
    }


def main() -> pd.DataFrame | None:
    if not LOLE.exists():
        print("Skipping trigger_uncertainty: data/processed/mvz2026_lole_by_weather.csv not present")
        return None
    d = pd.read_csv(LOLE)
    rng = np.random.default_rng(SEED)
    rows = []
    for year, scen in RUNS:
        a = d[(d.year == year) & (d.scenario == scen)].pivot(index="weather", columns="sample", values="ens_hours").to_numpy(float)
        for method, means in bootstrap(a, rng).items():
            lo, hi = np.percentile(means, [5, 95])
            half = (hi - lo) / 2 * LOLE_AT_NEED / a.mean()
            base = (year, scen) == BASE
            rows.append(dict(
                year=year, scenario=scen, method=method, mean_h=a.mean(), p5_h=lo, p95_h=hi,
                half_width_at_need_h=half if base else np.nan,
                twh_straight=half / STRAIGHT * 8.76 if base else np.nan,
                twh_curved=half / CURVED * 8.76 if base else np.nan,
            ))
    out = pd.DataFrame(rows).round(3)
    out.to_csv(OUT, index=False)
    print(out.to_string(index=False))
    return out


if __name__ == "__main__":
    main()

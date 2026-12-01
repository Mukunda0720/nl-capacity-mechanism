"""Precompute the small tables the dashboard needs, so the app runs without the raw weather data.

Allocation is linear in the data-centre volume (flat load). So for each rule we store the weighted sum of each
group's load at zero data-centre demand, plus the weighted sum of 1 TWh of flat load. Archetypes are stored as
weighted kWh. Sums run over all 36 weather years.

Run: python -m src.dashboard_data   (after src.allocation)
"""
from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd

from dataclasses import replace

from src import allocation as al
from src import dc_demand as dcm

RESULTS = Path(__file__).resolve().parents[1] / "results"


def build() -> tuple[pd.DataFrame, pd.DataFrame]:
    g = al.groups(0.0)
    flat_1twh = np.full((al.NW, al.H), 1e6 / al.H)
    arch = al.archetypes()
    weights = dict(al.rule_weights())
    win = al.windows() - 1
    for name, wt in al.R3_WEIGHTS.items():
        weights[f"windows {name}"] = np.broadcast_to(np.asarray(wt, float)[win][None, :], (al.NW, al.H))
    gw, aw = [], []
    for rule, w in weights.items():
        for grp in ("households", "other small users", "industry"):
            gw.append(dict(rule=rule, item=grp, weighted_mwh=float((w * g[grp]).sum())))
        gw.append(dict(rule=rule, item="data centres per TWh", weighted_mwh=float((w * flat_1twh).sum())))
        aw += [dict(rule=rule, archetype=a, weighted_kwh=float((w * x).sum())) for a, x in arch.items()]
    return pd.DataFrame(gw), pd.DataFrame(aw)


FAN_VIEWS = {"visible": {}, "queue 4-6 yr": dict(outside_connects=True, lead_mid=5.0, lead_spread=1.0)}


def build_fan() -> tuple[pd.DataFrame, pd.DataFrame]:
    """Demand fan per view (TWh, 10,000 draws) and MVZ paths re-based to CBS 2025 (growth basis)."""
    rows = []
    for view, over in FAN_VIEWS.items():
        twh = dcm.simulate(replace(dcm.Params(), **over))["twh"]
        q = np.percentile(twh, [10, 25, 50, 75, 90], axis=0)
        for i, y in enumerate(dcm.YEARS):
            rows.append(dict(view=view, year=int(y), **{f"p{k}": q[j, i] for j, k in enumerate((10, 25, 50, 75, 90))}))
    mvz = dcm.mvz_dc()
    paths = [dict(scenario=sc, year=2025, twh=dcm.CBS_2025_TWH) for sc in ("low", "high")]
    paths += [dict(scenario=sc, year=int(y), twh=dcm.CBS_2025_TWH + float(mvz.loc[y, sc]) - dcm.MVZ_REF_2025)
              for sc in ("low", "high") for y in (2028, 2030, 2033, 2035)]
    paths += [dict(scenario="CBS actual", year=2024, twh=dcm.CBS_2024_TWH),
              dict(scenario="CBS actual", year=2025, twh=dcm.CBS_2025_TWH)]
    return pd.DataFrame(rows), pd.DataFrame(paths)


def main() -> None:
    fan, paths = build_fan()
    fan.to_csv(RESULTS / "dash_dc_fan.csv", index=False)
    paths.to_csv(RESULTS / "dash_mvz_paths.csv", index=False)
    print(fan[fan.year.isin([2030, 2035])].round(2).to_string(index=False))
    print(paths.round(2).to_string(index=False))
    gw, aw = build()
    gw.to_csv(RESULTS / "dash_alloc_groups.csv", index=False)
    aw.to_csv(RESULTS / "dash_alloc_archetypes.csv", index=False)
    print(gw.head(8).to_string(index=False))


if __name__ == "__main__":
    main()

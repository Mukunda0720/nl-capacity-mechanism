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
from src import dashboard_model as dm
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


def build_policy_grid() -> pd.DataFrame:
    """Every dashboard control combination for the policy costs, so the app only looks rows up."""
    rows = []
    for case in dm.CASES.values():
        for design in dm.DESIGNS:
            for cap in dm.CAPS:
                for ict in (0.0, 0.25):
                    for pol in dm.POLICIES:
                        for extra in range(0, 1001, 50):
                            r = dm.policy_eval(case, pol, float(extra), ict, design, cap)
                            rows.append(dict(case=case, design=design, cap=cap, ict=ict, policy=pol, extra_mw=extra, **r))
    return pd.DataFrame(rows)


def build_width_sweep() -> pd.DataFrame:
    """Saving from the MVZ low data-centre path against the sloped curve's width, plus vertical demand."""
    rows = []
    for case in dm.CASES.values():
        for cap in dm.CAPS:
            for w in dm.WIDTHS:
                rows.append(dict(case=case, cap=cap, curve=f"Sloped, {w:g} GW either side", width_gw=w,
                                 saving_meur=dm.mvz_low_saving(case, list(dm.DESIGNS)[0], cap, w)))
            rows.append(dict(case=case, cap=cap, curve="Vertical (stepped supply)", width_gw=0.0,
                             saving_meur=dm.mvz_low_saving(case, "Pay-as-clear, stepped supply", cap)))
    return pd.DataFrame(rows)


def main() -> None:
    build_policy_grid().to_csv(RESULTS / "dash_policy_grid.csv.gz", index=False)
    build_width_sweep().to_csv(RESULTS / "dash_width_sweep.csv", index=False)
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

"""Sensitivity: size of the existing fleet's contracted but unused pool.

Base: U(0.5, 1.2) GW per draw (WORKING). Sweep: 2.1 GW (TenneT congestieonderzoek Noord-Holland afname 2025:
2,100 MW contracted but not yet in service at TenneT in Noord-Holland alone, mostly data centres) and 3.0 GW
(WORKING national figure). Everything else, including the existing-fleet ramp calibration (CBS +12% in 2025),
stays at the base.

For each pool size it reports 2030 growth, whether MVZ low and high are reachable without new connections,
threshold X and the coordinated result. It also finds how fast the existing fleet would have to fill its pool
(year-one growth, CBS trend = 12%) for the P50 to reach each MVZ path with visible routes only.

Run: python -m src.pool_sweep
"""
from __future__ import annotations

from dataclasses import replace

import numpy as np
import pandas as pd

from src import dc_demand as dc
from src import volume as vol

RESULTS = dc.RESULTS
POOLS = [("Base, 0.5 to 1.2 GW", (500.0, 1200.0)),
         ("2.1 GW (TenneT Noord-Holland study)", (2100.0, 2100.0)),
         ("3.0 GW (national, working)", (3000.0, 3000.0))]
H = dc.H_PER_YR


def _mvz_growth_mw(year, scen: str) -> float:
    twh = (vol.MVZ_HIGH_TWH if scen == "high" else vol.MVZ_LOW_TWH)[year]
    return (twh - vol.MVZ_REF_2025) * 1e6 / H


def _row(label: str, sim: dict) -> dict:
    c = {k: dc._cols(sim[k]) for k in ("twh", "existing_mw", "new_mw")}
    g = (c["twh"][2030] - dc.CBS_2025_TWH) * 1e6 / H                    # total growth, average MW
    ex = c["existing_mw"][2030] - dc.L25_MW                              # existing-fleet growth only
    r = dict(pool=label,
             growth_2030_twh_p10=np.percentile(g, 10) * H / 1e6, growth_2030_twh_p50=np.percentile(g, 50) * H / 1e6,
             growth_2030_twh_p90=np.percentile(g, 90) * H / 1e6,
             growth_2030_mw_p10=np.percentile(g, 10), growth_2030_mw_p50=np.percentile(g, 50),
             growth_2030_mw_p90=np.percentile(g, 90),
             existing_growth_2030_mw_p10=np.percentile(ex, 10), existing_growth_2030_mw_p50=np.percentile(ex, 50),
             existing_growth_2030_mw_p90=np.percentile(ex, 90),
             visible_new_2030_mw_p50=np.percentile(c["new_mw"][2030], 50))
    for s in ("low", "high"):
        m = _mvz_growth_mw(2030, s)
        r[f"mvz_{s}_growth_mw"] = m
        r[f"share_draws_reach_mvz_{s}_pool_only"] = float((ex >= m).mean())
        r[f"share_draws_reach_mvz_{s}_visible"] = float((g >= m).mean())
        r[f"new_load_needed_mvz_{s}_mw_p50"] = float(np.percentile(m - ex, 50))
        r[f"new_load_needed_beyond_visible_mvz_{s}_mw_p50"] = float(np.percentile(m - g, 50))
    for y, key in ((2030, "2030"), ("DY2029-30", "dy")):
        for ict in (0.0, 0.25):
            x = vol.threshold_mw(c["twh"][y], y, ict)
            t = f"{key}_ict{int(ict * 100)}"
            r.update({f"x_{t}_p10": np.percentile(x, 10), f"x_{t}_p50": np.percentile(x, 50),
                      f"x_{t}_p90": np.percentile(x, 90)})
        gap = vol.gap_gw(c["twh"][y], y)
        coord, only = vol.need_coordinated(gap), vol.need_only_nl(gap, y)
        r.update({f"coord_need_{key}_gw_p50": np.percentile(coord, 50), f"coord_need_{key}_gw_mean": coord.mean(),
                  f"share_draws_coord_zero_{key}": float((coord <= 0).mean()),
                  f"only_nl_need_{key}_gw_p50": np.percentile(only, 50)})
    return r


def fill_speed_needed(pool: tuple[float, float], target_mw: float, n: int = 4000) -> float | None:
    """Year-one existing-fleet growth (share of 2025 load) at which P50 total 2030 growth meets `target_mw`."""
    def p50(g1: float) -> float:
        sim = dc.simulate(replace(dc.Params(), unused_mw=pool, first_year_growth=g1, n_draws=n))
        return float(np.percentile((dc._cols(sim["twh"])[2030] - dc.CBS_2025_TWH) * 1e6 / H, 50))
    lo, hi = dc.CBS_GROWTH_2025, 3.0
    if p50(lo) >= target_mw:
        return lo
    if p50(hi) < target_mw:
        return None
    for _ in range(12):
        mid = (lo + hi) / 2
        lo, hi = (mid, hi) if p50(mid) < target_mw else (lo, mid)
    return hi


def main() -> pd.DataFrame:
    rows = []
    for label, pool in POOLS:
        sim = dc.simulate(replace(dc.Params(), unused_mw=pool))
        r = _row(label, sim)
        for s in ("low", "high"):
            r[f"year_one_growth_needed_mvz_{s}"] = fill_speed_needed(pool, r[f"mvz_{s}_growth_mw"])
        rows.append(r)
        print(label, "done")
    out = pd.DataFrame(rows)
    out.to_csv(RESULTS / "dc_pool_sweep.csv", index=False)
    return out


if __name__ == "__main__":
    pd.set_option("display.width", 200)
    print(main().T.to_string())

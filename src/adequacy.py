"""Single-node Monte Carlo adequacy model for the Netherlands (Phase 3).

Scope: one node, hourly, 36 ERAA 2025 weather years x 10 outage draws = 360 simulated years per case, the same
count as the MVZ 2026. It is not a substitute for TenneT's PLEXOS model. Its job is to measure how the capacity
need changes when only the data-centre demand changes.

Attribution rule: every input comes from the MVZ 2026 dataset (demand by sector, installed capacity, batteries,
demand response). Only the data-centre demand is replaced. Anything else that changes the capacity need is held
fixed, so a change in need comes from data centres alone.

Per hour and simulated year:
    residual = demand (non-DC, ERAA shape scaled to MVZ) + data-centre load (flat)
               - solar - wind (PECD capacity factors x MVZ capacity)
               - available thermal (two-state Markov units)
               - imports (one calibrated availability per assessment year, shared by both scenarios)
               - added firm capacity (the volume being sized)
Storage (MVZ batteries, and MVZ DSR shifting as 4-hour storage) charges from surplus and discharges in deficit.
DSR shedding covers what is left. Unserved energy is what remains.

Run: python -m src.adequacy
"""
from __future__ import annotations

import json
from dataclasses import dataclass, field
from functools import lru_cache
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "raw" / "eraa2025"
PROCESSED = ROOT / "data" / "processed"
CACHE = ROOT / "data" / "interim"
RESULTS = ROOT / "results"
YEARS = (2028, 2030, 2033, 2035)
N_WS, N_OUT, H = 36, 10, 8760
SEED = 20261201
LOLE_STANDARD = 4.0
ENS_EPS_MW = 1e-3

# Thermal units: size (MW, working), forced outage rate, mean time to repair (h)
# FOR: ERAA 2025 NL (gas 5.9-6.2%, coal 8%, nuclear 3%); waste/biomass: Elia CHP/waste/biomass 6.4%.
# MTTR: Elia CRM assumptions workbook DY2029 sheet 1.5 (CCGT 110 h, CHP/waste/biomass 111 h, nuclear 199 h).
UNITS = {
    "Gas": dict(size=300.0, forc=0.06, mttr=110.0),
    "Coal": dict(size=600.0, forc=0.08, mttr=130.0),
    "Nuclear": dict(size=485.0, forc=0.03, mttr=199.0),
    "Waste": dict(size=50.0, forc=0.064, mttr=111.0),
    "Other RES": dict(size=50.0, forc=0.064, mttr=111.0),
}
BATTERY_EFF = 0.85         # round-trip, Elia CRM workbook sheet 10.2 (Entras 2023)
DSR_SHIFT_HOURS = 4.0      # WORKING: MVZ gives DSR shifting in GW only
PV_MIX = {"PV_residential_rooftop": 1 / 3, "PV_industrial_rooftop": 1 / 3, "PV_utility_tracking": 1 / 3}  # WORKING


# ------------------------------------------------------------------ inputs
def _ws(df: pd.DataFrame) -> np.ndarray:
    return df[[f"WS{i:02d}" for i in range(1, N_WS + 1)]].to_numpy(np.float32).T   # (36, 8760)


@lru_cache(maxsize=None)
def weather(year: int) -> dict[str, np.ndarray]:
    """ERAA 2025 demand shape and PECD capacity factors for NL, 36 weather years x 8760 h (cached as npz)."""
    CACHE.mkdir(parents=True, exist_ok=True)
    f = CACHE / f"weather_nl_{year}.npz"
    if f.exists():
        return dict(np.load(f))
    dem = _ws(pd.read_csv(RAW / "demand_nl" / f"NL00_Demand_total_{year}_National Trends.csv"))
    rd = lambda t: _ws(pd.read_csv(RAW / "pecd_nl" / f"NL00_CapacityFactors_{t}_{year}.csv", skiprows=10))
    pv = sum(w * rd(t) for t, w in PV_MIX.items())
    out = dict(demand=dem, pv=pv.astype(np.float32), off=rd("Wind_Offshore"), on=rd("Wind_Onshore"))
    np.savez_compressed(f, **out)
    return out


@dataclass
class System:
    """MVZ 2026 system for one assessment year and demand scenario (MW, MWh)."""
    year: int
    scenario: str
    nondc_twh: float
    dc_twh: float
    thermal_gw: dict[str, float]
    solar_gw: float
    off_gw: float
    on_gw: float
    batt_gw: float
    batt_gwh: float
    shed_gw: float
    shift_gw: float
    extra: dict = field(default_factory=dict)


def mvz_system(year: int, scenario: str) -> System:
    cap = pd.read_csv(PROCESSED / "mvz2026_capacity.csv")
    cap = cap[(cap.year == year)]
    g = lambda kind: cap[cap.kind == kind].groupby("technology").gw.sum()
    conv, ren = g("conventional"), g("renewable")
    dem = pd.read_csv(PROCESSED / "mvz2026_demand_by_sector.csv")
    dem = dem[(dem.year == year) & (dem.scenario == scenario)].set_index("sector").twh
    return System(year=year, scenario=scenario, nondc_twh=float(dem.drop("Datacenters").sum()),
                  dc_twh=float(dem["Datacenters"]), thermal_gw=conv.to_dict(),
                  solar_gw=float(ren["Solar PV"]), off_gw=float(ren["Wind offshore"]), on_gw=float(ren["Wind onshore"]),
                  batt_gw=float(g("battery_gw").sum()), batt_gwh=float(g("battery_gwh").sum()),
                  shed_gw=float(g("dsr_shed").sum()), shift_gw=float(g("dsr_shift").sum()))


# ------------------------------------------------------------------ thermal outages
def _markov_units(n_units: int, size: float, forc: float, mttr: float, rng: np.random.Generator) -> np.ndarray:
    """Available MW per simulated year x hour for `n_units` identical two-state units. (360, 8760) float32."""
    if n_units == 0:
        return np.zeros((N_WS * N_OUT, H), np.float32)
    mu = 1.0 / mttr
    lam = forc * mu / (1.0 - forc)
    up = rng.random((N_WS * N_OUT, n_units)) > forc               # stationary start
    out = np.empty((N_WS * N_OUT, H), np.float32)
    for t in range(H):
        r = rng.random(up.shape)
        up = np.where(up, r > lam, r < mu)
        out[:, t] = up.sum(axis=1) * size
    return out


@lru_cache(maxsize=None)
def thermal(year: int, gas_unit_mw: float = 300.0) -> np.ndarray:
    """Available thermal MW, (360, 8760). Same seed per year, so both scenarios see the same outages."""
    sysm = mvz_system(year, "high")
    rng = np.random.default_rng(SEED + year)
    tot = np.zeros((N_WS * N_OUT, H), np.float32)
    for tech, gw in sysm.thermal_gw.items():
        u = dict(UNITS[tech])
        if tech == "Gas":
            u["size"] = gas_unit_mw
        n = int(round(gw * 1000 / u["size"]))
        tot += _markov_units(n, gw * 1000 / n if n else 0.0, u["forc"], u["mttr"], rng)
    return tot


def ocgt_availability(year: int, n_units: int = 50) -> np.ndarray:
    """Share of new OCGT capacity available per simulated year x hour (FOR 6%, MTTR 221 h, Elia OCGT)."""
    rng = np.random.default_rng(SEED + 7 * year)
    return _markov_units(n_units, 1.0 / n_units, 0.06, 221.0, rng)


# ------------------------------------------------------------------ dispatch
def residual(s: System, import_mw: float, dc_mw: float | None = None, add_firm_mw: float = 0.0,
             gas_unit_mw: float = 300.0, add_var: np.ndarray | None = None) -> np.ndarray:
    """Demand minus supply before storage and DSR, MW, (360, 8760). Rows: weather w, outage draw k -> w*10+k."""
    w = weather(s.year)
    scale = s.nondc_twh * 1e6 / w["demand"].sum(axis=1).mean()
    dc = s.dc_twh * 1e6 / H if dc_mw is None else dc_mw
    net_w = w["demand"] * scale + dc - 1000 * (s.solar_gw * w["pv"] + s.off_gw * w["off"] + s.on_gw * w["on"])
    r = np.repeat(net_w, N_OUT, axis=0) - thermal(s.year, gas_unit_mw) - import_mw - add_firm_mw
    if add_var is not None:
        r -= add_var
    return r


def dispatch(r: np.ndarray, s: System, extra_batt_mw: float = 0.0) -> np.ndarray:
    """Storage and DSR. Returns unserved energy, MW per simulated year x hour."""
    stores = [(s.batt_gw * 1000 + extra_batt_mw, s.batt_gwh * 1000 + 4 * extra_batt_mw, BATTERY_EFF),
              (s.shift_gw * 1000, s.shift_gw * 1000 * DSR_SHIFT_HOURS, 1.0)]
    n = r.shape[0]
    soc = [np.full(n, e, np.float64) for _, e, _ in stores]          # start full (1 January, winter)
    ens = np.empty_like(r)
    shed = s.shed_gw * 1000
    for t in range(r.shape[1]):
        x = r[:, t].astype(np.float64)
        for i, (p, e, eff) in enumerate(stores):
            if p <= 0:
                continue
            d = np.clip(x, 0, None)
            out = np.minimum(np.minimum(p, d), soc[i])
            c = np.minimum(np.minimum(p, np.clip(-x, 0, None)), (e - soc[i]) / eff)
            soc[i] += c * eff - out
            x = x - out + c
        ens[:, t] = np.clip(x - shed, 0, None)
    return ens


def metrics(ens: np.ndarray) -> dict[str, float]:
    """LOLE (h/yr), EENS (GWh/yr) and their Monte Carlo standard errors over the 360 simulated years."""
    hours = (ens > ENS_EPS_MW).sum(axis=1)
    energy = ens.sum(axis=1) / 1000
    n = len(hours)
    return dict(lole=hours.mean(), lole_se=hours.std(ddof=1) / np.sqrt(n), eens=energy.mean(),
                eens_se=energy.std(ddof=1) / np.sqrt(n), n_years=n)


def run(s: System, import_mw: float, **kw) -> dict[str, float]:
    extra = kw.pop("extra_batt_mw", 0.0)
    return metrics(dispatch(residual(s, import_mw, **kw), s, extra))


# ------------------------------------------------------------------ calibration
def mvz_targets() -> pd.DataFrame:
    """MVZ 2026 LOLE/EENS (corrigendum v1.1, which repeats the unchanged 2030) and TenneT's own MC error."""
    t = pd.read_csv(PROCESSED / "mvz2026_lole_eens.csv")
    t = t[t.version == "corrigendum_v1.1"][["year", "scenario", "lole_h", "eens_gwh"]]
    w = pd.read_csv(PROCESSED / "mvz2026_lole_by_weather.csv")
    w["scenario"] = w.scenario.str.lower().str.replace(" demand", "")
    se = w.groupby(["year", "scenario"]).ens_hours.agg(lambda x: x.std(ddof=1) / np.sqrt(len(x))).rename("tennet_se")
    return t.merge(se.reset_index(), on=["year", "scenario"], how="left")


def calibrate_year(year: int, grid=np.arange(0, 14001, 250)) -> tuple[float, pd.DataFrame]:
    """One import availability per year, shared by both scenarios, minimising LOLE error in TenneT SE units."""
    tg = mvz_targets().set_index(["year", "scenario"])
    systems = {sc: mvz_system(year, sc) for sc in ("high", "low")}
    rows = []

    def score(i):
        out = {sc: run(systems[sc], i) for sc in systems}
        z = sum(((out[sc]["lole"] - tg.loc[(year, sc), "lole_h"]) / tg.loc[(year, sc), "tennet_se"]) ** 2 for sc in out)
        rows.append(dict(import_mw=i, z2=z, **{f"lole_{sc}": out[sc]["lole"] for sc in out},
                         **{f"eens_{sc}": out[sc]["eens"] for sc in out}))
        return z

    coarse = [score(i) for i in grid]
    best = float(grid[int(np.argmin(coarse))])
    fine = np.arange(max(best - 250, 0), best + 251, 50)
    zs = [score(i) for i in fine]
    best = float(fine[int(np.argmin(zs))])
    return best, pd.DataFrame(rows).sort_values("import_mw")


def required_firm(s: System, import_mw: float, dc_mw: float | None = None, target: float = LOLE_STANDARD,
                  lo: float = -8000.0, hi: float = 20000.0, tol: float = 10.0, **kw) -> float:
    """Perfectly firm MW to add so LOLE <= target (bisection; LOLE falls monotonically with added capacity)."""
    r0 = residual(s, import_mw, dc_mw=dc_mw, **kw)
    f = lambda x: metrics(dispatch(r0 - x, s))["lole"]
    while hi - lo > tol:
        mid = (lo + hi) / 2
        lo, hi = (mid, hi) if f(mid) > target else (lo, mid)
    return hi


def required_ocgt(s: System, import_mw: float, dc_mw: float, lo=-8000.0, hi=25000.0, tol=10.0) -> float:
    """New OCGT nameplate MW (two-state outages) to reach LOLE 4 h."""
    r0 = residual(s, import_mw, dc_mw=dc_mw)
    a = ocgt_availability(s.year)
    f = lambda x: metrics(dispatch(r0 - x * a if x >= 0 else r0 - x, s))["lole"]
    while hi - lo > tol:
        mid = (lo + hi) / 2
        lo, hi = (mid, hi) if f(mid) > LOLE_STANDARD else (lo, mid)
    return hi


def required_battery4h(s: System, import_mw: float, dc_mw: float, lo=0.0, hi=40000.0, tol=20.0) -> float:
    """New 4-hour battery MW (on top of MVZ batteries) to reach LOLE 4 h; nan if 0 MW already meets it."""
    r0 = residual(s, import_mw, dc_mw=dc_mw)
    f = lambda x: metrics(dispatch(r0, s, extra_batt_mw=x))["lole"]
    if f(lo) <= LOLE_STANDARD:
        return float("nan")
    while hi - lo > tol:
        mid = (lo + hi) / 2
        lo, hi = (mid, hi) if f(mid) > LOLE_STANDARD else (lo, mid)
    return hi


# ------------------------------------------------------------------ Phase 3 checkpoint: calibration diagnostics
def response_curve(year: int, import_mw: float, added=(-1500, -1000, -500, 0, 250, 500, 1000, 2000, 3700)) -> pd.DataFrame:
    s = mvz_system(year, "high")
    return pd.DataFrame([dict(year=year, added_firm_mw=f, **run(s, import_mw, add_firm_mw=f)) for f in added])


def main() -> None:
    RESULTS.mkdir(exist_ok=True)
    tg = mvz_targets().set_index(["year", "scenario"])
    rows, curves = [], []
    for y in YEARS:
        best, tab = calibrate_year(y)
        tab.assign(year=y).to_csv(RESULTS / f"adequacy_calibration_scan_{y}.csv", index=False)
        for sc in ("high", "low"):
            m = run(mvz_system(y, sc), best)
            t = tg.loc[(y, sc)]
            rows.append(dict(year=y, scenario=sc, import_mw=best, lole_model=m["lole"], lole_se=m["lole_se"],
                             lole_mvz=t.lole_h, lole_err=m["lole"] - t.lole_h, lole_err_in_tennet_se=(m["lole"] - t.lole_h) / t.tennet_se,
                             eens_model=m["eens"], eens_mvz=t.eens_gwh, eens_err=m["eens"] - t.eens_gwh,
                             n_years=m["n_years"], n_weather=N_WS, n_outage_draws=N_OUT))
        if y in (2030, 2035):
            curves.append(response_curve(y, best))
    cal = pd.DataFrame(rows)
    cal.to_csv(RESULTS / "adequacy_calibration.csv", index=False)
    pd.concat(curves).to_csv(RESULTS / "adequacy_response_curve.csv", index=False)
    print(cal.round(2).to_string(index=False))
    print(pd.concat(curves).round(2).to_string(index=False))


if __name__ == "__main__":
    main()

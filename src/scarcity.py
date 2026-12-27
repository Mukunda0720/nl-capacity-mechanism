"""Which hours count as scarce, for the allocation rules (2030 system, 36 ERAA weather years).

R1: the top-N residual-load hours per weather year. Two versions:
    - NL only: Dutch demand minus Dutch wind and solar (MVZ 2026 capacities).
    - Combined: the same summed over NL and its neighbours BE, DE, GB, DK (ERAA 2025 demand and PECD, ERAA 2025
      final capacities). The MVZ shares curtailment across Europe, and Dutch shortages coincide with German ones in
      98% of hours, Danish 94%, Belgian 71% (MVZ 2026 section 4.1.4). So the combined version may be closer to the
      hours in which the Netherlands is actually short.
R2: loss-of-load probability per hour from the single-node model. Used only for the timing shape of scarcity, never
    for LOLE levels: the single node overstates Dutch sensitivity to the margin about sevenfold (Phase 3).

Run: python -m src.scarcity
"""
from __future__ import annotations

from functools import lru_cache
from pathlib import Path

import numpy as np
import pandas as pd

from src import adequacy as ad

ROOT = Path(__file__).resolve().parents[1]
NB = ROOT / "data" / "raw" / "eraa2025" / "nb"
DASH = ROOT / "data" / "raw" / "eraa2025" / "dash" / "GenerationCapacities.csv"
RESULTS = ROOT / "results"
YEAR = 2030
NEIGHBOURS = ("BE00", "DE00", "UK00", "DKW1", "DKE1")
TOP_N = 100                 # WORKING: scarce hours per weather year for R1; swept 50 / 250
IMPORT_2030 = 3050.0        # single-node calibrated import for 2030 (Phase 3), used for timing only
PV_TECH = {"PV_residential_rooftop": "Solar PV rooftop residential", "PV_industrial_rooftop": "Solar PV rooftop industrial",
           "PV_utility_fixed": "Solar PV utility non-tracking", "PV_utility_tracking": "Solar PV utility tracking"}


def _ws(path: Path, skip: int = 0) -> np.ndarray:
    d = pd.read_csv(path, skiprows=skip)
    return d[[f"WS{i:02d}" for i in range(1, ad.N_WS + 1)]].to_numpy(np.float32).T


@lru_cache(maxsize=None)
def neighbour_residual(zone: str) -> np.ndarray:
    """Demand minus wind and solar for one neighbour zone, MW (36, 8760)."""
    cap = pd.read_csv(DASH)
    cap = cap[(cap.data_version == "ERAA 2025 final") & (cap["Target year"] == YEAR) & (cap.Market_Node == zone)]
    cap = cap.groupby("Technology").Value.sum()
    res = _ws(NB / f"{zone}_Demand_total_{YEAR}_National Trends.csv")
    for f in NB.glob(f"{zone}_CapacityFactors_*_{YEAR}.csv"):
        tech = f.stem.replace(f"{zone}_CapacityFactors_", "").replace(f"_{YEAR}", "")
        name = {"Wind_Onshore": "Wind onshore", "Wind_Offshore": "Wind offshore fixed"}.get(tech, PV_TECH.get(tech))
        if name in cap:
            res = res - cap[name] * _ws(f, skip=10)
    return res


def nl_residual(dc_mw: float | None = None, scenario: str = "high") -> np.ndarray:
    s = ad.mvz_system(YEAR, scenario)
    w = ad.weather(YEAR)
    scale = s.nondc_twh * 1e6 / w["demand"].sum(axis=1).mean()
    dc = s.dc_twh * 1e6 / ad.H if dc_mw is None else dc_mw
    return w["demand"] * scale + dc - 1000 * (s.solar_gw * w["pv"] + s.off_gw * w["off"] + s.on_gw * w["on"])


def top_n_mask(res: np.ndarray, n: int = TOP_N) -> np.ndarray:
    """True in the n highest hours of each weather year."""
    idx = np.argsort(-res, axis=1)[:, :n]
    m = np.zeros(res.shape, bool)
    np.put_along_axis(m, idx, True, axis=1)
    return m


def lolp_shape(dc_mw: float | None = None) -> np.ndarray:
    """Loss-of-load probability per weather year x hour from the single node (share of the 10 outage draws short)."""
    s = ad.mvz_system(YEAR, "high")
    ens = ad.dispatch(ad.residual(s, IMPORT_2030, dc_mw=dc_mw), s)
    return (ens > ad.ENS_EPS_MW).reshape(ad.N_WS, ad.N_OUT, ad.H).mean(axis=1)


TARGET_LOLE_COMB = 10.8   # SOURCED: MVZ 2030 high NL LOLE. Dutch shortage hours coincide with German ones 98% of the time
THERMAL_UNIT_MW = 400.0   # WORKING: unit size for the outage spread of the combined thermal fleet
THERMAL_FOR = 0.06        # ERAA 2025 NL gas forced outage rate, applied to the combined fleet


def combined_sigma() -> float:
    """Standard deviation of available thermal capacity in NL+BE+DE+GB+DK (ERAA 2025 final, 2030), MW.
    Independent two-state units: sigma = size x sqrt(n p (1 - p))."""
    cap = pd.read_csv(DASH)
    cap = cap[(cap.data_version == "ERAA 2025 final") & (cap["Target year"] == YEAR) &
              cap.Market_Node.isin(("NL00",) + NEIGHBOURS) & (cap.Technology_Simplified == "Thermal")]
    n = cap.Value.sum() / THERMAL_UNIT_MW
    return THERMAL_UNIT_MW * float(np.sqrt(n * THERMAL_FOR * (1 - THERMAL_FOR)))


def combined_lolp(comb: np.ndarray, target: float = TARGET_LOLE_COMB, sigma: float | None = None) -> np.ndarray:
    """LOLP-style weight on the combined residual: P(residual + outage shock > K), shock ~ N(0, sigma).
    K is set so that the expected number of scarce hours per weather year equals target. Shape only."""
    from scipy.special import ndtr
    sg = combined_sigma() if sigma is None else sigma
    lo, hi = float(comb.min()), float(comb.max()) + 10 * sg
    for _ in range(80):
        k = 0.5 * (lo + hi)
        lole = ndtr((comb - k) / sg).sum() / comb.shape[0]
        lo, hi = (k, hi) if lole > target else (lo, k)
    return ndtr((comb - 0.5 * (lo + hi)) / sg)


def calendar() -> pd.DataFrame:
    """ERAA calendar of the hourly rows (2018 dates in the demand files)."""
    d = pd.read_csv(ad.RAW / "demand_nl" / f"NL00_Demand_total_{YEAR}_National Trends.csv", usecols=["Date"])
    t = pd.to_datetime(d.Date)
    return pd.DataFrame(dict(month=t.dt.month, hour=t.dt.hour, weekday=t.dt.weekday))


def compare(masks: dict[str, np.ndarray], lolp: np.ndarray) -> pd.DataFrame:
    cal = calendar()
    rows = []
    for name, m in masks.items():
        months = np.tile(cal.month.to_numpy(), (ad.N_WS, 1))[m]
        hours = np.tile(cal.hour.to_numpy(), (ad.N_WS, 1))[m]
        rows.append(dict(rule=name, hours_per_year=m.sum() / ad.N_WS,
                         share_oct_mar=np.isin(months, [10, 11, 12, 1, 2, 3]).mean(),
                         share_17_22h=((hours >= 17) & (hours < 22)).mean(),
                         share_7_10h=((hours >= 7) & (hours < 10)).mean(),
                         lolp_mass_captured=float((lolp * m).sum() / lolp.sum())))
    a, b = masks["R1 NL only"], masks["R1 combined"]
    rows.append(dict(rule="overlap R1 NL only vs combined", hours_per_year=(a & b).sum() / ad.N_WS,
                     share_oct_mar=np.nan, share_17_22h=np.nan, share_7_10h=np.nan,
                     lolp_mass_captured=(a & b).sum() / a.sum()))
    return pd.DataFrame(rows)


def build(n: int = TOP_N) -> dict[str, np.ndarray]:
    nl = nl_residual()
    comb = nl + sum(neighbour_residual(z) for z in NEIGHBOURS)
    lolp = lolp_shape()
    return {"R1 NL only": top_n_mask(nl, n), "R1 combined": top_n_mask(comb, n), "R2 lolp": lolp,
            "R2 combined": combined_lolp(comb)}


def main() -> None:
    RESULTS.mkdir(exist_ok=True)
    out = []
    for n in (50, TOP_N, 250):
        b = build(n)
        c = compare({k: v for k, v in b.items() if k.startswith("R1")}, b["R2 lolp"]).assign(top_n=n)
        c["comb_lolp_mass_captured"] = [float((b["R2 combined"] * b[k]).sum() / b["R2 combined"].sum())
                                        if k in b else np.nan for k in c.rule]
        out.append(c)
        if n == TOP_N:
            np.savez_compressed(ad.CACHE / "scarcity_2030.npz", r1_nl=b["R1 NL only"], r1_comb=b["R1 combined"],
                                r2=b["R2 lolp"].astype(np.float32))
    res = pd.concat(out)
    res.to_csv(RESULTS / "scarcity_hours_comparison.csv", index=False)
    print(res.round(3).to_string(index=False))


if __name__ == "__main__":
    main()

"""Pure functions behind the dashboard. They read only files in results/ and data/processed/.

Every volume policy shown meets the 4-hour standard: TenneT buys the policy volume at T-4 and, in draws where the
real need is higher, tops up to the need. The cost of a policy in a draw is the cost of max(policy volume, need).
The share of draws where the top-up would need new build (not possible at T-1) is reported as a warning.
"""
from __future__ import annotations

from functools import lru_cache
from pathlib import Path

import numpy as np
import pandas as pd

from src import procurement as pr
from src import volume as vol

ROOT = Path(__file__).resolve().parents[1]
RESULTS = ROOT / "results"
DY = "DY2029-30"
HOUSEHOLDS = 8_474_674
VAT = 0.21
N_DRAWS = 2000          # subsample of the 10,000 draws for speed in the app (draws are in random order)

DESIGNS = {"Pay-as-clear, sloped demand (default)": "sloped", "Pay-as-clear, stepped supply": "clear",
           "Pay-as-bid (truthful bids, lower bound)": "bid"}
CAPS = {"No cap": None, "Existing units capped at 25 kEUR/MW": 25.0, "Existing units capped at 30 kEUR/MW": 30.0}
POLICIES = ("Buy for MVZ high", "MVZ high system, MVZ low data-centre path")
CASES = {"Coordinated (TenneT's 400 MW run)": "coordinated", "Only NL (upper bound)": "only NL"}
RULES = {"R3 tariff windows, large users on R2 combined (planned)": "R3",
         "R2 combined scarcity (cost-reflective benchmark)": "R2 combined",
         "R2 NL single node (sensitivity)": "R2 NL single node",
         "R1 top 100 hours, combined": "R1 top 100 combined", "R0 per kWh": "R0 per kWh"}
R3_WINDOWS = "windows linear 1-5"
GROUPS = ("households", "other small users", "industry", "data centres")


@lru_cache(maxsize=None)
def draws() -> pd.DataFrame:
    return pd.read_csv(RESULTS / "volume_draws_dy2029_30.csv.gz")


def gaps(extra_mw: float, ict_share: float, n: int = N_DRAWS) -> np.ndarray:
    d = draws().dc_twh.to_numpy()[:n]
    return vol.gap_gw(d, DY, ict_share) - extra_mw / 1000


WIDTHS = (0.25, 0.5, 1.0)  # GW either side of the target for the sloped curve. 0.5 is the working default.


def market(design: str, cap: str, width: float = 0.5) -> pr.Market:
    return pr.Market(pricing=DESIGNS[design], ipc=CAPS[cap], d_a=width, d_c=width)


def policy_volume(case: str, policy: str, m: pr.Market) -> float:
    v_h = float(pr.target_volume(np.zeros(1), case, m)[0])
    return v_h - vol.mvz_low_path_gw(DY) if policy == POLICIES[1] else v_h


@lru_cache(maxsize=512)
def policy_eval(case: str, policy: str, extra_mw: float, ict_share: float, design: str, cap: str,
                width: float = 0.5) -> dict:
    """Mean cost of a policy that meets the standard, and its over-forecast cost against each draw's own need."""
    m = market(design, cap, width)
    need = pr.target_volume(gaps(extra_mw, ict_share), case, m)
    vp = policy_volume(case, policy, m)
    bought = np.maximum(vp, need)
    qb, cb = pr.settle(bought, m)
    qn, cn = pr.settle(need, m)
    a_b, a_n = cb / qb, cn / qn
    top_total = pr.supply_curve(m).cum_gw.iat[-1]
    return dict(volume_gw=vp, cost=float(cb.mean()), cost_own_need=float(cn.mean()), over=float((cb - cn).mean()),
                volume_part=float(((qb - qn) * a_n).mean()), price_part=float((qb * (a_b - a_n)).mean()),
                step_on_extra=float(((qb - qn) * (a_b - a_n)).mean()), step_on_need=float((qn * (a_b - a_n)).mean()),
                topup_share=float((need > vp).mean()),
                topup_needs_new_build=float(((need > vp) & (need > top_total)).mean()))


def over_forecast_curve(case: str, policy: str, ict_share: float, design: str, cap: str) -> pd.DataFrame:
    rows = [dict(extra_mw=x, **policy_eval(case, policy, float(x), ict_share, design, cap))
            for x in range(0, 1001, 50)]
    return pd.DataFrame(rows)


def mvz_low_saving(case: str, design: str, cap: str, width: float = 0.5) -> float:
    """Cost of buying for MVZ high minus cost of the MVZ low data-centre path (EUR M a year, no extra connections)."""
    a = policy_eval(case, POLICIES[0], 0.0, 0.0, design, cap, width)["cost"]
    return a - policy_eval(case, POLICIES[1], 0.0, 0.0, design, cap, width)["cost"]


def threshold_x() -> pd.DataFrame:
    return pd.read_csv(RESULTS / "volume_threshold_x.csv")


# ------------------------------------------------------------------ allocation
@lru_cache(maxsize=None)
def _alloc() -> tuple[pd.DataFrame, pd.DataFrame]:
    g = pd.read_csv(RESULTS / "dash_alloc_groups.csv").set_index(["rule", "item"]).weighted_mwh
    a = pd.read_csv(RESULTS / "dash_alloc_archetypes.csv").set_index(["rule", "archetype"]).weighted_kwh
    return g, a


def dc_twh(extra_mw: float) -> float:
    """Data-centre group volume: MVZ definition at the P50 draw plus the extra load."""
    return vol.MVZ_REF_2025 + float(draws().dc_twh.median()) - vol.CBS_2025_TWH + extra_mw * 8.76 / 1000


def _weighted(rule: str, dc: float) -> dict[str, float]:
    g, _ = _alloc()
    out = {k: float(g[(rule, k)]) for k in GROUPS[:3]}
    out["data centres"] = float(g[(rule, "data centres per TWh")]) * dc
    return out


def shares(rule: str, dc: float) -> dict[str, float]:
    """Each group's share of cost. R3: large users on R2 combined, small users split by tariff-window kWh."""
    if rule != "R3":
        w = _weighted(rule, dc)
        return {k: v / sum(w.values()) for k, v in w.items()}
    r2 = shares("R2 combined", dc)
    small = r2["households"] + r2["other small users"]
    ww = _weighted(R3_WINDOWS, dc)
    hh, oth = ww["households"], ww["other small users"]
    return {"households": small * hh / (hh + oth), "other small users": small * oth / (hh + oth),
            "industry": r2["industry"], "data centres": r2["data centres"]}


def energy_shares(dc: float) -> dict[str, float]:
    return shares("R0 per kWh", dc)


def eur_household(cost_meur: float, rule: str, dc: float, vat: bool = False) -> float:
    return cost_meur * 1e6 * shares(rule, dc)["households"] / HOUSEHOLDS * (1 + VAT * vat)


def eur_archetype(cost_meur: float, rule: str, dc: float, archetype: str, vat: bool = False) -> float:
    g, a = _alloc()
    if rule == "R3":
        sh = shares("R3", dc)
        ww = _weighted(R3_WINDOWS, dc)
        rate = cost_meur * 1e6 * (sh["households"] + sh["other small users"]) / (ww["households"] + ww["other small users"])
        val = rate * float(a[(R3_WINDOWS, archetype)]) / 1e3
    else:
        w = _weighted(rule, dc)
        val = cost_meur * 1e6 * float(a[(rule, archetype)]) / 1e3 / sum(w.values())
    return val * (1 + VAT * vat)


def archetypes() -> list[str]:
    _, a = _alloc()
    return list(dict.fromkeys(a.index.get_level_values("archetype")))

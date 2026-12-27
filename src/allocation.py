"""Phase 4c: who pays. Group shares under R0 to R3, euros per household archetype, savings from flexibility.

Delivery year 2029-30 on the 2030 system, 36 ERAA weather years. All loads in MW, hourly.

Groups (annual TWh):
  households      CBS dwellings 22.4 TWh (2025) on the MFFBAS E1A shape, plus a share of the ERAA heat-pump and EV
                  demand (WORKING 70% and 60%)
  industry        MVZ 2030 high "Industry" 46.3 + "Energy" 5.9, flat (WORKING: flat)
  data centres    flat, MVZ definition: 8.5 TWh + the draw's growth since 2025 (growth basis)
  other small     the rest of Dutch demand (services, SMEs, agriculture, transport other than household EVs)

Rules (each allocates exactly 100%):
  R0  per kWh
  R1  consumption in the top-N residual-load hours of each weather year, N = 50/100/200/500, NL only or combined
      NL + BE + DE + GB + DK residual
  R2  consumption weighted by a LOLP-style weight on the combined NL + BE + DE + GB + DK residual load (main, because
      Dutch shortages coincide with German ones 98% of the time in the MVZ). Sensitivities: the same with a three
      times wider outage spread, and the NL single-node LOLP (timing shape only)
  R3  large users (industry, data centres) on R2 combined. The small users' combined share is split between
      households and other small users by kWh weighted with the ACM tariff windows W1..W5 (weights WORKING, swept)

Run: python -m src.allocation   (needs results from src.procurement)
"""
from __future__ import annotations

from functools import lru_cache
from pathlib import Path

import numpy as np
import pandas as pd

from src import adequacy as ad
from src import scarcity as sc

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "raw"
PROCESSED = ROOT / "data" / "processed"
RESULTS = ROOT / "results"
H, NW = ad.H, ad.N_WS

HOUSEHOLDS = 8_474_674            # SOURCED: CBS 86290NED, 1 Jan 2026
HH_KEV_2030_TWH = 22.8            # SOURCED: PBL KEV 2026, p. 107: 82 [72-92] PJ = 22.8 TWh (heat pumps inside, home EV outside)
HH_BASE_TWH = 22.4                # SOURCED: CBS 83989NED, dwellings 2025 (reference only; 2030 base = HH_KEV_2030_TWH - HP)
HH_SHARE_HP = 0.7                 # WORKING: share of ERAA heat-pump demand in households. Sweep 0.5 / 0.9
HH_SHARE_EV = 0.6                 # WORKING: share of ERAA EV demand charged at home. Sweep 0.4 / 0.8
INDUSTRY_TWH = 46.3 + 5.9         # SOURCED: MVZ 2030 high, Industry (incl. transformation) + Energy
VAT = 0.21
HP_KWH = 3000.0                   # WORKING: one household heat pump, kWh/yr. Sweep 2,000 / 4,500
HP_FLEX_SHARE = 0.3               # WORKING: share of heat-pump load in winter 17-22 h moved to 11-16 h (pre-heating)
PV_KWP = 4.0                      # WORKING: rooftop PV per household with PV
BATT_KWH, BATT_KW, BATT_EFF = 5.0, 2.5, 0.9   # WORKING: home battery
R1_N = (50, 100, 200, 500)        # working value
# SOURCED (ACM draft tariff decision, 8 Oct 2026): W1..W5 weights 0 / 0.31 / 0.48 / 0.65 / 1.00
R3_WEIGHTS = {"ACM draft": (0.0, 0.31, 0.48, 0.65, 1.00), "steep": (0.25, 0.5, 1, 2, 4), "peak only": (0, 0, 0, 0, 1)}


# ------------------------------------------------------------------ profiles (hourly, ERAA 2018 calendar)
def _to_hourly(x: np.ndarray) -> np.ndarray:
    return x[: H * 4].reshape(H, 4).sum(axis=1)


@lru_cache(maxsize=None)
def e1a_shape() -> np.ndarray:
    """MFFBAS 2026 E1A offtake profile (no feed-in), normalised to 1 over the year, aligned by day of year."""
    f = RAW / "profiles" / "p2026" / "Profielen elektriciteit 2026 v1.00" / "Standaardprofielen elektriciteit 2026 versie 1.00.csv"
    d = pd.read_csv(f, sep=";", skiprows=7, header=None, usecols=[3], decimal=".").iloc[:, 0].astype(float).to_numpy()
    h = _to_hourly(d)
    return h / h.sum()


@lru_cache(maxsize=None)
def elaad_car(kind: str) -> np.ndarray:
    """kWh per hour for one home-charged BEV (mean of 100 ElaadNL profiles, 2030). kind: 'off' or '17_23'."""
    d = pd.read_csv(RAW / "elaad" / f"elaad_home_bev_11kw_2030_smart_{kind}.csv")
    kw = d[[c for c in d.columns if c.startswith("profile_")]].mean(axis=1).to_numpy()
    return _to_hourly(kw) / 4.0


@lru_cache(maxsize=None)
def eraa_part(name: str) -> np.ndarray:
    """ERAA 2025 NL demand part (HP, EV), MW, (36, 8760)."""
    return ad._ws(pd.read_csv(ad.RAW / "demand_nl" / f"NL00_Demand_{name}part_2030_National Trends.csv"))


@lru_cache(maxsize=None)
def pv_cf() -> np.ndarray:
    return ad._ws(pd.read_csv(ad.RAW / "pecd_nl" / "NL00_CapacityFactors_PV_residential_rooftop_2030.csv", skiprows=10))


def windows() -> np.ndarray:
    """ACM window W1..W5 for each hour of the year."""
    w = pd.read_csv(PROCESSED / "acm_small_user_tariff_windows.csv").set_index("month")
    cal = sc.calendar()
    return w.to_numpy()[cal.month.to_numpy() - 1, cal.hour.to_numpy()]


# ------------------------------------------------------------------ groups
def groups(dc_twh: float) -> dict[str, np.ndarray]:
    """Hourly MW per group, (36, 8760). Total = MVZ 2030 high non-DC demand on the ERAA shape + flat DC.

    PBL KEV 2026 (p. 107) puts 2030 household electricity use at 82 [72-92] PJ = 22.8 TWh with heat pumps inside
    and home EV charging outside. Base non-HP/non-EV household load = 22.8 - HP, then HP and home EV are added.
    """
    s = ad.mvz_system(2030, "high")
    w = ad.weather(2030)
    scale = s.nondc_twh * 1e6 / w["demand"].sum(axis=1).mean()
    total = w["demand"] * scale
    hp = scale * HH_SHARE_HP * eraa_part("HP")
    ev = scale * HH_SHARE_EV * eraa_part("EV")
    hh_base_twh = HH_KEV_2030_TWH - float(hp.sum(axis=1).mean()) / 1e6
    hh = (hh_base_twh * 1e6 * e1a_shape())[None, :] + hp + ev
    ind = np.full((NW, H), INDUSTRY_TWH * 1e6 / H)
    return {"households": hh, "other small users": total - hh - ind, "industry": ind,
            "data centres": np.full((NW, H), dc_twh * 1e6 / H)}


# ------------------------------------------------------------------ hourly weights per rule
@lru_cache(maxsize=None)
def residuals() -> tuple[np.ndarray, np.ndarray]:
    nl = sc.nl_residual()
    return nl, nl + sum(sc.neighbour_residual(z) for z in sc.NEIGHBOURS)


@lru_cache(maxsize=None)
def lolp() -> np.ndarray:
    """Main R2 weight: combined-region LOLP-style weight."""
    return sc.combined_lolp(residuals()[1])


@lru_cache(maxsize=None)
def lolp_nl() -> np.ndarray:
    """Sensitivity: NL single-node LOLP (timing shape only)."""
    return sc.lolp_shape()


@lru_cache(maxsize=None)
def rule_weights() -> dict[str, np.ndarray]:
    """Hourly weight per rule (36, 8760). A group's share = sum(weight x load) / sum(weight x total load)."""
    nl, comb = residuals()
    out = {"R0 per kWh": np.ones((NW, H))}
    for n in R1_N:
        out[f"R1 top {n} NL"] = sc.top_n_mask(nl, n).astype(float)
        out[f"R1 top {n} combined"] = sc.top_n_mask(comb, n).astype(float)
    out["R2 combined"] = lolp().astype(float)
    out["R2 combined, outage spread x3"] = sc.combined_lolp(comb, sigma=3 * sc.combined_sigma())
    out["R2 NL single node"] = lolp_nl().astype(float)
    return out


def shares(g: dict[str, np.ndarray], w: np.ndarray) -> dict[str, float]:
    num = {k: float((w * v).sum()) for k, v in g.items()}
    tot = sum(num.values())
    return {k: v / tot for k, v in num.items()}


def r3_shares(g: dict[str, np.ndarray], weights: tuple) -> dict[str, float]:
    r2 = shares(g, lolp())
    small = r2["households"] + r2["other small users"]
    wv = np.asarray(weights, float)[windows() - 1][None, :]
    hh = float((wv * g["households"]).sum())
    oth = float((wv * g["other small users"]).sum())
    return {"households": small * hh / (hh + oth), "other small users": small * oth / (hh + oth),
            "industry": r2["industry"], "data centres": r2["data centres"]}


def all_shares(dc_twh: float) -> pd.DataFrame:
    g = groups(dc_twh)
    rows = [dict(rule=k, **shares(g, w)) for k, w in rule_weights().items()]
    rows += [dict(rule=f"R3 windows {k}, large on R2 combined", **r3_shares(g, wt)) for k, wt in R3_WEIGHTS.items()]
    energy = {k: float(v.sum()) for k, v in g.items()}
    rows.insert(0, dict(rule="energy share", **{k: v / sum(energy.values()) for k, v in energy.items()}))
    df = pd.DataFrame(rows)
    df["sum"] = df[list(g)].sum(axis=1)
    return df


# ------------------------------------------------------------------ archetypes
def _shift_hp(hp: np.ndarray, share: float = HP_FLEX_SHARE) -> np.ndarray:
    """Move a share of heat-pump load in winter 17-22 h to 11-16 h of the same day (energy kept)."""
    cal = sc.calendar()
    winter = cal.month.isin([10, 11, 12, 1, 2, 3]).to_numpy()
    peak = winter & cal.hour.between(17, 21).to_numpy()
    pre = winter & cal.hour.between(11, 16).to_numpy()
    day = np.arange(H) // 24
    out = hp.copy()
    moved = out[:, peak] * share
    out[:, peak] -= moved
    per_day = np.zeros((hp.shape[0], H // 24))
    np.add.at(per_day, (slice(None), day[peak]), moved)
    out[:, pre] += per_day[:, day[pre]] / 6.0
    return out


def _pv_battery(load: np.ndarray, battery: bool) -> np.ndarray:
    """Grid offtake (kWh per hour) of a household with PV and optionally a home battery. Feed-in is not netted."""
    pv = PV_KWP * pv_cf()
    if not battery:
        return np.maximum(load - pv, 0.0)
    soc = np.zeros(load.shape[0])
    off = np.empty_like(load)
    for t in range(H):
        net = load[:, t] - pv[:, t]
        charge = np.minimum(np.minimum(-net, BATT_KW), (BATT_KWH - soc) / BATT_EFF ** 0.5).clip(min=0)
        dis = np.minimum(np.minimum(net, BATT_KW), soc * BATT_EFF ** 0.5).clip(min=0)
        soc = soc + charge * BATT_EFF ** 0.5 - dis / BATT_EFF ** 0.5
        off[:, t] = np.maximum(net - dis, 0.0)
    return off


def archetypes(hp_kwh: float = HP_KWH) -> dict[str, np.ndarray]:
    """kWh per hour, (36, 8760) per archetype."""
    base = np.broadcast_to(2650.0 * e1a_shape(), (NW, H)).copy()
    hp_shape = eraa_part("HP") / eraa_part("HP").sum(axis=1, keepdims=True)
    hp = hp_kwh * hp_shape
    return {"base (2,650 kWh)": base,
            "+ EV unmanaged": base + elaad_car("off")[None, :],
            "+ EV smart (avoids 17 to 23 h)": base + elaad_car("17_23")[None, :],
            "+ heat pump": base + hp,
            "+ heat pump, flexible": base + _shift_hp(hp),
            "+ PV": _pv_battery(base, battery=False),
            "+ PV and home battery": _pv_battery(base, battery=True)}


def euro_per_archetype(cost_meur: float, dc_twh: float, arch: dict[str, np.ndarray]) -> pd.DataFrame:
    """EUR/yr per archetype = cost x (archetype weighted kWh) / (all groups' weighted kWh)."""
    g = groups(dc_twh)
    w_all = rule_weights()
    rows = []
    for rule, w in w_all.items():
        tot_mwh = sum(float((w * v).sum()) for v in g.values())
        rate = cost_meur * 1e6 / tot_mwh                                  # EUR per weighted MWh
        rows += [dict(rule=rule, archetype=a, eur=rate * float((w * x).sum()) / 1e3) for a, x in arch.items()]
    for k, wt in R3_WEIGHTS.items():
        sh = r3_shares(g, wt)
        wv = np.asarray(wt, float)[windows() - 1][None, :]
        small_w = float((wv * (g["households"] + g["other small users"])).sum())
        rate = cost_meur * 1e6 * (sh["households"] + sh["other small users"]) / small_w
        rows += [dict(rule=f"R3 windows {k}, large on R2 combined", archetype=a, eur=rate * float((wv * x).sum()) / 1e3)
                 for a, x in arch.items()]
    df = pd.DataFrame(rows)       # numerator and denominator both sum over the 36 weather years
    df["eur_incl_vat"] = df.eur * (1 + VAT)
    return df


def bootstrap_ranking(rule: str = "R2 combined", n_boot: int = 10_000, seed: int = 20261201) -> dict:
    """How often the home battery saves more than smart EV charging when the 36 weather years are resampled.

    The euro rate per weighted MWh is common to both levers, so the ranking depends only on the weighted kWh each
    lever removes. Weights stay as calibrated on all 36 years (K is not re-fitted per resample)."""
    w = rule_weights()[rule]
    arch = archetypes()
    d_batt = (w * (arch["+ PV"] - arch["+ PV and home battery"])).sum(axis=1)
    d_ev = (w * (arch["+ EV unmanaged"] - arch["+ EV smart (avoids 17 to 23 h)"])).sum(axis=1)
    rng = np.random.default_rng(seed)
    idx = rng.integers(0, NW, size=(n_boot, NW))
    wins = d_batt[idx].sum(axis=1) > d_ev[idx].sum(axis=1)
    return dict(rule=rule, share_resamples_battery_wins=float(wins.mean()),
                weather_years_battery_wins=int((d_batt > d_ev).sum()), weather_years=NW,
                weather_years_without_scarcity=int(((d_batt == 0) & (d_ev == 0)).sum()))


def household_share(dc_twh: float, rule: str) -> float:
    """Households' share of cost under one rule (R0 to R2) for a given data-centre volume."""
    return shares(groups(dc_twh), rule_weights()[rule])["households"]


def main() -> None:
    from src import procurement as pr
    cs = pd.read_csv(RESULTS / "procurement_cost_split.csv")
    cs = cs[cs.market == "base"].set_index("case")
    draws = pd.read_csv(RESULTS / "volume_draws_dy2029_30.csv.gz")
    dc_actual = pr.vol.MVZ_REF_2025 + (float(draws.dc_twh.median()) - pr.vol.CBS_2025_TWH)
    dc_mvz = pr.vol.MVZ_HIGH_TWH["DY2029-30"]
    sh = pd.concat([all_shares(dc_actual).assign(dc="P50 draw", dc_twh=dc_actual),
                    all_shares(dc_mvz).assign(dc="MVZ high", dc_twh=dc_mvz)])
    sh.to_csv(RESULTS / "allocation_group_shares.csv", index=False)
    print(sh.round(3).to_string(index=False))
    arch = archetypes()
    out = []
    for case in cs.index:
        out.append(euro_per_archetype(float(cs.loc[case, "cost_h_meur"]), dc_actual, arch).assign(case=case))
    eur = pd.concat(out)
    eur.to_csv(RESULTS / "allocation_eur_per_archetype.csv", index=False)
    piv = eur[eur.rule.isin(["R0 per kWh", "R1 top 100 combined", "R2 combined", "R2 NL single node",
                             "R3 windows ACM draft, large on R2 combined"])].pivot_table(
        index=["case", "archetype"], columns="rule", values="eur", sort=False)
    print(piv.round(1).to_string())
    boot = pd.DataFrame([bootstrap_ranking(r) for r in ("R2 combined", "R2 combined, outage spread x3",
                                                        "R2 NL single node", "R1 top 100 combined")])
    boot.to_csv(RESULTS / "allocation_bootstrap_ranking.csv", index=False)
    print(boot.to_string(index=False))


if __name__ == "__main__":
    main()

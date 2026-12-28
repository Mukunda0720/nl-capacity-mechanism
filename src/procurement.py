"""Phase 4a: the Dutch capacity supply curve, the clearing price, and what an over-forecast of data-centre demand costs.

Market-wide mechanism, delivery year 2029-30, pay-as-clear, vertical demand at the target volume.
All volumes are derated MW (firm-equivalent). All prices are kEUR per derated MW per year.

Volume per data-centre draw i:   V_i = E_exist + R_case - gap_i      (not floored: less demand means less volume)
  E_exist  derated MVZ 2030 fleet (MVZ in-shortage contributions as derating, interpolated 2028 -> 2035)
  R_case   MVZ added firm capacity (only NL 3.64 GW in DY2029-30, coordinated 0.4 GW), from src.volume
  gap_i    how far the draw sits below MVZ high, GW of flat load (identity: 1 GW flat load = 1 GW firm)

Supply, cheapest first:
  price takers  nuclear, waste, other RES, existing batteries (they earn arbitrage)        bid 0
  DSR           Elia IPC fixed cost x (1 - r)                                               bid 13 x (1-r)
  existing gas  Elia IPC fixed cost (OCGT low 20 .. CCGT high 39) x (1 - r) / derating      12 .. 23
  retiring gas  gas that the MVZ fleet loses between 2025 and 2030 (3.4 GW), if a contract keeps it
                bid = CCGT high 39 x (1 - r_ret) / derating
  new OCGT      net-CONE = ERAA gross CONE x (1 - energy-rent share) / (1 - FOR), unlimited

Run: python -m src.procurement   (needs results/volume_draws_dy2029_30.csv.gz from python -m src.volume)
"""
from __future__ import annotations

from dataclasses import dataclass, replace
from pathlib import Path

import numpy as np
import pandas as pd

from src import volume as vol

ROOT = Path(__file__).resolve().parents[1]
PROCESSED = ROOT / "data" / "processed"
RESULTS = ROOT / "results"

VOLL = 68_887.0                    # SOURCED: EUR/MWh, ACM 2022 (Ecorys/SEO), cited by Guidehouse/Frontier Jan 2026
LOLE_STD = 4.0                     # SOURCED: Dutch reliability standard, h/yr
SHORT_COST = LOLE_STD * VOLL / 1e3  # kEUR per MW short per year: marginal EENS per MW ~ LOLE at the standard
K_EXP = float(np.log(10.8 / 4.0) / 3.7)  # DERIVED: TenneT coupled LOLE slope (GW^-1), MVZ 2030 high 10.8 -> 4.0 h over 3.7 GW
DSR_SHED_DERATE = 0.85             # WORKING: ERAA-aligned availability for dedicated industrial DSR shedding
BE_Y4_2029 = (4689.57, 27.33)      # SOURCED: Elia Y-4 2029-30 auction report, MW derated, kEUR/MW/yr
BE_Y1_2026 = (4555.56, 14.01)      # SOURCED: Elia Y-1 2026-27 auction report
CABINET_RANGE = (300.0, 600.0)     # SOURCED: MEUR/yr, Kamerbrief 19 June 2026
# ERAA 2025 economic parameters: OCGT CAPEX 536 EUR/kW, FOM 22.4 EUR/kW/yr, WACC 6.17%, 25 yr
OCGT_CAPEX, OCGT_FOM, WACC, OCGT_LIFE = 536.0, 22.4, 0.0617, 25
# ACER Dutch Gas OCGT CONE parameters (consistent real-WACC set): CAPEX 956.41 EUR/kW, FOM 31.39, WACC 3.53% real, 30 yr
ACER_NL_CAPEX, ACER_NL_FOM, ACER_NL_WACC, ACER_NL_LIFE = 956.41, 31.39, 0.0353, 30
OCGT_FOR = 0.082                   # SOURCED: Elia workbook sheet 1.5
GAS_FOM_RANGE = (20.0, 39.0)       # SOURCED: Elia IPC existing OCGT low .. CCGT high (sheet 10.1)
DSR_FOM = 13.0                     # SOURCED: Elia IPC DSR mid
GAS_RETIRING_GW = 17.5 - 14.1      # SOURCED: MVZ gas fleet 2025 (ref) minus 2030 (high). Coal excluded (ban 2030)
GAS_RETIRING_MVZ_P80_GW = 1.3      # DERIVED: gas fleet 2028 minus 2030 (15.4 - 14.1 GW), MVZ 2026 Table B3-2, p. 80. Not a TenneT case


@dataclass(frozen=True)
class Market:
    """Working parameters of the supply curve (all swept in SWEEPS)."""
    r_exist: float = 0.5        # WORKING: share of fixed cost existing gas and DSR earn in the energy market
    r_ret: float = 0.25         # WORKING: same, for units the MVZ expects to close
    ret_available: float = 1.0  # WORKING: share of the 3.4 GW retiring gas that can be kept by a contract
    rent_new: float = 0.15      # WORKING: share of new-OCGT gross CONE earned in the energy market
    derate_source: str = "mvz"  # "mvz" in-shortage, "mvz_dsr_split" (DSR shed 0.85), or "elia" (gas 1-FOR, batt 0.32)
    pricing: str = "clear"      # "clear" pay-as-clear vertical | "bid" pay-as-bid | "sloped" fixed-width sloped |
                                # "voll_sloped" VoLL-derived sloped demand curve.
    ipc: float | None = None    # cap on existing units' bids, kEUR/MW/yr (Belgian intermediate price cap idea). Sweep
    cap_factor: float = 1.5     # SOURCED range 1.25-1.5: global price cap = net-CONE x factor (Guidehouse/Frontier 2026)
    d_a: float = 0.5            # WORKING: GW below target where the sloped demand curve reaches the global cap (point A)
    d_c: float = 0.5            # WORKING: GW above target where the sloped demand curve reaches zero (point C)
    capex_scale: float = 1.0    # SENSITIVITY: multiplier on the ERAA 2025 new-OCGT investment cost (1.3 and 1.5 swept)
    cone_source: str = "eraa"   # "eraa" (ERAA 2025 EU) or "acer_nl" (ACER NL Gas OCGT: 956.41, FOM 31.39, WACC 3.53%, 30 yr)
    gas_fom_range: tuple[float, float] = GAS_FOM_RANGE  # SENSITIVITY: existing/closing gas fixed cost range (EUR/kW/yr)
    voll: float = VOLL          # SOURCED: EUR/MWh value of lost load used by "voll_sloped" demand curve


def gross_cone(capex_scale: float = 1.0, cone_source: str = "eraa") -> float:
    """New-OCGT annuity plus fixed O&M, kEUR/MW/yr (installed). cone_source='acer_nl' uses consistent ACER NL params."""
    if cone_source == "acer_nl":
        a = ACER_NL_WACC / (1 - (1 + ACER_NL_WACC) ** -ACER_NL_LIFE)
        return ACER_NL_CAPEX * capex_scale * a + ACER_NL_FOM
    a = WACC / (1 - (1 + WACC) ** -OCGT_LIFE)
    return (OCGT_CAPEX * capex_scale * a + OCGT_FOM)


def net_cone(m: Market) -> float:
    return gross_cone(m.capex_scale, m.cone_source) * (1 - m.rent_new) / (1 - OCGT_FOR)


def demand_widths(m: Market) -> tuple[float, float]:
    """Sloped demand curve widths (d_a, d_c) in GW around target volume."""
    if m.pricing == "voll_sloped":
        d_c = net_cone(m) / (K_EXP * LOLE_STD * (m.voll / 1000.0))
        d_a = (m.cap_factor - 1.0) * d_c
        return float(d_a), float(d_c)
    return float(m.d_a), float(m.d_c)


def deratings(source: str = "mvz", year: int = 2030) -> dict[str, float]:
    """Share of installed capacity that counts as firm.

    mvz: the MVZ 2026 average contribution during Dutch shortages (figure 4-6 data), per technology, linear between
    2028 and 2035 (the only two years published). mvz_dsr_split: MVZ deratings except DSR shedding set to
    DSR_SHED_DERATE (0.85, ERAA-aligned) with shifting kept implicit. elia: 1 - FOR, batteries 0.32 (4 h, Elia 2025).
    """
    if source == "elia":
        return dict(Gas=1 - 0.055, Nuclear=1 - 0.03, Other=1 - 0.064, Battery=0.32, DSR=1.0)
    if source not in ("mvz", "mvz_dsr_split"):
        raise ValueError(f"Unknown derate_source: {source!r}")
    firm = pd.read_csv(PROCESSED / "mvz2026_firm_capacity.csv")
    cap = pd.read_csv(PROCESSED / "mvz2026_capacity.csv")
    inst = lambda y, kinds, techs=None: cap[(cap.year == y) & cap.kind.isin(kinds) &
                                            (cap.technology.isin(techs) if techs else True)].gw.sum()
    out = {}
    for name, ftech, kinds, techs in (("Gas", "Gas", ["conventional"], ["Gas"]),
                                      ("Other", "Others", ["conventional"], ["Waste", "Other RES"]),
                                      ("Battery", "Battery", ["battery_gw"], None),
                                      # MVZ publishes one firm figure for shedding and shifting together, so the
                                      # 0.43 derating is the combined ratio. It is applied to explicit shedding only.
                                      ("DSR", "DSR", ["dsr_shed", "dsr_shift"], None)):
        s = {y: firm[(firm.year == y) & (firm.sector == ftech)].firm_gw.sum() / inst(y, kinds, techs) for y in (2028, 2035)}
        out[name] = s[2028] + (s[2035] - s[2028]) * (year - 2028) / 7
    out["Nuclear"] = 1.0
    if source == "mvz_dsr_split":
        out["DSR"] = DSR_SHED_DERATE
    return out


BASE_CURVE = RESULTS / "procurement_supply_curve.csv"
MVZ_CAPACITY = PROCESSED / "mvz2026_capacity.csv"


def _saved_curve(m: Market) -> pd.DataFrame:
    """Fallback for the public dashboard: the base curve saved by the pipeline, with only the cap applied.
    The TenneT extracts are not redistributed, so other Market settings need the full pipeline."""
    base = Market(pricing=m.pricing, ipc=m.ipc, cap_factor=m.cap_factor, d_a=m.d_a, d_c=m.d_c, voll=m.voll)
    if m != base:
        raise FileNotFoundError("Market sweeps need data/processed/mvz2026_*.csv. Run python -m src.io.extract_mvz.")
    df = pd.read_csv(BASE_CURVE)[["block", "gw", "bid"]]
    if m.ipc is not None:
        df["bid"] = df.bid.clip(upper=m.ipc)
    df = df.sort_values("bid", kind="stable")
    df["cum_gw"] = df.gw.cumsum()
    return df.reset_index(drop=True)


def supply_curve(m: Market) -> pd.DataFrame:
    """Blocks of derated MW with their bid, sorted by bid, excluding new build."""
    if not MVZ_CAPACITY.exists():
        return _saved_curve(m)
    d = deratings(m.derate_source)
    cap = pd.read_csv(PROCESSED / "mvz2026_capacity.csv")
    c30 = cap[cap.year == 2030]
    gw = lambda kinds, techs=None: c30[c30.kind.isin(kinds) & (c30.technology.isin(techs) if techs else True)].gw.sum()
    rows = [("Nuclear", gw(["conventional"], ["Nuclear"]) * d["Nuclear"], 0.0),
            ("Waste and other RES", gw(["conventional"], ["Waste", "Other RES"]) * d["Other"], 0.0),
            ("Batteries", gw(["battery_gw"]) * d["Battery"], 0.0),
            # Explicit DSR only: MVZ demand shedding (vraagafschakeling, 0.8 GW in 2030). MVZ demand shifting
            # (vraagverschuiving: EVs, heat pumps, horticulture, data centres, 1.3 GW in 2030 in MVZ figure B3-3)
            # is implicit, sits inside MVZ's demand modelling and so already inside TenneT's need. It does not bid.
            ("DSR", gw(["dsr_shed"]) * d["DSR"], DSR_FOM * (1 - m.r_exist))]
    n = 47                                                  # 14.1 GW in 300 MW units
    fom = np.linspace(*m.gas_fom_range, n)
    rows += [(f"Gas unit {k + 1}", gw(["conventional"], ["Gas"]) / n * d["Gas"], f * (1 - m.r_exist) / d["Gas"])
             for k, f in enumerate(fom)]
    rows.append(("Retiring gas kept", GAS_RETIRING_GW * m.ret_available * d["Gas"],
                 m.gas_fom_range[1] * (1 - m.r_ret) / d["Gas"]))
    df = pd.DataFrame(rows, columns=["block", "gw", "bid"])
    if m.ipc is not None:
        df["bid"] = df.bid.clip(upper=m.ipc)
    df = df.sort_values("bid", kind="stable")
    df["cum_gw"] = df.gw.cumsum()
    return df.reset_index(drop=True)


def e_exist(m: Market) -> float:
    """Derated MVZ 2030 fleet (the base that R_case is added to). Retiring units are not in it."""
    s = supply_curve(m)
    return float(s[s.block != "Retiring gas kept"].gw.sum())


def clear(v_gw: np.ndarray, m: Market, allow_new: bool = True) -> tuple[np.ndarray, np.ndarray]:
    """Pay-as-clear price and the marginal technology for target volumes (GW derated)."""
    s = supply_curve(m)
    v = np.atleast_1d(np.asarray(v_gw, float))
    k = np.searchsorted(s.cum_gw.to_numpy(), v - 1e-9)
    over = k >= len(s)
    price = np.where(over, net_cone(m) if allow_new else np.inf, s.bid.to_numpy()[np.minimum(k, len(s) - 1)])
    marg = np.where(over, "New OCGT", np.where(s.block.to_numpy()[np.minimum(k, len(s) - 1)] == "Retiring gas kept",
                                               "Retiring gas kept", "Existing fleet"))
    return price, marg


# ------------------------------------------------------------------ volumes and cost per draw
CASES = {"only NL": vol.ONLY_NL_GW - (vol.MVZ_HIGH_TWH[2030] - vol.MVZ_HIGH_TWH["DY2029-30"]) * 1e6 / vol.H / 1e3,
         "coordinated": vol.COORD_NL_GW}


def load_gaps() -> np.ndarray:
    return pd.read_csv(RESULTS / "volume_draws_dy2029_30.csv.gz").gap_gw.to_numpy()


def target_volume(gap: np.ndarray, case: str, m: Market) -> np.ndarray:
    base_m = replace(m, derate_source="mvz") if m.derate_source == "mvz_dsr_split" else m
    return e_exist(base_m) + CASES[case] - gap


def _demand_price(q: np.ndarray, v: np.ndarray, m: Market) -> np.ndarray:
    """Belgian-style sloped demand: global cap up to point A (v - d_a), down to net-CONE at the target v (point B),
    down to zero at point C (v + d_c)."""
    nc, cap = net_cone(m), net_cone(m) * m.cap_factor
    d_a, d_c = demand_widths(m)
    return np.where(q <= v - d_a, cap,
                    np.where(q <= v, cap + (nc - cap) * (q - v + d_a) / d_a,
                             np.maximum(nc * (1 - (q - v) / d_c), 0.0)))


def _supply_price(q: np.ndarray, m: Market) -> np.ndarray:
    s = supply_curve(m)
    cum, bid = s.cum_gw.to_numpy(), s.bid.to_numpy()
    k = np.searchsorted(cum, q - 1e-9)
    return np.where(k >= len(cum), net_cone(m), bid[np.minimum(k, len(cum) - 1)])


def _bid_cost(q: np.ndarray, m: Market) -> np.ndarray:
    """Pay-as-bid: each accepted block is paid its own bid (new build at net-CONE). MEUR."""
    s = supply_curve(m)
    cum = np.r_[0.0, s.cum_gw.to_numpy()]
    cc = np.r_[0.0, np.cumsum(s.gw.to_numpy() * s.bid.to_numpy())]
    return np.interp(np.minimum(q, cum[-1]), cum, cc) + np.maximum(q - cum[-1], 0.0) * net_cone(m)


def settle(v: np.ndarray, m: Market) -> tuple[np.ndarray, np.ndarray]:
    """Cleared volume (GW) and total cost (MEUR) for target volumes v under the market's pricing design."""
    v = np.atleast_1d(np.asarray(v, float))
    if m.pricing == "clear":
        return v, v * clear(v, m)[0]
    if m.pricing == "bid":
        return v, _bid_cost(v, m)
    d_a, d_c = demand_widths(m)
    step = 0.002
    grid = np.arange(-d_a - 0.2, d_c + step, step)
    q = np.maximum(v[:, None] + grid[None, :], 0.0)
    ok = _demand_price(q, v[:, None], m) >= _supply_price(q, m) - 1e-9
    last = ok.shape[1] - 1 - np.argmax(ok[:, ::-1], axis=1)
    qs = q[np.arange(len(v)), last]
    nxt = q[np.arange(len(v)), np.minimum(last + 1, q.shape[1] - 1)]
    price = np.minimum(_demand_price(qs, v, m), _supply_price(nxt, m))
    price = np.maximum(price, _supply_price(qs, m))
    return qs, qs * price


def cost_split(gap: np.ndarray, case: str, m: Market) -> pd.DataFrame:
    """Per draw: cost if TenneT buys for MVZ high (H) versus the draw's own need (i), avg = cost / cleared volume.

    Exact three-part split of the difference:
      a  volume_part    (q_H - q_i) x avg_i            extra MW at the price the draw's own need clears at
      b  step_on_extra  (q_H - q_i) x (avg_H - avg_i)  the price step paid on the extra MW themselves
      c  step_on_need   q_i x (avg_H - avg_i)          the price step paid on MW that would be bought anyway
    a + b is the cost of the extra capacity. c buys no extra MW. price_part = b + c (the former two-part split)."""
    v_h = target_volume(np.zeros(1), case, m)[0]
    q_h, c_h = settle(np.array([v_h]), m)
    v_i = target_volume(gap, case, m)
    q_i, c_i = settle(v_i, m)
    a_h, a_i = c_h[0] / q_h[0], c_i / q_i
    _, marg_h = clear(np.array([v_h]), m)
    _, marg_i = clear(v_i, m)
    return pd.DataFrame(dict(gap_gw=gap, v_i=v_i, q_i=q_i, p_i=a_i, marginal_i=marg_i, cost_i=c_i,
                             v_h=v_h, q_h=q_h[0], p_h=a_h, marginal_h=marg_h[0], cost_h=c_h[0],
                             volume_part=(q_h[0] - q_i) * a_i, price_part=q_h[0] * (a_h - a_i),
                             step_on_extra=(q_h[0] - q_i) * (a_h - a_i), step_on_need=q_i * (a_h - a_i)))


def summarise(df: pd.DataFrame, case: str, label: str = "base") -> dict:
    q = lambda c, p: float(np.percentile(df[c], p))
    return dict(market=label, case=case, v_h_gw=df.v_h.iat[0], p_h=df.p_h.iat[0], marginal_h=df.marginal_h.iat[0],
                cost_h_meur=df.cost_h.iat[0], v_i_p50=q("v_i", 50), p_i_p50=q("p_i", 50),
                cost_i_p10=q("cost_i", 10), cost_i_p50=q("cost_i", 50), cost_i_p90=q("cost_i", 90),
                over_cost_mean=float((df.cost_h - df.cost_i).mean()), volume_part_mean=float(df.volume_part.mean()),
                price_part_mean=float(df.price_part.mean()), step_on_extra_mean=float(df.step_on_extra.mean()),
                step_on_need_mean=float(df.step_on_need.mean()),
                extra_capacity_mean=float((df.volume_part + df.step_on_extra).mean()),
                inframarginal_per_extra=float(df.step_on_need.mean() / max((df.volume_part + df.step_on_extra).mean(), 1e-9)),
                price_share=float(df.price_part.mean() / (df.cost_h - df.cost_i).mean()),
                share_draws_tipped=float((df.marginal_i != df.marginal_h).mean()),
                share_draws_new_build=float((df.marginal_i == "New OCGT").mean()))


SWEEPS: list[tuple[str, Market]] = [
    ("base", Market()),
    ("existing earn 25% of fixed cost", Market(r_exist=0.25)),
    ("existing earn 75% of fixed cost", Market(r_exist=0.75)),
    ("no retiring gas kept", Market(ret_available=0.0)),
    ("half of retiring gas kept", Market(ret_available=0.5)),
    ("retiring gas earns nothing", Market(r_ret=0.0)),
    ("new OCGT earns 0% in energy market", Market(rent_new=0.0)),
    ("new OCGT earns 40% in energy market", Market(rent_new=0.4)),
    ("Elia-style derating", Market(derate_source="elia")),
]


def price_check(m: Market) -> pd.DataFrame:
    """Prices along the curve next to the Belgian references."""
    s = supply_curve(m)
    rows = [dict(item="Gross CONE new OCGT (ERAA 2025), kEUR/MW installed", value=gross_cone()),
            dict(item="Net-CONE new OCGT, kEUR/MW derated", value=net_cone(m)),
            dict(item="E_exist, derated MVZ 2030 fleet, GW", value=e_exist(m)),
            dict(item="Cheapest gas bid", value=s[s.block.str.startswith("Gas")].bid.min()),
            dict(item="Dearest gas bid", value=s[s.block.str.startswith("Gas")].bid.max()),
            dict(item="Retiring gas bid", value=s[s.block == "Retiring gas kept"].bid.iat[0]),
            dict(item="Retiring gas available, GW derated", value=s[s.block == "Retiring gas kept"].gw.iat[0]),
            dict(item="Belgium Y-4 2029-30 average price", value=BE_Y4_2029[1]),
            dict(item="Belgium Y-1 2026-27 average price", value=BE_Y1_2026[1])]
    rows += [dict(item=f"Derating {k}", value=v) for k, v in deratings(m.derate_source).items()]
    return pd.DataFrame(rows)


# ------------------------------------------------------------------ newsvendor and T-4 / T-1
MOTHBALL = 0.3     # WORKING: share of existing units not cleared at T-4 that close before T-1. Sweep 0 / 0.6


def critical_fractile(c_over: float, c_short: float = SHORT_COST) -> float:
    """Single-stage newsvendor: buy at c_over per MW, each MW short costs c_short. F(Q*) = 1 - c_over / c_short."""
    return 1 - c_over / c_short


def expected_cost(q4: np.ndarray, v: np.ndarray, m: Market, t1: bool = True, mothball: float = MOTHBALL,
                  const_price: float | None = None) -> pd.DataFrame:
    """Expected cost of buying q4 at T-4 when the need v (one value per draw) is known only at T-1.

    T-4: pay-as-clear on the full curve (new build allowed), or a constant price for the closed-form check.
    T-1: existing units not cleared at T-4, less the mothballed share, no new build. Pay-as-clear on what is left.
    Rest: unserved, at SHORT_COST (4 h x VoLL per MW).
    """
    s = supply_curve(m)
    cum, bid = s.cum_gw.to_numpy(), s.bid.to_numpy()
    q4 = np.atleast_1d(q4)[:, None]
    p4 = np.full(q4.shape, const_price) if const_price is not None else clear(q4.ravel(), m)[0][:, None]
    short = np.maximum(v[None, :] - q4, 0.0)
    cap = np.maximum(cum[-1] - q4, 0.0) * (1 - mothball) if t1 and const_price is None else np.zeros_like(q4)
    y = np.minimum(short, cap)
    pos = q4 + y / max(1 - mothball, 1e-9)
    p1 = np.where(y > 0, bid[np.minimum(np.searchsorted(cum, pos - 1e-9), len(cum) - 1)], 0.0)
    unserved = short - y
    total = q4 * p4 + y * p1 + unserved * SHORT_COST
    return pd.DataFrame(dict(q4=q4.ravel(), p4=p4.ravel(), t4_cost=(q4 * p4).ravel(), t1_gw=y.mean(1),
                             t1_cost=(y * p1).mean(1), unserved_gw=unserved.mean(1),
                             p_unserved=(unserved > 1e-9).mean(1), shortfall_cost=(unserved * SHORT_COST).mean(1),
                             total=total.mean(1)))


def newsvendor_check(v: np.ndarray, m: Market) -> dict:
    """Validation: closed-form critical fractile vs grid search, both at a constant net-CONE price."""
    c = net_cone(m)
    f = critical_fractile(c)
    grid = np.arange(v.min() - 0.2, v.max() + 0.2, 0.002)
    ec = expected_cost(grid, v, m, t1=False, const_price=c)
    q_sim = float(ec.q4[ec.total.idxmin()])
    return dict(c_over=c, c_short=SHORT_COST, fractile=f, q_closed=float(np.quantile(v, f)), q_simulated=q_sim)


def compare_policies(case: str, gaps: np.ndarray, m: Market, mothball: float = MOTHBALL) -> pd.DataFrame:
    v = target_volume(gaps, case, m)
    v_h = target_volume(np.zeros(1), case, m)[0]
    grid = np.round(np.arange(v.min() - 1.0, v_h + 0.5, 0.01), 3)
    two = expected_cost(grid, v, m, t1=True, mothball=mothball)
    one = expected_cost(grid, v, m, t1=False)
    pick = lambda df, q: df.iloc[[int(np.abs(df.q4 - q).argmin())]]
    rows = [("Buy MVZ high at T-4", pick(two, v_h)),
            ("Buy P50 need at T-4, rest at T-1", pick(two, float(np.median(v)))),
            ("Newsvendor at T-4, no T-1 (supply-curve prices)", one.iloc[[int(one.total.idxmin())]]),
            ("MVZ high system with the MVZ low data-centre path, at T-4",
             pick(two, v_h - vol.mvz_low_path_gw("DY2029-30"))),
            ("Two-stage optimum (T-4 then T-1)", two.iloc[[int(two.total.idxmin())]])]
    out = pd.concat([r.assign(policy=n) for n, r in rows])
    return out.assign(case=case, mothball=mothball, v_h=v_h, v_p50=float(np.median(v)), v_p90=float(np.quantile(v, .9)))


EXTRA_MW = (0, 250, 500, 750, 1000)   # new DC load running by 2030 beyond the existing pool and time-bound sites
DESIGNS: list[tuple[str, Market]] = [
    (f"{name}{'' if ipc is None else f', existing capped at {ipc:.0f}'}", Market(pricing=pr, ipc=ipc))
    for pr, name in (("clear", "pay-as-clear, stepped supply"), ("bid", "pay-as-bid"),
                     ("sloped", "pay-as-clear, sloped demand"))
    for ipc in (None, 25.0, 30.0)
] + [
    ("pay-as-clear, VoLL-sloped (68.9 kEUR/MWh)", Market(pricing="voll_sloped", voll=VOLL)),
    ("pay-as-clear, VoLL-sloped (30.0 kEUR/MWh)", Market(pricing="voll_sloped", voll=30_000.0)),
]


def design_runs(gaps: np.ndarray) -> pd.DataFrame:
    """Over-forecast cost under each pricing design, for each connection level."""
    rows = []
    for extra in EXTRA_MW:
        g = gaps - extra / 1000
        for label, m in DESIGNS:
            for case in CASES:
                rows.append(dict(extra_mw=extra, **summarise(cost_split(g, case, m), case, label)))
    return pd.DataFrame(rows)


def connection_sweep(draws: pd.DataFrame) -> pd.DataFrame:
    """Volume and need per connection level, and the same with 25% of MVZ DC & ICT growth not data centres."""
    rows = []
    for col, ict in (("gap_gw", 0.0), ("gap_gw_ict25", 0.25)):
        for extra in EXTRA_MW:
            g = draws[col].to_numpy() - extra / 1000
            nl, co = vol.need_only_nl(g, "DY2029-30"), vol.need_coordinated(g)
            rows.append(dict(ict_share=ict, extra_mw=extra, gap_p50=np.median(g), only_nl_need_p10=np.percentile(nl, 10),
                             only_nl_need_p50=np.median(nl), only_nl_need_p90=np.percentile(nl, 90),
                             coord_need_p50=np.median(co), coord_need_p90=np.percentile(co, 90),
                             share_draws_coord_need_zero=float((co <= 0).mean())))
    return pd.DataFrame(rows)


def main() -> None:
    gaps = load_gaps()
    draws_v = pd.read_csv(RESULTS / "volume_draws_dy2029_30.csv.gz")
    cs = connection_sweep(draws_v)
    cs.to_csv(RESULTS / "procurement_connection_sweep.csv", index=False)
    print(cs.round(3).to_string(index=False))
    dr = design_runs(gaps)
    dr.to_csv(RESULTS / "procurement_designs.csv", index=False)
    ict = pd.DataFrame([dict(ict_share=0.25, **summarise(cost_split(draws_v.gap_gw_ict25.to_numpy(), c, Market()), c))
                        for c in CASES])
    ict.to_csv(RESULTS / "procurement_ict_sweep.csv", index=False)
    pol = []
    for extra in (0, 500):
        for case in CASES:
            for mb in (0.0, MOTHBALL, 0.6):
                pol.append(compare_policies(case, gaps - extra / 1000, Market(), mb).assign(extra_mw=extra))
    pol = pd.concat(pol)
    pol.to_csv(RESULTS / "procurement_policies.csv", index=False)
    nv = pd.DataFrame([dict(case=c, **newsvendor_check(target_volume(gaps, c, Market()), Market())) for c in CASES])
    nv.to_csv(RESULTS / "procurement_newsvendor_check.csv", index=False)
    print(nv.round(3).to_string(index=False))
    print(pol[(pol.mothball == MOTHBALL) & (pol.extra_mw == 0)].round(3).to_string(index=False))
    out, draws = [], {}
    for label, m in SWEEPS:
        for case in CASES:
            df = cost_split(gaps, case, m)
            out.append(summarise(df, case, label))
            if label == "base":
                draws[case] = df
    res = pd.DataFrame(out)
    res.to_csv(RESULTS / "procurement_cost_split.csv", index=False)
    supply_curve(Market()).to_csv(RESULTS / "procurement_supply_curve.csv", index=False)
    price_check(Market()).to_csv(RESULTS / "procurement_price_check.csv", index=False)
    pd.concat([d.assign(case=c) for c, d in draws.items()]).to_csv(RESULTS / "procurement_draws.csv.gz", index=False)
    print(price_check(Market()).round(3).to_string(index=False))
    print(res.round(2).to_string(index=False))


if __name__ == "__main__":
    main()

"""Data-centre electricity demand in the Netherlands, 2025-2035, built bottom-up.

Answers the volume half of RQ1: a Monte Carlo distribution of data-centre energy (TWh) and coincident
load (MW) per year, compared with the data-centre line of the MVZ 2026 scenarios.

Method, in plain steps
1. Existing fleet. In 2025 it uses 5,664 GWh (CBS), an average load of 647 MW. It also holds contracted grid
   capacity it does not use yet (`unused_mw`, 0.5 to 1.2 GW). That pool needs no new grid, so it can grow
   before 2030. Utilisation of the fleet's contracted MW rises from its 2025 level towards the drawn
   utilisation. The speed is set so that growth from 2025 to 2026 equals CBS's 12% from 2024 to 2025.
2. Queue. About 15 GW of data-centre requests wait for a connection (NOS / Nieuwsuur, 15 Oct 2026). The part in the
   seven congested TenneT areas is the data-centre share of each area's demand queue (capacity map).
   The rest sits in areas without a TenneT demand limit.
3. Build chance. Each 50 MW block gets a build chance from the screening model's Beta distribution
   (mean fitted so that 51% of queued MW sits below a 25% chance, as in TenneT's 2025 clean-up).
   The chance falls by `decay` per year of waiting.
4. Timing. Congested areas connect firm in their relief year (2034-36). A small part connects earlier
   on time-bound (non-firm) headroom, capped by TenneT's 2025 TDTR round less the battery share.
   Other areas connect after a lead time (working assumption, swept 2 to 6 years).
   Noord-Holland is capped at 550 MW of new permits.
5. Ramp and use. A new site ramps up linearly over `ramp_yr` years to `util` x contracted MW.
   Data-centre load is near-flat, so coincident load (MW) = average load.
6. The queue is closed in the base case. A sweep lets new requests keep arriving after 2026.

Uncertainty per Monte Carlo draw: the realistic-chance cut (which moves the Beta mean), utilisation,
decay, the unused pool, and each block's build chance, lead time and build outcome. Fixed seed.

Run: python -m src.dc_demand
"""
from __future__ import annotations

from dataclasses import dataclass, replace
from pathlib import Path

import numpy as np
import pandas as pd
from scipy import optimize, stats

ROOT = Path(__file__).resolve().parents[1]
PROCESSED = ROOT / "data" / "processed"
RESULTS = ROOT / "results"
YEARS = np.arange(2025, 2036)
SNAPSHOT_YEAR = 2026
H_PER_YR = 8760.0

CBS_2025_TWH = 5.664          # SOURCED: CBS news 2026/47, provisional
CBS_GROWTH_2025 = 0.12        # SOURCED: same release, 2025 is 12% above 2024
CBS_2024_TWH = CBS_2025_TWH / (1 + CBS_GROWTH_2025)
L25_MW = CBS_2025_TWH * 1e6 / H_PER_YR          # 647 MW average load in 2025
EMBER_UTIL = 0.44             # SOURCED: Ember 2025, EU data centres used 44% of rated power in 2024
NH_CONTRACTED_UNUSED_MW = 2100.0  # SOURCED: TenneT congestieonderzoek Noord-Holland afname 2025, p.1

# Queue, clean-up and time-bound headroom constants (previously in screening_params.py)
# Netbeheer Nederland, Stand van de Uitvoering H1 2026 (5 Oct 2026), p.17: TenneT demand (afname) queue, (requests, GW)
TENNET_AFNAME_QUEUE = {2022: (107, 26.4), 2023: (237, 57.8), 2024: (279, 65.8), 2025: (210, 35.0), 2026.5: (205, 34.2)}
DSO_AFNAME_QUEUE_GW_2026H1 = 9.986                # Netbeheer NL H1 2026, p.15 (15,498 requests)
DC_QUEUE_GW_NL = 15.0                             # SOURCED: NOS / Nieuwsuur, 15 Oct 2026
DC_SHARE = DC_QUEUE_GW_NL / (TENNET_AFNAME_QUEUE[2026.5][1] + DSO_AFNAME_QUEUE_GW_2026H1)   # 0.339, DERIVED
CONCENTRATION = 2.0                               # WORKING: spread of seriousness (Beta a+b)
NL_CLEANUP_REMOVED_GW = 37.0                      # SOURCED: TenneT Nov 2025 clean-up (Solar Magazine 7 Nov 2025)
NL_CLEANUP_REMAINING_GW = TENNET_AFNAME_QUEUE[2025][1]  # 35.0 GW left at end-2025
NL_EXIT_SHARE = NL_CLEANUP_REMOVED_GW / (NL_CLEANUP_REMOVED_GW + NL_CLEANUP_REMAINING_GW)   # 0.514, SOURCED
NL_EXIT_SHARE_V2 = 37.0 / (37.0 + 38.0)           # 0.493, v2 base (38 GW read as left), swept
NL_EXIT_SHARE_ALT = NL_CLEANUP_REMOVED_GW / TENNET_AFNAME_QUEUE[2024][1]                    # 0.562 (end-2024 base)
QUEUE_TOTAL_MW = 1000 * DC_SHARE * TENNET_AFNAME_QUEUE[2026.5][1]                           # ~11.6 GW, DERIVED
T_FLEX = 2                                        # WORKING: yr before time-bound headroom opens (2028)
# TenneT TDTR round April 2025 (afname, >=85% availability, <=~1,314 h curtailed), 110/150 kV, MW
TDTR_2025_MW = {"Noord-Holland": 400, "Noordelijk Zuid-Holland": 600, "Flevopolder, Utrecht en Gelderland": 100,
                "Zeeland": 700, "Noord-Brabant": 300, "Limburg": 300, "Enschede": 0}
TDTR_2025_TOTAL_MW = 9_100                        # all regions + 4,000 MW at 220/380 kV
TDTR_2025_BATTERY_MW = 6_000                      # SOURCED (press, Nov 2025): ~6 GW of 9.1 GW went to batteries
BATTERY_TAKE = TDTR_2025_BATTERY_MW / TDTR_2025_TOTAL_MW                                    # 0.66, DERIVED
H_1314 = float(sum(TDTR_2025_MW.values()))        # 2,400 MW: TDTR-sized round in the 7 congested areas

# Netbeheer Nederland, Stand van de Uitvoering: TenneT demand queue, GW at year end (2026.5 = mid-year)
_Q = TENNET_AFNAME_QUEUE
_SPAN = 2026.5 - 2022
NET_INFLOW_MW_YR = 1000 * DC_SHARE * (_Q[2026.5][1] - _Q[2022][1]) / _SPAN                   # ~760, DERIVED
GROSS_INFLOW_MW_YR = 1000 * DC_SHARE * (_Q[2026.5][1] - _Q[2022][1] + NL_CLEANUP_REMOVED_GW) / _SPAN  # ~4,340


@dataclass(frozen=True)
class Params:
    """Every input of the data-centre model. Status in ASSUMPTIONS below."""
    queue_mw: float = 1000 * DC_QUEUE_GW_NL             # 15 GW national data-centre queue
    dc_share: float = DC_SHARE                          # data centres' share of each congested area's queue
    conc: float = CONCENTRATION                         # Beta a+b
    exit_target: float = NL_EXIT_SHARE                  # 0.514 of queued MW not realistic (TenneT 2025 clean-up)
    p_star: tuple[float, float] = (0.15, 0.35)          # realistic-chance cut, drawn uniformly per draw
    util: tuple[float, float] = (0.44, 0.80)            # utilisation of contracted MW, drawn per draw
    decay: tuple[float, float] = (0.04, 0.12)           # yearly fall in build chance while waiting
    outside_connects: bool = False                       # base: queue outside the 7 areas gets no assumed date
    lead_mid: float = 5.0                               # sweep only: years until capacity outside the 7 areas
    lead_spread: float = 2.0                            # +/- spread across blocks
    outside_cap_mw_yr: float | None = None              # sweep only: most contracted MW connecting per year outside
                                                        # the 7 areas (grid and build limit). None = no limit
    congested_dc_share: float = DC_SHARE                # data-centre share of the 7 congested areas' demand queue
    nh_max_share: float = 0.9                           # most of Noord-Holland's queue that can be data centres
    nonfirm_year: int = SNAPSHOT_YEAR + T_FLEX          # 2028: earliest time-bound connection
    battery_take: float = BATTERY_TAKE                  # share of time-bound headroom that goes to batteries
    nh_cap_mw: float | None = 550.0                     # Noord-Holland permit cap
    hyperscale_blocked: float = 0.0                     # share of uncongested queue MW blocked by the hyperscale rule
    ramp_yr: int = 3
    block_mw: float = 50.0
    existing_ramps: bool = True                          # existing fleet grows into its unused contracts
    unused_mw: tuple[float, float] = (500.0, 1200.0)     # contracted but unused MW of the existing fleet, per draw
    first_year_growth: float = CBS_GROWTH_2025           # existing-fleet growth 2025 -> 2026
    inflow_mw_yr: float = 0.0                            # new data-centre requests per year after 2026
    relief_shift: int = 0                                # years added to every relief year
    n_draws: int = 10_000
    seed: int = 20261130


ASSUMPTIONS = pd.DataFrame([
    ("2025 data-centre use", "5.664 TWh", "SOURCED", "CBS news 2026/47 (provisional)", ""),
    ("Contracted but unused MW of the existing fleet", "U(0.5, 1.2) GW per draw", "WORKING",
     "Mukunda's earlier study 0.5-1.2 GW. Check: 647 MW / Ember 44% = 1.47 GW contracted, 0.82 GW unused", "2.1 GW (TenneT NH study) / 3.0 GW (national, working)"),
    ("Existing-fleet growth 2025 to 2026", "12%", "CALIBRATED", "CBS: +12% in 2025, from sites already connected", "6% (slow) / 20% (fast)"),
    ("National data-centre queue", "15 GW", "SOURCED", "NOS / Nieuwsuur, 15 Oct 2026, figures from the grid operators", "11.6 GW (TenneT only)"),
    ("Data-centre share of congested-area queue", f"{DC_SHARE:.3f}", "DERIVED", "15 / (34.2 TenneT + 10.0 DSO) GW", ""),
    ("Congested-area queues and relief years", "7 areas, 7.9 GW, 2034-36", "SOURCED", "TenneT capacity map, 20 Nov 2026", "relief +2 yr"),
    ("Build chance", "Beta, a+b = 2, mean fitted", "CALIBRATED", "TenneT 2025 clean-up: 37 GW removed (Nov 2025, as reported by Solar Magazine 7 Nov 2025) / (37 + 35.0 GW left at end-2025, Netbeheer NL Stand van de Uitvoering H1 2026 p.17) = 51.4% of demand MW. Queue on 1 Sep 2025: 38.0 GW (Netbeheer NL, Sep 2025)", "a+b = 1 / 8; target 49.3% (v2) / 56.2%"),
    ("Realistic-chance cut", "U(0.15, 0.35) per draw", "WORKING", "screening model base 0.25", "fixed 0.15 / 0.35"),
    ("Decay of build chance while waiting", "U(4%, 12%) per draw", "WORKING", "working value 8%; regional queue cancels 7.9%/yr", "fixed 4% / 8% / 12%"),
    ("Utilisation of contracted MW", "U(0.44, 0.80) per draw", "WORKING", "Ember 44% (2024 EU average) as floor", "fixed 0.44 / 0.80"),
    ("Data-centre share of the 7 congested areas' queue", "34% (national share)", "WORKING", "Noord-Holland: 28 requests averaging 107 MW (Mukunda's earlier study), data-centre sized", "50% / 70%, raised through Noord-Holland first (max 90% there)"),
    ("Queue outside the 7 areas", "no connection date assumed", "WORKING", "mostly regional DSO queues, also congested (Netbeheer NL: 15,498 requests, 10.0 GW waiting, H1 2026). Eemshaven: only sourced projects count; none with MW and date found yet (RVO: Oostpolder 380 kV in development, no date)", "connects after 2-6 yr"),
    ("Time-bound headroom for data centres", f"{H_1314 * (1 - BATTERY_TAKE):,.0f} MW from 2028", "DERIVED", "TenneT TDTR 2025 in 7 areas (2.4 GW) x (1 - 66% batteries)", "0% / 100% batteries"),
    ("Noord-Holland permit cap", "550 MW", "SOURCED", "Netbeheer NL BR-2026-2283", "no cap"),
    ("Hyperscale location rule", "0% of queue blocked", "WORKING", "rule dates from 2022, queue is 2026, so most requests already comply", "25%"),
    ("Ramp of new sites to full use", "3 yr linear", "WORKING", "no public figure", "2 / 5 yr"),
    ("Site block size", "50 MW", "WORKING", "between colo sites and the 70 MW hyperscale line", "100 MW"),
    ("New requests after 2026", "none (closed queue)", "WORKING", "", f"net {NET_INFLOW_MW_YR:,.0f} / gross {GROSS_INFLOW_MW_YR:,.0f} MW per yr (Netbeheer NL, Stand van de Uitvoering, end-2022 to mid-2026, x DC share)"),
], columns=["input", "value", "status", "source", "sweep"])


# Sourced Eemshaven data-centre projects (name, MW contracted, energisation year, source). Only projects with a
# public MW figure and date go here. None found yet (search 1 Dec 2026).
EEMSHAVEN_PROJECTS: list[tuple[str, float, int, str]] = []


# ------------------------------------------------------------------ calibration
def fit_beta_mean(p_star: float, target: float = NL_EXIT_SHARE, conc: float = CONCENTRATION) -> float:
    """Beta mean m such that P(build chance < p_star) = target, with a = m*conc, b = (1-m)*conc."""
    f = lambda m: stats.beta.cdf(p_star, m * conc, (1 - m) * conc) - target
    return float(optimize.brentq(f, 1e-4, 1 - 1e-4))


# ------------------------------------------------------------------ existing fleet
def existing_load(unused_mw: np.ndarray, util: np.ndarray, g1: float, ramps: bool = True) -> np.ndarray:
    """Average load (MW) of the 2025 fleet per draw x year.

    Contracted MW = 2025 load + unused MW. Utilisation moves from 2025 load / contracted towards the drawn
    utilisation (never down). The gap closes exponentially at a rate set so that year one adds g1 x 2025 load.
    If the whole gap is smaller than that, it closes in year one.
    """
    n = len(util)
    if not ramps:
        return np.full((n, len(YEARS)), L25_MW)
    contracted = L25_MW + unused_mw
    gap = np.maximum(contracted * util - L25_MW, 0.0)                       # MW still to come
    step = g1 * L25_MW
    with np.errstate(divide="ignore", invalid="ignore"):
        k = np.where(gap > step, -np.log1p(-step / np.where(gap > 0, gap, 1.0)), np.inf)
    t = (YEARS - 2025)[None, :]
    kk = np.where(np.isinf(k), 0.0, k)[:, None]
    filled = np.where(np.isinf(k)[:, None], (t >= 1).astype(float), 1 - np.exp(-kk * t))
    return L25_MW + gap[:, None] * filled


# ------------------------------------------------------------------ queue
def queue_blocks(p: Params) -> pd.DataFrame:
    """One row per block of queued data-centre MW: area, MW, request year, relief year, non-firm headroom."""
    snap = pd.read_csv(ROOT / "data" / "raw" / "reused" / "capaciteitskaart_tennet_afname_2026-11-20.csv")
    snap = snap.dropna(subset=["demand_queue_mw", "demand_alleviation_year"])
    shares = congested_shares(snap, p)
    areas = [dict(area=a.area, mw=a.demand_queue_mw * shares[a.area], congested=True, hub=False,
                  relief=int(a.demand_alleviation_year) + p.relief_shift,
                  nonfirm_mw=TDTR_2025_MW.get(a.area, 0) * (1 - p.battery_take)) for _, a in snap.iterrows()]
    cong = sum(r["mw"] for r in areas)
    rest = max(p.queue_mw - cong, 0.0)
    areas.append(dict(area="Outside the 7 areas", mw=rest, congested=False, hub=False, relief=0, nonfirm_mw=0.0))
    for name, mw, year, _src in EEMSHAVEN_PROJECTS:
        areas.append(dict(area=f"Eemshaven: {name}", mw=mw, congested=False, hub=True, relief=year, nonfirm_mw=0.0))
    total = sum(r["mw"] for r in areas)
    out = []
    for arrive in [SNAPSHOT_YEAR] + (list(range(SNAPSHOT_YEAR + 1, YEARS[-1] + 1)) if p.inflow_mw_yr > 0 else []):
        for r in areas:
            mw = r["mw"] if arrive == SNAPSHOT_YEAR else p.inflow_mw_yr * r["mw"] / total
            if not r["congested"]:
                mw *= 1 - p.hyperscale_blocked
            if mw <= 0:
                continue
            n = max(int(np.ceil(mw / p.block_mw)), 1)
            out += [dict(r, mw=mw / n, arrive=arrive)] * n
    return pd.DataFrame(out)


def congested_shares(snap: pd.DataFrame, p: Params) -> dict[str, float]:
    """Data-centre share of each congested area's queue so the total share is `congested_dc_share`.

    Every area starts at the national share. Any extra goes to Noord-Holland first (up to `nh_max_share`),
    then to the other areas in proportion to their queues.
    """
    base = DC_SHARE
    q = snap.set_index("area").demand_queue_mw
    target = p.congested_dc_share * q.sum()
    shares = {a: base for a in q.index}
    if p.congested_dc_share <= base:
        return {a: p.congested_dc_share for a in q.index}
    nh = q.get("Noord-Holland", 0.0)
    others = q.sum() - nh
    shares["Noord-Holland"] = min(p.nh_max_share, (target - base * others) / nh)
    rest = target - shares["Noord-Holland"] * nh
    for a in q.index:
        if a != "Noord-Holland":
            shares[a] = rest / others
    return shares


# ------------------------------------------------------------------ simulation
def _ramp(age: np.ndarray, ramp_yr: int) -> np.ndarray:
    """Share of full use reached `age` years after connection (connection year counts as year 1)."""
    return np.clip((age + 1) / ramp_yr, 0.0, 1.0) * (age >= 0)


def _cap_in_order(mw: np.ndarray, ok: np.ndarray, cap: float, order: np.ndarray) -> np.ndarray:
    """Keep blocks (in random `order` per draw) while their cumulative MW stays within `cap`."""
    take = np.take_along_axis(ok * mw, order, axis=1)
    keep_sorted = np.cumsum(take, axis=1) <= cap + 1e-9
    keep = np.empty_like(keep_sorted)
    np.put_along_axis(keep, order, keep_sorted, axis=1)
    return ok & keep


def _cap_per_year(conn: np.ndarray, sel: np.ndarray, mw: np.ndarray, cap: float, order: np.ndarray) -> np.ndarray:
    """Delay selected blocks so that at most `cap` MW connect in any year. Blocks queue by their own year, then in
    random `order`. A block that does not fit moves to the first later year with room."""
    n, k = conn.shape
    mw = np.broadcast_to(mw, (n, k))
    y0, span = int(YEARS[0]), 60
    used = np.zeros((n, span))
    key = np.where(sel, conn, np.inf) + np.argsort(order, axis=1) / (k + 1)
    out = conn.astype(float).copy()
    rows = np.arange(n)
    for j in np.argsort(key, axis=1).T:
        s, c, m_ = sel[rows, j], conn[rows, j], mw[rows, j]
        if not s.any():
            continue
        yrs = y0 + np.arange(span)[None, :]
        room = (used + m_[:, None] <= cap + 1e-9) & (yrs >= np.minimum(c, y0 + span - 1)[:, None])
        first = np.argmax(room, axis=1)
        ok = s & room[rows, first]
        used[rows[ok], first[ok]] += m_[ok]
        out[rows[s], j[s]] = np.where(ok[s], y0 + first[s], 10_000)
    return out


def simulate(p: Params = Params()) -> dict[str, np.ndarray]:
    """Monte Carlo draws. Returns energy (TWh) and load (MW) per draw x year, plus built MW and draws."""
    rng = np.random.default_rng(p.seed)
    q = queue_blocks(p)
    n, k = p.n_draws, len(q)
    mw = q.mw.to_numpy()[None, :]

    # per-draw uncertainty
    grid = np.linspace(*p.p_star, 41)
    means = np.array([fit_beta_mean(x, p.exit_target, p.conc) for x in grid])
    m = np.interp(rng.uniform(*p.p_star, n), grid, means)[:, None]
    util = rng.uniform(*p.util, n)[:, None]
    decay = rng.uniform(*p.decay, n)[:, None]
    unused = rng.uniform(*p.unused_mw, n)

    # per-block build chance and connection year
    chance = stats.beta.ppf(rng.uniform(size=(n, k)), m * p.conc, (1 - m) * p.conc)
    lead = np.maximum(np.rint(rng.uniform(p.lead_mid - p.lead_spread, p.lead_mid + p.lead_spread, (n, k))), 1)
    cong = q.congested.to_numpy()[None, :]
    hub = q.hub.to_numpy()[None, :]
    arrive = q.arrive.to_numpy()[None, :]
    never = 10_000
    outside = np.where(p.outside_connects, arrive + lead, never)
    conn = np.where(cong, np.maximum(q.relief.to_numpy()[None, :], arrive + lead),
                    np.where(hub, q.relief.to_numpy()[None, :], outside))

    # time-bound headroom: initial-queue blocks in a congested area that would build anyway connect early
    order = np.argsort(rng.uniform(size=(n, k)), axis=1)
    u_build = rng.uniform(size=(n, k))
    early = np.zeros((n, k), bool)
    for area, cap in q.groupby("area").nonfirm_mw.first().items():
        if cap <= 0:
            continue
        in_area = ((q.area == area) & (q.arrive == SNAPSHOT_YEAR)).to_numpy()[None, :]
        could = in_area & (u_build < chance * np.exp(-decay * (p.nonfirm_year - SNAPSHOT_YEAR)))
        early |= _cap_in_order(mw, could, cap, order)
    conn = np.where(early, p.nonfirm_year, conn)

    built = u_build < chance * np.exp(-decay * (conn - arrive))
    if p.nh_cap_mw is not None:
        nh = (q.area == "Noord-Holland").to_numpy()[None, :]
        built = (built & ~nh) | _cap_in_order(mw, built & nh, p.nh_cap_mw, order)

    if p.outside_cap_mw_yr is not None:
        conn = _cap_per_year(conn, built & ~cong & ~hub, mw, p.outside_cap_mw_yr, order)
    contracted = built * mw
    new_mw = np.stack([(contracted * _ramp(y - conn, p.ramp_yr)).sum(axis=1) for y in YEARS], axis=1) * util
    base_mw = existing_load(unused, util[:, 0], p.first_year_growth, p.existing_ramps)
    load_mw = base_mw + new_mw
    init = (q.arrive == SNAPSHOT_YEAR).to_numpy()[None, :]
    return dict(twh=load_mw * H_PER_YR / 1e6, mw=load_mw, existing_mw=base_mw, new_mw=new_mw,
                built_mw=contracted.sum(axis=1),
                built_share=(contracted * init).sum(axis=1) / (mw * init).sum(),
                connected_2030_share=(contracted * init * (conn <= 2030)).sum(axis=1) / (mw * init).sum(),
                util=util[:, 0], decay=decay[:, 0], mean=m[:, 0])


def _cols(arr: np.ndarray) -> dict:
    cols = {int(y): arr[:, i] for i, y in enumerate(YEARS)}
    cols["DY2029-30"] = 0.25 * cols[2029] + 0.75 * cols[2030]
    return cols


def summarise(sim: dict[str, np.ndarray]) -> pd.DataFrame:
    """P10 / P50 / P90 and mean of energy and load per calendar year, plus delivery year 2029-30."""
    rows = []
    for name in ("twh", "mw", "existing_mw", "new_mw"):
        for yr, v in _cols(sim[name]).items():
            rows.append(dict(year=yr, metric=name, p10=np.percentile(v, 10), p50=np.percentile(v, 50),
                             p90=np.percentile(v, 90), mean=v.mean()))
    return pd.DataFrame(rows)


# ------------------------------------------------------------------ MVZ comparison
def mvz_dc() -> pd.DataFrame:
    """MVZ 2026 'Datacenters' (Netbeheer NL category Datacenters & ICT), TWh, with 2029 and DY2029-30 interpolated."""
    d = pd.read_csv(PROCESSED / "mvz2026_demand_by_sector.csv")
    d = d[d.sector == "Datacenters"].pivot_table(index="year", columns="scenario", values="twh")
    d = d.drop(columns="ref").drop(index=2025)
    d.loc[2029] = (d.loc[2028] + d.loc[2030]) / 2
    d.loc["DY2029-30"] = 0.25 * d.loc[2029] + 0.75 * d.loc[2030]
    return d


MVZ_REF_2025 = 8.5   # SOURCED: MVZ 2026 dataset, reference 2025, Datacenters


GROWTH_NOTE = ("Growth basis: growth from each source's own 2025 base (MVZ 8.5 TWh, CBS 5.66 TWh). "
               "It attributes all growth in the MVZ 'Datacenters & ICT' category to data centres.")


def compare_mvz(sim: dict[str, np.ndarray]) -> pd.DataFrame:
    """Model vs MVZ. Growth basis is primary, level basis secondary. Percentile = share of draws below MVZ."""
    mvz = mvz_dc()
    cols = _cols(sim["twh"])
    rows = []
    for y in (2028, 2030, "DY2029-30", 2033, 2035):
        v = cols[y]
        g = v - CBS_2025_TWH
        r = dict(year=y, model_growth_p10=np.percentile(g, 10), model_growth_p50=np.percentile(g, 50),
                 model_growth_p90=np.percentile(g, 90))
        for s in ("low", "high"):
            gm = mvz.loc[y, s] - MVZ_REF_2025
            r[f"mvz_{s}_growth"] = gm
            r[f"mvz_{s}_growth_pct"] = float((g < gm).mean() * 100)
            r[f"gap_to_mvz_{s}_growth_mw_p50"] = (gm - np.percentile(g, 50)) * 1e6 / H_PER_YR
        r.update(model_level_p10=np.percentile(v, 10), model_level_p50=np.percentile(v, 50),
                 model_level_p90=np.percentile(v, 90))
        for s in ("low", "high"):
            r[f"mvz_{s}_level"] = mvz.loc[y, s]
            r[f"mvz_{s}_level_pct"] = float((v < mvz.loc[y, s]).mean() * 100)
        rows.append(r)
    return pd.DataFrame(rows).assign(note=GROWTH_NOTE)


def implied_build_rate(queue_mw: float = 1000 * DC_QUEUE_GW_NL) -> pd.DataFrame:
    """Share of the 15 GW queue that must be built and running to give the MVZ growth from 2025.

    MW needed = growth (TWh) / (8.76 x utilisation). Growth basis, see GROWTH_NOTE. This ignores growth of the
    existing fleet, so it is an upper bound on the queue share the MVZ needs.
    """
    mvz = mvz_dc()
    rows = []
    for scen in ("low", "high"):
        for y in (2028, 2030, 2033, 2035):
            g = mvz.loc[y, scen] - MVZ_REF_2025
            for u in (0.44, 0.60, 0.80):
                need = g * 1e6 / (H_PER_YR * u)
                rows.append(dict(scenario=scen, year=y, growth_twh=g, util=u, mw_running=need,
                                 share_of_queue=need / queue_mw))
    return pd.DataFrame(rows)


# ------------------------------------------------------------------ MW that must be running by 2030
def required_running(sim: dict[str, np.ndarray], year: int | str = 2030) -> pd.DataFrame:
    """New data-centre load (beyond the existing fleet's contracted pool) that must run for each MVZ path to hold.

    Growth basis. Average MW = (MVZ growth - existing-fleet growth) x 1e6 / 8760, per draw. Contracted MW divides
    by the draw's utilisation. Also shows what the base model connects by then (time-bound headroom only).
    """
    mvz = mvz_dc()
    c_exist = _cols(sim["existing_mw"])[year] - L25_MW
    c_new = _cols(sim["new_mw"])[year]
    rows = []
    for scen in ("low", "high"):
        need_avg = (mvz.loc[year, scen] - MVZ_REF_2025) * 1e6 / H_PER_YR - c_exist
        need_con = need_avg / sim["util"]
        for name, v in (("avg_mw", need_avg), ("contracted_mw", need_con)):
            rows.append(dict(year=year, scenario=scen, metric=name, p10=np.percentile(v, 10), p50=np.percentile(v, 50),
                             p90=np.percentile(v, 90)))
    for name, v in (("model base: time-bound headroom sites", c_new), ("existing-fleet growth since 2025", c_exist)):
        rows.append(dict(year=year, scenario=name, metric="avg_mw", p10=np.percentile(v, 10),
                         p50=np.percentile(v, 50), p90=np.percentile(v, 90)))
    return pd.DataFrame(rows)


# ------------------------------------------------------------------ lead time break-even
def lead_time_scan(base: Params, leads=np.arange(2.0, 6.01, 0.5), n_draws: int = 4000) -> pd.DataFrame:
    rows = []
    for L in leads:
        c = _cols(simulate(replace(base, outside_connects=True, lead_mid=float(L), n_draws=n_draws))["twh"])
        rows.append(dict(lead_mid_yr=L, p50_2030=np.percentile(c[2030], 50),
                         p50_dy2029_30=np.percentile(c["DY2029-30"], 50)))
    return pd.DataFrame(rows)


def breakeven_lead(scan: pd.DataFrame, target_twh: float, col: str = "p50_2030") -> float | None:
    """Mean lead time at which the model P50 equals `target_twh` (linear interpolation; P50 falls with lead)."""
    x, y = scan.lead_mid_yr.to_numpy(), scan[col].to_numpy()
    if target_twh > y.max() or target_twh < y.min():
        return None
    i = np.where((y[:-1] >= target_twh) & (y[1:] <= target_twh))[0][0]
    return float(x[i] + (y[i] - target_twh) * (x[i + 1] - x[i]) / (y[i] - y[i + 1]))


def share_lead_grid(base: Params, shares=(DC_SHARE, 0.5, 0.7), leads=np.arange(2.0, 6.01, 0.5),
                    n_draws: int = 3000) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Joint condition: data-centre share of the congested queue x lead time outside congestion.

    Returns the grid of 2030 P50 growth (TWh) and, per share, the lead time at which 2030 P50 growth equals
    MVZ low growth (7.4 TWh), on the growth basis.
    """
    target = mvz_dc().loc[2030, "low"] - MVZ_REF_2025
    rows = []
    for sh in shares:
        for L in leads:
            c = _cols(simulate(replace(base, outside_connects=True, congested_dc_share=float(sh), lead_mid=float(L),
                                       n_draws=n_draws))["twh"])
            rows.append(dict(congested_dc_share=sh, lead_mid_yr=L, p50_growth_2030=np.percentile(c[2030], 50) - CBS_2025_TWH,
                             p50_growth_dy2029_30=np.percentile(c["DY2029-30"], 50) - CBS_2025_TWH,
                             p50_growth_2035=np.percentile(c[2035], 50) - CBS_2025_TWH))
    grid = pd.DataFrame(rows)
    th = []
    for sh, g in grid.groupby("congested_dc_share"):
        scan = g.rename(columns={"p50_growth_2030": "p50_2030"})
        th.append(dict(congested_dc_share=sh, threshold_lead_yr=breakeven_lead(scan, target),
                       p50_growth_2030_at_base_lead=float(g.loc[g.lead_mid_yr == base.lead_mid, "p50_growth_2030"].iloc[0]),
                       p50_growth_2035_at_base_lead=float(g.loc[g.lead_mid_yr == base.lead_mid, "p50_growth_2035"].iloc[0])))
    return grid, pd.DataFrame(th)


# ------------------------------------------------------------------ sweeps
SWEEPS: list[tuple[str, dict]] = [
    ("Existing fleet flat (v1 base)", dict(existing_ramps=False)),
    ("Existing fleet slow ramp (6% in year one)", dict(first_year_growth=0.06)),
    ("Existing fleet fast ramp (20% in year one)", dict(first_year_growth=0.20)),
    ("Unused pool 2.1 GW (TenneT NH study)", dict(unused_mw=(NH_CONTRACTED_UNUSED_MW, NH_CONTRACTED_UNUSED_MW))),
    ("Contracted capacity 4 GW in 2026 (base utilisation)", dict(unused_mw=(4000.0 - L25_MW, 4000.0 - L25_MW))),
    ("Contracted capacity 4 GW in 2026 + 36-51% used share", dict(unused_mw=(4000.0 - L25_MW, 4000.0 - L25_MW), util=(0.36, 0.51))),
    ("Outside queue connects after 5 yr", dict(outside_connects=True)),
    ("Outside queue connects after 2 yr", dict(outside_connects=True, lead_mid=2.0)),
    ("Outside queue connects after 3 yr", dict(outside_connects=True, lead_mid=3.0)),
    ("Outside queue connects after 4 yr", dict(outside_connects=True, lead_mid=4.0)),
    ("Outside queue connects after 6 yr", dict(outside_connects=True, lead_mid=6.0)),
    ("Congested-area DC share 50%", dict(congested_dc_share=0.5)),
    ("Congested-area DC share 70%", dict(congested_dc_share=0.7)),
    ("Open queue, net 2022-26 rate", dict(inflow_mw_yr=NET_INFLOW_MW_YR)),
    ("Open queue, gross 2022-26 rate", dict(inflow_mw_yr=GROSS_INFLOW_MW_YR)),
    ("Realistic-chance cut fixed 0.15", dict(p_star=(0.15, 0.15))),
    ("Realistic-chance cut fixed 0.35", dict(p_star=(0.35, 0.35))),
    ("Decay fixed 4%/yr", dict(decay=(0.04, 0.04))),
    ("Decay fixed 8%/yr (working value)", dict(decay=(0.08, 0.08))),
    ("Decay fixed 12%/yr", dict(decay=(0.12, 0.12))),
    ("Utilisation fixed 0.44", dict(util=(0.44, 0.44))),
    ("Utilisation fixed 0.80", dict(util=(0.80, 0.80))),
    ("Queue 11.6 GW (TenneT only)", dict(queue_mw=QUEUE_TOTAL_MW)),
    ("Seriousness spread a+b = 1", dict(conc=1.0)),
    ("Seriousness spread a+b = 8", dict(conc=8.0)),
    ("Clean-up target 56% (end-2024 base)", dict(exit_target=NL_EXIT_SHARE_ALT)),
    ("Clean-up target 49% (v2 base, 38 GW read as left)", dict(exit_target=NL_EXIT_SHARE_V2)),
    ("Relief years +2", dict(relief_shift=2)),
    ("No time-bound headroom for DCs", dict(battery_take=1.0)),
    ("All time-bound headroom to DCs", dict(battery_take=0.0)),
    ("No Noord-Holland permit cap", dict(nh_cap_mw=None)),
    ("Hyperscale rule blocks 25%", dict(hyperscale_blocked=0.25)),
    ("Ramp 2 yr", dict(ramp_yr=2)),
    ("Ramp 5 yr", dict(ramp_yr=5)),
    ("Blocks of 100 MW", dict(block_mw=100.0)),
]


def run_sweeps(base: Params, n_draws: int = 4000) -> pd.DataFrame:
    rows = []
    for label, over in [("Base", {})] + SWEEPS:
        c = _cols(simulate(replace(base, n_draws=n_draws, **over))["twh"])
        rows.append(dict(case=label, **{f"p50_{y}": np.percentile(c[y], 50) for y in (2026, 2030, "DY2029-30", 2033, 2034, 2035)},
                         p10_2035=np.percentile(c[2035], 10), p90_2035=np.percentile(c[2035], 90)))
    return pd.DataFrame(rows)


# ------------------------------------------------------------------ figure
def fan_chart(sim: dict[str, np.ndarray], path: Path) -> None:
    """Static PNGs for the checkpoint report, growth basis (primary) and level basis. Dashboard uses Plotly."""
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    mvz = mvz_dc()
    yrs = [2025, 2028, 2030, 2033, 2035]
    fig, axes = plt.subplots(1, 2, figsize=(12, 4.6), dpi=150)
    for ax, basis in zip(axes, ("growth", "level")):
        off_m = CBS_2025_TWH if basis == "growth" else 0.0
        off_v = MVZ_REF_2025 if basis == "growth" else 0.0
        q = {k: np.percentile(sim["twh"], k, axis=0) - off_m for k in (10, 25, 50, 75, 90)}
        ax.fill_between(YEARS, q[10], q[90], color="#0072B2", alpha=0.18, label="Model P10-P90")
        ax.fill_between(YEARS, q[25], q[75], color="#0072B2", alpha=0.30, label="Model P25-P75")
        ax.plot(YEARS, q[50], color="#0072B2", lw=2, label="Model P50")
        for scen, col, mk in (("high", "#D55E00", "s"), ("low", "#E69F00", "o")):
            vals = [MVZ_REF_2025] + [mvz.loc[y, scen] for y in yrs[1:]]
            ax.plot(yrs, np.array(vals) - off_v, color=col, marker=mk, lw=1.5, label=f"MVZ 2026 {scen}")
        ax.scatter([2024, 2025], np.array([CBS_2024_TWH, CBS_2025_TWH]) - off_m, color="black", zorder=5, label="CBS actual")
        ax.set_xlabel("Year")
        ax.grid(alpha=0.3)
        if basis == "growth":
            ax.set_ylabel("Growth from own 2025 base (TWh per year)")
            ax.set_title("Primary: growth from 2025\n(MVZ 'Datacenters & ICT' growth counted as data centres)", fontsize=10)
        else:
            ax.set_ylabel("Data-centre electricity use (TWh per year)")
            ax.set_title("Secondary: levels\n(MVZ includes ICT, CBS counts data centres only)", fontsize=10)
        ax.legend(fontsize=7, loc="upper left")
    fig.tight_layout()
    path.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(path)
    plt.close(fig)


# ------------------------------------------------------------------ main
def main() -> None:
    RESULTS.mkdir(exist_ok=True)
    base = Params()
    sim = simulate(base)
    summ = summarise(sim)
    summ.to_csv(RESULTS / "dc_demand_summary.csv", index=False)
    comp = compare_mvz(sim)
    comp.to_csv(RESULTS / "dc_mvz_comparison.csv", index=False)
    implied_build_rate().to_csv(RESULTS / "dc_implied_build_rate.csv", index=False)
    pd.concat([required_running(sim, 2030), required_running(sim, "DY2029-30")]).to_csv(
        RESULTS / "dc_required_running_2030.csv", index=False)
    np.savez_compressed(RESULTS / "dc_draws.npz", twh=sim["twh"].astype(np.float32), years=YEARS, util=sim["util"])
    scan = lead_time_scan(base)
    mvz = mvz_dc()
    scan.attrs = {}
    be = dict(growth_2030=breakeven_lead(scan, CBS_2025_TWH + mvz.loc[2030, "low"] - MVZ_REF_2025),
              level_2030=breakeven_lead(scan, mvz.loc[2030, "low"]))
    scan.assign(breakeven_growth_basis=be["growth_2030"], breakeven_level_basis=be["level_2030"]).to_csv(
        RESULTS / "dc_lead_time_scan.csv", index=False)
    grid, th = share_lead_grid(base)
    grid.to_csv(RESULTS / "dc_share_lead_grid.csv", index=False)
    th.to_csv(RESULTS / "dc_share_lead_threshold.csv", index=False)
    run_sweeps(base).to_csv(RESULTS / "dc_demand_sweeps.csv", index=False)
    ASSUMPTIONS.to_csv(RESULTS / "dc_demand_assumptions.csv", index=False)
    fan_chart(sim, RESULTS / "figures" / "dc_fan_chart.png")
    t = summ[summ.metric == "twh"]
    print(t.round(2).to_string(index=False))
    print(comp.drop(columns="note").round(2).T.to_string())
    print(scan.round(2).to_string(index=False), be)
    print(f"built share of initial queue: mean {sim['built_share'].mean():.3f}")


if __name__ == "__main__":
    main()

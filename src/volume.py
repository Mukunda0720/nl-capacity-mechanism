"""Capacity need per data-centre draw, from TenneT's own missing-capacity runs (option 2 of the Phase 3 checkpoint).

Identity: flat load and perfectly firm capacity at the same node cancel in every hour, in any model, including the
coupled MVZ. MVZ 2026 footnote 20 defines the added "firm vermogen" as always available, with no outages or
maintenance, so it is perfectly firm. So 1 GW less flat data-centre demand = 1 GW less firm capacity needed.

Cases (MVZ 2026 table 4-4, high demand, 2030; unchanged by the October corrigendum):
- Only NL adds capacity: 3.7 GW firm reaches LOLE 4.0 h.
- Coordinated: Europe adds 12.8 GW abroad, NL adds 0.4 GW, LOLE 3.9 h.
2035 only-NL (15.1 GW) is from the June run (start LOLE 46.0 h, not the corrected 32.4 h) and the corrigendum
re-ran only the European variant, so 2035 is left out. 2033 has no run and is left out.

Growth basis: model draw growth since 2025 is compared with MVZ growth from its 8.5 TWh base. This attributes all
growth in the MVZ "Datacenters & ICT" category to data centres.

Run: python -m src.volume   (needs results/dc_draws.npz from python -m src.dc_demand)
"""
from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
RESULTS = ROOT / "results"
H = 8760.0
CBS_2025_TWH = 5.664
MVZ_REF_2025 = 8.5
BASE_GAP_2023_TWH = 1.1   # SOURCED sensitivity: 2023 CBS vs MVZ/Netbeheer base gap held constant (gives 15.4 TWh trigger)
ICT_SHARE_THIRD = 1.0 / 3.0  # WORKING sensitivity: 33% ICT share in MVZ growth (gives 9.8 TWh trigger)
MVZ_HIGH_TWH = {2030: 20.0, "DY2029-30": 0.25 * (15.9 + 20.0) / 2 + 0.75 * 20.0}   # 2029 interpolated
ONLY_NL_GW = 3.7          # SOURCED: MVZ 2026 table 4-4
COORD_NL_GW = 0.4         # SOURCED: MVZ 2026 table 4-4 (with 12.8 GW abroad)
GAPS_ASKED_GW = (0.39, 0.61, 0.87)


def load_draws() -> dict[str, np.ndarray]:
    d = np.load(RESULTS / "dc_draws.npz")
    years = list(d["years"])
    twh = d["twh"].astype(float)
    out = {y: twh[:, years.index(y)] for y in years}
    out["DY2029-30"] = 0.25 * out[2029] + 0.75 * out[2030]
    return out


MVZ_LOW_TWH = {2030: 15.9, "DY2029-30": 0.25 * (8.5 + 15.9) / 2 + 0.75 * 15.9}      # 2029 interpolated


def gap_gw(draw_twh: np.ndarray, year, ict_share: float = 0.0) -> np.ndarray:
    """How far each draw sits below MVZ high, in GW of flat load (growth basis). Negative = above.

    ict_share: share of MVZ "Datacenters & ICT" growth that is not data centres (WORKING sweep 0 / 0.25). That part
    is assumed to happen anyway, so only the rest is compared with the data-centre draw.
    """
    mvz_growth = (MVZ_HIGH_TWH[year] - MVZ_REF_2025) * (1 - ict_share)
    return (mvz_growth - (draw_twh - CBS_2025_TWH)) * 1e6 / H / 1000


def threshold_mw(draw_twh: np.ndarray, year, ict_share: float = 0.0) -> np.ndarray:
    """Extra new data-centre load (average MW, running all year) a draw can take before the coordinated 0.4 GW
    comes back. Below this, the Netherlands' own share in TenneT's coordinated run is zero."""
    return (gap_gw(draw_twh, year, ict_share) - COORD_NL_GW) * 1000


def mvz_low_path_gw(year) -> float:
    """MVZ high system with the MVZ low data-centre path: GW of flat load less (exact by the identity)."""
    return (MVZ_HIGH_TWH[year] - MVZ_LOW_TWH[year]) * 1e6 / H / 1000


def need_only_nl(gap: np.ndarray, year) -> np.ndarray:
    """Firm GW NL must add alone. Calendar 2030 is the MVZ run; the delivery year carries 0.25 x 2029 demand."""
    base = ONLY_NL_GW - (MVZ_HIGH_TWH[2030] - MVZ_HIGH_TWH[year]) * 1e6 / H / 1000
    return np.maximum(base - gap, 0.0)


def need_coordinated(gap: np.ndarray) -> np.ndarray:
    """Firm GW NL must add in the coordinated run (Europe adds 12.8 GW). Zero once the gap covers the 0.4 GW."""
    return np.maximum(COORD_NL_GW - gap, 0.0)


def summary(draws: dict) -> pd.DataFrame:
    rows = []
    for y in (2030, "DY2029-30"):
        g = gap_gw(draws[y], y)
        for case, need in (("only NL", need_only_nl(g, y)), ("coordinated", need_coordinated(g))):
            rows.append(dict(year=y, case=case, gap_p10=np.percentile(g, 10), gap_p50=np.percentile(g, 50),
                             gap_p90=np.percentile(g, 90), need_at_mvz_high=need_only_nl(np.zeros(1), y)[0]
                             if case == "only NL" else COORD_NL_GW,
                             need_p10=np.percentile(need, 10), need_p50=np.percentile(need, 50),
                             need_p90=np.percentile(need, 90), need_mean=need.mean(),
                             share_draws_no_nl_need=float((need <= 0).mean()),
                             share_draws_gap_ge_0_4=float((g >= COORD_NL_GW).mean())))
    return pd.DataFrame(rows)


def question5() -> pd.DataFrame:
    rows = []
    for x in GAPS_ASKED_GW:
        g = np.array([x])
        n_nl = need_only_nl(g, "DY2029-30")[0]
        n0 = need_only_nl(np.zeros(1), "DY2029-30")[0]
        rows.append(dict(gap_gw=x, only_nl_need_gw=n_nl, only_nl_share_gone=1 - n_nl / n0,
                         coordinated_need_gw=need_coordinated(g)[0],
                         coordinated_share_gone=1 - need_coordinated(g)[0] / COORD_NL_GW))
    return pd.DataFrame(rows)


def per_draw(draws: dict) -> pd.DataFrame:
    """Saved for Phase 4: one row per data-centre draw, delivery year 2029-30 (plus the 2030 gap and ICT variant)."""
    y = "DY2029-30"
    g = gap_gw(draws[y], y)
    return pd.DataFrame(dict(draw=np.arange(len(g)), dc_twh=draws[y], gap_gw=g, gap_gw_ict25=gap_gw(draws[y], y, 0.25),
                             gap_2030_gw=gap_gw(draws[2030], 2030), dc_2030_twh=draws[2030],
                             need_only_nl_gw=need_only_nl(g, y), need_coordinated_gw=need_coordinated(g)))


def thresholds(draws: dict) -> pd.DataFrame:
    rows = []
    for y in (2030, "DY2029-30"):
        for ict in (0.0, 0.25):
            x = threshold_mw(draws[y], y, ict)
            rows.append(dict(year=y, ict_share=ict, x_p10=np.percentile(x, 10), x_p50=np.percentile(x, 50),
                             x_p90=np.percentile(x, 90), share_draws_x_below_0=float((x < 0).mean())))
    return pd.DataFrame(rows)


def main() -> None:
    d = load_draws()
    s = summary(d)
    s.to_csv(RESULTS / "volume_summary.csv", index=False)
    q = question5()
    q.to_csv(RESULTS / "volume_question5.csv", index=False)
    per_draw(d).to_csv(RESULTS / "volume_draws_dy2029_30.csv.gz", index=False)
    t = thresholds(d)
    t.to_csv(RESULTS / "volume_threshold_x.csv", index=False)
    print(t.round(0).to_string(index=False))
    print(s.round(3).to_string(index=False))
    print(q.round(3).to_string(index=False))


if __name__ == "__main__":
    main()

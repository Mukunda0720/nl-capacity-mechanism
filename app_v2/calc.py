"""Small derived numbers and results readers for the dashboard. All inputs are precomputed results."""
from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd
import streamlit as st

from src import dashboard_model as dm
from src import volume as vol

RES = Path(__file__).resolve().parents[1] / "results"
CBS_2025 = vol.CBS_2025_TWH      # TWh, CBS StatLine
MVZ_REF_2025 = vol.MVZ_REF_2025  # TWh, MVZ 2026 reference year


@st.cache_data(show_spinner=False)
def _csv(name: str, mtime: float) -> pd.DataFrame:
    return pd.read_csv(RES / name)


def csv(name: str) -> pd.DataFrame:
    """A results file, read again when it changes on disk."""
    return _csv(name, (RES / name).stat().st_mtime)


def dd_cross_border(ipc: float, bid_rule: str, bids: str) -> pd.DataFrame:
    d = csv("dd_cross_border.csv")
    return d[(d.ipc == ipc) & (d.bid_rule == bid_rule) & (d.bids == bids)]


def dd_regulatory(case: str, ipc: float, bid_rule: str) -> pd.DataFrame:
    d = csv("dd_regulatory.csv")
    return d[(d.ipc == ipc) & (d.case == case) & (d.bid_rule == bid_rule)]


def x_row(year: str, ict: float) -> pd.Series:
    x = dm.threshold_x()
    return x[(x.year == year) & (x.ict_share == ict)].iloc[0]


def x_range(year: str = "2030") -> tuple[float, float]:
    """Threshold X, P50 at ICT share 25% and 0%."""
    return float(x_row(year, 0.25).x_p50), float(x_row(year, 0.0).x_p50)


@st.cache_data(show_spinner=False)
def need_curves(year: str, ict: float) -> pd.DataFrame:
    """P50 Dutch need (GW) in both cases against extra new data-centre load, over all 10,000 draws."""
    d = dm.draws()
    twh = (d.dc_twh if year == "DY2029-30" else d.dc_2030_twh).to_numpy()
    yk = 2030 if year == "2030" else year
    base = vol.gap_gw(twh, yk, ict)
    rows = []
    for extra in range(0, 1001, 25):
        g = base - extra / 1000
        rows.append(dict(extra_mw=extra, only_nl=float(np.median(vol.need_only_nl(g, yk))),
                         coordinated=float(np.median(vol.need_coordinated(g)))))
    return pd.DataFrame(rows)


def sector_allocation_df(cost_meur: float, dc_twh: float) -> pd.DataFrame:
    """Systemic cost allocation across sectors (share 0..1 and EUR M/yr) for R0-R3 and Planned (90/10)."""
    r0 = dm.shares("R0 per kWh", dc_twh)
    r3 = dm.shares("R3", dc_twh)
    r2 = dm.shares("R2 combined", dc_twh)
    r2_nl = dm.shares("R2 NL single node", dc_twh)
    planned = {g: 0.9 * r2[g] + 0.1 * r0[g] for g in dm.GROUPS}

    rule_map = [
        ("R0 per kWh", r0),
        ("R3", r3),
        ("R2 combined", r2),
        ("Planned (90% R2 + 10% R0)", planned),
        ("R2 NL single node", r2_nl),
    ]
    rows = []
    for rule_name, sh in rule_map:
        for sector in dm.GROUPS:
            share = float(sh[sector])
            rows.append(dict(
                rule=rule_name,
                sector=sector,
                share=share,
                cost_meur=share * float(cost_meur),
            ))
    return pd.DataFrame(rows, columns=["rule", "sector", "share", "cost_meur"])


def peak_signal_distortion_df() -> pd.DataFrame:
    """Dimensionless peak scarcity price signal retained (%) and blunted (%) under ACM windows (R3) vs R2 combined."""
    df = csv("v3_r1_nl_levers.csv").set_index("rule")
    r2 = df.loc["R2 combined"]
    r3 = df.loc["R3"]
    specs = [
        ("Smart EV charging (evening-avoiding)", "smart_ev"),
        ("Flexible heat pump (daytime-shifted)", "flexible_hp"),
        ("Storage dispatch (battery)", "battery"),
    ]
    rows = []
    for label, col in specs:
        retained = float(r3[col]) / float(r2[col]) * 100.0
        rows.append(dict(
            flexibility=label,
            signal_retained_pct=retained,
            signal_blunted_pct=100.0 - retained,
        ))
    return pd.DataFrame(rows, columns=["flexibility", "signal_retained_pct", "signal_blunted_pct"])


def corrected_x(year: str, ict: float) -> float:
    """Threshold X (MW) for the back-test-corrected median draw. Negative: the need has already returned."""
    bt = csv("v3_backtest_corrected.csv").set_index("correction")
    scale = float(bt.loc["mean", "scale"])
    d = dm.draws()
    x = d.dc_2030_twh.to_numpy() if year == "2030" else d.dc_twh.to_numpy()
    yr = 2030 if year == "2030" else "DY2029-30"
    gap = float(np.median(vol.gap_gw(x * scale, yr, ict)))
    return (gap - vol.COORD_NL_GW) * 1000


def corrected_need_share(year: str, ict: float) -> float:
    """Share of back-test-corrected draws in which the coordinated need returns."""
    bt = csv("v3_backtest_corrected.csv").set_index("correction")
    tag = f"{'2030' if year == '2030' else 'DY2029-30'}_ict{int(ict * 100)}"
    return float(bt.loc["mean", f"share_need_{tag}"])

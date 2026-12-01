"""D2: back-test of the supply-curve bid rule against the Belgian CRM auctions.

Our Dutch supply curve prices an existing unit at  bid = FOM x (1 - r) / derating, with FOM from Elia's own
intermediate-price-cap technology list (workbook sheet 10.1) and r the share of fixed cost earned in the energy
market (WORKING, base 0.5, swept 0.25 to 0.75). New build bids net-CONE.

Belgium publishes what its existing units actually bid. If our rule is right, applying it to the Belgian selected
mix should give roughly the Belgian average bid of the capacity subject to the intermediate price cap. We do not
model the Belgian volume: the demand curve is set by ministerial decree and corrected for opt-outs, which we do
not have in usable form. So this is a test of the price rule only.

Sources (all Elia auction reports, published by Elia under Art. 7undecies par. 10 of the Belgian Electricity Act):
  Y-4 2029-30 (October 2025): section 3, 3.1, 3.2.2, 3.2.3.2
  Other auctions: data/processed/elia_crm_auctions.csv
Run: python -m src.backtest_belgium
"""
from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd

from src import procurement as pc

ROOT = Path(__file__).resolve().parents[1]
RESULTS = ROOT / "results"

# Y-4 2029-30, Elia auction report (SOURCED)
Y4 = dict(selected_mw=4689.57, avg_bid=27.33351, highest=74.30, avg_ipc_selected=25.38781, avg_nonipc_selected=32.33356,
          avg_ipc_submitted=25.40647, avg_nonipc_submitted=42.86225,
          new_build_selected_mw=179.02, new_build_submitted_mw=524.35, existing_selected_mw=4485.95)
# Selected volume by delivery-point technology, % of derated MW (section 3.2.3.2)
MIX = {"CCGT": 67.57, "OCGT": 11.36, "CHP": 7.14, "DSR": 5.09, "Large battery": 4.34, "Pump storage": 3.67,
       "Small storage": 0.49, "Waste": 0.23, "Diesel": 0.07, "Emergency generator": 0.05}
# Elia IPC technology list FOM, EUR/kW/yr (sheet 10.1), low / mid / high (SOURCED)
FOM = {"CCGT": (33.0, 35.0, 39.0), "OCGT": (20.0, 23.0, 29.0), "Large battery": (14.0, 20.0, 24.0),
       "DSR": (8.0, 13.0, 19.0)}
# Elia derating used in our 'elia' source: gas 1 - FOR, battery 0.32 (4 h), DSR 1
DERATE = {"CCGT": 1 - 0.055, "OCGT": 1 - 0.082, "Large battery": 0.32, "DSR": 1.0}


def rule_average(r: float, level: int = 1) -> float:
    """Volume-weighted bid of the mapped Belgian selected mix under our rule (kEUR per derated MW a year)."""
    w = {k: MIX[k] for k in FOM}
    bids = {k: FOM[k][level] * (1 - r) / DERATE[k] for k in FOM}
    return sum(w[k] * bids[k] for k in w) / sum(w.values())


def implied_r(target: float, level: int = 1) -> float:
    """r at which the rule's average equals the Belgian average of IPC-subject bids."""
    grid = np.linspace(0, 1, 100_001)
    vals = np.array([rule_average(r, level) for r in grid])
    return float(grid[np.argmin(np.abs(vals - target))])


def main() -> pd.DataFrame:
    rows = []
    for r in (0.25, 0.5, 0.75):
        for lvl, name in enumerate(("low", "mid", "high")):
            rows.append(dict(test="rule average bid, mapped mix", r_exist=r, fom=name, model=rule_average(r, lvl),
                             belgium=Y4["avg_ipc_selected"]))
    for lvl, name in enumerate(("low", "mid", "high")):
        rows.append(dict(test="implied r_exist", r_exist=implied_r(Y4["avg_ipc_selected"], lvl), fom=name,
                         model=np.nan, belgium=Y4["avg_ipc_selected"]))
    m = pc.Market()
    rows += [dict(test="new build bid (net-CONE) vs highest Belgian bid", r_exist=np.nan, fom="",
                  model=pc.net_cone(m), belgium=Y4["highest"]),
             dict(test="global cap (1.5 x net-CONE) vs highest Belgian bid", r_exist=np.nan, fom="",
                  model=pc.net_cone(m) * m.cap_factor, belgium=Y4["highest"]),
             dict(test="new-build share of selected MW", r_exist=np.nan, fom="", model=np.nan,
                  belgium=Y4["new_build_selected_mw"] / Y4["selected_mw"]),
             dict(test="new-build share of submitted MW", r_exist=np.nan, fom="", model=np.nan,
                  belgium=Y4["new_build_submitted_mw"] / (Y4["new_build_submitted_mw"] + 24.60 + Y4["existing_selected_mw"])),
             dict(test="mapped share of selected MW", r_exist=np.nan, fom="", model=np.nan,
                  belgium=sum(MIX[k] for k in FOM) / 100)]
    au = pd.read_csv(ROOT / "data" / "processed" / "elia_crm_auctions.csv")
    for _, a in au.iterrows():
        rows.append(dict(test=f"auction {a.auction} {a.delivery_period}", r_exist=np.nan, fom="", model=np.nan,
                         belgium=a.weighted_avg_eur_mw_yr / 1e3 if pd.notna(a.weighted_avg_eur_mw_yr) else np.nan,
                         selected_mw=a.selected_mw_derated))
    df = pd.DataFrame(rows)
    df.to_csv(RESULTS / "v3_backtest_belgium.csv", index=False)
    return df


if __name__ == "__main__":
    pd.set_option("display.width", 200)
    print(main().round(3).to_string(index=False))

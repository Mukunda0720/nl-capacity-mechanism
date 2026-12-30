"""How the trigger moves with the share of MVZ's data-centre growth that is other ICT.

MVZ 2026 publishes one demand line, "Datacenters". It has the same values as Netbeheer Nederland's "Datacenters & ICT",
and no public source splits it. The larger the ICT part, the smaller the growth left for data centres, so the lower the
CBS-measured use at which the coordinated Dutch missing capacity rises above zero:

    trigger(s) = CBS 2025 + (MVZ high 2030 - MVZ 2025) x (1 - s) - 0.4 GW x 8.76

Writes results/ict_split.csv. Run: python -m src.ict_split
"""
from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd

from src import volume as vol

RESULTS = Path(__file__).resolve().parents[1] / "results"
H = 8.76          # TWh per GW running all year
PBL_2030 = 15.6   # PBL KEV 2026, p. 112, TWh


def trigger_twh(share: float) -> float:
    growth = vol.MVZ_HIGH_TWH[2030] - vol.MVZ_REF_2025
    return vol.CBS_2025_TWH + growth * (1 - share) - vol.COORD_NL_GW * H


def ict_share_at(use_twh: float) -> float:
    """Share of other ICT above which a use of use_twh gives a Dutch need. Negative: it does at any share."""
    growth = vol.MVZ_HIGH_TWH[2030] - vol.MVZ_REF_2025
    return 1 - (use_twh - vol.CBS_2025_TWH + vol.COORD_NL_GW * H) / growth


def main() -> pd.DataFrame:
    scale = float(pd.read_csv(RESULTS / "v3_backtest_corrected.csv").set_index("correction").loc["mean", "scale"])
    floor = vol.load_draws()[2030]
    shares = sorted(set(np.round(np.arange(0, 0.501, 0.05), 2)) | {vol.ICT_SHARE_THIRD})
    rows = []
    for s in shares:
        t = trigger_twh(s)
        rows.append(dict(ict_share=s, trigger_twh=t, share_floor_above=float((floor > t).mean()),
                         share_corrected_above=float((floor * scale > t).mean()),
                         need_at_pbl_gw=max(0.0, (PBL_2030 - t) / H)))
    out = pd.DataFrame(rows)
    out.to_csv(RESULTS / "ict_split.csv", index=False)
    return out


if __name__ == "__main__":
    print(main().round(3).to_string())

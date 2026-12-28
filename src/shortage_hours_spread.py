"""Spread of simulated yearly shortage hours in TenneT MVZ 2026 (360 weather/outage years).

Shows that the 4-hour Dutch reliability standard is a long-run average, not a yearly cap: most simulated
years have zero shortages, while a tail of cold, still years has more than 30 shortage hours.

Covers:
  - 2030 Low demand (unaffected by TenneT's 9 Oct 2026 corrigendum DEN-26-041 v1.1)
  - 2030 High demand (unaffected by TenneT's 9 Oct 2026 corrigendum DEN-26-041 v1.1)
  - 2028 High demand (pre-corrigendum June 2026 CSV; TenneT corrected mean LOLE from 4.5 h to 2.8 h in
    October 2026 without reissuing the per-year CSV, so this row is explicitly flagged as pre_corrigendum)

Raw MVZ CSVs are not committed to git; if missing, the script skips cleanly.

Run: python -m src.shortage_hours_spread
"""
from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
RAW_DIR = ROOT / "data" / "raw" / "mvz2026_datasets"
RESULTS = ROOT / "results"

CAPS = (4, 10, 20, 30, 40, 60)

RUNS: list[dict[str, str]] = [
    dict(
        run_id="2030_low",
        label="2030 Low demand (unaffected by October correction)",
        filename="Results - Distribution across weather scenarios - LOLE - 2030 - Low demand.csv",
        corrigendum_status="valid_unchanged",
        note="Unaffected by TenneT 9 Oct 2026 corrigendum (DEN-26-041 v1.1); before capacity is added.",
    ),
    dict(
        run_id="2030_high",
        label="2030 High demand (unaffected by October correction)",
        filename="Results - Distribution across weather scenarios - LOLE - 2030 - High demand.csv",
        corrigendum_status="valid_unchanged",
        note="Unaffected by TenneT 9 Oct 2026 corrigendum (DEN-26-041 v1.1); before capacity is added.",
    ),
    dict(
        run_id="2028_high_pre_corrigendum",
        label="2028 High demand (June 2026, pre-corrigendum)",
        filename="Results - Distribution across weather scenarios - LOLE - 2028 - High demand.csv",
        corrigendum_status="pre_corrigendum_retracted_mean_2.8h",
        note="June 2026 CSV (mean 4.51 h); corrected to 2.8 h in TenneT 9 Oct 2026 corrigendum without reissuing per-year CSV.",
    ),
]


def summarise_hours(hours: np.ndarray) -> dict[str, float | int]:
    h = np.asarray(hours, dtype=float)
    total = float(h.sum())
    out: dict[str, float | int] = dict(
        n_years=int(len(h)),
        mean_h=float(h.mean()),
        median_h=float(np.median(h)),
        max_h=float(h.max()),
        count_zero=int((h == 0).sum()),
        share_zero=float((h == 0).mean()),
        count_gt_4h=int((h > 4).sum()),
        share_gt_4h=float((h > 4).mean()),
        count_gt_30h=int((h > 30).sum()),
        share_gt_30h=float((h > 30).mean()),
    )
    for cap in CAPS:
        out[f"share_covered_cap_{cap}h"] = float(np.minimum(h, cap).sum() / total) if total > 0 else 1.0
    return out


def main() -> pd.DataFrame | None:
    missing = [r["filename"] for r in RUNS if not (RAW_DIR / r["filename"]).exists()]
    if missing:
        print("Skipping shortage_hours_spread: raw MVZ CSVs not present:", ", ".join(missing))
        return None

    rows: list[dict[str, object]] = []
    for r in RUNS:
        df = pd.read_csv(RAW_DIR / r["filename"])
        col = [c for c in df.columns if "ENS" in c or "LOLE" in c or "hour" in c.lower()][-1]
        stats = summarise_hours(df[col].to_numpy(dtype=float))
        rows.append(
            dict(
                run_id=r["run_id"],
                label=r["label"],
                corrigendum_status=r["corrigendum_status"],
                **stats,
                note=r["note"],
            )
        )

    out_df = pd.DataFrame(rows)
    out_path = RESULTS / "shortage_hours_spread.csv"
    out_df.to_csv(out_path, index=False)
    print(out_df[["run_id", "mean_h", "median_h", "share_zero", "share_gt_4h", "count_gt_30h", "max_h"]].round(3).to_string(index=False))
    return out_df


if __name__ == "__main__":
    main()

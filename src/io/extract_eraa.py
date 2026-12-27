"""Extract the ERAA 2025 files the study uses from the downloaded zips into data/raw/eraa2025/.

Run: python -m src.io.extract_eraa   (after python -m src.io.download --large)

  demand_nl/   NL00 demand total, heat-pump part and EV part, 2028 / 2030 / 2033 / 2035
  pecd_nl/     NL00 capacity factors (PV, wind), all years
  nb/          BE00, DE00, UK00, DKW1, DKE1 demand and capacity factors for 2030
  dash/        GenerationCapacities.csv from the dashboard raw data
"""
from __future__ import annotations

import re
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
ERAA = ROOT / "data" / "raw" / "eraa2025"
NEIGHBOURS = ("BE00", "DE00", "UK00", "DKW1", "DKE1")

RULES: list[tuple[str, str, str]] = [
    ("ERAA_2025_DemandData.zip", r"NL00_Demand_(total|HPpart|EVpart)_20(28|30|33|35)_National Trends\.csv$", "demand_nl"),
    ("ERAA_2025_PECDRES.zip", r"/NL00_CapacityFactors_[^/]+\.csv$", "pecd_nl"),
    ("ERAA_2025_DemandData.zip", rf"({'|'.join(NEIGHBOURS)})_Demand_total_2030_National Trends\.csv$", "nb"),
    ("ERAA_2025_PECDRES.zip", rf"/({'|'.join(NEIGHBOURS)})_CapacityFactors_[^/]+_2030\.csv$", "nb"),
    ("ERAA_2025_Dashboard_RawData.zip", r"/GenerationCapacities\.csv$", "dash"),
]


def extract(zip_name: str, pattern: str, target: str) -> int:
    """Copy every member whose path matches pattern into ERAA/target (flat). Returns the file count."""
    out = ERAA / target
    out.mkdir(parents=True, exist_ok=True)
    n = 0
    with zipfile.ZipFile(ERAA / zip_name) as z:
        for name in z.namelist():
            if re.search(pattern, name):
                (out / Path(name).name).write_bytes(z.read(name))
                n += 1
    return n


def main() -> None:
    for zip_name, pattern, target in RULES:
        print(f"{target:10s} {extract(zip_name, pattern, target):4d} files from {zip_name}")


if __name__ == "__main__":
    main()

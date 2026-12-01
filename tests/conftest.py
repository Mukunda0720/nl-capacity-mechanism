"""Skip tests whose inputs are not redistributed when they are missing (fresh clone).

Rebuild the data with the steps in DATA_SOURCES.md ("Rebuild the data") to run every test.
"""
from __future__ import annotations

from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
ERAA = ROOT / "data" / "raw" / "eraa2025" / "demand_nl"
MVZ = ROOT / "data" / "processed" / "mvz2026_capacity.csv"
MAP = ROOT / "data" / "raw" / "reused" / "capaciteitskaart_tennet_afname_2026-11-20.csv"
PROFILES = ROOT / "data" / "raw" / "profiles" / "p2026"

NEEDS = {
    "test_adequacy.py": (ERAA, MVZ),
    "test_dc_demand.py": (MVZ, MAP),
    "test_hp_shift_keeps_energy_and_lowers_winter_peak": (ERAA,),
    "test_battery_never_raises_offtake": (ERAA, PROFILES),
}


def pytest_collection_modifyitems(config, items):
    for item in items:
        for key, paths in NEEDS.items():
            if key in (item.fspath.basename, item.name):
                missing = [p.name for p in paths if not p.exists()]
                if missing:
                    item.add_marker(pytest.mark.skip(reason=f"input not in repo, rebuild first: {missing}"))

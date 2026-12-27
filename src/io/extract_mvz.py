"""Turn the MVZ 2026 dataset zip and the October 2026 corrigendum into tidy CSV tables.

Run: python -m src.io.extract_mvz
Writes data/processed/mvz2026_*.csv. Every table keeps a 'source' column.
"""
from __future__ import annotations

import zipfile
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
RAW = ROOT / "data" / "raw"
OUT = ROOT / "data" / "processed"
ZIP = RAW / "mvz2026_datasets.zip"
SRC_DS = "TenneT MVZ 2026 dataset zip (MVZ2026-Datasets.zip, 10 Jun 2026)"
SRC_CORR = "TenneT MVZ 2026 corrigendum DEN-26-041 v1.1 (9 Oct 2026), table 3-1"


def _read(z: zipfile.ZipFile, name: str) -> pd.DataFrame:
    with z.open(name) as f:
        return pd.read_csv(f, encoding="utf-8-sig")


def _scen(s: pd.Series) -> pd.Series:
    """Normalise scenario labels to 'high', 'low', 'ref'."""
    s = s.str.lower()
    return s.str.replace(" demand", "", regex=False).str.replace("ref", "ref", regex=False)


def demand(z) -> pd.DataFrame:
    d = _read(z, "Scenario - Demand - Overview yearly.csv")
    d.columns = ["year", "scenario", "sector", "twh"]
    d["scenario"] = d.scenario.str.lower().str.replace(" demand", "").str.replace("reference", "ref")
    return d.assign(source=SRC_DS)


def capacity(z) -> pd.DataFrame:
    """Installed capacity (GW). Supply is the same in both demand scenarios, per the dataset."""
    parts = []
    for f, kind in [("Scenario - Generation - Installed capacity conventional.csv", "conventional"),
                    ("Scenario - Generation - Installed capacity renewable.csv", "renewable")]:
        d = _read(z, f)
        d.columns = ["year", "scenario", "gw", "technology"]
        parts.append(d.assign(kind=kind))
    for f, kind in [("Scenario - Flexibility - Battery capacity.csv", "battery_gw"),
                    ("Scenario - Flexibility - Battery storage volume.csv", "battery_gwh")]:
        d = _read(z, f)
        d.columns = ["year", "scenario", "gw", "technology"]
        parts.append(d.assign(kind=kind))
    for f, kind in [("Scenario - Flexibility - DSR shedding capacity.csv", "dsr_shed"),
                    ("Scenario - Flexibility  - DSR shifting capacity.csv", "dsr_shift")]:
        d = _read(z, f)
        d.columns = ["year", "gw", "technology"]
        parts.append(d.assign(scenario="all", kind=kind))
    out = pd.concat(parts, ignore_index=True)
    out["scenario"] = out.scenario.str.lower().str.replace(" demand", "")
    return out[["year", "scenario", "kind", "technology", "gw"]].assign(source=SRC_DS)


def adequacy(z) -> pd.DataFrame:
    """LOLE and EENS as published (June) and as corrected (October)."""
    lole = _read(z, "Results - Main results - LOLE.csv")
    eens = _read(z, "Results - Main results - EENS.csv")
    lole.columns = ["year", "lole_h", "scenario"]
    eens.columns = ["year", "scenario", "eens_gwh"]
    pub = lole.merge(eens, on=["year", "scenario"])
    pub["scenario"] = pub.scenario.str.replace("Sensitivity: low demand in whole Europe", "low_eu_sens").str.lower() \
        .str.replace(" demand", "")
    pub["version"] = "report_v3.0"
    pub["source"] = SRC_DS
    corr = pd.DataFrame({
        "year": [2028, 2030, 2033, 2035] * 2,
        "scenario": ["high"] * 4 + ["low"] * 4,
        "lole_h": [2.8, 10.8, 21.8, 32.4, 0.6, 7.2, 10.9, 22.6],
        "eens_gwh": [1.9, 13.4, 48.2, 80.5, 0.3, 8.0, 15.5, 43.5],
    }).assign(version="corrigendum_v1.1", source=SRC_CORR)
    return pd.concat([pub, corr], ignore_index=True)


def missing_capacity(z) -> pd.DataFrame:
    rows = []
    for yr in (2030, 2035):
        d = _read(z, f"Results - Missing capacity analysis - {yr} - High demand.csv")
        d.columns = [c.strip() for c in d.columns]
        val = "Average of Value"
        lole_col = "Average of Resulting LOLE"
        for _, r in d.iterrows():
            rows.append(dict(year=yr, case=r["Scenario"], iteration=r.get("Iteration", ""),
                             attribute=r["Attribute"], added_gw=r[val], resulting_lole=r.get(lole_col)))
    out = pd.DataFrame(rows)
    out["note"] = ""
    out.loc[out.year == 2035, "note"] = "2035 superseded: corrigendum says 3.6 GW (European case) falls to 3.0 GW"
    return out.assign(source=SRC_DS)


def imports_and_firm(z) -> tuple[pd.DataFrame, pd.DataFrame]:
    parts = []
    for s in ["High demand", "Low demand", "Low demand Europe sensitivity"]:
        d = _read(z, f"Results - Net import average - {s}.csv")
        d.columns = ["year", "scenario", "net_import_gw", "hour_type"]
        parts.append(d)
    imp = pd.concat(parts, ignore_index=True).assign(source=SRC_DS)
    parts = []
    for yr in (2028, 2035):
        d = _read(z, f"Results - Firm capacity - {yr} - High demand.csv")
        d.columns = ["firm_gw", "sector"]
        parts.append(d.assign(year=yr, scenario="high"))
    firm = pd.concat(parts, ignore_index=True).assign(
        source=SRC_DS, note="2028 and 2035 are pre-corrigendum; corrigendum: 2035 import in shortage hours 0.5 GW lower")
    return imp, firm


def lole_by_weather(z) -> pd.DataFrame:
    """Per weather scenario x sample ENS hours, used for the Monte Carlo error target."""
    parts = []
    for name in z.namelist():
        if name.startswith("Results - Distribution across weather scenarios - LOLE"):
            yr = int(name.split(" - ")[3])
            scen = name.split(" - ")[4].replace(".csv", "")
            d = _read(z, name)
            d.columns = ["weather", "sample", "ens_hours"]
            parts.append(d.assign(year=yr, scenario=scen))
    return pd.concat(parts, ignore_index=True).assign(source=SRC_DS)


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(ZIP) as z:
        demand(z).to_csv(OUT / "mvz2026_demand_by_sector.csv", index=False)
        capacity(z).to_csv(OUT / "mvz2026_capacity.csv", index=False)
        adequacy(z).to_csv(OUT / "mvz2026_lole_eens.csv", index=False)
        missing_capacity(z).to_csv(OUT / "mvz2026_missing_capacity.csv", index=False)
        imp, firm = imports_and_firm(z)
        imp.to_csv(OUT / "mvz2026_net_import.csv", index=False)
        firm.to_csv(OUT / "mvz2026_firm_capacity.csv", index=False)
        lole_by_weather(z).to_csv(OUT / "mvz2026_lole_by_weather.csv", index=False)
    print("wrote", sorted(p.name for p in OUT.glob("mvz2026_*.csv")))


if __name__ == "__main__":
    main()

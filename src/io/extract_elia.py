"""Extract Belgian CRM auction results from Elia's auction reports.

The six PDFs in data/raw/elia/ were saved by hand from elia.be (the site blocks scripts).
Needs `pdftotext` (poppler) on the PATH.

Run: python -m src.io.extract_elia
Writes data/processed/elia_crm_auctions.csv, data/processed/elia_crm_procured_by_delivery_period.csv
and data/processed/elia_crm_calibration_inputs_DY2029.csv (from the April 2024 assumptions workbook).

The workbook has no derating factors. Elia sets those in the separate calibration report.
"""
from __future__ import annotations

import re
import subprocess
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
RAW = ROOT / "data" / "raw" / "elia"
OUT = ROOT / "data" / "processed"


def _text(pdf: Path, raw: bool = False, first: int | None = None, last: int | None = None) -> str:
    args = ["pdftotext", "-raw" if raw else "-layout", "-enc", "UTF-8"]
    if first:
        args += ["-f", str(first), "-l", str(last or first)]
    out = subprocess.run(args + [str(pdf), "-"], capture_output=True, check=True)
    return out.stdout.decode("utf-8", errors="ignore")


def _num(s: str) -> float:
    """Belgian format '4.689,57' -> 4689.57."""
    return float(s.replace(".", "").replace(",", "."))


def headline(pdf: Path) -> dict:
    """Auction type, delivery period, weighted price, highest price, derated MW, CMUs."""
    t = re.sub(r"\s+", " ", _text(pdf))
    f = re.match(r"elia_crm_(Y-[124])_(\d{4}-\d{4})", pdf.stem)   # names set when the files were saved
    auction, dp = f.group(1), f.group(2)
    m = re.search(r"Auction (?:organized|organised) in (\w+ \d{4})", t)
    held = m.group(1) if m else None
    w = re.search(r"weighted average Bid Price of the retained Bids is equal to ([\d.,]+)", t)
    h = re.search(r"highest Bid Price of the retained Bids.*?is equal to ([\d.,]+|#N/A)", t)
    v = re.search(r"selected in the Auction amounts to ([\d.,]+) MW", t)
    n = re.search(r"spread over (\d+) selected Capacity Market Units", t)
    mw = _num(v.group(1)) if v else None
    wavg = _num(w.group(1)) if w else None
    return dict(file=pdf.name, auction=auction, held=held, delivery_period=dp,
                weighted_avg_eur_mw_yr=wavg,
                highest_eur_mw_yr=_num(h.group(1)) if h and h.group(1) != "#N/A" else None,
                selected_mw_derated=mw, cmus=int(n.group(1)) if n else 0,
                cost_meur_yr=round(mw * wavg / 1e6, 1) if mw and wavg else 0.0,
                source=f"Elia CRM auction report ({pdf.name})")


def procured_by_dp(pdf: Path) -> pd.DataFrame:
    """Section 4 table: contracted derated MW per delivery period, by auction year."""
    t = _text(pdf, raw=True, first=27, last=29)
    rows = []
    for line in t.splitlines():
        m = re.match(r"^(20\d\d-20\d\d) (.+)$", line.strip())
        if m:
            vals = m.group(2).split()
            if len(vals) == 6:
                rows.append([m.group(1)] + [0.0 if x == "-" else _num(x) for x in vals])
    cols = ["delivery_period"] + [f"auctions_{y}" for y in range(2021, 2027)]
    d = pd.DataFrame(rows, columns=cols)
    d["total_mw_derated"] = d.iloc[:, 1:].sum(axis=1)
    return d.assign(source=f"Elia CRM auction report ({pdf.name}), section 4")


WORKBOOK = RAW / "elia_crm_assumptions_workbook_DY2029_Y-4.xlsx"
WB_SRC = "Elia CRM assumptions workbook, DY2026 Y-1 / DY2027 Y-2 / DY2029 Y-4 (12 Apr 2024), sheet "


def calibration_inputs(xlsx: Path = WORKBOOK) -> pd.DataFrame:
    """Long table of CONE inputs (sheet 8), forced outage rates (1.5), IPC fixed O&M (10.1), DSR share (2.3)."""
    rows: list[dict] = []
    s8 = pd.read_excel(xlsx, sheet_name="8. Preselected capacity types", header=None)
    for _, r in s8.iterrows():
        tech = str(r[1]).strip()
        if tech in ("CCGT", "OCGT", "Large-scale bat."):
            capex = float(str(r[3]).rstrip("*"))
            rows += [dict(category="cone_input", technology=tech, parameter="capex_eur2023_per_kw", value=capex),
                     dict(category="cone_input", technology=tech, parameter="fom_eur2023_per_kw_yr", value=float(r[4])),
                     dict(category="cone_input", technology=tech, parameter="lifetime_yr", value=float(r[5]))]
    rows = [dict(r, sheet="8") for r in rows]
    s15 = pd.read_excel(xlsx, sheet_name="1.5 Forced outage rates", header=None)
    for _, r in s15.iterrows():
        tech = str(r[1]).strip().rstrip(" ")
        fo = str(r[3]).strip()
        try:
            v = float(fo.rstrip("*%  ")) / (100 if "%" in fo else 1)
        except ValueError:
            continue
        rows.append(dict(category="forced_outage_rate", technology=tech, parameter="fo_rate", value=v, sheet="1.5"))
    s101 = pd.read_excel(xlsx, sheet_name="10.1 IPC - Technology List", header=None)
    for _, r in s101.iterrows():
        tech = str(r[1]).strip()
        if tech in ("CCGT", "OCGT", "Batteries", "Demand Side Response"):
            for col, lvl in [(3, "low"), (4, "mid"), (5, "high")]:
                rows.append(dict(category="ipc_existing", technology=tech, parameter=f"fom_eur2023_per_kw_yr_{lvl}",
                                 value=float(r[col]), sheet="10.1"))
    s23 = pd.read_excel(xlsx, sheet_name="2.3 Demand-Side Response", header=None)
    for _, r in s23.iterrows():
        if str(r[1]).strip() == "Data centers":
            rows.append(dict(category="dsr_share", technology="Data centers",
                             parameter="share_of_extra_load_flexible", value=float(r[2]) / 100, sheet="2.3"))
    d = pd.DataFrame(rows).dropna(subset=["value"])
    d["source"] = WB_SRC + d.pop("sheet")
    return d


def main() -> None:
    pdfs = sorted(RAW.glob("elia_crm_Y-*.pdf"))
    heads = pd.DataFrame([headline(p) for p in pdfs]).sort_values(["held", "auction"])
    heads.to_csv(OUT / "elia_crm_auctions.csv", index=False)
    latest = RAW / "elia_crm_Y-4_2030-2031.pdf"
    procured_by_dp(latest).to_csv(OUT / "elia_crm_procured_by_delivery_period.csv", index=False)
    calibration_inputs().to_csv(OUT / "elia_crm_calibration_inputs_DY2029.csv", index=False)
    print(heads.drop(columns=["file", "source"]).to_string(index=False))


if __name__ == "__main__":
    main()

"""Regression tests for inputs and documents."""
from __future__ import annotations

import re
import subprocess
from pathlib import Path

import pandas as pd
import pytest

ROOT = Path(__file__).resolve().parents[1]
RESULTS = ROOT / "results"


def _pdf_page_count(pdf_path: Path) -> int:
    """Return exact page count of a PDF using available Python PDF libraries."""
    for mod_name in ("pypdf", "PyPDF2"):
        try:
            mod = __import__(mod_name)
            return len(mod.PdfReader(str(pdf_path)).pages)
        except ImportError:
            continue
    try:
        import fitz  # PyMuPDF

        with fitz.open(str(pdf_path)) as doc:
            return doc.page_count
    except ImportError:
        pass
    try:
        import pdfplumber

        with pdfplumber.open(str(pdf_path)) as pdf:
            return len(pdf.pages)
    except ImportError:
        pass
    # Fallback: count /Type /Page objects (excluding /Pages)
    raw = pdf_path.read_bytes()
    return len(re.findall(rb"/Type\s*/Page\b(?!s)", raw))


# ------------------------------------------------------------------ 1. PDF builds & exact 3-page brief
def test_brief_pdf_exists_and_is_exact_three_pages():
    brief_pdf = ROOT / "report" / "brief.pdf"
    assert brief_pdf.exists(), "report/brief.pdf must exist"
    assert brief_pdf.stat().st_size > 10_000, "report/brief.pdf appears empty/corrupt"
    assert _pdf_page_count(brief_pdf) == 3, f"report/brief.pdf must be exact 3 pages, got {_pdf_page_count(brief_pdf)}"


def test_report_pdf_exists_and_nonempty():
    report_pdf = ROOT / "report" / "report.pdf"
    assert report_pdf.exists(), "report/report.pdf must exist"
    assert _pdf_page_count(report_pdf) >= 100


# ------------------------------------------------------------------ 3. Audit disclosures in report/report.md
def test_pbl_kev_2026_and_tennet_eva_in_report():
    report_text = (ROOT / "report" / "report.md").read_text(encoding="utf-8")
    # PBL KEV 2026 (15.6 TWh / 56 PJ)
    assert "KEV 2026" in report_text
    assert "15.6" in report_text
    assert "56" in report_text and "PJ" in report_text
    # TenneT EVA gas-plant income files cited in report
    assert "EVA - Detailed" in report_text or "EVA" in report_text
    assert "144.3" in report_text and "50.5" in report_text


# ------------------------------------------------------------------ 4. Model & CSV audit regressions
def test_eva_gas_income_and_dutch_cone_csvs():
    eva_path = RESULTS / "eva_gas_income_sensitivity.csv"
    cone_path = RESULTS / "dutch_cone_sensitivity.csv"
    assert eva_path.exists(), "results/eva_gas_income_sensitivity.csv missing"
    assert cone_path.exists(), "results/dutch_cone_sensitivity.csv missing"

    eva = pd.read_csv(eva_path)
    assert len(eva) >= 4
    cone = pd.read_csv(cone_path)
    assert len(cone) >= 1
    # Consistent ACER NL Gas OCGT parameters: CAPEX 956.41, Net CONE ~77.4, Only-NL ~1,904 / ~1,396
    acer_rows = cone[cone.apply(lambda r: "acer" in str(r.to_dict()).lower(), axis=1)]
    assert len(acer_rows) >= 1, "ACER NL Gas OCGT row missing in dutch_cone_sensitivity.csv"
    nums = [float(v) for col in acer_rows.select_dtypes(include="number").columns for v in acer_rows[col].dropna()]
    assert any(abs(v - 956.41) < 1.0 for v in nums), "ACER CAPEX 956.41 missing"
    assert any(abs(v - 77.4) < 0.2 for v in nums), "Consistent ACER Net CONE ~77.4 missing"
    assert any(abs(v - 1903.8) < 2.0 for v in nums), "Consistent ACER Only-NL 1-yr cap ~1,904 missing"
    assert any(abs(v - 1396.1) < 2.0 for v in nums), "Consistent ACER Only-NL multi-year ~1,396 missing"


def test_backtest_has_all_nine_pairs():
    bt = pd.read_csv(RESULTS / "v3_backtest_demand.csv")
    assert {2017, 2019}.issubset(set(bt["base_year"].unique())), "Missing 2017/2019 base years"
    pairs_4_5 = bt[(bt["year"] - bt["base_year"]).isin([4, 5])]
    assert len(pairs_4_5) == 9, f"Expected all 9 4-5yr back-test pairs, got {len(pairs_4_5)}"


def test_requirements_has_pyyaml():
    reqs = (ROOT / "requirements.txt").read_text(encoding="utf-8")
    assert re.search(r"(?i)^pyyaml\b", reqs, flags=re.MULTILINE), "PyYAML missing from requirements.txt"


def test_acm_draft_weights_and_pbl_household_base():
    from src import allocation

    assert allocation.HH_KEV_2030_TWH == pytest.approx(22.8)
    assert list(allocation.R3_WEIGHTS["ACM draft"]) == pytest.approx([0.0, 0.31, 0.48, 0.65, 1.00])
    shares = pd.read_csv(RESULTS / "dd_household_shares.csv").set_index("rule")["household_share"]
    assert float(shares["Energy share"]) == pytest.approx(0.1991, abs=0.005)
    assert float(shares["Planned: 90% on R2 combined, 10% per kWh"]) == pytest.approx(0.2701, abs=0.005)
    assert float(shares["R3 ACM windows (sensitivity)"]) == pytest.approx(0.2351, abs=0.005)


def test_sdac_cap_4000_in_payback():
    pb = pd.read_csv(RESULTS / "dd_payback.csv")
    assert "hmmcp" in pb.columns
    assert {4000.0, 6500.0}.issubset(set(pb["hmmcp"].unique()))

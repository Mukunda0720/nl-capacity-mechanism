"""Every dashboard page renders without error in the default state, from results/ alone."""
from __future__ import annotations

from pathlib import Path

import pytest

pytest.importorskip("streamlit")
from streamlit.testing.v1 import AppTest  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
PAGES = ["overview", "demand", "threshold", "price", "policy", "households", "method"]
TEMPLATE = """
import sys
sys.path.insert(0, r"{app}")
sys.path.insert(0, r"{root}")
import streamlit as st
import ui
from views import {page} as view
ui.init_state()
ui.PAGES = {{}}
view.render()
"""


@pytest.mark.skipif(not (ROOT / "results" / "dash_policy_grid.csv.gz").exists(), reason="dashboard grid missing")
@pytest.mark.parametrize("page", PAGES)
def test_page_renders(page: str) -> None:
    at = AppTest.from_string(TEMPLATE.format(app=ROOT / "app", root=ROOT, page=page), default_timeout=120)
    at.run()
    assert not at.exception, [e.message for e in at.exception]
    assert at.title, "every page has a headline"


@pytest.mark.skipif(not (ROOT / "results" / "dash_policy_grid.csv.gz").exists(), reason="dashboard grid missing")
@pytest.mark.parametrize("view", ["c2", "c3"])
def test_policy_views_render(view: str) -> None:
    at = AppTest.from_string(TEMPLATE.format(app=ROOT / "app", root=ROOT, page="policy"), default_timeout=120)
    at.session_state["pol_view"] = view
    at.run()
    assert not at.exception, [e.message for e in at.exception]


def test_entry_app_renders() -> None:
    at = AppTest.from_file(str(ROOT / "app" / "streamlit_app.py"), default_timeout=120)
    at.run()
    assert not at.exception, [e.message for e in at.exception]


def _run_page(page: str, overrides: dict[str, object] | None = None) -> AppTest:
    """Instantiate a fresh AppTest per state override (avoids st.segmented_control double-run quirk)."""
    at = AppTest.from_string(TEMPLATE.format(app=ROOT / "app", root=ROOT, page=page), default_timeout=120)
    if overrides:
        for k, v in overrides.items():
            at.session_state[k] = v
    at.run()
    assert not at.exception, [e.message for e in at.exception]
    return at


def _all_text(at: AppTest) -> str:
    parts: list[str] = []
    for kind in ("title", "header", "subheader", "markdown", "caption", "info", "warning", "text"):
        parts.extend(str(x.value) for x in getattr(at, kind))
    for m in at.metric:
        parts.extend([str(m.label), str(m.value), str(getattr(m, "help", "") or "")])
    for exp in at.expander:
        parts.append(str(exp.label))
        for kind in ("markdown", "caption", "info", "text"):
            parts.extend(str(x.value) for x in getattr(exp, kind))
    return "\n".join(parts)


def _snapshot(at: AppTest) -> tuple[list[tuple[str, str]], str]:
    metrics = [(str(m.label), str(m.value)) for m in at.metric]
    return metrics, _all_text(at)


@pytest.mark.skipif(not (ROOT / "results" / "dash_policy_grid.csv.gz").exists(), reason="dashboard grid missing")
def test_overview_r1_structure_and_no_household_euros() -> None:
    import sys
    if str(ROOT / "app") not in sys.path:
        sys.path.insert(0, str(ROOT / "app"))
    import ui  # noqa: E402

    at = _run_page("overview")
    assert len(at.metric) >= 3, "Overview must render a >=3 KPI executive strip"
    kpi_text = " ".join(f"{m.label} {m.value}" for m in at.metric[:3])
    assert "EUR" in kpi_text and "M" in kpi_text
    assert "GW" in kpi_text

    text = _all_text(at)
    assert "From a data-centre forecast to systemic cost & rent transfer" in text
    assert "4. Systemic cost & rent transfer" in text
    for card_title in (
        "1. Trigger & 1:1 Identity",
        "2. Pricing Rule & Only-NL Shortfall",
        "3. Late-2026 Cross-Border, Regulatory & DC Levers",
        "4. Systemic Cost Allocation",
    ):
        assert card_title in text

    model_expanders = [e for e in at.expander if e.label == "Model assumptions"]
    assert model_expanders, "ui.DD_NOTE must live inside a 'Model assumptions' expander"
    exp = model_expanders[0]
    if hasattr(exp, "proto") and hasattr(exp.proto, "expanded"):
        assert exp.proto.expanded is False, "'Model assumptions' expander must default to collapsed"
    exp_text = "\n".join(str(x.value) for x in exp.markdown)
    assert ui.DD_NOTE in exp_text

    for forbidden in (
        "Household bill",
        "EUR 8.4",
        "battery saves",
        "Smart EV charging",
        "EUR/yr per household",
        "eur_per_household",
    ):
        assert forbidden.lower() not in text.lower(), f"Forbidden household-euro string found on overview: {forbidden}"


@pytest.mark.skipif(not (ROOT / "results" / "dash_policy_grid.csv.gz").exists(), reason="dashboard grid missing")
def test_households_r2_cost_allocation_and_no_household_euros() -> None:
    at = _run_page("households")
    text = _all_text(at)
    assert "Cost allocation & tariff distortion" in text
    assert "Sector CRM cost allocation (EUR M/yr)" in text
    assert "ACM tariff-window peak signal distortion (%)" in text
    assert len(at.metric) >= 3
    assert len(at.get("plotly_chart")) >= 3

    for forbidden in (
        "Your household",
        "Average household",
        "Include 21% VAT",
        "Smart EV charging",
        "eur_per_household",
        "battery_saving",
        "smart_ev_saving",
        "flex_hp_saving",
        "renter_shift",
    ):
        assert forbidden.lower() not in text.lower(), f"Forbidden household-bill string found on households: {forbidden}"
    assert "EUR/yr" not in " ".join(f"{m.label} {m.value}" for m in at.metric if "household" in m.label.lower() and "sector" not in m.label.lower())


@pytest.mark.skipif(not (ROOT / "results" / "dash_policy_grid.csv.gz").exists(), reason="dashboard grid missing")
@pytest.mark.parametrize(
    "page,overrides",
    [
        ("overview", {"case": "only NL"}),
        ("overview", {"extra": 500}),
        ("overview", {"ict": 0.25}),
        ("overview", {"dd_ipc": 25.0}),
        ("overview", {"mec": 3.7}),
        ("overview", {"ro_strike": 1000.0}),
        ("overview", {"ro_mode": "fixed_bids"}),
        ("overview", {"ro_mode": "endogenous_ipc_capped"}),
        ("overview", {"reg_lever": "sde_excluded"}),
        ("overview", {"rule": "R2 combined"}),
        ("households", {"case": "only NL"}),
        ("households", {"extra": 500}),
        ("households", {"rule": "R2 combined"}),
        ("threshold", {"case": "only NL"}),
        ("threshold", {"extra": 500}),
        ("threshold", {"ict": 0.25}),
        ("price", {"case": "only NL"}),
        ("price", {"extra": 500}),
        ("price", {"ict": 0.25}),
        ("price", {"dd_ipc": 25.0}),
        ("price", {"mec": 3.7}),
        ("price", {"ro_strike": 1000.0}),
        ("price", {"ro_mode": "endogenous_ipc_capped"}),
        ("price", {"reg_lever": "sde_excluded"}),
        ("policy", {"case": "only NL"}),
        ("policy", {"mec": 3.7}),
    ],
)
def test_controls_update_outputs_reactively(page: str, overrides: dict[str, object]) -> None:
    base_snap = _snapshot(_run_page(page))
    new_snap = _snapshot(_run_page(page, overrides))
    assert new_snap != base_snap, f"{page} did not reactively update outputs for {overrides}"


@pytest.mark.skipif(not (ROOT / "results" / "dash_policy_grid.csv.gz").exists(), reason="dashboard grid missing")
def test_late2026_levers_visual_present() -> None:
    import sys
    if str(ROOT / "app") not in sys.path:
        sys.path.insert(0, str(ROOT / "app"))
    import calc  # noqa: E402

    for cs in ("coordinated", "only NL"):
        df = calc.late2026_levers_df(case=cs)
        assert not df.empty
        assert {"lever_id", "category", "label", "auction_delta_meur", "social_delta_meur", "unserved_gw", "wedge_meur"}.issubset(df.columns)
        assert "y1_multiyear_backstop" in set(df.lever_id)
        assert "ro_endogenous_exempt" in set(df.lever_id)
        assert "ro_ipc_wedge" in set(df.lever_id)
        assert "sde_excluded" in set(df.lever_id)

    ov = _run_page("overview")
    assert "Late-2026 design levers impact (EUR M/yr)" in _all_text(ov)
    assert len(ov.get("plotly_chart")) >= 2

    pr = _run_page("price")
    pr_text = _all_text(pr)
    assert "Late-2026 design levers impact comparison" in pr_text
    assert [t.label for t in pr.tabs] == [
        "Y-1 bankability",
        "Cross-border Y-1 (Nov 18)",
        "Regulatory sensitivities",
        "Reliability Option & IPC wedge",
    ]
    assert len(pr.get("plotly_chart")) >= 6

    # Pure results/ execution: app/ files must not reference raw/processed data paths
    for py_file in (ROOT / "app").rglob("*.py"):
        src = py_file.read_text(encoding="utf-8")
        assert "data/raw" not in src and "data\\raw" not in src, f"Raw data path found in {py_file}"
        assert "data/processed" not in src and "data\\processed" not in src, f"Processed data path found in {py_file}"


@pytest.mark.skipif(not (ROOT / "results" / "dash_policy_grid.csv.gz").exists(), reason="dashboard grid missing")
@pytest.mark.parametrize(
    "key,raw,expected",
    [
        ("extra", "inf", 0),
        ("extra", "-inf", 0),
        ("extra", "1e309", 0),
        ("extra", "nan", 0),
        ("mec", "inf", 2.22),
        ("mec", "nan", 2.22),
    ],
)
def test_nonfinite_query_params_fallback(key: str, raw: str, expected: object) -> None:
    at = AppTest.from_string(TEMPLATE.format(app=ROOT / "app", root=ROOT, page="overview"), default_timeout=120)
    at.query_params[key] = raw
    at.run()
    assert not at.exception, [e.message for e in at.exception]
    assert at.session_state[key] == expected


@pytest.mark.skipif(not (ROOT / "results" / "dash_policy_grid.csv.gz").exists(), reason="dashboard grid missing")
def test_overview_sde_excluded_kpi1_bounds() -> None:
    at = _run_page("overview", {"reg_lever": "sde_excluded"})
    kpi1_val = str(at.metric[0].value)
    assert "EUR 224 to 418 M/yr" in kpi1_val
    assert "192" not in kpi1_val

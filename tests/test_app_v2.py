"""Verification suite for Dashboard v2 (app_v2/).

Tests all 4 pages in both audience modes ("Plain-English Story" and
"Technical Deep-Dive"), interactive widgets, headline number consistency,
and strict absence of per-household EUR/yr bill or savings strings.
"""
from __future__ import annotations

import re
from pathlib import Path

import pytest

pytest.importorskip("streamlit")
from streamlit.testing.v1 import AppTest  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
PAGES = ["story", "auction_lab", "demand_grid", "fairness_flex"]
AUDIENCE_MODES = ["Plain-English Story", "Technical Deep-Dive"]

PAGE_TEMPLATE = """
import sys
sys.path.insert(0, r"{root}")
import streamlit as st
from app_v2 import theme
from app_v2.pages import {page} as view

st.session_state["audience_mode"] = {mode!r}
st.session_state["_v2_pages"] = {{}}
theme.inject_theme()
view.render()
"""

FORBIDDEN_HOUSEHOLD_STRINGS = (
    "your household",
    "average household",
    "household bill",
    "eur/yr per household",
    "eur per household",
    "eur_per_household",
    "battery saves",
    "battery_saving",
    "smart_ev_saving",
    "flex_hp_saving",
    "renter_shift",
    "include 21% vat",
    "eur 8.4",
)

FORBIDDEN_HOUSEHOLD_REGEX = re.compile(
    r"(?:eur|€)\s*\d+(?:[.,]\d+)?\s*/\s*(?:yr|year)\s*(?:per\s+)?household|"
    r"household\s+(?:bill|saving|savings)[^.\n]{0,40}(?:eur|€)",
    re.IGNORECASE,
)


def _run_v2_page(
    page: str,
    mode: str = "Plain-English Story",
    overrides: dict[str, object] | None = None,
) -> AppTest:
    at = AppTest.from_string(
        PAGE_TEMPLATE.format(root=ROOT, page=page, mode=mode),
        default_timeout=120,
    )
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


def _assert_no_household_euros(text: str, context: str) -> None:
    low = text.lower()
    for forbidden in FORBIDDEN_HOUSEHOLD_STRINGS:
        assert forbidden not in low, f"Forbidden household-euro string {forbidden!r} found in {context}"
    match = FORBIDDEN_HOUSEHOLD_REGEX.search(text)
    assert match is None, f"Forbidden household EUR/yr pattern {match.group(0)!r} found in {context}"


# --------------------------------------------------------------------------- 1. Entrypoint & all 4 pages x 2 modes
@pytest.mark.skipif(not (ROOT / "results" / "dd_costs.csv").exists(), reason="results/ missing")
def test_entry_app_v2_renders() -> None:
    at = AppTest.from_file(str(ROOT / "app_v2" / "streamlit_app.py"), default_timeout=120)
    at.run()
    assert not at.exception, [e.message for e in at.exception]
    text = _all_text(at)
    assert "How Data-Centre Growth and Auction Design Shape Dutch Power Reliability" in text
    _assert_no_household_euros(text, "app_v2/streamlit_app.py")


@pytest.mark.skipif(not (ROOT / "results" / "dd_costs.csv").exists(), reason="results/ missing")
@pytest.mark.parametrize("page", PAGES)
@pytest.mark.parametrize("mode", AUDIENCE_MODES)
def test_all_pages_render_in_both_modes(page: str, mode: str) -> None:
    at = _run_v2_page(page, mode=mode)
    assert len(at.get("plotly_chart")) >= 2, f"{page} ({mode}) should render Plotly charts"
    text = _all_text(at)
    assert len(text.strip()) > 200, f"{page} ({mode}) rendered unexpectedly little text"
    _assert_no_household_euros(text, f"{page} ({mode})")


@pytest.mark.skipif(not (ROOT / "results" / "dd_costs.csv").exists(), reason="results/ missing")
@pytest.mark.parametrize("page", PAGES)
def test_audience_mode_changes_output(page: str) -> None:
    plain_text = _all_text(_run_v2_page(page, mode="Plain-English Story"))
    tech_text = _all_text(_run_v2_page(page, mode="Technical Deep-Dive"))
    assert plain_text != tech_text, f"{page} did not adapt content between Plain-English and Technical modes"


# --------------------------------------------------------------------------- 2. Interactive widgets
@pytest.mark.skipif(not (ROOT / "results" / "dd_costs.csv").exists(), reason="results/ missing")
def test_story_demand_slider_and_toggle() -> None:
    at = _run_v2_page("story", mode="Plain-English Story")
    text_default = _all_text(at)

    # Move slider below trigger (7.0 TWh)
    at.slider(key="story_dc_slider").set_value(7.0).run()
    assert not at.exception, [e.message for e in at.exception]
    text_low = _all_text(at)
    assert "7.0 TWh/yr" in text_low
    assert "stays below both ends" in text_low

    # Move slider into uncertainty zone (12.0 TWh)
    at.slider(key="story_dc_slider").set_value(12.0).run()
    assert not at.exception, [e.message for e in at.exception]
    text_mid = _all_text(at)
    assert "12.0 TWh/yr" in text_mid
    assert "uncertainty zone" in text_mid

    # Move slider above trigger (20.0 TWh)
    at.slider(key="story_dc_slider").set_value(20.0).run()
    assert not at.exception, [e.message for e in at.exception]
    text_high = _all_text(at)
    assert "20.0 TWh/yr" in text_high
    assert "clears the trigger" in text_high

    assert text_low != text_mid != text_high
    assert text_default != text_high

    # Toggle 15-year multi-year comparison
    at.toggle(key="story_multiyear_toggle").set_value(True).run()
    assert not at.exception, [e.message for e in at.exception]


@pytest.mark.skipif(not (ROOT / "results" / "dd_costs.csv").exists(), reason="results/ missing")
def test_auction_lab_presets_and_controls() -> None:
    import sys

    if str(ROOT) not in sys.path:
        sys.path.insert(0, str(ROOT))
    from app_v2.pages import auction_lab  # noqa: E402

    def _preset_overrides(name: str) -> dict[str, object]:
        cfg = auction_lab.PRESETS[name]
        ov = {k: v for k, v in cfg.items() if k.startswith("al_")}
        ov["al_active_preset"] = name
        return ov

    # 1. Coordinated Base
    at_base = _run_v2_page("auction_lab", mode="Plain-English Story", overrides=_preset_overrides("Coordinated Base"))
    text_base = _all_text(at_base)
    assert "EUR 514 M/yr" in text_base
    assert "0.00 GW" in text_base

    # 2. Only-NL 1-yr Y-1 Cliff (1,481 EUR M/yr cap + 1.64 GW shortfall)
    at_cliff = _run_v2_page("auction_lab", mode="Plain-English Story", overrides=_preset_overrides("Only-NL 1-yr Y-1 Cliff"))
    text_cliff = _all_text(at_cliff)
    assert "1,481" in text_cliff
    assert "1.64 GW" in text_cliff

    # 3. Pay-as-Bid + Shading
    at_pab = _run_v2_page("auction_lab", mode="Plain-English Story", overrides=_preset_overrides("Pay-as-Bid + Shading"))
    text_pab = _all_text(at_pab)
    assert "EUR 450 M/yr" in text_pab or "Average Pay-as-Bid Price" in text_pab

    # 4. Cross-Border Relief (closes the 1.64 GW shortfall)
    at_xb = _run_v2_page("auction_lab", mode="Plain-English Story", overrides=_preset_overrides("Cross-Border Relief"))
    text_xb = _all_text(at_xb)
    assert "0.00 GW" in text_xb
    assert text_cliff != text_xb
    assert text_base != text_pab

    # 5. Multi-year backstop control in Only NL removes shortfall
    at_my = _run_v2_page(
        "auction_lab",
        mode="Technical Deep-Dive",
        overrides={"al_case": "only NL", "al_regime": "multiyear_backstop", "al_pricing": "pay_as_cleared", "al_mec": 0.0},
    )
    text_my = _all_text(at_my)
    assert "1,086" in text_my
    assert "0.00 GW" in text_my
    _assert_no_household_euros(text_my, "auction_lab (multiyear)")


@pytest.mark.skipif(not (ROOT / "results" / "dd_costs.csv").exists(), reason="results/ missing")
def test_demand_grid_scenario_presets_and_toggle() -> None:
    at = _run_v2_page("demand_grid", mode="Plain-English Story")
    text_default = _all_text(at)

    # Switch scenario preset to first option (Low / CBS trend) and last option (High AI / Hyperscaler)
    radio = at.radio(key="dg_scenario_preset")
    opts = list(radio.options)
    assert len(opts) == 3

    radio.set_value(opts[0]).run()
    assert not at.exception, [e.message for e in at.exception]
    text_low = _all_text(at)

    at.radio(key="dg_scenario_preset").set_value(opts[-1]).run()
    assert not at.exception, [e.message for e in at.exception]
    text_high = _all_text(at)

    assert text_low != text_high
    assert text_default != text_low or text_default != text_high

    # Toggle 2031-2035 queue scenario
    at.toggle(key="dg_show_2035").set_value(True).run()
    assert not at.exception, [e.message for e in at.exception]


@pytest.mark.skipif(not (ROOT / "results" / "dd_costs.csv").exists(), reason="results/ missing")
def test_fairness_flex_curtailment_slider_and_allocation() -> None:
    at = _run_v2_page("fairness_flex", mode="Plain-English Story")
    text_4h = _all_text(at)
    assert "Data centres" in text_4h
    assert "15,048" in text_4h or "15,049" in text_4h or "13,8" in text_4h

    # Slide curtailment to 1,310 h/yr (TDTR85)
    at.slider(key="ff_curtail_hours").set_value(1310).run()
    assert not at.exception, [e.message for e in at.exception]
    text_tdtr = _all_text(at)
    assert "EUR 46/MWh" in text_tdtr
    assert "Industrial DSR" in text_tdtr
    assert text_4h != text_tdtr

    # Switch allocation basis to R3
    at.selectbox(key="ff_alloc_rule").set_value("R3").run()
    assert not at.exception, [e.message for e in at.exception]
    text_r3 = _all_text(at)
    assert "ACM windows (R3)" in text_r3
    _assert_no_household_euros(text_r3, "fairness_flex (R3)")


# --------------------------------------------------------------------------- 3. Headline number consistency
@pytest.mark.skipif(not (ROOT / "results" / "dd_costs.csv").exists(), reason="results/ missing")
def test_headline_numbers_consistency() -> None:
    story_text = _all_text(_run_v2_page("story", mode="Plain-English Story"))
    fair_text = _all_text(_run_v2_page("fairness_flex", mode="Plain-English Story"))
    dg_text = _all_text(_run_v2_page("demand_grid", mode="Plain-English Story"))

    # 1,481 EUR M/yr cap & 1.64 GW shortfall
    assert "1,481" in story_text
    assert "1.64 GW" in story_text

    # 10.8-13.7 TWh trigger
    assert "10.8-13.7 TWh" in story_text
    assert "10.8-13.7 TWh" in dg_text

    # ~24-27%/24-28% household cost on ~20% electricity use (PBL KEV 2026 base + ACM 8 Oct draft weights)
    assert "20%" in story_text
    assert "24-27%" in story_text or "24-28%" in story_text
    assert "20%" in fair_text
    assert "24-27%" in fair_text or "24-28%" in fair_text

    # ~46 EUR/MWh vs ~14k EUR/MWh flex gap
    assert "EUR 46/MWh" in story_text
    assert "EUR 14,000/MWh" in story_text or "13,823" in story_text
    assert "EUR 46/MWh" in fair_text
    assert "13,823" in fair_text or "14,000" in fair_text or "13,800-14,700" in fair_text


# --------------------------------------------------------------------------- 4. Pure results/ execution & zero deprecated APIs
def test_app_v2_reads_only_results() -> None:
    for py_file in (ROOT / "app_v2").rglob("*.py"):
        src = py_file.read_text(encoding="utf-8")
        assert "data/raw" not in src and "data\\raw" not in src, f"Raw data path found in {py_file}"
        assert "data/processed" not in src and "data\\processed" not in src, f"Processed data path found in {py_file}"


def test_app_v2_no_deprecated_use_container_width(capsys: pytest.CaptureFixture[str]) -> None:
    for py_file in (ROOT / "app_v2").rglob("*.py"):
        src = py_file.read_text(encoding="utf-8")
        assert "use_container_width" not in src, f"Deprecated use_container_width found in {py_file}"

    for page in PAGES:
        _run_v2_page(page, mode="Plain-English Story")
    captured = capsys.readouterr()
    combined = f"{captured.out}\n{captured.err}"
    assert "use_container_width" not in combined, f"Streamlit deprecation warning emitted:\n{combined}"


def test_plotly_layout_empty_title_omits_json_title() -> None:
    import json
    import sys

    import plotly.graph_objects as go

    if str(ROOT) not in sys.path:
        sys.path.insert(0, str(ROOT))
    from app_v2 import theme  # noqa: E402

    fig = theme.plotly_layout(go.Figure(), title="", legend=True)
    assert fig.layout.title.text is None
    layout_json = json.loads(fig.to_json())["layout"]
    assert "title" not in layout_json
    assert "title" not in layout_json.get("legend", {})


# --------------------------------------------------------------------------- 5. Public v2 polish & clearing-curve clip
@pytest.mark.skipif(not (ROOT / "results" / "dd_costs.csv").exists(), reason="results/ missing")
def test_clearing_curve_keeps_closing_gas_block_up_to_16_4_gw() -> None:
    import sys

    if str(ROOT) not in sys.path:
        sys.path.insert(0, str(ROOT))
    from app_v2 import data_bridge as db  # noqa: E402
    from app_v2.pages import auction_lab  # noqa: E402

    sc = db.supply_curve_data(
        case="coordinated",
        y1_regime="1yr_non_bankable",
        bids="clear",
        ipc=30.0,
        bid_rule="default",
        mec_gw=0.0,
    )
    fig = auction_lab._build_clearing_figure(sc, "coordinated", "1yr_non_bankable", "clear", 0.0)
    supply_trace = next(t for t in fig.data if getattr(t, "name", "") == "Supply stack (derated bids)")
    assert max(float(x) for x in supply_trace.x) >= 16.35, (
        f"Expected closing-gas block truncated at ~16.4 GW, got max x = {max(supply_trace.x)}"
    )
    assert max(float(y) for y in supply_trace.y) >= 34.0, (
        f"Expected exempt closing-gas bid at 34.8 kEUR/MW/yr, got max y = {max(supply_trace.y)}"
    )
    assert sc["target_gw"] <= max(float(x) for x in supply_trace.x)


@pytest.mark.skipif(not (ROOT / "results" / "dd_costs.csv").exists(), reason="results/ missing")
def test_public_entrypoints_about_box_and_v1_backup() -> None:
    for entry in (ROOT / "app" / "streamlit_app.py", ROOT / "app_v2" / "streamlit_app.py"):
        at = AppTest.from_file(str(entry), default_timeout=120)
        at.run()
        assert not at.exception, [e.message for e in at.exception]
        text = _all_text(at)
        assert "Mukunda Badarinath" in text
        assert "Not a substitute for TenneT's own models" in text
        assert "brief.pdf" in text and "report.pdf" in text and "nl-capacity-mechanism" in text
        assert "Four Open Questions for Market Design" in text

    # v1 backup remains runnable
    at_v1 = AppTest.from_file(str(ROOT / "app" / "streamlit_app_v1.py"), default_timeout=120)
    at_v1.run()
    assert not at_v1.exception, [e.message for e in at_v1.exception]


def test_app_v2_no_v1_backup_or_imperative_takeaways() -> None:
    forbidden = (
        "v1 backup",
        "four takeaways for tennet",
        "publish the 'datacenters & ict' split",
        "test bid-shading risk",
    )
    for py_file in (ROOT / "app_v2").rglob("*.py"):
        low = py_file.read_text(encoding="utf-8").lower()
        for phrase in forbidden:
            assert phrase not in low, f"Forbidden phrase {phrase!r} found in {py_file}"

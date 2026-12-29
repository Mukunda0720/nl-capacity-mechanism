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
    assert "Will Data Centres Make the Netherlands Need More Backup Power?" in text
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
    assert "At 7.0 TWh" in text_low
    assert "stay below the 10.8-13.7 TWh range" in text_low

    # Move slider into uncertainty zone (12.0 TWh)
    at.slider(key="story_dc_slider").set_value(12.0).run()
    assert not at.exception, [e.message for e in at.exception]
    text_mid = _all_text(at)
    assert "At 12.0 TWh" in text_mid
    assert "inside the 10.8-13.7 TWh range" in text_mid

    # Move slider above trigger (20.0 TWh)
    at.slider(key="story_dc_slider").set_value(20.0).run()
    assert not at.exception, [e.message for e in at.exception]
    text_high = _all_text(at)
    assert "At 20.0 TWh" in text_high
    assert "above the 10.8-13.7 TWh range" in text_high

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
    assert "EUR 514 million a year" in text_base
    assert "Missing backup power" in text_base and "None" in text_base

    # 2. Only-NL 1-yr Y-1 Cliff (EUR 1,481 M/yr at the price cap, 1.64 GW short)
    at_cliff = _run_v2_page("auction_lab", mode="Plain-English Story", overrides=_preset_overrides("Only-NL 1-yr Y-1 Cliff"))
    text_cliff = _all_text(at_cliff)
    assert "1,481" in text_cliff
    assert "1.64 GW" in text_cliff

    # 3. Pay-as-Bid + Shading
    at_pab = _run_v2_page("auction_lab", mode="Plain-English Story", overrides=_preset_overrides("Pay-as-Bid + Shading"))
    text_pab = _all_text(at_pab)
    assert "EUR 446 million a year" in text_pab and "Average price paid" in text_pab

    # 4. Cross-Border Relief (closes the 1.64 GW shortfall)
    at_xb = _run_v2_page("auction_lab", mode="Plain-English Story", overrides=_preset_overrides("Cross-Border Relief"))
    text_xb = _all_text(at_xb)
    assert "None" in text_xb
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

    # Switch scenario preset to first option (visible-routes floor) and last option (what-if +500 MW)
    radio = at.radio(key="dg_scenario_preset")
    assert len(list(radio.options)) == 3
    opts = list(_bridge().demand_paths_data()["scenario_presets"])  # the page shows plain names for these keys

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
    assert "data centre" in text_4h.lower()
    assert "EUR 14,000/MWh" in text_4h

    # Slide curtailment to 1,310 h/yr (TDTR85)
    at.select_slider(key="ff_curtail_hours").set_value(1310).run()
    assert not at.exception, [e.message for e in at.exception]
    text_tdtr = _all_text(at)
    assert "EUR 46/MWh" in text_tdtr
    # The unsourced asset-class value bands were removed; only published values may be shown
    assert "Industrial DSR" not in text_tdtr and "Best-Fit" not in text_tdtr
    assert "USD 913" in text_tdtr and "EUR 68,887" in text_tdtr and "EUR 46/MWh" in text_tdtr
    assert text_4h != text_tdtr

    # Switch allocation basis to R3
    at.selectbox(key="ff_alloc_rule").set_value("R3").run()
    assert not at.exception, [e.message for e in at.exception]
    text_r3 = _all_text(at)
    assert "23.5% of the bill" in text_r3
    _assert_no_household_euros(text_r3, "fairness_flex (R3)")


# --------------------------------------------------------------------------- 3. Headline number consistency
@pytest.mark.skipif(not (ROOT / "results" / "dd_costs.csv").exists(), reason="results/ missing")
def test_headline_numbers_consistency() -> None:
    story_text = _all_text(_run_v2_page("story", mode="Plain-English Story"))
    fair_text = _all_text(_run_v2_page("fairness_flex", mode="Plain-English Story"))
    dg_text = _all_text(_run_v2_page("demand_grid", mode="Plain-English Story"))

    # EUR 1,481 M/yr & 1.64 GW shortfall
    assert "1,481" in story_text
    assert "1.64 GW" in story_text

    # 10.8-13.7 TWh trigger
    assert "10.8-13.7 TWh" in story_text
    assert "10.8-13.7 TWh" in dg_text

    # 23-27% household cost on ~20% electricity use (PBL KEV 2026 base + ACM 8 Oct draft weights)
    assert "20%" in story_text
    assert "23-27%" in story_text
    assert "20%" in fair_text
    assert "23-27%" in fair_text and "23.5%" in fair_text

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
    supply_trace = next(t for t in fig.data if getattr(t, "name", "") in ("Supply stack (derated bids)", "Plants, cheapest first"))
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
        assert "Four Questions Still Open" in text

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


# --------------------------------------------------------------------------- 6. Defensibility fixes, 28 December 2026
def _bridge():
    import sys

    if str(ROOT) not in sys.path:
        sys.path.insert(0, str(ROOT))
    from app_v2 import data_bridge

    return data_bridge


def test_only_nl_need_uses_2030_values() -> None:
    db = _bridge()
    hm = db.headline_metrics()
    assert db.evaluate_demand_point(9.4)["only_nl_need_gw"] == pytest.approx(2.81, abs=0.005)
    assert db.evaluate_demand_point(hm["mvz_high_cbs_equiv_2030_twh"])["only_nl_need_gw"] == pytest.approx(3.70, abs=0.005)


def test_allocation_converts_cbs_to_mvz_definition() -> None:
    s = _bridge().allocation_data(cost_meur=514.0, dc_twh=9.4)["summary"]
    assert s["hh_energy_share"] == pytest.approx(0.199, abs=0.001)
    assert s["hh_r3_share"] == pytest.approx(0.235, abs=0.001)
    assert s["hh_planned_share"] == pytest.approx(0.270, abs=0.001)


@pytest.mark.parametrize("case", ["coordinated", "only NL"])
@pytest.mark.parametrize("regime", ["1yr_non_bankable", "multiyear_backstop"])
@pytest.mark.parametrize("bids", ["clear", "cost", "shaded"])
@pytest.mark.parametrize("bid_rule", ["default", "Belgian-calibrated"])
def test_plotted_stack_reproduces_saved_cost(case: str, regime: str, bids: str, bid_rule: str) -> None:
    """The bids drawn on the chart add up to the cost in results/, for every design and cross-border level."""
    db = _bridge()
    for ipc in (25.0, 30.0):
        for mec in (0.0, 1.5, 2.5, 3.7):
            s = db.supply_curve_data(case, regime, bids, ipc, bid_rule, mec)
            c = s["curve"]
            taken = (s["target_gw"] - (c.cum_gw - c.gw)).clip(lower=0.0).clip(upper=c.gw)
            price = {"clear": s["clearing_price_keur"], "cost": c.bid, "shaded": c.shaded_bid}[bids]
            total = float((taken * price).sum()) + s["new_build_gw"] * s["net_cone_keur"]
            assert total == pytest.approx(s["auction_cost_meur"], abs=0.01)
            assert s["avg_price_keur"] * s["cleared_gw"] == pytest.approx(s["auction_cost_meur"], abs=0.01)


def test_only_nl_average_price_and_new_build() -> None:
    db = _bridge()
    short = db.supply_curve_data("only NL", "1yr_non_bankable", "shaded")
    assert short["avg_price_keur"] == pytest.approx(30.6, abs=0.05)
    long = db.supply_curve_data("only NL", "multiyear_backstop", "clear")
    assert long["domestic_cap_gw"] == pytest.approx(16.40, abs=0.005)
    assert long["new_build_gw"] == pytest.approx(1.64, abs=0.005)


def test_belgian_rule_constant_matches_model() -> None:
    db = _bridge()
    src = (ROOT / "src" / "checkpoint2_v3.py").read_text(encoding="utf-8")
    assert f"R_BELGIAN = {db.R_BELGIAN}" in src


def test_waterfall_uses_one_bid_rule() -> None:
    hm = _bridge().headline_metrics()
    shading = hm["coord_default_shaded_meur"] - hm["coord_default_cost_meur"]
    gap = hm["coord_pac_meur"] - hm["coord_default_shaded_meur"]
    assert hm["shading_swing_low_meur"] <= shading <= hm["shading_swing_high_meur"] + 1e-6
    assert hm["pricing_swing_shaded_low_meur"] <= gap <= hm["pricing_swing_shaded_high_meur"] + 1e-6


def test_design_levers_share_one_measure() -> None:
    db = _bridge()
    lv = db.design_levers_data("only NL", "1yr_non_bankable", 30.0, "default", "clear")
    d = lv["levers"].set_index("lever")
    sizing = next(i for i in d.index if i.startswith("Volume"))
    # Both targets exceed the available plants, so a smaller target changes neither the bill nor the shortage.
    assert d.loc[sizing, "delta_meur"] == pytest.approx(0.0, abs=0.01)
    coord = db.design_levers_data("coordinated", "1yr_non_bankable", 30.0, "default", "clear")["levers"].set_index("lever")
    assert coord.loc[sizing, "delta_meur"] == pytest.approx(-196.4, abs=0.1)
    # total cost change = auction cost change + change in the value of missing capacity
    from src import procurement as pr

    missing = db.supply_curve_data("only NL", "1yr_non_bankable", "clear")["unserved_gw"]
    diff = d["auction_delta_meur"] + (d["shortfall_gw"] - missing) * pr.SHORT_COST
    assert (diff - d["delta_meur"]).abs().max() < 0.01
    assert not any("closing gas" in i.lower() for i in d.index), "stress tests must not sit among the design choices"
    assert len(lv["stress"]) == 4


def test_v2_wording_that_must_not_return() -> None:
    forbidden = (
        "historical weather",
        "historical climate",
        "more than demand",
        "allowed interruption",
        "asset_bands",
        "best-fit",
        "adequacy_response_curve",
        "identity (mvz 2026 fn. 20)",
        "tennet's central run",
        "tennet sensitivity case",
        "need returns</b>",
    )
    for py_file in (ROOT / "app_v2").rglob("*.py"):
        low = py_file.read_text(encoding="utf-8").lower()
        for phrase in forbidden:
            assert phrase not in low, f"{phrase!r} found in {py_file}"


def test_import_room_leaves_out_nov_dec_2026() -> None:
    h = _bridge().jao_fbmc_data()["highlights"]
    assert h["sampled_hours_earlier"] == 2376
    assert h["share_ge_3_7_gw_pct"] == pytest.approx(71.6, abs=0.1)


def test_trade_balance_and_trigger_uncertainty() -> None:
    import pandas as pd

    d = _bridge().trade_balance_data().set_index("year").net_export_twh
    assert d[2025] == pytest.approx(14.048) and d[2015] == pytest.approx(-8.748) and list(d.index) == list(range(2015, 2026))
    u = pd.read_csv(ROOT / "results" / "trigger_uncertainty.csv")
    r = u[(u.year == 2028) & u.method.str.startswith("TenneT")].iloc[0]
    assert (r.p5_h, r.p95_h) == pytest.approx((3.7, 5.3), abs=0.1)  # TenneT publishes 3.7 to 5.3 h (MVZ 2026, p. 28)
    assert r.twh_straight == pytest.approx(3.5, abs=0.1) and r.twh_curved == pytest.approx(6.0, abs=0.1)


# --------------------------------------------------------------------------- 7. Two readers, one story
PLAIN_JARGON = (
    "p10", "p50", "p90", "kEUR", "M/yr", "MVZ", "IPC", "net CONE", "Y-1", "LOLE", "VoLL", "derated", "pay-as-bid", "pay-as-cleared",
    "shading", "Only NL", "minNL", "CISAF", "R2", "R3", "TDTR85", "ICT", "ERAA", "flat load", "coordinated", "Dunkelflaute", "net import", "congested",
)


def _visible_text(at: AppTest) -> list[str]:
    """Text blocks a visitor sees without the glossary, the source list and the CSS."""
    out = []
    for m in list(at.markdown) + list(at.caption):
        raw = str(m.value)
        if "<style" in raw or "What we use it for" in raw or "| Per MWh |" in raw:
            continue
        out.append(re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", raw)).strip())
    return [t for t in out if t]


def _chart_text(at: AppTest) -> list[str]:
    """Labels a visitor can read on the charts: legends, axes, notes and category names."""
    import json

    out: list[str] = []
    for el in at.get("plotly_chart"):
        fig = json.loads(el.proto.spec)
        lay = fig["layout"]
        out += [str(a.get("text", "")) for a in lay.get("annotations", [])]
        out += [str((lay.get(ax, {}).get("title") or {}).get("text", "")) for ax in ("xaxis", "yaxis")]
        for tr in fig["data"]:
            out.append(str(tr.get("name", "")))
            for k in ("x", "y", "text"):
                v = tr.get(k)
                out += [str(s) for s in v if isinstance(s, str)] if isinstance(v, list) else []
    return [re.sub(r"<[^>]+>", " ", s) for s in out if s]


@pytest.mark.parametrize("page", PAGES)
def test_plain_mode_has_no_jargon(page: str) -> None:
    at = _run_v2_page(page, mode="Plain-English Story")
    text = " ".join(_visible_text(at))
    text += " " + " ".join(_chart_text(at))
    found = [w for w in PLAIN_JARGON if re.search(rf"(?<![A-Za-z0-9]){re.escape(w)}(?![A-Za-z0-9])", text, re.IGNORECASE)]
    assert not found, f"{page} (Plain-English) uses expert terms: {found}"


@pytest.mark.parametrize("page", PAGES)
@pytest.mark.parametrize("mode", AUDIENCE_MODES)
def test_text_blocks_stay_short(page: str, mode: str) -> None:
    """Bullets and boxes hold one idea: at most 80 words each, and few long sentences."""
    blocks = [b for t in _visible_text(_run_v2_page(page, mode=mode)) for b in re.split(r"(?:^| )- (?=\*\*)", t)]
    longest = max(blocks, key=lambda b: len(b.split()))
    assert len(longest.split()) <= 80, f"{page} ({mode}) has a {len(longest.split())}-word block: {longest[:80]}"
    assert not any("\u2014" in b for b in blocks), f"{page} ({mode}) uses an em-dash"


@pytest.mark.parametrize("page", PAGES)
def test_choices_survive_a_mode_switch(page: str) -> None:
    """Labels differ per mode, which makes Streamlit reset widgets unless the page restores them."""
    script = f"""
import sys
sys.path.insert(0, r"{ROOT}")
import streamlit as st
from app_v2.pages import {page} as view
st.session_state["audience_mode"] = st.session_state.get("test_mode", "Plain-English Story")
view.render()
"""
    changed = {
        "story": {"story_dc_slider": 16.0, "story_multiyear_toggle": True},
        "auction_lab": {"al_case": "only NL", "al_shading": "cost", "al_ipc": 25.0, "al_mec": 2.5},
        "demand_grid": {"dg_scenario_preset": "Back-test corrected", "dg_show_2035": True},
        "fairness_flex": {"ff_alloc_rule": "R3", "ff_cost_choice": 2, "ff_dc_twh": 14.0, "ff_curtail_hours": 100},
    }[page]
    at = AppTest.from_string(script, default_timeout=120).run()
    if page == "auction_lab":
        at.session_state["test_mode"] = "Technical Deep-Dive"
        at.run()
        assert at.session_state["al_shading"] == "shaded" and "EUR 446 M/yr" in _all_text(at)
        at.session_state["test_mode"] = "Plain-English Story"
        at.run()
    for key, value in changed.items():
        at.session_state[key] = value
    at.run()
    for mode in ("Technical Deep-Dive", "Plain-English Story"):
        at.session_state["test_mode"] = mode
        at.run()
        assert not at.exception, [e.message for e in at.exception]
        assert not at.warning, [w.value for w in at.warning]
        for key, value in changed.items():
            assert at.session_state[key] == value, f"{key} was reset when switching to {mode}"

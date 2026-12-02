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

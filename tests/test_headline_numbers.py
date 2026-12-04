"""Number trace: every headline number in the brief, README and dashboard Overview (and the C1 values in the report)
matches its results file.

The registry is tests/numbers.yaml. For each entry the test reads the source, applies the filter, aggregation, scale
and rounding, and compares with the registered value. A second test checks that each registered number appears in
each document as registered. The Overview is checked on its rendered text in the default state.
"""
from __future__ import annotations

import importlib
import math
import re
from functools import lru_cache
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

yaml = pytest.importorskip("yaml")

ROOT = Path(__file__).resolve().parents[1]
RESULTS = ROOT / "results"
REGISTRY = yaml.safe_load((Path(__file__).with_name("numbers.yaml")).read_text(encoding="utf-8"))["numbers"]
DOCS = {"brief": ROOT / "report" / "brief.md", "readme": ROOT / "README.md", "report": ROOT / "report" / "report.md"}


def _round(x: float, d: int) -> float:
    """Half away from zero, as the documents round."""
    f = 10.0 ** d
    return math.copysign(math.floor(abs(x) * f + 0.5), x) / f


@lru_cache(maxsize=None)
def _csv(name: str) -> pd.DataFrame:
    return pd.read_csv(RESULTS / name)


def _select(df: pd.DataFrame, flt: dict) -> pd.DataFrame:
    mask = np.ones(len(df), bool)
    for col, want in flt.items():
        s = df[col]
        if isinstance(want, list):
            mask &= s.astype(str).isin([str(w) for w in want])
        elif isinstance(want, bool):
            mask &= s.astype(str).str.lower() == str(want).lower()
        elif isinstance(want, (int, float)) and pd.api.types.is_numeric_dtype(s):
            mask &= np.isclose(s.to_numpy(float), float(want))
        else:
            mask &= s.astype(str) == str(want)
    return df[mask]


def _agg(rows: pd.DataFrame, col: str, how: str, eid: str) -> float:
    assert len(rows), f"{eid}: filter selects no rows"
    if how == "only":
        assert len(rows) == 1, f"{eid}: filter selects {len(rows)} rows, expected one"
        return float(rows[col].iat[0])
    return float(getattr(rows[col], how)())


def source_value(e: dict) -> float:
    if e["file"].startswith("python:"):
        mod, attr = e["file"].split(":", 1)[1].strip().split(":")
        raw = float(getattr(importlib.import_module(mod), attr))
    else:
        df = _csv(e["file"])
        how = e.get("agg", "only")
        raw = _agg(_select(df, e["filter"]), e["column"], how, e["id"])
        if "minus" in e:
            raw -= _agg(_select(df, e["minus"]), e["column"], how, e["id"])
    return _round(raw * e.get("scale", 1), e["round"])


def _norm(s: str) -> str:
    return re.sub(r"\s+", " ", s)


@lru_cache(maxsize=None)
def doc_text(doc: str) -> str:
    if doc in DOCS:
        return _norm(DOCS[doc].read_text(encoding="utf-8"))
    return _norm(_overview_text())


def _overview_text() -> str:
    pytest.importorskip("streamlit")
    if not (RESULTS / "dash_policy_grid.csv.gz").exists():
        pytest.skip("dashboard grid missing")
    from streamlit.testing.v1 import AppTest
    from tests.test_app_pages import TEMPLATE
    at = AppTest.from_string(TEMPLATE.format(app=ROOT / "app", root=ROOT, page="overview"), default_timeout=180)
    at.run()
    assert not at.exception, [x.message for x in at.exception]
    parts = []
    for kind in ("title", "header", "subheader", "markdown", "caption", "info", "text"):
        parts += [str(x.value) for x in getattr(at, kind)]
    for m in at.metric:
        parts += [str(m.label), str(m.value), str(getattr(m, "help", "") or "")]
    return "\n".join(parts)


IDS = [e["id"] for e in REGISTRY]


def test_registry_ids_unique():
    assert len(IDS) == len(set(IDS))


@pytest.mark.parametrize("e", REGISTRY, ids=IDS)
def test_number_matches_results_file(e: dict) -> None:
    got = source_value(e)
    assert got == pytest.approx(float(e["value"]), abs=1e-9), f"{e['id']}: results give {got}, registry says {e['value']}"


@pytest.mark.parametrize("doc,e", [(d, e) for e in REGISTRY for d in e["docs"]],
                         ids=[f"{d}-{e['id']}" for e in REGISTRY for d in e["docs"]])
def test_number_appears_in_document(doc: str, e: dict) -> None:
    text = e["text"][doc] if isinstance(e["text"], dict) else e["text"]
    assert _norm(text) in doc_text(doc), f"{e['id']}: '{text}' not found in {doc}"

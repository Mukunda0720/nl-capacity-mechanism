"""Tests for the empirical JAO Core Flow-Based Market Coupling cross-check (src/jao_fbmc_check.py)."""
from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd

from src import jao_fbmc_check as jf

ROOT = Path(__file__).resolve().parents[1]
RESULTS = ROOT / "results"


def test_jao_fbmc_results_exist_and_are_valid():
    hourly = pd.read_csv(RESULTS / "jao_fbmc_nl_hourly.csv")
    summary = pd.read_csv(RESULTS / "jao_fbmc_summary.csv")
    cnecs = pd.read_csv(RESULTS / "jao_fbmc_binding_cnecs.csv")

    assert len(hourly) >= 2000
    assert {"timestamp_utc", "winter_season", "max_import_gw", "max_export_gw", "realized_import_gw", "max_shadow_price"} <= set(hourly.columns)
    # Sign convention check: -minNL / 1000 gives positive GW import headroom in Core FBMC
    assert (hourly["max_import_gw"] > 0.0).all()
    assert (hourly["max_shadow_price"] >= 0.0).all()

    assert len(summary) >= 6
    assert (summary["n_hours"] > 0).all()
    assert (summary["p05_gw"] <= summary["p10_gw"] + 1e-9).all()
    assert (summary["p10_gw"] <= summary["p25_gw"] + 1e-9).all()
    assert (summary["p25_gw"] <= summary["p50_gw"] + 1e-9).all()
    for col in ("share_ge_1_5_gw", "share_ge_2_5_gw", "share_ge_3_7_gw"):
        assert ((summary[col] >= 0.0) & (summary[col] <= 1.0)).all()
    assert (summary["share_ge_1_5_gw"] >= summary["share_ge_2_5_gw"] - 1e-9).all()
    assert (summary["share_ge_2_5_gw"] >= summary["share_ge_3_7_gw"] - 1e-9).all()

    assert len(cnecs) > 0
    assert (cnecs["binding_hours"] > 0).all()
    assert (cnecs["mean_shadow_price"] >= 50.0).all()
    assert (cnecs["max_shadow_price"] >= cnecs["mean_shadow_price"] - 1e-9).all()


def test_jao_summary_recomputed_matches_saved():
    hourly = pd.read_csv(RESULTS / "jao_fbmc_nl_hourly.csv")
    rebuilt = jf.build_summary(hourly)
    saved = pd.read_csv(RESULTS / "jao_fbmc_summary.csv")
    assert list(rebuilt["slice"]) == list(saved["slice"])
    assert np.allclose(rebuilt["p10_gw"], saved["p10_gw"], atol=1e-9)
    assert np.allclose(rebuilt["p50_gw"], saved["p50_gw"], atol=1e-9)
    assert np.allclose(rebuilt["share_ge_2_5_gw"], saved["share_ge_2_5_gw"], atol=1e-9)
    assert np.allclose(rebuilt["share_ge_3_7_gw"], saved["share_ge_3_7_gw"], atol=1e-9)

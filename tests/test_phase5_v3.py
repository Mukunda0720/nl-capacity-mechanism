"""Checks for the T-1 market-power rerun on the CISAF-compliant baseline (src/t1_power_cisaf.py)."""
import numpy as np
import pytest

from src import procurement as pr
from src import t1_power_cisaf as tp


@pytest.fixture(scope="module")
def row():
    gaps = pr.load_gaps()[:400]
    return tp.run("default", "sloped", "coordinated", pr.MOTHBALL, gaps, "all plants", True, n_perm=40)


def test_evidence_sizing_lowers_pivotal_share(row):
    assert row["evidence: pivotal share mean"] <= row["MVZ high: pivotal share mean"]
    assert row["evidence: mean T-1 existing GW"] < row["MVZ high: mean T-1 existing GW"]


def test_t4_price_bound_not_below_cost_bids(row):
    assert row["total MVZ high, T-4 price"] >= row["total MVZ high, cost bids"] - 1e-9
    assert row["total evidence, T-4 price"] >= row["total evidence, cost bids"] - 1e-9


def test_pivotal_at_cap_raises_cost(row):
    assert row["total MVZ high, pivotal at cap"] >= row["total MVZ high, cost bids"] - 1e-9
    assert np.isfinite(row["sizing saving, pivotal at cap"])


def test_fewer_plants_more_concentration():
    gaps = pr.load_gaps()[:400]
    a = tp.run("default", "sloped", "coordinated", pr.MOTHBALL, gaps, "all plants", True, n_perm=40)
    c = tp.run("default", "sloped", "coordinated", pr.MOTHBALL, gaps, "confirmed only", False, n_perm=40)
    assert c["MVZ high: pivotal share mean"] >= a["MVZ high: pivotal share mean"]

"""Tests for src/dc_demand.py. Validation item 1 and basic sanity of the Monte Carlo."""
from dataclasses import replace

import numpy as np
import pytest
from scipy import stats

from src import dc_demand as dc

SMALL = dc.Params(n_draws=500)


@pytest.fixture(scope="module")
def sim():
    return dc.simulate(SMALL)


def test_2025_reproduces_cbs(sim):
    """Validation 1: 2025 data-centre use equals CBS's 5,664 GWh in every draw."""
    assert np.allclose(sim["twh"][:, 0], 5.664)


def test_calibration_matches_clean_up():
    """Calibration: 37 GW removed / (37 + 35.0 GW left at end-2025) = 51.4% of queued MW below a 25% build chance."""
    m = dc.fit_beta_mean(0.25)
    assert round(m, 2) == 0.31
    share_below = stats.beta.cdf(0.25, 2 * m, 2 * (1 - m))
    assert round(share_below, 3) == 0.514
    assert share_below == pytest.approx(37.0 / 72.0, abs=1e-9)   # TenneT 2025 clean-up, Netbeheer NL end-2025 queue


def test_existing_fleet_calibrated_to_cbs_growth():
    """Year one adds 12% (CBS) when the unused pool allows it, and never more than the pool."""
    util = np.array([0.6, 0.8, 0.45])
    unused = np.array([800.0, 1200.0, 500.0])
    load = dc.existing_load(unused, util, 0.12)
    assert load[0, 0] == pytest.approx(dc.L25_MW)
    assert load[0, 1] == pytest.approx(1.12 * dc.L25_MW)
    cap = (dc.L25_MW + unused) * util
    assert (load <= np.maximum(cap, dc.L25_MW)[:, None] + 1e-6).all()
    assert (np.diff(load, axis=1) >= -1e-9).all()


def test_open_queue_only_adds_demand():
    closed = dc.simulate(SMALL)["twh"][:, -1].mean()
    open_ = dc.simulate(replace(SMALL, inflow_mw_yr=dc.NET_INFLOW_MW_YR))["twh"][:, -1].mean()
    assert open_ > closed


def test_breakeven_lead_interpolates():
    import pandas as pd
    scan = pd.DataFrame(dict(lead_mid_yr=[2.0, 3.0, 4.0], p50_2030=[20.0, 15.0, 10.0]))
    assert dc.breakeven_lead(scan, 12.5) == pytest.approx(3.5)
    assert dc.breakeven_lead(scan, 25.0) is None


def test_fixed_seed_reproducible(sim):
    again = dc.simulate(SMALL)
    assert np.array_equal(sim["twh"], again["twh"])


def test_demand_never_falls(sim):
    assert (np.diff(sim["twh"], axis=1) >= -1e-9).all()


def test_built_within_queue(sim):
    assert (sim["built_mw"] <= SMALL.queue_mw + 1e-6).all()
    assert (sim["built_share"] <= 1.0).all()


def test_nh_cap_binds_when_small():
    p = replace(SMALL, nh_cap_mw=50.0, p_star=(0.6, 0.6))
    q = dc.queue_blocks(p)
    out = dc.simulate(p)
    free = dc.simulate(replace(p, nh_cap_mw=None))
    nh_queue = q[q.area == "Noord-Holland"].mw.sum()
    assert nh_queue > 50
    assert out["built_mw"].mean() < free["built_mw"].mean()


def test_higher_decay_lowers_demand():
    lo = dc.simulate(replace(SMALL, decay=(0.04, 0.04)))["twh"][:, -1].mean()
    hi = dc.simulate(replace(SMALL, decay=(0.12, 0.12)))["twh"][:, -1].mean()
    assert hi < lo


def test_queue_blocks_sum_to_queue():
    q = dc.queue_blocks(SMALL)
    assert q.mw.sum() == pytest.approx(SMALL.queue_mw)


def test_implied_build_rate_formula():
    b = dc.implied_build_rate()
    r = b[(b.scenario == "high") & (b.year == 2030) & (b.util == 0.60)].iloc[0]
    assert r.mw_running == pytest.approx(11.5e6 / (8760 * 0.60))

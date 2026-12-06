"""Tests for the Phase 4 modules: volume, scarcity, procurement, allocation."""
from __future__ import annotations

import numpy as np
import pytest

from src import allocation as al
from src import procurement as pr
from src import procurement_review as rv
from src import scarcity as sc
from src import volume as vol


def test_volume_identity_cases():
    g = np.array([0.0, 0.39, 0.4, 1.0])
    assert np.allclose(vol.need_coordinated(g), [0.4, 0.01, 0.0, 0.0])
    assert np.allclose(vol.need_only_nl(np.zeros(1), 2030), 3.7)
    q = vol.question5().set_index("gap_gw")
    assert q.loc[0.39, "only_nl_need_gw"] == pytest.approx(3.641 - 0.39, abs=0.01)


def test_top_n_mask_counts():
    rng = np.random.default_rng(0)
    m = sc.top_n_mask(rng.normal(size=(3, 500)), 37)
    assert (m.sum(axis=1) == 37).all()


def test_clearing_price_monotone_and_new_build_above_supply():
    m = pr.Market()
    top = pr.supply_curve(m).cum_gw.iat[-1]
    v = np.linspace(0, top + 3, 400)
    p, marg = pr.clear(v, m)
    assert (np.diff(p) >= -1e-12).all()
    assert np.allclose(p[v > top + 1e-6], pr.net_cone(m))
    assert (marg[v > top + 1e-6] == "New OCGT").all()


def test_cost_split_is_exact():
    gaps = np.linspace(0.0, 1.5, 50)
    for case in pr.CASES:
        d = pr.cost_split(gaps, case, pr.Market())
        assert np.allclose(d.volume_part + d.price_part, d.cost_h - d.cost_i)


def test_newsvendor_closed_form_matches_simulation():
    rng = np.random.default_rng(1)
    v = 15 + rng.normal(0, 0.3, 4000)
    r = pr.newsvendor_check(v, pr.Market())
    assert r["q_simulated"] == pytest.approx(r["q_closed"], abs=0.01)


# Gap = MVZ high volume less the draw's need (GW). Coordinated: MVZ high is 14.80 GW and the existing fleet 14.40 GW,
# so a gap above 0.4 puts the draw below the fleet, as every real draw is (gaps 0.54 to 1.21), and a gap near -2.46
# puts it at the step to new build (17.26 GW). Only NL: MVZ high is 18.04 GW, so a gap near 0.78 straddles the step.
# Negative gaps (draws above MVZ high) do not occur in the 10,000 draws but must not break the property.
GAP_CASES = [("coordinated", 1.2), ("coordinated", 0.4), ("coordinated", -0.8), ("coordinated", -2.46),
             ("only NL", 1.5), ("only NL", 0.78), ("only NL", -0.5)]


@pytest.mark.parametrize("design", ["clear", "sloped"])
@pytest.mark.parametrize("case,gap_centre", GAP_CASES)
def test_uncertainty_part_is_never_negative(design, case, gap_centre):
    """Same two-stage design (T-4 target, then T-1 top-up): not knowing the draw never lowers the expected cost.

    The uncertain policy picks one T-4 target for all draws. With perfect foresight each draw may pick its own, and
    the uncertain choice is one of its options, so C_2 >= PF2 must hold, with and without the reliability condition,
    for draws below the existing fleet, across the step to new build and above MVZ high."""
    rng = np.random.default_rng(2)
    gaps = gap_centre + rng.normal(0, 0.3, 2000)
    _, d = rv.policies(case, gaps, pr.Market(pricing=design))
    assert d["cost_of_uncertainty_free"] >= -1e-9
    assert d["cost_of_uncertainty_reliable"] >= -1e-9
    assert d["pf2"] <= d["pf1"] + 1e-9


def test_split_across_build_step_can_beat_single_auction_perfect_foresight():
    """Segmentation: when the draws straddle the step to new build, buying at T-4 below the step and topping up from
    existing units at T-1 is cheaper than buying each draw's own need in one auction with perfect foresight, because
    the T-1 MW do not set the T-4 price."""
    rng = np.random.default_rng(2)
    v = 17 + rng.normal(0, 0.3, 2000)
    m = pr.Market()
    assert (v < pr.supply_curve(m).cum_gw.iat[-1]).any() and (v > pr.supply_curve(m).cum_gw.iat[-1]).any()
    single_pf = float(np.mean(v * pr.clear(v, m)[0]))
    two_stage_uncertain = float(pr.expected_cost(np.arange(15.0, 19.0, 0.05), v, m).total.min())
    assert two_stage_uncertain < single_pf


def test_shares_sum_to_one():
    rng = np.random.default_rng(3)
    g = {k: rng.random((2, 100)) for k in "abcd"}
    w = rng.random((2, 100))
    assert sum(al.shares(g, w).values()) == pytest.approx(1.0)


def test_hp_shift_keeps_energy_and_lowers_winter_peak():
    rng = np.random.default_rng(4)
    hp = rng.random((2, al.H))
    out = al._shift_hp(hp, 0.3)
    assert out.sum() == pytest.approx(hp.sum())
    cal = sc.calendar()
    peak = (cal.month.isin([1, 2, 12]) & cal.hour.between(17, 21)).to_numpy()
    assert out[:, peak].sum() < hp[:, peak].sum()


def test_battery_never_raises_offtake():
    base = np.broadcast_to(2650.0 * al.e1a_shape(), (al.NW, al.H)).copy()
    assert (al._pv_battery(base, True) <= al._pv_battery(base, False) + 1e-9).all()


def test_threshold_x_matches_coordinated_need():
    rng = np.random.default_rng(5)
    twh = 9 + rng.normal(0, 0.5, 1000)
    x = vol.threshold_mw(twh, 2030)
    g = vol.gap_gw(twh, 2030)
    assert np.allclose(vol.need_coordinated(g - np.maximum(x, 0) / 1000)[x >= 0], 0.0, atol=1e-9)
    assert (vol.need_coordinated(g - (x + 1) / 1000) > 0).all()


def test_ict_share_shrinks_gap():
    twh = np.array([9.0, 10.0])
    assert (vol.gap_gw(twh, 2030, 0.25) < vol.gap_gw(twh, 2030)).all()


def test_pay_as_bid_never_costs_more_than_pay_as_clear():
    v = np.linspace(10, 20, 60)
    _, c_clear = pr.settle(v, pr.Market())
    _, c_bid = pr.settle(v, pr.Market(pricing="bid"))
    assert (c_bid <= c_clear + 1e-9).all()


def test_sloped_demand_equals_clear_when_new_build_marginal():
    m = pr.Market(pricing="sloped")
    top = pr.supply_curve(m).cum_gw.iat[-1]
    v = np.array([top + 0.8, top + 1.5])
    q, c = pr.settle(v, m)
    assert np.allclose(q, v, atol=0.003) and np.allclose(c / q, pr.net_cone(m), rtol=1e-3)


def test_ipc_caps_existing_bids():
    s = pr.supply_curve(pr.Market(ipc=25.0))
    assert s.bid.max() <= 25.0 + 1e-12


def test_combined_lolp_hits_target():
    rng = np.random.default_rng(6)
    comb = rng.normal(100_000, 8_000, (4, 2000))
    w = sc.combined_lolp(comb, target=10.0, sigma=1700.0)
    assert w.sum() / 4 == pytest.approx(10.0, rel=1e-3)


def test_voll_sloped_demand_and_t4_stage():
    m_sl = pr.Market(pricing="sloped")
    m_v69 = pr.Market(pricing="voll_sloped", voll=pr.VOLL)
    m_v30 = pr.Market(pricing="voll_sloped", voll=30_000.0)
    assert pr.demand_widths(m_sl) == (0.5, 0.5)
    assert pr.demand_widths(m_v30)[1] > pr.demand_widths(m_v69)[1] > 0.5

    v = np.array([13.0, 14.8, 17.5])
    q1, c1 = pr.settle(v, m_v69)
    q2, c2 = rv.t4_stage(v, m_v69)
    assert np.allclose(q1, q2)
    assert np.allclose(c1, c2)

    import pandas as pd
    dr = pd.read_csv(pr.RESULTS / "procurement_designs.csv")
    markets = set(dr["market"].unique())
    assert "pay-as-clear, VoLL-sloped (68.9 kEUR/MWh)" in markets
    assert "pay-as-clear, VoLL-sloped (30.0 kEUR/MWh)" in markets

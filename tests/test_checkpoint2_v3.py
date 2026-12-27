"""Checks for the changes after Checkpoint 2: the step rule, the cap exemption and the plant list."""
import numpy as np
import pytest

from src import checkpoint2_v3 as c2
from src import procurement as pr
from src import t1_ownership as t1


def _gaps():
    return np.linspace(0.3, 1.6, 200)       # GW below MVZ high, covers both sides of the closing-gas step


@pytest.mark.parametrize("r", [0.5, c2.R_BELGIAN])
def test_step_rule_equals_price_share(r):
    """price share = s / (s + f) holds exactly, draw by draw (Equation eq:steprule)."""
    df = pr.cost_split(_gaps(), "coordinated", pr.Market(r_exist=r))
    s = (df.p_h - df.p_i) / df.p_i
    f = (df.q_h - df.q_i) / df.q_h
    over = df.cost_h - df.cost_i
    ok = over > 1e-9
    assert np.allclose((df.price_part / over)[ok], (s / (s + f))[ok], atol=1e-9)


def test_cost_at_mvz_high_does_not_depend_on_bid_rule():
    v = pr.target_volume(np.zeros(1), "coordinated", pr.Market())
    a = pr.settle(v, pr.Market(r_exist=0.5))[1][0]
    b = pr.settle(v, pr.Market(r_exist=c2.R_BELGIAN))[1][0]
    assert a == pytest.approx(b)


def test_cost_vertical_matches_procurement_without_cap():
    m = pr.Market()
    v = pr.target_volume(_gaps(), "coordinated", m)
    assert np.allclose(c2.cost_vertical(v, m, None, "none"), pr.settle(v, m)[1])


@pytest.mark.parametrize("ipc", [25.0, 30.0])
def test_exempt_closing_units_cap_saves_nothing_at_mvz_high(ipc):
    m = pr.Market()
    v = pr.target_volume(np.zeros(1), "coordinated", m)
    assert c2.cost_vertical(v, m, ipc, "exempt")[0] == pytest.approx(c2.cost_vertical(v, m, None, "none")[0])
    assert c2.cost_vertical(v, m, ipc, "hybrid")[0] < c2.cost_vertical(v, m, None, "none")[0]


def test_plant_list_shares_sum_to_one_and_have_sources():
    for inc in (True, False):
        assert t1.owner_shares(inc).sum() == pytest.approx(1.0)
    assert all(src for *_, src in t1.PLANTS)


def test_cost_vertical_uses_canonical_supply_stack():
    assert not hasattr(c2, "_stack")
    if not pr.MVZ_CAPACITY.exists():
        pytest.skip("local mvz2026_capacity.csv missing")
    m = pr.Market(r_exist=c2.R_BELGIAN)
    # In coordinated at P50 (~13.9 GW), Gas units above 25 kEUR/MW are marginal under r=0.28,
    # so cost_based exemption allows them to clear above 25 while closing_only caps them at 25.
    v = pr.target_volume(np.array([0.8]), "coordinated", m)
    c_closing = float(c2.cost_vertical(v, m, 25.0, "exempt", exemption="closing_only")[0])
    c_cost_based = float(c2.cost_vertical(v, m, 25.0, "exempt", exemption="cost_based")[0])
    assert c_cost_based > c_closing
    assert c_closing == pytest.approx(float(v[0] * 25.0))

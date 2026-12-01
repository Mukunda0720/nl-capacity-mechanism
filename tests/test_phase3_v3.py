"""Checks for Phase 3: C2 (data centres covering their own scarcity load) and C3 (reservation charge)."""
import numpy as np
import pytest

from src import c2_firmness as cf
from src import procurement as pr


def _gaps():
    return pr.load_gaps()[:400]


def test_netting_case_is_restored_after_use():
    before = dict(pr.CASES)
    cf._with_case("coordinated", 0.5, lambda key: pr.CASES[key])
    assert pr.CASES == before


def test_netting_zero_equals_baseline():
    g, m = _gaps(), pr.Market(pricing="sloped")
    a = pr.cost_split(g, "coordinated", m).cost_i.to_numpy()
    b = cf._with_case("coordinated", 0.0, lambda k: pr.cost_split(g, k, m).cost_i.to_numpy())
    assert np.allclose(a, b)


def test_full_netting_removes_most_of_the_over_forecast():
    """If every new site covers its own load, TenneT's target falls by the MVZ-high new-site load and the draw's
    distance to the target shrinks by the same amount less its own new-site load."""
    ns = cf.new_site_mw()
    g = pr.load_gaps()
    b_h, b_i, _ = cf._netted("V1 bring your own firmness", 1.0, ns)
    m = pr.Market(pricing="clear")
    base = pr.summarise(pr.cost_split(g, "coordinated", m), "coordinated")["over_cost_mean"]
    net = cf._with_case("coordinated", b_h, lambda k: pr.summarise(pr.cost_split(g - (b_h - b_i), k, m), k)["over_cost_mean"])
    assert net < 0.05 * base


def test_non_firm_break_even_is_net_cone_over_hours():
    m = pr.Market()
    out = cf.dc_cost("V2 adequacy-only interruptible contract (proposal)", np.zeros(10), m)
    assert out["hours_exp"] == pytest.approx(pr.LOLE_STD)
    assert out["break_even_value_exp"] == pytest.approx(pr.net_cone(m) * 1e3 / pr.LOLE_STD)

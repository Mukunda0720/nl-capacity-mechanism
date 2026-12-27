"""Tests for the dashboard model: it must work from results/ alone and agree with the allocation module."""
from __future__ import annotations

import pytest

from src import dashboard_model as dm

DEF_DESIGN, NO_CAP = list(dm.DESIGNS)[0], "No cap"


@pytest.mark.parametrize("rule", ["R0 per kWh", "R2 combined", "R2 NL single node", "R1 top 100 combined", "R3"])
def test_shares_sum_to_one(rule):
    assert sum(dm.shares(rule, dm.dc_twh(300)).values()) == pytest.approx(1.0)


def test_r3_keeps_large_users_on_r2_combined():
    dc = dm.dc_twh(0)
    r3, r2 = dm.shares("R3", dc), dm.shares("R2 combined", dc)
    assert r3["industry"] == pytest.approx(r2["industry"])
    assert r3["data centres"] == pytest.approx(r2["data centres"])


def test_policies_meet_the_standard_by_construction():
    for pol in dm.POLICIES:
        r = dm.policy_eval("coordinated", pol, 600.0, 0.0, DEF_DESIGN, NO_CAP)
        assert r["over"] >= -1e-6
        assert r["volume_part"] + r["price_part"] == pytest.approx(r["over"], abs=1e-6)


def test_mvz_low_path_never_costs_more_than_mvz_high():
    for design in dm.DESIGNS:
        hi = dm.policy_eval("coordinated", dm.POLICIES[0], 0.0, 0.0, design, NO_CAP)["cost"]
        lo = dm.policy_eval("coordinated", dm.POLICIES[1], 0.0, 0.0, design, NO_CAP)["cost"]
        assert lo <= hi + 1e-6


def test_vat_scales_euros():
    a = dm.eur_archetype(500.0, "R3", dm.dc_twh(0), "base (2,650 kWh)")
    b = dm.eur_archetype(500.0, "R3", dm.dc_twh(0), "base (2,650 kWh)", vat=True)
    assert b == pytest.approx(a * 1.21)

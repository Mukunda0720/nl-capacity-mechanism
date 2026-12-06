"""Checks for the v3 review modules."""
import numpy as np
import pytest

from src import dc_demand as dc
from src import volume as vol


def test_cbs_trigger_is_x_zero():
    from src import review_v3 as r3
    t = r3.trigger()
    for _, r in t[t.basis == "growth"].iterrows():
        y = 2030 if r.year == "2030" else "DY2029-30"
        assert abs(vol.threshold_mw(np.array([r.cbs_trigger_twh]), y, r.ict_share)[0]) < 1e-6


def test_cap_per_year_respected():
    rng = np.random.default_rng(1)
    n, k = 50, 40
    conn = rng.integers(2027, 2031, (n, k)).astype(float)
    sel = rng.uniform(size=(n, k)) < 0.6
    mw = np.full((1, k), 50.0)
    order = np.argsort(rng.uniform(size=(n, k)), axis=1)
    out = dc._cap_per_year(conn, sel, mw, 120.0, order)
    assert (out[sel] >= conn[sel]).all()
    assert (out[~sel] == conn[~sel]).all()
    for i in range(n):
        yrs, cnt = np.unique(out[i, sel[i]], return_counts=True)
        assert (cnt * 50.0 <= 120.0 + 1e-9).all()


def test_decomposition_adds_up():
    from src import procurement as pr
    from src import procurement_review as rv
    _, d = rv.policies("coordinated", pr.load_gaps()[:2000], pr.Market())
    assert d["saving"] == pytest.approx(d["segmentation"] + d["uncertainty"])
    assert d["saving"] == pytest.approx(d["over_forecast"] + d["segmentation"] - d["cost_of_uncertainty"])


def test_identity_flow_based_and_ntc():
    from src import identity_flowbased as idf
    df = idf.run(n_hours=150, seed=7)
    assert (df.eens_a > 1e-9).sum() > 20                       # scarcity actually occurs
    assert df.max_abs_diff_p.max() < 1e-7
    assert df.max_abs_diff_flow.max() < 1e-7
    assert df.max_abs_diff_u.max() < 1e-7
    assert df.eens_c_not_firm.sum() > df.eens_b.sum()          # the identity needs perfect firmness


def test_r2_trimmed_helpers_and_inlined_dc_constants():
    from src import adequacy as aq
    from src import headline as hl
    assert not hasattr(aq, "required_ocgt")
    assert not hasattr(aq, "required_battery4h")
    assert not hasattr(hl, "flex_savings")
    assert not hasattr(hl, "connection_sweep")
    assert hasattr(dc, "DC_SHARE") and hasattr(dc, "CONCENTRATION") and hasattr(dc, "NL_EXIT_SHARE")
    assert not hasattr(dc, "sp")

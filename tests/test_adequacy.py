"""Tests for src/adequacy.py (need the ERAA 2025 NL files in data/raw/eraa2025)."""
import numpy as np
import pytest

from src import adequacy as a

pytestmark = pytest.mark.skipif(not (a.RAW / "pecd_nl").exists(), reason="ERAA PECD not downloaded")


@pytest.fixture(scope="module")
def s2030():
    return a.mvz_system(2030, "high")


def test_lole_falls_monotonically_with_capacity(s2030):
    """Validation 5 (first half): LOLE falls as capacity is added."""
    lole = [a.run(s2030, 3000, add_firm_mw=f)["lole"] for f in (-1000, 0, 500, 1000, 2000)]
    assert all(x >= y for x, y in zip(lole, lole[1:]))


def test_flat_load_and_firm_capacity_cancel(s2030):
    """1 MW of flat data-centre load needs exactly 1 MW of perfectly firm capacity at the same node."""
    base = s2030.dc_twh * 1e6 / a.H
    r1 = a.required_firm(s2030, 3000, dc_mw=base)
    r2 = a.required_firm(s2030, 3000, dc_mw=base + 1000)
    assert r2 - r1 == pytest.approx(1000, abs=25)


def test_mvz_inputs(s2030):
    assert s2030.batt_gw == pytest.approx(8.7)
    assert s2030.batt_gwh == pytest.approx(23.1)
    assert s2030.nondc_twh + s2030.dc_twh == pytest.approx(160.2, abs=0.05)


def test_storage_never_creates_energy(s2030):
    r = a.residual(s2030, 3000)
    ens = a.dispatch(r, s2030)
    assert (ens >= 0).all()
    assert (ens <= np.clip(r, 0, None) + 1e-6).all()

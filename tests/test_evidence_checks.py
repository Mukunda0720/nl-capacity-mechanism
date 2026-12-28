"""Unit tests for Phase 1 evidence-backing outputs computed from results/."""
from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd
import pytest

from src.shortage_hours_spread import summarise_hours

ROOT = Path(__file__).resolve().parents[1]
RESULTS = ROOT / "results"


def test_belgian_price_check_values():
    df = pd.read_csv(RESULTS / "belgian_price_check.csv")
    be = df[df.record_type == "belgian_auction"]
    nl = df[df.record_type == "nl_model"]

    assert len(be) == 10
    assert len(nl) == 4

    v_h = float(be["nl_coord_volume_gw"].iloc[0])
    assert v_h == pytest.approx(14.797, abs=1e-3)

    # Belgian selected range (14.01 to 25.83 kEUR/MW/yr) applied to 14.797 GW -> EUR 207 to 382 M/yr
    lo_price = float(be["avg_selected_keur_mw_yr"].min())
    hi_price = float(be["avg_selected_keur_mw_yr"].max())
    assert lo_price == pytest.approx(14.01333, abs=1e-5)
    assert hi_price == pytest.approx(25.832, abs=1e-3)
    assert round(lo_price * v_h) == 207
    assert round(hi_price * v_h) == 382

    # NL model average prices match dd_costs.csv (15.1, 21.4 cost-based; 30.1, 30.4 shaded)
    nl_prices = sorted(round(float(x), 1) for x in nl["avg_selected_keur_mw_yr"])
    assert nl_prices == [15.1, 21.4, 30.1, 30.4]

    # Verified footnotes preserved
    y4_2526 = be[be.auction == "Y-4 2025-26"].iloc[0]
    assert "re-run" in str(y4_2526["note"]).lower()
    y2_2728 = be[be.auction == "Y-2 2027-28"].iloc[0]
    assert "split" in str(y2_2728["note"]).lower()


def test_c2_lost_computing_range_and_table_cells():
    df = pd.read_csv(RESULTS / "v3_c2_firmness.csv")
    v2 = df[(df.variant.str.startswith("V2")) & np.isclose(df.level, 1.0) & (df.design == "sloped")]
    v1 = df[(df.variant.str.startswith("V1")) & np.isclose(df.level, 1.0) & (df.design == "sloped")]

    # V1 own turbine cost
    assert round(float(v1["dc_cost"].iloc[0]), 1) == 11.6

    # V2 yearly data-centre cost across expanded VALUES sweep
    row0 = v2[v2.case == "coordinated"].iloc[0]
    assert round(float(row0["dc_cost_exp_1000"]), 1) == 0.8
    assert round(float(row0["dc_cost_exp_2000"]), 1) == 1.6
    assert round(float(row0["dc_cost_exp_5000"]), 1) == 4.1
    assert round(float(row0["dc_cost_exp_15000"]), 1) == 12.2
    assert round(float(row0["dc_cost_exp_68887"]), 1) == 56.2
    assert float(row0["dc_cost"]) == pytest.approx(float(row0["dc_cost_exp_15000"]), rel=1e-9)

    # All four V2 system-resource-cost cells (change = -(consumer_saving - dc_cost))
    def cell(case: str, bid_rule: str, pol: str, val: int) -> int:
        r = v2[(v2.case == case) & (v2.bid_rule == bid_rule)].iloc[0]
        return round(-(float(r[f"consumer_saving_{pol}"]) - float(r[f"dc_cost_exp_{val}"])))

    assert (cell("coordinated", "default", "cisaf", 2000), cell("coordinated", "Belgian-calibrated", "cisaf", 2000)) == (-38, -45)
    assert (cell("coordinated", "default", "cisaf", 68887), cell("coordinated", "Belgian-calibrated", "cisaf", 68887)) == (16, 9)
    assert (cell("coordinated", "default", "cisaf_ev", 2000), cell("coordinated", "Belgian-calibrated", "cisaf_ev", 2000)) == (-12, -22)
    assert (cell("coordinated", "default", "cisaf_ev", 68887), cell("coordinated", "Belgian-calibrated", "cisaf_ev", 68887)) == (43, 33)
    assert cell("only NL", "default", "cisaf", 2000) == -48
    assert cell("only NL", "default", "cisaf", 68887) == 7
    assert cell("only NL", "default", "cisaf_ev", 2000) == -3
    assert cell("only NL", "default", "cisaf_ev", 68887) == 52


def test_shortage_hours_spread_values():
    df = pd.read_csv(RESULTS / "shortage_hours_spread.csv").set_index("run_id")
    assert set(df.index) == {"2030_low", "2030_high", "2028_high_pre_corrigendum"}

    low = df.loc["2030_low"]
    assert int(low["n_years"]) == 360
    assert round(float(low["mean_h"]), 2) == 7.25
    assert float(low["median_h"]) == 0.0
    assert round(float(low["share_zero"]) * 100) == 61
    assert int(low["count_gt_30h"]) == 21
    assert float(low["max_h"]) == 118.0
    assert [round(float(low[f"share_covered_cap_{c}h"]) * 100) for c in (4, 10, 20, 30, 40, 60)] == [20, 37, 53, 63, 70, 84]
    assert low["corrigendum_status"] == "valid_unchanged"

    high = df.loc["2030_high"]
    assert round(float(high["mean_h"]), 2) == 10.79
    assert round(float(high["share_zero"]) * 100) == 52
    assert int(high["count_gt_30h"]) == 35
    assert float(high["max_h"]) == 154.0

    pre = df.loc["2028_high_pre_corrigendum"]
    assert "pre_corrigendum" in str(pre["corrigendum_status"])
    assert round(float(pre["mean_h"]), 2) == 4.51
    assert int(pre["count_gt_30h"]) == 20
    assert float(pre["max_h"]) == 58.0


def test_summarise_hours_edge_cases():
    # All-zero years should return 100% cap coverage without division by zero
    z = summarise_hours(np.zeros(10))
    assert z["mean_h"] == 0.0
    assert z["share_zero"] == 1.0
    assert z["share_covered_cap_4h"] == 1.0

    # Single extreme year of 100 h: 4 h cap covers 4%, 60 h cap covers 60%
    one = summarise_hours(np.array([100.0]))
    assert one["share_covered_cap_4h"] == pytest.approx(0.04)
    assert one["share_covered_cap_60h"] == pytest.approx(0.60)


def test_eva_31_cases_pay_as_cleared_gap():
    df = pd.read_csv(RESULTS / "eva_gas_income_sensitivity.csv")
    assert len(df) == 31
    gap_cost = df["clear_mvz_high_meur"] - df["cost_mvz_high_meur"]
    gap_shaded = df["clear_mvz_high_meur"] - df["shaded_mvz_high_meur"]

    assert (gap_cost >= -1e-9).all()
    assert (gap_shaded >= -1e-9).all()
    assert round(float(gap_cost.min())) == 58
    assert round(float(gap_cost.max())) == 1148
    assert round(float(gap_shaded.min())) == 0
    assert round(float(gap_shaded.max())) == 716

"""Tests for R1/R2 contracts in src/design_direction.py, src/cisaf_v3.py, src/procurement.py, and R2 cleanup."""
from __future__ import annotations

import importlib
from dataclasses import replace
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

from src import checkpoint2_v3 as c2
from src import cisaf_v3 as cisaf
from src import design_direction as dd
from src import procurement as pr

ROOT = Path(__file__).resolve().parents[1]
RESULTS = ROOT / "results"
NEED_MVZ = pytest.mark.skipif(not pr.MVZ_CAPACITY.exists(), reason="local mvz2026_capacity.csv missing")


# ------------------------------------------------------------------ 1. supply_stack()
@NEED_MVZ
def test_supply_stack_exemption_modes():
    m = pr.Market(r_exist=c2.R_BELGIAN)
    ipc = 25.0
    cb = dd.supply_stack(m, ipc, exemption="cost_based")
    cl = dd.supply_stack(m, ipc, exemption="closing_only")
    no = dd.supply_stack(m, ipc, exemption="none")

    expected_cols = ["block", "gw", "bid", "exempt", "cap", "generation", "gas", "crm_paid"]
    assert list(cb.columns) == expected_cols

    # cost_based: every block with bid > 25 is exempt and keeps cap == bid
    assert np.array_equal(cb["exempt"].to_numpy(), (cb["bid"] > ipc).to_numpy())
    assert cb.loc[cb["exempt"], "cap"].equals(cb.loc[cb["exempt"], "bid"])
    assert (cb.loc[~cb["exempt"], "cap"] <= ipc + 1e-12).all()
    assert cb["exempt"].sum() > 1  # both closing gas and some existing gas units exceed 25 under r=0.28

    # closing_only: only Retiring gas kept is exempt
    assert list(cl.loc[cl["exempt"], "block"]) == ["Retiring gas kept"]
    assert (cl.loc[~cl["exempt"], "cap"] <= ipc + 1e-12).all()

    # none: zero exempt units
    assert not no["exempt"].any()
    assert (no["cap"] <= ipc + 1e-12).all()

    # backward-compatible wrapper dd.stack() matches supply_stack(..., cost_based, MOTHBALL)
    pd.testing.assert_frame_equal(dd.stack(m, ipc), dd.supply_stack(m, ipc, exemption="cost_based", mothball=pr.MOTHBALL))


@NEED_MVZ
def test_auction_respects_ipc_cap_for_non_cost_based_exemption():
    """Regression: dd.auction() must enforce s['cap'] and merit-order sorting for exemption='none'/'closing_only'."""
    m = pr.Market(r_exist=c2.R_BELGIAN)
    v = np.array([14.0, 14.804])
    for ipc in (25.0, 30.0):
        expected_none = c2.cost_vertical(v, m, ipc, "none")
        got_none = dd.auction(v, m, ipc, "clear", mothball=0.0, y1_new_cap_gw=np.inf, exemption="none")["total"]
        assert np.allclose(got_none, expected_none, rtol=1e-9)

        expected_cl = c2.cost_vertical(v, m, ipc, "exempt", exemption="closing_only")
        got_cl = dd.auction(v, m, ipc, "clear", mothball=0.0, y1_new_cap_gw=np.inf, exemption="closing_only")["total"]
        assert np.allclose(got_cl, expected_cl, rtol=1e-9)

        # Cost-based pay-as-bid under exemption='none' must also respect s['cap']
        got_cost = dd.auction(v, m, ipc, "cost", mothball=0.0, y1_new_cap_gw=np.inf, exemption="none")
        assert (got_cost["raw_bid"] <= ipc + 1e-12).all()


@NEED_MVZ
def test_supply_stack_symmetric_mothball_and_co2_and_sde():
    m = pr.Market()
    s30 = dd.supply_stack(m, dd.IPC_BASE, mothball=0.3)
    s00 = dd.supply_stack(m, dd.IPC_BASE, mothball=0.0)

    ret30 = float(s30.loc[s30["block"] == "Retiring gas kept", "gw"].iloc[0])
    ret00 = float(s00.loc[s00["block"] == "Retiring gas kept", "gw"].iloc[0])
    assert ret30 == pytest.approx(0.7 * ret00, rel=1e-9)
    assert float(s30["gw"].sum()) == pytest.approx(16.40, abs=0.02)
    assert float(s00["gw"].sum()) == pytest.approx(17.26, abs=0.02)

    # co2_ret_keep scales Retiring gas kept
    s_half = dd.supply_stack(m, dd.IPC_BASE, mothball=0.3, co2_ret_keep=0.5)
    s_zero = dd.supply_stack(m, dd.IPC_BASE, mothball=0.3, co2_ret_keep=0.0)
    assert float(s_half.loc[s_half["block"] == "Retiring gas kept", "gw"].iloc[0]) == pytest.approx(0.5 * ret30)
    assert float(s_zero.loc[s_zero["block"] == "Retiring gas kept", "gw"].iloc[0]) == 0.0

    # co2_exist_cut_gw removes from Gas unit 47 downwards
    s_cut = dd.supply_stack(m, dd.IPC_BASE, mothball=0.3, co2_exist_cut_gw=1.2)
    assert float(s_cut["gw"].sum()) == pytest.approx(float(s30["gw"].sum()) - 1.2, abs=1e-9)
    base_gas = s30.set_index("block")["gw"]
    cut_gas = s_cut.set_index("block")["gw"]
    assert float(cut_gas["Gas unit 47"]) == 0.0
    assert float(cut_gas["Gas unit 46"]) == 0.0
    assert float(cut_gas["Gas unit 1"]) == pytest.approx(float(base_gas["Gas unit 1"]))

    # sde_excluded: Waste and other RES stays physically in stack (gw > 0) but crm_paid == False
    s_sde = dd.supply_stack(m, dd.IPC_BASE, sde_excluded=True)
    w_row = s_sde[s_sde["block"] == "Waste and other RES"].iloc[0]
    assert float(w_row["gw"]) > 1.0
    assert bool(w_row["crm_paid"]) is False

    v = np.array([pr.target_volume(np.zeros(1), "coordinated", m)[0]])
    for bids in ("shaded", "clear"):
        a_base = dd.auction(v, m, dd.IPC_BASE, bids, sde_excluded=False)
        a_sde = dd.auction(v, m, dd.IPC_BASE, bids, sde_excluded=True)
        idx_w = a_sde["stack"].index[a_sde["stack"]["block"] == "Waste and other RES"][0]
        assert float(a_sde["bid"][0, idx_w]) == 0.0
        assert float(a_sde["total"][0]) < float(a_base["total"][0])


# ------------------------------------------------------------------ 2. 1yr_non_bankable vs multiyear_backstop
@NEED_MVZ
def test_y1_bankability_regimes():
    m = pr.Market()
    v_nl = pr.target_volume(np.zeros(1), "only NL", m)
    v_co = pr.target_volume(np.zeros(1), "coordinated", m)
    p_cap = pr.net_cone(m) * m.cap_factor

    # only NL under 1yr_non_bankable: 1.64 GW unserved, 451.67 M/yr shortfall, p_star at global cap 90.3
    a_1yr = dd.auction(v_nl, m, dd.IPC_BASE, "clear", mothball=0.3, y1_new_cap_gw=0.0)
    assert float(a_1yr["new"][0]) == 0.0
    assert float(a_1yr["unserved"][0]) == pytest.approx(1.64, abs=0.01)
    assert float(a_1yr["shortfall_value"][0]) == pytest.approx(float(a_1yr["unserved"][0]) * pr.SHORT_COST)
    assert float(a_1yr["shortfall_value"][0]) == pytest.approx(451.67, abs=0.2)
    assert float(a_1yr["p_star"][0]) == pytest.approx(p_cap)
    assert float(a_1yr["total_social_cost"][0]) == pytest.approx(
        float(a_1yr["auction_cost"][0]) + float(a_1yr["shortfall_value"][0])
    )

    # multiyear_backstop: unserved == 0, new == 1.64 GW, clears at net_cone
    a_my = dd.auction(v_nl, m, dd.IPC_BASE, "clear", mothball=0.3, y1_new_cap_gw=np.inf)
    assert float(a_my["unserved"][0]) == 0.0
    assert float(a_my["shortfall_value"][0]) == 0.0
    assert float(a_my["new"][0]) == pytest.approx(1.64, abs=0.01)
    assert float(a_my["p_star"][0]) == pytest.approx(pr.net_cone(m))

    # coordinated: both regimes identical
    c_1yr = dd.auction(v_co, m, dd.IPC_BASE, "shaded", mothball=0.3, y1_new_cap_gw=0.0)
    c_my = dd.auction(v_co, m, dd.IPC_BASE, "shaded", mothball=0.3, y1_new_cap_gw=np.inf)
    assert float(c_1yr["unserved"][0]) == 0.0
    assert float(c_1yr["total"][0]) == pytest.approx(float(c_my["total"][0]))


def test_dd_costs_csv_regimes():
    df = pd.read_csv(RESULTS / "dd_costs.csv")
    assert set(df["y1_regime"].unique()) == {"1yr_non_bankable", "multiyear_backstop"}
    assert set(df["mothball"].unique()) == {0.0, 0.3}
    nl_1yr = df[(df.y1_regime == "1yr_non_bankable") & (df.mothball == 0.3) & (df.case == "only NL") & (df.ipc == 30.0)]
    nl_my = df[(df.y1_regime == "multiyear_backstop") & (df.mothball == 0.3) & (df.case == "only NL") & (df.ipc == 30.0)]
    assert np.allclose(nl_1yr["unserved_gw_mvz_high"], 1.63918, atol=0.01)
    assert np.allclose(nl_1yr["shortfall_value_mvz_high"], 451.67, atol=0.2)
    assert np.allclose(nl_1yr["p_star_mvz_high"], 90.29, atol=0.1)
    assert (nl_my["unserved_gw_mvz_high"] == 0.0).all()
    assert np.allclose(nl_my["new_gw_mvz_high"], 1.63918, atol=0.01)


# ------------------------------------------------------------------ 3. cross_border()
def test_cross_border_regimes_and_rsi_dilution():
    xb = dd.cross_border() if pr.MVZ_CAPACITY.exists() else pd.read_csv(RESULTS / "dd_cross_border.csv")
    if pr.MVZ_CAPACITY.exists():
        saved = pd.read_csv(RESULTS / "dd_cross_border.csv")
        pd.testing.assert_frame_equal(xb, saved)

    sub = xb[(xb.bid_rule == "default") & (xb.ipc == 30.0)]
    derog = sub[(sub.xb_regime == "July_derogation") & (sub.bids == "cost")].iloc[0]
    v_coord = float(derog["v_auction_gw"])
    assert float(derog["mec_gw"]) == 0.0
    assert float(derog["unserved_gw_mvz_high"]) == 0.0

    # Nov18_explicit_Y1_XB: Art. 26 gross-up v_auction_gw == v_coord + mec_gw
    nov = sub[sub.xb_regime == "Nov18_explicit_Y1_XB"]
    assert np.allclose(nov["v_auction_gw"], v_coord + nov["mec_gw"])
    assert np.allclose(nov["xb_cleared_gw"], nov["mec_gw"])
    assert (nov["delta_cost_vs_derogation"] > 0.0).all()

    # OnlyNL_with_XB_relief: unserved ~1.64 at 0, ~0.14 at 1.5, 0 at >= 2.5
    rel_cl = sub[(sub.xb_regime == "OnlyNL_with_XB_relief") & (sub.bids == "clear")]
    u0 = float(rel_cl[rel_cl.mec_gw == 0.0]["unserved_gw_mvz_high"].iloc[0])
    u15 = rel_cl[rel_cl.mec_gw == 1.5]["unserved_gw_mvz_high"]
    u25 = rel_cl[rel_cl.mec_gw >= 2.5]["unserved_gw_mvz_high"]
    assert u0 == pytest.approx(1.64, abs=0.01)
    assert np.allclose(u15, 0.139, atol=0.01)
    assert (u25 == 0.0).all()
    # Eliminating shortfall drops pay-as-cleared cost off the 90.3 global cap
    assert (rel_cl[rel_cl.mec_gw >= 2.5]["cost_mvz_high"] < 700.0).all()

    # Foreign RSI dilution: RSI rises monotonically with MEC in OnlyNL_with_XB_relief
    rsi_by_mec = rel_cl.groupby("mec_gw")["rsi_median"].first()
    assert (np.diff(rsi_by_mec.to_numpy()) > 0.0).all()


# ------------------------------------------------------------------ 4. payback()
@NEED_MVZ
def test_payback_endogenous_modes_and_resorting():
    # Merit-order re-sorting unit test: large ro_exp pushes generation=True above DSR
    m = pr.Market()
    v = np.array([10.0])
    a_fixed = dd.auction(v, m, dd.IPC_BASE, "cost", ro_exp=24.8, ro_mode="fixed_bids")
    a_endo = dd.auction(v, m, dd.IPC_BASE, "cost", ro_exp=24.8, ro_mode="endogenous_ipc_exempt")
    dsr_idx_fixed = a_fixed["stack"].index[a_fixed["stack"]["block"] == "DSR"][0]
    dsr_idx_endo = a_endo["stack"].index[a_endo["stack"]["block"] == "DSR"][0]
    # Under fixed_bids DSR sits after price-takers and before Gas unit 1; under ro_exp=24.8,
    # Nuclear / Waste (0 + 24.8 > 6.5) re-sort after DSR, so DSR moves earlier
    assert dsr_idx_endo < dsr_idx_fixed
    assert np.all(np.diff(a_endo["cost_eff"]) >= -1e-12)

    # Full payback table checks
    pb = dd.payback(pr.load_gaps())
    saved = pd.read_csv(RESULTS / "dd_payback.csv")
    pd.testing.assert_frame_equal(pb, saved)

    assert set(pb["ro_mode"].unique()) == {"fixed_bids", "endogenous_ipc_exempt", "endogenous_ipc_capped"}
    assert set(pb["h_infra"].unique()) == {0.0, 6.8}
    assert set(pb["hmmcp"].unique()) == {4000.0, 6500.0}

    s500 = pb[
        (pb.hmmcp == 4000.0) & (pb.case == "coordinated") & (pb.sized == "MVZ high")
        & (pb.strike == 500.0) & (pb.bid_rule == "default")
    ]
    # payback_per_mw_kEUR at strike=500, hmmcp=4000: 14.0 for h_infra=0.0, 20.8 for h_infra=6.8
    assert np.allclose(s500[s500.h_infra == 0.0]["payback_per_mw_kEUR"], 14.0)
    assert np.allclose(s500[s500.h_infra == 6.8]["payback_per_mw_kEUR"], 20.8)

    s500_6500 = pb[
        (pb.hmmcp == 6500.0) & (pb.case == "coordinated") & (pb.sized == "MVZ high")
        & (pb.strike == 500.0) & (pb.bid_rule == "default")
    ]
    assert np.allclose(s500_6500[s500_6500.h_infra == 0.0]["payback_per_mw_kEUR"], 24.0)
    assert np.allclose(s500_6500[s500_6500.h_infra == 6.8]["payback_per_mw_kEUR"], 30.8)

    for h_inf in (0.0, 6.8):
        f_cost = float(s500[(s500.ro_mode == "fixed_bids") & (s500.h_infra == h_inf) & (s500.bids == "cost")]["gross"].iloc[0])
        f_clr = float(s500[(s500.ro_mode == "fixed_bids") & (s500.h_infra == h_inf) & (s500.bids == "clear")]["gross"].iloc[0])
        e_cost = s500[(s500.ro_mode == "endogenous_ipc_exempt") & (s500.h_infra == h_inf) & (s500.bids == "cost")].iloc[0]
        e_clr = s500[(s500.ro_mode == "endogenous_ipc_exempt") & (s500.h_infra == h_inf) & (s500.bids == "clear")].iloc[0]
        e_shd = s500[(s500.ro_mode == "endogenous_ipc_exempt") & (s500.h_infra == h_inf) & (s500.bids == "shaded")].iloc[0]
        f_shd = s500[(s500.ro_mode == "fixed_bids") & (s500.h_infra == h_inf) & (s500.bids == "shaded")].iloc[0]
        # Under cost, net_high converges back to no-RO gross cost; under clear, exempt Batteries/DSR keep +ro_exp
        assert float(e_cost["net_high"]) == pytest.approx(f_cost, abs=1e-6)
        assert float(e_clr["net_high"]) > f_clr + 10.0
        assert float(e_clr["net_high"]) < f_clr + 30.0
        # Under shaded, endogenous pass-through lifts net_high vs naive fixed_bids while HLD cap limits pass-through
        assert float(f_shd["net_high"]) < float(e_shd["net_high"]) < float(f_shd["gross"])
        assert float(e_cost["ipc_wedge_meur"]) == 0.0

        # Capped mode produces positive regulatory wedge
        cap_cost = s500[(s500.ro_mode == "endogenous_ipc_capped") & (s500.h_infra == h_inf) & (s500.bids == "cost")].iloc[0]
        assert float(cap_cost["ipc_wedge_meur"]) > 0.0


# ------------------------------------------------------------------ 5. regulatory_sensitivities()
@NEED_MVZ
def test_regulatory_sensitivities():
    reg = dd.regulatory_sensitivities(pr.load_gaps())
    saved = pd.read_csv(RESULTS / "dd_regulatory.csv")
    pd.testing.assert_frame_equal(reg, saved)

    expected_levers = {
        "baseline", "sde_excluded", "art22_half_retiring", "art22_no_retiring",
        "art22_plus_1.2gw_ocgt", "gas_viable_no_exit", "gas_irreversible_exit",
        "dsr_eraa_split_0.85", "voll_sloped_68.9", "voll_sloped_30.0",
        "mvz_p80_1.3gw_closing_gas",
    }
    assert set(reg["lever"].unique()) == expected_levers

    # mvz_p80_1.3gw_closing_gas raises only-NL shortfall to ~2.88 GW while leaving coordinated at 0 GW
    p80_nl = reg[(reg.lever == "mvz_p80_1.3gw_closing_gas") & (reg.case == "only NL") & (reg.bid_rule == "default") & (reg.ipc == 30.0) & (reg.bids == "clear")]
    p80_co = reg[(reg.lever == "mvz_p80_1.3gw_closing_gas") & (reg.case == "coordinated") & (reg.bid_rule == "default") & (reg.ipc == 30.0) & (reg.bids == "clear")]
    assert float(p80_nl["unserved_gw_mvz_high"].iloc[0]) == pytest.approx(2.88, abs=0.02)
    assert float(p80_co["unserved_gw_mvz_high"].iloc[0]) == pytest.approx(0.0, abs=1e-6)

    # MVZ target-volume anchoring on dsr_eraa_split_0.85
    m_base = pr.Market()
    m_dsr = pr.Market(derate_source="mvz_dsr_split")
    gaps = pr.load_gaps()[:100]
    assert np.allclose(pr.target_volume(gaps, "coordinated", m_dsr), pr.target_volume(gaps, "coordinated", m_base))
    assert np.allclose(pr.target_volume(gaps, "only NL", m_dsr), pr.target_volume(gaps, "only NL", m_base))

    sub = reg[(reg.bid_rule == "default") & (reg.ipc == 30.0)]
    base_co = sub[(sub.lever == "baseline") & (sub.case == "coordinated")].set_index("bids")
    dsr_co = sub[(sub.lever == "dsr_eraa_split_0.85") & (sub.case == "coordinated")].set_index("bids")
    assert float(dsr_co.loc["cost", "rsi_median"]) > float(base_co.loc["cost", "rsi_median"])

    # art22_plus_1.2gw_ocgt reduces RSI and leaves 1.60 GW unserved in coordinated
    art_co = sub[(sub.lever == "art22_plus_1.2gw_ocgt") & (sub.case == "coordinated")].set_index("bids")
    assert float(art_co.loc["clear", "unserved_gw_mvz_high"]) == pytest.approx(1.60, abs=0.02)
    assert float(art_co.loc["clear", "rsi_median"]) < float(base_co.loc["clear", "rsi_median"])

    # sde_excluded saves money under shaded and clear
    sde_co = sub[(sub.lever == "sde_excluded") & (sub.case == "coordinated")].set_index("bids")
    assert float(sde_co.loc["shaded", "delta_cost_vs_base"]) < -30.0
    assert float(sde_co.loc["clear", "delta_cost_vs_base"]) < -35.0

    # gas_viable_no_exit removes closing-gas price cliff under clear
    gas_co = sub[(sub.lever == "gas_viable_no_exit") & (sub.case == "coordinated")].set_index("bids")
    assert float(gas_co.loc["clear", "cost_mvz_high"]) < 360.0

    # voll_sloped ordering in coordinated: 30.0 > 68.9 > baseline
    v69_co = sub[(sub.lever == "voll_sloped_68.9") & (sub.case == "coordinated")].set_index("bids")
    v30_co = sub[(sub.lever == "voll_sloped_30.0") & (sub.case == "coordinated")].set_index("bids")
    assert float(v30_co.loc["clear", "cost_mvz_high"]) > float(v69_co.loc["clear", "cost_mvz_high"])
    assert float(v69_co.loc["clear", "cost_mvz_high"]) > float(base_co.loc["clear", "cost_mvz_high"])

    # voll_sloped in only NL clear hits the global cap (EUR 1,480.7 M, zero saving) with 1.64 GW unserved
    v69_nl = sub[(sub.lever == "voll_sloped_68.9") & (sub.case == "only NL")].set_index("bids")
    assert float(v69_nl.loc["clear", "unserved_gw_mvz_high"]) == pytest.approx(1.64, abs=0.01)
    assert float(v69_nl.loc["clear", "cost_mvz_high"]) == pytest.approx(1480.7, abs=1.0)
    assert float(v69_nl.loc["clear", "delta_cost_vs_base"]) == pytest.approx(0.0, abs=0.1)


# ------------------------------------------------------------------ 6. cisaf_v3.xb_reservation()
@NEED_MVZ
def test_cisaf_xb_reservation():
    xb = cisaf.xb_reservation(pr.load_gaps())
    saved = pd.read_csv(RESULTS / "v3_cisaf_xb.csv")
    pd.testing.assert_frame_equal(xb, saved)

    co = xb[(xb.bid_rule == "default") & (xb.design == "sloped") & (xb.case == "coordinated") & (xb.sized == "MVZ high")]
    r222 = co[np.isclose(co.mec_gw, 2.22)].iloc[0]
    assert float(r222["t4_max_share"]) == pytest.approx(0.75, abs=0.001)

    # Art. 26 gross-up in coordinated vs un-grossed only NL
    v_co = float(pr.target_volume(np.zeros(1), "coordinated", pr.Market(pricing="sloped"))[0])
    v_nl = float(pr.target_volume(np.zeros(1), "only NL", pr.Market(pricing="sloped"))[0])
    assert np.allclose(co["t4_gw"] + co["t1_dom_gw"] + co["t1_xb_gw"] + co["t1_new_gw"], v_co + co["mec_gw"], atol=1e-6)

    nl = xb[(xb.bid_rule == "default") & (xb.design == "sloped") & (xb.case == "only NL") & (xb.sized == "MVZ high")]
    assert np.allclose(nl["t4_gw"] + nl["t1_dom_gw"] + nl["t1_xb_gw"] + nl["t1_new_gw"], v_nl, atol=1e-6)
    assert float(nl[nl.mec_gw == 0.0]["t1_new_gw"].iloc[0]) > 0.5
    assert (nl[nl.mec_gw >= 1.5]["t1_xb_gw"] > 0.0).all()
    assert (nl[nl.mec_gw >= 1.5]["t1_new_gw"] == 0.0).all()


# ------------------------------------------------------------------ 7. procurement demand_widths & mvz_dsr_split
def test_procurement_demand_widths_and_dsr_split():
    assert pr.demand_widths(pr.Market(pricing="sloped")) == (0.5, 0.5)

    m69 = pr.Market(pricing="voll_sloped", voll=pr.VOLL)
    m30 = pr.Market(pricing="voll_sloped", voll=30_000.0)
    da69, dc69 = pr.demand_widths(m69)
    da30, dc30 = pr.demand_widths(m30)
    expected_dc69 = pr.net_cone(m69) / (pr.K_EXP * pr.LOLE_STD * (pr.VOLL / 1000.0))
    assert dc69 == pytest.approx(expected_dc69)
    assert da69 == pytest.approx((m69.cap_factor - 1.0) * dc69)
    assert dc30 > dc69 and da30 > da69

    if pr.MVZ_CAPACITY.exists():
        d_mvz = pr.deratings("mvz")
        d_spl = pr.deratings("mvz_dsr_split")
        assert d_spl["DSR"] == pytest.approx(0.85)
        for k in ("Gas", "Other", "Battery", "Nuclear"):
            assert d_spl[k] == pytest.approx(d_mvz[k])
        gaps = pr.load_gaps()[:50]
        assert np.allclose(
            pr.target_volume(gaps, "coordinated", pr.Market(derate_source="mvz_dsr_split")),
            pr.target_volume(gaps, "coordinated", pr.Market(derate_source="mvz")),
        )


# ------------------------------------------------------------------ 8. R2 cleanup & zero broken imports
def test_no_broken_src_imports_and_legacy_files_deleted():
    src_dir = ROOT / "src"
    py_files = sorted(src_dir.rglob("*.py"))
    assert len(py_files) > 15
    for p in py_files:
        if p.name == "__init__.py":
            continue
        rel = p.relative_to(ROOT).with_suffix("")
        mod_name = ".".join(rel.parts)
        importlib.import_module(mod_name)

    deleted_src = [
        "screening_model.py",
        "screening_params.py",
        "t1_market_power.py",
        "review_numbers.py",
        "headline_numbers.py",
    ]
    for name in deleted_src:
        assert not (src_dir / name).exists(), f"Legacy R2 src file still exists: {name}"

    deleted_results = [
        "adequacy_calibration.csv",
        "adequacy_calibration_scan_2028.csv",
        "adequacy_calibration_scan_2030.csv",
        "adequacy_calibration_scan_2033.csv",
        "adequacy_calibration_scan_2035.csv",
        "v3_t1_market_power.csv",
        "v3_gas_owner_shares.csv",
        "review_levers.csv",
        "review_new_load_2030.csv",
        "headline_derived.csv",
        "headline_flex_savings.csv",
        "headline_connection_sweep.csv",
    ]
    for name in deleted_results:
        assert not (RESULTS / name).exists(), f"Stale R2 results file still exists: {name}"

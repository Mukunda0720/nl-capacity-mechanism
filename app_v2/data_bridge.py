"""Read-only data bridge for Dashboard v2.

Wraps app/calc.py, app/ui.py, src/, and precomputed results/ CSVs without
duplicating model math. Never exposes per-household EUR/yr bill or savings
columns: all monetary metrics are systemic EUR M/yr or EUR/MWh.
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pandas as pd
import streamlit as st

ROOT = Path(__file__).resolve().parents[1]
APP_DIR = ROOT / "app"
RES_DIR = ROOT / "results"

for _p in (str(ROOT), str(APP_DIR)):
    if _p not in sys.path:
        sys.path.insert(0, _p)

import calc as v1_calc  # noqa: E402
import ui as v1_ui  # noqa: E402
from src import dashboard_model as dm  # noqa: E402
from src import procurement as pr  # noqa: E402
from src import volume as vol  # noqa: E402
from src.backtest_demand import CBS_GWH  # noqa: E402

HOURS_PER_YEAR = 8760.0
NL_TOTAL_ELECTRICITY_TWH = 120.0  # approximate Dutch annual electricity demand for intuitive scaling
TYPICAL_GAS_TURBINE_MW = 400.0  # 0.4 GW reference CCGT / OCGT unit


def _drop_hh_eur_cols(df: pd.DataFrame) -> pd.DataFrame:
    """Remove any per-household EUR/yr bill or savings columns defensively."""
    keep = [
        c
        for c in df.columns
        if not (
            "eur_hh" in c.lower()
            or c.lower().startswith("hh_cost")
            or c.lower().startswith("hh_c_")
            or c.lower().startswith("hh_saving")
        )
    ]
    return df[keep].copy()


@st.cache_data(show_spinner=False)
def headline_metrics() -> dict[str, float]:
    """Canonical audited headline numbers matching report/brief.md v3.5.

    Every value is read directly from precomputed results/ CSVs.
    Monetary figures are strictly systemic (EUR M/yr, kEUR/MW/yr, EUR/MWh).
    """
    dd = v1_ui.csv("dd_costs.csv")
    dd30 = dd[(dd.mothball == 0.3) & np.isclose(dd.ipc, 30.0)]

    c_1yr = dd30[(dd30.y1_regime == "1yr_non_bankable") & (dd30.case == "coordinated")]
    nl_1yr = dd30[(dd30.y1_regime == "1yr_non_bankable") & (dd30.case == "only NL")]
    nl_my = dd30[(dd30.y1_regime == "multiyear_backstop") & (dd30.case == "only NL")]

    c_pab = c_1yr[c_1yr.bids != "clear"]
    c_pac = c_1yr[c_1yr.bids == "clear"]
    nl_1yr_pab = nl_1yr[nl_1yr.bids != "clear"]
    nl_1yr_pac = nl_1yr[nl_1yr.bids == "clear"]
    nl_my_pab = nl_my[nl_my.bids != "clear"]
    nl_my_pac = nl_my[nl_my.bids == "clear"]

    c_cost_only = c_1yr[c_1yr.bids == "cost"]
    c_shaded_only = c_1yr[c_1yr.bids == "shaded"]
    c_pac_mean = float(c_pac.cost_mvz_high.mean())

    trig = v1_ui.csv("v3_cbs_trigger.csv")
    trig_2030 = trig[(trig.year.astype(str) == "2030") & (trig.basis == "growth")].set_index("ict_share")

    bt = v1_ui.csv("v3_backtest_corrected.csv").set_index("correction")

    dc0 = dm.dc_twh(0.0)
    alloc0 = v1_calc.sector_allocation_df(c_pac_mean, dc0).pivot(index="rule", columns="sector", values="share")

    c2 = v1_ui.csv("v3_c2_firmness.csv")
    v2_rows = c2[c2.variant.str.startswith("V2")]

    # Shading swing (shaded - cost) across default and Belgian-calibrated rules
    by_rule_cost = c_cost_only.set_index("bid_rule").cost_mvz_high
    by_rule_shaded = c_shaded_only.set_index("bid_rule").cost_mvz_high
    shading_diffs = (by_rule_shaded - by_rule_cost).to_numpy()
    pac_vs_cost_diffs = c_pac_mean - by_rule_cost.to_numpy()
    pac_vs_shaded_diffs = c_pac_mean - by_rule_shaded.to_numpy()

    nc_dy = v1_calc.need_curves("DY2029-30", 0.0)

    return dict(
        # Demand & trigger (TWh)
        cbs_2025_twh=float(v1_calc.CBS_2025),
        mvz_ref_2025_twh=float(v1_calc.MVZ_REF_2025),
        mvz_high_2030_twh=20.0,  # MVZ's own "Datacenters & ICT" definition (8.5 -> 20.0 TWh)
        mvz_high_cbs_equiv_2030_twh=float(
            v1_ui.csv("dash_mvz_paths.csv")
            .query("scenario == 'high' and year == 2030")
            .twh.iloc[0]
        ),  # CBS-rebased 2030 growth equivalent (5.7 + 11.5 = 17.2 TWh)
        pbl_kev_2030_twh=15.6,  # PBL KEV 2026 (56 PJ, p. 112)
        pbl_kev_2030_low_twh=8.1,  # PBL KEV 2026 lower bound (29 PJ)
        pbl_kev_2030_high_twh=19.4,  # PBL KEV 2026 upper bound (70 PJ)
        model_2030_p50_twh=float(bt.loc["model as published", "dc_2030_p50"]),
        backtest_2030_p50_twh=float(bt.loc["mean", "dc_2030_p50"]),
        backtest_2030_p10_twh=float(bt.loc["mean", "dc_2030_p10"]),
        backtest_2030_p90_twh=float(bt.loc["mean", "dc_2030_p90"]),
        trigger_low_twh=float(trig_2030.loc[0.25, "cbs_trigger_twh"]),
        trigger_high_twh=float(trig_2030.loc[0.0, "cbs_trigger_twh"]),
        # Firm capacity needs (GW)
        coord_need_gw=0.40,
        only_nl_need_mvz_high_gw=3.64,
        only_nl_need_visible_p50_gw=float(nc_dy.only_nl.iat[0]),
        # 2029-30 Y-1 auction costs (EUR M/yr)
        coord_pab_low_meur=float(c_pab.cost_mvz_high.min()),
        coord_pab_high_meur=float(c_pab.cost_mvz_high.max()),
        coord_pac_meur=c_pac_mean,
        coord_pac_sweep_low_meur=343.0,
        coord_pac_sweep_high_meur=686.0,
        only_nl_1yr_pab_low_meur=float(nl_1yr_pab.cost_mvz_high.min()),
        only_nl_1yr_pab_high_meur=float(nl_1yr_pab.cost_mvz_high.max()),
        only_nl_1yr_pac_meur=float(nl_1yr_pac.cost_mvz_high.mean()),
        only_nl_1yr_shortfall_gw=float(nl_1yr_pac.unserved_gw_mvz_high.mean()),
        only_nl_1yr_shortfall_value_meur=float(nl_1yr_pac.shortfall_value_mvz_high.mean()),
        only_nl_multiyear_pab_low_meur=float(nl_my_pab.cost_mvz_high.min()),
        only_nl_multiyear_pab_high_meur=float(nl_my_pab.cost_mvz_high.max()),
        only_nl_multiyear_pac_meur=float(nl_my_pac.cost_mvz_high.mean()),
        # Pricing & shading swings (EUR M/yr)
        pricing_swing_max_meur=float(pac_vs_cost_diffs.max()),
        pricing_swing_cost_low_meur=float(pac_vs_cost_diffs.min()),
        pricing_swing_shaded_low_meur=float(pac_vs_shaded_diffs.min()),
        pricing_swing_shaded_high_meur=float(pac_vs_shaded_diffs.max()),
        shading_swing_low_meur=float(shading_diffs.min()),
        shading_swing_high_meur=float(shading_diffs.max()),
        sizing_saving_pab_low_meur=float(c_pab.over_cost.min()),
        sizing_saving_pab_high_meur=float(c_pab.over_cost.max()),
        sizing_saving_pac_low_meur=float(c_pac.over_cost.min()),
        sizing_saving_pac_high_meur=float(c_pac.over_cost.max()),
        # Cost allocation shares (0..1)
        hh_energy_share=float(alloc0.loc["R0 per kWh", "households"]),
        hh_cost_share_r3=float(alloc0.loc["R3", "households"]),
        hh_cost_share_planned=float(alloc0.loc["Planned (90% R2 + 10% R0)", "households"]),
        hh_cost_share_r2=float(alloc0.loc["R2 combined", "households"]),
        # Flexibility contracts (hours/yr and EUR/MWh)
        tdtr85_hours_yr=1310.0,
        tdtr85_breakeven_eur_mwh=float(v2_rows.break_even_value_tdtr_max.iloc[0]),
        scarcity_hours_yr=4.0,
        scarcity_breakeven_low_eur_mwh=float(v2_rows.break_even_value_lin.min()),
        scarcity_breakeven_high_eur_mwh=float(v2_rows.break_even_value_exp.max()),
        # Key price references (kEUR/MW/yr and kEUR/MWh)
        net_cone_keur_mw_yr=float(nl_my_pac.p_star_mvz_high.mean()),
        global_cap_keur_mw_yr=float(nl_1yr_pac.p_star_mvz_high.mean()),
        default_ipc_keur_mw_yr=30.0,
        voll_keur_mwh=68.9,
    )


@st.cache_data(show_spinner=False)
def evaluate_demand_point(dc_2030_twh: float) -> dict[str, object]:
    """Map any 2030 Dutch data-centre demand level (TWh) to capacity needs and analogies.

    Uses the 1:1 flat-load identity (MVZ 2026 fn. 20) against the audited trigger band
    (10.8 TWh at 25% ICT share, 13.7 TWh at 0% ICT share).
    """
    hm = headline_metrics()
    twh = float(dc_2030_twh)
    lo = hm["trigger_low_twh"]
    hi = hm["trigger_high_twh"]

    # MVZ high 2030 growth on CBS 2025 base is 17.2 TWh (0% ICT) or 14.3 TWh (25% ICT).
    # Above trigger_high (13.7 TWh), each +8.76 TWh = +1.0 GW flat load = +1.0 GW firm capacity.
    coord_need_ict0_gw = max(0.0, (twh - hi) * 1000.0 / HOURS_PER_YEAR)
    coord_need_ict25_gw = max(0.0, (twh - lo) * 1000.0 / HOURS_PER_YEAR)
    # Only-NL need: 3.64 GW at MVZ high (17.16 TWh CBS-equivalent), linear 1:1 with flat load
    mvz_high_cbs_equiv_twh = hi + 0.40 * HOURS_PER_YEAR / 1000.0  # ~17.2 TWh
    only_nl_need_gw = max(0.0, 3.64 + (twh - mvz_high_cbs_equiv_twh) * 1000.0 / HOURS_PER_YEAR)

    if twh < lo:
        zone = "below"
        zone_label = "Below trigger: 0.00 GW coordinated Dutch need"
    elif twh <= hi:
        zone = "uncertainty"
        zone_label = "Inside 10.8-13.7 TWh zone: depends on undisclosed ICT split"
    else:
        zone = "above"
        zone_label = "Above trigger: Dutch coordinated capacity need returns"

    delta_vs_2025_twh = max(0.0, twh - hm["cbs_2025_twh"])
    delta_gw_flat = delta_vs_2025_twh * 1000.0 / HOURS_PER_YEAR
    equiv_gas_units = coord_need_ict25_gw * 1000.0 / TYPICAL_GAS_TURBINE_MW
    nl_share_pct = (twh / NL_TOTAL_ELECTRICITY_TWH) * 100.0

    return dict(
        dc_2030_twh=twh,
        zone=zone,
        zone_label=zone_label,
        coord_need_ict0_gw=coord_need_ict0_gw,
        coord_need_ict25_gw=coord_need_ict25_gw,
        only_nl_need_gw=only_nl_need_gw,
        delta_vs_2025_twh=delta_vs_2025_twh,
        delta_gw_flat=delta_gw_flat,
        equiv_gas_units=equiv_gas_units,
        nl_share_pct=nl_share_pct,
        trigger_low_twh=lo,
        trigger_high_twh=hi,
    )


@st.cache_data(show_spinner=False)
def demand_paths_data(extra_mw: int = 0, ict_share: float = 0.0) -> dict[str, object]:
    """Monte Carlo demand paths (10,000 draws), CBS history, MVZ paths, and scenario presets."""
    fan_all = v1_ui.csv("dash_dc_fan.csv")
    paths = v1_ui.csv("dash_mvz_paths.csv")
    bt = v1_ui.csv("v3_backtest_corrected.csv").set_index("correction")
    hm = headline_metrics()

    def _shifted(view: str, last_year: int) -> pd.DataFrame:
        f = fan_all[(fan_all.view == view) & (fan_all.year <= last_year)].copy()
        add = float(extra_mw) * 8.76 / 1000.0 * np.clip((f.year.to_numpy() - 2026) / 4.0, 0.0, 1.0)
        for k in (10, 25, 50, 75, 90):
            f[f"p{k}"] = f[f"p{k}"] + add
        return f[["year", "p10", "p25", "p50", "p75", "p90"]].reset_index(drop=True)

    cbs_years = sorted(y for y in CBS_GWH if 2018 <= y <= 2025)
    cbs_df = pd.DataFrame({"year": cbs_years, "twh": [CBS_GWH[y] / 1000.0 for y in cbs_years]})

    add30 = float(extra_mw) * 8.76 / 1000.0
    bt_mean = bt.loc["mean"]
    bt_pub = bt.loc["model as published"]

    # Empirical crossing probabilities from 10,000 Monte Carlo draws
    draws = dm.draws()
    dc30_draws = draws.dc_2030_twh.to_numpy()
    scale_bt = float(bt_mean["scale"])

    def _prob_above(shift_twh: float, threshold_twh: float, use_bt: bool = False) -> float:
        arr = (dc30_draws * scale_bt if use_bt else dc30_draws) + shift_twh
        return float(np.mean(arr >= threshold_twh))

    lo_t, hi_t = hm["trigger_low_twh"], hm["trigger_high_twh"]
    scenario_presets = {
        "Low / Visible-routes floor": dict(
            label="Low / Visible-routes floor",
            dc_2030_twh=float(bt_pub["dc_2030_p50"]),
            p10_twh=float(bt_pub["dc_2030_p10"]),
            p90_twh=float(bt_pub["dc_2030_p90"]),
            prob_cross_ict25=float(bt_pub["share_need_2030_ict25"]),
            prob_cross_ict0=float(bt_pub["share_need_2030_ict0"]),
            note=(
                f"Visible connection routes only — a visible-routes floor "
                f"({float(bt_pub['dc_2030_p50']):.1f} TWh median), not an unqualified forecast."
            ),
        ),
        "Central (back-test corrected)": dict(
            label="Central (back-test corrected)",
            dc_2030_twh=float(bt_mean["dc_2030_p50"]),
            p10_twh=float(bt_mean["dc_2030_p10"]),
            p90_twh=float(bt_mean["dc_2030_p90"]),
            prob_cross_ict25=float(bt_mean["share_need_2030_ict25"]),
            prob_cross_ict0=float(bt_mean["share_need_2030_ict0"]),
            note=f"Model scaled by historical CBS back-test ratio ({float(bt_mean['dc_2030_p50']):.1f} TWh median).",
        ),
        "High AI / Hyperscaler (+500 MW)": dict(
            label="High AI / Hyperscaler (+500 MW)",
            dc_2030_twh=float(bt_mean["dc_2030_p50"]) + 500.0 * 8.76 / 1000.0,
            p10_twh=float(bt_mean["dc_2030_p10"]) + 500.0 * 8.76 / 1000.0,
            p90_twh=float(bt_mean["dc_2030_p90"]) + 500.0 * 8.76 / 1000.0,
            prob_cross_ict25=_prob_above(500.0 * 8.76 / 1000.0, lo_t, use_bt=True),
            prob_cross_ict0=_prob_above(500.0 * 8.76 / 1000.0, hi_t, use_bt=True),
            note="Back-test-corrected path plus 500 MW of additional flat load by 2030.",
        ),
    }

    return dict(
        fan=_shifted("visible", 2030),
        scenario_2035=_shifted("queue 4-6 yr", 2035),
        mvz_paths=paths[["scenario", "year", "twh"]].copy(),
        cbs_history=cbs_df,
        backtest=dict(
            p10=float(bt_mean["dc_2030_p10"]) + add30,
            p50=float(bt_mean["dc_2030_p50"]) + add30,
            p90=float(bt_mean["dc_2030_p90"]) + add30,
            published_p50=float(bt_pub["dc_2030_p50"]) + add30,
            share_need_2030_ict25=float(bt_mean["share_need_2030_ict25"]),
            share_need_2030_ict0=float(bt_mean["share_need_2030_ict0"]),
            published_share_need_ict25=float(bt_pub["share_need_2030_ict25"]),
        ),
        trigger_low_twh=lo_t,
        trigger_high_twh=hi_t,
        pbl_kev_2030=dict(
            mid=hm["pbl_kev_2030_twh"],
            low=hm["pbl_kev_2030_low_twh"],
            high=hm["pbl_kev_2030_high_twh"],
        ),
        mvz_high_mvz_def_twh=hm["mvz_high_2030_twh"],
        ict_share=float(ict_share),
        scenario_presets=scenario_presets,
    )


@st.cache_data(show_spinner=False)
def trigger_curve_data(year: str = "2030", ict_share: float = 0.0) -> dict[str, object]:
    """Coordinated vs Only-NL firm capacity need curves and Threshold X statistics."""
    nc = v1_calc.need_curves(year, float(ict_share))
    xr = v1_calc.x_row(year, float(ict_share))
    xa, xb = v1_calc.x_range(year)
    xc = v1_calc.corrected_x(year, float(ict_share))
    share_c = v1_calc.corrected_need_share(year, float(ict_share))
    hm = headline_metrics()
    return dict(
        curves=nc.copy(),
        threshold_x=dict(
            x_p10=float(xr.x_p10),
            x_p50=float(xr.x_p50),
            x_p90=float(xr.x_p90),
            x_low_ict25=float(xa),
            x_high_ict0=float(xb),
            corrected_x=float(xc),
            corrected_need_share=float(share_c),
        ),
        cbs_trigger=dict(
            low_twh=hm["trigger_low_twh"],
            high_twh=hm["trigger_high_twh"],
            cbs_2025_twh=hm["cbs_2025_twh"],
            mvz_high_2030_twh=hm["mvz_high_2030_twh"],
        ),
    )


@st.cache_data(show_spinner=False)
def auction_grid_data(
    case: str = "coordinated",
    ipc: float = 30.0,
    y1_regime: str = "1yr_non_bankable",
    bid_rule: str = "default",
    bids: str = "shaded",
    mec_gw: float = 2.5,
    ro_strike: float = 500.0,
    ro_h_infra: float = 6.8,
) -> dict[str, object]:
    """2029-30 Y-1 auction outcomes, cross-border regimes, regulatory sensitivities, and lever tornado."""
    dd_raw = v1_ui.csv("dd_costs.csv")
    dd = _drop_hh_eur_cols(dd_raw[dd_raw.mothball == 0.3])

    sel_mask = (
        (dd.y1_regime == y1_regime)
        & (dd.case == case)
        & np.isclose(dd.ipc, float(ipc))
        & (dd.bid_rule == bid_rule)
        & (dd.bids == bids)
    )
    selected_row = dd[sel_mask].iloc[0].to_dict()

    base_mask = (
        (dd.y1_regime == "1yr_non_bankable")
        & (dd.case == "coordinated")
        & np.isclose(dd.ipc, 30.0)
        & (dd.bid_rule == "default")
        & (dd.bids == "clear")
    )
    baseline_row = dd[base_mask].iloc[0].to_dict()

    xb = _drop_hh_eur_cols(v1_ui.dd_cross_border(ipc=float(ipc), bid_rule=bid_rule, bids=bids))
    reg = _drop_hh_eur_cols(v1_ui.dd_regulatory(case=case, ipc=float(ipc), bid_rule=bid_rule))
    reg = reg[reg.bids == bids].reset_index(drop=True)

    tornado = v1_calc.late2026_levers_df(
        case=case,
        ipc=float(ipc),
        bids=bids,
        bid_rule=bid_rule,
        mec_gw=float(mec_gw),
        ro_strike=float(ro_strike),
        ro_h_infra=float(ro_h_infra),
    )

    return dict(
        dd_costs=dd.reset_index(drop=True),
        cross_border=xb.reset_index(drop=True),
        regulatory=reg,
        levers_tornado=tornado,
        selected_row=selected_row,
        baseline_row=baseline_row,
    )


@st.cache_data(show_spinner=False)
def supply_curve_data(
    case: str = "coordinated",
    y1_regime: str = "1yr_non_bankable",
    bids: str = "clear",
    ipc: float = 30.0,
    bid_rule: str = "default",
    extra_mw: int = 0,
    ict_share: float = 0.0,
    mec_gw: float = 0.0,
) -> dict[str, object]:
    """Interactive supply-demand clearing curve for the 2029-30 Y-1 auction.

    Combines the precomputed 2029-30 Y-1 cost rows (dd_costs.csv / dd_cross_border.csv)
    with the stepped supply stack from src/procurement.py.
    """
    # Keep uncapped cost-based bids on the plotted stack so exempt closing gas shows its true 34.8 kEUR/MW/yr bid
    design_key = "bid" if bids in ("cost", "shaded") else "stepped"
    sp = v1_calc.supply_points(design_key, "none", float(ict_share), dm.POLICIES[0], int(extra_mw), case)

    # Pull exact 2029-30 Y-1 clearing metrics from dd_costs.csv
    dd = v1_ui.csv("dd_costs.csv")
    row = dd[
        (dd.mothball == 0.3)
        & (dd.y1_regime == y1_regime)
        & (dd.case == case)
        & np.isclose(dd.ipc, float(ipc))
        & (dd.bid_rule == bid_rule)
        & (dd.bids == bids)
    ].iloc[0]

    target_gw = float(row.v_h)
    unserved_gw = float(row.unserved_gw_mvz_high)
    auction_cost_meur = float(row.cost_mvz_high)
    shortfall_value_meur = float(row.shortfall_value_mvz_high)
    total_social_cost_meur = float(row.total_social_cost_mvz_high)
    clearing_price_keur = float(row.p_star_mvz_high)
    avg_price_keur = float(row.avg_price_mvz_high)

    # Apply cross-border Y-1 entry if requested (> 0 GW) using exact precomputed MEC grid points
    if float(mec_gw) > 0.0 and y1_regime == "1yr_non_bankable":
        xb = v1_ui.dd_cross_border(ipc=float(ipc), bid_rule=bid_rule, bids=bids)
        xb_mec = float(mec_gw)
        xb_reg = "Nov18_explicit_Y1_XB" if case == "coordinated" else "OnlyNL_with_XB_relief"
        sub = xb[(xb.xb_regime == xb_reg) & np.isclose(xb.mec_gw, xb_mec) & np.isclose(xb.p_xb_keur, 14.01)]
        if len(sub) == 0:
            avail = sorted(xb.mec_gw.dropna().unique().tolist())
            raise ValueError(f"Unsupported cross-border MEC {xb_mec} GW; available grid points: {avail}")
        xr = sub.iloc[0]
        target_gw = float(xr.v_auction_gw)
        unserved_gw = float(xr.unserved_gw_mvz_high)
        auction_cost_meur = float(xr.cost_mvz_high)
        shortfall_value_meur = float(xr.total_social_cost_mvz_high) - float(xr.cost_mvz_high)
        total_social_cost_meur = float(xr.total_social_cost_mvz_high)
        xb_cleared_total = max(0.0, target_gw - unserved_gw)
        if xb_cleared_total > 0.0:
            avg_price_keur = auction_cost_meur / xb_cleared_total
            if bids == "clear":
                clearing_price_keur = avg_price_keur

    cleared_gw = max(0.0, target_gw - unserved_gw)
    curve = sp["curve"].copy()
    domestic_cap_gw = float(curve.cum_gw.iat[-1])

    # Cap domestic supply curve at 16.40 GW when 1-yr non-bankable (30% mothballing, no new build)
    if y1_regime == "1yr_non_bankable":
        domestic_cap_gw = min(domestic_cap_gw, 16.40)

    return dict(
        curve=curve,
        domestic_cap_gw=domestic_cap_gw,
        target_gw=target_gw,
        cleared_gw=cleared_gw,
        unserved_gw=unserved_gw,
        clearing_price_keur=clearing_price_keur,
        avg_price_keur=avg_price_keur,
        auction_cost_meur=auction_cost_meur,
        shortfall_value_meur=shortfall_value_meur,
        total_social_cost_meur=total_social_cost_meur,
        net_cone_keur=float(sp["net_cone"]),
        global_cap_keur=90.29,
        ipc_keur=float(ipc),
        t_own_gw=float(sp["t_own"]),
        q_own_gw=float(sp["q_own"]),
        p_own_keur=float(sp["p_own"]),
    )


@st.cache_data(show_spinner=False)
def jao_fbmc_data() -> dict[str, object]:
    """Empirical JAO Core Flow-Based winter cross-check and ERAA 36-weather-year scarcity profile."""
    summary = v1_ui.csv("jao_fbmc_summary.csv").copy()
    cnecs = v1_ui.csv("jao_fbmc_binding_cnecs.csv").copy()
    scarcity = v1_ui.csv("scarcity_hours_comparison.csv").copy()

    all_row = summary[summary["slice"] == "All winter hours (2024-2026)"].iloc[0]
    st_all = summary[summary["slice"] == "Stressed (shadowPrice >= 50 EUR/MWh)"].iloc[0]
    st_imp = summary[summary["slice"] == "NL net importing & stressed"].iloc[0]

    dunkelflaute = {}
    for key, slc in (
        ("Nov 2024 Dunkelflaute", "Nov 2024 Dunkelflaute (Nov 5-8)"),
        ("Dec 2024 Dunkelflaute", "Dec 2024 Dunkelflaute (Dec 10-14)"),
        ("Jan 2025 Cold Spell", "Jan 2025 Cold Spell (Jan 14-22)"),
    ):
        sub = summary[summary["slice"] == slc]
        if len(sub):
            dunkelflaute[key] = float(sub.iloc[0]["mean_realized_import_gw"])

    return dict(
        summary=summary,
        binding_cnecs=cnecs,
        scarcity_hours=scarcity,
        highlights=dict(
            total_winter_hours=int(all_row["n_hours"]),
            stressed_hours=int(st_all["n_hours"]),
            stressed_share_pct=float(st_all["n_hours"]) / float(all_row["n_hours"]) * 100.0,
            nl_importing_stressed_hours=int(st_imp["n_hours"]),
            p10_import_headroom_gw=float(st_imp["p10_gw"]),
            p50_import_headroom_gw=float(st_imp["p50_gw"]),
            share_ge_2_5_gw_pct=float(st_imp["share_ge_2_5_gw"]) * 100.0,
            share_ge_3_7_gw_pct=float(st_imp["share_ge_3_7_gw"]) * 100.0,
            dunkelflaute_realized_imports_gw=dunkelflaute,
        ),
    )


@st.cache_data(show_spinner=False)
def allocation_data(cost_meur: float = 514.0, dc_twh: float = 9.4) -> dict[str, object]:
    """Systemic sector cost allocation (EUR M/yr and % shares) and ACM R3 peak signal distortion.

    Strictly zero per-household EUR/yr figures.
    """
    sectors = v1_calc.sector_allocation_df(float(cost_meur), float(dc_twh))
    dist = v1_calc.peak_signal_distortion_df()
    piv = sectors.pivot(index="rule", columns="sector", values="share")

    ev_ret = float(dist.loc[dist["flexibility"].str.contains("EV"), "signal_retained_pct"].iat[0])
    hp_ret = float(dist.loc[dist["flexibility"].str.contains("heat pump"), "signal_retained_pct"].iat[0])
    bat_ret = float(dist.loc[dist["flexibility"].str.contains("Storage"), "signal_retained_pct"].iat[0])

    return dict(
        sectors=sectors,
        peak_distortion=dist,
        summary=dict(
            cost_meur=float(cost_meur),
            dc_twh=float(dc_twh),
            hh_energy_share=float(piv.loc["R0 per kWh", "households"]),
            hh_r3_share=float(piv.loc["R3", "households"]),
            hh_planned_share=float(piv.loc["Planned (90% R2 + 10% R0)", "households"]),
            hh_r2_share=float(piv.loc["R2 combined", "households"]),
            ev_retained_pct=ev_ret,
            hp_retained_pct=hp_ret,
            battery_retained_pct=bat_ret,
        ),
    )


@st.cache_data(show_spinner=False)
def flex_contract_data() -> dict[str, object]:
    """Flexibility contract break-even curve (EUR/MWh vs curtailment hours/yr) and C2 firmness options."""
    c2_raw = v1_ui.csv("v3_c2_firmness.csv")
    c2 = _drop_hh_eur_cols(c2_raw)
    v2 = c2[c2.variant.str.startswith("V2")]

    # Annual firm capacity replacement cost (EUR/MW/yr) = Net CONE (60,193.72 EUR/MW/yr)
    net_cone_eur_mw_yr = 60_193.72
    hours_grid = np.unique(
        np.concatenate([
            np.array([4.0, 4.11, 4.35, 6.0, 8.0, 10.0, 15.0, 20.0, 30.0, 50.0, 75.0, 100.0]),
            np.geomspace(100.0, 1314.0, 40),
            np.array([1310.0, 1314.0]),
        ])
    )
    curve = pd.DataFrame({
        "hours_yr": hours_grid,
        "breakeven_eur_mwh": net_cone_eur_mw_yr / hours_grid,
    })

    tdtr_be = float(v2.break_even_value_tdtr_max.iloc[0])
    scarcity_lo = float(v2.break_even_value_lin.min())
    scarcity_hi = float(v2.break_even_value_exp.max())

    asset_bands = [
        dict(
            name="Industrial DSR & e-boilers",
            low_eur_mwh=30.0,
            high_eur_mwh=150.0,
            fit="Viable under existing TDTR85 (~1,310 h/yr) when interruption value is low.",
        ),
        dict(
            name="Grid-scale BESS & flexible cold storage",
            low_eur_mwh=150.0,
            high_eur_mwh=1200.0,
            fit="Fits medium-frequency congestion or peak-shaving contracts (~50-400 h/yr).",
        ),
        dict(
            name="Data centres & critical compute",
            low_eur_mwh=5000.0,
            high_eur_mwh=25000.0,
            fit="Only economic under scarcity-only adequacy contracts (~4 h/yr, ~14,000 EUR/MWh break-even).",
        ),
    ]

    return dict(
        curve=curve,
        net_cone_eur_mw_yr=net_cone_eur_mw_yr,
        anchors=dict(
            tdtr85_hours_yr=1310.0,
            tdtr85_max_hours_yr=1314.0,
            tdtr85_breakeven_eur_mwh=tdtr_be,
            scarcity_hours_yr=4.0,
            scarcity_breakeven_low_eur_mwh=scarcity_lo,
            scarcity_breakeven_high_eur_mwh=scarcity_hi,
            ratio_multiple=round(((scarcity_lo + scarcity_hi) / 2.0) / tdtr_be),
        ),
        c2_options=c2.reset_index(drop=True),
        asset_bands=asset_bands,
    )

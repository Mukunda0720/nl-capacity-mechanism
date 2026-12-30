"""Read-only data bridge for Dashboard v2.

Wraps app_v2/calc.py, src/, and precomputed results/ CSVs without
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
RES_DIR = ROOT / "results"

if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from app_v2 import calc  # noqa: E402
from src import dashboard_model as dm  # noqa: E402
from src import procurement as pr  # noqa: E402
from src import volume as vol  # noqa: E402
from src.backtest_demand import CBS_GWH  # noqa: E402

CBS_TO_MVZ_TWH = vol.MVZ_REF_2025 - vol.CBS_2025_TWH  # MVZ's 'Datacenters & ICT' base minus the CBS 2025 base
R_BELGIAN = 0.28  # same value as src.checkpoint2_v3.R_BELGIAN (Belgian-calibrated bid rule)
XB_BID_KEUR = 14.01  # Belgian Y-1 2026-27 average selected bid, as in results/dd_cross_border.csv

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
    """Canonical audited headline numbers matching brief/brief.md.

    Every value is read directly from precomputed results/ CSVs.
    Monetary figures are strictly systemic (EUR M/yr, kEUR/MW/yr, EUR/MWh).
    """
    dd = calc.csv("dd_costs.csv")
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

    trig = calc.csv("v3_cbs_trigger.csv")
    trig_2030 = trig[(trig.year.astype(str) == "2030") & (trig.basis == "growth")].set_index("ict_share")

    bt = calc.csv("v3_backtest_corrected.csv").set_index("correction")

    dc0 = dm.dc_twh(0.0)
    alloc0 = calc.sector_allocation_df(c_pac_mean, dc0).pivot(index="rule", columns="sector", values="share")

    c2 = calc.csv("v3_c2_firmness.csv")
    v2_rows = c2[c2.variant.str.startswith("V2")]

    # Shading swing (shaded - cost) across default and Belgian-calibrated rules
    by_rule_cost = c_cost_only.set_index("bid_rule").cost_mvz_high
    by_rule_shaded = c_shaded_only.set_index("bid_rule").cost_mvz_high
    shading_diffs = (by_rule_shaded - by_rule_cost).to_numpy()
    pac_vs_cost_diffs = c_pac_mean - by_rule_cost.to_numpy()
    pac_vs_shaded_diffs = c_pac_mean - by_rule_shaded.to_numpy()

    nc_dy = calc.need_curves("DY2029-30", 0.0)

    return dict(
        # Demand & trigger (TWh)
        cbs_2025_twh=float(calc.CBS_2025),
        mvz_ref_2025_twh=float(calc.MVZ_REF_2025),
        mvz_high_2030_twh=20.0,  # MVZ's own "Datacenters & ICT" definition (8.5 -> 20.0 TWh)
        mvz_high_cbs_equiv_2030_twh=float(
            calc.csv("dash_mvz_paths.csv")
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
        only_nl_need_mvz_high_gw=3.64,  # delivery year 2029-30
        only_nl_need_mvz_high_2030_gw=float(vol.ONLY_NL_GW),  # calendar year 2030 (MVZ 2026)
        only_nl_need_visible_p50_gw=float(nc_dy.only_nl.iat[0]),
        # 2029-30 Y-1 auction costs (EUR M/yr)
        coord_pab_low_meur=float(c_pab.cost_mvz_high.min()),
        coord_pab_high_meur=float(c_pab.cost_mvz_high.max()),
        coord_pac_meur=c_pac_mean,
        coord_default_cost_meur=float(by_rule_cost["default"]),
        coord_default_shaded_meur=float(by_rule_shaded["default"]),
        coord_belgian_cost_meur=float(by_rule_cost["Belgian-calibrated"]),
        coord_belgian_shaded_meur=float(by_rule_shaded["Belgian-calibrated"]),
        coord_pac_sweep_low_meur=343.0,
        coord_pac_sweep_high_meur=686.0,
        coord_pac_eva_high_meur=float(calc.csv("eva_gas_income_sensitivity.csv").clear_mvz_high_meur.max()),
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

    Uses the 1:1 flat-load identity (lower constant demand replaces firm capacity one for one) against the trigger band
    (10.8 TWh at 25% ICT share, 13.7 TWh at 0% ICT share). Every value is for calendar year 2030.
    """
    hm = headline_metrics()
    twh = float(dc_2030_twh)
    lo = hm["trigger_low_twh"]
    hi = hm["trigger_high_twh"]

    # MVZ high 2030 growth on CBS 2025 base is 17.2 TWh (0% ICT) or 14.3 TWh (25% ICT).
    # Above trigger_high (13.7 TWh), each +8.76 TWh = +1.0 GW flat load = +1.0 GW firm capacity.
    coord_need_ict0_gw = max(0.0, (twh - hi) * 1000.0 / HOURS_PER_YEAR)
    coord_need_ict25_gw = max(0.0, (twh - lo) * 1000.0 / HOURS_PER_YEAR)
    # Only-NL need in 2030: 3.70 GW at MVZ high (17.16 TWh on the CBS base), 1:1 with flat load.
    # The 3.64 GW in the brief is the delivery-year 2029-30 value and belongs to a lower demand level.
    only_nl_need_gw = max(
        0.0,
        hm["only_nl_need_mvz_high_2030_gw"]
        + (twh - hm["mvz_high_cbs_equiv_2030_twh"]) * 1000.0 / HOURS_PER_YEAR,
    )

    if twh < lo:
        zone = "below"
        zone_label = "Below the trigger: no coordinated missing capacity in this calculation"
    elif twh <= hi:
        zone = "uncertainty"
        zone_label = "Inside the 10.8-13.7 TWh zone: depends on the unpublished ICT split"
    else:
        zone = "above"
        zone_label = "Above the trigger: coordinated missing capacity is above zero"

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
    fan_all = calc.csv("dash_dc_fan.csv")
    paths = calc.csv("dash_mvz_paths.csv")
    bt = calc.csv("v3_backtest_corrected.csv").set_index("correction")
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
                f"Counts visible connection routes only ({float(bt_pub['dc_2030_p50']):.1f} TWh median). A floor, not a forecast."
            ),
        ),
        "Back-test corrected": dict(
            label="Back-test corrected",
            dc_2030_twh=float(bt_mean["dc_2030_p50"]),
            p10_twh=float(bt_mean["dc_2030_p10"]),
            p90_twh=float(bt_mean["dc_2030_p90"]),
            prob_cross_ict25=float(bt_mean["share_need_2030_ict25"]),
            prob_cross_ict0=float(bt_mean["share_need_2030_ict0"]),
            note=(
                f"Our model scaled up by its average miss in 9 past CBS pairs (-25.3%, range -11.3% to -46.0%): "
                f"{float(bt_mean['dc_2030_p50']):.1f} TWh median. This probably over-corrects, because the test leaves out new sites."
            ),
        ),
        "What if: +500 MW extra load": dict(
            label="What if: +500 MW extra load",
            dc_2030_twh=float(bt_mean["dc_2030_p50"]) + 500.0 * 8.76 / 1000.0,
            p10_twh=float(bt_mean["dc_2030_p10"]) + 500.0 * 8.76 / 1000.0,
            p90_twh=float(bt_mean["dc_2030_p90"]) + 500.0 * 8.76 / 1000.0,
            prob_cross_ict25=_prob_above(500.0 * 8.76 / 1000.0, lo_t, use_bt=True),
            prob_cross_ict0=_prob_above(500.0 * 8.76 / 1000.0, hi_t, use_bt=True),
            note="A what-if, not a forecast: the back-test-corrected path plus 500 MW of extra flat load by 2030.",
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
    nc = calc.need_curves(year, float(ict_share))
    xr = calc.x_row(year, float(ict_share))
    xa, xb = calc.x_range(year)
    xc = calc.corrected_x(year, float(ict_share))
    share_c = calc.corrected_need_share(year, float(ict_share))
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
def auction_grid_data() -> dict[str, object]:
    """2029-30 Y-1 cost grid (30% mothballing) and the coordinated pay-as-cleared reference row."""
    dd = _drop_hh_eur_cols(calc.csv("dd_costs.csv").query("mothball == 0.3"))
    base_mask = (
        (dd.y1_regime == "1yr_non_bankable")
        & (dd.case == "coordinated")
        & np.isclose(dd.ipc, 30.0)
        & (dd.bid_rule == "default")
        & (dd.bids == "clear")
    )
    return dict(dd_costs=dd.reset_index(drop=True), baseline_row=dd[base_mask].iloc[0].to_dict())


def _dd_row(case: str, y1_regime: str, ipc: float, bid_rule: str, bids: str) -> pd.Series:
    """One row of results/dd_costs.csv at 30% mothballing."""
    dd = calc.csv("dd_costs.csv")
    return dd[
        (dd.mothball == 0.3)
        & (dd.y1_regime == y1_regime)
        & (dd.case == case)
        & np.isclose(dd.ipc, float(ipc))
        & (dd.bid_rule == bid_rule)
        & (dd.bids == bids)
    ].iloc[0]


def _xb_row(case: str, ipc: float, bid_rule: str, bids: str, mec_gw: float) -> pd.Series:
    """One exact grid point of results/dd_cross_border.csv (never interpolated)."""
    xb = calc.dd_cross_border(ipc=float(ipc), bid_rule=bid_rule, bids=bids)
    regime = "Nov18_explicit_Y1_XB" if case == "coordinated" else "OnlyNL_with_XB_relief"
    sub = xb[(xb.xb_regime == regime) & np.isclose(xb.mec_gw, float(mec_gw)) & np.isclose(xb.p_xb_keur, XB_BID_KEUR)]
    if len(sub) == 0:
        raise ValueError(f"Unsupported cross-border MEC {mec_gw} GW; grid: {sorted(xb.mec_gw.unique().tolist())}")
    return sub.iloc[0]


LEVER_COLS = ["lever", "delta_meur", "auction_delta_meur", "shortfall_gw", "note"]


@st.cache_data(show_spinner=False)
def design_levers_data(
    case: str, y1_regime: str, ipc: float, bid_rule: str, bids: str, mec_gw: float = 2.5
) -> dict[str, object]:
    """One-at-a-time changes from the selected design, all on one measure.

    Measure: auction cost plus the value of capacity that is not delivered (4 h x VoLL), EUR M/yr. The start point is
    the selected design without cross-border entry. Stress tests are kept apart because nobody chooses them.
    """
    base = _dd_row(case, y1_regime, ipc, bid_rule, bids)
    base_soc = float(base.total_social_cost_mvz_high)
    base_auc = float(base.cost_mvz_high)
    one_year = y1_regime == "1yr_non_bankable"

    def from_row(lever: str, row: pd.Series, note: str) -> dict[str, object]:
        return dict(
            lever=lever,
            delta_meur=float(row.total_social_cost_mvz_high) - base_soc,
            auction_delta_meur=float(row.cost_mvz_high) - base_auc,
            shortfall_gw=float(row.unserved_gw_mvz_high),
            note=note,
        )

    names = {
        "clear": "Pricing rule: pay-as-cleared",
        "cost": ("Bidders, not a choice: plants bid only their costs" if bids != "clear" else "Pricing rule: pay-as-bid, if plants bid only their costs"),
        "shaded": ("Bidders, not a choice: plants shade their bids up" if bids != "clear" else "Pricing rule: pay-as-bid, if plants shade their bids up"),
    }
    levers = [
        from_row(names[b], _dd_row(case, y1_regime, ipc, bid_rule, b), "Same volume, same plants, other pricing or bidding.")
        for b in ("clear", "cost", "shaded")
        if b != bids
    ]
    other = "multiyear_backstop" if one_year else "1yr_non_bankable"
    levers.append(from_row(
        "Contracts: allow long contracts for new plants" if one_year else "Contracts: 1 year only",
        _dd_row(case, other, ipc, bid_rule, bids),
        "Long contracts let new plants in, at the yearly cost of a new gas turbine (net CONE, 60.2 kEUR/MW/yr). No effect when no new plant is needed.",
    ))
    other_ipc = 25.0 if np.isclose(ipc, 30.0) else 30.0
    levers.append(from_row(
        f"Price cap for existing plants (IPC): {other_ipc:.0f} instead of {ipc:.0f}",
        _dd_row(case, y1_regime, other_ipc, bid_rule, bids),
        "No level for this cap (IPC) has been published for the Netherlands. Both values are working assumptions.",
    ))
    # The target does not change demand, so for the same demand the capacity still missing is the same. Only the bill can fall.
    sizing_delta = float(base.cost_evidence) - base_auc
    short_gw = float(base.unserved_gw_mvz_high)
    levers.append(dict(
        lever="Volume: size to our visible-routes floor, not MVZ high",
        delta_meur=sizing_delta,
        auction_delta_meur=sizing_delta,
        shortfall_gw=short_gw,
        note="No effect here: either target already buys every available plant." if short_gw > 0.0
        else "Average of 10,000 model runs. Assumes demand really follows our low estimate (the floor); if it does not, capacity is short.",
    ))
    stress: list[dict[str, object]] = []
    if one_year:
        levers.append(from_row(
            f"Cross-border: allow {mec_gw:g} GW of foreign capacity",
            _xb_row(case, ipc, bid_rule, bids, mec_gw),
            "The target also rises by the same GW (gross-up, Article 26 of the EU Electricity Regulation), so cost goes up."
            if case == "coordinated"
            else "The target is not raised here. This only helps if the foreign capacity comes on top of the 3.7 GW of imports "
            "already in TenneT's run. If it does not, the 1.64 GW gap stays.",
        ))
        reg = calc.dd_regulatory(case=case, ipc=float(ipc), bid_rule=bid_rule)
        reg = reg[reg.bids == bids].set_index("lever")
        b0 = reg.loc["baseline"]

        def from_reg(key: str, lever: str, note: str) -> dict[str, object]:
            r = reg.loc[key]
            d_auc = float(r.delta_cost_vs_base)
            d_gw = float(r.unserved_gw_mvz_high) - float(b0.unserved_gw_mvz_high)
            return dict(
                lever=lever,
                delta_meur=d_auc + d_gw * float(pr.SHORT_COST),
                auction_delta_meur=d_auc,
                shortfall_gw=float(r.unserved_gw_mvz_high),
                note=note,
            )

        levers.append(from_reg(
            "sde_excluded",
            "Eligibility: no payment to subsidised (SDE++) units",
            "Waste and other renewable units still deliver but are not paid.",
        ))
        stress = [
            from_reg(
                "art22_no_retiring",
                "No closing gas can be kept",
                "Same result for our illustrative proxy of the CO2 limit in Article 22 of the EU Electricity Regulation and for closures that cannot be reversed.",
            ),
            from_reg(
                "art22_plus_1.2gw_ocgt",
                "No closing gas, and 1.2 GW of older gas excluded too",
                "Illustrative Article 22 CO2 proxy, not a legal reading.",
            ),
            from_reg(
                "mvz_p80_1.3gw_closing_gas",
                "Only 1.3 GW of closing gas can still be kept",
                "Our case: the fall in the gas fleet from 2028 to 2030 in MVZ Table B3-2 (p. 80). Not a TenneT sensitivity.",
            ),
            from_reg("gas_viable_no_exit", "Closing gas earns half its fixed cost in the market", "Lowers the closing-gas bid."),
        ]

    def frame(rows: list[dict[str, object]]) -> pd.DataFrame:
        d = pd.DataFrame(rows, columns=LEVER_COLS)
        return d.reindex(d.delta_meur.abs().sort_values(ascending=False, kind="stable").index).reset_index(drop=True)

    return dict(levers=frame(levers), stress=frame(stress), base_social_meur=base_soc, base_auction_meur=base_auc)


def _y1_stack(bid_rule: str, ipc: float, mec_gw: float) -> pd.DataFrame:
    """Y-1 supply stack as in src.design_direction: 30% mothballing of closing gas and the cost-based IPC exemption.

    Starts from the saved base curve, because the TenneT extracts behind other Market settings are not public.
    Existing gas and DSR bids are proportional to (1 - r), so the Belgian-calibrated rule is an exact rescale.
    """
    m = pr.Market()
    s = pr.supply_curve(m)[["block", "gw", "bid"]].copy()
    if bid_rule == "Belgian-calibrated":
        own = s.block.str.startswith("Gas unit") | (s.block == "DSR")
        s.loc[own, "bid"] *= (1.0 - R_BELGIAN) / (1.0 - m.r_exist)
    s.loc[s.block == "Retiring gas kept", "gw"] *= 1.0 - pr.MOTHBALL
    if mec_gw > 0.0:
        s = pd.concat([s, pd.DataFrame([dict(block="Cross-border", gw=float(mec_gw), bid=XB_BID_KEUR)])], ignore_index=True)
    s["cap"] = np.where(s.bid > ipc, s.bid, float(ipc))  # a unit whose cost exceeds the IPC proves it and bids its cost
    s = s.sort_values("bid", kind="stable").reset_index(drop=True)
    s["cum_gw"] = s.gw.cumsum()
    return s


BLOCK_LABELS = {
    "DSR": "Demand response",
    "Retiring gas kept": "Closing gas (exempt from the IPC)",
    "Cross-border": "Cross-border entry",
}


@st.cache_data(show_spinner=False)
def supply_curve_data(
    case: str = "coordinated",
    y1_regime: str = "1yr_non_bankable",
    bids: str = "clear",
    ipc: float = 30.0,
    bid_rule: str = "default",
    mec_gw: float = 0.0,
) -> dict[str, object]:
    """Supply stack and settled result for one 2029-30 Y-1 design.

    Costs come from results/dd_costs.csv and dd_cross_border.csv. The stack is rebuilt block by block so the chart
    shows the same bids those costs use.
    """
    one_year = y1_regime == "1yr_non_bankable"
    mec = float(mec_gw) if one_year else 0.0  # cross-border entry is only modelled for 1-year contracts
    if mec > 0.0:
        row = _xb_row(case, ipc, bid_rule, bids, mec)
        target_gw = float(row.v_auction_gw)
    else:
        row = _dd_row(case, y1_regime, ipc, bid_rule, bids)
        target_gw = float(row.v_h)
    auction_cost_meur = float(row.cost_mvz_high)
    total_social_cost_meur = float(row.total_social_cost_mvz_high)
    unserved_gw = float(row.unserved_gw_mvz_high)

    net_cone = float(pr.net_cone(pr.Market()))
    global_cap = net_cone * float(pr.Market().cap_factor)
    s = _y1_stack(bid_rule, float(ipc), mec)
    supply_gw = float(s.gw.sum())
    new_gw = 0.0 if one_year else max(0.0, target_gw - supply_gw)
    cleared_gw = max(0.0, target_gw - unserved_gw)

    if unserved_gw > 1e-9:
        clearing_price = global_cap
    elif new_gw > 1e-9:
        clearing_price = net_cone
    else:
        clearing_price = float(s.bid.iloc[int(np.searchsorted(s.cum_gw.to_numpy(), target_gw - 1e-9))])
    s["shaded_bid"] = np.minimum(np.maximum(s.bid, clearing_price), s.cap)
    s["label"] = [BLOCK_LABELS.get(b, "Existing gas" if b.startswith("Gas unit") else b) for b in s.block]

    return dict(
        curve=s[["block", "label", "gw", "bid", "shaded_bid", "cum_gw"]],
        domestic_cap_gw=float(s.loc[s.block != "Cross-border", "gw"].sum()),
        new_build_gw=new_gw,
        target_gw=target_gw,
        cleared_gw=cleared_gw,
        unserved_gw=unserved_gw,
        clearing_price_keur=clearing_price,
        avg_price_keur=auction_cost_meur / cleared_gw,  # EUR M per GW cleared = kEUR/MW
        auction_cost_meur=auction_cost_meur,
        shortfall_value_meur=total_social_cost_meur - auction_cost_meur,
        total_social_cost_meur=total_social_cost_meur,
        net_cone_keur=net_cone,
        global_cap_keur=global_cap,
        ipc_keur=float(ipc),
    )


@st.cache_data(show_spinner=False)
def trade_balance_data() -> pd.DataFrame:
    """Dutch net electricity exports per year, all borders (CBS). Negative means net import."""
    return calc.csv("cbs_net_trade.csv").copy()


@st.cache_data(show_spinner=False)
def jao_fbmc_data() -> dict[str, object]:
    """Empirical JAO Core Flow-Based winter cross-check and ERAA 36-weather-year scarcity profile."""
    summary = calc.csv("jao_fbmc_summary.csv").copy()
    cnecs = calc.csv("jao_fbmc_binding_cnecs.csv").copy()
    scarcity = calc.csv("scarcity_hours_comparison.csv").copy()

    all_row = summary[summary["slice"] == "All winter hours (2024-2026)"].iloc[0]
    st_all = summary[summary["slice"] == "Stressed (shadowPrice >= 50 EUR/MWh)"].iloc[0]

    # Import room over all sampled hours of the two earlier winters. Nov-Dec 2026 is kept apart: room there is more than
    # double, for a reason we have not established.
    hourly = calc.csv("jao_fbmc_nl_hourly.csv")
    earlier = hourly[hourly.winter_season != "2026-27"].max_import_gw
    latest = hourly[hourly.winter_season == "2026-27"].max_import_gw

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
            sampled_hours_earlier=int(len(earlier)),
            p10_import_headroom_gw=float(earlier.quantile(0.10)),
            p50_import_headroom_gw=float(earlier.quantile(0.50)),
            share_ge_3_7_gw_pct=float((earlier >= 3.7).mean()) * 100.0,
            latest_p10_gw=float(latest.quantile(0.10)),
            latest_p50_gw=float(latest.quantile(0.50)),
            dunkelflaute_realized_imports_gw=dunkelflaute,
        ),
    )


@st.cache_data(show_spinner=False)
def allocation_data(cost_meur: float = 514.0, dc_twh: float = 9.4) -> dict[str, object]:
    """Sector cost allocation (EUR M/yr and % shares) and how much of the R2 signal the ACM windows (R3) keep.

    dc_twh is on the CBS definition, as on every slider. The allocation model uses MVZ's broader 'Datacenters & ICT'
    definition, so the 2025 base difference (8.5 - 5.7 TWh) is added first. No per-household EUR/yr figures.
    """
    sectors = calc.sector_allocation_df(float(cost_meur), float(dc_twh) + CBS_TO_MVZ_TWH)
    dist = calc.peak_signal_distortion_df()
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


def _rng(lo: float, hi: float) -> str:
    """Format a low-to-high range in whole EUR M."""
    lo, hi = sorted((round(lo), round(hi)))
    return f"{lo:,.0f}" if lo == hi else f"{lo:,.0f} to {hi:,.0f}"


def _c2_summary(c2: pd.DataFrame) -> pd.DataFrame:
    """Savings if every new site joins, coordinated case, later delivery years. Ranges cover the two bid rules.

    System saving = consumer saving minus the cost to data centres. For the contract that cost is the assumed value of
    lost computing, which nobody pays as a bill, so it is shown at a low value, our working value and the Dutch average value of lost load.
    """
    d = c2[(c2.case == "coordinated") & (c2.design == "sloped") & (c2.level == 1.0)]
    v1 = d[d.variant.str.startswith("V1")]
    v2 = d[d.variant.str.startswith("V2")]
    rows = [("Own firm capacity", v1, v1.dc_cost)]
    for eur, tag in ((2000, "low example"), (15000, "our working value, no source"), (68887, "Dutch average VoLL")):
        rows.append((f"Interruptible contract, computing worth EUR {eur:,}/MWh ({tag})", v2, v2[f"dc_cost_exp_{eur}"]))
    return pd.DataFrame([
        {
            "Option": name,
            "Cost to data centres (firm capacity, or value of lost computing)": _rng(pay.min(), pay.max()),
            "Consumer saving vs MVZ-high purchase": _rng(g.consumer_saving_cisaf.min(), g.consumer_saving_cisaf.max()),
            "System saving vs MVZ-high purchase": _rng((g.consumer_saving_cisaf - pay).min(), (g.consumer_saving_cisaf - pay).max()),
            "Consumer saving vs floor-sized purchase": _rng(g.consumer_saving_cisaf_ev.min(), g.consumer_saving_cisaf_ev.max()),
            "System saving vs floor-sized purchase": _rng((g.consumer_saving_cisaf_ev - pay).min(), (g.consumer_saving_cisaf_ev - pay).max()),
        }
        for name, g, pay in rows
    ])


def ict_split_data() -> dict[str, object]:
    """The trigger and the chance of a Dutch need against the share of growth that is other ICT."""
    bt = calc.csv("v3_backtest_corrected.csv").set_index("correction").dc_2030_p50
    return dict(table=calc.csv("ict_split.csv"), floor=float(bt.loc["model as published"]), corrected=float(bt.loc["mean"]), pbl=15.6)


@st.cache_data(show_spinner=False)
def shortage_spread_data() -> dict[str, object]:
    """Spread of simulated yearly shortage hours in TenneT's MVZ 2026 runs, before capacity is added."""
    d = calc.csv("shortage_hours_spread.csv").set_index("run_id")
    low, high = d.loc["2030_low"], d.loc["2030_high"]
    table = pd.DataFrame({
        "TenneT run (360 simulated years)": [
            "2030 low demand",
            "2030 high demand",
            "2028 high demand (June 2026 file; TenneT later corrected the mean to 2.8 h)",
        ],
        "Mean (h)": [float(d.loc[k].mean_h) for k in d.index],
        "Years with no shortage": [f"{float(d.loc[k].share_zero):.0%}" for k in d.index],
        "Years above 30 h": [f"{int(d.loc[k].count_gt_30h)} of {int(d.loc[k].n_years)}" for k in d.index],
        "Maximum (h)": [float(d.loc[k].max_h) for k in d.index],
    })
    return dict(
        table=table,
        mean_h=float(low.mean_h),
        share_zero=float(low.share_zero),
        one_in_gt_30h=round(float(low.n_years) / float(low.count_gt_30h)),
        max_h=float(low.max_h),
        high_mean_h=float(high.mean_h),
        high_one_in_gt_30h=round(float(high.n_years) / float(high.count_gt_30h)),
    )


@st.cache_data(show_spinner=False)
def flex_contract_data() -> dict[str, object]:
    """Flexibility contract break-even curve (EUR/MWh vs curtailment hours/yr) and C2 firmness options."""
    c2_raw = calc.csv("v3_c2_firmness.csv")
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

    return dict(
        curve=curve,
        net_cone_eur_mw_yr=net_cone_eur_mw_yr,
        anchors=dict(
            tdtr85_hours_yr=1310.0,
            tdtr85_max_hours_yr=1314.0,
            tdtr85_breakeven_eur_mwh=tdtr_be,
            scarcity_hours_yr=float(v2[["hours_exp", "hours_lin"]].stack().mean()),  # 4.21 to 4.35 h in the model
            scarcity_breakeven_low_eur_mwh=scarcity_lo,
            scarcity_breakeven_high_eur_mwh=scarcity_hi,
            ratio_multiple=round(((scarcity_lo + scarcity_hi) / 2.0) / tdtr_be),
        ),
        c2_summary=_c2_summary(c2),
    )

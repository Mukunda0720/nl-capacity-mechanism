"""Small derived numbers shared by several pages. All inputs are precomputed results."""
from __future__ import annotations

import numpy as np
import pandas as pd
import streamlit as st

import ui
from src import dashboard_model as dm
from src import procurement as pr
from src import volume as vol

CBS_2025 = 5.664   # TWh, CBS StatLine
MVZ_REF_2025 = 8.5  # TWh, MVZ 2026 reference year, Datacenters & ICT
H = 8760.0


@st.cache_data(show_spinner=False)
def needs(ict: float) -> dict[str, float]:
    """P50 new data-centre load (average MW) each MVZ path needs by 2030, beyond existing-contract growth.

    The results file holds the ICT share 0% case. MVZ growth scales by (1 - ICT share), existing growth does not.
    """
    run = ui.csv("dc_required_running_2030.csv")
    run = run[run.year == "2030"]
    get = lambda sc: float(run[(run.scenario == sc) & (run.metric == "avg_mw")].p50.iat[0])
    exist = get("existing-fleet growth since 2025")
    paths = ui.csv("dash_mvz_paths.csv")
    growth = {sc: (float(paths[(paths.scenario == sc) & (paths.year == 2030)].twh.iat[0]) - CBS_2025) * 1e6 / H
              for sc in ("high", "low")}
    return dict(high=growth["high"] * (1 - ict) - exist, low=growth["low"] * (1 - ict) - exist, existing=exist,
                headroom=get("model base: time-bound headroom sites"))


def x_row(year: str, ict: float) -> pd.Series:
    x = dm.threshold_x()
    return x[(x.year == year) & (x.ict_share == ict)].iloc[0]


def x_range(year: str = "2030") -> tuple[float, float]:
    """Threshold X, P50 at ICT share 25% and 0%."""
    return float(x_row(year, 0.25).x_p50), float(x_row(year, 0.0).x_p50)


@st.cache_data(show_spinner=False)
def need_curves(year: str, ict: float) -> pd.DataFrame:
    """P50 Dutch need (GW) in both cases against extra new data-centre load, over all 10,000 draws."""
    d = dm.draws()
    twh = (d.dc_twh if year == "DY2029-30" else d.dc_2030_twh).to_numpy()
    yk = 2030 if year == "2030" else year
    base = vol.gap_gw(twh, yk, ict)
    rows = []
    for extra in range(0, 1001, 25):
        g = base - extra / 1000
        rows.append(dict(extra_mw=extra, only_nl=float(np.median(vol.need_only_nl(g, yk))),
                         coordinated=float(np.median(vol.need_coordinated(g)))))
    return pd.DataFrame(rows)


def gap_p50(extra: int, ict: float) -> float:
    return float(np.median(dm.gaps(float(extra), float(ict))))


@st.cache_data(show_spinner=False)
def supply_points(design: str, cap: str, ict: float, pol: str, extra: int, case: str) -> dict:
    """Cleared volume and average price for the P50 draw's own need and for the policy volume."""
    m = dm.market(ui.DESIGN_KEYS[design], ui.CAP_KEYS[cap])
    need = float(np.median(pr.target_volume(dm.gaps(float(extra), float(ict)), case, m)))
    vp = dm.policy_volume(case, pol, m)
    q_own, c_own = pr.settle(np.array([need]), m)
    q_b, c_b = pr.settle(np.array([max(vp, need)]), m)
    s = pr.supply_curve(m)
    return dict(t_own=need, t_b=max(vp, need), q_own=float(q_own[0]), p_own=float(c_own[0] / q_own[0]), q_b=float(q_b[0]),
                p_b=float(c_b[0] / q_b[0]), curve=s[["gw", "bid", "cum_gw"]].copy(), net_cone=float(pr.net_cone(m)))


def state() -> dict:
    return {k: st.session_state[k] for k in ui.DEFAULTS}


def current() -> pd.Series:
    s = state()
    return ui.policy(s["case"], s["design"], s["cap"], s["ict"], s["policy"], s["extra"])


def dc_twh() -> float:
    return dm.dc_twh(float(st.session_state["extra"]))


def width_saving(case: str, cap: str) -> pd.DataFrame:
    w = ui.csv("dash_width_sweep.csv")
    return w[(w.case == case) & (w.cap == ui.CAP_KEYS[cap])]


def times_word(r: float) -> str:
    n = round(r)
    return {1: "about the same as", 2: "about twice", 3: "about three times", 4: "about four times",
            5: "about five times"}.get(n, f"about {n} times")


def pool_sweep() -> pd.DataFrame:
    """Contracted-pool sensitivity (results/dc_pool_sweep.csv, 10,000 draws per pool size)."""
    return ui.csv("dc_pool_sweep.csv")


def compliant_baseline(case: str = "coordinated", design: str = "sloped") -> tuple[float, float]:
    """CISAF-compliant baseline cost (90% of MVZ high at T-4, top-up to MVZ high at T-1), EUR M a year, at the
    default and the Belgian-calibrated bid rule."""
    d = ui.csv("v3_cisaf_policies.csv")
    d = d[(d.case == case) & (d.design == ("sloped" if design == "sloped" else "clear")) & d.t1_new
          & (d.policy == "MVZ high target, 90.0% at T-4, top-up to MVZ high")].set_index("bid_rule").total
    return float(d["default"]), float(d["Belgian-calibrated"])


def compliant_volume(case: str = "coordinated", design: str = "sloped") -> tuple[float, float]:
    """Mean GW bought by the compliant baseline (T-4 plus T-1, existing and new), default and Belgian-calibrated."""
    d = ui.csv("v3_cisaf_policies.csv")
    d = d[(d.case == case) & (d.design == ("sloped" if design == "sloped" else "clear")) & d.t1_new
          & (d.policy == "MVZ high target, 90.0% at T-4, top-up to MVZ high")].set_index("bid_rule")
    tot = d.t4_gw + d.t1_gw + d.t1_new_gw
    return float(tot["default"]), float(tot["Belgian-calibrated"])


def late2026_levers_df(
    case: str,
    ipc: float = 30.0,
    bids: str = "shaded",
    bid_rule: str = "default",
    mec_gw: float = 2.22,
    ro_strike: float = 500.0,
    ro_h_infra: float = 6.8,
) -> pd.DataFrame:
    """Standardized EUR M/yr comparison/tornado table across all late-2026 design levers."""
    rows: list[dict[str, object]] = []

    # 1. Y-1 bankability: 15-yr multi-year backstop vs 1-yr non-bankable
    dc_df = ui.csv("dd_costs.csv")
    dc_sub = dc_df[
        (dc_df.mothball == 0.3)
        & (dc_df.case == case)
        & np.isclose(dc_df.ipc, float(ipc))
        & (dc_df.bids == bids)
        & (dc_df.bid_rule == bid_rule)
    ]
    r_base = dc_sub[dc_sub.y1_regime == "1yr_non_bankable"].iloc[0]
    r_my = dc_sub[dc_sub.y1_regime == "multiyear_backstop"].iloc[0]
    bank_note = (
        f"Restores {float(r_my.new_gw_mvz_high):.2f} GW new build; eliminates "
        f"{float(r_base.unserved_gw_mvz_high):.2f} GW unserved "
        f"(-EUR {float(r_base.shortfall_value_mvz_high):,.0f} M shortfall)"
        if case == "only NL"
        else "No new build required in coordinated 2029-30 run"
    )
    rows.append(dict(
        lever_id="y1_multiyear_backstop",
        category="Bankability (2029-30 Y-1)",
        label="15-yr multi-year backstop (vs 1-yr Y-1)",
        auction_delta_meur=float(r_my.cost_mvz_high) - float(r_base.cost_mvz_high),
        social_delta_meur=float(r_my.total_social_cost_mvz_high) - float(r_base.total_social_cost_mvz_high),
        unserved_gw=float(r_my.unserved_gw_mvz_high),
        wedge_meur=0.0,
        note=bank_note,
    ))

    # 2. Nov 18 explicit Y-1 cross-border (never linearly interpolate across 1.5 -> 2.5 GW cliff)
    xb_mec = 2.5 if np.isclose(float(mec_gw), 2.22) else float(mec_gw)
    xb_df = ui.dd_cross_border(ipc=float(ipc), bid_rule=bid_rule, bids=bids)
    p_mask = xb_df.p_xb_keur.isna() if np.isclose(xb_mec, 0.0) else np.isclose(xb_df.p_xb_keur, 14.01)
    xb_sub = xb_df[np.isclose(xb_df.mec_gw, xb_mec) & p_mask]
    if case == "coordinated":
        xb_reg = "July_derogation" if np.isclose(xb_mec, 0.0) else "Nov18_explicit_Y1_XB"
        r_xb = xb_sub[xb_sub.xb_regime == xb_reg].iloc[0]
        xb_note = "Art. 26 target gross-up vs July derogation"
        if np.isclose(float(mec_gw), 2.22):
            xb_note += " (2.5 GW grid for Nov 18 2.22 GW)"
        rows.append(dict(
            lever_id="nov18_explicit_y1_xb",
            category="Cross-border Y-1 (Nov 18)",
            label=f"Nov 18 explicit Y-1 XB (MEC {float(mec_gw):g} GW)",
            auction_delta_meur=float(r_xb.delta_cost_vs_derogation),
            social_delta_meur=float(r_xb.delta_cost_vs_derogation),
            unserved_gw=float(r_xb.unserved_gw_mvz_high),
            wedge_meur=0.0,
            note=xb_note,
        ))
    else:
        r_xb = xb_sub[xb_sub.xb_regime == "OnlyNL_with_XB_relief"].iloc[0]
        r_xb0 = xb_df[(xb_df.xb_regime == "OnlyNL_with_XB_relief") & np.isclose(xb_df.mec_gw, 0.0)].iloc[0]
        xb_note = f"Unserved {float(r_xb.unserved_gw_mvz_high):.2f} GW vs {float(r_xb0.unserved_gw_mvz_high):.2f} GW at MEC=0"
        if np.isclose(float(mec_gw), 2.22):
            xb_note += " (2.5 GW grid for Nov 18 2.22 GW)"
        rows.append(dict(
            lever_id="only_nl_xb_relief",
            category="Cross-border Y-1 (Nov 18)",
            label=f"Only-NL Y-1 XB relief (MEC {float(mec_gw):g} GW)",
            auction_delta_meur=float(r_xb.cost_mvz_high) - float(r_xb0.cost_mvz_high),
            social_delta_meur=float(r_xb.delta_social_cost_vs_only_nl_no_xb),
            unserved_gw=float(r_xb.unserved_gw_mvz_high),
            wedge_meur=0.0,
            note=xb_note,
        ))

    # 3. CISAF fn. 6 Y-4 / Y-1 reservation (exact 2.22 GW row exists in v3_cisaf_xb.csv)
    cx_df = ui.v3_cisaf_xb(case=case, design="sloped", bid_rule=bid_rule)
    cx_p_mask = cx_df.p_xb_keur.isna() if np.isclose(float(mec_gw), 0.0) else np.isclose(cx_df.p_xb_keur, 14.01)
    r_cx = cx_df[(cx_df.sized == "MVZ high") & np.isclose(cx_df.mec_gw, float(mec_gw)) & cx_p_mask].iloc[0]
    cx_delta = -float(r_cx.saving_vs_compliant_base)
    rows.append(dict(
        lever_id="cisaf_fn6_y4_y1_xb",
        category="Later-year CISAF fn. 6",
        label=f"CISAF fn. 6 Y-4/Y-1 XB (MEC {float(mec_gw):g} GW)",
        auction_delta_meur=cx_delta,
        social_delta_meur=cx_delta,
        unserved_gw=0.0,
        wedge_meur=0.0,
        note=f"Y-4 cap {float(r_cx.t4_max_share):.1%} (reserves {1.0 - float(r_cx.t4_max_share):.1%} Y-1); later-year sloped",
    ))

    # 4 & 5. Endogenous RO payback & strict IPC cap wedge (precomputed at IPC = 30.0 only)
    pb_df = ui.dd_payback(case=case, sized="MVZ high", strike=float(ro_strike), h_infra=float(ro_h_infra))
    pb_df = pb_df[(pb_df.bids == bids) & (pb_df.bid_rule == bid_rule)]
    r_fix = pb_df[pb_df.ro_mode == "fixed_bids"].iloc[0]
    r_ex = pb_df[pb_df.ro_mode == "endogenous_ipc_exempt"].iloc[0]
    r_cap = pb_df[pb_df.ro_mode == "endogenous_ipc_capped"].iloc[0]
    rows.append(dict(
        lever_id="ro_endogenous_exempt",
        category="Reliability Option (IPC 30)",
        label=f"Endogenous RO, HLD exempt (K={float(ro_strike):.0f}, IPC 30)",
        auction_delta_meur=float(r_ex.gross) - float(r_fix.gross),
        social_delta_meur=float(r_ex.net_high) - float(r_fix.gross),
        unserved_gw=0.0,
        wedge_meur=0.0,
        note=f"IPC 30 only; net_high (EUR {float(r_ex.net_high):.0f} M) minus fixed gross (EUR {float(r_fix.gross):.0f} M); h_infra={float(ro_h_infra):.1f} h",
    ))
    rows.append(dict(
        lever_id="ro_ipc_wedge",
        category="Reliability Option (IPC 30)",
        label=f"Endogenous RO, strict IPC cap wedge (K={float(ro_strike):.0f}, IPC 30)",
        auction_delta_meur=float(r_cap.gross) - float(r_fix.gross),
        social_delta_meur=float(r_cap.ipc_wedge_meur),
        unserved_gw=0.0,
        wedge_meur=float(r_cap.ipc_wedge_meur),
        note=f"IPC 30 only; uncompensated regulatory squeeze on existing generators (EUR {float(r_cap.ipc_wedge_meur):.0f} M/yr)",
    ))

    # 6. Regulatory & curve sensitivities (uniformly value unserved changes at 4 h x VoLL = pr.SHORT_COST)
    reg_df = ui.dd_regulatory(case=case, ipc=float(ipc), bid_rule=bid_rule)
    reg_df = reg_df[reg_df.bids == bids]
    base_unserved = float(reg_df[reg_df.lever == "baseline"].unserved_gw_mvz_high.iat[0])
    for _, r in reg_df[reg_df.lever != "baseline"].iterrows():
        auc_d = float(r.delta_cost_vs_base)
        unserved = float(r.unserved_gw_mvz_high)
        soc_d = auc_d + (unserved - base_unserved) * pr.SHORT_COST
        du = unserved - base_unserved
        if du > 1e-6:
            reg_note = f"+{du:.2f} GW unserved valued at 4h x VoLL (+EUR {du * pr.SHORT_COST:,.0f} M)"
        elif du < -1e-6:
            reg_note = f"{-du:.2f} GW less unserved valued at 4h x VoLL (-EUR {-du * pr.SHORT_COST:,.0f} M)"
        else:
            reg_note = f"Unserved {unserved:.2f} GW (unchanged vs baseline)"
        rows.append(dict(
            lever_id=str(r.lever),
            category="Regulatory & curve",
            label=ui.REG_LEVER_LABELS.get(str(r.lever), str(r.lever)),
            auction_delta_meur=auc_d,
            social_delta_meur=soc_d,
            unserved_gw=unserved,
            wedge_meur=0.0,
            note=reg_note,
        ))

    cols = [
        "lever_id",
        "category",
        "label",
        "auction_delta_meur",
        "social_delta_meur",
        "unserved_gw",
        "wedge_meur",
        "note",
    ]
    return pd.DataFrame(rows, columns=cols)


def sector_allocation_df(cost_meur: float, dc_twh: float) -> pd.DataFrame:
    """Systemic cost allocation across sectors (share 0..1 and EUR M/yr) for R0-R3 and Planned (90/10)."""
    r0 = dm.shares("R0 per kWh", dc_twh)
    r3 = dm.shares("R3", dc_twh)
    r2 = dm.shares("R2 combined", dc_twh)
    r2_nl = dm.shares("R2 NL single node", dc_twh)
    planned = {g: 0.9 * r2[g] + 0.1 * r0[g] for g in dm.GROUPS}

    rule_map = [
        ("R0 per kWh", r0),
        ("R3", r3),
        ("R2 combined", r2),
        ("Planned (90% R2 + 10% R0)", planned),
        ("R2 NL single node", r2_nl),
    ]
    rows = []
    for rule_name, sh in rule_map:
        for sector in dm.GROUPS:
            share = float(sh[sector])
            rows.append(dict(
                rule=rule_name,
                sector=sector,
                share=share,
                cost_meur=share * float(cost_meur),
            ))
    return pd.DataFrame(rows, columns=["rule", "sector", "share", "cost_meur"])


def peak_signal_distortion_df() -> pd.DataFrame:
    """Dimensionless peak scarcity price signal retained (%) and blunted (%) under ACM windows (R3) vs R2 combined."""
    df = ui.csv("v3_r1_nl_levers.csv").set_index("rule")
    r2 = df.loc["R2 combined"]
    r3 = df.loc["R3"]
    specs = [
        ("Smart EV charging (evening-avoiding)", "smart_ev"),
        ("Flexible heat pump (daytime-shifted)", "flexible_hp"),
        ("Storage dispatch (battery)", "battery"),
    ]
    rows = []
    for label, col in specs:
        retained = float(r3[col]) / float(r2[col]) * 100.0
        rows.append(dict(
            flexibility=label,
            signal_retained_pct=retained,
            signal_blunted_pct=100.0 - retained,
        ))
    return pd.DataFrame(rows, columns=["flexibility", "signal_retained_pct", "signal_blunted_pct"])


def corrected_x(year: str, ict: float) -> float:
    """Threshold X (MW) for the back-test-corrected median draw. Negative: the need has already returned."""
    bt = ui.csv("v3_backtest_corrected.csv").set_index("correction")
    scale = float(bt.loc["mean", "scale"])
    d = dm.draws()
    x = d.dc_2030_twh.to_numpy() if year == "2030" else d.dc_twh.to_numpy()
    yr = 2030 if year == "2030" else "DY2029-30"
    gap = float(np.median(vol.gap_gw(x * scale, yr, ict)))
    return (gap - vol.COORD_NL_GW) * 1000


def corrected_need_share(year: str, ict: float) -> float:
    """Share of back-test-corrected draws in which the coordinated need returns."""
    bt = ui.csv("v3_backtest_corrected.csv").set_index("correction")
    tag = f"{'2030' if year == '2030' else 'DY2029-30'}_ict{int(ict * 100)}"
    return float(bt.loc["mean", f"share_need_{tag}"])

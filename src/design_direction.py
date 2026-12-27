"""Delivery year 2029-30 under the published design direction (TenneT, EZK and ACM, High-level design, July 2026).

Design direction (TenneT, 2026, 'High-level design capacity market', published 6 July 2026 on tennet.eu, still in the
design phase):
  auction       pay-as-bid, an intermediate price cap (IPC) for existing assets, a global price cap for all, and an
                exemption above the IPC for units that prove higher missing money (a deliberate deviation from CISAF)
  timing        the first three delivery years buy 100% of the need at Y-1. Later years: Y-4 for 75-90%, then Y-1
  allocation    cost on consumption in predefined scarcest or most expensive SDAC hours (CISAF: at least 90% of
                cost on the highest-priced 1-5% of hours). Time-of-use tariffs for small connections
  payback       a payback obligation (reliability option) for generation, capped at the annual capacity payment,
                batteries exempt. A bidding obligation for demand response is considered instead
  cross-border  July 2026 derogation from direct cross-border participation vs TenneT 18 Nov 2026 Sounding Board
                shift toward explicit Y-1 cross-border entry up to MEC and Art. 26 gross-up

Model (vertical demand at the volume TenneT buys, one Y-1 auction, delivery year 2029-30):
  supply        src.procurement.supply_curve with symmetric mothballing (MOTHBALL = 0.30 primary, 0.0 sensitivity)
                on retiring gas kept, plus optional Art. 22 CO2 and SDE++ exclusions and explicit cross-border entry.
                Primary 1-year non-bankable regime sets y1_new_cap_gw = 0.0 (any unmet demand faces SHORT_COST and
                clears at the global price cap p_cap = net_cone * cap_factor); multiyear_backstop sensitivity allows
                unlimited short-lead build at net_cone.
  IPC           WORKING 30 kEUR/MW a year, swept at 25. No Dutch value is published. In the Belgian Y-4 auction for
                2029-30 the selected bids under the IPC averaged 25.4 kEUR/MW a year (Elia, 2025), so the Belgian
                cap lay above that
  exemption     cost_based (July 2026 HLD): an existing unit whose cost-based bid is above the IPC proves that missing
                money and bids its cost. closing_only: only Retiring gas kept is exempt. none: all capped at IPC.
  global cap    1.25 to 1.5 x net CONE (binds at 1.5 x net CONE = 90.3 kEUR/MW/yr whenever Y-1 capacity falls short)
  bids          'cost'    every unit bids its cost-based bid
                'shaded'  every accepted unit raises its bid towards the expected marginal bid of the auction, capped
                          by the IPC (exempt units by their own cost)
                'clear'   pay-as-cleared on the same volumes, IPC and exemption
  sizing        'MVZ high' buys the MVZ high volume. 'evidence' buys each draw's own need (the volume the evidence
                supports at Y-1, as for the T-1 top-up in src.cisaf_v3)

Run: python -m src.design_direction   (after src.procurement, src.allocation)
"""
from __future__ import annotations

from dataclasses import replace

import numpy as np
import pandas as pd

from src import allocation as al
from src import checkpoint2_v3 as c2
from src import procurement as pr
from src import t1_ownership as own

RESULTS = pr.RESULTS
IPC_BASE = 30.0                      # WORKING, see module docstring
IPC_SWEEP = (25.0, 30.0)
CAP_FACTORS = (1.25, 1.5)            # SOURCED range (Guidehouse/Frontier 2026), as pr.Market.cap_factor
PLANNED_TOP_SHARE = 0.9              # SOURCED floor: at least 90% of cost on the scarcest hours (CISAF, design direction)
HMMCP = 4000.0                       # SOURCED: SDAC harmonised maximum clearing price, EUR/MWh, ENTSO-E 13 Sep 2022
HMMCP_SENS = (4000.0, 6500.0)        # SOURCED: 4,000 base (ENTSO-E 13 Sep 2022) and 6,500 sensitivity (MVZ 2026 p. 85)
STRIKES = (300.0, 500.0, 1000.0)     # WORKING: strike price, EUR/MWh. No Dutch value published
STRIKE_BASE = 500.0
SHORT_HOURS = pr.LOLE_STD            # hours at the price cap a year, at the standard (lower bound on hours above strike)
RO_INFRA_HOURS = 6.8                 # WORKING: 10.8 - 4.0 inframarginal scarcity hours below cap
RO_INFRA_PRICE = 1500.0              # WORKING: EUR/MWh average reference price in inframarginal scarcity hours
EXEMPT_BLOCKS = ("Batteries", "DSR") # no payback: batteries exempt, demand response under a bidding obligation
OWNERSHIP = (("all plants", True), ("uncertain Engie plants removed", "no Engie"), ("confirmed only", False))
MEC_GRID = (0.0, 1.5, 2.5, 3.7)      # SOURCED: 3.7 GW = MVZ 2030 High Demand shortage-hour net import; 1.5-2.5 statistical NTC
P_XB = (14.01, 25.39)                # SOURCED: Elia BE_Y1_2026 (14.01) to BE_Y4_2029_IPC (25.39) kEUR/MW/yr


def supply_stack(
    m: pr.Market,
    ipc: float | None,
    exemption: str = "cost_based",
    mothball: float = pr.MOTHBALL,
    co2_ret_keep: float = 1.0,
    co2_exist_cut_gw: float = 0.0,
    sde_excluded: bool = False,
) -> pd.DataFrame:
    """Canonical supply stack with configurable IPC exemption, symmetric mothballing, Art. 22 CO2 cuts, and SDE++."""
    s = pr.supply_curve(replace(m, ipc=None)).copy()
    if co2_exist_cut_gw > 0.0:
        rem = float(co2_exist_cut_gw)
        for k in range(47, 0, -1):
            if rem <= 0.0:
                break
            mask = s["block"] == f"Gas unit {k}"
            if mask.any():
                idx = s.index[mask][0]
                avail = float(s.at[idx, "gw"])
                cut = min(avail, rem)
                s.at[idx, "gw"] = avail - cut
                rem -= cut
    ret_mask = s["block"] == "Retiring gas kept"
    if ret_mask.any():
        s.loc[ret_mask, "gw"] = s.loc[ret_mask, "gw"] * (1.0 - mothball) * co2_ret_keep
    if exemption == "cost_based":
        exempt = (s["bid"] > ipc).to_numpy(bool) if ipc is not None else np.zeros(len(s), dtype=bool)
    elif exemption == "closing_only":
        exempt = (s["block"] == "Retiring gas kept").to_numpy(bool)
    elif exemption == "none":
        exempt = np.zeros(len(s), dtype=bool)
    else:
        raise ValueError(f"Unknown exemption mode: {exemption!r}")
    s["exempt"] = exempt
    s["cap"] = s["bid"].to_numpy(float) if ipc is None else np.where(s["exempt"], s["bid"], float(ipc))
    s["generation"] = ~s["block"].isin(EXEMPT_BLOCKS)
    s["gas"] = s["block"].str.startswith("Gas") | (s["block"] == "Retiring gas kept")
    s["crm_paid"] = ~(sde_excluded & (s["block"] == "Waste and other RES"))
    cols = ["block", "gw", "bid", "exempt", "cap", "generation", "gas", "crm_paid"]
    return s[cols].reset_index(drop=True)


def stack(m: pr.Market, ipc: float | None) -> pd.DataFrame:
    """Supply stack with the July 2026 HLD cost-based IPC exemption (`s.bid > ipc`) and symmetric mothballing."""
    return supply_stack(m, ipc, exemption="cost_based", mothball=pr.MOTHBALL)


def auction(
    v: np.ndarray,
    m: pr.Market,
    ipc: float | None,
    bids: str,
    *,
    mothball: float = pr.MOTHBALL,
    y1_new_cap_gw: float = 0.0,
    xb_gw: float = 0.0,
    xb_bid: float = 14.0,
    exemption: str = "cost_based",
    sde_excluded: bool = False,
    co2_ret_keep: float = 1.0,
    co2_exist_cut_gw: float = 0.0,
    ro_exp: float = 0.0,
    ro_mode: str = "fixed_bids",
) -> dict[str, np.ndarray]:
    """Cost (EUR M) for volumes v (GW derated), with accepted MW, unserved MW, shortfall value, and block bids."""
    s = supply_stack(
        m,
        ipc,
        exemption=exemption,
        mothball=mothball,
        co2_ret_keep=co2_ret_keep,
        co2_exist_cut_gw=co2_exist_cut_gw,
        sde_excluded=sde_excluded,
    )
    if xb_gw > 0.0:
        xb_ex = bool(xb_bid > ipc) if (exemption == "cost_based" and ipc is not None) else False
        xb_cap = float(xb_bid) if (xb_ex or ipc is None) else float(ipc)
        xb_row = pd.DataFrame([dict(
            block="Cross-border",
            gw=float(xb_gw),
            bid=float(xb_bid),
            exempt=xb_ex,
            cap=xb_cap,
            generation=False,
            gas=False,
            crm_paid=True,
        )])
        s = pd.concat([s, xb_row], ignore_index=True)
        s = s.sort_values("bid", kind="stable").reset_index(drop=True)

    nc = pr.net_cone(m)
    p_cap = nc * m.cap_factor
    assert nc <= min(CAP_FACTORS) * nc + 1e-9

    gen = s["generation"].to_numpy(bool)
    cost_base = s["bid"].to_numpy(float)
    cap_base = s["cap"].to_numpy(float)

    if ro_mode == "fixed_bids":
        cost_ro = cost_base
        eff_cost = np.minimum(cost_base, cap_base)
        cap_eff = cap_base
        wedge_per_mw = np.zeros_like(cost_base)
    elif ro_mode == "endogenous_ipc_exempt":
        cost_ro = np.where(gen, np.minimum(cost_base + ro_exp, nc), cost_base)
        cap_eff = np.where(gen, np.maximum(cap_base, cost_ro), cap_base)
        eff_cost = cost_ro
        wedge_per_mw = np.where(gen, np.maximum(cost_base + ro_exp - cap_eff, 0.0), 0.0)
    elif ro_mode == "endogenous_ipc_capped":
        cost_ro = np.where(gen, np.minimum(cost_base + ro_exp, nc), cost_base)
        cap_eff = cap_base
        eff_cost = np.minimum(cost_ro, cap_eff)
        wedge_per_mw = np.where(gen, np.maximum(cost_base + ro_exp - cap_eff, 0.0), 0.0)
    else:
        raise ValueError(f"Unknown ro_mode: {ro_mode!r}")

    if (ro_mode != "fixed_bids" and ro_exp > 0.0) or not np.allclose(eff_cost, cost_base):
        sort_col = "_eff_cost" if ro_mode == "fixed_bids" else "_cost_ro"
        s = s.assign(_cost_ro=cost_ro, _eff_cost=eff_cost, _cap_eff=cap_eff, _wedge=wedge_per_mw)
        s = s.sort_values(sort_col, kind="stable").reset_index(drop=True)
        eff_cost = s["_eff_cost"].to_numpy(float)
        cap_eff = s["_cap_eff"].to_numpy(float)
        wedge_per_mw = s["_wedge"].to_numpy(float)
        s = s.drop(columns=["_cost_ro", "_eff_cost", "_cap_eff", "_wedge"])

    v = np.atleast_1d(np.asarray(v, float))
    gw = s["gw"].to_numpy(float)
    lo = np.r_[0.0, np.cumsum(gw)[:-1]]
    taken = np.clip(v[:, None] - lo[None, :], 0.0, gw[None, :])          # (draws, blocks)
    new = np.clip(v - gw.sum(), 0.0, y1_new_cap_gw)
    unserved = np.maximum(v - gw.sum() - y1_new_cap_gw, 0.0)
    acc = taken > 1e-12
    last = np.where(acc.any(1), acc.shape[1] - 1 - np.argmax(acc[:, ::-1], axis=1), 0)
    p_star = np.where(unserved > 0.0, p_cap, np.where(new > 0.0, nc, eff_cost[last]))

    if bids == "cost":
        bid = np.broadcast_to(eff_cost, taken.shape).copy()
    elif bids == "clear":
        bid = np.broadcast_to(p_star[:, None], taken.shape).copy()
    elif bids == "shaded":
        bid = np.minimum(np.maximum(eff_cost[None, :], p_star[:, None]), cap_eff[None, :])
    else:
        raise ValueError(f"Unknown bids mode: {bids!r}")

    crm_paid = s["crm_paid"].to_numpy(bool)
    paid_bid = np.where(crm_paid[None, :], bid, 0.0)
    auction_cost = (taken * paid_bid).sum(1) + new * nc
    shortfall_value = unserved * pr.SHORT_COST
    total_social_cost = auction_cost + shortfall_value
    ipc_wedge = (taken * wedge_per_mw[None, :]).sum(1)
    return dict(
        v=v,
        total=auction_cost,
        auction_cost=auction_cost,
        shortfall_value=shortfall_value,
        total_social_cost=total_social_cost,
        unserved=unserved,
        taken=taken,
        bid=paid_bid,
        raw_bid=bid,
        new=new,
        p_star=p_star,
        stack=s,
        cost_eff=eff_cost,
        cap_eff=cap_eff,
        ipc_wedge=ipc_wedge,
    )


def split(v_h: float, v: np.ndarray, m: pr.Market, ipc: float | None, bids: str, **kw) -> dict:
    """Over-forecast cost of buying MVZ high instead of each draw's need, in three parts (as src.procurement)."""
    h, i = auction(np.array([v_h]), m, ipc, bids, **kw), auction(v, m, ipc, bids, **kw)
    a_h, a_i = h["total"][0] / v_h, i["total"] / v
    a = (v_h - v) * a_i
    b = (v_h - v) * (a_h - a_i)
    c = v * (a_h - a_i)
    ab = float((a + b).mean())
    return dict(
        cost_mvz_high=float(h["total"][0]),
        cost_evidence=float(i["total"].mean()),
        over_cost=float((h["total"][0] - i["total"]).mean()),
        part_a=float(a.mean()),
        part_b=float(b.mean()),
        part_c=float(c.mean()),
        c_per_ab=float(c.mean()) / ab if abs(ab) > 1e-9 else np.nan,
        avg_price_mvz_high=float(a_h),
        p_star_mvz_high=float(h["p_star"][0]),
        new_gw_mvz_high=float(h["new"][0]),
        new_gw_evidence=float(i["new"].mean()),
        unserved_gw_mvz_high=float(h["unserved"][0]),
        unserved_gw_evidence=float(i["unserved"].mean()),
        shortfall_value_mvz_high=float(h["shortfall_value"][0]),
        total_social_cost_mvz_high=float(h["total_social_cost"][0]),
    )


def costs(gaps: np.ndarray) -> pd.DataFrame:
    rows = []
    for y1_regime, y1_cap in (("1yr_non_bankable", 0.0), ("multiyear_backstop", np.inf)):
        for mb in (pr.MOTHBALL, 0.0):
            for rule, r in c2.BID_RULES.items():
                m = pr.Market(r_exist=r)
                for case in pr.CASES:
                    v = pr.target_volume(gaps, case, m)
                    v_h = float(pr.target_volume(np.zeros(1), case, m)[0])
                    for ipc in IPC_SWEEP:
                        for bids in ("cost", "shaded", "clear"):
                            rows.append(dict(
                                y1_regime=y1_regime,
                                mothball=mb,
                                bid_rule=rule,
                                case=case,
                                ipc=ipc,
                                bids=bids,
                                v_h=v_h,
                                **split(v_h, v, m, ipc, bids, mothball=mb, y1_new_cap_gw=y1_cap),
                            ))
    return pd.DataFrame(rows)


PRICING = {"cost": "a. pay-as-bid, cost-based bids", "shaded": "b. pay-as-bid, shaded bids",
           "clear": "c. pay-as-cleared"}


def pricing(c: pd.DataFrame) -> pd.DataFrame:
    """Like-for-like pricing comparison for 2029-30 under the design direction (100% at Y-1, same volumes, same IPC
    and exemption, vertical demand). The stake in the pricing decision is pay-as-cleared less each pay-as-bid case."""
    rows = []
    for (y1_regime, mb, rule, case, ipc), g in c.groupby(
        ["y1_regime", "mothball", "bid_rule", "case", "ipc"], sort=False
    ):
        g = g.set_index("bids")
        cl = g.loc["clear"]
        for bids, lab in PRICING.items():
            r = g.loc[bids]
            rows.append(dict(
                y1_regime=y1_regime,
                mothball=mb,
                bid_rule=rule,
                case=case,
                ipc=ipc,
                design=lab,
                bids=bids,
                cost_mvz_high=r.cost_mvz_high,
                cost_evidence=r.cost_evidence,
                over_cost=r.over_cost,
                c_per_ab=r.c_per_ab,
                eur_hh_mvz_high=r.eur_hh_mvz_high,
                stake_mvz_high=cl.cost_mvz_high - r.cost_mvz_high,
                stake_evidence=cl.cost_evidence - r.cost_evidence,
                stake_over=cl.over_cost - r.over_cost,
                stake_eur_hh=cl.eur_hh_mvz_high - r.eur_hh_mvz_high,
                unserved_gw_mvz_high=r.unserved_gw_mvz_high,
                total_social_cost_mvz_high=r.total_social_cost_mvz_high,
            ))
    return pd.DataFrame(rows)


def market_power(gaps: np.ndarray) -> pd.DataFrame:
    """Pivotal test on the whole Y-1 volume at symmetric mothballing (0.3 primary, 0.0 sensitivity)."""
    rows = []
    for mb in (pr.MOTHBALL, 0.0):
        for rule, r in c2.BID_RULES.items():
            m = pr.Market(r_exist=r)
            for case in pr.CASES:
                v_all = pr.target_volume(gaps, case, m)
                v_h = float(pr.target_volume(np.zeros(1), case, m)[0])
                for sized, v in (("MVZ high", np.full_like(v_all, v_h)), ("evidence", v_all)):
                    for lab, inc in OWNERSHIP:
                        sh = own.owner_shares(inc)
                        top_share = float(sh.iloc[0])
                        for ipc in IPC_SWEEP:
                            for bids in ("cost", "shaded"):
                                a = auction(v, m, ipc, bids, mothball=mb, y1_new_cap_gw=0.0)
                                s = a["stack"]
                                exist = float(s.gw.sum())
                                top_gw = top_share * float(s[s.gas].gw.sum())
                                rsi = (exist - top_gw) / v
                                piv = rsi < 1.0
                                gas = s.gas.to_numpy()
                                up = (a["taken"][:, gas] * top_share * (s.cap.to_numpy()[gas] - a["bid"][:, gas])).sum(1)
                                up_nc = (a["taken"][:, gas] * top_share * (pr.net_cone(m) - a["bid"][:, gas])).sum(1)
                                rows.append(dict(
                                    mothball=mb,
                                    bid_rule=rule,
                                    case=case,
                                    sized=sized,
                                    ownership=lab,
                                    top_owner=sh.index[0],
                                    top_share=top_share,
                                    ipc=ipc,
                                    bids=bids,
                                    pivotal_share=float(piv.mean()),
                                    rsi_median=float(np.median(rsi)),
                                    cost=float(a["total"].mean()),
                                    uplift_pivotal_ipc=float((up * piv).mean()),
                                    uplift_pivotal_no_ipc=float((up_nc * piv).mean()),
                                ))
    return pd.DataFrame(rows)


def cross_border(gaps: np.ndarray | None = None) -> pd.DataFrame:
    """DY 2029-30 cross-border participation regimes (July derogation vs Nov 18 explicit Y-1 XB vs Only NL relief)."""
    sh = own.owner_shares(True)
    top_share = float(sh.iloc[0])
    rows = []
    for rule, r in c2.BID_RULES.items():
        m = pr.Market(r_exist=r)
        v_coord = float(pr.target_volume(np.zeros(1), "coordinated", m)[0])
        v_nl = float(pr.target_volume(np.zeros(1), "only NL", m)[0])
        specs = [("July_derogation", 0.0, np.nan, v_coord)]
        specs += [("Nov18_explicit_Y1_XB", mec, p_xb, v_coord + mec) for mec in MEC_GRID if mec > 0.0 for p_xb in P_XB]
        specs += [("OnlyNL_with_XB_relief", 0.0, np.nan, v_nl)]
        specs += [("OnlyNL_with_XB_relief", mec, p_xb, v_nl) for mec in MEC_GRID if mec > 0.0 for p_xb in P_XB]
        for ipc in IPC_SWEEP:
            for bids in ("cost", "shaded", "clear"):
                for regime, mec_gw, p_xb, v_auc in specs:
                    xb_bid = 0.0 if pd.isna(p_xb) else float(p_xb)
                    a = auction(
                        np.array([v_auc]),
                        m,
                        ipc,
                        bids,
                        mothball=pr.MOTHBALL,
                        y1_new_cap_gw=0.0,
                        xb_gw=mec_gw,
                        xb_bid=xb_bid,
                    )
                    s = a["stack"]
                    xb_mask = (s["block"] == "Cross-border").to_numpy(bool)
                    xb_cleared = float(a["taken"][0, xb_mask].sum()) if xb_mask.any() else 0.0
                    exist_after_mb = float(s.loc[~xb_mask, "gw"].sum())
                    top_dom_gas_gw = top_share * float(s.loc[s["gas"], "gw"].sum())
                    top_owner_gw = max(top_dom_gas_gw, 0.20 * mec_gw)
                    rsi = (exist_after_mb + mec_gw - top_owner_gw) / v_auc
                    rows.append(dict(
                        xb_regime=regime,
                        mec_gw=float(mec_gw),
                        p_xb_keur=p_xb,
                        bid_rule=rule,
                        ipc=ipc,
                        bids=bids,
                        v_auction_gw=v_auc,
                        xb_cleared_gw=xb_cleared,
                        cost_mvz_high=float(a["total"][0]),
                        unserved_gw_mvz_high=float(a["unserved"][0]),
                        total_social_cost_mvz_high=float(a["total_social_cost"][0]),
                        pivotal_share=float(rsi < 1.0),
                        rsi_median=float(rsi),
                    ))
    df = pd.DataFrame(rows)
    keys = ["bid_rule", "ipc", "bids"]
    derog = df[df.xb_regime == "July_derogation"].set_index(keys).cost_mvz_high
    nl0 = df[(df.xb_regime == "OnlyNL_with_XB_relief") & (df.mec_gw == 0.0)].set_index(keys).total_social_cost_mvz_high
    df["delta_cost_vs_derogation"] = df["cost_mvz_high"] - df.join(derog, on=keys, rsuffix="_d").cost_mvz_high_d
    df["delta_social_cost_vs_only_nl_no_xb"] = (
        df["total_social_cost_mvz_high"] - df.join(nl0, on=keys, rsuffix="_n").total_social_cost_mvz_high_n
    )
    return df


def payback(gaps: np.ndarray) -> pd.DataFrame:
    """Payback obligation (Reliability Option) under fixed bids vs endogenous pass-through and IPC cap wedges."""
    rows = []
    for hmmcp in HMMCP_SENS:
        for ro_mode in ("fixed_bids", "endogenous_ipc_exempt", "endogenous_ipc_capped"):
            for h_infra in (0.0, RO_INFRA_HOURS):
                for rule, r in c2.BID_RULES.items():
                    m = pr.Market(r_exist=r)
                    for case in pr.CASES:
                        v_all = pr.target_volume(gaps, case, m)
                        v_h = float(pr.target_volume(np.zeros(1), case, m)[0])
                        for sized, v in (("MVZ high", np.array([v_h])), ("evidence", v_all)):
                            for bids in ("cost", "shaded", "clear"):
                                for strike in STRIKES:
                                    per_mw = (SHORT_HOURS * (hmmcp - strike) + h_infra * max(RO_INFRA_PRICE - strike, 0.0)) / 1e3
                                    ro_exp = 0.0 if ro_mode == "fixed_bids" else per_mw
                                    a = auction(
                                        v,
                                        m,
                                        IPC_BASE,
                                        bids,
                                        mothball=pr.MOTHBALL,
                                        y1_new_cap_gw=0.0,
                                        ro_exp=ro_exp,
                                        ro_mode=ro_mode,
                                    )
                                    g = a["stack"].generation.to_numpy()
                                    pay_gen = a["taken"][:, g] * a["bid"][:, g]
                                    low = (a["taken"][:, g] * np.minimum(per_mw, a["bid"][:, g])).sum(1)
                                    rows.append(dict(
                                        hmmcp=hmmcp,
                                        ro_mode=ro_mode,
                                        h_infra=h_infra,
                                        bid_rule=rule,
                                        case=case,
                                        sized=sized,
                                        bids=bids,
                                        strike=strike,
                                        gross=float(a["total"].mean()),
                                        generation_payment=float(pay_gen.sum(1).mean()),
                                        payback_low=float(low.mean()),
                                        payback_high=float(pay_gen.sum(1).mean()),
                                        net_high=float((a["total"] - low).mean()),
                                        net_low=float((a["total"] - pay_gen.sum(1)).mean()),
                                        payback_per_mw_kEUR=per_mw,
                                        ipc_wedge_meur=float(a["ipc_wedge"].mean()),
                                    ))
    return pd.DataFrame(rows)


def regulatory_sensitivities(gaps: np.ndarray) -> pd.DataFrame:
    """Operational and regulatory sensitivities: SDE++, Art. 22 CO2 limits, gas viability, DSR split, VoLL-sloped."""
    sh = own.owner_shares(True)
    top_share = float(sh.iloc[0])
    levers = [
        ("baseline", dict(), dict()),
        ("sde_excluded", dict(), dict(sde_excluded=True)),
        ("art22_half_retiring", dict(), dict(co2_ret_keep=0.5)),
        ("art22_no_retiring", dict(), dict(co2_ret_keep=0.0)),
        ("art22_plus_1.2gw_ocgt", dict(), dict(co2_ret_keep=0.0, co2_exist_cut_gw=1.2)),
        ("gas_viable_no_exit", dict(r_ret=0.50, ret_available=1.0), dict()),
        ("gas_irreversible_exit", dict(r_ret=0.25, ret_available=0.0), dict()),
        ("mvz_p80_1.3gw_closing_gas", dict(ret_available=pr.GAS_RETIRING_MVZ_P80_GW / pr.GAS_RETIRING_GW), dict()),
        ("dsr_eraa_split_0.85", dict(derate_source="mvz_dsr_split"), dict()),
        ("voll_sloped_68.9", dict(pricing="voll_sloped", voll=pr.VOLL), dict()),
        ("voll_sloped_30.0", dict(pricing="voll_sloped", voll=30_000.0), dict()),
    ]
    rows = []
    for lever, m_kw, a_kw in levers:
        for rule, r in c2.BID_RULES.items():
            m = pr.Market(r_exist=r, **m_kw)
            base_m = pr.Market(r_exist=r)
            for case in pr.CASES:
                # Target volume always anchored to base MVZ derating
                v = pr.target_volume(gaps, case, base_m)
                v_h = float(pr.target_volume(np.zeros(1), case, base_m)[0])
                for ipc in IPC_SWEEP:
                    for bids in ("cost", "shaded", "clear"):
                        if lever.startswith("voll_sloped"):
                            m_settle = replace(m, ipc=ipc)
                            qh_raw, _ = pr.settle(np.array([v_h]), m_settle)
                            qi_raw, _ = pr.settle(v, m_settle)
                            a_h = auction(qh_raw, m, ipc, bids, mothball=pr.MOTHBALL, y1_new_cap_gw=0.0)
                            a_i = auction(qi_raw, m, ipc, bids, mothball=pr.MOTHBALL, y1_new_cap_gw=0.0)
                            unserved_h = float(np.maximum(v_h - a_h["taken"][0].sum(), 0.0))
                        else:
                            a_h = auction(np.array([v_h]), m, ipc, bids, mothball=pr.MOTHBALL, y1_new_cap_gw=0.0, **a_kw)
                            a_i = auction(v, m, ipc, bids, mothball=pr.MOTHBALL, y1_new_cap_gw=0.0, **a_kw)
                            unserved_h = float(a_h["unserved"][0])
                        s = a_h["stack"]
                        exist = float(s["gw"].sum())
                        top_gw = top_share * float(s.loc[s["gas"], "gw"].sum())
                        rsi_med = float((exist - top_gw) / v_h)
                        cost_h = float(a_h["total"][0])
                        cost_i = float(a_i["total"].mean())
                        rows.append(dict(
                            lever=lever,
                            case=case,
                            bid_rule=rule,
                            bids=bids,
                            ipc=ipc,
                            cost_mvz_high=cost_h,
                            cost_evidence=cost_i,
                            over_cost=cost_h - cost_i,
                            new_gw_mvz_high=float(a_h["new"][0]),
                            unserved_gw_mvz_high=unserved_h,
                            rsi_median=rsi_med,
                        ))
    df = pd.DataFrame(rows)
    keys = ["case", "bid_rule", "bids", "ipc"]
    base = df[df.lever == "baseline"].set_index(keys).cost_mvz_high
    df["delta_cost_vs_base"] = df["cost_mvz_high"] - df.join(base, on=keys, rsuffix="_b").cost_mvz_high_b
    cols = [
        "lever", "case", "bid_rule", "bids", "ipc",
        "cost_mvz_high", "cost_evidence", "over_cost",
        "new_gw_mvz_high", "unserved_gw_mvz_high", "delta_cost_vs_base", "rsi_median",
    ]
    return df[cols]


def planned_shares() -> pd.DataFrame:
    """Household share under the planned rule and its sensitivities (P50 draw). Planned: 90% of cost on R2 combined
    (LOLP weight on the combined residual load, the closest proxy for the scarcest hours without a price series for
    2029-30), 10% per kWh."""
    sh = pd.read_csv(RESULTS / "allocation_group_shares.csv")
    sh = sh[sh.dc == "P50 draw"].set_index("rule").households
    f = PLANNED_TOP_SHARE
    return pd.DataFrame([
        dict(rule="Planned: 90% on R2 combined, 10% per kWh", household_share=f * sh["R2 combined"] + (1 - f) * sh["R0 per kWh"], default=True),
        dict(rule="100% on R2 combined", household_share=sh["R2 combined"], default=False),
        dict(rule="90% on top 100 combined hours (about 1%), 10% per kWh", household_share=f * sh["R1 top 100 combined"] + (1 - f) * sh["R0 per kWh"], default=False),
        dict(rule="90% on top 500 combined hours (about 6%), 10% per kWh", household_share=f * sh["R1 top 500 combined"] + (1 - f) * sh["R0 per kWh"], default=False),
        dict(rule="R3 ACM windows (sensitivity)", household_share=sh["R3 windows ACM draft, large on R2 combined"], default=False),
        dict(rule="Energy share", household_share=sh["R0 per kWh"], default=False)])


def household(cost_tab: pd.DataFrame) -> pd.DataFrame:
    """EUR per household a year (excl. VAT) and device savings under the planned rule and its sensitivities.
    Filtered to y1_regime == '1yr_non_bankable' and mothball == 0.3 when present."""
    e = pd.read_csv(RESULTS / "allocation_eur_per_archetype.csv")
    base = pd.read_csv(RESULTS / "procurement_cost_split.csv")
    base = base[base.market == "base"].set_index("case").cost_h_meur
    piv = e.pivot_table(index=["case", "rule"], columns="archetype", values="eur")
    dev = pd.DataFrame(index=piv.index)
    dev["battery"] = piv["+ PV"] - piv["+ PV and home battery"]
    dev["smart_ev"] = piv["+ EV unmanaged"] - piv["+ EV smart (avoids 17 to 23 h)"]
    dev["flex_hp"] = piv["+ heat pump"] - piv["+ heat pump, flexible"]
    li = pd.read_csv(RESULTS / "v3_low_income.csv").set_index("rule")
    li_cost = float(li.cost_meur.iloc[0])
    li_rule = {"R2 combined": "R2 combined", "R0 per kWh": "R0 per kWh",
               "R3 windows ACM draft, large on R2 combined": "R3"}
    f = PLANNED_TOP_SHARE
    mix = {"Planned: 90% on R2 combined, 10% per kWh": (("R2 combined", f), ("R0 per kWh", 1 - f)),
           "100% on R2 combined": (("R2 combined", 1.0),),
           "90% on top 100 combined hours (about 1%), 10% per kWh": (("R1 top 100 combined", f), ("R0 per kWh", 1 - f)),
           "90% on top 500 combined hours (about 6%), 10% per kWh": (("R1 top 500 combined", f), ("R0 per kWh", 1 - f)),
           "R3 ACM windows (sensitivity)": (("R3 windows ACM draft, large on R2 combined", 1.0),)}
    shares = planned_shares().set_index("rule").household_share
    rows = []
    rng = cost_tab[cost_tab.ipc == IPC_BASE]
    if "y1_regime" in rng.columns:
        rng = rng[rng.y1_regime == "1yr_non_bankable"]
    if "mothball" in rng.columns:
        rng = rng[rng.mothball == pr.MOTHBALL]
    for case in pr.CASES:
        for (rule, bids), lab in ((("default", "cost"), "low"), (("Belgian-calibrated", "shaded"), "high")):
            r = rng[(rng.case == case) & (rng.bid_rule == rule) & (rng.bids == bids)].iloc[0]
            for name, parts in mix.items():
                k = lambda col: sum(w * float(dev.loc[(case, ru), col]) for ru, w in parts)
                renter = (sum(w * float(li.loc[li_rule[ru], "bill_no_flex"]) for ru, w in parts)
                          if case == "coordinated" and all(ru in li_rule for ru, _ in parts) else float("nan"))
                for sized, cost, unserved, sf_val in (
                    ("MVZ high", r.cost_mvz_high, r.unserved_gw_mvz_high, r.shortfall_value_mvz_high),
                    ("evidence", r.cost_evidence, r.unserved_gw_evidence, r.unserved_gw_evidence * pr.SHORT_COST),
                ):
                    scale = cost / float(base[case])
                    rows.append(dict(
                        case=case,
                        end=lab,
                        bid_rule=rule,
                        bids=bids,
                        rule=name,
                        sized=sized,
                        cost=cost,
                        unserved_gw=unserved,
                        shortfall_value=sf_val,
                        household_share=float(shares[name]),
                        eur_per_household=cost * 1e6 * float(shares[name]) / al.HOUSEHOLDS,
                        battery_saving=k("battery") * scale,
                        smart_ev_saving=k("smart_ev") * scale,
                        flex_hp_saving=k("flex_hp") * scale,
                        renter_bill=renter * cost / li_cost,
                        renter_bill_per_kwh=(float(li.loc["R0 per kWh", "bill_no_flex"]) * cost / li_cost
                                             if case == "coordinated" else float("nan")),
                    ))
    d = pd.DataFrame(rows)
    d["renter_shift"] = d.renter_bill - d.renter_bill_per_kwh
    return d


def eva_gas_income_sensitivity(gaps: np.ndarray) -> pd.DataFrame:
    """Coordinated DY2029-30 auction costs across TenneT EVA gas fixed-cost & income-share combinations."""
    eva_dir = pr.ROOT / "data" / "raw" / "mvz2026_datasets"
    inc = pd.read_csv(eva_dir / "EVA - Detailed - Annual net income - High demand.csv")
    fc = pd.read_csv(eva_dir / "EVA - Detailed - Fixed cost - High demand.csv")
    gas_inc = inc[inc["Category"].str.startswith("Gas")].groupby(["Category", "TargetYear"])["Average of Value"].sum().unstack()
    gas_fc = fc[fc["Category"].str.startswith("Gas")].pivot_table(index="Category", columns="Attribute", values="Average of Value")
    med_2028 = float(gas_inc[2028].median())
    med_2030 = float(gas_inc[2030].median())
    fc_low = float(gas_fc["Yearly fixed cost low"].min())
    fc_med = float(gas_fc["Yearly fixed cost medium"].median())
    fc_high = float(gas_fc["Yearly fixed cost high"].max())

    specs = [
        ("Elia IPC (20-39)", pr.GAS_FOM_RANGE, 0.50, 0.25, "50%/25% (study default)"),
        ("Elia IPC (20-39)", pr.GAS_FOM_RANGE, 0.75, 0.25, "75%/25%"),
        ("Elia IPC (20-39)", pr.GAS_FOM_RANGE, 0.75, 0.50, "75%/50%"),
        ("Elia IPC (20-39)", pr.GAS_FOM_RANGE, 1.00, 0.25, "100%/25%"),
    ]
    for fc_lab, fc_val in (("EVA low (39.7)", fc_low), ("EVA med (53.4)", fc_med), ("EVA high (67.1)", fc_high)):
        for r_ex in (0.50, 0.70, 1.00):
            for r_ret in (0.00, 0.25, 0.50):
                specs.append((fc_lab, (fc_val, fc_val), r_ex, r_ret,
                              f"{fc_lab}, exist {int(r_ex*100)}%/ret {int(r_ret*100)}%"))

    rows = []
    for fom_src, fom_rng, r_exist, r_ret, label in specs:
        m = pr.Market(r_exist=r_exist, r_ret=r_ret, gas_fom_range=fom_rng)
        v_h = float(pr.target_volume(np.zeros(1), "coordinated", m)[0])
        v_i = pr.target_volume(gaps, "coordinated", m)
        row = dict(
            label=label,
            fom_source=fom_src,
            fom_low_keur_mw=fom_rng[0],
            fom_high_keur_mw=fom_rng[1],
            r_exist=r_exist,
            r_ret=r_ret,
            ipc=IPC_BASE,
            mothball=pr.MOTHBALL,
            eva_gas_income_median_2028_keur_mw=med_2028,
            eva_gas_income_median_2030_keur_mw=med_2030,
            eva_gas_fixed_cost_low_keur_mw=fc_low,
            eva_gas_fixed_cost_med_keur_mw=fc_med,
            eva_gas_fixed_cost_high_keur_mw=fc_high,
        )
        for bids in ("cost", "shaded", "clear"):
            sp = split(v_h, v_i, m, IPC_BASE, bids, mothball=pr.MOTHBALL, y1_new_cap_gw=0.0)
            row[f"{bids}_mvz_high_meur"] = sp["cost_mvz_high"]
            row[f"{bids}_evidence_meur"] = sp["cost_evidence"]
            row[f"{bids}_saving_meur"] = sp["over_cost"]
        rows.append(row)
    return pd.DataFrame(rows)


def main() -> None:
    pd.set_option("display.width", 250)
    gaps = pr.load_gaps()
    c = costs(gaps)
    shares = planned_shares().set_index("rule").household_share
    share, share_r3 = float(shares.iloc[0]), float(shares["R3 ACM windows (sensitivity)"])
    c["eur_hh_mvz_high"] = c.cost_mvz_high * 1e6 * share / al.HOUSEHOLDS
    c["eur_hh_evidence"] = c.cost_evidence * 1e6 * share / al.HOUSEHOLDS
    c["eur_hh_over"] = c.over_cost * 1e6 * share / al.HOUSEHOLDS
    c["eur_hh_over_r3"] = c.over_cost * 1e6 * share_r3 / al.HOUSEHOLDS
    ref30 = c.set_index(["y1_regime", "mothball", "bid_rule", "case", "bids", "ipc"]).cost_mvz_high
    c["ipc25_saving_eur_hh"] = [
        (float(ref30[(r.y1_regime, r.mothball, r.bid_rule, r.case, r.bids, IPC_BASE)]) - r.cost_mvz_high)
        * 1e6 * share / al.HOUSEHOLDS
        for r in c.itertuples()
    ]
    c["ipc25_saving_eur_hh_r3"] = c.ipc25_saving_eur_hh * share_r3 / share
    c.to_csv(RESULTS / "dd_costs.csv", index=False)
    p = pricing(c)
    p_primary = p[(p.y1_regime == "1yr_non_bankable") & (p.mothball == pr.MOTHBALL)]
    p_primary.to_csv(RESULTS / "dd_pricing.csv", index=False)
    print(c[(c.y1_regime == "1yr_non_bankable") & (c.mothball == pr.MOTHBALL)].round(2).to_string(index=False))

    mp = market_power(gaps)
    mp.to_csv(RESULTS / "dd_market_power.csv", index=False)
    print(mp[(mp.ipc == IPC_BASE) & (mp.mothball == pr.MOTHBALL)].round(3).to_string(index=False))

    xb = cross_border(gaps)
    xb.to_csv(RESULTS / "dd_cross_border.csv", index=False)
    print(xb[xb.ipc == IPC_BASE].round(2).to_string(index=False))

    pb = payback(gaps)
    pb.to_csv(RESULTS / "dd_payback.csv", index=False)
    print(pb[(pb.strike == STRIKE_BASE) & (pb.h_infra == RO_INFRA_HOURS)].round(1).to_string(index=False))

    reg = regulatory_sensitivities(gaps)
    reg.to_csv(RESULTS / "dd_regulatory.csv", index=False)
    print(reg[reg.ipc == IPC_BASE].round(2).to_string(index=False))

    eva = eva_gas_income_sensitivity(gaps)
    eva.to_csv(RESULTS / "eva_gas_income_sensitivity.csv", index=False)
    print(eva.round(2).to_string(index=False))

    ps = planned_shares()
    ps.to_csv(RESULTS / "dd_household_shares.csv", index=False)
    print(ps.round(4).to_string(index=False))

    hh = household(c)
    hh.to_csv(RESULTS / "dd_household.csv", index=False)
    print(hh.round(2).to_string(index=False))


if __name__ == "__main__":
    main()

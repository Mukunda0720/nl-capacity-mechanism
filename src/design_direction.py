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
  cross-border  derogation from direct cross-border participation

Model (vertical demand at the volume TenneT buys, one Y-1 auction, delivery year 2029-30):
  supply        src.procurement.supply_curve with no cap (each block's cost-based bid). New build cannot be ready
                within a year. Volume beyond the existing curve is new short-lead resources (batteries, demand
                response) at net CONE, as in src.cisaf_v3 (WORKING: their volume is not limited)
  IPC           WORKING 30 kEUR/MW a year, swept at 25. No Dutch value is published. In the Belgian Y-4 auction for
                2029-30 the selected bids under the IPC averaged 25.4 kEUR/MW a year (Elia, 2025), so the Belgian
                cap lay above that
  exemption     an existing unit whose cost-based bid is above the IPC proves that missing money and bids its cost
  global cap    1.25 to 1.5 x net CONE. It does not bind: the dearest accepted bid is net CONE
  bids          'cost'    every unit bids its cost-based bid
                'shaded'  every accepted unit raises its bid towards the expected marginal bid of the auction, the
                          cost of the last accepted unit, capped by the IPC (exempt units by their own cost)
                Pay-as-bid cost is reported as the range from cost bids on our default bid rule to shaded bids on
                the Belgian-calibrated rule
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
HMMCP = 5000.0                       # SOURCED: SDAC harmonised maximum clearing price, EUR/MWh, from 20 Sep 2022 (EXAA)
STRIKES = (300.0, 500.0, 1000.0)     # WORKING: strike price, EUR/MWh. No Dutch value published
STRIKE_BASE = 500.0
SHORT_HOURS = pr.LOLE_STD            # hours at the price cap a year, at the standard (lower bound on hours above strike)
EXEMPT_BLOCKS = ("Batteries", "DSR")  # no payback: batteries exempt, demand response under a bidding obligation
OWNERSHIP = (("all plants", True), ("uncertain Engie plants removed", "no Engie"), ("confirmed only", False))


def stack(m: pr.Market, ipc: float) -> pd.DataFrame:
    s = pr.supply_curve(replace(m, ipc=None)).copy()
    s["exempt"] = s.bid > ipc
    s["cap"] = np.where(s.exempt, s.bid, ipc)
    s["generation"] = ~s.block.isin(EXEMPT_BLOCKS)
    s["gas"] = s.block.str.startswith("Gas") | (s.block == "Retiring gas kept")
    return s.reset_index(drop=True)


def auction(v: np.ndarray, m: pr.Market, ipc: float, bids: str) -> dict[str, np.ndarray]:
    """Cost (EUR M) for volumes v (GW derated), with the accepted MW and the price of every block. bids: "cost"
    (pay-as-bid, cost-based), "shaded" (pay-as-bid, raised towards the expected clearing price, capped by the IPC)
    or "clear" (pay-as-cleared on the same volumes, IPC and exemption)."""
    s = stack(m, ipc)
    nc = pr.net_cone(m)
    assert nc <= min(CAP_FACTORS) * nc + 1e-9
    v = np.atleast_1d(np.asarray(v, float))
    gw, cost, cap = s.gw.to_numpy(), s.bid.to_numpy(), s.cap.to_numpy()
    lo = np.r_[0.0, np.cumsum(gw)[:-1]]
    taken = np.clip(v[:, None] - lo[None, :], 0.0, gw[None, :])          # (draws, blocks)
    new = np.maximum(v - gw.sum(), 0.0)
    acc = taken > 1e-12
    last = np.where(acc.any(1), acc.shape[1] - 1 - np.argmax(acc[:, ::-1], axis=1), 0)
    p_star = np.where(new > 0, nc, cost[last])                         # expected marginal bid
    if bids == "cost":
        bid = np.broadcast_to(cost, taken.shape)
    elif bids == "clear":
        # pay-as-cleared: every accepted MW is paid the marginal bid. Bids are cost-based, capped at the IPC for
        # units that are not exempt (cost <= IPC for those by construction), so the marginal bid is p_star.
        bid = np.broadcast_to(p_star[:, None], taken.shape)
    else:
        bid = np.minimum(np.maximum(cost[None, :], p_star[:, None]), cap[None, :])
    total = (taken * bid).sum(1) + new * nc
    return dict(v=v, total=total, taken=taken, bid=bid, new=new, p_star=p_star, stack=s)


def split(v_h: float, v: np.ndarray, m: pr.Market, ipc: float, bids: str) -> dict:
    """Over-forecast cost of buying MVZ high instead of each draw's need, in three parts (as src.procurement)."""
    h, i = auction(np.array([v_h]), m, ipc, bids), auction(v, m, ipc, bids)
    a_h, a_i = h["total"][0] / v_h, i["total"] / v
    a = (v_h - v) * a_i
    b = (v_h - v) * (a_h - a_i)
    c = v * (a_h - a_i)
    ab = float((a + b).mean())
    return dict(cost_mvz_high=float(h["total"][0]), cost_evidence=float(i["total"].mean()),
                over_cost=float((h["total"][0] - i["total"]).mean()), part_a=float(a.mean()), part_b=float(b.mean()),
                part_c=float(c.mean()), c_per_ab=float(c.mean()) / ab if abs(ab) > 1e-9 else np.nan,
                avg_price_mvz_high=a_h, p_star_mvz_high=float(h["p_star"][0]),
                new_gw_mvz_high=float(h["new"][0]), new_gw_evidence=float(i["new"].mean()))


def costs(gaps: np.ndarray) -> pd.DataFrame:
    rows = []
    for rule, r in c2.BID_RULES.items():
        m = pr.Market(r_exist=r)
        for case in pr.CASES:
            v = pr.target_volume(gaps, case, m)
            v_h = float(pr.target_volume(np.zeros(1), case, m)[0])
            for ipc in IPC_SWEEP:
                for bids in ("cost", "shaded", "clear"):
                    rows.append(dict(bid_rule=rule, case=case, ipc=ipc, bids=bids, v_h=v_h,
                                     **split(v_h, v, m, ipc, bids)))
    df = pd.DataFrame(rows)
    # appendix reference only: pay-as-clear as in the earlier default (T-4 supply curve, no IPC)
    for rule, r in c2.BID_RULES.items():
        m = pr.Market(r_exist=r, pricing="clear")
        for case in pr.CASES:
            v = pr.target_volume(gaps, case, m)
            v_h = float(pr.target_volume(np.zeros(1), case, m)[0])
            ch, ci = v_h * pr.clear(np.array([v_h]), m)[0][0], v * pr.clear(v, m)[0]
            df.loc[(df.bid_rule == rule) & (df.case == case), "ref_t4_paycl_cost_mvz_high"] = ch
            df.loc[(df.bid_rule == rule) & (df.case == case), "ref_t4_paycl_over_cost"] = float((ch - ci).mean())
    return df


PRICING = {"cost": "a. pay-as-bid, cost-based bids", "shaded": "b. pay-as-bid, shaded bids",
           "clear": "c. pay-as-cleared"}


def pricing(c: pd.DataFrame) -> pd.DataFrame:
    """Like-for-like pricing comparison for 2029-30 under the design direction (100% at Y-1, same volumes, same IPC
    and exemption, vertical demand). The stake in the pricing decision is pay-as-cleared less each pay-as-bid case."""
    rows = []
    for (rule, case, ipc), g in c.groupby(["bid_rule", "case", "ipc"], sort=False):
        g = g.set_index("bids")
        cl = g.loc["clear"]
        for bids, lab in PRICING.items():
            r = g.loc[bids]
            rows.append(dict(bid_rule=rule, case=case, ipc=ipc, design=lab, bids=bids,
                             cost_mvz_high=r.cost_mvz_high, cost_evidence=r.cost_evidence, over_cost=r.over_cost,
                             c_per_ab=r.c_per_ab, eur_hh_mvz_high=r.eur_hh_mvz_high,
                             stake_mvz_high=cl.cost_mvz_high - r.cost_mvz_high,
                             stake_evidence=cl.cost_evidence - r.cost_evidence,
                             stake_over=cl.over_cost - r.over_cost,
                             stake_eur_hh=cl.eur_hh_mvz_high - r.eur_hh_mvz_high))
    return pd.DataFrame(rows)


def market_power(gaps: np.ndarray) -> pd.DataFrame:
    """Pivotal test on the whole Y-1 volume. An owner is pivotal in a draw when the existing MW of all other owners
    fall short of the volume. Owners hold their fleet share of every gas block (pro rata). In pivotal draws the
    largest owner's accepted MW bid their cap (the IPC, or their cost if exempt): the uplift over the competitive
    bids. Reference: without an IPC the pivotal owner could bid up to net CONE, the price of the alternative."""
    rows = []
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
                            a = auction(v, m, ipc, bids)
                            s = a["stack"]
                            exist = float(s.gw.sum())
                            top_gw = top_share * float(s[s.gas].gw.sum())
                            rsi = (exist - top_gw) / v
                            piv = rsi < 1.0
                            gas = s.gas.to_numpy()
                            up = (a["taken"][:, gas] * top_share * (s.cap.to_numpy()[gas] - a["bid"][:, gas])).sum(1)
                            up_nc = (a["taken"][:, gas] * top_share * (pr.net_cone(m) - a["bid"][:, gas])).sum(1)
                            rows.append(dict(bid_rule=rule, case=case, sized=sized, ownership=lab,
                                             top_owner=sh.index[0], top_share=top_share, ipc=ipc, bids=bids,
                                             pivotal_share=float(piv.mean()), rsi_median=float(np.median(rsi)),
                                             cost=float(a["total"].mean()),
                                             uplift_pivotal_ipc=float((up * piv).mean()),
                                             uplift_pivotal_no_ipc=float((up_nc * piv).mean())))
    return pd.DataFrame(rows)


def payback(gaps: np.ndarray) -> pd.DataFrame:
    """Payback obligation: generation pays back (reference price - strike) in hours above the strike, capped at its
    annual capacity payment. Batteries and demand response are exempt, and so are new short-lead resources (batteries
    and demand response). Lower bound on the payback: only the hours at the price cap, 4 a year at the standard.
    Upper bound: every generator pays back its whole annual payment. Bids are held fixed (see caveat in the report:
    bidders would add the expected payback to their bids, which moves net cost back towards gross)."""
    rows = []
    for rule, r in c2.BID_RULES.items():
        m = pr.Market(r_exist=r)
        for case in pr.CASES:
            v_all = pr.target_volume(gaps, case, m)
            v_h = float(pr.target_volume(np.zeros(1), case, m)[0])
            for sized, v in (("MVZ high", np.array([v_h])), ("evidence", v_all)):
                for bids in ("cost", "shaded"):
                    a = auction(v, m, IPC_BASE, bids)
                    g = a["stack"].generation.to_numpy()
                    pay_gen = (a["taken"][:, g] * a["bid"][:, g])            # EUR M per block (GW x kEUR/MW)
                    for strike in STRIKES:
                        per_mw = SHORT_HOURS * (HMMCP - strike) / 1e3        # kEUR per MW a year
                        low = (a["taken"][:, g] * np.minimum(per_mw, a["bid"][:, g])).sum(1)
                        rows.append(dict(bid_rule=rule, case=case, sized=sized, bids=bids, strike=strike,
                                         gross=float(a["total"].mean()), generation_payment=float(pay_gen.sum(1).mean()),
                                         payback_low=float(low.mean()), payback_high=float(pay_gen.sum(1).mean()),
                                         net_high=float((a["total"] - low).mean()),
                                         net_low=float((a["total"] - pay_gen.sum(1)).mean()),
                                         payback_per_mw_kEUR=per_mw))
    return pd.DataFrame(rows)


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
        dict(rule="R3 ACM windows (sensitivity)", household_share=sh["R3 windows linear 1-5, large on R2 combined"], default=False),
        dict(rule="Energy share", household_share=sh["R0 per kWh"], default=False)])


def household(cost_tab: pd.DataFrame) -> pd.DataFrame:
    """EUR per household a year (excl. VAT) and device savings under the planned rule and its sensitivities.
    Device savings scale with the cost: they are taken from src.allocation at the base cost and rescaled."""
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
               "R3 windows linear 1-5, large on R2 combined": "R3"}
    f = PLANNED_TOP_SHARE
    mix = {"Planned: 90% on R2 combined, 10% per kWh": (("R2 combined", f), ("R0 per kWh", 1 - f)),
           "100% on R2 combined": (("R2 combined", 1.0),),
           "90% on top 100 combined hours (about 1%), 10% per kWh": (("R1 top 100 combined", f), ("R0 per kWh", 1 - f)),
           "90% on top 500 combined hours (about 6%), 10% per kWh": (("R1 top 500 combined", f), ("R0 per kWh", 1 - f)),
           "R3 ACM windows (sensitivity)": (("R3 windows linear 1-5, large on R2 combined", 1.0),)}
    shares = planned_shares().set_index("rule").household_share
    rows = []
    rng = cost_tab[cost_tab.ipc == IPC_BASE]
    for case in pr.CASES:
        for (rule, bids), lab in ((("default", "cost"), "low"), (("Belgian-calibrated", "shaded"), "high")):
            r = rng[(rng.case == case) & (rng.bid_rule == rule) & (rng.bids == bids)].iloc[0]
            for name, parts in mix.items():
                k = lambda col: sum(w * float(dev.loc[(case, ru), col]) for ru, w in parts)
                renter = (sum(w * float(li.loc[li_rule[ru], "bill_no_flex"]) for ru, w in parts)
                          if case == "coordinated" and all(ru in li_rule for ru, _ in parts) else float("nan"))
                for sized, cost in (("MVZ high", r.cost_mvz_high), ("evidence", r.cost_evidence)):
                    scale = cost / float(base[case])
                    rows.append(dict(case=case, end=lab, bid_rule=rule, bids=bids, rule=name, sized=sized,
                                     cost=cost, household_share=float(shares[name]),
                                     eur_per_household=cost * 1e6 * float(shares[name]) / al.HOUSEHOLDS,
                                     battery_saving=k("battery") * scale, smart_ev_saving=k("smart_ev") * scale,
                                     flex_hp_saving=k("flex_hp") * scale,
                                     renter_bill=renter * cost / li_cost,
                                     renter_bill_per_kwh=(float(li.loc["R0 per kWh", "bill_no_flex"]) * cost / li_cost
                                                          if case == "coordinated" else float("nan"))))
    d = pd.DataFrame(rows)
    d["renter_shift"] = d.renter_bill - d.renter_bill_per_kwh
    return d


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
    ref30 = c.set_index(["bid_rule", "case", "bids", "ipc"]).cost_mvz_high
    c["ipc25_saving_eur_hh"] = [
        (float(ref30[(r.bid_rule, r.case, r.bids, IPC_BASE)]) - r.cost_mvz_high) * 1e6 * share / al.HOUSEHOLDS
        for r in c.itertuples()]
    c["ipc25_saving_eur_hh_r3"] = c.ipc25_saving_eur_hh * share_r3 / share
    c.to_csv(RESULTS / "dd_costs.csv", index=False)
    pricing(c).to_csv(RESULTS / "dd_pricing.csv", index=False)
    print(c.round(2).to_string(index=False))
    mp = market_power(gaps)
    mp.to_csv(RESULTS / "dd_market_power.csv", index=False)
    print(mp[mp.ipc == IPC_BASE].round(3).to_string(index=False))
    pb = payback(gaps)
    pb.to_csv(RESULTS / "dd_payback.csv", index=False)
    print(pb[pb.strike == STRIKE_BASE].round(1).to_string(index=False))
    ps = planned_shares()
    ps.to_csv(RESULTS / "dd_household_shares.csv", index=False)
    print(ps.round(4).to_string(index=False))
    hh = household(c)
    hh.to_csv(RESULTS / "dd_household.csv", index=False)
    print(hh.round(2).to_string(index=False))


if __name__ == "__main__":
    main()

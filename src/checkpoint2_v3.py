"""Study v3, changes after Checkpoint 2.

  bid_range     every cost headline at both ends of the bid-rule range: our default rule (existing units earn
                r_exist = 0.5 of fixed cost in the energy market) and the Belgian-calibrated rule (r_exist = 0.28, the
                value at which our rule reproduces the Belgian Y-4 2029-30 IPC-subject average with Elia's mid costs,
                src.backtest_belgium). Belgium is pay-as-bid, so its bids include any strategic mark-up: 0.28 is a
                lower bound on the cost-based r, and the Belgian end is the high-bid end.
  cap_exempt    a cap on existing units' bids with closing units exempted, pay-as-clear (vertical demand), and a
                hybrid in which exempt units are paid their own bid outside the clearing price.
  backtest_case the demand draws scaled by the back-test error at a 4 to 5 year horizon
  insurance     the LOLE response to extra MW, exponential against linear through TenneT's two only-NL points

Run: python -m src.checkpoint2_v3   (after src.procurement_review, src.backtest_demand, src.headline)
"""
from __future__ import annotations

from dataclasses import replace

import numpy as np
import pandas as pd

from src import procurement as pr
from src import procurement_review as rv
from src import volume as vol

RESULTS = pr.RESULTS
R_BELGIAN = 0.28                         # src.backtest_belgium, mid FOM (low 0.21, high 0.37)
BID_RULES = {"default": 0.5, "Belgian-calibrated": R_BELGIAN}


def household_share(rule: str = "R3 windows ACM draft, large on R2 combined") -> float:
    h = pd.read_csv(RESULTS / "headline.csv")
    return float(h[(h.rule == rule) & (h.case == "coordinated")].household_share.iat[0])


def per_household(meur: float, share: float) -> float:
    from src import allocation as al
    return meur * 1e6 * share / al.HOUSEHOLDS


# ------------------------------------------------------------------ 1. bid-rule range
def step_rule(df: pd.DataFrame) -> float:
    """Mean s/(s+f) over draws with an over-forecast (Equation eq:steprule)."""
    s = (df.p_h - df.p_i) / df.p_i
    f = (df.q_h - df.q_i) / df.q_h
    ok = (df.q_h - df.q_i) > 1e-9
    return float((s[ok] / (s[ok] + f[ok])).mean())


def bid_range(gaps: np.ndarray) -> pd.DataFrame:
    s_r3, s_r2 = household_share(), household_share("R2 combined")
    rows = []
    for rule, r in BID_RULES.items():
        for design in ("clear", "sloped"):
            m = pr.Market(pricing=design, r_exist=r)
            for case in pr.CASES:
                df = pr.cost_split(gaps, case, m)
                sm = pr.summarise(df, case)
                _, dec = rv.policies(case, gaps, m, pr.MOTHBALL)
                row = dict(bid_rule=rule, r_exist=r, design=design, case=case, cost_h=sm["cost_h_meur"],
                           p_h=sm["p_h"], need_cost_mean=sm["cost_h_meur"] - sm["over_cost_mean"],
                           over_cost=sm["over_cost_mean"], price_share=sm["price_share"], step_rule=step_rule(df),
                           extra_at_old_price=sm["volume_part_mean"], step_on_extra=sm["step_on_extra_mean"],
                           step_on_need=sm["step_on_need_mean"], extra_capacity=sm["extra_capacity_mean"],
                           inframarginal_per_extra=sm["inframarginal_per_extra"],
                           saving=dec["saving"], saving_reliable=dec["saving_reliable"],
                           c_2_share_meeting=dec["c_2_share_meeting"])
                for lab, s in (("r3", s_r3), ("r2", s_r2)):
                    row[f"hh_total_{lab}"] = per_household(row["cost_h"], s)
                    row[f"hh_over_{lab}"] = per_household(row["over_cost"], s)
                    row[f"hh_saving_reliable_{lab}"] = per_household(row["saving_reliable"], s)
                rows.append(row)
        # cap lever at each end (no exemption, as in Table tab:hhlevers)
    return pd.DataFrame(rows)


# ------------------------------------------------------------------ 2. cap with an exemption for closing units
def cost_vertical(v: np.ndarray, m: pr.Market, ipc: float | None, mode: str,
                  exemption: str = "closing_only") -> np.ndarray:
    """Cost (EUR M) of a vertical-demand auction for volumes v (GW derated).

    exemption: 'closing_only' (only Retiring gas kept exempt, default for T-4 sensitivity) or
               'cost_based' (July 2026 HLD: any unit with cost bid > ipc exempt).
    mode 'none'    cap applies to every existing bid, pay-as-clear (as in src.procurement with ipc)
         'exempt'  exempt units stay in the pay-as-clear auction: their bid can set the price for everyone
         'hybrid'  exempt units are paid their own bid, outside the clearing price. Capped units are
                   paid the highest accepted capped bid, or net-CONE if new build is needed. New build is paid net-CONE.
         'hybrid_nc' as hybrid, but the exempt units, paid as bid and needed as a group, bid up to net-CONE (the
                   price of the alternative, new build). The lower bound of the hybrid's saving.
    """
    from src import design_direction as dd
    eff_ex = "none" if mode == "none" else exemption
    s = dd.supply_stack(m, ipc, exemption=eff_ex, mothball=0.0)
    nc = pr.net_cone(m)
    capped = s.bid.to_numpy() if ipc is None else np.minimum(s.bid.to_numpy(), s.cap.to_numpy())
    s = s.assign(eff=capped).sort_values("eff", kind="stable").reset_index(drop=True)
    cum = s.gw.cumsum().to_numpy()
    out = []
    for q in np.atleast_1d(v):
        taken = np.clip(q - np.r_[0.0, cum[:-1]], 0.0, s.gw.to_numpy())
        acc = taken > 1e-12
        new = max(q - cum[-1], 0.0)
        if mode in ("none", "exempt"):
            p = nc if new > 0 else float(s.eff[acc].max())
            out.append(q * p)
        else:
            ne = acc & ~s.exempt.to_numpy()
            pay_ex = s.eff if mode == "hybrid" else pd.Series(nc, index=s.index)
            p_ne = nc if new > 0 else (float(s.eff[ne].max()) if ne.any() else 0.0)
            ex = acc & s.exempt.to_numpy()
            out.append(float((taken[ne]).sum()) * p_ne + float((taken[ex] * pay_ex[ex]).sum()) + new * nc)
    return np.array(out)


def cap_exempt(gaps: np.ndarray) -> pd.DataFrame:
    rows = []
    s_r3 = household_share()
    for rule, r in BID_RULES.items():
        m = pr.Market(pricing="clear", r_exist=r)
        for case in pr.CASES:
            v_h = pr.target_volume(np.zeros(1), case, m)
            v_i = pr.target_volume(gaps, case, m)
            base_h = float(cost_vertical(v_h, m, None, "none")[0])
            base_i = float(cost_vertical(v_i, m, None, "none").mean())
            for ipc in (25.0, 30.0):
                for mode, label in (("none", "cap, no exemption, closing units accept it"),
                                    ("exempt", "cap, closing units exempt, pay-as-clear"),
                                    ("hybrid", "cap, closing units exempt and paid their own bid"),
                                    ("hybrid_nc", "hybrid, exempt closing units bid up to net-CONE")):
                    c_h = float(cost_vertical(v_h, m, ipc, mode)[0])
                    c_i = float(cost_vertical(v_i, m, ipc, mode).mean())
                    rows.append(dict(bid_rule=rule, case=case, ipc=ipc, design=label, cost_h=c_h, over_cost=c_h - c_i,
                                     saving_vs_no_cap_at_h=base_h - c_h, over_cost_no_cap=base_h - base_i,
                                     hh_saving_r3=per_household(base_h - c_h, s_r3)))
                # cap without exemption, closing units leave (ret_available = 0)
                m0 = replace(m, ret_available=0.0, ipc=ipc)
                c_h = float(pr.settle(pr.target_volume(np.zeros(1), case, m0), m0)[1][0])
                c_i = float(pr.settle(pr.target_volume(gaps, case, m0), m0)[1].mean())
                rows.append(dict(bid_rule=rule, case=case, ipc=ipc, design="cap, no exemption, closing units leave",
                                 cost_h=c_h, over_cost=c_h - c_i, saving_vs_no_cap_at_h=base_h - c_h,
                                 over_cost_no_cap=base_h - base_i, hh_saving_r3=per_household(base_h - c_h, s_r3)))
            rows.append(dict(bid_rule=rule, case=case, ipc=np.nan, design="no cap", cost_h=base_h,
                             over_cost=base_h - base_i, saving_vs_no_cap_at_h=0.0, over_cost_no_cap=base_h - base_i,
                             hh_saving_r3=0.0))
    return pd.DataFrame(rows)


# ------------------------------------------------------------------ 3. back-test corrected demand
def backtest_errors(horizons=(4, 5)) -> pd.DataFrame:
    from src import backtest_demand as bd
    bt = pd.read_csv(RESULTS / "v3_backtest_demand.csv")
    bt["horizon"] = bt.year - bt.base_year
    cbs = dict(bd.CBS_GWH)
    sel = bt[bt.horizon.isin(horizons)].copy()
    sel["cbs_growth_pa_pct"] = [((cbs[r.year] / cbs.get(r.base_year, np.nan)) ** (1 / r.horizon) - 1) * 100
                                for r in sel.itertuples()]
    return sel[["base_year", "year", "horizon", "cbs_gwh", "p50", "error_p50_pct", "cbs_growth_pa_pct"]]


def backtest_case(gaps_unused=None) -> pd.DataFrame:
    from src import design_direction as dd
    err = backtest_errors()
    e = {"mean": err.error_p50_pct.mean() / 100, "smallest": err.error_p50_pct.max() / 100,
         "largest": err.error_p50_pct.min() / 100}
    d = vol.load_draws()
    trig = pd.read_csv(RESULTS / "v3_cbs_trigger.csv")
    t_lo = float(trig[(trig.year == "2030") & (trig.basis == "growth") & (trig.ict_share == 0.25)].cbs_trigger_twh.iat[0])
    t_hi = float(trig[(trig.year == "2030") & (trig.basis == "growth") & (trig.ict_share == 0.0)].cbs_trigger_twh.iat[0])
    rows = []
    for lab, ee in [("model as published", 0.0)] + list(e.items()):
        x30 = d[2030] / (1 + ee)
        xdy = d["DY2029-30"] / (1 + ee)
        g = vol.gap_gw(xdy, "DY2029-30")
        need = vol.need_coordinated(g)
        r = dict(correction=lab, error=ee, scale=1 / (1 + ee), dc_2030_p10=np.percentile(x30, 10),
                 dc_2030_p50=np.median(x30), dc_2030_p90=np.percentile(x30, 90), trigger_low=t_lo, trigger_high=t_hi,
                 share_above_trigger_low=float((x30 > t_lo).mean()), share_above_trigger_high=float((x30 > t_hi).mean()),
                 coord_need_mean_gw=float(need.mean()), coord_need_p50_gw=float(np.median(need)),
                 coord_need_p90_gw=float(np.percentile(need, 90)), share_coord_need_positive=float((need > 1e-9).mean()))
        # share of draws in which the coordinated need returns, by ICT share and year (after Phase 5 review, item 1)
        for ict in (0.0, 0.25):
            for yr, x in ((2030, x30), ("DY2029-30", xdy)):
                nd = vol.need_coordinated(vol.gap_gw(x, yr, ict))
                tag = f"{yr}_ict{int(ict * 100)}"
                r[f"share_need_{tag}"] = float((nd > 1e-9).mean())
                r[f"mean_need_mw_{tag}"] = float(nd.mean() * 1000)
        for rule, rr in BID_RULES.items():
            m = pr.Market(pricing="sloped", r_exist=rr)
            sm = pr.summarise(pr.cost_split(g, "coordinated", m), "coordinated")
            r[f"over_cost_sloped_{rule}"] = sm["over_cost_mean"]
            r[f"price_share_sloped_{rule}"] = sm["price_share"]
            m_dd = pr.Market(r_exist=rr)
            v_h = float(pr.target_volume(np.zeros(1), "coordinated", m_dd)[0])
            for ict in (0.0, 0.25):
                g_ict = vol.gap_gw(xdy, "DY2029-30", ict)
                v_i = pr.target_volume(g_ict, "coordinated", m_dd)
                for bids in ("cost", "shaded", "clear"):
                    sp = dd.split(v_h, v_i, m_dd, dd.IPC_BASE, bids, mothball=pr.MOTHBALL, y1_new_cap_gw=0.0)
                    r[f"dd_saving_{rule}_{bids}_ict{int(ict * 100)}"] = sp["over_cost"]
        rows.append(r)
    return pd.DataFrame(rows)


# ------------------------------------------------------------------ 5. insurance shape
def insurance_shape(gaps: np.ndarray) -> pd.DataFrame:
    """LOLE after buying the extra MW above each draw's need, starting from the standard (4 h).
    Both shapes pass through TenneT's two only-NL points for 2030 (MVZ 2026): 10.8 h with no added capacity and
    4.0 h with 3.7 GW added. Exponential: LOLE falls by the same factor per GW. Linear: by the same hours per GW."""
    k_exp = np.log(10.8 / 4.0) / vol.ONLY_NL_GW
    k_lin = (10.8 - 4.0) / vol.ONLY_NL_GW
    rows = []
    for rule, rr in BID_RULES.items():
        for design in ("clear", "sloped"):
            df = pr.cost_split(gaps, "coordinated", pr.Market(pricing=design, r_exist=rr))
            dq = (df.q_h - df.q_i).clip(lower=0).to_numpy()
            for shape, lole in (("exponential", pr.LOLE_STD * np.exp(-k_exp * dq)),
                                ("linear", np.maximum(pr.LOLE_STD - k_lin * dq, 0.0))):
                rows.append(dict(bid_rule=rule, design=design, shape=shape, extra_gw_mean=float(dq.mean()),
                                 lole_mean=float(lole.mean()), lole_p10=float(np.percentile(lole, 10)),
                                 lole_p90=float(np.percentile(lole, 90)),
                                 volume_part=float(df.volume_part.mean()), price_part=float(df.price_part.mean())))
    return pd.DataFrame(rows)


def main() -> None:
    pd.set_option("display.width", 250)
    gaps = pr.load_gaps()
    b = bid_range(gaps); b.to_csv(RESULTS / "v3_bid_rule_range.csv", index=False)
    print(b.round(2).to_string(index=False))
    c = cap_exempt(gaps); c.to_csv(RESULTS / "v3_cap_exemption.csv", index=False)
    print(c.round(1).to_string(index=False))
    e = backtest_errors(); e.to_csv(RESULTS / "v3_backtest_horizon.csv", index=False); print(e.round(1).to_string(index=False))
    k = backtest_case(); k.to_csv(RESULTS / "v3_backtest_corrected.csv", index=False); print(k.round(3).T.to_string())
    i = insurance_shape(gaps); i.to_csv(RESULTS / "v3_insurance_shape.csv", index=False); print(i.round(2).to_string(index=False))


if __name__ == "__main__":
    main()

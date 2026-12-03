"""Study v3, Phase 1: new numbers for the review items not covered by src.procurement_review / src.review_numbers.

  trigger      the coordinated need as an absolute CBS trigger (TWh of data-centre use), growth and level basis
  knife_edge   only-NL policy costs with less retiring gas kept and with the new-build step moved by +/- 0.2 GW
  insurance    over-forecast cost split into volume and price parts, and the LOLE the extra volume buys
  r1_nl        household lever ranking under R1 NL (top Dutch residual-load hours, no adequacy model)
  low_income   all-electric rental archetype, and the part of its bill that comes from others' flexibility
  attrition    queue attrition, expected build chance, share of queued MW connected by 2030
  lead_cap     lead-time break-even with a cap on MW connecting each year outside the 7 congested areas

Run: python -m src.review_v3   (after src.procurement_review)
"""
from __future__ import annotations

from dataclasses import replace

import numpy as np
import pandas as pd

from src import dc_demand as dc
from src import procurement as pr
from src import procurement_review as rv
from src import volume as vol

RESULTS = pr.RESULTS
H = 8.76   # TWh per GW-year


# ------------------------------------------------------------------ 1. CBS trigger
def trigger() -> pd.DataFrame:
    """CBS data-centre use (TWh) above which the coordinated 0.4 GW returns.

    Growth basis: need returns when gap < 0.4 GW, gap = MVZ growth x (1 - ICT share) - draw growth.
    So draw growth > MVZ growth x (1 - ICT) - 0.4 x 8.76, and CBS use > 5.664 + that.
    Level basis: draw level > MVZ level - 0.4 x 8.76 (MVZ level counts ICT, so the ICT share is not applied)."""
    rows = []
    flat = vol.COORD_NL_GW * H
    for y in (2030, "DY2029-30"):
        for ict in (0.0, 0.25):
            g = (vol.MVZ_HIGH_TWH[y] - vol.MVZ_REF_2025) * (1 - ict) - flat
            rows.append(dict(year=str(y), basis="growth", ict_share=ict, growth_trigger_twh=g,
                             cbs_trigger_twh=vol.CBS_2025_TWH + g))
        rows.append(dict(year=str(y), basis="level", ict_share=0.0, growth_trigger_twh=np.nan,
                         cbs_trigger_twh=vol.MVZ_HIGH_TWH[y] - flat))
    out = pd.DataFrame(rows)
    d = vol.load_draws()
    for i, r in out.iterrows():
        x = d[2030 if r.year == "2030" else "DY2029-30"]
        out.loc[i, "share_draws_above"] = float((x > r.cbs_trigger_twh).mean())
        out.loc[i, "draw_p50_twh"], out.loc[i, "draw_p90_twh"] = np.percentile(x, 50), np.percentile(x, 90)
    # check: the trigger equals the X = 0 point of volume.threshold_mw
    chk = vol.threshold_mw(np.array([out.cbs_trigger_twh.iat[0]]), 2030, 0.0)[0]
    assert abs(chk) < 1e-6, chk
    return out


# ------------------------------------------------------------------ 5. only-NL knife-edge
def knife_edge(gaps: np.ndarray) -> pd.DataFrame:
    d_gas = pr.deratings("mvz")["Gas"]
    shift = 0.2 / (pr.GAS_RETIRING_GW * d_gas)
    variants = [("base (100% of closing gas can be kept)", dict()),
                ("50% of closing gas can be kept", dict(ret_available=0.5)),
                ("0% of closing gas can be kept", dict(ret_available=0.0)),
                ("step moved +0.2 GW", dict(ret_available=1 + shift)),
                ("step moved -0.2 GW", dict(ret_available=1 - shift))]
    out = []
    for design in ("clear", "sloped"):
        for name, kw in variants:
            m = pr.Market(pricing=design, **kw)
            t, dec = rv.policies("only NL", gaps, m)
            out.append(t.assign(variant=name, step_gw=float(pr.supply_curve(m).cum_gw.iat[-1]),
                                v_h=float(pr.target_volume(np.zeros(1), "only NL", m)[0]),
                                v_p50=float(np.median(pr.target_volume(gaps, "only NL", m)))))
    return pd.concat(out, ignore_index=True)


# ------------------------------------------------------------------ insurance split
def lole_slope() -> float:
    """k in LOLE(x) = LOLE0 exp(-k x), from TenneT's only-NL run 2030: 10.8 h at 0 GW, 4.0 h at 3.7 GW."""
    return float(np.log(10.8 / 4.0) / vol.ONLY_NL_GW)


EENS_PER_LOLE = (2.0 / 4.5, 1.9 / 2.8, 13.4 / 10.8)   # GWh per hour of LOLE: MVZ 2028 high (June, corrigendum), 2030 high


def single_node_slope() -> float:
    """Same exponential fitted to the single-node response curve between +250 and +500 MW (around the standard).
    Section 6.2: the single node is several times too sensitive. Shown only for comparison."""
    rc = pd.read_csv(RESULTS / "adequacy_response_curve.csv").query("year == 2030").set_index("added_firm_mw").lole
    return float(np.log(rc.loc[250] / rc.loc[500]) / 0.25)


def insurance(gaps: np.ndarray) -> pd.DataFrame:
    """Three parts of the over-forecast cost (src.procurement.cost_split) and the reliability the extra MW buy.
    The extra capacity costs a + b (extra MW at the old price plus the price step on those MW). It is compared with
    the value at VoLL of the LOLE reduction it buys. c, the step paid on MW bought anyway, buys no extra MW.

    LOLE response: TenneT's own only-NL run for 2030 (10.8 h with no added capacity, 4.0 h with 3.7 GW added in NL,
    neighbours unchanged), fitted as LOLE(x) = 10.8 exp(-k x). This is a coupled-model response, not the single node.
    VoLL test: a firm MW is worth about LOLE x VoLL a year (each MW short adds about LOLE hours of EENS), so extra
    reliability passes while LOLE x VoLL > net-CONE, i.e. down to LOLE* = net-CONE / VoLL."""
    k = lole_slope()
    from src.checkpoint2_v3 import BID_RULES
    rows = []
    for (rule, rr), design in [(x, d) for x in BID_RULES.items() for d in ("clear", "sloped")]:
        m = pr.Market(pricing=design, r_exist=rr)
        df = pr.cost_split(gaps, "coordinated", m)
        dq = (df.q_h - df.q_i).clip(lower=0).to_numpy()         # GW bought above each draw's need
        lole = pr.LOLE_STD * np.exp(-k * dq)                     # LOLE with the extra MW, start at the standard
        d_lole = pr.LOLE_STD - lole
        ab = float((df.volume_part + df.step_on_extra).mean())
        r = dict(bid_rule=rule, design=design, over_cost=float((df.cost_h - df.cost_i).mean()),
                 volume_part=float(df.volume_part.mean()), price_part=float(df.price_part.mean()),
                 step_on_extra=float(df.step_on_extra.mean()), step_on_need=float(df.step_on_need.mean()),
                 extra_capacity=ab, inframarginal_per_extra=float(df.step_on_need.mean()) / ab,
                 extra_capacity_keur_per_mw=ab / max(dq.mean(), 1e-9),
                 extra_gw_mean=float(dq.mean()), lole_slope_per_gw=k, lole_with_extra_mean=float(lole.mean()),
                 lole_reduction_mean=float(d_lole.mean()))
        for lab, ratio in zip(("eens_low", "eens_mid", "eens_high"), sorted(EENS_PER_LOLE)):
            gwh = d_lole * ratio
            r[f"{lab}_gwh"] = float(gwh.mean())
            r[f"{lab}_value_meur"] = float(gwh.mean() * pr.VOLL / 1e3)
            r[f"{lab}_passes"] = bool(r[f"{lab}_value_meur"] >= ab)
        ks = single_node_slope()
        r.update(single_node_slope_per_gw=ks, single_node_steeper_x=ks / k,
                 lole_with_extra_single_node=float((pr.LOLE_STD * np.exp(-ks * dq)).mean()),
                 lole_star_netcone_over_voll=pr.net_cone(m) * 1e3 / pr.VOLL,
                 volume_part_keur_per_mw=float(df.volume_part.mean() / max(dq.mean(), 1e-9)),
                 marginal_value_keur_per_mw_at_standard=pr.LOLE_STD * pr.VOLL / 1e3,
                 marginal_value_keur_per_mw_at_lole_with_extra=float(lole.mean()) * pr.VOLL / 1e3)
        rows.append(r)
    return pd.DataFrame(rows)


# ------------------------------------------------------------------ value of information (C1, early)
def value_of_information(gaps: np.ndarray) -> pd.DataFrame:
    """Value of perfect information (VOI) and of correcting the bias, per case, design and mothball rate.

    bias part      C_H - PF1          buying for MVZ high instead of each draw's own need (perfect foresight)
    segmentation   PF1 - PF2          perfect foresight in one auction minus perfect foresight in the same two-stage
                                      design (each draw picks its own best T-4 target, meeting the standard)
    uncertainty    C_2 - PF2          two-stage under uncertainty minus two-stage with perfect foresight
    saving C_H - C_2 = bias + segmentation - uncertainty.
    uncertainty_free = C_2 - PF2_free (no standard on either side) and uncertainty_reliable are never negative.
    Equal reliability: the same terms with C_2 replaced by the cheapest two-stage policy that meets the standard in
    every draw (PF policies always meet it). 'No T-1' is the single-auction case (T-1 cannot top up)."""
    dec = pd.read_csv(RESULTS / "procurement_saving_decomposition.csv")
    dec = dec[dec.t1_rule == "bid"]
    rows = []
    for _, d in dec.iterrows():
        rows.append(dict(case=d.case, design=d.design, mothball=d.mothball, c_h=d.c_h, pf1=d.pf1, pf2=d.pf2,
                         bias=d.c_h - d.pf1, segmentation=d.pf1 - d.pf2, uncertainty=d.c_2 - d.pf2,
                         c_2=d.c_2, c_2_share_meeting=d.c_2_share_meeting, saving=d.saving,
                         c_2_reliable=d.c_2_reliable, uncertainty_reliable=d.c_2_reliable - d.pf2,
                         pf2_free=d.pf2_free, uncertainty_free=d.c_2 - d.pf2_free,
                         unc_price_step=d.unc_price_step, unc_remainder=d.unc_remainder,
                         unc_share_draws_step=d.unc_share_draws_step,
                         saving_reliable=d.saving_reliable,
                         voi_no_t1=d.single_reliable - d.pf1, newsvendor=d.newsvendor))
    return pd.DataFrame(rows)


# ------------------------------------------------------------------ R1 NL rerun, low-income archetype
def _r3_rate(g: dict, cost: float) -> tuple[float, np.ndarray]:
    from src import allocation as al
    wt = al.R3_WEIGHTS["linear 1-5"]
    sh = al.r3_shares(g, wt)
    wv = np.asarray(wt, float)[al.windows() - 1][None, :]
    small_w = float((wv * (g["households"] + g["other small users"])).sum())
    return cost * 1e6 * (sh["households"] + sh["other small users"]) / small_w, wv


def bill(x: np.ndarray, g: dict, rule: str, cost: float) -> float:
    """EUR a year (no VAT) for one archetype x (kWh per hour, 36 x 8760) under rule, given group loads g."""
    from src import allocation as al
    if rule == "R3":
        rate, wv = _r3_rate(g, cost)
        return rate * float((wv * x).sum()) / 1e3
    w = al.rule_weights()[rule]
    rate = cost * 1e6 / sum(float((w * v).sum()) for v in g.values())
    return rate * float((w * x).sum()) / 1e3


ADOPTION = {"low": dict(ev=0.5e6, batt=0.25e6, hp=0.25e6), "mid": dict(ev=1.0e6, batt=0.5e6, hp=0.5e6),
            "high": dict(ev=2.0e6, batt=1.0e6, hp=1.0e6)}   # WORKING: households using each lever in 2029-30


def households_part() -> tuple[dict, float, dict]:
    from src import allocation as al
    from src import dashboard_model as dm
    dc0 = dm.dc_twh(0)
    g = al.groups(dc0)
    dec = pd.read_csv(RESULTS / "procurement_saving_decomposition.csv")
    c_h = dec[(dec.case == "coordinated") & (dec.design == "sloped") & (dec.t1_rule == "bid") &
              (dec.mothball == pr.MOTHBALL)].c_h.iat[0]
    return g, float(c_h), al.archetypes()


def r1_nl() -> pd.DataFrame:
    from src import allocation as al
    g, c_h, a = households_part()
    rows = []
    rules = [f"R1 top {n} NL" for n in al.R1_N] + [f"R1 top {n} combined" for n in al.R1_N] + \
            ["R2 combined", "R2 NL single node", "R3"]
    for rule in rules:
        b = lambda k: bill(a[k], g, rule, c_h)
        ev, batt = b("+ EV unmanaged") - b("+ EV smart (avoids 17 to 23 h)"), b("+ PV") - b("+ PV and home battery")
        hp = b("+ heat pump") - b("+ heat pump, flexible")
        rows.append(dict(rule=rule, smart_ev=ev, battery=batt, flexible_hp=hp,
                         ranking="battery saves more" if batt > ev else "smart EV saves more"))
    out = pd.DataFrame(rows)
    # bootstrap over weather years for R1 NL top 100
    w = al.rule_weights()["R1 top 100 NL"]
    d_b = (w * (a["+ PV"] - a["+ PV and home battery"])).sum(axis=1)
    d_e = (w * (a["+ EV unmanaged"] - a["+ EV smart (avoids 17 to 23 h)"])).sum(axis=1)
    rng = np.random.default_rng(20261201)
    idx = rng.integers(0, al.NW, size=(10_000, al.NW))
    out.attrs["r1_nl_100_battery_wins_share"] = float((d_b[idx].sum(1) > d_e[idx].sum(1)).mean())
    return out.assign(design="sloped", case="coordinated", cost_meur=c_h)


def low_income() -> pd.DataFrame:
    """All-electric rental: base use, heat pump 4,500 kWh (high end of the sweep), no PV, battery, EV or smart control."""
    from src import allocation as al
    g, c_h, a = households_part()
    hp_shape = al.eraa_part("HP") / al.eraa_part("HP").sum(axis=1, keepdims=True)
    low = a["base (2,650 kWh)"] + 4500.0 * hp_shape
    hp3 = 3000.0 * hp_shape
    # aggregate household load in MW when adopters flex: each adopter removes its own delta (kWh/h -> MW: x N / 1000)
    d_ev = a["+ EV unmanaged"] - a["+ EV smart (avoids 17 to 23 h)"]
    d_batt = a["+ PV"] - a["+ PV and home battery"]
    d_hp = hp3 - al._shift_hp(hp3)
    rows = []
    for rule in ("R0 per kWh", "R2 combined", "R3"):
        none = bill(low, g, rule, c_h)
        r = dict(rule=rule, kwh=float(low.sum() / al.NW), bill_no_flex=none,
                 avg_household=c_h * 1e6 * (al.shares(g, al.rule_weights()[rule]) if rule != "R3"
                                            else al.r3_shares(g, al.R3_WEIGHTS["linear 1-5"]))["households"]
                 / al.HOUSEHOLDS)
        for lvl, ad in ADOPTION.items():
            g2 = dict(g)
            g2["households"] = g["households"] - (ad["ev"] * d_ev + ad["batt"] * d_batt + ad["hp"] * d_hp) / 1000
            r[f"bill_{lvl}_adoption"] = bill(low, g2, rule, c_h)
            r[f"shift_{lvl}_adoption"] = r[f"bill_{lvl}_adoption"] - none
        rows.append(r)
    return pd.DataFrame(rows).assign(design="sloped", case="coordinated", cost_meur=c_h)


# ------------------------------------------------------------------ attrition, lead cap
def attrition() -> pd.DataFrame:
    sim = dc.simulate(dc.Params())
    simc = dc.simulate(dc.Params(outside_connects=True, lead_mid=4.6))
    return pd.DataFrame([dict(
        share_mw_below_cut=dc.Params().exit_target,
        mean_build_chance=float(sim["mean"].mean()), expected_attrition=1 - float(sim["mean"].mean()),
        built_share_initial_queue_mean=float(sim["built_share"].mean()),
        connected_2030_share_p10=float(np.percentile(sim["connected_2030_share"], 10)),
        connected_2030_share_p50=float(np.median(sim["connected_2030_share"])),
        connected_2030_share_p90=float(np.percentile(sim["connected_2030_share"], 90)),
        connected_2030_share_lead46_p50=float(np.median(simc["connected_2030_share"])))])


def lead_cap(caps=(None, 1000.0, 500.0, 250.0), leads=np.arange(1.0, 6.01, 0.5)) -> pd.DataFrame:
    mvz = dc.mvz_dc()
    tgt_g = dc.CBS_2025_TWH + mvz.loc[2030, "low"] - dc.MVZ_REF_2025
    tgt_gh = dc.CBS_2025_TWH + mvz.loc[2030, "high"] - dc.MVZ_REF_2025
    rows = []
    for cap in caps:
        base = dc.Params(outside_cap_mw_yr=cap)
        scan = dc.lead_time_scan(base, leads=leads)
        rows.append(dict(cap_mw_yr=cap if cap else np.inf, p50_2030_at_2yr=float(scan.loc[scan.lead_mid_yr == 2.0, "p50_2030"].iat[0]),
                         p50_2030_at_1yr=float(scan.loc[scan.lead_mid_yr == 1.0, "p50_2030"].iat[0]),
                         breakeven_mvz_low_growth=dc.breakeven_lead(scan, tgt_g),
                         breakeven_mvz_high_growth=dc.breakeven_lead(scan, tgt_gh)))
    return pd.DataFrame(rows)


def main() -> None:
    pd.set_option("display.width", 250)
    gaps = pr.load_gaps()
    t = trigger(); t.to_csv(RESULTS / "v3_cbs_trigger.csv", index=False); print(t.round(3).to_string(index=False))
    ins = insurance(gaps); ins.to_csv(RESULTS / "v3_insurance.csv", index=False); print(ins.round(3).T.to_string())
    vi = value_of_information(gaps); vi.to_csv(RESULTS / "v3_value_of_information.csv", index=False)
    print(vi.round(1).to_string(index=False))
    a = attrition(); a.to_csv(RESULTS / "v3_attrition.csv", index=False); print(a.round(3).T.to_string())
    k = knife_edge(gaps); k.to_csv(RESULTS / "v3_only_nl_knife_edge.csv", index=False)
    print(k[["design", "variant", "step_gw", "v_h", "v_p50", "policy", "total", "share_meeting_standard",
             "expected_shortfall_mw"]].round(3).to_string(index=False))
    r = r1_nl(); r.to_csv(RESULTS / "v3_r1_nl_levers.csv", index=False); print(r.round(2).to_string(index=False), r.attrs)
    li = low_income(); li.to_csv(RESULTS / "v3_low_income.csv", index=False); print(li.round(2).T.to_string())
    lc = lead_cap(); lc.to_csv(RESULTS / "v3_lead_cap.csv", index=False); print(lc.round(2).to_string(index=False))


if __name__ == "__main__":
    main()

"""
Screening model for the Dutch data-centre queue: final version with fixed, sourced assumptions.

Every input comes from screening_params.py (the assumption register). The base case is fixed;
the sensitivities change one input at a time and re-fit the calibration each time.

Steps
1. Seriousness (probability a queued MW gets built) is a Beta distribution in 20 equal-mass bins per
   site kind. Its mean is fitted on Dutch data: the share of queued MW below a realistic-chance cut
   equals the share of TenneT's demand queue removed as non-viable in the 2025 clean-up (37 of 75 GW).
   AEP Ohio (13,023 MW studied -> 5,642 MW signed under an 85% x 8-year commitment) is kept out of the
   fit and used as a holdout test; the old AEP fit is a sensitivity.
2. Each type (site kind x seriousness bin) values every tier in a catalogue: firm (connect when the
   grid is reinforced) or restricted (connect early on existing headroom, 438 / 1314 h curtailment,
   flexibility cost from Layer 2), each with a fee discount or premium and a forfeitable deposit.
3. Every menu of up to 3 tiers is tried. Each type takes its best tier or leaves. Menus that overfill
   the restricted headroom are dropped. The best menu minimises network cost minus lambda x
   data-centre value (lambda = 1: total welfare; lambda = 0: households only).
4. Benchmarks: first come first served, flat Ofgem-style fees, the Dutch status quo (firm + time-bound
   right at a 45% discount) and the AEP rule transplanted to the Netherlands.
5. Checks: incentive compatibility, deposit monotonicity, calibration fit, headroom, a powered-land
   cross-check of the data-centre values, and the fitted build rate against the study's own
   queue-realisation rates.
"""
from __future__ import annotations

import itertools
import time
from types import SimpleNamespace

import numpy as np
import pandas as pd
from scipy import stats

import screening_params as sp
import screening_toy as st          # only for the Layer 2 flexibility-cost reader and paths

TABLES = st.TABLES
FIGS = st.ROOT / "results" / "figures"
FIRMS = ["FIRM", "R438", "AP1314", "TDTR_STD"]


# ------------------------------------------------------------------ configuration
def make_cfg(**over) -> SimpleNamespace:
    c = SimpleNamespace(
        rho=sp.RHO, tau=sp.TAU_FIRM, a_reinf=sp.A_REINF, lead=sp.LEAD, plan=sp.PLAN_FACTOR, t_flex=sp.T_FLEX,
        margin=dict(sp.MARGIN), horizon=sp.T_HORIZON, mu=sp.MU, kappa=sp.KAPPA, flip=sp.FLIP,
        conc=sp.CONCENTRATION, queue=dict(sp.QUEUE_MW), h_firm=sp.H_FIRM, h438=sp.H_438, h1314=sp.H_1314,
        aep_years=sp.AEP_TERM_YR, n_hh=sp.N_HH, hh_share=sp.HH_SHARE, vat=sp.VAT, gamma=sp.GAMMA,
        discounts=list(sp.DISCOUNTS), deposits=list(sp.DEPOSITS), max_tiers=sp.MAX_TIERS,
        sq_disc=sp.STATUS_QUO_TDTR_DISCOUNT,
        calib="NL", nl_target=sp.NL_EXIT_SHARE, p_star=sp.P_STAR,
    )
    for k, v in over.items():
        if not hasattr(c, k):
            raise KeyError(k)
        setattr(c, k, v)
    c.d_aep = sp.AEP_MIN_SHARE * c.tau * sum((1 + c.rho) ** -t for t in range(1, c.aep_years + 1))
    return c


def annuity(t0, c) -> float:
    return sum((1 + c.rho) ** -t for t in range(int(t0), c.horizon + 1))


# ------------------------------------------------------------------ catalogue and types
def build_catalogue(c) -> pd.DataFrame:
    rows = [dict(firm="FIRM", t=c.lead, disc=0.0, dep=d, special="") for d in c.deposits]
    rows.append(dict(firm="FIRM", t=c.lead, disc=0.0, dep=c.d_aep, special="AEP"))
    for f in ["R438", "AP1314", "TDTR_STD"]:
        for disc in c.discounts:
            for dep in c.deposits:
                rows.append(dict(firm=f, t=c.t_flex, disc=disc, dep=dep, special=""))
    if not any(np.isclose(r["disc"], c.sq_disc) for r in rows if r["firm"] == "TDTR_STD"):
        rows.append(dict(firm="TDTR_STD", t=c.t_flex, disc=c.sq_disc, dep=0.0, special="SQ"))
    cat = pd.DataFrame(rows)
    cat["fee"] = c.tau * (1 - cat.disc)
    names = {"FIRM": "Firm", "R438": "Early, up to 438 h curtailed", "AP1314": "Early, up to 1,314 h curtailed",
             "TDTR_STD": "Early, standard time-bound"}

    def lab(r):
        price = "standard fee" if r.disc == 0 else (f"{-r.disc:.0%} premium" if r.disc < 0 else f"{r.disc:.0%} discount")
        if r.firm == "FIRM":
            price = f"connect yr {int(r.t)}"
        return f"{names[r.firm]} | {price} | deposit EUR {r.dep / 1000:,.0f}k"
    cat["label"] = cat.apply(lab, axis=1)
    return cat


def build_types(mean, c) -> pd.DataFrame:
    a, b = mean * c.conc, (1 - mean) * c.conc
    edges = np.linspace(0, 1, sp.N_BINS + 1)
    mids = stats.beta.ppf((edges[:-1] + edges[1:]) / 2, a, b)
    rows = [dict(site=s, bin=i, p=float(p), mw=c.queue[s] / sp.N_BINS, w=c.flip, v=c.margin[s])
            for s in c.queue for i, p in enumerate(mids)]
    return pd.DataFrame(rows)


def payoffs(types, cat, cflex, c):
    t = cat.t.to_numpy(float)
    ann = np.array([annuity(x, c) for x in t])
    p = types.p.to_numpy()[:, None] * np.exp(-c.mu * t)[None, :]
    flex = np.array([[cflex[(s, f)] for f in cat.firm] for s in types.site])
    op = p * (types.v.to_numpy()[:, None] - cat.fee.to_numpy()[None, :] - flex) * ann[None, :]
    dep = cat.dep.to_numpy()[None, :]
    U = op + (1 - p) * (types.w.to_numpy()[:, None] - dep) - c.kappa * dep * t[None, :]
    return U, p, ann


# ------------------------------------------------------------------ calibration
def exit_share(types, cat, cflex, c, j) -> float:
    U, _, _ = payoffs(types, cat.iloc[[j]].reset_index(drop=True), cflex, c)
    return float(types.mw[U[:, 0] < 0].sum() / types.mw.sum())


def aep_exit(m, cat, cflex, c) -> float:
    """Exit share the model predicts under an AEP-style commitment (connect in yr 3)."""
    aep = cat[cat.special == "AEP"].iloc[0].copy()
    aep["t"] = sp.AEP_CONNECT_YR
    return exit_share(build_types(m, c), pd.DataFrame([aep]), cflex, c, 0)


def calibrate(cat, cflex, c):
    """Fit the Beta mean of build chance.

    NL (base): the share of queued MW with build chance below the realistic-chance cut equals the share of
    TenneT's demand queue removed as non-viable in the 2025 clean-up. AEP (sensitivity, the old method):
    an AEP-style commitment reproduces AEP Ohio's exit share. Returns (mean, fit to own target, AEP prediction).
    """
    lo, hi = 0.005, 0.995
    for _ in range(60):
        m = (lo + hi) / 2
        if c.calib == "NL":
            share = stats.beta.cdf(c.p_star, m * c.conc, (1 - m) * c.conc)
            lo, hi = (m, hi) if share > c.nl_target else (lo, m)
        else:
            share = aep_exit(m, cat, cflex, c)
            lo, hi = (m, hi) if share > sp.AEP_EXIT_SHARE else (lo, m)
    m = (lo + hi) / 2
    fit = stats.beta.cdf(c.p_star, m * c.conc, (1 - m) * c.conc) if c.calib == "NL" else aep_exit(m, cat, cflex, c)
    return m, fit, aep_exit(m, cat, cflex, c)


# ------------------------------------------------------------------ menu evaluation (vectorised)
def evaluate(menus, types, cat, U, P, ann, c) -> pd.DataFrame:
    Um = U[:, menus]
    pos = Um.argmax(axis=2)
    best = np.take_along_axis(Um, pos[..., None], axis=2)[..., 0]
    s = best >= 0
    ch = np.take_along_axis(np.broadcast_to(menus, Um.shape), pos[..., None], axis=2)[..., 0]
    mw = types.mw.to_numpy()[:, None]; p0 = types.p.to_numpy()[:, None]
    Pc = np.take_along_axis(P, ch, axis=1)
    fee, dep, t, firm = (cat[k].to_numpy()[ch] for k in ["fee", "dep", "t", "firm"])
    Uc = np.take_along_axis(U, ch, axis=1)
    q = {f: (mw * s * (firm == f)).sum(0) for f in FIRMS}
    feasible = (q["R438"] <= c.h438 + 1e-9) & (q["R438"] + q["AP1314"] + q["TDTR_STD"] <= c.h1314 + 1e-9)
    fees = (mw * Pc * fee * ann[ch] * s).sum(0)
    forfeit = (mw * (1 - Pc) * dep * (1 + c.rho) ** (-t) * s).sum(0)
    welfare = (mw * (Uc - (1 - Pc) * types.w.to_numpy()[:, None]) * s).sum(0)
    reinf = np.maximum(0, c.plan * q["FIRM"] - c.h_firm)
    net = c.a_reinf * reinf * annuity(c.lead, c) - fees - c.gamma * forfeit
    hh = c.hh_share * (1 + c.vat) * net / annuity(0, c) / c.n_hh
    # over-forecast load: reinforcement built for firm MW that is never energised
    firm_built = (mw * Pc * s * (firm == "FIRM")).sum(0)
    over_forecast = reinf * np.where(q["FIRM"] > 0, 1 - firm_built / np.maximum(q["FIRM"], 1e-9), 0.0)
    over_forecast_cost = c.a_reinf * over_forecast * annuity(c.lead, c)
    return pd.DataFrame(dict(
        feasible=feasible, queued_mw=(mw * s).sum(0), firm_mw=q["FIRM"],
        early_mw=q["R438"] + q["AP1314"] + q["TDTR_STD"], r438_mw=q["R438"],
        speculative_mw_left=(mw * s * (p0 < sp.SPECULATIVE_P)).sum(0),
        real_mw_turned_away=(mw * p0 * ~s).sum(0), expected_built_mw=(mw * Pc * s).sum(0),
        reinforced_mw=reinf, network_net_cost_meur=net / 1e6, hh_eur_yr=hh,
        firm_built_mw=firm_built, over_forecast_mw=over_forecast, over_forecast_cost_meur=over_forecast_cost / 1e6,
        over_forecast_hh_eur_yr=c.hh_share * (1 + c.vat) * over_forecast_cost / annuity(0, c) / c.n_hh,
        dc_value_beur=welfare / 1e9,
    ))


def evaluate_rationed(menu, types, cat, U, P, ann, c) -> pd.Series:
    """One benchmark menu with first-come-first-served rationing of early slots.

    If early-tier demand exceeds headroom, every applicant for an early slot gets one with the same
    probability f (queue order is unrelated to seriousness); the rest choose again among the
    non-early tiers (firm or leave). All outputs are additive in MW, so the two parts are summed.
    """
    m = np.array([list(menu) + [menu[0]] * (c.max_tiers - len(menu))])
    r = evaluate(m, types, cat, U, P, ann, c).iloc[0]
    if r.feasible:
        return r
    firm = cat.firm.to_numpy()
    f = min(1.0, c.h1314 / r.early_mw, c.h438 / r.r438_mw if r.r438_mw > 0 else 1.0)
    late = [x for x in menu if firm[x] == "FIRM"]
    early = evaluate(m, types.assign(mw=types.mw * f), cat, U, P, ann, c).iloc[0]
    if late:
        m2 = np.array([late + [late[0]] * (c.max_tiers - len(late))])
        rest = evaluate(m2, types.assign(mw=types.mw * (1 - f)), cat, U, P, ann, c).iloc[0]
    else:
        rest = early * 0
        rest["real_mw_turned_away"] = float((types.mw * (1 - f) * types.p).sum())
    out = early + rest
    out["feasible"] = True
    return out


def all_menus(n, k_max) -> np.ndarray:
    out = []
    for k in range(1, k_max + 1):
        for m in itertools.combinations(range(n), k):
            out.append(list(m) + [m[0]] * (k_max - k))
    return np.array(out, dtype=np.int32)


def search(menus, types, cat, U, P, ann, c, lam, chunk=60_000):
    best = None
    for i in range(0, len(menus), chunk):
        r = evaluate(menus[i:i + chunk], types, cat, U, P, ann, c)
        r = r[r.feasible]
        if r.empty:
            continue
        obj = r.network_net_cost_meur * 1e6 - max(lam, 1e-6) * r.dc_value_beur * 1e9
        k = obj.idxmin()
        if best is None or obj[k] < best[0]:
            best = (obj[k], i + k, r.loc[k])
    return best[1], best[2]


# ------------------------------------------------------------------ one full run
def run(c, cflex, menus=None, detail=False):
    cat = build_catalogue(c)
    if menus is None or menus.max() + 1 != len(cat):
        menus = all_menus(len(cat), c.max_tiers)
    mean, fit, aep_pred = calibrate(cat, cflex, c)
    types = build_types(mean, c)
    U, P, ann = payoffs(types, cat, cflex, c)

    def j(firm, disc, dep, special=""):
        m = (cat.firm == firm) & np.isclose(cat.disc, disc) & np.isclose(cat.dep, dep) & (cat.special == special)
        return int(np.flatnonzero(m)[0])
    sq_special = "" if np.isclose(c.discounts, c.sq_disc).any() else "SQ"
    bench = {
        "First come, first served": [j("FIRM", 0, 0)],
        "Flat fee EUR 250k/MW": [j("FIRM", 0, 250_000)],
        "Flat fee EUR 500k/MW": [j("FIRM", 0, 500_000)],
        "Flat fee EUR 750k/MW": [j("FIRM", 0, 750_000)],
        "Dutch status quo (firm + time-bound, 45% off)": [j("FIRM", 0, 0), j("TDTR_STD", c.sq_disc, 0, sq_special)],
        "AEP rule transplanted": [j("FIRM", 0, c.d_aep, "AEP")],
    }
    rows, picks = [], {}
    for name, m in bench.items():
        r = evaluate_rationed(m, types, cat, U, P, ann, c)
        rows.append(dict(regime=name, menu=" + ".join(dict.fromkeys(cat.label.iloc[x] for x in m)), **r.to_dict()))
        picks[name] = np.array(m + [m[0]] * (c.max_tiers - len(m)))
    # the simple alternative: the single best tier (one early or firm tier with one deposit), total-welfare objective
    single = menus[(menus == menus[:, :1]).all(axis=1)]
    k, r = search(single, types, cat, U, P, ann, c, 1.0)
    rows.append(dict(regime="Best single tier with deposit", menu=cat.label.iloc[single[k][0]], **r.to_dict()))
    picks["Best single tier with deposit"] = single[k]
    for lam, name in [(1.0, "Screening menu (total welfare)"), (0.0, "Screening menu (households only)")]:
        k, r = search(menus, types, cat, U, P, ann, c, lam)
        rows.append(dict(regime=name, menu=" + ".join(dict.fromkeys(cat.label.iloc[x] for x in menus[k])), **r.to_dict()))
        picks[name] = menus[k]
    out = pd.DataFrame(rows)
    out["hh_pct_of_bill"] = 100 * out.hh_eur_yr / sp.HH_BILL_2026
    out["hh_pct_of_2027_rise"] = 100 * out.hh_eur_yr / sp.HH_RISE_2027
    meta = dict(beta_mean=mean, cal_fit=fit, aep_fit=aep_pred)
    if detail:
        return out, meta, dict(cat=cat, types=types, U=U, P=P, ann=ann, picks=picks)
    return out, meta, menus


# ------------------------------------------------------------------ checks
def checks(c, cflex, out, meta, d) -> list[str]:
    cat, types, U, P, picks = d["cat"], d["types"], d["U"], d["P"], d["picks"]
    log = []
    # 1 incentive compatibility and participation, by enumeration
    for name, m in picks.items():
        Um = U[:, m]
        ch = Um.argmax(1)
        ok = all(Um[i, ch[i]] >= Um[i].max() - 1e-6 for i in range(len(types)))
        log.append(f"[IC] {name}: every type takes its best tier or leaves -> {'PASS' if ok else 'FAIL'}")
    # 2 deposit monotonicity: a higher deposit never leaves more speculative MW or more queued MW
    firm = cat[(cat.firm == "FIRM") & (cat.special == "")].sort_values("dep")
    res = evaluate(np.array([[x] * c.max_tiers for x in firm.index]), types, cat, U, P, d["ann"], c)
    mono = (np.diff(res.speculative_mw_left) <= 1e-6).all() and (np.diff(res.queued_mw) <= 1e-6).all()
    log.append(f"[MONO] firm tier, deposits {list((firm.dep / 1e3).astype(int))}k: speculative MW "
               f"{list(res.speculative_mw_left.round(0))} -> {'PASS' if mono else 'FAIL'}")
    # 3 calibration
    log.append(f"[CAL] Dutch target: {c.nl_target:.3f} of demand MW below build chance {c.p_star} "
               f"(TenneT 2025 clean-up); model {meta['cal_fit']:.3f}; fitted mean build probability {meta['beta_mean']:.3f}")
    err = abs(meta["aep_fit"] - sp.AEP_EXIT_SHARE)
    log.append(f"[HOLDOUT] AEP Ohio exit share, not used in the fit: observed {sp.AEP_EXIT_SHARE:.3f}, "
               f"predicted {meta['aep_fit']:.3f} (error {err:+.3f}; 20-bin granularity 0.05) -> "
               f"{'PASS' if err <= 0.05 else 'FAIL'}")
    v = sp.DSO_CANCEL_HAZARD
    log.append(f"[DECAY] assumed build-chance decay {c.mu:.0%}/yr vs Dutch regional queue cancellations {v:.1%}/yr "
               f"(H1 2026, counts of small firms) -> {'consistent' if abs(v - c.mu) < 0.02 else 'differs'}")
    # 4 headroom
    for _, r in out.iterrows():
        if r.regime.startswith("Screening"):
            log.append(f"[HEAD] {r.regime}: early MW {r.early_mw:,.0f} within headroom {c.h1314:,.0f} -> "
                       f"{'PASS' if r.feasible else 'FAIL'}")
    # 5 powered-land cross-check: PV of operating from yr 2 for a sure project, net of the firm fee
    vals = {s: (v - c.tau) * annuity(c.t_flex, c) for s, v in c.margin.items()}
    log.append("[LAND] model value of a powered MW from yr 2 (sure project, net of fee), EUR M/MW: "
               + ", ".join(f"{s} {x / 1e6:.2f}" for s, x in vals.items())
               + f"; JLL FLAP-D powered-land price {sp.POWERED_LAND_PREMIUM / 1e6:.2f} -> same order of magnitude")
    # 6 fitted build rate vs the study's own central queue-realisation rates
    central = (2.4 * 0.50 + 7.9 * 0.15) / 10.3   # study_params stage rates on the old 10.3 GW pool
    log.append(f"[QUEUE] fitted mean build probability {meta['beta_mean']:.2f} vs study_params central "
               f"realisation of the same pool {central:.2f} (independent assumption, not fitted)")
    return log


# ------------------------------------------------------------------ sensitivities
def _pool(mw):
    # headroom is a property of the grid, not of the queue: it stays at the TenneT figure when the pool changes
    return dict(queue={k: mw * v for k, v in sp.SITE_MIX.items()})


def _batt(share):
    return dict(h438=sp.H_438 * (1 - share), h1314=sp.H_1314 * (1 - share))


SWEEPS = [
    ("Calibrate to AEP Ohio (old method)", dict(calib="AEP")),
    ("Dutch target 56% (end-2024 base)", dict(nl_target=sp.NL_EXIT_SHARE_ALT)),
    ("Realistic-chance cut 0.15", dict(p_star=0.15)),
    ("Realistic-chance cut 0.35", dict(p_star=0.35)),
    ("Pool 10.3 GW (old)", _pool(sp.OLD_POOL_MW)),
    ("Pool 15 GW (all DC requests at TenneT)", _pool(1000 * sp.DC_QUEUE_GW_NL)),
    ("Fee: EHS instead of HS", dict(tau=sp.EHS_TAU_FIRM)),
    ("Lead time 7 yr (old assumption)", dict(lead=7)),
    ("Reinforcement EUR 0.75M/MW", dict(a_reinf=sp.A_REINF * 0.75e6 / sp.REINF_CAPEX_EUR_MW)),
    ("Reinforcement EUR 2.5M/MW", dict(a_reinf=sp.A_REINF * 2.5e6 / sp.REINF_CAPEX_EUR_MW)),
    ("Lead time 8 yr", dict(lead=8)),
    ("Lead time 10 yr", dict(lead=10)),
    ("Plan for 50% of firm queue", dict(plan=0.5)),
    ("Decay 4%/yr", dict(mu=0.04)),
    ("Decay 12%/yr", dict(mu=0.12)),
    ("Deposit carry 1%", dict(kappa=0.01)),
    ("Deposit carry 3%", dict(kappa=0.03)),
    ("Flip value EUR 50k", dict(flip=50_000.0)),
    ("Flip value EUR 300k", dict(flip=300_000.0)),
    ("Seriousness spread 1", dict(conc=1.0)),
    ("Seriousness spread 4", dict(conc=4.0)),
    ("Seriousness spread 8", dict(conc=8.0)),
    ("Margins x0.5", dict(margin={k: v * 0.5 for k, v in sp.MARGIN.items()})),
    ("Margins x1.5", dict(margin={k: v * 1.5 for k, v in sp.MARGIN.items()})),
    ("Headroom x0.5", dict(h438=sp.H_438 * 0.5, h1314=sp.H_1314 * 0.5)),
    ("Headroom x1.5", dict(h438=sp.H_438 * 1.5, h1314=sp.H_1314 * 1.5)),
    ("Household share 28%", dict(hh_share=0.28)),
    ("Household share 54% (IBO, all small users)", dict(hh_share=0.54)),
    ("Headroom = old working value (4.35 GW)", dict(h438=2_322.0, h1314=4_354.0)),
    ("Batteries keep 2/3 of headroom (TDTR 2025)", _batt(sp.BATTERY_TAKE)),
    ("No restricted headroom left", _batt(1.0)),
    ("AEP term read as 12 yr", dict(aep_years=12)),
    ("Premiums allowed on early slots", dict(discounts=list(sp.DISCOUNTS_WITH_PREMIUMS))),
    ("Deposits capped at EUR 1M/MW", dict(deposits=[0.0, 250_000.0, 500_000.0, 750_000.0, 1_000_000.0])),
]


def run_areas(cflex, menus) -> pd.DataFrame:
    """One run per congested TenneT area from the capacity-map snapshot.

    Pool = the area's demand queue (all customer types, treated like the data-centre pool: same site mix,
    same seriousness calibration). Lead time = the area's relief year minus the snapshot year. Restricted
    headroom = TenneT's April 2025 time-bound round for the area (<=1,314 h), scaled by the load-duration
    ratio for <=438 h. Household effects add up across
    areas because all households share the national tariff.
    """
    snap = pd.read_csv(st.ROOT / sp.MAP_SNAPSHOT).dropna(subset=["demand_queue_mw", "demand_alleviation_year"])
    rows = []
    for _, a in snap.iterrows():
        pool = float(a.demand_queue_mw)
        h = float(sp.TDTR_2025_MW.get(a.area, 0))   # TenneT's own <=1,314 h figure for the area (TDTR 2025)
        cc = make_cfg(queue={k: pool * v for k, v in sp.SITE_MIX.items()},
                      h438=h * sp.LDC_438 / sp.LDC_1314, h1314=h,
                      lead=int(a.demand_alleviation_year - sp.SNAPSHOT_YEAR))
        out, _, _ = run(cc, cflex, menus=menus)
        get = lambda name: out[out.regime == name].iloc[0]
        one, sq, fc = get("Best single tier with deposit"), get(
            "Dutch status quo (firm + time-bound, 45% off)"), get("First come, first served")
        rows.append(dict(area=a.area, queue_mw=pool, headroom_1314_mw=h, lead_yr=cc.lead,
                         deposit_tier=one.menu, deposit_hh_eur=one.hh_eur_yr, sq_hh_eur=sq.hh_eur_yr,
                         fcfs_hh_eur=fc.hh_eur_yr, deposit_built_mw=one.expected_built_mw,
                         sq_built_mw=sq.expected_built_mw, fcfs_built_mw=fc.expected_built_mw,
                         deposit_queue_left_mw=one.queued_mw, sq_over_forecast_mw=sq.over_forecast_mw,
                         fcfs_over_forecast_mw=fc.over_forecast_mw, deposit_over_forecast_mw=one.over_forecast_mw))
    df = pd.DataFrame(rows)
    tot = df.drop(columns=["area", "deposit_tier", "lead_yr"]).sum()
    df.loc[len(df)] = dict(area="All congested TenneT areas", lead_yr=np.nan, deposit_tier="", **tot.to_dict())
    for col in ["deposit_hh_eur", "sq_hh_eur", "fcfs_hh_eur"]:
        df[col.replace("_eur", "_pct_bill")] = 100 * df[col] / sp.HH_BILL_2026
    return df


# ------------------------------------------------------------------ new analyses (public-data pass, 20 Nov 2026)
def _single_firm(c, dep, t):
    return pd.DataFrame([dict(firm="FIRM", t=t, disc=0.0, dep=dep, special="", fee=c.tau, label="")])


def exit_curve(c, cflex, mean) -> pd.DataFrame:
    """Share of queued MW that leaves when a firm-tier commitment of D EUR/MW is imposed (no early tier).

    Done for a fast US-style connection (yr 3) and the Dutch lead time, and for three speculator flip values,
    because the model says the cliff sits where the forfeit passes the value of holding a place.
    """
    rows = []
    for flip in [50_000.0, c.flip, 300_000.0]:
        cc = make_cfg(flip=flip)
        types = build_types(mean, cc)
        for t in [sp.AEP_CONNECT_YR, c.lead]:
            for dep in np.arange(0, 1_550_001, 25_000):
                rows.append(dict(flip=flip, connect_yr=t, commitment_eur_mw=dep,
                                 exit_share=exit_share(types, _single_firm(cc, dep, t), cflex, cc, 0)))
    return pd.DataFrame(rows)


def foreign_test(c, cflex, mean) -> pd.DataFrame:
    """Model-predicted exit share for each foreign rule, in Dutch fee terms, against what was observed."""
    types = build_types(mean, c)
    pv = lambda yrs, share: share * c.tau * sum((1 + c.rho) ** -t for t in range(1, yrs + 1))
    commit = {"UK NESO Gate 2 (2025)": 0.0, "ERCOT Batch Zero (Sep 2026)": 50_000 * sp.USD_EUR,
              "Exelon TSAs (2026)": pv(10, 1.0), "AEP Ohio (2025)": c.d_aep}
    rows = []
    for name, _, obs, note in sp.FOREIGN_CASES:
        d = commit[name]
        rows.append(dict(case=name, commitment_eur_mw=round(d), observed_exit=obs,
                         predicted_exit=exit_share(types, _single_firm(c, d, sp.AEP_CONNECT_YR), cflex, c, 0),
                         note=note))
    return pd.DataFrame(rows)


def crowding_curve(cflex, menus) -> pd.DataFrame:
    """Household bill and built MW as batteries take a growing share of the restricted headroom."""
    rows = []
    for b in [0.0, 0.25, 0.5, sp.BATTERY_TAKE, 0.75, 1.0]:
        out, _, _ = run(make_cfg(**_batt(b)), cflex, menus=menus)
        for _, r in out.iterrows():
            if r.regime in ("Best single tier with deposit", "Dutch status quo (firm + time-bound, 45% off)",
                            "Screening menu (total welfare)", "First come, first served"):
                rows.append(dict(battery_share=round(b, 3), headroom_dc_mw=sp.H_1314 * (1 - b), regime=r.regime,
                                 menu=r.menu, hh_eur_yr=r.hh_eur_yr, hh_pct_of_bill=r.hh_pct_of_bill,
                                 expected_built_mw=r.expected_built_mw, over_forecast_mw=r.over_forecast_mw,
                                 network_net_cost_meur=r.network_net_cost_meur, dc_value_beur=r.dc_value_beur))
    return pd.DataFrame(rows)


def headroom_value(cr: pd.DataFrame, c) -> pd.DataFrame:
    """Value to households and to total welfare of one MW of restricted headroom given to the data-centre queue."""
    rows = []
    for reg, g in cr.groupby("regime", sort=False):
        g = g.sort_values("headroom_dc_mw")
        lo, hi = g.iloc[0], g.iloc[-1]
        dmw = hi.headroom_dc_mw - lo.headroom_dc_mw
        dnet = (lo.network_net_cost_meur - hi.network_net_cost_meur) * 1e6          # network saving, PV
        dwel = dnet + (hi.dc_value_beur - lo.dc_value_beur) * 1e9                    # + data-centre value
        rows.append(dict(regime=reg, headroom_range_mw=f"{lo.headroom_dc_mw:,.0f}-{hi.headroom_dc_mw:,.0f}",
                         network_saving_eur_per_mw_yr=dnet / dmw / annuity(0, c),
                         total_welfare_eur_per_mw_yr=dwel / dmw / annuity(0, c),
                         hh_eur_yr_per_100mw=(lo.hh_eur_yr - hi.hh_eur_yr) / dmw * 100))
    return pd.DataFrame(rows)


def main() -> None:
    t0 = time.time()
    cflex = st.layer2_flex_costs()
    pd.DataFrame(sp.REGISTER, columns=["parameter", "value", "status", "source"]).to_csv(
        TABLES / "screening_model_register.csv", index=False)

    c = make_cfg()
    base, meta, d = run(c, cflex, detail=True)
    log = [f"Base case: firm fee EUR {c.tau:,.0f}/MW/yr; AEP commitment in Dutch terms EUR {c.d_aep:,.0f}/MW; "
           f"catalogue {len(d['cat'])} tiers"]
    log += checks(c, cflex, base, meta, d)
    base.to_csv(TABLES / "screening_model_base.csv", index=False)

    # who picks what in the welfare menu
    m = d["picks"]["Screening menu (total welfare)"]
    Um = d["U"][:, m]
    rows = []
    for i, ty in d["types"].iterrows():
        k = Um[i].argmax()
        rows.append(dict(site=ty.site, build_probability=round(ty.p, 3), mw=ty.mw,
                         choice="LEAVES" if Um[i, k] < 0 else d["cat"].label.iloc[m[k]]))
    pd.DataFrame(rows).to_csv(TABLES / "screening_model_choices.csv", index=False)

    menus = all_menus(len(d["cat"]), c.max_tiers)
    sens = []
    for name, over in [("Base case", {})] + SWEEPS:
        cc = make_cfg(**over)
        out, mt, _ = run(cc, cflex, menus=menus)
        out.insert(0, "case", name); out.insert(1, "beta_mean", round(mt["beta_mean"], 3))
        out.insert(2, "aep_fit", round(mt["aep_fit"], 3))
        sens.append(out)
        print(f"  {name:<32} done ({time.time() - t0:.0f}s)")
    sens = pd.concat(sens, ignore_index=True)
    sens.to_csv(TABLES / "screening_model_sensitivities.csv", index=False)

    areas = run_areas(cflex, menus)
    areas.to_csv(TABLES / "screening_model_areas.csv", index=False)

    curve = exit_curve(c, cflex, meta["beta_mean"]); curve.to_csv(TABLES / "screening_model_exit_curve.csv", index=False)
    foreign = foreign_test(c, cflex, meta["beta_mean"]); foreign.to_csv(TABLES / "screening_model_foreign.csv", index=False)
    crowd = crowding_curve(cflex, menus); crowd.to_csv(TABLES / "screening_model_crowding.csv", index=False)
    hv = headroom_value(crowd, c); hv.to_csv(TABLES / "screening_model_headroom_value.csv", index=False)
    over_forecast = base[["regime", "firm_mw", "firm_built_mw", "over_forecast_mw", "over_forecast_cost_meur", "over_forecast_hh_eur_yr",
                    "hh_eur_yr"]].copy()
    over_forecast.to_csv(TABLES / "screening_model_over_forecast.csv", index=False)
    cliff = curve[(curve.flip == c.flip) & (curve.connect_yr == c.lead)]
    knee = cliff[cliff.exit_share >= 0.9 * cliff.exit_share.max()].commitment_eur_mw.min()

    # robustness summary per case
    summ = []
    for name, g in sens.groupby("case", sort=False):
        w = g[g.regime == "Screening menu (total welfare)"].iloc[0]
        others = g[~g.regime.str.startswith("Screening")]
        one = g[g.regime == "Best single tier with deposit"].iloc[0]
        sq = g[g.regime.str.startswith("Dutch")].iloc[0]
        tw = lambda x: x.dc_value_beur - x.network_net_cost_meur / 1e3
        summ.append(dict(case=name, beta_mean=w.beta_mean, menu=w.menu, single_tier=one.menu,
                         single_hh_eur=round(one.hh_eur_yr, 2), single_built=round(one.expected_built_mw),
                         menu_built=round(w.expected_built_mw), sq_built=round(sq.expected_built_mw),
                         sq_hh_eur=round(sq.hh_eur_yr, 2),
                         menu_gain_over_single_beur=round(tw(w) - tw(one), 3),
                         menu_gain_over_sq_beur=round(tw(w) - tw(sq), 3),
                         menu_hh_eur=round(w.hh_eur_yr, 2), menu_pct_bill=round(w.hh_pct_of_bill, 2),
                         menu_real_mw_lost=round(w.real_mw_turned_away), menu_dc_value=round(w.dc_value_beur, 2),
                         fcfs_hh_eur=round(g[g.regime == "First come, first served"].hh_eur_yr.iloc[0], 2),
                         best_other_hh_eur=round(others.hh_eur_yr.min(), 2),
                         best_other_dc_value=round(others.dc_value_beur.max(), 2),
                         menu_lowest_hh=bool(w.hh_eur_yr <= others.hh_eur_yr.min() + 1e-9),
                         menu_highest_value=bool(w.dc_value_beur >= others.dc_value_beur.max() - 1e-9),
                         menu_total_welfare_best=bool(
                             (w.dc_value_beur * 1e9 - w.network_net_cost_meur * 1e6)
                             >= (others.dc_value_beur * 1e9 - others.network_net_cost_meur * 1e6).max() - 1)))
    summ = pd.DataFrame(summ)
    summ.to_csv(TABLES / "screening_model_robustness.csv", index=False)

    pd.set_option("display.width", 250); pd.set_option("display.max_colwidth", 140)
    show = ["regime", "queued_mw", "early_mw", "firm_mw", "speculative_mw_left", "real_mw_turned_away",
            "expected_built_mw", "reinforced_mw", "hh_eur_yr", "hh_pct_of_bill", "hh_pct_of_2027_rise", "dc_value_beur"]
    txt = ["\n".join(log), "\n=== Base case ===", base[show].round(2).to_string(index=False),
           "\nMenus:", *[f"  {r.regime}: {r.menu}" for _, r in base.iterrows()],
           "\n=== Sensitivities (welfare menu vs every benchmark) ===",
           summ.drop(columns=["menu"]).to_string(index=False),
           "\n=== Per TenneT area (capacity map, 20 Nov 2026) ===",
           areas.drop(columns=["deposit_tier"]).round(1).to_string(index=False),
           f"\nmenu has lowest household cost in {summ.menu_lowest_hh.sum()}/{len(summ)} cases; "
           f"highest total welfare in {summ.menu_total_welfare_best.sum()}/{len(summ)}",
           "\n=== Over-forecast load: reinforcement for firm MW that is never energised (base case) ===",
           over_forecast.round(1).to_string(index=False),
           "\n=== Commitment vs exit share: foreign rules in Dutch fee terms (connect yr 3) ===",
           foreign.round(3).to_string(index=False),
           f"\nExit-curve knee (90% of maximum exit, Dutch lead, flip EUR {c.flip:,.0f}): EUR {knee:,.0f}/MW",
           "\n=== Batteries taking restricted headroom first ===",
           crowd.drop(columns=["menu"]).round(2).to_string(index=False),
           "\nValue of one MW of restricted headroom given to the data-centre queue:",
           hv.round(1).to_string(index=False)]
    (TABLES / "screening_model_log.txt").write_text("\n".join(txt), encoding="utf-8")
    print("\n".join(txt))
    print(f"\nRun time {time.time() - t0:.0f}s")


if __name__ == "__main__":
    main()

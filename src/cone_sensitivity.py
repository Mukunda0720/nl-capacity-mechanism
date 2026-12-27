"""CONE sensitivity: new-OCGT investment cost +30% and +50% over the ERAA 2025 value (536 EUR/kW). Tier: Range.

Turbine prices have risen since the ERAA 2025 inputs were set, so the published CONE may be low. For each multiplier
we report gross and net CONE, the CONE/VoLL ratio in hours (the economic reliability standard arithmetic of ACER
Decision 23/2020 in its simplest form), and the cost of the compliant baseline policy (90% of MVZ high at T-4, top-up
to MVZ high, sloped demand curve, new short-lead resources at T-1) in both volume cases and at both ends of the bid
rule. VoLL is held at ACM's 68,887 EUR/MWh, which may also have risen.

Run: python -m src.cone_sensitivity
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from src import checkpoint2_v3 as c2
from src import cisaf_v3 as cv
from src import procurement as pr
from src import procurement_review as rv

SCALES = (1.0, 1.3, 1.5)
ACER_NL_OCGT_CAPEX = pr.ACER_NL_CAPEX
POLICY = "MVZ high target, 90.0% at T-4, top-up to MVZ high"


def table(gaps: np.ndarray) -> pd.DataFrame:
    s_r3 = c2.household_share()
    rows = []
    for k in SCALES:
        g = pr.gross_cone(k)
        for rule, r in c2.BID_RULES.items():
            m = pr.Market(pricing="sloped", r_exist=r, capex_scale=k)
            nc = pr.net_cone(m)
            for case in pr.CASES:
                v = pr.target_volume(gaps, case, m)
                v_h = float(pr.target_volume(np.zeros(1), case, m)[0])
                out = cv.run_policy(cv.BASE_SHARE * v_h, v, v_h, m, "MVZ high")
                rows.append(dict(capex_scale=k, capex_eur_per_kw=pr.OCGT_CAPEX * k, gross_cone=g, net_cone=nc,
                                 hours_gross=g * 1e3 / pr.VOLL, hours_net=nc * 1e3 / pr.VOLL, bid_rule=rule,
                                 case=case, policy=POLICY, total=out["total"],
                                 hh_total_r3=c2.per_household(out["total"], s_r3)))
    df = pd.DataFrame(rows)
    base = df[df.capex_scale == 1.0].set_index(["bid_rule", "case"]).total
    df["change_vs_base"] = df.total - df.join(base, on=["bid_rule", "case"], rsuffix="_b").total_b
    return df


def dutch_cone_table() -> pd.DataFrame:
    """DY2029-30 Only-NL (1-yr cap & multi-year backstop) and Coordinated auction costs under ERAA EU vs consistent ACER NL CONE."""
    from src import design_direction as dd
    cases = (
        ("ERAA 2025 EU", "eraa", 1.0),
        ("ERAA 2025 +30%", "eraa", 1.3),
        ("ERAA 2025 +50%", "eraa", 1.5),
        ("ACER NL OCGT (consistent: 956.41, FOM 31.39, WACC 3.53%, 30yr)", "acer_nl", 1.0),
    )
    rows = []
    for label, cone_src, k in cases:
        g_cone = pr.gross_cone(k, cone_src)
        capex_kw = (pr.ACER_NL_CAPEX if cone_src == "acer_nl" else pr.OCGT_CAPEX) * k
        fom_kw = pr.ACER_NL_FOM if cone_src == "acer_nl" else pr.OCGT_FOM
        wacc = pr.ACER_NL_WACC if cone_src == "acer_nl" else pr.WACC
        life = pr.ACER_NL_LIFE if cone_src == "acer_nl" else pr.OCGT_LIFE
        for rule, r in c2.BID_RULES.items():
            m = pr.Market(r_exist=r, capex_scale=k, cone_source=cone_src)
            n_cone = pr.net_cone(m)
            p_cap = n_cone * m.cap_factor
            v_nl = float(pr.target_volume(np.zeros(1), "only NL", m)[0])
            v_co = float(pr.target_volume(np.zeros(1), "coordinated", m)[0])
            nl_1yr_clear = float(dd.auction(np.array([v_nl]), m, dd.IPC_BASE, "clear", mothball=pr.MOTHBALL, y1_new_cap_gw=0.0)["total"][0])
            nl_my_clear = float(dd.auction(np.array([v_nl]), m, dd.IPC_BASE, "clear", mothball=pr.MOTHBALL, y1_new_cap_gw=np.inf)["total"][0])
            co_clear = float(dd.auction(np.array([v_co]), m, dd.IPC_BASE, "clear", mothball=pr.MOTHBALL, y1_new_cap_gw=0.0)["total"][0])
            co_shaded = float(dd.auction(np.array([v_co]), m, dd.IPC_BASE, "shaded", mothball=pr.MOTHBALL, y1_new_cap_gw=0.0)["total"][0])
            co_cost = float(dd.auction(np.array([v_co]), m, dd.IPC_BASE, "cost", mothball=pr.MOTHBALL, y1_new_cap_gw=0.0)["total"][0])
            rows.append(dict(
                source=label,
                cone_source=cone_src,
                capex_scale=k,
                capex_eur_per_kw=capex_kw,
                fom_eur_per_kw_yr=fom_kw,
                wacc=wacc,
                life_yr=life,
                gross_cone_keur_mw=g_cone,
                net_cone_keur_mw=n_cone,
                global_cap_keur_mw=p_cap,
                hours_gross=g_cone * 1e3 / pr.VOLL,
                hours_net=n_cone * 1e3 / pr.VOLL,
                bid_rule=rule,
                only_nl_clear_1yr_cap_meur=nl_1yr_clear,
                only_nl_clear_multiyear_meur=nl_my_clear,
                coordinated_clear_meur=co_clear,
                coordinated_shaded_meur=co_shaded,
                coordinated_cost_meur=co_cost,
            ))
    return pd.DataFrame(rows)


def main() -> None:
    pd.set_option("display.width", 250)
    df = table(pr.load_gaps())
    df.to_csv(pr.RESULTS / "v3_cone_sensitivity.csv", index=False)
    print(df.round(3).to_string(index=False))
    nl = dutch_cone_table()
    nl.to_csv(pr.RESULTS / "dutch_cone_sensitivity.csv", index=False)
    print(nl.round(2).to_string(index=False))


if __name__ == "__main__":
    main()

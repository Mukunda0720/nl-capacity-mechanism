"""Four charts for the Checkpoint 3 memo (C1 to C4). Reads results/ only. Run: python report/make_cp3_figures.py"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import make_figures as mf  # noqa: E402  (style, colours, save)

plt = mf.plt
RES = mf.RES
RULE_COL = {"default": mf.BLUE, "Belgian-calibrated": mf.ORANGE}
RULE_LAB = {"default": "Default bid rule (r = 0.5)", "Belgian-calibrated": "Belgian-calibrated (r = 0.28)"}


def c1() -> None:
    d = pd.read_csv(RES / "v3_c3_reservation.csv")
    d = d[(d.e == 0) & (d.design == "sloped") & (d.case == "coordinated")].set_index("bid_rule")
    d["remainder"] = d.saving - d.over_forecast_pf - d.segmentation      # = -(C_2 - PF_2)
    parts = [("over_forecast_pf", "Over-forecast (bias)", mf.VERMILLION), ("segmentation", "Two auctions (segmentation)", mf.SKY),
             ("remainder", "Remainder (buying under uncertainty)", mf.GREY)]
    fig, ax = plt.subplots(figsize=(7.2, 3.2))
    rules = ["default", "Belgian-calibrated"]
    for i, rule in enumerate(rules):
        left_pos, left_neg = 0.0, 0.0
        for col, lab, c in parts:
            v = float(d.loc[rule, col])
            if v >= 0:
                ax.barh(i, v, left=left_pos, color=c, height=0.5, edgecolor="white", linewidth=2, label=lab if i == 0 else None)
                left_pos += v
            else:
                ax.barh(i, v, left=left_neg, color=c, height=0.5, edgecolor="white", linewidth=2, label=lab if i == 0 else None)
                left_neg += v
        ax.annotate(f"saving {d.loc[rule, 'saving']:.0f}", (left_pos, i), xytext=(6, 0), textcoords="offset points",
                    va="center", fontsize=9, color=mf.INK)
    ax.set_yticks(range(len(rules)), [RULE_LAB[r] for r in rules])
    ax.invert_yaxis()
    ax.set_xlabel("EUR M per year, coordinated case, sloped design")
    ax.set_xlim(0, 270)
    ax.legend(loc="lower right", fontsize=8.5)
    mf.save(fig, "fig_cp3_c1_value_of_information")


def c2() -> None:
    d = pd.read_csv(RES / "v3_c2_firmness.csv")
    d = d[(d.design == "sloped") & (d.case == "coordinated")]
    nl = chr(10)
    pick = [("V1 bring your own firmness", 1.0, "V1 own firm capacity" + nl + "(all new sites)"),
            ("V2 adequacy-only interruptible contract (proposal)", 1.0,
             "V2 interruptible contract" + nl + "(proposal, all new sites)"),
            ("V3 existing backup counts", 0.5, "V3 existing backup" + nl + "(0.5 GW derated)")]
    bars = [("consumer_saving_cisaf", "Consumer cost saving", mf.GREEN), ("dc_cost", "Cost borne by data centres", mf.VERMILLION),
            ("system_saving_cisaf", "System resource cost saving", mf.BLUE)]
    fig, ax = plt.subplots(figsize=(7.2, 3.6))
    w = 0.26
    for i, (v, lvl, lab) in enumerate(pick):
        s = d[(d.variant == v) & (d.level == lvl)].set_index("bid_rule")
        for j, (col, blab, c) in enumerate(bars):
            lo, hi = sorted([float(s.loc["default", col]), float(s.loc["Belgian-calibrated", col])])
            x = i + (j - 1) * w
            ax.bar(x, hi, w, color=c, alpha=0.5 if hi != lo else 1.0, label=blab if i == 0 else None)
            ax.bar(x, lo, w, color=c)
            txt = f"{lo:.0f}" if round(lo) == round(hi) else f"{lo:.0f} to {hi:.0f}"
            ax.annotate(txt, (x, hi), xytext=(0, 3), textcoords="offset points", ha="center", fontsize=8)
    ax.set_xticks(range(len(pick)), [p[2] for p in pick], fontsize=8.5)
    ax.set_ylabel("EUR M per year")
    ax.set_title("Against the CISAF-compliant baseline, coordinated case, both bid-rule ends (light = range)", fontsize=9, loc="left")
    ax.legend(loc="upper right", fontsize=8)
    ax.set_ylim(0, 62)
    mf.save(fig, "fig_cp3_c2_firmness")


def c3() -> None:
    d = pd.read_csv(RES / "v3_c3_reservation.csv")
    d = d[(d.design == "sloped") & (d.case == "coordinated")].sort_values("e")
    fig, ax = plt.subplots(figsize=(7.2, 3.4))
    for rule, g in d.groupby("bid_rule"):
        ax.plot(g.e * 100, g.over_cost, "-o", color=RULE_COL[rule], lw=2, ms=6, label=RULE_LAB[rule])
        for x, y in zip(g.e * 100, g.over_cost):
            ax.annotate(f"{y:.0f}", (x, y), xytext=(0, 7), textcoords="offset points", ha="center", fontsize=8.5)
    ax.axvline(57, color=mf.GREY, lw=1, ls="--")
    ax.annotate("AEP Ohio: 57% of\nrequested MW left", (57, 120), xytext=(4, 0), textcoords="offset points", fontsize=8.5)
    ax.axvline(-42, color=mf.GREY, lw=1, ls=":")
    ax.annotate("Counterpoint: forecast\nrises (85% / 60%)", (-42, 120), xytext=(4, 0), textcoords="offset points", fontsize=8.5)
    ax.set_xlabel("Share of the queued new-site MW behind MVZ high that leaves (%)")
    ax.set_ylabel("Over-forecast cost (EUR M per year)")
    ax.set_ylim(0, 240)
    ax.legend(loc="lower left", fontsize=8.5)
    mf.save(fig, "fig_cp3_c3_reservation")


def c4() -> None:
    d = pd.read_csv(RES / "v3_c4_scans.csv")
    d = d[d.scan == "demand scale"]
    fig, ax = plt.subplots(figsize=(7.2, 3.4))
    ax.plot(d.dc_2030_p50, d.share_coord_need * 100, "-o", color=mf.BLUE, lw=2, ms=5, label="Coordinated need returns")
    ax.plot(d.dc_2030_p50, d.share_reach_mvz_high * 100, "-s", color=mf.VERMILLION, lw=2, ms=5, label="Demand reaches MVZ high (20.0 TWh)")
    bt = pd.read_csv(RES / "v3_backtest_corrected.csv")
    x_bt = float(bt[bt.correction == "mean"].dc_2030_p50.iat[0])
    ax.axvline(x_bt, color=mf.GREY, lw=1, ls="--")
    ax.annotate(f"Back-test-corrected\nmedian {x_bt:.1f} TWh", (x_bt, 92), xytext=(4, 0), textcoords="offset points", fontsize=8.5)
    x0 = float(d.dc_2030_p50.iat[0])
    ax.axvline(x0, color=mf.GREY, lw=1, ls=":")
    ax.annotate(f"Model median\n{x0:.1f} TWh", (x0, 70), xytext=(4, 0), textcoords="offset points", fontsize=8.5)
    ax.set_xlabel("Median data-centre use in 2030 (TWh), all draws scaled together")
    ax.set_ylabel("Share of draws (%)")
    ax.set_ylim(0, 105)
    ax.legend(loc="center right", fontsize=8.5)
    mf.save(fig, "fig_cp3_c4_flip_demand")


def cisaf() -> None:
    """Compliant policies against the reference: T-4 and T-1 cost at the default bid rule, Belgian-calibrated total
    as a marker."""
    d = pd.read_csv(RES / "v3_cisaf_policies.csv")
    d = d[(d.design == "sloped") & d.t1_new]
    names = [("Buy MVZ high at T-4 (100%, not compliant)", "Reference: 100% at T-4" + chr(10) + "(not compliant)"),
             ("MVZ high target, 90.0% at T-4, top-up to MVZ high", "Baseline: 90% at T-4," + chr(10) + "top-up to MVZ high"),
             ("MVZ high target, 90.0% at T-4, top-up to the evidence", "90% at T-4," + chr(10) + "top-up to the evidence"),
             ("Best compliant T-4 share, top-up to the evidence", "Best share in the band," + chr(10) + "top-up to the evidence")]
    fig, axes = plt.subplots(1, 2, figsize=(7.8, 3.7), sharey=True)
    for ax, case in zip(axes, ("coordinated", "only NL")):
        g = d[d.case == case]
        y = np.arange(len(names))
        for i, (pol, _) in enumerate(names):
            a = g[(g.policy == pol) & (g.bid_rule == "default")].iloc[0]
            b = g[(g.policy == pol) & (g.bid_rule == "Belgian-calibrated")].iloc[0]
            ax.barh(i, a.t4_cost, color=mf.BLUE, height=0.55, label="T-4 cost (default bids)" if i == 0 else None)
            ax.barh(i, a.t1_cost, left=a.t4_cost, color=mf.SKY, height=0.55, edgecolor="white", linewidth=2,
                    label="T-1 cost (default bids)" if i == 0 else None)
            ax.plot(b.total, i, "D", color=mf.ORANGE, ms=7, markeredgecolor="white",
                    label="Total, Belgian-calibrated bids" if i == 0 else None)
            txt = f"{a.total:,.0f}" if round(a.total) == round(b.total) else f"{a.total:,.0f} to {b.total:,.0f}"
            ax.annotate(txt, (max(a.total, b.total), i), xytext=(8, 0), textcoords="offset points", va="center",
                        fontsize=8, color=mf.INK)
        ax.set_yticks(y, [n[1] for n in names], fontsize=8)
        ax.set_title("Coordinated" if case == "coordinated" else "Only NL", fontsize=9.5, loc="left")
        ax.set_xlabel("Expected cost (EUR M per year)")
        ax.set_xlim(0, 1450)
        ax.grid(axis="y", visible=False)
    axes[0].invert_yaxis()
    h, lab = axes[0].get_legend_handles_labels()
    fig.legend(h, lab, loc="lower center", ncol=3, fontsize=8, frameon=False)
    fig.tight_layout(rect=(0, 0.08, 1, 1))
    mf.save(fig, "fig_5_9_cisaf")


def trigger() -> None:
    """The CBS trigger for the brief: CBS 2018 to 2025, model fan, back-test-corrected band, trigger band, MVZ high."""
    from src.backtest_demand import CBS_GWH
    fan = pd.read_csv(RES / "dash_dc_fan.csv")
    fan = fan[(fan.view == "visible") & (fan.year <= 2030)]
    paths = pd.read_csv(RES / "dash_mvz_paths.csv")
    hi = paths[(paths.scenario == "high") & (paths.year <= 2030)]
    trig = pd.read_csv(RES / "v3_cbs_trigger.csv")
    t = trig[(trig.year.astype(str) == "2030") & (trig.basis == "growth")].set_index("ict_share").cbs_trigger_twh
    lo_t, hi_t = float(t.loc[0.25]), float(t.loc[0.0])
    bt = pd.read_csv(RES / "v3_backtest_corrected.csv").set_index("correction").loc["mean"]
    c10, c50, c90 = (float(bt[f"dc_2030_p{k}"]) for k in (10, 50, 90))
    fig, ax = plt.subplots(figsize=(7.4, 3.3))
    ax.fill_between([2029, 2030.7], lo_t, hi_t, color=VERM_FILL, lw=0, zorder=0)
    ax.annotate("", xy=(2029, (lo_t + hi_t) / 2), xytext=(2024.5, (lo_t + hi_t) / 2),
                arrowprops=dict(arrowstyle="->", color=mf.VERMILLION, lw=1))
    ax.text(2018.1, (lo_t + hi_t) / 2, f"2030 trigger: the Dutch need returns above {lo_t:.1f} (ICT 25%)"
            + chr(10) + f"to {hi_t:.1f} TWh (ICT 0%) in TenneT's coordinated run", va="center", ha="left", fontsize=8,
            color=mf.VERMILLION)
    ax.fill_between(fan.year, fan.p10, fan.p90, color=mf.SKY, alpha=0.35, lw=0, label="Model P10 to P90")
    ax.plot(fan.year, fan.p50, color=mf.BLUE, lw=2.2, label="Model P50 (visible routes)")
    ax.errorbar([2030.25], [c50], yerr=[[c50 - c10], [c90 - c50]], fmt="D", color=mf.BLUE, mfc="white", ms=6,
                elinewidth=5, ecolor=mf.SKY, capsize=0, label="Back-test-corrected 2030," + chr(10) + "P50 and P10 to P90")
    ax.plot(hi.year, hi.twh, ":", marker="^", color=mf.MVZ_HIGH, ms=6, lw=1.2,
            label="MVZ high growth on the CBS 2025 base" + chr(10) + "(published 2028 and 2030, lines between)")
    ys = sorted(y for y in CBS_GWH if 2018 <= y <= 2025)
    ax.plot(ys, [CBS_GWH[y] / 1000 for y in ys], "o", color=mf.INK, ms=5, label="CBS measured")
    ax.set_xlim(2017.6, 2030.7)
    ax.set_ylim(0, 21.5)
    ax.set_xticks(range(2018, 2031, 2))
    ax.set_ylabel("Data-centre use (TWh a year)")
    ax.legend(loc="upper left", fontsize=7.5, ncol=2, columnspacing=1.2)
    fig.tight_layout()
    mf.save(fig, "fig_brief_trigger")


VERM_FILL = (213 / 255, 94 / 255, 0, 0.16)


if __name__ == "__main__":
    c1(); c2(); c3(); c4(); cisaf(); trigger()

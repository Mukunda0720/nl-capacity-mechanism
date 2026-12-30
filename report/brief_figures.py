"""Figures for the three-page brief (report/brief.md). Reads results/ only.

Drawn at the size they are printed, so the text in a figure is as large as it looks here.
Run: python report/brief_figures.py
"""
from __future__ import annotations

import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import matplotlib.ticker  # noqa: E402
import pandas as pd  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from src.backtest_demand import CBS_GWH  # noqa: E402
from src.volume import CBS_2025_TWH  # noqa: E402

OUT = ROOT / "report" / "figures"
RES = ROOT / "results"

NAVY, BLUE, LIGHT_BLUE = "#0C2340", "#0072B2", "#B9D9EC"
TRIGGER, TRIGGER_FILL = "#C24E00", "#F7DCC8"
GREEN, GREY, LIGHT_GREY, INK = "#00795A", "#6B7280", "#D5DAE0", "#1F2937"

COORD_NEED_GW = 0.4                 # MVZ 2026, coordinated run, 2030 high demand
PBL_2030 = (8.1, 15.6, 19.4)        # PBL KEV 2026, p. 112 (56 [29 to 70] PJ)
CLEAR_SWEEP = (343, 686)            # pay-as-cleared, coordinated, over the closing-gas income sweep (tests/numbers.yaml)
CABINET_COST = (300, 600)           # Letter to parliament, 19 June 2026, PDF p. 9, EUR M a year

STYLE = {
    "font.family": "sans-serif", "font.sans-serif": ["Arial", "DejaVu Sans"], "font.size": 8.5,
    "axes.edgecolor": GREY, "axes.labelcolor": INK, "axes.linewidth": 0.6, "text.color": INK,
    "xtick.color": INK, "ytick.color": INK, "xtick.major.width": 0.6, "ytick.major.width": 0.6,
    "axes.spines.top": False, "axes.spines.right": False, "axes.axisbelow": True,
    "grid.color": "#E9ECEF", "grid.linewidth": 0.7, "legend.frameon": False,
}
WIDTH = 6.75  # inches, the text width of the brief


def save(fig, name: str) -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    fig.savefig(OUT / f"{name}.png", dpi=300)
    plt.close(fig)
    print("wrote", name)


def _triggers() -> tuple[float, float]:
    t = pd.read_csv(RES / "v3_cbs_trigger.csv")
    t = t[(t.year.astype(str) == "2030") & (t.basis == "growth")].set_index("ict_share").cbs_trigger_twh
    return float(t.loc[0.25]), float(t.loc[0.0])


def _mvz_high() -> pd.DataFrame:
    p = pd.read_csv(RES / "dash_mvz_paths.csv")
    return p[(p.scenario == "high") & (p.year <= 2030)].sort_values("year")


def trigger() -> None:
    """Measured use and the model path on the left, the 2030 estimates on the right, one trigger band across both."""
    lo_t, hi_t = _triggers()
    fan = pd.read_csv(RES / "dash_dc_fan.csv")
    fan = fan[(fan["view"] == "visible") & (fan.year <= 2030)]
    bt = pd.read_csv(RES / "v3_backtest_corrected.csv").set_index("correction")
    hi = _mvz_high()

    fig, (ax, bx) = plt.subplots(1, 2, figsize=(WIDTH, 2.75), sharey=True, layout="constrained",
                                 gridspec_kw={"width_ratios": [1.25, 1]})
    for a in (ax, bx):
        a.axhspan(lo_t, hi_t, color=TRIGGER_FILL, lw=0, zorder=0)
        a.grid(axis="y")
        a.tick_params(length=0)
    ax.text(2017.7, (lo_t + hi_t) / 2, f"Trigger range for 2030:\n{lo_t:.1f} to {hi_t:.1f} TWh", va="center", color=TRIGGER,
            fontweight="bold")
    ys = [y for y in sorted(CBS_GWH) if 2018 <= y <= 2025]
    ax.plot(ys, [CBS_GWH[y] / 1000 for y in ys], "-o", color=INK, ms=4, lw=1.2)
    ax.text(2021.4, 1.7, "Measured by CBS", color=INK)
    ax.annotate(f"{CBS_2025_TWH:.1f}", (2025, CBS_2025_TWH), xytext=(0, 6), textcoords="offset points", ha="center",
                fontweight="bold")
    ax.fill_between(fan.year, fan.p10, fan.p90, color=LIGHT_BLUE, lw=0)
    ax.plot(fan.year, fan.p50, color=BLUE, lw=2)
    ax.text(2030, 5.6, "Our floor", color=BLUE, ha="right")
    ax.plot(hi.year, hi.twh, ":", marker="^", color=GREY, ms=4.5, lw=1.2)
    ax.text(2029.0, 17.0, "TenneT high", color=GREY, ha="right")
    ax.set_xlim(2017.4, 2030.5)
    ax.set_ylim(0, 21)
    ax.set_xticks(range(2018, 2031, 2))
    ax.set_yticks([0, 5, 10, 15, 20])
    ax.set_ylabel("Data-centre use, TWh a year")

    m, c = bt.loc["model as published"], bt.loc["mean"]
    rows = [("Our floor", m.dc_2030_p10, m.dc_2030_p50, m.dc_2030_p90, BLUE),
            ("Our floor,\ncorrected", c.dc_2030_p10, c.dc_2030_p50, c.dc_2030_p90, BLUE),
            ("PBL", *PBL_2030, GREEN),
            ("TenneT\nhigh", None, float(hi.twh.iloc[-1]), None, GREY)]
    for i, (_, lo, mid, up, col) in enumerate(rows):
        if lo is not None:
            bx.plot([i, i], [lo, up], color=col, lw=5, alpha=0.35, solid_capstyle="butt")
        bx.plot(i, mid, "o" if lo is not None else "^", color=col, ms=6)
        bx.annotate(f"{mid:.1f}", (i, mid), xytext=(7, 0), textcoords="offset points", va="center", fontweight="bold",
                    color=col)
    bx.set_xticks(range(len(rows)), [r[0] for r in rows])
    bx.set_xlim(-0.5, len(rows) - 0.35)
    ax.set_title("Use so far and paths to 2030", loc="left", fontsize=8.5, color=GREY)
    bx.set_title("Estimates for 2030", loc="left", fontsize=8.5, color=GREY)
    save(fig, "fig_brief_trigger")


def steps() -> None:
    """How the trigger follows from the published numbers, as a step chart."""
    lo_t, hi_t = _triggers()
    top = float(_mvz_high().twh.iloc[-1])
    need = COORD_NEED_GW * 8.76
    assert abs(top - need - hi_t) < 0.01, "the steps must add up to the trigger"
    bars = [("Measured\nin 2025", 0, CBS_2025_TWH, NAVY, f"{CBS_2025_TWH:.1f}"),
            ("Growth to 2030,\nTenneT high", CBS_2025_TWH, top, GREY, f"+{top - CBS_2025_TWH:.1f}"),
            ("Load equal to the\n0.4 GW need", hi_t, top, BLUE, f"\u2212{need:.1f}"),
            ("Trigger if all growth\nis data centres", 0, hi_t, TRIGGER, f"{hi_t:.1f}"),
            ("If a quarter of the\ngrowth is other ICT", lo_t, hi_t, BLUE, f"\u2212{hi_t - lo_t:.1f}"),
            ("Trigger if a\nquarter is ICT", 0, lo_t, TRIGGER, f"{lo_t:.1f}")]
    ends = [CBS_2025_TWH, top, hi_t, hi_t, lo_t]
    fig, ax = plt.subplots(figsize=(WIDTH, 2.35), layout="constrained")
    for i, (_, lo, up, col, lab) in enumerate(bars):
        ax.bar(i, up - lo, bottom=lo, color=col, width=0.62)
        ax.text(i, up + 0.35, lab, ha="center", va="bottom", fontweight="bold", color=col)
    for i, e in enumerate(ends):
        ax.plot([i + 0.31, i + 0.69], [e, e], color=GREY, lw=0.8)
    ax.set_xticks(range(len(bars)), [b[0] for b in bars], fontsize=8)
    ax.tick_params(length=0)
    ax.set_ylim(0, 20)
    ax.set_yticks([0, 5, 10, 15, 20])
    ax.set_ylabel("TWh a year")
    ax.grid(axis="y")
    save(fig, "fig_brief_steps")


def cost() -> None:
    """Yearly auction cost by pricing rule, with the cabinet's range as the outside check."""
    d = pd.read_csv(RES / "dd_costs.csv")
    d = d[(d.ipc == 30) & (d.mothball == 0.3)]

    def bid(case, regime):
        x = d[(d.case == case) & (d.y1_regime == regime) & d.bids.isin(["cost", "shaded"])].cost_mvz_high
        return float(x.min()), float(x.max())

    def clear(case, regime):
        return float(d[(d.case == case) & (d.y1_regime == regime) & (d.bids == "clear")].cost_mvz_high.iloc[0])

    one, multi = "1yr_non_bankable", "multiyear_backstop"
    groups = [("All of Europe\nadds capacity", bid("coordinated", one), clear("coordinated", one)),
              ("Only NL, one-year\ncontracts (1.64 GW short)", bid("only NL", one), clear("only NL", one)),
              ("Only NL, new plants\ncan win contracts", bid("only NL", multi), clear("only NL", multi))]
    fig, ax = plt.subplots(figsize=(WIDTH, 2.35), layout="constrained")
    ax.axvspan(*CABINET_COST, color="#E6E9ED", lw=0, zorder=0)
    ax.text(sum(CABINET_COST) / 2, -0.72, "Cabinet estimate, 300 to 600", ha="center", va="center", color=GREY, fontsize=8)
    ax.plot(CLEAR_SWEEP, [0.2, 0.2], color=TRIGGER, lw=1.4)
    for i, (_, (lo, up), pc) in enumerate(groups):
        ax.plot([lo, up], [i - 0.17] * 2, color=BLUE, lw=8, solid_capstyle="butt")
        ax.text(lo - 14, i - 0.17, f"{lo:,.0f}", ha="right", va="center", color=BLUE, fontweight="bold")
        ax.text(up + 14, i - 0.17, f"{up:,.0f}", ha="left", va="center", color=BLUE, fontweight="bold")
        ax.plot(pc, i + 0.2, "D", color=TRIGGER, ms=6)
        ax.text((CLEAR_SWEEP[1] + 14) if i == 0 else pc + 26, i + 0.2, f"{pc:,.0f}" + (" (343 to 686)" if i == 0 else ""), ha="left", va="center", color=TRIGGER, fontweight="bold")
    ax.plot([], [], color=BLUE, lw=8, label="Pay-as-bid, from cost-based to high bids")
    ax.plot([], [], "D", color=TRIGGER, ms=6, ls="", label="Pay-as-cleared")
    ax.legend(loc="upper right", fontsize=8, handlelength=1.6, borderaxespad=0)
    ax.set_yticks(range(3), [g[0] for g in groups])
    ax.set_ylim(2.55, -1.0)
    ax.set_xlim(0, 1650)
    ax.xaxis.set_major_formatter(matplotlib.ticker.StrMethodFormatter("{x:,.0f}"))
    ax.tick_params(length=0)
    ax.grid(axis="x")
    ax.spines["left"].set_visible(False)
    ax.set_xlabel("Auction cost, EUR million a year")
    save(fig, "fig_brief_cost")


def shares() -> None:
    """Household share of electricity use against the share of the cost."""
    s = pd.read_csv(RES / "dd_household_shares.csv").set_index("rule").household_share
    rows = [("Share of\nelectricity use", s["Energy share"], GREY),
            ("Share of cost,\ndraft tariff windows", s["R3 ACM windows (sensitivity)"], BLUE),
            ("Share of cost,\nscarcest hours", s["Planned: 90% on R2 combined, 10% per kWh"], NAVY)]
    fig, ax = plt.subplots(figsize=(WIDTH * 0.485, 1.45), layout="constrained")
    for i, (_, v, col) in enumerate(rows):
        ax.barh(i, v * 100, color=col, height=0.6)
        ax.text(v * 100 + 0.6, i, f"{v:.0%}", va="center", fontweight="bold", color=col)
    ax.set_yticks(range(3), [r[0] for r in rows], fontsize=8)
    ax.invert_yaxis()
    ax.set_xlim(0, 32)
    ax.set_xticks([0, 10, 20, 30], ["0%", "10%", "20%", "30%"])
    ax.tick_params(length=0)
    ax.grid(axis="x")
    save(fig, "fig_brief_shares")


def hours() -> None:
    """How shortage hours spread over TenneT's 360 simulated years, 2030 high demand, before capacity is added."""
    r = pd.read_csv(RES / "shortage_hours_spread.csv").set_index("run_id").loc["2030_high"]
    vals = [("None", r.share_zero, LIGHT_GREY), ("1 to 4", 1 - r.share_zero - r.share_gt_4h, LIGHT_BLUE),
            ("5 to 30", r.share_gt_4h - r.share_gt_30h, BLUE), ("Over 30", r.share_gt_30h, NAVY)]
    fig, ax = plt.subplots(figsize=(WIDTH * 0.485, 1.45), layout="constrained")
    for i, (_, v, col) in enumerate(vals):
        ax.bar(i, v * 100, color=col, width=0.66)
        ax.text(i, v * 100 + 1.5, f"{v:.0%}", ha="center", fontweight="bold")
    ax.set_xticks(range(4), [v[0] for v in vals])
    ax.set_xlabel("Shortage hours in the year")
    ax.set_ylabel("Simulated years")
    ax.set_ylim(0, 63)
    ax.set_yticks([0, 20, 40, 60], ["0%", "20%", "40%", "60%"])
    ax.tick_params(length=0)
    ax.grid(axis="y")
    save(fig, "fig_brief_hours")


def main() -> None:
    with plt.rc_context(STYLE):
        trigger()
        steps()
        cost()
        shares()
        hours()


if __name__ == "__main__":
    main()

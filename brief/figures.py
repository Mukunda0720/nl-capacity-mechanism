"""Figures of the policy brief (brief/figures/). Reads results/ only.

Run: python brief/figures.py
"""
from __future__ import annotations

import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.patches as patches  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402
import matplotlib.ticker  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from src.backtest_demand import CBS_GWH  # noqa: E402
from src.volume import CBS_2025_TWH  # noqa: E402

OUT = ROOT / "brief" / "figures"
RES = ROOT / "results"

# Cohesive TU Delft / TenneT executive-brief palette
NAVY = "#0C2340"
BLUE = "#0072B2"
AMBER = "#D97706"
AMBER_DARK = "#B45309"
CORAL = "#C0392B"
EMERALD = "#0E7C66"
SLATE = "#5B6470"
INK = "#1B2430"

# Derived soft fills and hairlines
LIGHT_BLUE = "#CFE5F5"
SOFT_BLUE = "#EBF5FC"
STEP_BLUE = "#D6EAF8"
SOFT_AMBER = "#FEF3D6"
SOFT_CORAL = "#FCEAE8"
SOFT_EMERALD = "#E5F5F0"
SOFT_SLATE = "#EEF2F6"
LIGHT_SLATE = "#CBD5E1"
GRID_COL = "#E8ECF0"
BORDER_COL = "#D5DCE4"

# Published benchmark constants (documented in tests/numbers.yaml & brief_figures.py)
COORD_NEED_GW = 0.4              # MVZ 2026, coordinated run, 2030 high demand
PBL_2030 = (8.1, 15.6, 19.4)     # PBL KEV 2026, p. 112 (56 [29 to 70] PJ)
CLEAR_SWEEP = (343.0, 686.0)     # Pay-as-cleared, coordinated, closing-gas income sweep
CABINET_COST = (300.0, 600.0)    # Letter to parliament, 19 June 2026, PDF p. 9, EUR M/yr

STYLE = {
    "font.family": "sans-serif",
    "font.sans-serif": ["Arial", "DejaVu Sans"],
    "font.size": 10.0,
    "axes.edgecolor": BORDER_COL,
    "axes.labelcolor": INK,
    "axes.linewidth": 0.75,
    "text.color": INK,
    "xtick.color": INK,
    "ytick.color": INK,
    "xtick.major.width": 0.6,
    "ytick.major.width": 0.6,
    "axes.spines.top": False,
    "axes.spines.right": False,
    "axes.axisbelow": True,
    "axes.facecolor": "#FFFFFF",
    "figure.facecolor": "#FFFFFF",
    "grid.color": GRID_COL,
    "grid.linewidth": 0.75,
    "legend.frameon": False,
}


def save(fig: plt.Figure, name: str) -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    path = OUT / f"{name}.png"
    fig.savefig(path, dpi=300, facecolor="#FFFFFF")
    w, h = fig.get_size_inches()
    plt.close(fig)
    print(f"wrote {path.name} ({w:.2f} x {h:.2f} in, aspect {w / h:.2f}:1)")


def _triggers() -> tuple[float, float]:
    t = pd.read_csv(RES / "v3_cbs_trigger.csv")
    t = t[(t.year.astype(str) == "2030") & (t.basis == "growth")].set_index("ict_share").cbs_trigger_twh
    return float(t.loc[0.25]), float(t.loc[0.0])


def _mvz_high() -> pd.DataFrame:
    p = pd.read_csv(RES / "dash_mvz_paths.csv")
    return p[(p.scenario == "high") & (p.year <= 2030)].sort_values("year")


def fig_method() -> None:
    """1. Clean horizontal 4-stage visual pipeline diagram (no confidence/tier footer tags)."""
    fig, ax = plt.subplots(figsize=(10.0, 2.00))
    ax.set_xlim(0, 10.0)
    ax.set_ylim(0, 2.00)
    ax.axis("off")

    stages = [
        {
            "num": "STAGE 1",
            "title": "Demand",
            "color": BLUE,
            "fill": SOFT_BLUE,
            "lines": [
                "10,000 Monte Carlo draws",
                "Public queues & 9-pair CBS back-test",
                "PBL KEV 2026 range",
            ],
        },
        {
            "num": "STAGE 2",
            "title": "Adequacy & Grid",
            "color": AMBER,
            "fill": SOFT_AMBER,
            "lines": [
                "TenneT MVZ 2026 runs (1:1 rule)",
                "36 ERAA climate years (timing)",
                "JAO Core Flow-Based check",
            ],
        },
        {
            "num": "STAGE 3",
            "title": "Auction",
            "color": CORAL,
            "fill": SOFT_CORAL,
            "lines": [
                "Public merit-order supply curve",
                "Y-1 pay-as-bid vs pay-as-cleared",
                "Elia CRM, EVA & ACER checks",
            ],
        },
        {
            "num": "STAGE 4",
            "title": "Fairness & Flex",
            "color": EMERALD,
            "fill": SOFT_EMERALD,
            "lines": [
                "CISAF 90% vs ACM draft windows",
                "Households vs flat DC load",
                "DC adequacy contracts",
            ],
        },
    ]

    box_w = 2.26
    gap = 0.26
    x0 = 0.09
    box_y = 0.08
    box_h = 1.84
    hdr_h = 0.56

    for idx, st in enumerate(stages):
        x = x0 + idx * (box_w + gap)
        # Main card
        card = patches.FancyBboxPatch(
            (x, box_y),
            box_w,
            box_h,
            boxstyle="round,pad=0.02,rounding_size=0.09",
            facecolor="#FFFFFF",
            edgecolor=st["color"],
            linewidth=1.35,
            zorder=2,
        )
        ax.add_patch(card)

        # Header tinted strip
        hdr = patches.FancyBboxPatch(
            (x, box_y + box_h - hdr_h),
            box_w,
            hdr_h,
            boxstyle="round,pad=0.02,rounding_size=0.09",
            facecolor=st["fill"],
            edgecolor="none",
            zorder=3,
        )
        ax.add_patch(hdr)
        ax.add_patch(
            patches.Rectangle(
                (x - 0.015, box_y + box_h - hdr_h - 0.02),
                box_w + 0.03,
                0.13,
                facecolor=st["fill"],
                edgecolor="none",
                zorder=3,
            )
        )
        ax.plot(
            [x - 0.01, x + box_w + 0.01],
            [box_y + box_h - hdr_h - 0.02, box_y + box_h - hdr_h - 0.02],
            color=st["color"],
            lw=0.85,
            alpha=0.45,
            zorder=4,
        )
        card_top = patches.FancyBboxPatch(
            (x, box_y),
            box_w,
            box_h,
            boxstyle="round,pad=0.02,rounding_size=0.09",
            facecolor="none",
            edgecolor=st["color"],
            linewidth=1.35,
            zorder=5,
        )
        ax.add_patch(card_top)

        # Stage label & title
        ax.text(
            x + 0.10,
            box_y + box_h - 0.17,
            st["num"],
            fontsize=8.5,
            fontweight="bold",
            color=st["color"],
            va="center",
            ha="left",
            zorder=6,
        )
        ax.text(
            x + 0.10,
            box_y + box_h - 0.41,
            st["title"],
            fontsize=11.6,
            fontweight="bold",
            color=NAVY,
            va="center",
            ha="left",
            zorder=6,
        )

        # Body text lines
        body_y = box_y + box_h - hdr_h - 0.28
        for j, line in enumerate(st["lines"]):
            ax.text(
                x + 0.09,
                body_y - j * 0.36,
                line,
                fontsize=8.6,
                fontweight="normal",
                color=INK,
                va="center",
                ha="left",
                zorder=6,
            )

        # Connecting arrow to next stage
        if idx < len(stages) - 1:
            ax_start = x + box_w + 0.03
            ax_end = x + box_w + gap - 0.03
            ay = box_y + box_h / 2
            arrow = patches.FancyArrowPatch(
                (ax_start, ay),
                (ax_end, ay),
                arrowstyle="-|>,head_length=5.5,head_width=3.8",
                color=SLATE,
                linewidth=1.6,
                zorder=6,
            )
            ax.add_patch(arrow)

    fig.subplots_adjust(left=0.01, right=0.99, top=0.98, bottom=0.02)
    save(fig, "fig_method")


def fig_trigger() -> None:
    """2. Two-panel demand & trigger hero figure (+1 pt bumped fonts)."""
    lo_t, hi_t = _triggers()
    fan = pd.read_csv(RES / "dash_dc_fan.csv")
    fan = fan[(fan["view"] == "visible") & (fan.year <= 2030)].sort_values("year")
    bt = pd.read_csv(RES / "v3_backtest_corrected.csv").set_index("correction")
    hi = _mvz_high()

    fig, (ax, bx) = plt.subplots(
        1,
        2,
        figsize=(7.8, 3.45),
        sharey=True,
        layout="constrained",
        gridspec_kw={"width_ratios": [1.3, 1.0], "wspace": 0.08},
    )

    for a in (ax, bx):
        a.axhspan(lo_t, hi_t, color=SOFT_AMBER, lw=0, zorder=0)
        a.axhline(lo_t, color=AMBER, lw=0.85, ls="--", alpha=0.6, zorder=1)
        a.axhline(hi_t, color=AMBER, lw=0.85, ls="--", alpha=0.6, zorder=1)
        a.grid(axis="y", zorder=0)
        a.tick_params(length=0, labelsize=9.6)

    # Left panel: CBS history + visible-routes floor + TenneT high path
    ax.text(
        2017.7,
        (lo_t + hi_t) / 2,
        f"2030 trigger band\n{lo_t:.1f}\u2013{hi_t:.1f} TWh",
        va="center",
        ha="left",
        color=AMBER_DARK,
        fontweight="bold",
        fontsize=9.6,
        zorder=4,
    )

    ys = [y for y in sorted(CBS_GWH) if 2018 <= y <= 2025]
    ax.plot(ys, [CBS_GWH[y] / 1000 for y in ys], "-o", color=NAVY, ms=4.8, lw=2.0, zorder=4)
    ax.text(2020.4, 1.7, "CBS measured", color=NAVY, fontsize=9.5, fontweight="bold")
    ax.annotate(
        f"{CBS_2025_TWH:.1f}",
        (2025, CBS_2025_TWH),
        xytext=(-3, 8),
        textcoords="offset points",
        ha="center",
        fontweight="bold",
        color=NAVY,
        fontsize=9.8,
        zorder=5,
    )

    ax.fill_between(fan.year, fan.p10, fan.p90, color=LIGHT_BLUE, alpha=0.75, lw=0, zorder=2)
    ax.plot(fan.year, fan.p50, color=BLUE, lw=2.3, zorder=4)
    ax.text(2030.1, 5.4, "Visible-routes floor\n(p10\u2013p90)", color=BLUE, ha="right", va="top", fontsize=9.2)

    ax.plot(hi.year, hi.twh, ":", marker="^", color=SLATE, ms=5.4, lw=1.6, zorder=3)
    ax.text(2028.7, 17.7, "TenneT MVZ high", color=SLATE, ha="right", va="bottom", fontsize=9.5, fontweight="bold")

    ax.set_xlim(2017.3, 2030.6)
    ax.set_ylim(0, 21.8)
    ax.set_xticks(range(2018, 2031, 2))
    ax.set_yticks([0, 5, 10, 15, 20])
    ax.set_ylabel("Data-centre electricity use (TWh/yr)", fontsize=10.0, labelpad=6)
    ax.set_title("A. Measured use and paths to 2030", loc="left", fontsize=10.6, fontweight="bold", color=NAVY, pad=8)

    # Right panel: 2030 comparison
    m, c = bt.loc["model as published"], bt.loc["mean"]
    rows = [
        ("Visible\nfloor", float(m.dc_2030_p10), float(m.dc_2030_p50), float(m.dc_2030_p90), BLUE),
        ("Back-test\ncorrected", float(c.dc_2030_p10), float(c.dc_2030_p50), float(c.dc_2030_p90), NAVY),
        ("PBL KEV\n2026", PBL_2030[0], PBL_2030[1], PBL_2030[2], EMERALD),
        ("TenneT\nhigh", None, float(hi.twh.iloc[-1]), None, SLATE),
    ]

    for i, (_, lo, mid, up, col) in enumerate(rows):
        if lo is not None and up is not None:
            bx.plot([i, i], [lo, up], color=col, lw=7.0, alpha=0.28, solid_capstyle="butt", zorder=2)
            bx.plot([i - 0.14, i + 0.14], [lo, lo], color=col, lw=1.3, alpha=0.75, zorder=3)
            bx.plot([i - 0.14, i + 0.14], [up, up], color=col, lw=1.3, alpha=0.75, zorder=3)
        bx.plot(i, mid, "o" if lo is not None else "^", color=col, ms=7.2, zorder=4)
        bx.annotate(
            f"{mid:.1f}",
            (i, mid),
            xytext=(8, 0),
            textcoords="offset points",
            va="center",
            ha="left",
            fontweight="bold",
            color=col,
            fontsize=10.0,
            zorder=5,
        )
        if i == 2 and lo is not None and up is not None:
            bx.text(i, up + 0.45, f"{up:.1f}", ha="center", va="bottom", fontsize=8.6, color=col, fontweight="bold")
            bx.text(i, lo - 0.45, f"{lo:.1f}", ha="center", va="top", fontsize=8.6, color=col, fontweight="bold")

    bx.set_xticks(range(len(rows)), [r[0] for r in rows], fontsize=9.4)
    bx.set_xlim(-0.55, len(rows) - 0.05)
    bx.set_title("B. 2030 estimates compared", loc="left", fontsize=10.6, fontweight="bold", color=NAVY, pad=8)

    save(fig, "fig_trigger")


def fig_need() -> None:
    """1. Dutch missing capacity at any level of data-centre use: TenneT's two results extended to a line."""
    lo_t, hi_t = _triggers()
    top = float(_mvz_high().twh.iloc[-1])            # MVZ high on the CBS base
    ict = hi_t - lo_t                                # a quarter of the growth
    assert abs(top - COORD_NEED_GW * 8.76 - hi_t) < 0.01, "the line must reach zero at the trigger"
    v = pd.read_csv(RES / "volume_summary.csv")
    v = v[(v.year.astype(str) == "2030") & (v.case == "only NL")].iloc[0]
    bt = pd.read_csv(RES / "v3_backtest_corrected.csv").set_index("correction")
    floor, corr = (float(bt.loc[k].dc_2030_p50) for k in ("model as published", "mean"))
    alone = float(v.need_at_mvz_high)
    assert abs(alone - (top - floor) / 8.76 - float(v.need_p50)) < 0.01, "the line must pass through the report's median"

    fig, ax = plt.subplots(figsize=(7.0, 2.95), layout="constrained")
    ax.axvspan(lo_t, hi_t, color=SOFT_AMBER, lw=0, zorder=0)
    ax.text((lo_t + hi_t) / 2, 1.72, f"Trigger\n{lo_t:.1f} to {hi_t:.1f} TWh", ha="center", va="center", color=AMBER_DARK,
            fontweight="bold", fontsize=9, zorder=6, bbox={"facecolor": SOFT_AMBER, "edgecolor": "none", "pad": 1})
    x = np.linspace(CBS_2025_TWH, 19.0, 700)
    for base, col, fill in ((alone, CORAL, "#F6D5D1"), (COORD_NEED_GW, BLUE, LIGHT_BLUE)):
        y0 = np.maximum(base - (top - x) / 8.76, 0)
        y25 = np.maximum(base - (top - ict - x) / 8.76, 0)
        ax.fill_between(x, y0, y25, color=fill, lw=0, zorder=2)
        ax.plot(x, y0, color=col, lw=2, zorder=3)
        ax.plot(x, y25, color=col, lw=1, zorder=3)
        ax.plot(top, base, "o", color=col, ms=7.5, mec="white", mew=1, zorder=5)
        ax.annotate(f"TenneT: {base:.1f} GW", (top, base), xytext=(3, -14 if base > 1 else 20), textcoords="offset points", fontweight="bold",
                    color=col, fontsize=9)
    ax.text(5.85, 3.25, "If only the Netherlands\nadds capacity", color=CORAL, fontsize=9.2, fontweight="bold", va="center")
    ax.text(5.85, 0.5, "If all of Europe\nadds capacity", color=BLUE, fontsize=9.2, fontweight="bold", va="center")
    for val, lab in ((CBS_2025_TWH, "2025 use"), (floor, "Our floor"), (corr, "Corrected"), (PBL_2030[1], "PBL")):
        ax.plot([val, val], [0, 4.55], color=SLATE, lw=0.8, ls=":", zorder=1)
        ax.text(val, 4.62, f"{lab}\n{val:.1f}", ha="left" if val == CBS_2025_TWH else "center", va="bottom", fontsize=8.3,
                color=INK, linespacing=1.15)
    ax.set_xlim(CBS_2025_TWH, 19.4)
    ax.set_ylim(0, 5.45)
    ax.set_xticks([6, 8, 10, 12, 14, 16, 18])
    ax.set_yticks([0, 1, 2, 3, 4])
    ax.set_xlabel("Data-centre electricity use in 2030, TWh a year", fontsize=9)
    ax.set_ylabel("Extra capacity needed, GW", fontsize=9)
    ax.tick_params(length=0, labelsize=8.8)
    ax.grid(axis="y")
    save(fig, "fig_need")


def fig_ict() -> None:
    """3. The trigger against the share of other ICT, with the three estimates of 2030 use."""
    d = pd.read_csv(RES / "ict_split.csv")
    bt = pd.read_csv(RES / "v3_backtest_corrected.csv").set_index("correction")
    fig, ax = plt.subplots(figsize=(3.85, 2.75), layout="constrained")
    x, y = d.ict_share * 100, d.trigger_twh
    ax.fill_between(x, y, 18, color=SOFT_AMBER, lw=0, zorder=0)
    ax.plot(x, y, color=AMBER_DARK, lw=2.4, zorder=4)
    ax.text(49, 17.2, "Dutch need", color=AMBER_DARK, fontweight="bold", fontsize=9, ha="right", va="center")
    ax.text(1.2, 7.0, "No Dutch need", color=SLATE, fontweight="bold", fontsize=9, va="center")
    for lab, v, col in (("PBL", PBL_2030[1], EMERALD), ("Corrected", float(bt.loc["mean"].dc_2030_p50), NAVY),
                        ("Our floor", float(bt.loc["model as published"].dc_2030_p50), BLUE)):
        ax.axhline(v, color=col, lw=1.2, ls="--", zorder=3)
        ax.text(49, v + 0.18, f"{lab} {v:.1f}", color=col, fontsize=8.6, fontweight="bold", ha="right", va="bottom", zorder=5)
        s = np.interp(-v, -y, x)
        if v < y.max():
            ax.plot(s, v, "o", color=col, ms=6, mec="white", mew=1, zorder=6)
            ax.annotate(f"{s:.0f}%", (s, v), xytext=(-4, -11), textcoords="offset points", ha="right", color=col, fontsize=8.8,
                        fontweight="bold", zorder=6)
    ax.set_xlim(0, 50)
    ax.set_ylim(6, 18)
    ax.set_xticks([0, 10, 20, 30, 40, 50], ["0%", "10%", "20%", "30%", "40%", "50%"])
    ax.set_yticks([6, 8, 10, 12, 14, 16, 18])
    ax.set_xlabel("Share of the growth that is other ICT", fontsize=8.8)
    ax.set_ylabel("Data-centre use in 2030, TWh", fontsize=8.8)
    ax.tick_params(length=0, labelsize=8.4)
    ax.grid(axis="y")
    save(fig, "fig_ict")


def fig_cost() -> None:
    """4. Horizontal comparison of annual auction cost (EUR M/yr) with +2 pt larger fonts."""
    d = pd.read_csv(RES / "dd_costs.csv")
    d = d[(d.ipc == 30) & (d.mothball == 0.3)]

    def bid_range(case: str, regime: str) -> tuple[float, float]:
        x = d[(d.case == case) & (d.y1_regime == regime) & d.bids.isin(["cost", "shaded"])].cost_mvz_high
        return float(x.min()), float(x.max())

    def clear_cost(case: str, regime: str) -> float:
        return float(d[(d.case == case) & (d.y1_regime == regime) & (d.bids == "clear")].cost_mvz_high.iloc[0])

    bel = pd.read_csv(RES / "belgian_price_check.csv")
    bel = bel[(bel.record_type == "belgian_auction") & bel.implied_nl_coord_cost_meur.notna()]
    elia_lo = float(bel.implied_nl_coord_cost_meur.min())
    elia_hi = float(bel.implied_nl_coord_cost_meur.max())

    one, multi = "1yr_non_bankable", "multiyear_backstop"
    unserved_gw = float(
        d[(d.case == "only NL") & (d.y1_regime == one) & (d.bids == "cost")].unserved_gw_mvz_high.iloc[0]
    )

    groups = [
        ("Coordinated\n(EU adds capacity)", bid_range("coordinated", one), clear_cost("coordinated", one)),
        (f"Only NL, 1-yr\n({unserved_gw:.2f} GW short)", bid_range("only NL", one), clear_cost("only NL", one)),
        ("Only NL, multi-yr\n(new build eligible)", bid_range("only NL", multi), clear_cost("only NL", multi)),
    ]

    fig, ax = plt.subplots(figsize=(7.8, 3.25), layout="constrained")

    # Cabinet range vertical band
    ax.axvspan(*CABINET_COST, color=SOFT_SLATE, lw=0, zorder=0)
    ax.axvline(CABINET_COST[0], color=LIGHT_SLATE, lw=1.0, ls="--", zorder=1)
    ax.axvline(CABINET_COST[1], color=LIGHT_SLATE, lw=1.0, ls="--", zorder=1)
    ax.text(
        sum(CABINET_COST) / 2,
        -0.76,
        f"Cabinet estimate: \u20ac{CABINET_COST[0]:.0f}\u2013{CABINET_COST[1]:.0f}M/yr",
        ha="center",
        va="center",
        color=SLATE,
        fontsize=10.0,
        fontweight="bold",
        bbox={"facecolor": "#FFFFFF", "edgecolor": "none", "pad": 1.6, "alpha": 0.9},
        zorder=4,
    )

    y_pos = [0.0, 1.24, 2.24]

    for idx, (label, (lo, up), pc) in enumerate(groups):
        y = y_pos[idx]
        y_pab = y - 0.17
        ax.plot([lo, up], [y_pab, y_pab], color=BLUE, lw=8.8, solid_capstyle="butt", zorder=3)
        ax.text(lo - 20, y_pab, f"{lo:,.0f}", ha="right", va="center", color=BLUE, fontweight="bold", fontsize=10.5)
        ax.text(up + 20, y_pab, f"{up:,.0f}", ha="left", va="center", color=BLUE, fontweight="bold", fontsize=10.5)

        y_pac = y + 0.17
        if idx == 0:
            ax.plot(CLEAR_SWEEP, [y_pac, y_pac], color=CORAL, lw=2.0, alpha=0.85, zorder=3)
            ax.plot([CLEAR_SWEEP[0], CLEAR_SWEEP[0]], [y_pac - 0.07, y_pac + 0.07], color=CORAL, lw=1.5, zorder=3)
            ax.plot([CLEAR_SWEEP[1], CLEAR_SWEEP[1]], [y_pac - 0.07, y_pac + 0.07], color=CORAL, lw=1.5, zorder=3)
            ax.plot(pc, y_pac, "D", color=CORAL, ms=7.2, zorder=4)
            ax.text(
                CLEAR_SWEEP[1] + 20,
                y_pac,
                f"{pc:,.0f} [{CLEAR_SWEEP[0]:.0f}\u2013{CLEAR_SWEEP[1]:.0f}]",
                ha="left",
                va="center",
                color=CORAL,
                fontweight="bold",
                fontsize=10.5,
            )
            y_elia = y + 0.52
            ax.plot([elia_lo, elia_hi], [y_elia, y_elia], color=EMERALD, lw=2.6, zorder=3)
            ax.plot([elia_lo, elia_lo], [y_elia - 0.08, y_elia + 0.08], color=EMERALD, lw=1.6, zorder=3)
            ax.plot([elia_hi, elia_hi], [y_elia - 0.08, y_elia + 0.08], color=EMERALD, lw=1.6, zorder=3)
            ax.text(
                elia_hi + 20,
                y_elia,
                f"Elia CRM check: {elia_lo:,.0f}\u2013{elia_hi:,.0f}",
                ha="left",
                va="center",
                color=EMERALD,
                fontweight="bold",
                fontsize=10.0,
            )
        else:
            ax.plot(pc, y_pac, "D", color=CORAL, ms=7.2, zorder=4)
            ax.text(
                pc + 26,
                y_pac,
                f"{pc:,.0f}",
                ha="left",
                va="center",
                color=CORAL,
                fontweight="bold",
                fontsize=10.5,
            )

    h_pab = plt.Line2D([], [], color=BLUE, lw=7.5, label="Pay-as-bid (cost to shaded)")
    h_pac = plt.Line2D([], [], color=CORAL, marker="D", ms=6.8, ls="", label="Pay-as-cleared (with sweep)")
    h_elia = plt.Line2D([], [], color=EMERALD, lw=2.6, label="Elia CRM implied range")
    ax.legend(
        handles=[h_pab, h_pac, h_elia],
        loc="lower left",
        bbox_to_anchor=(-0.02, 1.03),
        ncol=3,
        fontsize=9.6,
        columnspacing=1.1,
        handlelength=1.4,
        borderaxespad=0,
    )

    ax.set_yticks(y_pos, [g[0] for g in groups], fontsize=10.3)
    ax.set_ylim(2.70, -1.04)
    ax.set_xlim(0, 1730)
    ax.xaxis.set_major_formatter(matplotlib.ticker.StrMethodFormatter("{x:,.0f}"))
    ax.tick_params(length=0, pad=5, labelsize=10.2)
    ax.grid(axis="x", zorder=0)
    ax.spines["left"].set_visible(False)
    ax.set_xlabel("Annual auction cost (EUR million/yr)", fontsize=10.6, labelpad=5)

    save(fig, "fig_cost")


def fig_shares_flex() -> None:
    """5. Two-panel figure: Households vs Data centres cross-subsidy (left) & ACM flex retention (right)."""
    hh = pd.read_csv(RES / "dd_household_shares.csv").set_index("rule").household_share
    grp = pd.read_csv(RES / "allocation_group_shares.csv")
    grp_p50 = grp[grp["dc"] == "P50 draw"].set_index("rule")["data centres"]

    lev = pd.read_csv(RES / "v3_r1_nl_levers.csv").set_index("rule")
    r2 = lev.loc["R2 combined"]
    r3 = lev.loc["R3"]

    flex_pct = {
        "Home battery": float(r3["battery"] / r2["battery"]) * 100.0,
        "Heat pump": float(r3["flexible_hp"] / r2["flexible_hp"]) * 100.0,
        "Smart EV\ncharging": float(r3["smart_ev"] / r2["smart_ev"]) * 100.0,
    }

    fig, (ax, bx) = plt.subplots(
        1,
        2,
        figsize=(7.8, 3.20),
        layout="constrained",
        gridspec_kw={"width_ratios": [1.14, 1.0], "wspace": 0.14},
    )

    # Left panel: Grouped horizontal bars — Households vs Data centres (flat load)
    hh_use = float(hh["Energy share"]) * 100.0
    hh_acm = float(hh["R3 ACM windows (sensitivity)"]) * 100.0
    hh_cisaf = float(hh["Planned: 90% on R2 combined, 10% per kWh"]) * 100.0

    dc_use = float(grp_p50["energy share"]) * 100.0
    dc_acm = float(grp_p50["R3 windows ACM draft, large on R2 combined"]) * 100.0
    dc_cisaf = float(grp_p50["R2 combined"]) * 100.0

    y_centers = [0.0, 1.15]
    offsets = [-0.26, 0.0, 0.26]
    bar_h = 0.23
    rule_specs = [
        ("Share of annual electricity use", SLATE, [hh_use, dc_use], [f"{hh['Energy share']:.0%}", f"{dc_use:.1f}%"]),
        (
            "Cost share: ACM draft tariff",
            BLUE,
            [hh_acm, dc_acm],
            [f"{hh['R3 ACM windows (sensitivity)']:.0%} ({hh_acm:.1f}%)", f"{dc_acm:.1f}%"],
        ),
        (
            "Cost share: CISAF 90% scarcity",
            NAVY,
            [hh_cisaf, dc_cisaf],
            [f"{hh['Planned: 90% on R2 combined, 10% per kWh']:.0%}", f"{dc_cisaf:.1f}%"],
        ),
    ]

    for r_idx, (rule_label, col, vals, labs) in enumerate(rule_specs):
        off = offsets[r_idx]
        for g_idx, (val, lab) in enumerate(zip(vals, labs)):
            y = y_centers[g_idx] + off
            ax.barh(y, val, height=bar_h, color=col, zorder=3, label=rule_label if g_idx == 0 else None)
            ax.text(
                val + 0.85,
                y,
                lab,
                va="center",
                ha="left",
                fontweight="bold",
                color=col,
                fontsize=9.8,
                zorder=4,
            )

    ax.set_yticks(y_centers, ["Households", "Data centres\n(flat load)"], fontsize=10.2)
    ax.invert_yaxis()
    ax.set_ylim(1.60, -0.50)
    ax.set_xlim(0, 48)
    ax.set_xticks([0, 10, 20, 30, 40], ["0%", "10%", "20%", "30%", "40%"])
    ax.tick_params(length=0, pad=5, labelsize=9.8)
    ax.grid(axis="x", zorder=0)
    ax.spines["left"].set_visible(False)
    ax.set_xlabel("Share of total volume or cost (%)", fontsize=10.2, labelpad=5)
    ax.set_title("A. Cost shift: households vs. data centres", loc="left", fontsize=10.6, fontweight="bold", color=NAVY, pad=9)
    ax.legend(
        loc="lower right",
        bbox_to_anchor=(1.0, 0.03),
        fontsize=8.3,
        handlelength=1.1,
        handletextpad=0.45,
        labelspacing=0.35,
        frameon=True,
        facecolor="#FFFFFF",
        edgecolor=BORDER_COL,
        framealpha=0.96,
    )

    # Right panel: Flexibility signal kept under ACM draft windows
    flex_rows = [
        ("Home battery", flex_pct["Home battery"], EMERALD),
        ("Heat pump", flex_pct["Heat pump"], AMBER),
        ("Smart EV\ncharging", flex_pct["Smart EV\ncharging"], CORAL),
    ]
    for i, (_, val, col) in enumerate(flex_rows):
        bx.barh(i, val, color=col, height=0.56, zorder=3)
        bx.text(val + 1.8, i, f"{val:.0f}%", va="center", ha="left", fontweight="bold", color=col, fontsize=10.8)

    bx.set_yticks(range(3), [r[0] for r in flex_rows], fontsize=10.1)
    bx.invert_yaxis()
    bx.set_xlim(0, 80)
    bx.set_xticks([0, 20, 40, 60], ["0%", "20%", "40%", "60%"])
    bx.tick_params(length=0, pad=5, labelsize=9.8)
    bx.grid(axis="x", zorder=0)
    bx.spines["left"].set_visible(False)
    bx.set_xlabel("Scarcity-hour saving kept (%)", fontsize=10.2, labelpad=5)
    bx.set_title("B. Flex signal kept (ACM windows)", loc="left", fontsize=10.6, fontweight="bold", color=NAVY, pad=9)

    save(fig, "fig_shares_flex")


def fig_hours() -> None:
    """6. 360-year shortage-hours distribution (2030 high demand, pre-CRM), compact 4.40 x 2.35 in."""
    r = pd.read_csv(RES / "shortage_hours_spread.csv").set_index("run_id").loc["2030_high"]
    n_years = int(r["n_years"])
    max_h = float(r["max_h"])

    vals = [
        ("None\n(0 h)", float(r["share_zero"]), LIGHT_SLATE, SLATE),
        ("1\u20134 h", float(1.0 - r["share_zero"] - r["share_gt_4h"]), LIGHT_BLUE, BLUE),
        ("5\u201330 h", float(r["share_gt_4h"] - r["share_gt_30h"]), BLUE, BLUE),
        ("Over 30 h", float(r["share_gt_30h"]), NAVY, NAVY),
    ]

    fig, ax = plt.subplots(figsize=(4.4, 2.35), layout="constrained")
    for i, (_, share, fill_col, txt_col) in enumerate(vals):
        pct = share * 100.0
        ax.bar(i, pct, color=fill_col, width=0.58, zorder=3)
        ax.text(
            i,
            pct + 1.8,
            f"{share:.0%}",
            ha="center",
            va="bottom",
            fontweight="bold",
            color=txt_col,
            fontsize=9.6,
        )

    # Callout without "Mean 10.8 h" (avoids confusion with 10.8 TWh trigger)
    callout = (
        "4 h norm = average, not a cap\n"
        f"Max {max_h:.0f} h (before added capacity)"
    )
    ax.text(
        2.05,
        51.0,
        callout,
        ha="center",
        va="center",
        fontsize=8.4,
        color=NAVY,
        fontweight="bold",
        linespacing=1.4,
        bbox={
            "boxstyle": "round,pad=0.45",
            "facecolor": SOFT_AMBER,
            "edgecolor": AMBER,
            "linewidth": 1.1,
        },
        zorder=5,
    )

    ax.set_xticks(range(len(vals)), [v[0] for v in vals], fontsize=8.8)
    ax.set_xlabel("Shortage hours per year", fontsize=8.9, labelpad=4)
    ax.set_ylabel(f"Share of {n_years} years", fontsize=8.9, labelpad=4)
    ax.set_ylim(0, 66)
    ax.set_yticks([0, 20, 40, 60], ["0%", "20%", "40%", "60%"])
    ax.tick_params(length=0, pad=4, labelsize=8.6)
    ax.grid(axis="y", zorder=0)
    ax.set_title(
        "Shortage hours across 360 years (2030 high)",
        loc="left",
        fontsize=9.4,
        fontweight="bold",
        color=NAVY,
        pad=8,
    )

    save(fig, "fig_hours")


def main() -> None:
    with plt.rc_context(STYLE):
        fig_method()
        fig_trigger()
        fig_need()
        fig_ict()
        fig_cost()
        fig_shares_flex()
        fig_hours()


if __name__ == "__main__":
    main()

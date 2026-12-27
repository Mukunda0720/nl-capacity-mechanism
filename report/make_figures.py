"""Figures for the study report (report/report.md). Reads results/ and data/processed/ only.

Colours follow the dashboard (Okabe-Ito, one meaning each, see app/ui.py).
Run: python report/make_figures.py
"""
from __future__ import annotations

import sys
from pathlib import Path

import matplotlib
import matplotlib.ticker

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch, Rectangle  # noqa: E402
from scipy import stats  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from src import dc_demand as dc  # noqa: E402

OUT = ROOT / "report" / "figures"
RES = ROOT / "results"
PROC = ROOT / "data" / "processed"

VERMILLION, ORANGE, BLUE, SKY, GREEN, YELLOW = "#D55E00", "#E69F00", "#0072B2", "#56B4E9", "#009E73", "#F0E442"
GREY, LIGHT_GREY, INK = "#8C8C8C", "#D0D0D0", "#2b2b2b"
MVZ_HIGH, MVZ_LOW, MODEL = VERMILLION, ORANGE, BLUE

plt.rcParams.update({
    "font.family": "DejaVu Sans", "font.size": 10, "axes.edgecolor": GREY, "axes.labelcolor": INK,
    "xtick.color": INK, "ytick.color": INK, "axes.spines.top": False, "axes.spines.right": False,
    "axes.grid": True, "grid.color": "#EBEBEB", "grid.linewidth": 0.8, "axes.axisbelow": True,
    "legend.frameon": False, "savefig.dpi": 200, "savefig.bbox": "tight", "figure.dpi": 100,
})


def save(fig, name: str) -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    fig.savefig(OUT / f"{name}.png")
    plt.close(fig)
    print("wrote", name)


# ------------------------------------------------------------------ Chapter 1
def fig_mvz_paths() -> None:
    """MVZ 2026 'Datacenters' levels against CBS actuals."""
    d = pd.read_csv(PROC / "mvz2026_demand_by_sector.csv")
    d = d[d.sector == "Datacenters"].drop_duplicates()
    ref = float(d[d.scenario == "ref"].twh.iloc[0])
    fig, ax = plt.subplots(figsize=(7.2, 3.9))
    for scen, col, lab in (("high", MVZ_HIGH, "MVZ 2026 high"), ("low", MVZ_LOW, "MVZ 2026 low")):
        s = d[d.scenario == scen].sort_values("year")
        x = [2025] + list(s.year)
        y = [ref] + list(s.twh)
        ax.plot(x, y, "-o", color=col, lw=2, ms=5, label=lab)
        ax.annotate(f"{y[-1]:.1f}", (x[-1], y[-1]), xytext=(6, 0), textcoords="offset points", va="center",
                    color=INK, fontsize=9)
    ax.plot([2024, 2025], [dc.CBS_2024_TWH, dc.CBS_2025_TWH], "-s", color=INK, lw=2, ms=5,
            label="CBS actual (data centres)")
    ax.errorbar([2030], [15.6], yerr=[[15.6 - 8.1], [19.4 - 15.6]], fmt="D", color=GREEN, mfc="white", ms=6,
                elinewidth=2.2, capsize=3, label="PBL KEV 2026 (15.6 [8.1–19.4] TWh)")
    ax.annotate("8.5 (MVZ base,\nData centres & ICT)", (2025, ref), xytext=(8, 10), textcoords="offset points",
                fontsize=8.5, color=INK)
    ax.annotate("5.7 (CBS 2025)", (2025, dc.CBS_2025_TWH), xytext=(8, -14), textcoords="offset points",
                fontsize=8.5, color=INK)
    ax.set_xlim(2023.6, 2036.2)
    ax.set_ylim(0, 30)
    ax.set_ylabel("Electricity use (TWh per year)")
    ax.set_xticks([2024, 2025, 2028, 2030, 2033, 2035])
    ax.legend(loc="upper left")
    save(fig, "fig_1_1_mvz_paths")


# ------------------------------------------------------------------ Chapter 2
def fig_timeline() -> None:
    ev = [
        ("15 May 2025", "TenneT publishes MLZ 2025", "TenneT"),
        ("Jan 2026", "Guidehouse and Frontier Economics study on capacity mechanisms", "Government"),
        ("29 Apr 2026", "Court lets TenneT keep a 70 MW data centre on the waiting list", "Data centres"),
        ("10 Jun 2026", "TenneT publishes MVZ 2026: 4-hour standard exceeded by 2030", "TenneT"),
        ("19 Jun 2026", "Cabinet letter: capacity mechanism, EUR 300 to 600 M a year", "Government"),
        ("21 Jul 2026", "ACM change order on time-dependent small-user tariffs (windows W1 to W5)", "Tariffs"),
        ("9 Oct 2026", "TenneT corrigendum to MVZ 2026 (2028, 2033, 2035 re-run)", "TenneT"),
        ("16 Oct 2026", "About 15 GW of data-centre requests in the queue reported", "Data centres"),
        ("3 Nov 2026", "Cabinet letter on design: first auction 2028, cost by use at scarcity", "Government"),
        ("18 Nov 2026", "CBS: data centres used 5.7 TWh in 2025, 12% more than 2024", "Data centres"),
        ("2028", "First Dutch capacity auction (planned)", "Mechanism"),
        ("2029-30", "First delivery year", "Mechanism"),
    ]
    col = {"TenneT": BLUE, "Government": ORANGE, "Data centres": YELLOW, "Tariffs": GREEN, "Mechanism": VERMILLION}
    fig, ax = plt.subplots(figsize=(7.6, 4.6))
    n = len(ev)
    ax.plot([1.55, 1.55], [0.4, n - 0.4], color=LIGHT_GREY, lw=2)
    for i, (d, t, k) in enumerate(ev):
        y = n - 1 - i
        ax.plot(1.55, y, "o", color=col[k], ms=8, mec="white", mew=1)
        ax.text(1.4, y, d, ha="right", va="center", fontsize=8.5, color=INK, weight="bold")
        ax.text(1.75, y, t, ha="left", va="center", fontsize=8.5, color=INK)
    for j, (k, c) in enumerate(col.items()):
        ax.plot(1.75 + j * 1.55, -1.1, "o", color=c, ms=7, mec="white")
        ax.text(1.85 + j * 1.55, -1.1, k, va="center", fontsize=8, color=INK)
    ax.set_xlim(0, 9.6)
    ax.set_ylim(-1.6, n - 0.3)
    ax.axis("off")
    save(fig, "fig_2_1_timeline")


def fig_belgian_crm() -> None:
    rows = [("Y-1\n2026-27", 4555.56, 14.01), ("Y-2\n2027-28", 3237.96, 25.12), ("Y-1\n2027-28", 0.0, np.nan),
            ("Y-2\n2028-29", 1565.66, 21.64), ("Y-4\n2029-30", 4689.57, 27.33), ("Y-4\n2030-31", 769.28, 18.14)]
    fig, (a1, a2) = plt.subplots(1, 2, figsize=(7.6, 3.2))
    lab = [r[0] for r in rows]
    a1.bar(lab, [r[1] / 1000 for r in rows], color=BLUE, width=0.6)
    for i, r in enumerate(rows):
        a1.text(i, r[1] / 1000 + 0.08, f"{r[1]/1000:.1f}", ha="center", fontsize=8)
    a1.set_ylabel("Derated MW selected (GW)")
    a1.set_title("Volume", fontsize=10, color=INK, loc="left")
    a2.bar(lab, [r[2] for r in rows], color=ORANGE, width=0.6)
    for i, r in enumerate(rows):
        if not np.isnan(r[2]):
            a2.text(i, r[2] + 0.6, f"{r[2]:.1f}", ha="center", fontsize=8)
        else:
            a2.text(i, 1.0, "none\nselected", ha="center", fontsize=7.5, color=GREY)
    a2.set_ylabel("Average price (kEUR/MW/yr)")
    a2.set_title("Average price", fontsize=10, color=INK, loc="left")
    for a in (a1, a2):
        a.tick_params(axis="x", labelsize=7.5)
    fig.tight_layout()
    save(fig, "fig_2_2_belgian_crm")


def fig_windows() -> None:
    w = pd.read_csv(PROC / "acm_small_user_tariff_windows.csv").set_index("month")
    from matplotlib.colors import ListedColormap
    cmap = ListedColormap(["#EAF3FA", "#BBD9EE", "#7FB5DC", "#3C8DC5", "#0B5C94"])
    fig, ax = plt.subplots(figsize=(7.6, 3.0))
    ax.imshow(w.to_numpy(), cmap=cmap, vmin=0.5, vmax=5.5, aspect="auto")
    for i in range(12):
        for j in range(24):
            v = int(w.iloc[i, j])
            ax.text(j, i, f"{v}", ha="center", va="center", fontsize=6.5, color="white" if v >= 4 else INK)
    ax.set_xticks(range(24))
    ax.set_xticklabels([f"{h}" for h in range(24)], fontsize=7)
    ax.set_yticks(range(12))
    ax.set_yticklabels(["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"],
                       fontsize=7.5)
    ax.set_xlabel("Hour of day (starting hour)")
    ax.grid(False)
    save(fig, "fig_2_3_acm_windows")


# ------------------------------------------------------------------ Chapter 3
def fig_queue() -> None:
    # Public figures from the capacity map, TenneT demand layer, read 20 November 2026 (raw file not committed)
    snap = pd.DataFrame(
        [("Noord-Holland", 3001, 2036), ("Noordelijk Zuid-Holland", 715, 2034),
         ("Flevopolder, Utrecht en Gelderland", 1048, 2035), ("Zeeland", 340, 2035), ("Noord-Brabant", 914, 2036),
         ("Limburg", 1665, 2034), ("Enschede", 200, 2035)],
        columns=["area", "demand_queue_mw", "demand_alleviation_year"]).sort_values("demand_queue_mw")
    share = dc.DC_SHARE
    fig, ax = plt.subplots(figsize=(7.4, 3.4))
    y = np.arange(len(snap))
    q = snap.demand_queue_mw.to_numpy()
    ax.barh(y, q * share, color=YELLOW, edgecolor="white", height=0.6, label=f"Data-centre part ({share:.0%})")
    ax.barh(y, q * (1 - share), left=q * share, color=LIGHT_GREY, edgecolor="white", height=0.6,
            label="Other demand requests")
    for i, (qq, yr) in enumerate(zip(q, snap.demand_alleviation_year)):
        ax.text(qq + 40, i, f"{qq:,.0f} MW, relief {int(yr)}", va="center", fontsize=8)
    ax.set_yticks(y)
    ax.set_yticklabels(snap.area, fontsize=8.5)
    ax.set_xlabel("Demand queue at TenneT (MW)")
    ax.set_xlim(0, 4300)
    ax.legend(loc="lower right")
    ax.grid(axis="y", visible=False)
    save(fig, "fig_3_1_queue")


# ------------------------------------------------------------------ Chapter 4
def _box(ax, x, y, w, h, text, fc, ec=None, fs=8.0, tc=INK):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.02,rounding_size=0.06", fc=fc,
                                ec=ec or fc, lw=1.2))
    ax.text(x + w / 2, y + h / 2, text, ha="center", va="center", fontsize=fs, color=tc, wrap=True)


def _arrow(ax, x0, y0, x1, y1):
    ax.add_patch(FancyArrowPatch((x0, y0), (x1, y1), arrowstyle="-|>", mutation_scale=12, color=GREY, lw=1.3))


def fig_method() -> None:
    fig, ax = plt.subplots(figsize=(7.8, 4.6))
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 6)
    ax.axis("off")
    w, h = 2.1, 1.05
    xs = [0.2, 2.75, 5.3, 7.85]
    top = [("1. Data-centre demand\n10,000 draws\n(CBS, queue, Beta\nbuild chance)", "#DCEBF6"),
           ("2. Gap to MVZ high\n(growth basis, GW\nof flat load)", "#DCEBF6"),
           ("3. Dutch need\nTenneT runs + identity\n(0.4 or 3.64 GW)", "#DCEBF6"),
           ("4. Volume bought\nE_exist + need\n(policy: MVZ high,\nnewsvendor, T-4/T-1)", "#FCE9D9")]
    bot = [("8. EUR per household\ncost x share /\n8.47 M households", "#FCE9D9"),
           ("7. Allocation\nR0 to R3, group\nshares, archetypes", "#E3F3EC"),
           ("6. Scarcity timing\n36 ERAA weather years\n(NL and combined)", "#E3F3EC"),
           ("5. Auction price\nsupply curve, design,\ncaps (cost = V x P)", "#FCE9D9")]
    for x, (t, c) in zip(xs, top):
        _box(ax, x, 4.3, w, h + 0.3, t, c)
    for x, (t, c) in zip(xs, bot):
        _box(ax, x, 1.6, w, h + 0.3, t, c)
    for i in range(3):
        _arrow(ax, xs[i] + w, 4.95, xs[i + 1], 4.95)
        _arrow(ax, xs[i + 1], 2.25, xs[i] + w, 2.25)
    _arrow(ax, xs[3] + w / 2, 4.3, xs[3] + w / 2, 2.95)
    ax.text(0.2, 5.85, "Volume (RQ1): Robust and Conditional", fontsize=8.5, color=BLUE, weight="bold")
    ax.text(0.2, 0.95, "Cost (RQ2): Exploratory", fontsize=8.5, color=VERMILLION, weight="bold")
    ax.text(5.3, 0.95, "Who pays (RQ3): Range", fontsize=8.5, color=GREEN, weight="bold")
    ax.text(0.2, 0.45, "Inputs: CBS, TenneT MVZ 2026 and capacity map, ERAA 2025, Elia CRM, ACM, MFFBAS, ElaadNL, KNMI",
            fontsize=7.8, color=GREY)
    save(fig, "fig_4_1_method")


def fig_beta() -> None:
    conc, target = dc.CONCENTRATION, dc.NL_EXIT_SHARE
    x = np.linspace(0.001, 0.999, 500)
    fig, ax = plt.subplots(figsize=(7.0, 3.4))
    for p_star, col, ls in ((0.15, SKY, "--"), (0.25, BLUE, "-"), (0.35, SKY, ":")):
        m = dc.fit_beta_mean(p_star, target, conc)
        a, b = m * conc, (1 - m) * conc
        ax.plot(x, stats.beta.pdf(x, a, b), color=col, ls=ls, lw=2,
                label=f"cut {p_star:.2f}: Beta({a:.2f}, {b:.2f}), mean {m:.2f}")
        if p_star == 0.25:
            xx = x[x <= p_star]
            ax.fill_between(xx, stats.beta.pdf(xx, a, b), color=BLUE, alpha=0.15)
            ax.text(0.04, 1.0, f"{target:.0%} of queued MW\nbelow a 25% chance", fontsize=8.5, color=INK)
    ax.set_ylim(0, 4)
    ax.set_xlim(0, 1)
    ax.set_xlabel("Build chance of a queued 50 MW block")
    ax.set_ylabel("Probability density")
    ax.legend(loc="upper right", fontsize=8.5)
    save(fig, "fig_4_2_beta")


def fig_pool_ramp() -> None:
    util = np.array([0.62])
    t = dc.YEARS
    fig, ax = plt.subplots(figsize=(7.0, 3.4))
    cols = {500: SKY, 850: BLUE, 1200: SKY, 2100: GREEN, 3000: GREEN}
    lss = {500: ":", 850: "-", 1200: "--", 2100: "-", 3000: "--"}
    for pool in (500, 850, 1200, 2100, 3000):
        y = dc.existing_load(np.array([float(pool)]), util, dc.CBS_GROWTH_2025)[0]
        lab = f"pool {pool/1000:.2f} GW" if pool < 1000 else f"pool {pool/1000:.1f} GW"
        ax.plot(t, y, color=cols[pool], ls=lss[pool], lw=2, label=lab)
    ax.axhline(dc.L25_MW, color=GREY, lw=1)
    ax.text(2030.2, dc.L25_MW - 40, "2025 average load 647 MW (CBS)", fontsize=8.5, color=GREY)
    ax.set_xlim(2025, 2035)
    ax.set_ylim(500, 1400)
    ax.set_ylabel("Existing-fleet average load (MW)")
    ax.legend(loc="upper left", fontsize=8.5, ncol=2)
    save(fig, "fig_4_3_pool_ramp")


def fig_identity() -> None:
    rng = np.random.default_rng(3)
    h = np.arange(168)
    other = 15 + 2.5 * np.sin((h - 7) / 24 * 2 * np.pi) + rng.normal(0, 0.6, h.size).cumsum() * 0.15
    avail = 20.6 + rng.normal(0, 0.9, h.size).cumsum() * 0.08 - 3.4 * (h > 100) * (h < 135)
    dcl = 2.0
    fig, (a1, a2) = plt.subplots(1, 2, figsize=(7.8, 3.2), sharey=True)
    for ax, d, firm, title in ((a1, dcl, 0.0, "Base: flat data-centre load D"),
                               (a2, dcl - 1.0, -1.0, "D 1 GW lower, firm capacity 1 GW lower")):
        load = other + d
        cap = avail + firm
        ax.fill_between(h, 0, other, color=LIGHT_GREY, lw=0, label="Other demand")
        ax.fill_between(h, other, load, color=YELLOW, lw=0, label="Data-centre load")
        ax.plot(h, cap, color=BLUE, lw=1.6, label="Available supply")
        ax.fill_between(h, cap, load, where=load > cap, color=VERMILLION, alpha=0.8, lw=0, label="Shortfall")
        ax.set_title(title, fontsize=9.5, color=INK, loc="left")
        ax.set_xlabel("Hour of an illustrative week")
        ax.set_xlim(0, 167)
    a1.set_ylabel("GW")
    a1.set_ylim(0, 26)
    a1.legend(loc="lower left", fontsize=7.5, ncol=2)
    fig.tight_layout()
    save(fig, "fig_4_4_identity")


def fig_split_schematic() -> None:
    fig, ax = plt.subplots(figsize=(6.6, 3.6))
    steps = [(0, 3, 0), (3, 6.2, 12), (6.2, 8.2, 22), (8.2, 10.5, 35), (10.5, 12, 60)]
    for a, b, p in steps:
        ax.plot([a, b], [p, p], color=INK, lw=2)
    for (a, b, p), (_, _, p2) in zip(steps[:-1], steps[1:]):
        ax.plot([b, b], [p, p2], color=INK, lw=1)
    vi, pi, vh, ph = 7.4, 22, 9.4, 35
    ax.add_patch(Rectangle((0, pi), vi, ph - pi, color=ORANGE, alpha=0.55, lw=0))
    ax.add_patch(Rectangle((vi, 0), vh - vi, pi, color=SKY, alpha=0.7, lw=0))
    ax.add_patch(Rectangle((vi, pi), vh - vi, ph - pi, color=ORANGE, alpha=0.55, lw=0))
    ax.add_patch(Rectangle((0, 0), vi, pi, color=LIGHT_GREY, alpha=0.6, lw=0))
    for v, lab, c in ((vi, "$V_i$", BLUE), (vh, "$V_H$", VERMILLION)):
        ax.axvline(v, color=c, lw=1.8, ls="--")
        ax.text(v, 64, lab, color=c, ha="center", fontsize=11, backgroundcolor="white")
    ax.text(vi / 2, pi / 4, "cost of own need\n$V_i P_i$", ha="center", va="center", fontsize=9)
    ax.text((vi + vh) / 2, pi / 2, "volume\npart", ha="center", va="center", fontsize=8.5)
    ax.text(vh / 2, (pi + ph) / 2, "price part  $V_H (P_H - P_i)$", ha="center", va="center", fontsize=9)
    ax.set_yticks([pi, ph, 60])
    ax.set_yticklabels(["$P_i$", "$P_H$", "net-CONE"])
    ax.set_xticks([])
    ax.set_xlabel("Derated volume (GW)")
    ax.set_ylabel("Bid (kEUR/MW/yr)")
    ax.set_xlim(0, 12.5)
    ax.set_ylim(0, 68)
    ax.grid(False)
    save(fig, "fig_4_5_split")


def fig_single_node() -> None:
    r = pd.read_csv(RES / "adequacy_response_curve.csv")
    r = r[r.year == 2030].sort_values("added_firm_mw")
    fig, ax = plt.subplots(figsize=(7.0, 3.4))
    ax.fill_between(r.added_firm_mw / 1000, r.lole - 1.96 * r.lole_se, r.lole + 1.96 * r.lole_se, color=BLUE,
                    alpha=0.15, lw=0)
    ax.plot(r.added_firm_mw / 1000, r.lole, "-o", color=MODEL, lw=2, ms=4, label="Single-node model (this study)")
    ax.plot([0, 3.7], [10.8, 4.0], ":s", color=MVZ_HIGH, lw=2, ms=6,
            label="MVZ 2026 high, only-NL run (two published points)")
    ax.axhline(4, color=GREY, lw=1, ls="--")
    ax.text(1.2, 5.0, "4-hour standard", fontsize=8.5, color=GREY)
    ax.set_xlim(-1.6, 4.0)
    ax.set_ylim(0, 60)
    ax.set_xlabel("Added perfectly firm Dutch capacity in 2030 (GW)")
    ax.set_ylabel("Dutch LOLE (hours per year)")
    ax.legend(loc="upper right")
    save(fig, "fig_4_6_single_node")


# ------------------------------------------------------------------ Chapter 5
def _pct(x):
    return f"{x:.0%}"


def fig_fan() -> None:
    fan = pd.read_csv(RES / "dash_dc_fan.csv")
    paths = pd.read_csv(RES / "dash_mvz_paths.csv")
    mvz = pd.read_csv(PROC / "mvz2026_demand_by_sector.csv")
    mvz = mvz[mvz.sector == "Datacenters"].drop_duplicates()
    fig, axes = plt.subplots(1, 2, figsize=(7.8, 3.5), sharey=True)
    for ax, basis in zip(axes, ("growth", "level")):
        f = fan[fan.view == "visible"]
        ax.fill_between(f.year, f.p10, f.p90, color=BLUE, alpha=0.15, lw=0, label="Model P10 to P90")
        ax.fill_between(f.year, f.p25, f.p75, color=BLUE, alpha=0.25, lw=0)
        ax.plot(f.year, f.p50, color=MODEL, lw=2, label="Model P50 (visible-routes floor)")
        for scen, col in (("high", MVZ_HIGH), ("low", MVZ_LOW)):
            if basis == "growth":
                p = paths[paths.scenario == scen].sort_values("year")
                x, y = p.year, p.twh
            else:
                p = mvz[mvz.scenario == scen].sort_values("year")
                x, y = [2025] + list(p.year), [8.5] + list(p.twh)
            ax.plot(x, y, "--o", color=col, lw=1.8, ms=4, label=f"MVZ {scen}")
        ax.errorbar([2030.2], [15.6], yerr=[[15.6 - 8.1], [19.4 - 15.6]], fmt="D", color=GREEN, mfc="white", ms=5,
                    elinewidth=2.0, capsize=3, label="PBL KEV 2026 (2030)")
        c = paths[paths.scenario == "CBS actual"]
        ax.plot(c.year, c.twh, "s", color=INK, ms=5, label="CBS actual")
        ax.set_title("Growth basis (MVZ shifted to CBS 2025)" if basis == "growth" else "Level basis (MVZ as published)",
                     fontsize=9.5, loc="left", color=INK)
        ax.set_xlim(2023.6, 2035.5)
        ax.set_xticks([2025, 2028, 2030, 2033, 2035])
    axes[0].set_ylabel("Data-centre use (TWh per year)")
    axes[0].set_ylim(0, 28)
    axes[0].legend(loc="upper left", fontsize=7.5)
    fig.tight_layout()
    save(fig, "fig_5_1_fan")


def fig_needed() -> None:
    r = pd.read_csv(RES / "dc_required_running_2030.csv")
    r = r[(r.year == "2030") & (r.metric == "avg_mw")].set_index("scenario")
    vals = [("Visible routes\n(time-bound sites)", r.loc["model base: time-bound headroom sites", "p50"], BLUE),
            ("Needed for\nMVZ low", r.loc["low", "p50"], MVZ_LOW),
            ("Needed for\nMVZ high", r.loc["high", "p50"], MVZ_HIGH)]
    fig, ax = plt.subplots(figsize=(6.6, 3.0))
    for i, (lab, v, c) in enumerate(vals):
        ax.barh(i, v, color=c, height=0.55)
        ax.text(v + 15, i, f"{round(v / 10) * 10:,.0f} MW", va="center", fontsize=9)
    ax.set_yticks(range(3))
    ax.set_yticklabels([v[0] for v in vals], fontsize=8.5)
    ax.set_xlabel("New data-centre load running in 2030 (average MW), P50")
    ax.set_xlim(0, 1350)
    ax.grid(axis="y", visible=False)
    save(fig, "fig_5_2_needed")


def fig_pool() -> None:
    ps = pd.read_csv(RES / "dc_pool_sweep.csv")
    lab = ["Base\n0.5 to 1.2 GW", "2.1 GW\n(TenneT NH)", "3.0 GW\n(national)"]
    fig, ax = plt.subplots(figsize=(6.8, 3.4))
    x = np.arange(len(ps))
    ax.bar(x, ps.growth_2030_mw_p50, color=BLUE, width=0.5, label="Model 2030 growth, P50")
    ax.errorbar(x, ps.growth_2030_mw_p50, yerr=[ps.growth_2030_mw_p50 - ps.growth_2030_mw_p10,
                                                ps.growth_2030_mw_p90 - ps.growth_2030_mw_p50],
                fmt="none", ecolor=INK, capsize=4, lw=1.2, label="P10 to P90")
    for i, v in enumerate(ps.growth_2030_mw_p50):
        ax.text(i + 0.27, v, f"{round(v / 10) * 10:,.0f}", va="center", fontsize=8.5)
    for col, key, txt in ((MVZ_LOW, "mvz_low_growth_mw", "MVZ low"), (MVZ_HIGH, "mvz_high_growth_mw", "MVZ high")):
        y = ps[key].iloc[0]
        ax.axhline(y, color=col, ls="--", lw=1.8)
        ax.text(2.45, y + 25, f"{txt} {round(y / 10) * 10:,.0f} MW", ha="right", fontsize=8.5, color=INK)
    ax.set_xticks(x)
    ax.set_xticklabels(lab, fontsize=8.5)
    ax.set_ylabel("Growth 2025 to 2030 (average MW)")
    ax.set_ylim(0, 1450)
    ax.legend(loc="upper left", fontsize=8)
    ax.grid(axis="x", visible=False)
    save(fig, "fig_5_3_pool")


def fig_lead() -> None:
    s = pd.read_csv(RES / "dc_lead_time_scan.csv")
    paths = pd.read_csv(RES / "dash_mvz_paths.csv")
    lo = float(paths[(paths.scenario == "low") & (paths.year == 2030)].twh.iloc[0])
    hi = float(paths[(paths.scenario == "high") & (paths.year == 2030)].twh.iloc[0])
    be = float(s.breakeven_growth_basis.iloc[0])
    fig, ax = plt.subplots(figsize=(6.8, 3.3))
    ax.plot(s.lead_mid_yr, s.p50_2030, "-o", color=MODEL, lw=2, ms=4, label="Model 2030 P50 (queue outside the 7 areas connects)")
    ax.axhline(lo, color=MVZ_LOW, ls="--", lw=1.6, label="MVZ low 2030 (growth basis)")
    ax.axhline(hi, color=MVZ_HIGH, ls="--", lw=1.6, label="MVZ high 2030 (growth basis)")
    ax.axvline(be, color=GREY, ls=":", lw=1.2)
    ax.text(be + 0.05, 3.0, f"break-even\n{be:.1f} yr", fontsize=8.5, color=INK)
    ax.axhline(9.4, color=BLUE, lw=1, alpha=0.5)
    ax.text(5.95, 8.4, "visible routes only: 9.4", fontsize=8, ha="right", color=INK)
    ax.set_xlabel("Mean lead time to connect outside the seven congested areas (years)")
    ax.set_ylabel("Data-centre use 2030 (TWh)")
    ax.set_ylim(0, 27)
    ax.legend(loc="lower left", fontsize=7.5)
    save(fig, "fig_5_4_lead")


def fig_need() -> None:
    v = pd.read_csv(RES / "volume_draws_dy2029_30.csv.gz")
    fig, (a1, a2) = plt.subplots(1, 2, figsize=(7.8, 3.3))
    a1.hist(v.gap_2030_gw * 1000, bins=60, color=BLUE, alpha=0.8)
    a1.axvline(400, color=VERMILLION, lw=1.8, ls="--")
    a1.text(410, a1.get_ylim()[1] * 0.9, "0.4 GW\ncoordinated need", fontsize=8, color=INK)
    a1.set_xlabel("Gap to MVZ high, 2030 (MW of flat load)")
    a1.set_ylabel("Number of draws (of 10,000)")
    a1.set_title("Gap per draw", fontsize=9.5, loc="left")
    g50 = float(np.median(v.gap_2030_gw))
    x = np.linspace(0, 1.2, 200)
    a2.plot(x * 1000, np.maximum(0.4 - (g50 - x), 0) * 1000, color=BLUE, lw=2, label="Coordinated")
    a2.plot(x * 1000, np.maximum(3.7 - (g50 - x), 0) * 1000, color=VERMILLION, lw=2, label="Only NL")
    x10, x90 = 160, 490
    a2.axvspan(x10, x90, color=GREY, alpha=0.15, lw=0)
    a2.text((x10 + x90) / 2, 1500, "X: 160 to 490 MW\n(ICT share 25% to 0%)", ha="center", fontsize=7.8)
    a2.set_xlabel("Extra new data-centre load by 2030 (MW)")
    a2.set_ylabel("Dutch firm capacity to add (MW)")
    a2.set_title("Dutch need, P50 draw", fontsize=9.5, loc="left")
    a2.set_ylim(0, 4200)
    a2.legend(loc="center right", fontsize=8)
    fig.tight_layout()
    save(fig, "fig_5_5_need")


def fig_supply() -> None:
    from src import procurement as pr
    s = pd.read_csv(RES / "procurement_supply_curve.csv")
    d = pd.read_csv(RES / "procurement_designs.csv")
    d = d[(d.extra_mw == 0) & (d.market == "pay-as-clear, stepped supply")].set_index("case")
    cone = pr.net_cone(pr.Market())
    fig, ax = plt.subplots(figsize=(7.2, 3.6))
    x = np.r_[0, s.cum_gw.to_numpy(), 20.5]
    y = np.r_[s.bid.to_numpy(), cone, cone]
    ax.step(x, y, where="post", color=INK, lw=1.8)
    for case, col in (("coordinated", BLUE), ("only NL", VERMILLION)):
        vi, vh = d.loc[case, "v_i_p50"], d.loc[case, "v_h_gw"]
        ax.axvline(vh, color=col, lw=1.8)
        ax.axvline(vi, color=col, lw=1.4, ls=":")
        if case == "only NL":
            ax.text(vh + 0.1, 69, f"only NL: MVZ high\n{vh:.1f} GW", fontsize=7.5, color=INK)
        else:
            ax.text(vi - 0.15, 48, f"coordinated:\nP50 need {vi:.1f} GW (dotted)\nMVZ high {vh:.1f} GW",
                    fontsize=7.5, color=INK, ha="right")
    ax.text(0.3, 4, "price takers", fontsize=7.5, color=GREY)
    ax.text(5.5, 8, "existing gas", fontsize=7.5, color=GREY)
    ax.text(15.4, 38, "closing gas\nkept", fontsize=7.5, color=GREY, ha="left")
    ax.text(18.65, 54, "new OCGT", fontsize=7.5, color=GREY)
    ax.set_xlim(0, 20.5)
    ax.set_ylim(0, 78)
    ax.set_xlabel("Derated capacity (GW)")
    ax.set_ylabel("Bid (kEUR per MW per year)")
    save(fig, "fig_5_6_supply")


def fig_designs() -> None:
    d = pd.read_csv(RES / "procurement_designs.csv")
    d = d[d.extra_mw == 0]
    order = ["pay-as-clear, stepped supply", "pay-as-clear, sloped demand", "pay-as-clear, sloped demand, existing capped at 30",
             "pay-as-clear, sloped demand, existing capped at 25", "pay-as-bid"]
    labs = ["Stepped", "Sloped\n(default)", "Sloped,\ncap 30", "Sloped,\ncap 25", "Pay-as-bid\n(lower bound)"]
    fig, axes = plt.subplots(1, 2, figsize=(7.8, 3.4), sharey=True)
    for ax, case in zip(axes, ("coordinated", "only NL")):
        sub = d[d.case == case].set_index("market").loc[order]
        x = np.arange(len(order))
        ax.bar(x, sub.volume_part_mean, color=SKY, width=0.6, label="(a) extra MW at the old price")
        ax.bar(x, sub.step_on_extra_mean, bottom=sub.volume_part_mean, color=BLUE, width=0.6,
               label="(b) price step on the extra MW")
        ax.bar(x, sub.step_on_need_mean, bottom=sub.volume_part_mean + sub.step_on_extra_mean, color=ORANGE, width=0.6,
               label="(c) price step on MW bought anyway")
        for i, (t, r) in enumerate(zip(sub.over_cost_mean, sub.inframarginal_per_extra)):
            ax.text(i, t + 8, f"{t:,.0f}\n(c/(a+b) {r:.1f})", ha="center", fontsize=7)
        ax.set_xticks(x)
        ax.set_xticklabels(labs, fontsize=7.5)
        ax.set_title("Coordinated" if case == "coordinated" else "Only NL", fontsize=9.5, loc="left")
        ax.grid(axis="x", visible=False)
    axes[0].set_ylabel("Over-forecast cost (EUR M per year)")
    axes[0].set_ylim(0, 440)
    axes[0].legend(loc="upper right", fontsize=8)
    fig.tight_layout()
    save(fig, "fig_5_7_designs")


def fig_connection() -> None:
    d = pd.read_csv(RES / "procurement_designs.csv")
    fig, ax = plt.subplots(figsize=(6.8, 3.3))
    for (case, mk), col, ls in ((("coordinated", "pay-as-clear, sloped demand"), BLUE, "-"),
                                (("coordinated", "pay-as-clear, stepped supply"), BLUE, "--"),
                                (("only NL", "pay-as-clear, sloped demand"), VERMILLION, "-"),
                                (("only NL", "pay-as-clear, stepped supply"), VERMILLION, "--")):
        s = d[(d.case == case) & (d.market == mk)].sort_values("extra_mw")
        ax.plot(s.extra_mw, s.over_cost_mean, ls, color=col, lw=2, marker="o", ms=4,
                label=f"{case}, {'sloped' if 'sloped' in mk else 'stepped'}")
    ax.axhline(0, color=GREY, lw=1)
    ax.set_xlabel("Extra new data-centre load running by 2030 (MW)")
    ax.set_ylabel("Over-forecast cost (EUR M per year)")
    ax.legend(fontsize=8)
    save(fig, "fig_5_8_connection")


def fig_policies() -> None:
    p = pd.read_csv(RES / "procurement_policies.csv")
    p = p[(p.mothball == 0.3) & (p.extra_mw == 0)]
    names = {"Buy MVZ high at T-4": "MVZ high at T-4",
             "MVZ high system with the MVZ low data-centre path, at T-4": "MVZ low DC path at T-4",
             "Buy P50 need at T-4, rest at T-1": "P50 at T-4, rest at T-1",
             "Newsvendor at T-4, no T-1 (supply-curve prices)": "Newsvendor at T-4",
             "Two-stage optimum (T-4 then T-1)": "Two-stage optimum"}
    fig, axes = plt.subplots(1, 2, figsize=(7.8, 3.3))
    for ax, case in zip(axes, ("coordinated", "only NL")):
        s = p[p.case == case].set_index("policy").loc[list(names)]
        y = np.arange(len(s))
        ax.barh(y, s.t4_cost, color=BLUE, height=0.55, label="T-4")
        ax.barh(y, s.t1_cost, left=s.t4_cost, color=SKY, height=0.55, label="T-1")
        ax.barh(y, s.shortfall_cost, left=s.t4_cost + s.t1_cost, color=VERMILLION, height=0.55, label="Shortfall value")
        for i, t in enumerate(s.total):
            ax.text(t + 10, i, f"{t:,.0f}", va="center", fontsize=8)
        ax.set_yticks(y)
        ax.set_yticklabels(list(names.values()) if case == "coordinated" else [], fontsize=8)
        ax.invert_yaxis()
        ax.set_title("Coordinated" if case == "coordinated" else "Only NL", fontsize=9.5, loc="left")
        ax.set_xlabel("Expected cost (EUR M per year)")
        ax.set_xlim(0, 1300)
        ax.grid(axis="y", visible=False)
    axes[1].legend(loc="lower right", fontsize=7.5)
    fig.tight_layout()
    save(fig, "fig_5_9_policies")


GROUP_COL = {"households": BLUE, "other small users": SKY, "industry": GREEN, "data centres": YELLOW}


def fig_shares() -> None:
    g = pd.read_csv(RES / "allocation_group_shares.csv")
    g = g[g.dc == "P50 draw"].set_index("rule")
    rows = [("Energy (R0)", "R0 per kWh"), ("R1 top 100, NL", "R1 top 100 NL"), ("R1 top 100, combined", "R1 top 100 combined"),
            ("R2 NL single node", "R2 NL single node"), ("R2 combined", "R2 combined"),
            ("R3 windows, ACM draft", "R3 windows ACM draft, large on R2 combined"),
            ("R3 windows, steep", "R3 windows steep, large on R2 combined"),
            ("R3 windows, peak only", "R3 windows peak only, large on R2 combined")]
    fig, ax = plt.subplots(figsize=(7.4, 3.6))
    y = np.arange(len(rows))
    left = np.zeros(len(rows))
    for grp, col in GROUP_COL.items():
        v = np.array([g.loc[r[1], grp] for r in rows])
        ax.barh(y, v, left=left, color=col, edgecolor="white", height=0.65, label=grp)
        if grp in ("households", "other small users"):
            for i, (l, vv) in enumerate(zip(left, v)):
                ax.text(l + 0.01, i, f"{vv:.1%}", va="center", fontsize=7.5, color="white" if grp == "households" else INK)
        left += v
    ax.set_yticks(y)
    ax.set_yticklabels([r[0] for r in rows], fontsize=8)
    ax.invert_yaxis()
    ax.set_xlim(0, 1)
    ax.set_xlabel("Share of total cost")
    ax.xaxis.set_major_formatter(matplotlib.ticker.PercentFormatter(1.0))
    ax.legend(loc="upper center", bbox_to_anchor=(0.5, -0.17), ncol=4, fontsize=8)
    ax.grid(axis="y", visible=False)
    save(fig, "fig_5_10_shares")


def _ref_coord_cost() -> float:
    cp = pd.read_csv(RES / "v3_cisaf_policies.csv")
    row = cp[(cp.policy == "Buy MVZ high at T-4 (100%, not compliant)") & (cp.design == "sloped")
             & (cp.case == "coordinated") & (cp.bid_rule == "default") & cp.t1_new]
    return float(row.total.iloc[0])


def _arch_table(cost: float) -> pd.DataFrame:
    from src import dashboard_model as dm
    dc0 = dm.dc_twh(0)
    return pd.DataFrame({r: {a: dm.eur_archetype(cost, r, dc0, a) for a in dm.archetypes()}
                         for r in ("R0 per kWh", "R3", "R2 combined")})


def fig_archetypes() -> None:
    t = _arch_table(_ref_coord_cost())
    fig, ax = plt.subplots(figsize=(7.6, 3.6))
    y = np.arange(len(t))
    h = 0.27
    for k, (r, col, lab) in enumerate((("R0 per kWh", LIGHT_GREY, "Per kWh (R0)"), ("R3", BLUE, "Planned windows (R3)"),
                                       ("R2 combined", ORANGE, "Cost-reflective (R2 combined)"))):
        ax.barh(y + (k - 1) * h, t[r], height=h, color=col, label=lab)
        if r == "R3":
            for i, v in enumerate(t[r]):
                ax.text(v + 0.3, i, f"{v:.1f}", va="center", fontsize=7.5)
    ax.set_yticks(y)
    ax.set_yticklabels(t.index, fontsize=8)
    ax.invert_yaxis()
    ax.set_xlabel("EUR per household per year, excluding VAT")
    ax.legend(loc="lower right", fontsize=7.5)
    ax.grid(axis="y", visible=False)
    save(fig, "fig_5_11_archetypes")


def fig_levers() -> None:
    t = _arch_table(_ref_coord_cost())
    lev = {"Smart EV charging": ("+ EV unmanaged", "+ EV smart (avoids 17 to 23 h)"),
           "Flexible heat pump": ("+ heat pump", "+ heat pump, flexible"),
           "Home battery (with PV)": ("+ PV", "+ PV and home battery")}
    fig, ax = plt.subplots(figsize=(7.0, 3.0))
    y = np.arange(len(lev))
    for k, (r, col, lab) in enumerate((("R3", BLUE, "Planned windows (R3)"), ("R2 combined", ORANGE, "Cost-reflective (R2 combined)"))):
        v = [t.loc[a, r] - t.loc[b, r] for a, b in lev.values()]
        ax.barh(y + (k - 0.5) * 0.36, v, height=0.36, color=col, label=lab)
        for i, vv in enumerate(v):
            ax.text(vv + 0.1, i + (k - 0.5) * 0.36, f"{vv:.1f}", va="center", fontsize=8)
    ax.set_yticks(y)
    ax.set_yticklabels(list(lev), fontsize=8.5)
    ax.invert_yaxis()
    ax.set_xlabel("Saving (EUR per household per year)")
    ax.set_xlim(0, 9.5)
    ax.legend(loc="center right", fontsize=8)
    ax.grid(axis="y", visible=False)
    save(fig, "fig_5_12_levers")


def fig_waterfall() -> None:
    from src import dashboard_model as dm
    e = dm.policy_eval("coordinated", dm.POLICIES[0], 0.0, 0.0, "Pay-as-clear, sloped demand (default)", "No cap")
    k = dm.shares("R3", dm.dc_twh(0))["households"] * 1e6 / dm.HOUSEHOLDS
    parts = [("Cost of each draw's\nown need", e["cost_own_need"] * k, GREEN),
             ("Over-forecast (a):\nextra MW,\nold price", e["volume_part"] * k, SKY),
             ("Over-forecast (b):\nstep on\nextra MW", e["step_on_extra"] * k, BLUE),
             ("Over-forecast (c):\nstep on MW\nbought anyway", e["step_on_need"] * k, ORANGE)]
    fig, ax = plt.subplots(figsize=(6.8, 3.4))
    base = 0.0
    for i, (lab, v, col) in enumerate(parts):
        ax.bar(i, v, bottom=base, color=col, width=0.55)
        ax.text(i, base + v + 0.25, f"{v:.1f}", ha="center", fontsize=9)
        base += v
    ax.bar(4, base, color=INK, width=0.55)
    ax.text(4, base + 0.25, f"{base:.1f}", ha="center", fontsize=9, weight="bold")
    ax.set_xticks(range(5))
    ax.set_xticklabels([p[0] for p in parts] + ["Average household\n(buy for MVZ high)"], fontsize=8)
    ax.set_ylabel("EUR per household per year")
    ax.set_ylim(0, 20)
    ax.grid(axis="x", visible=False)
    save(fig, "fig_5_13_waterfall")


def fig_xb_reg() -> None:
    xb = pd.read_csv(RES / "dd_cross_border.csv")
    reg = pd.read_csv(RES / "dd_regulatory.csv")
    fig, (a1, a2) = plt.subplots(1, 2, figsize=(8.2, 3.6))

    # Left panel: cross-border regime & MEC sweep (default r=0.5, IPC=30, shaded PAB vs clear)
    xb30 = xb[(xb.ipc == 30.0) & (xb.bid_rule == "default")]
    for reg_name, bids, col, ls, lab in (
        ("OnlyNL_with_XB_relief", "clear", VERMILLION, "--", "Only NL, pay-as-cleared"),
        ("OnlyNL_with_XB_relief", "shaded", VERMILLION, "-", "Only NL, shaded PAB"),
        ("Nov18_explicit_Y1_XB", "clear", BLUE, "--", "Nov 18 Y-1 XB (coord.), clear"),
        ("Nov18_explicit_Y1_XB", "shaded", BLUE, "-", "Nov 18 Y-1 XB (coord.), shaded PAB"),
    ):
        s = xb30[(xb30.xb_regime == reg_name) & (xb30.bids == bids)].groupby("mec_gw")["total_social_cost_mvz_high"].mean()
        if reg_name == "Nov18_explicit_Y1_XB":
            derog = float(xb30[(xb30.xb_regime == "July_derogation") & (xb30.bids == bids)].total_social_cost_mvz_high.iloc[0])
            s = pd.concat([pd.Series({0.0: derog}), s]).sort_index()
        a1.plot(s.index, s.to_numpy(), ls, color=col, lw=2, marker="o", ms=4, label=lab)
    a1.set_xlabel("Maximum entry capacity MEC (GW)")
    a1.set_ylabel("Social cost incl. shortfall (EUR M/yr)")
    a1.set_title("Cross-border relief & Y-1 XB entry", fontsize=9.5, loc="left")
    a1.set_xticks([0.0, 1.5, 2.5, 3.7])
    a1.set_ylim(0, 2350)
    a1.legend(loc="upper right", fontsize=7)

    # Right panel: regulatory levers around coordinated shaded PAB (445.8 M/yr, IPC=30, default)
    r30 = reg[(reg.case == "coordinated") & (reg.ipc == 30.0) & (reg.bid_rule == "default") & (reg.bids == "shaded")].set_index("lever")
    from src import procurement as pr
    short_p = pr.SHORT_COST
    levs = [
        ("gas_viable_no_exit", "Closing gas viable (50% energy share)", 0.0),
        ("sde_excluded", "SDE++ CRM payment EUR 0", 0.0),
        ("dsr_eraa_split_0.85", "DSR shedding ERAA 0.85", 0.0),
        ("voll_sloped_68.9", "VoLL-sloped (68.9 kEUR/MWh)", 0.0),
        ("voll_sloped_30.0", "VoLL-sloped (30.0 kEUR/MWh)", 0.0),
        ("art22_no_retiring", "Art. 22: 0% retiring gas proxy (incl. shortfall)", 1.0),
        ("art22_plus_1.2gw_ocgt", "Art. 22 proxy + 1.2 GW OCGT excl. (incl. shortfall)", 1.0),
    ]
    labels, deltas = [], []
    for key, lab, use_short in levs:
        d_val = float(r30.loc[key, "delta_cost_vs_base"]) + use_short * float(r30.loc[key, "unserved_gw_mvz_high"]) * short_p
        labels.append(lab)
        deltas.append(d_val)
    y = np.arange(len(labels))
    cols = [BLUE if v < 0 else VERMILLION for v in deltas]
    a2.barh(y, deltas, color=cols, height=0.6)
    a2.axvline(0, color=INK, lw=1.1)
    for i, v in enumerate(deltas):
        off = -6 if v < 0 else 6
        ha = "right" if v < 0 else "left"
        a2.text(v + off, i, f"{v:+.0f}", va="center", ha=ha, fontsize=7.5)
    a2.set_yticks(y, labels, fontsize=7.5)
    a2.invert_yaxis()
    a2.set_xlim(-180, 480)
    a2.set_xlabel("Change vs base 446 M (EUR M/yr)")
    a2.set_title("2029-30 regulatory levers (coord. shaded)", fontsize=9.5, loc="left")
    a2.grid(axis="y", visible=False)
    fig.tight_layout()
    save(fig, "fig_5_14_xb_reg")


# ------------------------------------------------------------------ Chapter 7
def tornado_rows() -> pd.DataFrame:
    from src import procurement as pr
    dd = pd.read_csv(RES / "dd_costs.csv")
    reg = pd.read_csv(RES / "dd_regulatory.csv")
    xb = pd.read_csv(RES / "dd_cross_border.csv")

    dd_base = dd[(dd.y1_regime == "1yr_non_bankable") & (dd.mothball == 0.3) & (dd.case == "coordinated")]
    base = float(dd_base[(dd_base.bid_rule == "default") & (dd_base.ipc == 30.0) & (dd_base.bids == "shaded")].cost_mvz_high.iloc[0])

    # Systemic EUR M/yr sensitivities around 2029-30 design-direction base (coordinated, shaded PAB, IPC=30, default r=0.5)
    pab_cost = float(dd_base[(dd_base.bid_rule == "default") & (dd_base.ipc == 30.0) & (dd_base.bids == "cost")].cost_mvz_high.iloc[0])
    clear_cost = float(dd_base[(dd_base.bid_rule == "default") & (dd_base.ipc == 30.0) & (dd_base.bids == "clear")].cost_mvz_high.iloc[0])
    ev_cost = float(dd_base[(dd_base.bid_rule == "default") & (dd_base.ipc == 30.0) & (dd_base.bids == "shaded")].cost_evidence.iloc[0])
    ipc25_cost = float(dd_base[(dd_base.bid_rule == "default") & (dd_base.ipc == 25.0) & (dd_base.bids == "shaded")].cost_mvz_high.iloc[0])
    be_shaded = float(dd_base[(dd_base.bid_rule == "Belgian-calibrated") & (dd_base.ipc == 30.0) & (dd_base.bids == "shaded")].cost_mvz_high.iloc[0])

    r30 = reg[(reg.case == "coordinated") & (reg.ipc == 30.0) & (reg.bid_rule == "default") & (reg.bids == "shaded")].set_index("lever")
    viable = float(r30.loc["gas_viable_no_exit", "cost_mvz_high"])
    art22_noret = float(r30.loc["art22_no_retiring", "cost_mvz_high"]) + float(r30.loc["art22_no_retiring", "unserved_gw_mvz_high"]) * pr.SHORT_COST
    sde_ex = float(r30.loc["sde_excluded", "cost_mvz_high"])
    voll30 = float(r30.loc["voll_sloped_30.0", "cost_mvz_high"])
    dsr85 = float(r30.loc["dsr_eraa_split_0.85", "cost_mvz_high"])

    xb_nov18 = float(xb[(xb.xb_regime == "Nov18_explicit_Y1_XB") & (xb.mec_gw == 3.7) & (xb.ipc == 30.0)
                        & (xb.bid_rule == "default") & (xb.bids == "shaded")].cost_mvz_high.mean())

    rows = [
        ("Pricing & bid shading (cost PAB / pay-as-clear)", pab_cost, clear_cost),
        ("Closing gas viable (50% energy share) / Art. 22 0% ret. proxy (social)", viable, art22_noret),
        ("Sizing Y-1 volume to evidence vs MVZ high", ev_cost, base),
        ("Explicit Y-1 cross-border entry (MEC 0 / 3.7 GW)", base, xb_nov18),
        ("Intermediate price cap IPC (25 / 30 kEUR/MW)", ipc25_cost, base),
        ("SDE++ exclusion (Waste & RES CRM = EUR 0)", sde_ex, base),
        ("VoLL-sloped demand curve (vertical / 30 kEUR/MWh)", base, voll30),
        ("Bid rule under shaded PAB (50% / 28% energy share)", base, be_shaded),
        ("DSR ERAA 0.85 split vs MVZ blended ratio", dsr85, base),
    ]
    df = pd.DataFrame(rows, columns=["assumption", "a", "b"])
    df["lo"], df["hi"] = df[["a", "b"]].min(axis=1), df[["a", "b"]].max(axis=1)
    df["base"] = base
    return df.assign(span=df.hi - df.lo).sort_values("span")


def fig_tornado() -> None:
    df = tornado_rows()
    df.round(2).to_csv(OUT / "tornado_values.csv", index=False)
    base = float(df.base.iloc[0])
    fig, ax = plt.subplots(figsize=(7.8, 3.8))
    y = np.arange(len(df))
    ax.barh(y, df.hi - base, left=base, color=VERMILLION, height=0.55)
    ax.barh(y, df.lo - base, left=base, color=BLUE, height=0.55)
    for i, (lo, hi) in enumerate(zip(df.lo, df.hi)):
        if lo < base - 1.0:
            ax.text(lo - 4, i, f"{lo:,.0f}", va="center", ha="right", fontsize=8)
        if hi > base + 1.0:
            ax.text(hi + 4, i, f"{hi:,.0f}", va="center", fontsize=8)
    ax.axvline(base, color=INK, lw=1.2)
    ax.text(base, len(df) - 0.3, f"shaded PAB base {base:,.0f}", ha="center", fontsize=8.5)
    ax.set_yticks(y)
    ax.set_yticklabels(df.assumption, fontsize=8)
    ax.set_xlabel("Systemic annual cost (EUR M per year)\ncoordinated 2029-30 Y-1, IPC 30, default 50% energy share", fontsize=9)
    ax.set_xlim(175, 600)
    ax.grid(axis="y", visible=False)
    fig.tight_layout()
    save(fig, "fig_7_1_tornado")


# ------------------------------------------------------------------ Checkpoint 3 & Brief figures
RULE_COL = {"default": BLUE, "Belgian-calibrated": ORANGE}
RULE_LAB = {"default": "Default bid rule (r = 0.5)", "Belgian-calibrated": "Belgian-calibrated (r = 0.28)"}
VERM_FILL = (213 / 255, 94 / 255, 0, 0.16)


def c1() -> None:
    d = pd.read_csv(RES / "v3_c3_reservation.csv")
    d = d[(d.e == 0) & (d.design == "sloped") & (d.case == "coordinated")].set_index("bid_rule")
    d["remainder"] = d.saving - d.over_forecast_pf - d.segmentation      # = -(C_2 - PF_2)
    parts = [("over_forecast_pf", "Over-forecast (bias)", VERMILLION), ("segmentation", "Two auctions (segmentation)", SKY),
             ("remainder", "Remainder (buying under uncertainty)", GREY)]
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
                    va="center", fontsize=9, color=INK)
    ax.set_yticks(range(len(rules)), [RULE_LAB[r] for r in rules])
    ax.invert_yaxis()
    ax.set_xlabel("EUR M per year, coordinated case, sloped design")
    ax.set_xlim(0, 270)
    ax.legend(loc="lower right", fontsize=8.5)
    save(fig, "fig_cp3_c1_value_of_information")


def c2() -> None:
    d = pd.read_csv(RES / "v3_c2_firmness.csv")
    d = d[(d.design == "sloped") & (d.case == "coordinated")]
    nl = chr(10)
    pick = [("V1 bring your own firmness", 1.0, "V1 own firm capacity" + nl + "(all new sites)"),
            ("V2 adequacy-only interruptible contract (proposal)", 1.0,
             "V2 interruptible contract" + nl + "(proposal, all new sites)"),
            ("V3 existing backup counts", 0.5, "V3 existing backup" + nl + "(0.5 GW derated)")]
    bars = [("consumer_saving_cisaf", "Consumer cost saving", GREEN), ("dc_cost", "Cost borne by data centres", VERMILLION),
            ("system_saving_cisaf", "System resource cost saving", BLUE)]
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
    save(fig, "fig_cp3_c2_firmness")


def c3() -> None:
    d = pd.read_csv(RES / "v3_c3_reservation.csv")
    d = d[(d.design == "sloped") & (d.case == "coordinated")].sort_values("e")
    fig, ax = plt.subplots(figsize=(7.2, 3.4))
    for rule, g in d.groupby("bid_rule"):
        ax.plot(g.e * 100, g.over_cost, "-o", color=RULE_COL[rule], lw=2, ms=6, label=RULE_LAB[rule])
        for x, y in zip(g.e * 100, g.over_cost):
            ax.annotate(f"{y:.0f}", (x, y), xytext=(0, 7), textcoords="offset points", ha="center", fontsize=8.5)
    ax.axvline(57, color=GREY, lw=1, ls="--")
    ax.annotate("AEP Ohio: 57% of\nrequested MW left", (57, 120), xytext=(4, 0), textcoords="offset points", fontsize=8.5)
    ax.axvline(-42, color=GREY, lw=1, ls=":")
    ax.annotate("Counterpoint: forecast\nrises (85% / 60%)", (-42, 120), xytext=(4, 0), textcoords="offset points", fontsize=8.5)
    ax.set_xlabel("Share of the queued new-site MW behind MVZ high that leaves (%)")
    ax.set_ylabel("Over-forecast cost (EUR M per year)")
    ax.set_ylim(0, 240)
    ax.legend(loc="lower left", fontsize=8.5)
    save(fig, "fig_cp3_c3_reservation")


def c4() -> None:
    d = pd.read_csv(RES / "v3_c4_scans.csv")
    d = d[d.scan == "demand scale"]
    fig, ax = plt.subplots(figsize=(7.2, 3.4))
    ax.plot(d.dc_2030_p50, d.share_coord_need * 100, "-o", color=BLUE, lw=2, ms=5, label="Coordinated need returns")
    ax.plot(d.dc_2030_p50, d.share_reach_mvz_high * 100, "-s", color=VERMILLION, lw=2, ms=5, label="Demand reaches MVZ high (20.0 TWh)")
    bt = pd.read_csv(RES / "v3_backtest_corrected.csv")
    x_bt = float(bt[bt.correction == "mean"].dc_2030_p50.iat[0])
    ax.axvline(x_bt, color=GREY, lw=1, ls="--")
    ax.annotate(f"Back-test-corrected\nmedian {x_bt:.1f} TWh", (x_bt, 92), xytext=(4, 0), textcoords="offset points", fontsize=8.5)
    x0 = float(d.dc_2030_p50.iat[0])
    ax.axvline(x0, color=GREY, lw=1, ls=":")
    ax.annotate(f"Model median\n{x0:.1f} TWh", (x0, 70), xytext=(4, 0), textcoords="offset points", fontsize=8.5)
    ax.set_xlabel("Median data-centre use in 2030 (TWh), all draws scaled together")
    ax.set_ylabel("Share of draws (%)")
    ax.set_ylim(0, 105)
    ax.legend(loc="center right", fontsize=8.5)
    save(fig, "fig_cp3_c4_flip_demand")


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
            ax.barh(i, a.t4_cost, color=BLUE, height=0.55, label="T-4 cost (default bids)" if i == 0 else None)
            ax.barh(i, a.t1_cost, left=a.t4_cost, color=SKY, height=0.55, edgecolor="white", linewidth=2,
                    label="T-1 cost (default bids)" if i == 0 else None)
            ax.plot(b.total, i, "D", color=ORANGE, ms=7, markeredgecolor="white",
                    label="Total, Belgian-calibrated bids" if i == 0 else None)
            txt = f"{a.total:,.0f}" if round(a.total) == round(b.total) else f"{a.total:,.0f} to {b.total:,.0f}"
            ax.annotate(txt, (max(a.total, b.total), i), xytext=(8, 0), textcoords="offset points", va="center",
                        fontsize=8, color=INK)
        ax.set_yticks(y, [n[1] for n in names], fontsize=8)
        ax.set_title("Coordinated" if case == "coordinated" else "Only NL", fontsize=9.5, loc="left")
        ax.set_xlabel("Expected cost (EUR M per year)")
        ax.set_xlim(0, 1450)
        ax.grid(axis="y", visible=False)
    axes[0].invert_yaxis()
    h, lab = axes[0].get_legend_handles_labels()
    fig.legend(h, lab, loc="lower center", ncol=3, fontsize=8, frameon=False)
    fig.tight_layout(rect=(0, 0.08, 1, 1))
    save(fig, "fig_5_9_cisaf")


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
    ax.fill_between([2029, 2031.0], lo_t, hi_t, color=VERM_FILL, lw=0, zorder=0)
    ax.annotate("", xy=(2029, (lo_t + hi_t) / 2), xytext=(2024.5, (lo_t + hi_t) / 2),
                arrowprops=dict(arrowstyle="->", color=VERMILLION, lw=1))
    ax.text(2018.1, (lo_t + hi_t) / 2, f"2030 trigger: the Dutch need returns above {lo_t:.1f} (ICT 25%)"
            + chr(10) + f"to {hi_t:.1f} TWh (ICT 0%) in TenneT's coordinated run", va="center", ha="left", fontsize=8,
            color=VERMILLION)
    ax.fill_between(fan.year, fan.p10, fan.p90, color=SKY, alpha=0.35, lw=0, label="Model P10 to P90")
    ax.plot(fan.year, fan.p50, color=BLUE, lw=2.2, label="Model P50 (visible-routes floor)")
    ax.errorbar([2030.25], [c50], yerr=[[c50 - c10], [c90 - c50]], fmt="D", color=BLUE, mfc="white", ms=6,
                elinewidth=5, ecolor=SKY, capsize=0, label="Back-test-corrected 2030," + chr(10) + "P50 and P10 to P90")
    ax.errorbar([2030.65], [15.6], yerr=[[15.6 - 8.1], [19.4 - 15.6]], fmt="s", color=GREEN, mfc="white", ms=6,
                elinewidth=2.4, ecolor=GREEN, capsize=3, label="PBL KEV 2026 (2030):" + chr(10) + "15.6 [8.1–19.4] TWh")
    ax.plot(hi.year, hi.twh, ":", marker="^", color=MVZ_HIGH, ms=6, lw=1.2,
            label="MVZ high growth on the CBS 2025 base" + chr(10) + "(published 2028 and 2030, lines between)")
    ys = sorted(y for y in CBS_GWH if 2018 <= y <= 2025)
    ax.plot(ys, [CBS_GWH[y] / 1000 for y in ys], "o", color=INK, ms=5, label="CBS measured")
    ax.set_xlim(2017.6, 2031.0)
    ax.set_ylim(0, 22.0)
    ax.set_xticks(range(2018, 2031, 2))
    ax.set_ylabel("Data-centre use (TWh a year)")
    ax.legend(loc="upper left", fontsize=7.5, ncol=2, columnspacing=1.2)
    fig.tight_layout()
    save(fig, "fig_brief_trigger")


def main() -> None:
    fig_fan()
    fig_needed()
    fig_pool()
    fig_lead()
    fig_need()
    fig_supply()
    fig_designs()
    fig_connection()
    fig_policies()
    fig_shares()
    fig_archetypes()
    fig_levers()
    fig_waterfall()
    fig_xb_reg()
    fig_tornado()
    fig_mvz_paths()
    fig_timeline()
    fig_belgian_crm()
    fig_windows()
    fig_queue()
    fig_method()
    fig_beta()
    fig_pool_ramp()
    fig_identity()
    fig_split_schematic()
    fig_single_node()
    c1()
    c2()
    c3()
    c4()
    cisaf()
    trigger()


if __name__ == "__main__":
    main()

"""Belgian CRM auction price check against our Dutch DY 2029-30 pay-as-bid range.

Belgium is the only directly comparable EU pay-as-bid capacity market with a similar North-West European
generation and interconnector mix, and Elia publishes average selected bids for each auction. Because the
raw Elia PDFs and extracts are not committed to git (Elia's site blocks automated downloads and terms forbid
republishing the reports), the verified auction averages are hardcoded below with exact document, date, URL,
and PDF page references, following src/backtest_belgium.py.

Run: python -m src.belgian_price_check
"""
from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
RESULTS = ROOT / "results"

ELIA_RESULTS_URL = "https://www.elia.be/en/grid-data/adequacy/crm-auction-results"
ELIA_COGEN_SLIDES_URL = "https://cdn.nimbu.io/s/uo3nd3c/assets/1763022845980/3_elia_crm.pdf"

# Verified Belgian CRM pay-as-bid auction averages (kEUR/MW/yr) from Elia auction reports (Oct 2025, Oct 2026)
# and Elia COGEN Vlaanderen slides (13 Nov 2025, PDF p. 3, Slide 11).
BELGIAN_AUCTIONS: list[dict[str, object]] = [
    dict(
        auction="Y-1 2025-26",
        avg_selected_keur_mw_yr=15.695,
        avg_submitted_ipc_keur_mw_yr=np.nan,
        avg_non_ipc_selected_keur_mw_yr=np.nan,
        bid_scope="Existing units subject to IPC",
        source="Elia COGEN slides (13 Nov 2025)",
        pdf_page="3 (Slide 11)",
        url=ELIA_COGEN_SLIDES_URL,
        note="Existing units under intermediate price cap (IPC).",
    ),
    dict(
        auction="Y-1 2026-27",
        avg_selected_keur_mw_yr=14.01333,
        avg_submitted_ipc_keur_mw_yr=15.43313,
        avg_non_ipc_selected_keur_mw_yr=np.nan,
        bid_scope="Selected bids subject to IPC",
        source="Elia auction report (30 Oct 2025)",
        pdf_page="6-7",
        url=ELIA_RESULTS_URL,
        note="4,555.56 MW selected; all selected bids were under the IPC.",
    ),
    dict(
        auction="Y-1 2027-28",
        avg_selected_keur_mw_yr=np.nan,
        avg_submitted_ipc_keur_mw_yr=10.11260,
        avg_non_ipc_selected_keur_mw_yr=np.nan,
        bid_scope="0 MW selected; submitted IPC bids",
        source="Elia auction report (29 Oct 2026)",
        pdf_page="6-7",
        url=ELIA_RESULTS_URL,
        note="No capacity selected (0 MW); submitted IPC bids averaged 10.11 kEUR/MW/yr.",
    ),
    dict(
        auction="Y-2 2027-28",
        avg_selected_keur_mw_yr=25.11554,
        avg_submitted_ipc_keur_mw_yr=np.nan,
        avg_non_ipc_selected_keur_mw_yr=np.nan,
        bid_scope="All selected bids (IPC split not published)",
        source="Elia auction report (30 Oct 2025)",
        pdf_page="6",
        url=ELIA_RESULTS_URL,
        note="3,237.96 MW selected; Elia masked the IPC / non-IPC split for confidentiality.",
    ),
    dict(
        auction="Y-2 2028-29",
        avg_selected_keur_mw_yr=21.64327,
        avg_submitted_ipc_keur_mw_yr=25.71741,
        avg_non_ipc_selected_keur_mw_yr=np.nan,
        bid_scope="Selected bids subject to IPC",
        source="Elia auction report (29 Oct 2026)",
        pdf_page="6-7",
        url=ELIA_RESULTS_URL,
        note="1,565.66 MW selected; no non-IPC bids selected.",
    ),
    dict(
        auction="Y-4 2025-26",
        avg_selected_keur_mw_yr=19.893,
        avg_submitted_ipc_keur_mw_yr=np.nan,
        avg_non_ipc_selected_keur_mw_yr=np.nan,
        bid_scope="Existing units subject to IPC",
        source="Elia COGEN slides (13 Nov 2025)",
        pdf_page="3 (Slide 11)",
        url=ELIA_COGEN_SLIDES_URL,
        note="Marked * in Elia slide: prices have not been updated after the re-run.",
    ),
    dict(
        auction="Y-4 2027-28",
        avg_selected_keur_mw_yr=25.825,
        avg_submitted_ipc_keur_mw_yr=np.nan,
        avg_non_ipc_selected_keur_mw_yr=np.nan,
        bid_scope="Existing units subject to IPC",
        source="Elia COGEN slides (13 Nov 2025)",
        pdf_page="3 (Slide 11)",
        url=ELIA_COGEN_SLIDES_URL,
        note="Existing units under IPC.",
    ),
    dict(
        auction="Y-4 2028-29",
        avg_selected_keur_mw_yr=25.832,
        avg_submitted_ipc_keur_mw_yr=np.nan,
        avg_non_ipc_selected_keur_mw_yr=np.nan,
        bid_scope="Existing units subject to IPC",
        source="Elia COGEN slides (13 Nov 2025)",
        pdf_page="3 (Slide 11)",
        url=ELIA_COGEN_SLIDES_URL,
        note="Existing units under IPC.",
    ),
    dict(
        auction="Y-4 2029-30",
        avg_selected_keur_mw_yr=25.38781,
        avg_submitted_ipc_keur_mw_yr=25.40647,
        avg_non_ipc_selected_keur_mw_yr=32.33356,
        bid_scope="Selected bids subject to IPC",
        source="Elia auction report (30 Oct 2025)",
        pdf_page="6-7",
        url=ELIA_RESULTS_URL,
        note="All selected avg 27.33; non-IPC selected avg 32.33; highest bid 74.30 kEUR/MW/yr.",
    ),
    dict(
        auction="Y-4 2030-31",
        avg_selected_keur_mw_yr=18.90681,
        avg_submitted_ipc_keur_mw_yr=24.29317,
        avg_non_ipc_selected_keur_mw_yr=16.26202,
        bid_scope="Selected bids subject to IPC",
        source="Elia auction report (29 Oct 2026)",
        pdf_page="6-7",
        url=ELIA_RESULTS_URL,
        note="769.28 MW selected; all selected avg 18.14; non-IPC selected avg 16.26 kEUR/MW/yr.",
    ),
]


def build_table() -> pd.DataFrame:
    dd = pd.read_csv(RESULTS / "dd_costs.csv")
    coord = dd[
        (dd.y1_regime == "1yr_non_bankable")
        & np.isclose(dd.mothball, 0.3)
        & (dd.case == "coordinated")
        & np.isclose(dd.ipc, 30.0)
    ]
    v_h = float(coord["v_h"].iloc[0])

    rows: list[dict[str, object]] = []
    for a in BELGIAN_AUCTIONS:
        price = a["avg_selected_keur_mw_yr"]
        implied_meur = float(price) * v_h if pd.notna(price) else np.nan
        rows.append(
            dict(
                record_type="belgian_auction",
                auction=a["auction"],
                avg_selected_keur_mw_yr=price,
                avg_submitted_ipc_keur_mw_yr=a["avg_submitted_ipc_keur_mw_yr"],
                avg_non_ipc_selected_keur_mw_yr=a["avg_non_ipc_selected_keur_mw_yr"],
                nl_coord_volume_gw=v_h,
                implied_nl_coord_cost_meur=implied_meur,
                bid_scope=a["bid_scope"],
                source=a["source"],
                pdf_page=a["pdf_page"],
                url=a["url"],
                note=a["note"],
            )
        )

    for bid_rule, bids, label in (
        ("default", "cost", "NL model: default bid rule, cost-based"),
        ("Belgian-calibrated", "cost", "NL model: Belgian-calibrated, cost-based"),
        ("default", "shaded", "NL model: default bid rule, shaded"),
        ("Belgian-calibrated", "shaded", "NL model: Belgian-calibrated, shaded"),
    ):
        r = coord[(coord.bid_rule == bid_rule) & (coord.bids == bids)].iloc[0]
        rows.append(
            dict(
                record_type="nl_model",
                auction=label,
                avg_selected_keur_mw_yr=float(r["avg_price_mvz_high"]),
                avg_submitted_ipc_keur_mw_yr=np.nan,
                avg_non_ipc_selected_keur_mw_yr=np.nan,
                nl_coord_volume_gw=v_h,
                implied_nl_coord_cost_meur=float(r["cost_mvz_high"]),
                bid_scope=f"DY 2029-30 Y-1 coordinated, IPC 30, {bids}",
                source="Own model (results/dd_costs.csv)",
                pdf_page="",
                url="",
                note=f"Exact model average price {float(r['avg_price_mvz_high']):.3f} kEUR/MW/yr.",
            )
        )

    return pd.DataFrame(rows)


def main() -> pd.DataFrame:
    df = build_table()
    out = RESULTS / "belgian_price_check.csv"
    df.to_csv(out, index=False)
    be = df[df.record_type == "belgian_auction"]
    lo = float(be["avg_selected_keur_mw_yr"].min())
    hi = float(be["avg_selected_keur_mw_yr"].max())
    v_h = float(be["nl_coord_volume_gw"].iloc[0])
    print(f"Coordinated NL volume: {v_h:.3f} GW")
    print(f"Belgian selected range: {lo:.2f} to {hi:.2f} kEUR/MW/yr -> EUR {lo * v_h:.1f} to {hi * v_h:.1f} M/yr")
    print(df[["record_type", "auction", "avg_selected_keur_mw_yr", "implied_nl_coord_cost_meur"]].round(2).to_string(index=False))
    return df


if __name__ == "__main__":
    main()

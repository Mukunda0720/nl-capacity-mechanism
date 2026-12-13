"""Empirical Core Flow-Based Market Coupling (FBMC) check for NL import headroom (JAO Publication Tool API).

Tests whether the Netherlands can empirically import 2.5 to 3.7 GW inside the Core Flow-Based domain during
real 2024-2026 winter Dunkelflaute and tight-market hours, rather than relying solely on static ERAA 2025 NTCs.

Keyless public API: https://publicationtool.jao.eu/core/api
Endpoints used:
  - data/maxNetPos    (minNL = negative max import MW; maxNL = positive max export MW)
  - data/netPos       (hub_NL = realized Core net position MW; negative = NL net importing)
  - data/shadowPrices (binding CNEC shadow prices in EUR/MWh, TSO, CNEC name)

Caveat: 2024-2026 Core FBMC reflects the current grid and commercial domain boundaries, not 2030 grid
reinforcements or ACER's official CRM Maximum Entry Capacity (MEC) methodology.

Run: python -m src.jao_fbmc_check
"""
from __future__ import annotations

import time
from concurrent.futures import ThreadPoolExecutor, as_completed
from datetime import datetime, timedelta, timezone
from pathlib import Path

import numpy as np
import pandas as pd
import requests

ROOT = Path(__file__).resolve().parents[1]
RESULTS = ROOT / "results"
BASE_URL = "https://publicationtool.jao.eu/core/api/data"

WINTER_WINDOWS = [
    ("2024-25", "2024-11-01", "2024-11-16"),
    ("2024-25", "2024-12-01", "2024-12-21"),
    ("2024-25", "2025-01-10", "2025-02-01"),
    ("2025-26", "2025-12-01", "2025-12-21"),
    ("2025-26", "2026-01-10", "2026-02-01"),
    ("2026-27", "2026-11-20", "2026-12-13"),
]

NAMED_EPISODES = [
    ("Nov 2024 Dunkelflaute (Nov 5-8)", "2024-11-05", "2024-11-09"),
    ("Dec 2024 Dunkelflaute (Dec 10-14)", "2024-12-10", "2024-12-15"),
    ("Jan 2025 Cold Spell (Jan 14-22)", "2025-01-14", "2025-01-23"),
]


def _iso_utc(dt: datetime) -> str:
    return dt.strftime("%Y-%m-%dT%H:%M:%S.000Z")


def _fetch_chunk(session: requests.Session, endpoint: str, start: datetime, end: datetime) -> list[dict]:
    """Fetch all rows for one [start, end) window with pagination and polite retries."""
    url = f"{BASE_URL}/{endpoint}"
    rows: list[dict] = []
    skip = 0
    take = 5000
    while True:
        params = {"FromUtc": _iso_utc(start), "ToUtc": _iso_utc(end), "Skip": skip, "Take": take}
        last_err: Exception | None = None
        for attempt in range(6):
            try:
                resp = session.get(url, params=params, timeout=30)
                if resp.status_code == 429:
                    wait = float(resp.headers.get("Retry-After", 2.5 * (attempt + 1)))
                    last_err = RuntimeError("HTTP 429 Too Many Requests")
                    time.sleep(wait)
                    continue
                resp.raise_for_status()
                payload = resp.json()
                time.sleep(0.15)
                break
            except Exception as exc:  # noqa: BLE001
                last_err = exc
                time.sleep(2.0 * (attempt + 1))
        else:
            raise RuntimeError(f"JAO API failed on {endpoint} [{start}..{end}]: {last_err}")

        batch = payload.get("data", []) if isinstance(payload, dict) else []
        rows.extend(batch)
        total = int(payload.get("totalRowsWithFilter", len(rows))) if isinstance(payload, dict) else len(rows)
        if not batch or len(rows) >= total or len(batch) < take:
            break
        skip += len(batch)
    return rows


def fetch_window(session: requests.Session, season: str, start_str: str, end_str: str, chunk_days: int = 2) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Fetch hourly maxNetPos, netPos, and shadowPrices for one winter window (JAO API max range = 2 days)."""
    t0 = datetime.fromisoformat(start_str).replace(tzinfo=timezone.utc)
    t1 = datetime.fromisoformat(end_str).replace(tzinfo=timezone.utc)
    chunks: list[tuple[datetime, datetime]] = []
    cur = t0
    while cur < t1:
        nxt = min(cur + timedelta(days=chunk_days), t1)
        chunks.append((cur, nxt))
        cur = nxt

    def _one_chunk(c0: datetime, c1: datetime) -> tuple[list[dict], list[dict], list[dict]]:
        s = requests.Session()
        s.headers.update({"User-Agent": "nl-capacity-mechanism/jao-fbmc-check"})
        return (
            _fetch_chunk(s, "maxNetPos", c0, c1),
            _fetch_chunk(s, "netPos", c0, c1),
            _fetch_chunk(s, "shadowPrices", c0, c1),
        )

    max_rows: list[dict] = []
    net_rows: list[dict] = []
    sp_rows: list[dict] = []
    with ThreadPoolExecutor(max_workers=2) as pool:
        futs = [pool.submit(_one_chunk, c0, c1) for c0, c1 in chunks]
        for fut in as_completed(futs):
            mr, nr, sr = fut.result()
            max_rows.extend(mr)
            net_rows.extend(nr)
            sp_rows.extend(sr)

    if not max_rows:
        return pd.DataFrame(), pd.DataFrame()

    df_max = pd.DataFrame([
        {
            "timestamp_utc": r["dateTimeUtc"],
            "min_nl_mw": float(r["minNL"]) if r.get("minNL") is not None else np.nan,
            "max_nl_mw": float(r["maxNL"]) if r.get("maxNL") is not None else np.nan,
        }
        for r in max_rows
        if "dateTimeUtc" in r
    ])
    df_max["timestamp_utc"] = pd.to_datetime(df_max["timestamp_utc"], utc=True).dt.floor("h")
    df_max = df_max.groupby("timestamp_utc", as_index=False).agg(
        min_nl_mw=("min_nl_mw", "max"),  # most restrictive (closest to 0) import bound within hour
        max_nl_mw=("max_nl_mw", "min"),
    )

    df_net = pd.DataFrame([
        {
            "timestamp_utc": r["dateTimeUtc"],
            "hub_nl_mw": float(r["hub_NL"]) if r.get("hub_NL") is not None else np.nan,
        }
        for r in net_rows
        if "dateTimeUtc" in r
    ])
    if len(df_net):
        df_net["timestamp_utc"] = pd.to_datetime(df_net["timestamp_utc"], utc=True).dt.floor("h")
        df_net = df_net.groupby("timestamp_utc", as_index=False).agg(hub_nl_mw=("hub_nl_mw", "mean"))
    else:
        df_net = pd.DataFrame(columns=["timestamp_utc", "hub_nl_mw"])

    df_sp = pd.DataFrame([
        {
            "timestamp_utc": r["dateTimeUtc"],
            "tso": (str(r.get("tso") or "").strip() or "External Constraint"),
            "cnec_name": str(r.get("cnecName") or "").strip(),
            "shadow_price": float(r["shadowPrice"]) if r.get("shadowPrice") is not None else 0.0,
        }
        for r in sp_rows
        if "dateTimeUtc" in r and (r.get("shadowPrice") or 0.0) > 0.0
    ])
    if len(df_sp):
        df_sp["timestamp_utc"] = pd.to_datetime(df_sp["timestamp_utc"], utc=True).dt.floor("h")
        # Keep max shadow price per (hour, tso, cnec_name)
        df_sp = df_sp.groupby(["timestamp_utc", "tso", "cnec_name"], as_index=False)["shadow_price"].max()
        sp_sorted = df_sp.sort_values(["timestamp_utc", "shadow_price"], ascending=[True, False])
        top_sp = sp_sorted.drop_duplicates("timestamp_utc").rename(
            columns={"tso": "top_tso", "cnec_name": "top_cnec", "shadow_price": "max_shadow_price"}
        )
        cnt_sp = df_sp.groupby("timestamp_utc", as_index=False).size().rename(columns={"size": "n_binding_cnecs"})
        sp_hour = top_sp.merge(cnt_sp, on="timestamp_utc", how="left")
    else:
        df_sp = pd.DataFrame(columns=["timestamp_utc", "tso", "cnec_name", "shadow_price"])
        sp_hour = pd.DataFrame(columns=["timestamp_utc", "top_tso", "top_cnec", "max_shadow_price", "n_binding_cnecs"])

    hourly = df_max.merge(df_net, on="timestamp_utc", how="left").merge(sp_hour, on="timestamp_utc", how="left")
    hourly["winter_season"] = season
    hourly["max_import_gw"] = -hourly["min_nl_mw"] / 1000.0
    hourly["max_export_gw"] = hourly["max_nl_mw"] / 1000.0
    hourly["realized_import_gw"] = -hourly["hub_nl_mw"] / 1000.0
    hourly["max_shadow_price"] = hourly["max_shadow_price"].fillna(0.0)
    hourly["n_binding_cnecs"] = hourly["n_binding_cnecs"].fillna(0).astype(int)
    hourly["top_tso"] = hourly["top_tso"].fillna("")
    hourly["top_cnec"] = hourly["top_cnec"].fillna("")
    cols = [
        "timestamp_utc", "winter_season", "max_import_gw", "max_export_gw", "realized_import_gw",
        "max_shadow_price", "n_binding_cnecs", "top_tso", "top_cnec",
    ]
    return hourly[cols].dropna(subset=["max_import_gw"]), df_sp


def _summarise_slice(name: str, sub: pd.DataFrame) -> dict[str, object]:
    imp = sub["max_import_gw"].dropna().to_numpy(float)
    real = sub["realized_import_gw"].dropna().to_numpy(float)
    sp = sub["max_shadow_price"].dropna().to_numpy(float)
    if len(imp) == 0:
        return {
            "slice": name, "n_hours": 0, "p05_gw": np.nan, "p10_gw": np.nan, "p25_gw": np.nan,
            "p50_gw": np.nan, "mean_gw": np.nan, "mean_realized_import_gw": np.nan,
            "max_realized_import_gw": np.nan, "share_ge_1_5_gw": np.nan, "share_ge_2_5_gw": np.nan,
            "share_ge_3_7_gw": np.nan, "mean_shadow_price": np.nan,
        }
    return {
        "slice": name,
        "n_hours": int(len(imp)),
        "p05_gw": float(np.percentile(imp, 5)),
        "p10_gw": float(np.percentile(imp, 10)),
        "p25_gw": float(np.percentile(imp, 25)),
        "p50_gw": float(np.percentile(imp, 50)),
        "mean_gw": float(np.mean(imp)),
        "mean_realized_import_gw": float(np.mean(real)) if len(real) else np.nan,
        "max_realized_import_gw": float(np.max(real)) if len(real) else np.nan,
        "share_ge_1_5_gw": float(np.mean(imp >= 1.5)),
        "share_ge_2_5_gw": float(np.mean(imp >= 2.5)),
        "share_ge_3_7_gw": float(np.mean(imp >= 3.7)),
        "mean_shadow_price": float(np.mean(sp)) if len(sp) else 0.0,
    }


def build_summary(hourly: pd.DataFrame) -> pd.DataFrame:
    ts = pd.to_datetime(hourly["timestamp_utc"], utc=True)
    stressed = hourly["max_shadow_price"] >= 50.0
    severe = hourly["max_shadow_price"] >= 100.0
    importing = hourly["realized_import_gw"] > 0.0
    tight_imp = hourly["realized_import_gw"] >= 2.0

    rows = [
        _summarise_slice("All winter hours (2024-2026)", hourly),
        _summarise_slice("Stressed (shadowPrice >= 50 EUR/MWh)", hourly[stressed]),
        _summarise_slice("Severe stress (shadowPrice >= 100 EUR/MWh)", hourly[severe]),
        _summarise_slice("NL net importing & stressed", hourly[importing & stressed]),
        _summarise_slice("NL >= 2 GW net import & stressed", hourly[tight_imp & stressed]),
    ]
    for label, s_start, s_end in NAMED_EPISODES:
        mask = (ts >= pd.Timestamp(s_start, tz="UTC")) & (ts < pd.Timestamp(s_end, tz="UTC"))
        if mask.any():
            rows.append(_summarise_slice(label, hourly[mask]))
    for season_key, label in (("2025-26", "Winter 2025-26 Stressed"), ("2026-27", "Nov-Dec 2026 Stressed")):
        sub = hourly[(hourly["winter_season"] == season_key) & stressed]
        if len(sub):
            rows.append(_summarise_slice(label, sub))
    return pd.DataFrame(rows)


def build_binding_cnecs(hourly: pd.DataFrame, sp_all: pd.DataFrame, top_n: int = 15) -> pd.DataFrame:
    if sp_all.empty:
        return pd.DataFrame(columns=["tso", "cnec_name", "binding_hours", "mean_shadow_price", "max_shadow_price", "mean_nl_max_import_gw"])
    imp_hours = hourly[(hourly["realized_import_gw"] > 0.0) & (hourly["max_shadow_price"] >= 50.0)][
        ["timestamp_utc", "max_import_gw"]
    ].copy()
    imp_hours["timestamp_utc"] = pd.to_datetime(imp_hours["timestamp_utc"], utc=True)
    m = sp_all.merge(imp_hours, on="timestamp_utc", how="inner")
    m = m[m["shadow_price"] >= 50.0]
    if m.empty:
        return pd.DataFrame(columns=["tso", "cnec_name", "binding_hours", "mean_shadow_price", "max_shadow_price", "mean_nl_max_import_gw"])
    out = (
        m.groupby(["tso", "cnec_name"], as_index=False)
        .agg(
            binding_hours=("timestamp_utc", "nunique"),
            mean_shadow_price=("shadow_price", "mean"),
            max_shadow_price=("shadow_price", "max"),
            mean_nl_max_import_gw=("max_import_gw", "mean"),
        )
        .sort_values(["binding_hours", "mean_shadow_price"], ascending=[False, False])
        .head(top_n)
        .reset_index(drop=True)
    )
    return out


def main() -> None:
    RESULTS.mkdir(parents=True, exist_ok=True)
    session = requests.Session()
    session.headers.update({"User-Agent": "nl-capacity-mechanism/jao-fbmc-check"})

    hourly_parts: list[pd.DataFrame] = []
    sp_parts: list[pd.DataFrame] = []
    for season, s_start, s_end in WINTER_WINDOWS:
        print(f"Fetching JAO Core FBMC {season} ({s_start} .. {s_end})...")
        h_df, sp_df = fetch_window(session, season, s_start, s_end)
        print(f"  -> {len(h_df)} hours, {len(sp_df)} binding CNEC-hour rows")
        if len(h_df):
            hourly_parts.append(h_df)
        if len(sp_df):
            sp_parts.append(sp_df)

    hourly = pd.concat(hourly_parts, ignore_index=True).sort_values("timestamp_utc").drop_duplicates("timestamp_utc")
    sp_all = pd.concat(sp_parts, ignore_index=True) if sp_parts else pd.DataFrame()

    summary = build_summary(hourly)
    cnecs = build_binding_cnecs(hourly, sp_all)

    hourly_out = hourly.copy()
    hourly_out["timestamp_utc"] = pd.to_datetime(hourly_out["timestamp_utc"], utc=True).dt.strftime("%Y-%m-%dT%H:%M:%SZ")
    hourly_out.to_csv(RESULTS / "jao_fbmc_nl_hourly.csv", index=False)
    summary.to_csv(RESULTS / "jao_fbmc_summary.csv", index=False)
    cnecs.to_csv(RESULTS / "jao_fbmc_binding_cnecs.csv", index=False)

    print("\nSummary (NL Core FBMC max import headroom, GW):")
    print(summary[["slice", "n_hours", "p10_gw", "p50_gw", "mean_gw", "share_ge_2_5_gw", "share_ge_3_7_gw"]].to_string(index=False))
    print(f"\nWrote {RESULTS / 'jao_fbmc_nl_hourly.csv'} ({len(hourly_out)} rows)")
    print(f"Wrote {RESULTS / 'jao_fbmc_summary.csv'} ({len(summary)} rows)")
    print(f"Wrote {RESULTS / 'jao_fbmc_binding_cnecs.csv'} ({len(cnecs)} rows)")


if __name__ == "__main__":
    main()

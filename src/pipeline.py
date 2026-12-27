"""Run the whole study in order: python -m src.pipeline [--with-adequacy]

The data-centre model and every later step run from the processed and raw public data. The 2030 adequacy response
curve (Phase 3) runs automatically if results/adequacy_response_curve.csv is missing and ERAA 2025 PECD data is
present, or when --with-adequacy is passed.
Raw data must first be fetched with python -m src.io.download (see DATA_SOURCES.md).
"""
from __future__ import annotations

import importlib
import sys
import time

from src import adequacy, allocation, dashboard_data, dc_demand, headline, pool_sweep, procurement, scarcity, volume


def _lazy(name: str) -> None:
    """Review modules cache the supply curve on import, so they load only when their step runs."""
    importlib.import_module(f"src.{name}").main()


def _c2_firmness() -> None:
    mod = importlib.import_module("src.c2_firmness")
    mod.main()
    mod.corrected_case()


def _adequacy_2030(force: bool = False) -> None:
    resp = procurement.RESULTS / "adequacy_response_curve.csv"
    pecd = adequacy.RAW / "pecd_nl"
    if (force or not resp.exists()) and pecd.exists():
        # adequacy.main([]) recomputes 2030 while preserving any existing non-2030 (e.g. 2035) rows;
        # if the file does not exist yet, pass --all-years so both 2030 and 2035 are generated.
        adequacy.main([] if resp.exists() else ["--all-years"])
    elif not resp.exists():
        print("skipping adequacy_2030: data/raw/eraa2025/pecd_nl not found")
    else:
        print("adequacy_response_curve.csv present; pass --with-adequacy to recompute")


STEPS = [
    ("data-centre demand", dc_demand.main),
    ("contracted-pool sweep", pool_sweep.main),
    ("volume", volume.main),
    ("scarcity hours", scarcity.main),
    ("procurement", procurement.main),
    ("allocation", allocation.main),
    ("headline", headline.main),
    ("back-test Belgium", lambda: _lazy("backtest_belgium")),
    ("back-test demand", lambda: _lazy("backtest_demand")),
    ("review: T-4/T-1 decomposition", lambda: _lazy("procurement_review")),
    ("review: trigger, knife-edge, insurance, archetype", lambda: _lazy("review_v3")),
    ("checkpoint 2 v3", lambda: _lazy("checkpoint2_v3")),
    ("CISAF policies and cross-border reservation", lambda: _lazy("cisaf_v3")),
    ("T-1 plant ownership", lambda: _lazy("t1_ownership")),
    ("T-1 market power under CISAF", lambda: _lazy("t1_power_cisaf")),
    ("C2 firmness and corrected case", _c2_firmness),
    ("C3 reservation and C4 scans", lambda: _lazy("c3_c4_v3")),
    ("CONE sensitivity", lambda: _lazy("cone_sensitivity")),
    ("price step rule Monte Carlo", lambda: _lazy("price_rule")),
    ("flow-based identity check", lambda: _lazy("identity_flowbased")),
    ("design direction for 2029-30", lambda: _lazy("design_direction")),
    ("dashboard data", dashboard_data.main),
]


def main(argv: list[str] | None = None) -> None:
    argv = sys.argv[1:] if argv is None else argv
    procurement.RESULTS.mkdir(parents=True, exist_ok=True)
    (procurement.RESULTS / "figures").mkdir(parents=True, exist_ok=True)
    steps = [("adequacy 2030 response curve", lambda: _adequacy_2030("--with-adequacy" in argv))] + STEPS
    for name, fn in steps:
        t = time.time()
        print(f"== {name}")
        fn()
        print(f"== {name} done in {time.time() - t:.0f} s")


if __name__ == "__main__":
    main()

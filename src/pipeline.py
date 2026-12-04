"""Run the whole study in order: python -m src.pipeline [--with-adequacy]

The data-centre model and every later step run from the processed and raw public data. The single-node adequacy
calibration (Phase 3) is slow and only documents the calibration finding, so it runs only with --with-adequacy.
Raw data must first be fetched with python -m src.io.download (see DATA_SOURCES.md).
"""
from __future__ import annotations

import sys
import time

from src import adequacy, allocation, dashboard_data, dc_demand, headline, pool_sweep, procurement, scarcity, volume

STEPS = [("data-centre demand", dc_demand.main), ("contracted-pool sweep", pool_sweep.main), ("volume", volume.main), ("scarcity hours", scarcity.main),
         ("procurement", procurement.main), ("allocation", allocation.main), ("headline", headline.main),
         ("review: T-4/T-1 decomposition", lambda: _lazy("procurement_review")),
         ("review: levers and new load", lambda: _lazy("review_numbers")),
         ("review: trigger, knife-edge, insurance, archetype", lambda: _lazy("review_v3")),
         ("CONE sensitivity", lambda: _lazy("cone_sensitivity")),
         ("derived headline numbers", lambda: _lazy("headline_numbers")),
         ("design direction for 2029-30", lambda: _lazy("design_direction")),
         ("dashboard data", dashboard_data.main)]


def _lazy(name: str) -> None:
    """Review modules cache the supply curve on import, so they load only when their step runs."""
    import importlib
    importlib.import_module(f"src.{name}").main()


def main(argv: list[str] | None = None) -> None:
    argv = sys.argv[1:] if argv is None else argv
    steps = ([("adequacy calibration", adequacy.main)] if "--with-adequacy" in argv else []) + STEPS
    for name, fn in steps:
        t = time.time()
        print(f"== {name}")
        fn()
        print(f"== {name} done in {time.time() - t:.0f} s")


if __name__ == "__main__":
    main()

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
         ("dashboard data", dashboard_data.main)]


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

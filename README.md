# When does data-centre growth create a Dutch capacity need?

A public-data model of the first Dutch capacity auction (delivery year 2029-30): how much extra capacity the Netherlands
needs, what the auction costs, and who pays. It follows one uncertain input through the whole chain: the electricity
use of data centres. All data is public.

- **Dashboard:** https://nl-capacity-mechanism.streamlit.app (plain-English and technical mode)
- **Brief, five pages:** [read](brief/brief.pdf) or [download](https://github.com/Mukunda0720/nl-capacity-mechanism/raw/main/brief/brief.pdf)
- **Author:** Mukunda Badarinath, MSc Sustainable Energy Technology (TU Delft). [LinkedIn](https://www.linkedin.com/in/mukunda-badarinath-79b282213). Comments are welcome.

This is an independent study. It is not a publication of TenneT and not a substitute for TenneT's own models.

![The dashboard](docs/dashboard.png)

## Main results

1. **Data centres can decide whether there is a Dutch need.** If all of Europe adds capacity, the Netherlands needs to
   add its own only if data centres use more than about 10.8 to 13.7 TWh in 2030. They used 5.7 TWh in 2025. If only
   the Netherlands adds capacity, a need remains whatever data centres do.
2. **An unpublished split moves that trigger.** TenneT's "Datacenters" category has the same values as the grid
   operators' "Datacenters & ICT". At our corrected estimate of 12.5 TWh, a need appears once about 10% of the growth is
   other ICT.
3. **How plants bid decides what pay-as-bid saves.** With European coordination, pay-as-bid costs EUR 224 to 450 M a year
   and pay-as-cleared EUR 514 M (343 to 686). The saving is EUR 198 to 290 M if plants bid their cost, and EUR 64 to 69 M
   if they bid up towards the expected price.
4. **Households would pay 27% of the cost** for 20% of the electricity use. Fixed tariff windows lower that to 24%, but
   they also weaken the reward for flexible use.
5. **Data centres can lower the need, if the contract fits.** A contract for shortages only (about 4 hours a year on
   average) breaks even below about EUR 13,800 to 14,700/MWh. The existing non-firm grid right breaks even at EUR 46/MWh.

## How it works

| Step | What it does | Code |
|---|---|---|
| Demand | 10,000 simulations of data-centre use to 2035 from public grid queues, tested against past CBS figures | `src/dc_demand.py`, `src/backtest_demand.py` |
| Need | Extends TenneT's two published results (MVZ 2026) to any level of data-centre use | `src/volume.py`, `src/review_v3.py`, `src/ict_split.py` |
| Scarce hours | Finds the tightest hours in 36 weather years for five countries. Used for timing only | `src/scarcity.py`, `src/adequacy.py` |
| Auction | Supply curve, pay-as-bid against pay-as-cleared, price caps, market power, foreign capacity | `src/procurement.py`, `src/design_direction.py` |
| Who pays | Splits the cost over households, other small users, industry and data centres | `src/allocation.py` |
| Contracts | Own firm capacity, non-firm grid rights and shortage-only contracts for data centres | `src/c2_firmness.py` |

**The rule behind the need.** In every hour, one GW less constant demand leaves the system with the same margin as one GW
more always-available capacity. So lower demand can replace added capacity one for one. `src/identity_flowbased.py` checks
this in a three-zone model with transfer limits and with flow-based coupling.

## Limits

- The need comes from TenneT's published runs. Our own one-country model could not reproduce them (it finds about 0.5 GW
  where TenneT finds 3.7 GW), so it is used only for the timing of scarce hours.
- Another set of simulated years could move the trigger by about ±4 to 6 TWh.
- Costs rest on our own supply curve, with market income and neighbouring countries held fixed. Use them to compare
  designs, not as a budget.
- Holding back capacity under pay-as-cleared is not modelled.

## Run it

Python 3.11.

```
pip install -r requirements.txt
streamlit run app/streamlit_app.py      # the dashboard, reads results/ only
pytest -q                               # the tests
python -m src.pipeline                  # rebuild results/ (needs the raw data, see DATA_SOURCES.md)
python brief/build.py                   # rebuild the brief (needs pypandoc and XeLaTeX)
```

Some raw data may not be redistributed. A fresh copy runs the dashboard and most tests. The tests that need those files
are skipped until you rebuild them with the steps in [DATA_SOURCES.md](DATA_SOURCES.md).

| Folder | Contents |
|---|---|
| `app/`, `app_v2/` | Dashboard: entry point and pages |
| `brief/` | The brief, its figures and the build script |
| `src/` | The model |
| `results/` | Model output used by the dashboard, the brief and the tests |
| `tests/` | Tests, including `numbers.yaml`, which ties each published number to a results file |
| `data/` | Small public data files that may be redistributed |

## Use and copyright

© 2026 Mukunda Badarinath. All rights reserved. You may read this work, run it to check the results, and quote short parts
with credit. Please ask before you copy, adapt or reuse it. See [LICENSE](LICENSE). Data keeps the licence of its source.

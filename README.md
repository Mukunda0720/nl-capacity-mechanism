# Sizing and sharing the Dutch capacity mechanism

A transparent public model of how much firm capacity the Dutch capacity mechanism should buy for delivery year
2029-30, what it costs, and who pays. It focuses on one uncertain input: data-centre electricity demand. It builds
on TenneT's published Monitor Voorzieningszekerheid 2026 (MVZ 2026) runs. It is not a substitute for TenneT's own
models. All data is public. Euros are per year and exclude VAT unless stated.

Live dashboard: https://nl-capacity-mechanism.streamlit.app. Repository: https://github.com/Mukunda0720/nl-capacity-mechanism. Author: Mukunda Badarinath, MSc Sustainable Energy Technology (TU Delft), December 2026.
[LinkedIn](https://www.linkedin.com/in/mukunda-badarinath-79b282213). Comments welcome.

**Two-page brief:** report/brief.pdf ([view on GitHub](https://github.com/Mukunda0720/nl-capacity-mechanism/blob/main/report/brief.pdf) | [download](https://github.com/Mukunda0720/nl-capacity-mechanism/raw/main/report/brief.pdf))

**Full report:** report/report.pdf, 124 pages ([view on GitHub](https://github.com/Mukunda0720/nl-capacity-mechanism/blob/main/report/report.pdf) | [download](https://github.com/Mukunda0720/nl-capacity-mechanism/raw/main/report/report.pdf)).
Source in [report/report.md](report/report.md), rebuilt with `python report/build.py`. GitHub's PDF viewer is
unreliable for these files, so the download links are the safe route.

Every euro figure runs from our default bid rule to a rule calibrated to Belgian bids. Costs are the
CISAF-compliant baseline unless labelled as the reference of buying all of MVZ high at T-4, which is not
CISAF-compliant. Each finding carries a robustness tier (Robust, Conditional, Range, Exploratory).

## Five findings

**1. The CBS trigger (Robust).** In TenneT's coordinated run the Dutch need of 0.4 GW returns only when
CBS-measured data-centre use passes about **10.8 to 13.7 TWh** in 2030. CBS measured **5.7 TWh** in 2025. The
trigger rests only on TenneT's runs and the identity below. On the routes visible in public data our model puts
2030 use at 9.4 TWh. On our model as published, the Dutch need stays at zero if none of MVZ's
'Datacenters & ICT' growth is ICT, and returns in only 6% of draws if a quarter is. Corrected for the back-test
error, it probably returns if a quarter is ICT (70% of draws in 2030) and rarely if none is (4%). The split of
that category decides it. If a split of this category is published, it would settle the question.

**2. The identity holds under flow-based coupling (Robust).** One MW of flat load equals one MW of perfectly firm
capacity in TenneT's model, under transfer limits and under flow-based coupling. It turns TenneT's two published
runs into a capacity need for any demand level.

**3. Forecast error under a CISAF-compliant auction (Range).** The Commission's target model sets the main
auction at 75% to 90% of the target demand, so a T-1 auction is part of any compliant design. With 90% of MVZ high
bought at T-4 and a T-1 top-up, forecast error costs consumers about **EUR 31 to 52 M** a year: the saving from
sizing the top-up to the evidence instead of MVZ high (EUR 34 to 31 M coordinated, EUR 52 M only NL). The T-1
share already absorbs most of the error. The step rule s/(s+f) explains when forecast error is expensive. The
reference of buying all of MVZ high at T-4, with an over-forecast cost of EUR 189 to 52 M a year, shows what the
band protects against. Most of that cost is a transfer to capacity that would be bought anyway (about 0.7 to 6 euros
per euro of extra capacity, depending on the size of the price step), a question of who pays rather than of
reliability. At the published VoLL the extra capacity itself, EUR 27 to 30 M a year, avoids unserved energy worth
EUR 176 to 215 M a year on TenneT's LOLE response. Counting the transfer, which a single pay-as-clear auction cannot
avoid, it roughly breaks even with default bids (break-even VoLL 63 to 74 kEUR/MWh, against 68.9) and passes clearly
with Belgian-calibrated bids (17 to 20 kEUR/MWh). These multiples are arithmetic from the published VoLL and CONE, not
a view on the 4-hour standard, which the government has still to set. T-1 market power matters more on the compliant baseline: with the top-up sized to MVZ high
an owner is pivotal in 20% to 80% of draws, sized to the evidence in at most 8%.

**4. Policy options for data-centre load (Exploratory).** Own firm capacity for new data centres, as in Ireland,
lowers consumer cost by EUR 40 to 47 M against the compliant baseline, mostly because TenneT stops buying for
forecast load. Against a top-up already sized to the evidence it saves only EUR 2 to 12 M of system cost, because
the coordinated need is zero on our model up to the trigger. If the need returns, it roughly breaks even. The
existing non-firm transport right is no adequacy product (break-even EUR 46/MWh of lost computing). An
adequacy-only interruptible contract is the missing product (break-even EUR 13,800 to 14,700/MWh). It does not
exist in the Netherlands today. A queue charge cleans the queue but barely changes the over-forecast cost.

**5. Who pays (Range).** Households use **23%** of electricity and would pay **27% to 33%**. On the compliant
baseline the average household pays **EUR 11.0 to 15.3** a year excluding VAT (EUR 20.8 only NL). The scarcity
rule changes an all-electric renter's bill (EUR 7.5 to 10.4) more than anyone's battery does. A home battery saves
its owner EUR 2.9 to 4.1 a year under the planned windows, smart EV charging EUR 0.2, so on its own the capacity
charge is a weak signal for household flexibility. Under the cost-reflective rule smart charging earns EUR 3.9 to 5.4.

The design already protects consumers well. The study shows where the remaining choices lie.

## Headline: euros per household per year

Coordinated case unless stated, delivery year 2029-30, pay-as-clear with sloped demand, no extra connections.
Ranges run from our default bid rule (first) to the Belgian-calibrated rule (second), so a range can fall.

| | R3 planned windows | R2 combined |
|---|---|---|
| **Compliant baseline** (90% of MVZ high at T-4, top-up to MVZ high), total EUR 346 to 481 M | **11.0 to 15.3** | **13.3 to 18.5** |
| Saving from sizing the top-up to the evidence | 1.1 to 1.0 | 1.3 to 1.2 |
| Only NL, compliant baseline, total EUR 653 M | 20.8 | 25.1 |
| Reference only: 100% at T-4, not CISAF-compliant, total EUR 522 M | 16.6 | 20.0 |
| Households' share of cost | 27.0% | 32.5% |

Levers per household a year on the compliant baseline, R3 / R2 combined: home battery 2.9 to 4.1 / 5.1 to 7.1
(for the household that owns it), smart EV charging 0.2 / 3.9 to 5.4, sizing the top-up to the evidence
1.1 to 1.0 / 1.3 to 1.2 (for every household). A cap on existing units with the cost-based exception that CISAF
requires saves nothing.

## Methods

The study runs as one pipeline (`src/pipeline.py`).

1. **Data-centre demand (`src/dc_demand.py`).** A Monte Carlo of 10,000 draws, fixed seed. It starts from CBS's
   5,664 GWh for 2025 and adds the existing contracted pool, the time-bound headroom sites and an open queue with
   build probabilities, decay and lead times. Every input without a public value is a labelled working assumption
   with a sweep range (`results/dc_demand_assumptions.csv`).
2. **Volume (`src/volume.py`).** TenneT's MVZ 2026 runs give the added firm capacity for MVZ high: 0.4 GW in the
   coordinated European run and 3.7 GW (3.64 GW for the delivery year) when only the Netherlands acts. Each draw's
   gap to MVZ high moves that need one for one. Threshold X is the extra load a draw can take before the coordinated
   0.4 GW comes back.
3. **Scarcity timing (`src/scarcity.py`).** 36 ERAA 2025 weather years. R2 weights each hour by a loss-of-load
   probability on the combined NL, BE, DE, GB and DK residual load, scaled to the MVZ 2030 high LOLE of 10.8 h. The
   NL single node is a sensitivity.
4. **Procurement (`src/procurement.py`).** A supply curve from the MVZ 2026 fleet and shortage contributions, Elia
   CRM fixed costs and ERAA 2025 CONE (net-CONE 60.2 kEUR/MW). The demand-response block holds only MVZ's demand
   shedding (0.8 GW installed in 2030). MVZ's demand shifting (EVs, heat pumps, horticulture and data
   centres, 1.3 GW in 2030 and 2.0 GW in 2035, MVZ 2026 Figure B3-3) is already netted in MVZ's demand and so in
   TenneT's need, and is left out of the curve. We call it implicit demand response for that reason. Three pricing designs: pay-as-clear with stepped
   supply, pay-as-clear with a sloped demand curve (default), and truthful pay-as-bid. An optional cap for existing
   units at 25 or 30 kEUR/MW. Newsvendor and T-4/T-1 policies.
5. **Allocation (`src/allocation.py`).** Rules R0 (per kWh), R1 (top 100 hours), R2 (scarcity weights) and R3 (ACM
   tariff windows for small users, large users on R2 combined). Household archetypes from MFFBAS profiles and
   ElaadNL charging profiles.
6. **Headline (`src/headline.py`).** Euros per household, over-forecast demand, price effect and levers.

Every volume policy in the dashboard meets the 4-hour standard. TenneT buys the policy volume and tops up to each
draw's need where that is higher.

## Validation

| # | Check | Result | Status |
|---|---|---|---|
| 1 | Data-centre demand 2025 reproduces CBS 5,664 GWh | 5,664 GWh in every draw (`test_2025_reproduces_cbs`) | Pass |
| 2 | Adequacy model reproduces MVZ 2026 LOLE and EENS | MVZ high fits within 1 standard error in 2030, 2033 and 2035. MVZ low fails by 5 to 7 standard errors, and 2028 fails. MLZ 2025 was not re-run, because the model already fails for MVZ low. | Explained below |
| 3 | Added capacity 2030 near Joost Greunsven's 400 MW | 400 MW is TenneT's coordinated run. Only NL needs 3.7 GW. The study uses both. | Explained |
| 4 | Total cost in or near EUR 300 to 600 M | Coordinated EUR 333 to 522 M is inside. Only NL EUR 850 to 1,086 M is above. | Coordinated passes, only NL explained |
| 5 | LOLE falls monotonically, newsvendor closed form matches simulation | Monotone. Closed form 14.028 GW against simulated 14.029 GW. | Pass |
| 6 | Allocation sums to 100% under every rule | Tested for every rule and for the dashboard shares | Pass |
| 7 | Fixed seeds, pinned environment, one-command pipeline | Seeds fixed, `requirements.txt` pinned, `python -m src.pipeline`. Some raw inputs must be saved by hand first. | Pass with manual steps |

**Item 2.** The single-node model is about seven times too sensitive to the margin compared with MVZ 2026. The MVZ
is a coupled European model that shares curtailment between countries. A single node with a fixed import level
cannot reproduce that. So the study does not use its own LOLE levels. It uses the single node only for the timing
of scarcity, and it takes volumes from TenneT's runs plus the identity.

**Item 3.** Joost Greunsven's 400 MW holds "even if other European countries also act", which is the coordinated
run. If only the Netherlands acts, its added capacity leaks to neighbours and 3.7 GW is needed.

**Item 4.** The cabinet range fits the coordinated case. The only-NL case needs new build, and under pay-as-clear
every MW is then paid net-CONE.

**Item 7.** Elia's site refuses scripts, so the six Elia auction PDFs must be saved by hand. The ElaadNL profiles
are exports from its online generator. See "Rebuild the data" in `DATA_SOURCES.md`.

Tests: `python -m pytest` runs 368 tests, including every dashboard page headless. Tests that need raw data skip when it is missing.

## Limits

- **Single node, timing only.** The single node is used only for when scarcity falls. Its LOLE levels are not used.
- **Volumes come from TenneT.** They come from the MVZ 2026 runs plus the identity, not from this study's model.
- **MVZ correction.** TenneT corrected the MVZ 2026 on 9 October 2026. The corrigendum re-ran only the European
  variant. The 2035 only-NL run (15.1 GW) and the 2028 and 2035 shortage contributions predate it, so 2035 is left
  out. The 2030 runs used here are unchanged.
- **Reliability standard.** The 4-hour norm is de facto and the government still has to set it formally. With these
  inputs net CONE divided by VoLL is about 0.9 hours, but both may have risen since their published values. With a
  new-OCGT investment cost 30% to 50% higher the ratio is 1.0 to 1.2 hours and the only-NL compliant cost rises by
  EUR 12 to 19 M (`src/cone_sensitivity.py`). The economic standard is uncertain, and every volume here is sized to 4 hours.
- **Pay-as-bid is a lower bound.** It assumes truthful bids. Real bidders raise bids towards the expected price.
- **Combined R2 and storage.** It does not model storage running empty in long cold, still spells across Europe.
  This may flatter the home battery.
- **Demand fan.** The default view shows visible connection routes only (existing contracts, time-bound headroom,
  congested areas from 2034). It is a floor, not a forecast. The view to 2035 with the queue outside the seven areas
  at a 4 to 6 year lead time is a scenario.
- **Sloped demand curve.** Its width (0.5 GW either side of the target) is a working assumption. At 0.25 GW the
  coordinated MVZ-low saving rises to EUR 47 M.
- **Data centres and ICT.** No public split of the MVZ "Datacenters & ICT" category was found. X is shown as a range.
- **One uncertain input.** Only data-centre demand is uncertain. Weather, other demand and imports stay at MVZ values.
- **Not modelled.** Cross-border participation in the Dutch mechanism, and the real Dutch pricing rule, which is
  not yet decided.

## The dashboard

Six pages, each built for a ten-second read: a headline that states the finding, two or three big numbers, one
chart, three plain-English bullets, and the tables and caveats in expanders below.

1. **Overview.** Three findings in one minute, and the chain from forecast to household bill.
2. **Data-centre demand.** New load needed for MVZ high and low against what visible routes give.
3. **The 400 MW.** The threshold X below which the coordinated Dutch need is zero.
4. **Price and auction design.** Why over-forecasting costs mostly through the price.
5. **Who pays.** Group shares under each allocation rule, and what each household lever saves.
6. **How it works.** The method in one picture, caveats, assumptions, validation and downloads.

The sidebar has four presets and a reset button. Every choice is stored in the link, so a copied URL reopens the
same view. Shared colours, number formats and the glossary live in `app/ui.py`.

## How to run

```
pip install -r requirements.txt
python -m src.io.download          # public raw data, see DATA_SOURCES.md
python -m src.pipeline             # add --with-adequacy for the slow calibration
streamlit run app/streamlit_app.py
```

The dashboard reads only `results/`, so it runs from a fresh clone without raw data. That is how it runs on
Streamlit Community Cloud. Set the main file path to `app/streamlit_app.py`.

## Reproduce

A fresh clone runs every dashboard page and most tests. Some tests need local copies of public files that we may
not redistribute. They skip with a reason that names the missing file, and they run once the file is rebuilt.

| Tests | Local file | How to obtain it |
|---|---|---|
| `test_dc_demand.py`, `test_adequacy.py`, `test_step_rule_equals_price_share[0.28]`, `test_cost_at_mvz_high_does_not_depend_on_bid_rule` | `data/processed/mvz2026_capacity.csv` and the other `mvz2026_*.csv` | Download the MVZ 2026 dataset zip and the October 2026 corrigendum from TenneT's MVZ 2026 publication page (`python -m src.io.download` fetches both), then run `python -m src.io.extract_mvz` |
| `test_dc_demand.py`, `test_full_netting_removes_most_of_the_over_forecast` | `data/raw/reused/capaciteitskaart_tennet_afname_2026-11-20.csv` | Export the TenneT demand layer from the public capacity map at capaciteitskaart.netbeheernederland.nl. Our snapshot was read on 20 November 2026, so a later export can differ |
| `test_adequacy.py`, two household-flexibility tests in `test_phase4.py` | ERAA 2025 demand and PECD files, MFFBAS profiles | `python -m src.io.download --large`, then `python -m src.io.extract_eraa` |

DATA_SOURCES.md ("Rebuild the data") gives every step and the licence of each source.

## Repository

```
app/streamlit_app.py   dashboard
src/                   model, pipeline and io/ download and extract scripts
tests/                 pytest suite
results/               derived outputs the dashboard reads
data/processed/        small cleaned inputs that may be shared
docs/                  phase checkpoints and dashboard screenshots
DATA_SOURCES.md        every source with link, licence and what it feeds
```

Raw data, the MVZ and Elia extracts and copied web pages are not in the repository. Their redistribution terms are
unclear, so the scripts that rebuild them are committed instead.

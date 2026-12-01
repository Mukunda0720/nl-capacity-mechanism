# Sizing and sharing the Dutch capacity mechanism

A transparent public model of how much firm capacity the Dutch capacity mechanism should buy for delivery year
2029-30, what it costs, and who pays. It focuses on one uncertain input: data-centre electricity demand. It builds
on TenneT's published Monitor Voorzieningszekerheid 2026 (MVZ 2026) runs. It is not a substitute for TenneT's own
models. All data is public. Euros are per year and exclude VAT unless stated.

Live dashboard: https://nl-capacity-mechanism.streamlit.app. Repository: https://github.com/Mukunda0720/nl-capacity-mechanism. Author: Mukunda Badarinath, MSc Sustainable Energy Technology (TU Delft), December 2026.
[LinkedIn](https://www.linkedin.com/in/mukunda-badarinath-79b282213). Comments welcome.

**Full study report (PDF, 87 pages):** [report/report.pdf](report/report.pdf). Source in
[report/report.md](report/report.md), rebuilt with `python report/build.py`.

## Three findings

**1. The visible queue routes do not reach MVZ high.** On the routes visible in public data, MVZ high would need
about **1,090 MW** (P10 to P90: 1,020 to 1,290 MW) of new data-centre load running by 2030 beyond the model's
median draw. Visible routes (time-bound connection sites) give about **210 MW**. MVZ low would need about
**630 MW**. Both MVZ paths sit above every draw. This holds only if no other route opens: if the queue outside the
seven congested areas connected within about **4.6 years**, the median draw would reach MVZ low. A larger unused
contracted pool of the existing fleet (2.1 or 3.0 GW instead of 0.5 to 1.2 GW) lifts 2030 growth from about 430 MW
to 540 or 560 MW, but no draw reaches MVZ low unless the fleet fills that pool two to four times faster than CBS
measured in 2025.
*Caveat: conditional on the public queue evidence. It counts all MVZ "Datacenters & ICT" growth as data centres.*

**2. The 400 MW is a threshold, not a fixed need.** In TenneT's coordinated run the Netherlands adds 0.4 GW. That
need disappears as long as new data-centre load running by 2030 stays below **X = 160 to 490 MW** (P50, ICT share
25% to 0%). At 0% the range across draws is P10 350 to P90 710 MW. Sizing on MVZ low's data-centre path saves about
**EUR 18 M to 190 M** a year in the coordinated case, depending on the auction's demand curve.
*Why the range: a sloped demand curve keeps buying closing gas beyond the target, so the price does not fall. With
vertical demand it does. The curve's width is a working assumption, swept from 0.25 to 1 GW either side.*

**3. Households pay more than their energy share.** Households use **23%** of electricity. They would pay about
**27%** of the cost under the planned tariff windows and **33%** under cost-reflective scarcity pricing. That is
about **EUR 17 to 21** a year per household in the coordinated case (EUR 21 to 25 with VAT). The average includes
heat pumps and EVs. A household without them pays about **EUR 11**. Under the planned windows a home battery saves
about EUR 4.6 a year, smart EV charging only EUR 0.3.
*Caveat: TenneT buys for MVZ high, the default pricing design, no extra connections. ACM's window weights are not
yet public.*

**Design note.** Under pay-as-clear, a forecast error is paid on every MW, not only on the extra MW. That price
effect is 41% to 94% of the over-forecast cost across designs, and 91% in the default. A price cap for existing units cuts the coordinated over-forecast
cost by up to three quarters (EUR 195 M to 48 M at a 25 kEUR/MW cap).

## Summary per research question

**RQ1, volume.** The bottom-up data-centre model gives 9.2 TWh for delivery year 2029-30 (P10 7.3, P90 10.3),
which is 3.5 TWh of growth from today against 11.0 TWh in MVZ high and 6.5 TWh in MVZ low. Flat data-centre load
needs exactly one MW of perfectly firm capacity per MW (an identity of any single node, also inside the MVZ model),
so the volume comes from TenneT's runs plus that identity. In the coordinated case the Dutch 0.4 GW need is zero in
every draw with no extra connections, and in the only-NL case the need falls from 3.64 GW at MVZ high to 2.79 GW at
the P50 draw.

**RQ2, procurement.** Buying for MVZ high costs EUR 540 M (coordinated) and EUR 1,117 M (only NL) with the default
design, against EUR 345 M and 879 M for each draw's own need. The over-forecast cost of EUR 195 M and 237 M is
mostly a price effect, because the extra volume lifts the clearing price on all capacity. A T-4 and T-1 split saves
little beyond a sound T-4 volume, and with 500 MW of extra connections the unconstrained cost-minimising rule deliberately
stays short of the 4-hour standard, so it appears only in the procurement tab with a warning.

**RQ3, who pays.** Households carry 23% of energy but 32.5% of cost under combined-region scarcity (R2) and 26.9%
under the planned tariff windows (R3), and the 5.6 points the windows move go almost entirely to other small users.
A typical household (2,650 kWh) pays EUR 11 to 13 a year, and EUR 20 to 26 with an EV. Under R2 combined the home
battery saves more than smart EV charging in 99.98% of 10,000 weather resamples, but under the planned windows
smart EV charging (avoiding 17 to 23 h) saves only EUR 0.3.

## Headline: euros per household per year

Coordinated case, delivery year 2029-30, pay-as-clear with sloped demand, TenneT buys for MVZ high, no extra
connections. Only NL is the upper bound.

| | R3 planned windows | R2 combined (benchmark) | Only NL, R3 | Only NL, R2 combined |
|---|---|---|---|---|
| Total cost (EUR M) | 540 | 540 | 1,117 | 1,117 |
| Households' share | 26.9% | 32.5% | 26.9% | 32.5% |
| **EUR per household** | **17.2** | **20.7** | **35.5** | **42.9** |
| With 21% VAT | 20.8 | 25.1 | 43.0 | 51.9 |
| of which over-forecast demand | 6.2 | 7.5 | 7.5 | 9.1 |
| of which price effect | 5.6 | 6.8 | 6.3 | 7.6 |

Range: EUR 8.7 (pay-as-bid lower bound, coordinated, R2) to 51.9 (only NL, R2, with VAT).

Decomposition of the coordinated EUR 17.2:
- **Volume.** 15.3 GW derated at an average of 35 kEUR/MW. Buying each draw's own need instead would cost EUR 345 M.
- **Price.** Of the EUR 195 M over-forecast cost, EUR 176 M (91%) is the price effect and EUR 18 M is volume.
- **Household share.** 26.9% under R3 and 32.5% under R2 combined, against a 23.3% energy share.

Levers (coordinated, euros a year, R3 / R2 combined): sizing on the MVZ low path saves 0.6 / 0.7 with the sloped
curve and 6.0 / 7.3 with vertical demand (against the stepped EUR 532 M). A 25 kEUR/MW cap on existing units saves 4.8 / 5.8. Pay-as-bid with
truthful bids saves 9.9 / 12.0, but that is a lower bound.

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
   CRM fixed costs and ERAA 2025 CONE (net-CONE 60.2 kEUR/MW). Three pricing designs: pay-as-clear with stepped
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
| 4 | Total cost in or near EUR 300 to 600 M | Coordinated EUR 345 to 540 M is inside. Only NL EUR 879 to 1,117 M is above. | Coordinated passes, only NL explained |
| 5 | LOLE falls monotonically, newsvendor closed form matches simulation | Monotone. Closed form 14.549 GW against simulated 14.550 GW. | Pass |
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

Tests: `python -m pytest` runs 47 tests. Tests that need raw data skip when it is missing.

## Limits

- **Single node, timing only.** The single node is used only for when scarcity falls. Its LOLE levels are not used.
- **Volumes come from TenneT.** They come from the MVZ 2026 runs plus the identity, not from this study's model.
- **MVZ correction.** TenneT corrected the MVZ 2026 on 9 October 2026. The corrigendum re-ran only the European
  variant. The 2035 only-NL run (15.1 GW) and the 2028 and 2035 shortage contributions predate it, so 2035 is left
  out. The 2030 runs used here are unchanged.
- **Reliability standard.** With these inputs the cost-based standard (CONE divided by VoLL) comes out near 1 hour,
  not 4. If the 2027 standard tightens, the volume effect would be far larger than the data-centre effect.
- **Pay-as-bid is a lower bound.** It assumes truthful bids. Real bidders raise bids towards the expected price.
- **Combined R2 and storage.** It does not model storage running empty in long cold, still spells across Europe.
  This may flatter the home battery.
- **Demand fan.** The default view shows visible connection routes only (existing contracts, time-bound headroom,
  congested areas from 2034). It is a floor, not a forecast. The view to 2035 with the queue outside the seven areas
  at a 4 to 6 year lead time is a scenario.
- **Sloped demand curve.** Its width (0.5 GW either side of the target) is a working assumption. At 0.25 GW the
  coordinated MVZ-low saving rises to EUR 48 M.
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

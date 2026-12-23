# Sizing and sharing the Dutch capacity mechanism

A transparent public model of how much firm capacity the Dutch capacity mechanism should buy for delivery year
2029-30, what it costs, and who pays. It focuses on one uncertain input: data-centre electricity demand. It builds
on TenneT's published Monitor Voorzieningszekerheid 2026 (MVZ 2026) runs. It is not a substitute for TenneT's own
models. All data is public. Euros are per year and exclude VAT unless stated.

Live dashboard: https://nl-capacity-mechanism.streamlit.app. Repository: https://github.com/Mukunda0720/nl-capacity-mechanism. Author: Mukunda Badarinath, MSc Sustainable Energy Technology (TU Delft), December 2026.
[LinkedIn](https://www.linkedin.com/in/mukunda-badarinath-79b282213). Comments welcome.

**Two-page brief:** report/brief.pdf ([view on GitHub](https://github.com/Mukunda0720/nl-capacity-mechanism/blob/main/report/brief.pdf) | [download](https://github.com/Mukunda0720/nl-capacity-mechanism/raw/main/report/brief.pdf))

**Full technical documentation and appendices:** report/report.pdf, 145 pages ([view on GitHub](https://github.com/Mukunda0720/nl-capacity-mechanism/blob/main/report/report.pdf) | [download](https://github.com/Mukunda0720/nl-capacity-mechanism/raw/main/report/report.pdf)).
Source in [report/report.md](report/report.md), rebuilt with `python report/build.py`. GitHub's PDF viewer is
unreliable for these files, so the download links are the safe route.

Costs are for delivery year 2029-30 with the whole volume bought one year ahead (Y-1), as in the design direction
that TenneT, the ministry and ACM published in July 2026 (TenneT, "High-level design CRM",
https://tennet-drupal.s3.eu-central-1.amazonaws.com/default/2026-07/High-level%20design%20CRM%20-%20Final.pdf).
The pricing rule is still contested, so we compare it like for like: pay-as-bid, the published design direction,
against pay-as-cleared, the CISAF fast-track design and the position argued by Energie-Nederland, with the same
volumes, the same intermediate price cap (IPC) for existing units and the same exemption above it. Pay-as-bid ranges
run from the lowest to the highest combination of bid rule (our default or one calibrated to Belgian bids) and
bidding (cost-based or shaded towards the expected clearing price). Pay-as-clear results for later delivery years
are a reference and run from our default bid rule to the Belgian-calibrated rule. Each finding carries a robustness tier (Robust, Conditional, Range, Exploratory).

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

**3. The pricing rule for 2029-30, like for like (Range).** With an IPC of 30 kEUR/MW a year (a working value,
swept at 25), bought for MVZ high:

| EUR M a year | Pay-as-bid (published design direction, TenneT, 6 July 2026) | Pay-as-cleared (CISAF fast track, Energie-Nederland) | Stake in the pricing decision |
|---|---|---|---|
| Coordinated | 224 to 450 | 514 | 64 to 290 |
| Only NL (1-yr Y-1 non-bankable, auction / incl. EUR 452 M shortfall) | 280 to 506 (732 to 958) | 1,481 (1,932) | 975 to 1,201 |
| Saving from sizing the Y-1 volume to the evidence, coordinated | **25 to 128** | **56 to 196** | |

The stake is EUR 198 to 290 M a year with cost-based bids and EUR 64 to 69 M with fully shaded bids in the
coordinated case. Most of the pay-as-bid range is the shading assumption: shading moves the cost by EUR 134 to
222 M, the bid rule by EUR 5 to 92 M. With full shading the two designs cost about the same, and what is left is
the IPC holding shaded bids below the price that exempt closing gas sets. In the only-NL case, a 1-year Y-1
contract cannot finance new build (1.64 GW goes unserved, valued at EUR 452 M/yr, so the global cap of
90.3 kEUR/MW binds at EUR 1,481 M clear auction / EUR 1,932 M social; under a 15-year multi-year backstop
sensitivity, only NL clears at EUR 378 to 605 M pay-as-bid and EUR 1,086 M pay-as-cleared, with EUR 53 M
over-forecast cost). The rule is still in the design phase: Energie-Nederland held a pay-as-cleared workshop at
TenneT's technical sounding board of 18 November 2026, and design notes are planned for 31 March 2027. The step
rule s/(s+f) explains when forecast error is expensive. With the whole volume at Y-1 the largest owner is pivotal in
every draw. Under pay-as-bid the IPC bounds its mark-up to EUR 16 to 53 M above cost-based bids, against
EUR 91 to 201 M without it. Endogenous payback pass-through restores cost-based net cost to EUR 224 to 317 M,
while blocking pass-through at the IPC leaves an uncompensated EUR 156 to 243 M missing-money wedge at 6.8
infra-cap hours. Admitting explicit Y-1 cross-border entry up to 3.7 GW (18 November shift) adds EUR 52 to
129 M/yr in the coordinated case while eliminating the 1.64 GW only-NL shortfall once MEC reaches 2.5 GW.
Excluding SDE++ units saves EUR 32 M on shaded bids, viable closing gas cuts EUR 103 M, and an illustrative older-gas proxy for Article 22
retiring-gas cuts triggers a 0.4 to 1.6 GW shortfall even in the coordinated case. The earlier pay-as-clear
reference of 100% at T-4, and whether its over-forecast cost is insurance, are in Appendix M of the report.

**4. Policy options for data-centre load (Exploratory).** On the design for later delivery years (75% to 90% at
Y-4, from 2032-33), own firm capacity for new data centres, as in Ireland, lowers consumer cost by EUR 40 to 47 M
against the compliant baseline, mostly because TenneT stops buying for
forecast load. Against a top-up already sized to the evidence it saves only EUR 2 to 12 M of system cost, because
the coordinated need is zero on our model up to the trigger. If the need returns, it roughly breaks even. The
existing non-firm transport right is no adequacy product (break-even EUR 46/MWh of lost computing). An
adequacy-only interruptible contract is the missing product (break-even EUR 13,800 to 14,700/MWh). It does not
exist in the Netherlands today. A queue charge cleans the queue but barely changes the over-forecast cost.

**5. Who pays (Range).** The planned rule puts at least 90% of the cost on the scarcest 1% to 5% of hours. With
no price series for 2029-30 we use R2 combined as the closest proxy. Households use **23%** of electricity and would
pay **32%**, or 27% if small users pay through ACM's tariff windows. The average household pays **EUR 8.4 to
16.8** a year excluding VAT under pay-as-bid and EUR 19.2 under pay-as-cleared (EUR 10.4 to 18.9 and 55.2 in the
only-NL 1-year Y-1 auction, or 40.5 with a multi-year backstop). The rule moves an all-electric
renter's bill by EUR 4.4 to 8.8 against a charge per kWh. A home battery saves its owner EUR 3.1 to 6.3 a year and
smart EV charging EUR 2.3 to 4.6, so the planned rule rewards household flexibility. Under the ACM windows smart
charging would earn EUR 0.1 to 0.2.

The study shows where the remaining choices lie.

## Systemic stakes (EUR M a year)

Before translating capacity-market costs into household bills (where dividing the 32% planned household share across 8.47 million households gives ~EUR 53/household for the EUR 1,418 M/yr unilateral only-NL social penalty, EUR 2.4 to 10.8/household for the EUR 64 to 290 M/yr coordinated pricing stake, and single-digit EUR 0.9 to 4.8/household only for EUR 25 to 128 M/yr coordinated sizing—compared with +20% 2027 regional network-tariff increases of ~EUR 89/yr electricity and ~EUR 140/yr combined with gas, ACM/26/202096, 27 November 2026), five systemic metrics anchor the design choices for 2029-30 and beyond:

1. **Inframarginal rent containment (5.98:1 transfer ratio):** Under coordinated pay-as-cleared (default bid rule), 85.7% (EUR 162 M of EUR 189 M/yr) of over-forecast cost is inframarginal transfer (part c), or EUR 6.0 of inframarginal payment per EUR 1 of extra firm capacity (a + b = EUR 27 M). The pricing-rule, shading, and IPC stake (EUR 64 to 290 M/yr coordinated, EUR 975 to 1,201 M/yr only NL) dwarfs pure demand uncertainty (EUR 1.8 M/yr).
2. **Actuarial insurance fairness and VoLL sensitivity:** On physical resource cost (a + b), buying for MVZ high delivers 6.5x to 7.1x reliability value at ACM's 68.9 kEUR/MWh VoLL. Counting consumer transfers (a + b + c), the ratio falls to 0.93x to 1.02x and drops below break-even (0.40x to 0.45x) at peer-EU VoLL (30 kEUR/MWh), an important sensitivity now that ACM has commissioned a fresh external VoLL study (Kamerbrief, 3 November 2026).
3. **Unilateral EU leakage penalty (+EUR 966 M/yr auction, +EUR 1,418 M/yr social under 1-yr Y-1, +EUR 572 M/yr with backstop):** Uncoordinated sizing (Only NL) nearly triples pay-as-cleared auction cost (EUR 514 M to EUR 1,481 M) unless cross-border relief of at least 2.5 GW removes the 1.64 GW shortfall. Under later Y-4/Y-1 auctions, sizing the T-1 top-up to the evidence cuts pivotal-supplier exposure from 20-80% down to <=8%, and under 100% Y-1 lowering the IPC from 30 to 25 kEUR/MW/yr caps pivotal mark-ups (EUR 16 to 53 M down to EUR 6 to 32 M).
4. **Value of Information (EUR 189 M bias vs EUR 1.8 M uncertainty):** 89.2% of the coordinated two-stage saving (EUR 212 M/yr) comes from removing systematic forecast bias (such as publishing the ICT split in MVZ) versus 0.86% from stochastic demand uncertainty.
5. **Tariff-incidence asymmetry and state-aid review:** Flat data-centre load lowers its scarcity share (7.9% per kWh to 6.7% under R2/R3), shifting cost onto households (23.3% to 31.6% planned, +46.1% for an all-electric renter) and SMEs (37.1% under R3), while ACM's evening-only W5 window (ACM/UIT/683602) erodes smart-EV rewards by 95.5% and misses 19-29% of morning scarcity (07:00-10:00). Meanwhile, departing from CISAF Annex I (pay-as-bid, 100% Y-1, cost-justified IPC exemption) may require a full CEEAG review alongside the October 2026 EC Market Reform Plan assessment of gas unprofitability (where viable closing gas cuts EUR 103 M/yr while an illustrative older-gas proxy for Article 22 retiring-gas cuts triggers a 0.4 to 1.6 GW shortfall).

## Headline: euros per household per year

Coordinated case unless stated, delivery year 2029-30, no extra connections, IPC of 30 kEUR/MW a year, 100% at
Y-1, symmetric 30% mothballing. Pay-as-bid runs from cost-based bids on our default rule to shaded bids on the
Belgian-calibrated rule.

| | Planned rule (90% on scarcest hours) | R3, ACM windows |
|---|---|---|
| **Pay-as-bid**, bought for MVZ high, total EUR 224 to 450 M | **8.4 to 16.8** | 7.1 to 14.3 |
| **Pay-as-cleared**, bought for MVZ high, total EUR 514 M | 19.2 | |
| Saving from sizing the Y-1 volume to the evidence, pay-as-bid | 0.9 to 4.8 | 0.8 to 4.1 |
| Only NL (1-yr Y-1), pay-as-bid auction EUR 280 to 506 M (+EUR 452 M shortfall) | 10.4 to 18.9 | 8.9 to 16.1 |
| Only NL (1-yr Y-1), pay-as-cleared EUR 1,481 M (multi-year backstop EUR 1,086 M) | 55.2 (40.5) | |
| Households' share of cost | 31.6% | 27.0% |

Levers per household a year under pay-as-bid, planned rule / R3: home battery 3.1 to 6.3 / 1.9 to 3.8
(for the household that owns it), smart EV charging 2.3 to 4.6 / 0.1 to 0.2, sizing the Y-1 volume to the
evidence 0.9 to 4.8 / 0.8 to 4.1 (for every household). For later delivery years, on the compliant baseline (90% at
Y-4), sizing the top-up to the evidence saves 1.1 to 1.0 under R3, and a cap with the cost-based exception saves
nothing under pay-as-clear.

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
   TenneT's need, and is left out of the curve. We call it implicit demand response for that reason. Default design: the design direction for 2029-30
   (`src/design_direction.py`), pay-as-bid with an IPC and exemption, 100% at Y-1, bids from cost-based to shaded,
   compared like for like with pay-as-cleared on the same volumes, IPC and exemption, market power on the whole
   volume and a payback sensitivity. References: pay-as-clear with stepped supply or a
   sloped demand curve, an optional cap for existing units at 25 or 30 kEUR/MW, and newsvendor and T-4/T-1 policies
   for later delivery years.
5. **Allocation (`src/allocation.py`).** Rules R0 (per kWh), R1 (top 100 hours), R2 (scarcity weights) and R3 (ACM
   tariff windows for small users, large users on R2 combined). The planned rule, the default, puts 90% on R2
   combined and 10% per kWh. Household archetypes from MFFBAS profiles and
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
| 4 | Total cost in or near EUR 300 to 600 M | Design direction (30% mothballing): coordinated EUR 224 to 450 M, only NL EUR 280 to 506 M auction (+EUR 452 M shortfall under 1-yr Y-1; EUR 378 to 605 M with multi-year backstop). Pay-as-clear T-4 reference: coordinated EUR 333 to 522 M inside, only NL EUR 850 to 1,086 M above. | Coordinated passes, only NL explained |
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

Tests: `python -m pytest` runs 602 tests, including every dashboard page headless. Tests that need raw data skip when it is missing.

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
- **Pay-as-bid spans truthful to shaded bids.** Cost-based bids give the lower bound, while shaded bids raised towards the expected clearing price up to the IPC (or own cost if exempt) give the upper bound (EUR 224 to 450 M coordinated, EUR 280 to 506 M only NL auction). Real bids depend on bidder expectations, the IPC, and the payback obligation.
- **Combined R2 and storage.** It does not model storage running empty in long cold, still spells across Europe.
  This may flatter the home battery.
- **Demand fan.** The default view shows visible connection routes only (existing contracts, time-bound headroom,
  congested areas from 2034). It is a floor, not a forecast. The view to 2035 with the queue outside the seven areas
  at a 4 to 6 year lead time is a scenario.
- **Sloped demand curve.** Its width (0.5 GW either side of the target) is a working assumption. At 0.25 GW the
  coordinated MVZ-low saving rises to EUR 47 M.
- **Data centres and ICT.** No public split of the MVZ "Datacenters & ICT" category was found. X is shown as a range.
- **One uncertain input.** Only data-centre demand is uncertain. Weather, other demand and imports stay at MVZ values in the baseline, while `results/dd_cross_border.csv` and `results/dd_regulatory.csv` sweep cross-border Y-1 entry, an illustrative older-gas proxy for Article 22 CO2 limits, SDE++ exclusion, ERAA 0.85 DSR derating, and VoLL-sloped demand.
- **Not yet decided.** Actual Dutch auction bids and the final Dutch pricing and cross-border design rules (design notes scheduled for 31 March 2027).

## The dashboard

Seven pages, each built for a quick scan: a headline that states the finding, systemic metrics (`EUR M/yr`, `GW`, `%`), interactive Plotly charts, plain-English takeaways, and tables and caveats in expanders below.

1. **Overview.** Three-KPI executive strip (`EUR M/yr` and `GW`), the CBS trigger gauge, a 4-step chain from data-centre forecast to systemic cost and rent transfer, 2x2 finding cards, and a late-2026 design levers preview.
2. **Data-centre demand.** New load needed for MVZ high and low against visible routes, the contracted-pool sweep (reacting to ICT share), and the demand fan to 2035.
3. **The 400 MW.** The CBS trigger gauge, threshold X below which the coordinated Dutch need is zero, and coordinated vs. only-NL need curves.
4. **Price and auction design.** Supply curve, the (a)/(b)/(c) split of over-forecast cost, 2029–30 design-direction tornado comparison, Y-1 bankability, cross-border Y-1 with empirical JAO Core FBMC cross-check, regulatory sensitivities, and reliability-option payback.
5. **Procurement policy.** CISAF 75%–90% Y-4/Y-1 policies, data centres covering their own load (C2), queue charges (C3), and strategic Value-of-Information & sensitivity diagnostics.
6. **Cost allocation & tariff distortion.** Sector cost shares (`EUR M/yr` and `%`) across allocation rules and ACM tariff-window peak-signal distortion for flexibility.
7. **How it works.** The method in one picture, caveats, assumptions, validation and downloads.

The sidebar has six presets, synced sliders, and a reset button. Every choice is stored in the link, so a copied URL reopens the same view. Shared colours, number formats and the glossary live in `app/ui.py`.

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

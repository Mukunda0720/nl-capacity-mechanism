# Data sources

All inputs are public. Files land in `data/raw/` through `python -m src.io.download`, which also writes
`data/raw/checksums.json` (SHA-256 per file). Access date for everything below: 30 November 2026 (TenneT Sounding Board archives and ACM 2027 tariff decision verified 13 December 2026).

Status codes used in the assumptions table: **sourced** (read from a document), **derived** (computed from sourced
numbers), **working** (no public value, swept).

## 1. TenneT adequacy work

| Source | URL | Licence / terms | What it feeds | Key numbers read |
|---|---|---|---|---|
| MVZ 2026 report v3.0 (10 Jun 2026) | tennet-drupal.s3…/2026-06/Rapport Monitor Voorzieningszekerheid 2026.pdf | TenneT public publication | method, scenario story, 36 weather years x 10 outage draws | low scenario 120 TWh (2028), 147 (2030), 188 (2035): confirms the Aurora critique figures |
| MVZ 2026 dataset zip | tennet-drupal.s3…/2026-06/MVZ2026-Datasets.zip | TenneT public publication | **demand by sector and scenario, installed capacity, batteries (GW, GWh), DSR, LOLE/EENS per weather draw, missing capacity, imports in shortage hours** | see `data/processed/mvz2026_*.csv` |
| MVZ 2026 `EVA - Detailed` gas-plant income & fixed-cost files (`EVA - Detailed - Annual net income - High demand.csv`, `EVA - Detailed - Fixed cost - High demand.csv`) | inside `MVZ2026-Datasets.zip` (`data/raw/mvz2026_datasets/`) | TenneT public publication | Dutch gas-plant energy-market net income and fixed-cost sensitivity (`results/eva_gas_income_sensitivity.csv`) | Dutch CCGT/OCGT annual net income medians 50.5 (2028) & 144.3 (2030) kEUR/MW/yr; fixed costs 39.7 / 53.4 / 67.1 kEUR/MW/yr; closing gas 1.3 GW case (our own: 15.4 minus 14.1 GW, fleet table on MVZ p. 80) |
| Tindemans, S. H., Woolf, M., & Strbac, G. (2019), *Capacity Value of Interconnection Between Two Systems* (`arXiv:1811.03131`) | https://arxiv.org/abs/1811.03131 | open preprint | theoretical foundation for 1:1 flat-load / firm-capacity adequacy identity | formal equivalence between flat load increments and perfectly firm capacity under coupled adequacy |
| MVZ 2026 corrigendum v1.1 (`DEN-26-041 v1.1`, 9 Oct 2026, PDF pp. 2–4) | https://tennet-drupal.s3.eu-central-1.amazonaws.com/default/2026-10/MVZ%202026%20corrigendum%20-%20final%20-%201.1_0.pdf | public | **replaces LOLE/EENS for 2028, 2033, 2035**. 2030 unchanged. | high: 2.8 / 10.8 / 21.8 / 32.4 h; low: 0.6 / 7.2 / 10.9 / 22.6 h. 2035 missing capacity 3.6 → 3.0 GW. Per-year 2028 CSV was not reissued |
| MVZ 2026 vs ERAA 2025 explanation (14 Oct 2026) | tennet-drupal.s3…/2026-10/Explanation of the differences… | public | context on import assumptions | |
| MVZ 2026 press release | tennet-drupal.s3…/2026-06/Persbericht… | public | 360 simulations per year | |
| MLZ 2025 report (15 May 2025) | tennet-drupal.s3…/2025-05/20250515 TenneT Monitor Leveringszekerheid 2025 final.pdf | public | validation of earlier edition | LOLE 1.1 / 12.6 / 9.2 h, EENS 0.8 / 14.1 / 15.7 GWh for 2030 / 2033 / 2035: confirmed |
| Capacity map, TenneT demand layer (read 20 Nov 2026) | capaciteitskaart.netbeheernederland.nl | public map | relief years 2034–36, queue 7.9 GW in 7 congested areas | reused from the earlier `prob` study |
| TenneT congestieonderzoek Noord-Holland afname (2025) | local copy `data/raw/reused/public_headroom/` | existing-fleet unused pool (sweep) | **2,100 MW contracted at TenneT but not yet in service, mostly data centres**; NH peak 3,217 MW |
| Netbeheer Nederland, Stand van de Uitvoering H1 2026 (5 Oct 2026) | via `screening_params.py` | open-queue sweep | TenneT demand queue 26.4 GW (end 2022) to 34.2 GW (mid 2026); 37 GW removed in the 2025 clean-up |
| TenneT TDTR results 2025 | press image, CSV | public | non-firm headroom ~2.4 GW in the 7 areas | reused |

## 2. Government and policy

| Source | URL | What it feeds | Key numbers |
|---|---|---|---|
| Kamerbrief 19 Jun 2026 "Voorzieningszekerheid van elektriciteit" (Kamerstuk 29023 nr. 705, PDF p. 9) | https://www.tweedekamer.nl/kamerstukken/brieven_regering/detail?id=2026Z13925&did=2026D31210 | cost cross-check | **EUR 300–600 M/yr**; Belgium EUR 183 M (2025-26) **and EUR 125 M (2026-27)**; NL needs ~3x Belgium's volume |
| Kamerbrief 3 Nov 2026, Kamerstuk 29023 nr. 753 (tweedekamer.nl 2026D54980, Word file) | https://www.tweedekamer.nl/downloads/document?id=2026D54980 | allocation rule, timeline | first tender 2028 for 2029-30; cost via network tariffs tied to use at scarcity; small users aligned with time-dependent tariffs; VoLL by ACM external study, CONE from ACER datasets; next update Q1 2027 |
| Beslisnota to the 3 Nov letter (19 Oct 2026) | tweedekamer.nl 2026D54981 | context | |
| Guidehouse and Frontier Economics, "Onderzoek naar capaciteitsmechanismen voor Nederland" (Jan 2026, PDF pp. 166–167) | https://zoek.officielebekendmakingen.nl/blg-1234978.pdf | VoLL, Belgian IPC range, GB caps | **VoLL NL 68,887 EUR/MWh (ACM 2022, Ecorys/SEO)**; Belgian IPC range **EUR 21–26/kW/yr** (p. 167); GB CM caps (p. 166); rough CM cost ~EUR 1,250 M/yr at 25 GW x 50 EUR/kW (no derating) |
| Ecorys & SEO Amsterdam Economics for ACM, "The Value of Lost Load for Electricity in the Netherlands" (14 Jun 2022, PDF pp. 41–42, 66) | https://www.acm.nl/system/files/documents/bijlage-bij-besluit-rapport-the-value-of-lost-load-for-electricity-in-the-netherlands.pdf | VoLL & commercial/service sector benchmark | National single VoLL **EUR 68,887/MWh** (p. 42); Commercial & service sector (incl. SBI J information & communication) **EUR 84,942/MWh** (pp. 41, 66) |
| Magnus Energy for Ministry of KGG, "Demand side response and security of supply in the Netherlands" (Jan 2026, Kamerstuk 29023 nr. 627, transmitted 4 Feb 2026, PDF pp. 25–26, Sec. 3.3.3) | https://zoek.officielebekendmakingen.nl/kst-29023-627.html | Dutch data-centre workload-shifting counter-evidence | DDCA survey: 0% currently shift workloads; realistic flexibility estimated at "at most a few percent of total consumption" due to SLAs, NIS2, DORA, GDPR |
| Kamervragen Kops (ah-1256869) | officielebekendmakingen | context | |
| Solar Magazine i43987, i44005, i44074, i44075, i45264 | solarmagazine.nl | quotes | **TenneT (Solar Magazine, 2026): ~400 MW short in 2030 "even if other European countries also act"**; 1–2 GWh batteries equivalent |

### TenneT CRM Sounding Board ("Technische Klankbordgroep Capaciteitsmechanisme")

- **Landing page:** `https://www.tennet.eu/nl/de-elektriciteitsmarkt/nederlandse-markt/capaciteitsmechanisme` (*Capaciteitsmechanisme landingspagina | TenneT*). Also linked on that page: *High-level design CRM* (6 Jul 2026, `https://tennet-drupal.s3.eu-central-1.amazonaws.com/default/2026-07/High-level%20design%20CRM%20-%20Final.pdf`) and *Session 5 slides* (18 Nov 2026, `1.15 MiB`, `https://tennet-drupal.s3.eu-central-1.amazonaws.com/default/2026-11/Website%20Klankbordgroep%2018-11.pdf`).
- **Local storage:** Downloaded `.zip` archives and 31 extracted PDFs (including nested `Homework questions 29-10.zip` in Session 4) are stored in `data/raw/tennet_klankbordgroep/`, which is gitignored via `.gitignore`.

| Session | Meeting date | S3 Archive URL & filename | Size / SHA-256 | Contents |
|---|---|---|---|---|
| **Session 1 (Kick-off)** | 27 Aug 2026 | `https://tennet-drupal.s3.eu-central-1.amazonaws.com/default/2026-09/Documenten%20Technische%20Klankbordsessie%20270826.zip` (`Documenten Technische Klankbordsessie 270826.zip`) | `4,973,365` B (`4.74 MiB`), SHA-256 `247996f6101b488ed604402e5a1e309ce072c5c27c4d18c3d47d790282dc9373` | 9 PDFs: minutes (`NC 20260827 Klankbordgroep capaciteitsmechanisme.pdf`), TenneT & EZK kick-off slides, 6 stakeholder inputs |
| **Session 2** | 17 Sep 2026 | `https://tennet-drupal.s3.eu-central-1.amazonaws.com/default/2026-10/Slides%2C%20notulen%20en%20voorbereiding%20TKBS%202.zip` (`Slides, notulen en voorbereiding TKBS 2.zip`) | `3,185,121` B (`3.04 MiB`), SHA-256 `f4a454629ea4aee40dc1ad4d565e416ffde4ae3196a2397ff5c8842403620ca3` | 9 PDFs: minutes (`Notulen 20260917 Klankbordgroep Energiemarktcapaciteit.pdf`), TenneT slides, 7 stakeholder prep inputs |
| **Session 3** | 8 Oct 2026 | `https://tennet-drupal.s3.eu-central-1.amazonaws.com/default/2026-11/Notulen%2C%20slides%2C%20vraagstukken%20ter%20voorbereiding%20TKBS%203.zip` (`Notulen, slides, vraagstukken ter voorbereiding TKBS 3.zip`) | `4,547,865` B (`4.34 MiB`), SHA-256 `d8b25acb5588f48abc3fe277493cba561c4b27bb101e595df0461c34e6127ee7` | 9 PDFs: minutes (`20261008 Klankbordgroep.pdf`), TenneT/EZK/ACM slides, 5 homework notes, Elia Auction Process & IPC Design Notes |
| **Session 4** | 29 Oct 2026 (Dec upload) | `https://tennet-drupal.s3.eu-central-1.amazonaws.com/default/2026-12/20261029%20Klankbordgroep%20Capaciteitsmechanisme.zip` (`20261029 Klankbordgroep Capaciteitsmechanisme.zip`) | `3,126,504` B (`2.98 MiB`), SHA-256 `d744ca100b39f29950259fe755453ef9a6846415ac8ccfcd374e17286fa6b1a2` | 4 PDFs: minutes (`NC 20261029 Klankbordgroep Capaciteitsmechanisme.pdf`), TenneT slides, nested `Homework questions 29-10.zip` (de-rating & XB participation) |

**What Sessions 1–4 establish on key model parameters (and why `src/design_direction.py` working assumptions stand):**
- **IPC level:** Addressed qualitatively in Sessions 1, 3, and 4 (unaddressed in Session 2). TenneT and ACM favour a uniform IPC plus an ex-ante ACM missing-money derogation up to the GPC for IPC-bound 1-year CMUs (matching the model's cost-based exemption), while deferring numeric IPC/GPC values to a future calibration report (final design notes scheduled for 31 March 2027). No EUR/MW-yr value is published, so 30 kEUR/MW/yr (swept at 25) stands as a working assumption.
- **Bid shading:** Addressed as *strategisch biedgedrag* / strategic bidding in Sessions 1, 3, and 4 (not on Session 2's agenda, aside from a passing VNO-NCW literature question on strike price vs bidding); the literal phrase "bid shading" is absent and no empirical shading factor is quantified. TenneT defends pay-as-bid while conceding in Session 4 (slide 15) *"Strategic bidding may weaken this link"*, noting in Session 3 (minutes, p. 6) that mixing 1-year and multi-year contracts leaves *"de optie om strategisch te bieden"*, and distributing Elia's IPC note describing rational shading toward the clearing price. Reporting both cost-based and shaded bounds stands.
- **Y-1 contract length:** Session 4 (`XB participation homework TKB 29-10.pdf`, slide 8) explicitly restricts cross-border capacity in Y-1 auctions to **1-year contracts only** (*"No multi-year contracts for foreign capacities"*). Domestically, Sessions 1, 3, and 4 confirm 100% Y-1 procurement for the first three transition delivery years, a 1-year delivery window (1 Nov–31 Oct), and CISAF CAPEX-linked multi-year contracts (+1 yr per EUR 25,000/MW-derated, capped at 8 yrs fossil / 15 yrs non-fossil). Domestic Y-1 multi-year eligibility was not explicitly closed, while Session 4 minutes (pp. 4–5) warn even Y-4 lead times are tight for new build (triggering a TenneT lead-time study)—supporting 1-yr Y-1 non-bankability as primary with the 15-year multi-year backstop as sensitivity.
- **Auxiliary confirmations:** Session 2 confirms EU CO2 limits (`550 g CO2/kWh`, `< 350 kg CO2/kWe/yr` pre-Jul 2019) and payback exemption for storage and DSR; Session 3 confirms SDE++ and CfD are placed on the exclusion list without temporary opt-out.

## 3. Scenarios

| Source | URL | What it feeds | Key numbers |
|---|---|---|---|
| Netbeheer Nederland VVT (Apr 2026) | netbeheernederland.nl/…/verkenning_vertraagde_transitie.pdf | data-centre category definition | "Datacenters & ICT" (p. 31; MVZ Table B3-1, p. 80, labels the same numbers "Datacenters"): 4.0 (2019 ref), 8.5 (2025 KM), **20.0 (2030 VT)**, **26.8 (2035 VT)**, KEV25 16.9 / 19.5 TWh. VT cut DC vs KM: 25→21 TWh (2030), 38→28 (2035), "only fairly certain projects" |
| PBL, *Klimaat- en Energieverkenning (KEV) 2026* (pp. 107, 112) | pbl.nl/publicaties/klimaat-en-energieverkenning-2026 | independent 2030 data-centre demand benchmark & 2030 household base (`src/allocation.py`) | Data centres (p. 112): **21 PJ in 2025**, **56 [29–70] PJ = 15.6 [8.1–19.4] TWh in 2030**; households (p. 107): **82 [72–92] PJ = 22.8 TWh in 2030** (heat pumps inside, home EV outside) |
| Netbeheer Nederland, *Scenario's 2025* (section 4.4.3) | netbeheernederland.nl | queue-based demand methodology context | Builds data-centre demand from connection requests × realisation probability; TenneT MVZ 2026 high uses its "extra low" path |

## 4. Data centres

| Source | URL | What it feeds | Key numbers |
|---|---|---|---|
| CBS news 2026/47 (18 Nov 2026) | cbs.nl/en-gb/news/2026/47/… | validation 1 | **5,664 GWh in 2025 (provisional)**, 5.0% of use; 4.6% in 2024; ~50 large sites >90%; in-house DCs 142 GWh not included |
| Netbeheer NL code proposal GOTORK, BR-2026-2283 (8 Oct 2026) | acm.nl/…/codewijzigingsvoorstel-uitbreiding-gotork… | permit cap | **Noord-Holland municipalities cap DC permits at 550 MW** |
| Ember, "Grids for data centres in Europe" (Jun 2025) | ember-energy.org/app/uploads/2025/06/… | utilisation | **44%** of nominal rating in 2024 (IEA, McKinsey); Norway 30% |
| Nieuwsuur via NL Times (16 Oct 2026) | nltimes.nl/node/93238 | queue size | ~15 GW DC of 44.2 GW queue. NL Times blocks scripts. The 15 GW, "attributed to Netbeheer Nederland", is confirmed in a secondary write-up (gadgetreview.com, 16 Oct 2026, saved in `web/`). 44.2 GW total from the earlier study's register (`screening_params.py`) |
| Earlier screening model (`prob`, Nov 2026) | local, copied to `src/screening_model.py`, `src/screening_params.py` | build probability | Beta, mean 0.32, calibrated to TenneT 2025 queue clean-up (49% removed); AEP Ohio holdout |
| CBS, "Elektriciteitsproductie en uitvoer op recordniveau" (March 2026) | https://www.cbs.nl/nl-nl/nieuws/2026/11/elektriciteitsproductie-en-uitvoer-op-recordniveau | Dutch electricity trade balance 2015-2025 (`results/cbs_net_trade.csv`, dashboard only) | Net export 2025: **14.0 TWh** (provisional), 4.2 TWh in 2024 |
| Commission for Regulation of Utilities (CRU, Ireland), `CRU/2025236` (12 Dec 2025, PDF pp. 60–61, 82) | https://cruie-live-96ca64acab2247eca8a850a7e54b-5b34f62.divio-media.com/documents/CRU2025236_Large_Energy_User_connection_policy_decision_paper.pdf | international benchmark for data-centre own firm capacity & curtailment rules | Large Energy User connection policy: mandatory dispatchable on-site / contracted generation and system-adequacy curtailment rules |
| Tselentis, N., Macdonald, R., Palone, M., & Deka, D., "Delay-aware data center investments under flexible interconnections" (`arXiv:2612.07601v1`, 4 Dec 2026, PDF pp. 5–6, Tables II–III) | https://arxiv.org/abs/2612.07601 | data-centre unserved computing value range (`src/c2_firmness.py`) | Unserved compute opportunity cost **USD 8 M/MW-yr (~USD 913/MWh**, sensitivity USD 114–1,712/MWh) for annual delayed energization; **USD 183/MWh** for 4-hour deferred computing |
| Mishra, T., Omidi, A., & Almassalkhi, M. R., "Job-Level Workload Allocation for Data Centers Under Flexible Interconnections" (`arXiv:2611.19073v1`, 14 Nov 2026, PDF pp. 1, 4, Table I) | https://arxiv.org/abs/2611.19073 | AI GPU rental interruption cost benchmark (`src/c2_firmness.py`) | H100 SXM GPU rental **USD 3–5/GPU-hour = USD 4,300–7,100/MWh** on chip power alone (700 W/GPU); Table I job tiers USD 1,500 / 3,000 / 6,000/MWh |

## 5. Price, CONE, derating

| Source | URL | What it feeds | Key numbers |
|---|---|---|---|
| Elia CRM info session slides (13 Nov 2025, hosted by COGEN Vlaanderen, PDF p. 3, Slide 11) | https://cdn.nimbu.io/s/uo3nd3c/assets/1763022845980/3_elia_crm.pdf | Belgian prices (`src/belgian_price_check.py`) | weighted avg existing under IPC: 15.695 (25/26 Y-1), 19.893* (25/26 Y-4; *not updated after re-run), 25.825 (27/28 Y-4), 25.832 (28/29 Y-4) kEUR/MW/yr |
| Elia CRM auction reports, six PDFs (30 Oct 2025: Y-1 2026-27, Y-2 2027-28, Y-4 2029-30; 29 Oct 2026: Y-1 2027-28, Y-2 2028-29, Y-4 2030-31; PDF pp. 6–7). Saved by hand from elia.be because the site blocks scripts. Stored in `data/raw/elia/` | https://www.elia.be/en/grid-data/adequacy/crm-auction-results | **p4, p1, volumes, Belgian price check** (`src/io/extract_elia.py`, `src/belgian_price_check.py`) | Y-4 2029-30: **4,689.57 MW derated at 27,333.51 EUR/MW/yr** (IPC selected 25,387.81, non-IPC 32,333.56, highest 74,300). Y-1 2026-27: 4,555.56 MW at 14,013.33 (IPC). Y-2 2027-28: 3,237.96 MW at 25,115.54 (all selected; split masked). Y-4 2030-31: 769.28 MW at 18,143.43 (IPC 18,906.81, non-IPC 16,262.02). Y-2 2028-29: 1,565.66 MW at 21,643.27 (IPC). **Y-1 2027-28: 0 MW selected (submitted IPC avg 10,112.60).** Total contracted for 2029-30 across auctions: 7,198.75 MW derated. Elia's terms forbid republishing the reports, so only the extracted numbers go in the repo |
| Elia CRM assumptions workbook and explanatory note for DY2026 Y-1, DY2027 Y-2, DY2029 Y-4 (public consultation, 12 Apr 2024). Saved by hand, stored in `data/raw/elia/` | elia.be | **Belgian CONE inputs, forced outage rates, IPC costs** (`calibration_inputs()` in `src/io/extract_elia.py` → `data/processed/elia_crm_calibration_inputs_DY2029.csv`) | New OCGT 557 EUR/kW CAPEX, 26 FOM, 20 yr. CCGT 709 / 32 / 20. Large battery 912 / 25 / 15. Forced outage: CCGT 5.5%, OCGT 8.2%, batteries 2%. Existing OCGT fixed O&M 20 / 23 / 29 (low, mid, high). **Data centres: 50% of extra load assumed flexible.** Point B of the demand curve sits at net-CONE. **No derating factors in these files.** Elia sets them in its separate calibration report, so the Flexcity values stay the reference |
| Flexcity CRM slides (May 2026) | cdn.nimbu.io/…/flexcity… | derating references | **BESS 27% (2 h), 42% (4 h)**; gas CHP 94%; emergency gen 91%; DSM 19–100%. Secondary source quoting Elia categories |
| GB Panel of Technical Experts report on the NESO ECR 2026 (Jul 2026, pp. 4, 12) | assets.publishing.service.gov.uk/…/panel-of-technical-experts-report-on-the-NESO-electricity-capacity-report-2026.pdf | GB derating method & procurement uncertainty rule | method and Britain's **"least-worst regret"** volume-setting rule (pp. 4, 12); battery factor table not in this report |
| ERAA 2025 economic parameters (ENTSO-E) | eepublicdownloads…/ERAA_2025_EconomicTechnicalInvestmentParameters.zip | CONE | OCGT CAPEX 536 EUR/kW, FOM 22.4 EUR/kW/yr, WACC 6.17%, 25 yr → **gross CONE ≈ 64 EUR/kW/yr (derived)**; BE TSO: 680 EUR/kW, 4.7%, 20 yr → ≈ 76 |
| ERAA 2025 other data | …/ERAA_2025_OtherData.zip | outages | **NL gas forced outage rate 5.9–6.2%**, coal 8%, nuclear 3% |
| ERAA 2025 demand data (442 MB) | …/ERAA_2025_DemandData.zip | hourly demand shape, 36 climate years | see section 7 |
| ERAA 2025 NTCs | …/ERAA_2025_NTCs.zip | import cap sanity check | |
| JAO Core Publication Tool API (`maxNetPos`, `netPos`, `shadowPrices`) | https://publicationtool.jao.eu/core/api | public keyless API | empirical 2024–2026 winter NL Core Flow-Based import headroom (`-minNL`) & binding CNECs (`src/jao_fbmc_check.py` → `results/jao_fbmc_*.csv`) | 2,928 winter hours; stressed NL-import P10–P50: 3.21–4.49 GW; >=2.5 GW in 97.2% of stressed NL-import hours, >=3.7 GW in 77.4% |
| ACER EU CONE dataset (CHEST, *Techno-economic parameters*, updated 29 Jul 2026). CAPEX and FOM checked on the page on 29 Dec 2026, WACC (3.53% real) and lifetime (30 years) on 30 Dec 2026 | https://aegis.acer.europa.eu/chest/dataitems/1281/view | consistent Dutch CONE sensitivity (`results/dutch_cone_sensitivity.csv`) | **Dutch Gas OCGT: CAPEX 956.41 EUR/kW, FOM 31.39 EUR/kW/yr, WACC 3.53% real, 30 yr -> Gross CONE 83.6, Net CONE 77.4 kEUR/MW/yr** (vs ERAA 2025 EU average 536 EUR/kW -> Net CONE 60.2) |
| ACER Decision 02/2026 (4 Feb 2026), ENTSO-E SDAC Harmonised Maximum Clearing Price notice (13 Sep 2022) & TenneT MVZ 2026 (p. 85) | acer.europa.eu / entsoe.eu / MVZ 2026 p. 85 | reliability-option payback price cap (`src/design_direction.py`, `results/dd_payback.csv`) | **SDAC price cap 4,000 EUR/MWh** (base, Art. 3(1) Annex I); **6,500 EUR/MWh** (MVZ p. 85 sensitivity) |

## 6. Households and allocation

| Source | URL | What it feeds | Key numbers |
|---|---|---|---|
| CBS StatLine 86290NED | opendata.cbs.nl OData | household count | **8,474,674 on 1 Jan 2026**: confirmed |
| CBS StatLine 83989NED (energy balance by sector) | opendata.cbs.nl OData | group volumes | final electricity use 2025: 106.1 TWh; dwellings 22.4; services 36.0; industry 30.9; agriculture 8.6; transport 5.5 |
| MFFBAS standard profiles 2026 v1.01 (energiedatawijzer.nl) | energiedatawijzer.nl/app/uploads/…/Profielen-elektriciteit-2026-v1.01.zip | household shapes | E1A/E1B/E1C, AZI/AMI, offtake and feed-in, 15 min |
| ACM change order on small-user time-dependent tariff, ACM/UIT/683602 (21 Jul 2026) & ACM small-user draft decision ACM/UIT/683604 (8 Oct 2026, p. 4) | acm.nl/…/ontwerp-codebesluit-volume-en-tijdsafhankelijke-tarieven-voor-kleine-aansluitingen-acm.pdf | **R3 windows & draft weights** | month x hour matrix W1–W5; winter peak block 17–22 h. Saved as `data/processed/acm_small_user_tariff_windows.csv`. **8 Oct 2026 draft weights (`ACM/UIT/683604`, p. 4): `0 / 0.31 / 0.48 / 0.65 / 1.00`** (W1–W5) |
| Netbeheer NL tariff proposal annex 5 (BR-2026-2242) | acm.nl | R3 | share of kWh per W category for E1A/E1B |
| ACM, "ACM stelt tarieven netbeheerders 2027 vast" (27 Nov 2026), Case `ACM/26/202096` (`Tarievenbesluiten 2027`, dated 13 Nov 2026; TenneT `ACM/UIT/1125474`) | `https://www.acm.nl/nl/publicaties/acm-stelt-tarieven-netbeheerders-2027-vast` (EN: `https://www.acm.nl/en/publications/acm-sets-2027-tariffs-system-operators`) | 2027 household network-tariff context | **~20% average regional DSO transport tariff increase (~EUR 89/yr electricity, ~EUR 52/yr natural gas, ~EUR 140/yr combined)**; transport tariffs ~30% of average household energy bill; direct TenneT HS connections ~+20% |
| Berenschot, "Financiële effecten tijdsafhankelijke nettarieven voor huishoudens" (21 Aug 2026) | tweedekamer.nl 2026D43639 | archetypes | |
| Kabinetsreactie TDT (15 Sep 2026) | eerstekamer.nl | archetypes | |
| ElaadNL Charging Profiles Generator (exported by hand 30 Nov 2026, tool update Nov 2025). Charge point, home, car_bev, 11 kW, 100 profiles, 2030, middle scenario, seed 123. Stored in `data/raw/elaad/` | elaad.nl/en/data/tools-dashboards | **EV profile, unmanaged and smart (17–23 h, 4 kW base, ramp 1 kW/h, no pooling)** | about 2,070 kWh per car per year. Smart delivers 98.1% of the unmanaged energy (1.9% unmet). Winter 17–22 h load falls 40% (62 → 37 kW per 100 cars). 100-car peak falls 155 → 114 kW and moves to midnight. ElaadNL disclaimer: indicative, valid 24 months |
| ElaadNL, "Het effect van netbewust laden" (2024) | elaad.nl/wp-content/uploads/2024/11/Onepager_4kw_pooling_def.pdf | check on smart settings | 4 kW base in 17–23 h cut the average evening peak by more than 40% |
| KNMI hourly data, De Bilt (260), 2011–2026 | cdn.knmi.nl/…/uurgeg_260_*.zip | heat-pump profile | KNMI open data (CC BY 4.0) |

## 7. Time series for the adequacy model

| Source | Status |
|---|---|
| ERAA 2025 demand data | have (442 MB). NL files in `eraa2025/demand_nl/` |
| ERAA 2025 PECD RES (wind and solar capacity factors per climate year) | have (1.27 GB zip, approved, checked complete). NL files only extracted to `eraa2025/pecd_nl/` (120 files, 438 MB). 2030 NL00 mean CF: offshore 0.50, onshore 0.27, PV rooftop 0.10–0.11, 36 weather years, 8,760 h |
| ERAA 2025 demand parts NL (heat pumps, EVs), 2030 | have, from the demand zip, in `eraa2025/demand_nl/` | household heat-pump and EV volumes and shapes (allocation) | HP 10.15 TWh mean over 36 weather years (8.5 to 12.1), EV 16.05 TWh |
| ERAA 2025 neighbour data 2030: demand and PECD for BE00, DE00, UK00, DKW1, DKE1 | have, extracted to `eraa2025/nb/` | R1 on the combined residual load | |
| ERAA 2025 dashboard raw data, GenerationCapacities.csv (`data_version` = 'ERAA 2025 final') | have, in `eraa2025/dash/` | neighbour wind and solar MW for the combined residual | 2030 solar / offshore / onshore MW: BE 15,635 / 2,260 / 5,583. DE 215,001 / 24,089 / 94,500. GB 33,732 / 45,949 / 25,825. DK-W 15,153 / 2,872 / 5,571. DK-E 5,725 / 663 / 880 |
| Energy-Charts NL public power 2023–2025 (load, wind, solar, 15 min) | have, reused from `prob` |
| OPSD NL + neighbours hourly | have, reused |

## Rebuild the data

The repository holds the code and the derived results, not the raw inputs. To rebuild from scratch:

1. `python -m src.io.download` fetches the public files and writes `data/raw/checksums.json`. Add `--large` for the
   ERAA PECD zip, which is over 1 GB.
2. `python -m src.io.extract_eraa` copies the ERAA 2025 demand, PECD and capacity files the study uses.
3. `python -m src.io.extract_mvz` turns the MVZ 2026 dataset zip and the October corrigendum into
   `data/processed/mvz2026_*.csv`.
4. Save the six Elia CRM auction reports from elia.be by hand into `data/raw/elia/` (the site refuses scripts).
   Then run `python -m src.io.extract_elia`, which needs `pdftotext` on the PATH.
5. Export the ElaadNL home charging profiles (BEV, 11 kW, 100 profiles, 2030, smart off and smart 17-23 h) from
   the ElaadNL Charging Profiles Generator into `data/raw/elaad/`.
6. Put the reused headroom inputs in `data/raw/reused/`: the capacity map CSV (TenneT demand layer, read
   20 November 2026), the OPSD neighbour series, the Energy-Charts public power files for 2023 to 2025 and the
   TenneT TDTR files.
7. `python -m src.pipeline` runs the model and writes `results/`.

### What is committed and why

| Data | Committed | Reason |
|---|---|---|
| `results/` | Yes | Our own derived outputs |
| CBS StatLine extracts (`data/raw/cbs/`) | Yes | CC BY 4.0, attributed here |
| ACM tariff windows (`data/processed/acm_small_user_tariff_windows.csv`) | Yes | Numbers from a public government document |
| MVZ 2026 extracts (`data/processed/mvz2026_*.csv`) | No | TenneT publishes them but states no reuse licence. Rebuilt by `extract_mvz` |
| Elia CRM extracts (`data/processed/elia_*.csv`) | No | Elia terms unclear and the site blocks scripts. Rebuilt by `extract_elia` |
| ERAA 2025, PECD, KNMI, MFFBAS raw files | No | Large. Fetched by `download` |
| ElaadNL exports | No | Generator terms do not cover redistribution |
| Capacity map, OPSD, Energy-Charts, TDTR (`data/raw/reused/`) | No | Mixed or unclear terms |
| Saved news pages (`data/raw/web/`) and copied article text | No | Copyright |
| TenneT Sounding Board archives (`data/raw/tennet_klankbordgroep/`) | No | Public TenneT S3 zips (~15.1 MiB, 31 PDFs); gitignored and linked in Section 2 |

The dashboard reads only `results/`. It needs none of the uncommitted files.

## Known gaps

See `README.md` ("Limits") and `report/report.md` for documented data gaps, working assumptions, and sensitivity ranges.

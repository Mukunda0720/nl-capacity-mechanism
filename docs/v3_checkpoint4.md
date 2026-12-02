# Study v3, Checkpoint 4: the pre-Phase 5 changes, and Phase 5

All numbers come from `results/`. Unless a line says otherwise:

- the case is coordinated
- the design is pay-as-clear with sloped demand
- the mothball rate is 30%
- euros are EUR M a year
- ranges run from our default bid rule (r = 0.5) to the Belgian-calibrated rule (r = 0.28)

Tests: 66 pass. New: `src/t1_power_cisaf.py`, `tests/test_phase5_v3.py`, `scripts/screens.py`, `report/brief.md`, `report/build_brief.py`, `fig_5_9_cisaf.png`.

## 1. T-1 market power on the compliant baseline (Conditional)

Rerun of D4 on the 90% baseline (`results/v3_t1_power_cisaf.csv`). Plant-level ownership for 24 plants, 2,000 random merit orders, three plant lists.

| | All plants (uncertain Engie assigned to Engie) | Uncertain Engie plants removed | Confirmed plants only |
|---|---|---|---|
| Baseline (top-up to MVZ high): draws with a pivotal owner | 22% to 24% | 32% to 34% | 79% to 81% |
| Baseline: median residual supply index | 1.18 to 1.13 | 1.10 to 1.07 | 0.79 to 0.78 |
| Top-up to the evidence: draws with a pivotal owner | 0.4% to 0.6% | 2.1% to 2.7% | 7.5% to 8.9% |
| Top-up to the evidence: median residual supply index | 4.0 to 3.3 | 3.8 to 3.2 | 2.7 to 2.3 |
| Sizing saving, cost bids | 34 to 31 | 34 to 31 | 34 to 31 |
| Sizing saving, T-1 bids at the T-4 clearing price | 34 to 31 | 34 to 31 | 34 to 31 |
| Sizing saving, pivotal draws clear at net CONE | 41 to 39 | 44 to 42 | 58 to 57 |

- **This is a change from Checkpoint 3.** On the old reference T-1 bought almost nothing, so an owner was pivotal in 1.9% to 15% of draws. On the 90% baseline T-1 buys 1.2 to 1.3 GW of the 2.6 GW left uncontracted, so market power matters much more.
- **It strengthens the sizing lever.** Sizing the top-up to the evidence cuts T-1 volume to 0.3 to 0.4 GW and the pivotal share to at most 9%. If pivotal draws clear at net CONE, the baseline costs 7 to 27 more and the sizing saving rises to 41 to 58 on our default rule and 39 to 57 at the Belgian end.
- **The T-4 clearing-price bound changes nothing.** The units left for T-1 already bid above the T-4 clearing price, so paying them at least that price adds nothing.
- **Mothball sweep.** With no mothballing the baseline pivotal share is 5% to 38%. At 60% it is 100%.
- **Only NL.** At 90% at T-4 T-1 needs every existing unit left (about 0.6 GW), so an owner is pivotal in every draw. At net CONE both policies cost 15 more and the sizing saving stays at 53.
- **Limitation added** (report, Section "Market power at T-1" and Limitation 2). Existing units may hold back from T-4 to sell at T-1. Partial evidence that this has not happened in Belgium: Y-1 2026-27 cleared at 14.0 kEUR/MW (4.6 GW) and Y-1 2027-28 selected nothing, against Y-4 averages of 27.3 (2029-30) and 18.1 (2030-31). Partial because the delivery years differ and Belgium pays as bid.

## 2. Baseline share

| Sizing saving | 75% at T-4 | 87.5% at T-4 | 90% at T-4 |
|---|---|---|---|
| Coordinated, default | 30 | 37 | 34 |
| Coordinated, Belgian-calibrated | 30 | 31 | 31 |
| Only NL | 53 | 53 | 53 |

**One correction to the reason you gave.** The 90% share is not where sizing the top-up saves most. On the default rule the saving peaks at 87.5% (37 against 34). So the report says: the baseline uses 90% because it is the compliant share closest to a single T-4 purchase of MVZ high, the practice the band replaces. It also says the saving is 30 to 37 across the band. New table `tab:cisafshare`.

## 3. Consistency sweep

- **Report.** The headline cost is the compliant baseline everywhere. The 195 over-forecast cost, the 219 / 85 saving, 17.2 EUR and 6.2 EUR now appear only as labelled reference rows or sentences ("100% at T-4, not CISAF-compliant"). The archetype paragraph, tornado text, objections, conclusions and recommendations use compliant numbers. The term we retired for the over-forecast cost: 0 hits. "Auction design removes more than any household device": 0 hits in the report, README and dashboard. It remains only in the historical Checkpoint 1 memo, where it is quoted as the claim we softened.
- **README.** Rewritten top: five findings in the agreed order and a headline table on the compliant baseline, with the reference as a labelled row.
- **Dashboard.**
  - Overview: the household bill in the chain, the base-household figure and the lever bullet now use the compliant baseline at both bid ends. The auction-design bullet labels the 91% price share as reference.
  - Price: an info box frames the page as the reference mechanism, gives the compliant sizing saving for the case shown, and the metrics, chart title and bullets carry "reference".
  - Who pays: already on the compliant baseline (Phase 4).
- **Memo.** The Checkpoint 3 memo labels its C1 and C4 reference numbers.
- **Wording to flag.** Your headline (c) gave the reference as "EUR 53 to 219 M". Those are two different quantities: the over-forecast cost is 195 to 53, and the saving against the reference is 85 to 219. The report and brief use the over-forecast cost, 195 to 53.

## 4. Screenshots

`docs/v3_screens/`, full page at 1440 px width, taken by `python scripts/screens.py` against the local app (headless Chrome over the DevTools protocol, no extra packages):
`0_overview`, `1_demand`, `2_threshold`, `3_price`, `4_policy_volume`, `5_policy_c2`, `6_policy_c3`, `7_who_pays`, `8_how_it_works`.

## 5. Phase 5

- **Headline order** a to e in the abstract, executive summary ("What we found", "What it means", recommendations), conclusions ("Main findings") and the brief. The closing line in each: "The design already protects consumers well. The study shows where the remaining choices lie."
- **Length.** Main text 20,890 words (was 24,910 before Phase 5, plus about 2,000 new words). Moved to appendices: data sources in detail, the data-centre model in detail, demand sweeps, the proof of the identity, procurement policies against the reference, the cap and the closing units, the insurance argument, anticipated objections. Each leaves a short summary and a cross-reference in the main text.
- **New in the main text.** Section "Policy options for data-centre load" (two products table, C2 table with consumer and system bases, transfers apart, Bal 4.54 cited from wetten.overheid.nl, motion 739 as held with case 2026Z22981, the queue charge), "What would have to be true" (flip table), the T-4 share table, the new market-power section, and Fig 5.9 (compliant policies, both bid ends).
- **References added.** ACM (2024) codebesluit, Bal (2026) art. 4.54, CRU/2025236, Red Eléctrica (2026), Royal Decree-law 7/2026, TNO-2026-18185, Kamerstuk 29023 nr. 739.
- **Brief.** `report/brief.pdf`, two pages, for a TenneT market-design reader. Build: `python report/build_brief.py`.
- **Checks.** Report PDF builds, no undefined references, no em-dashes, no semicolons in prose, no use of the retired term for the over-forecast cost. Hard-coded section and appendix numbers replaced by labels.

## 6. Review fixes before the pre-push checks

1. **ICT share and corrected demand.** Share of draws in which the coordinated need returns (`results/v3_backtest_corrected.csv`):

   | | ICT 0%, 2030 | ICT 0%, delivery year | ICT 25%, 2030 | ICT 25%, delivery year |
   |---|---|---|---|---|
   | Model as published | 0% | 0% | 6% | 7% |
   | Corrected, mean error | 4% | 6% | 70% | 73% |
   | Corrected, smallest to largest error | 0% to 32% | 0% to 37% | 43% to 84% | 48% to 86% |

   Your wording said the need "stays at zero" on the model as published. That holds at ICT 0% only. At ICT 25% it returns in 6% to 7% of draws, so the text says that. "Inside the band" is gone from the brief, abstract, executive summary, conclusions, README and the Overview gauge. The open question (the data-centre share of the category) is in the brief's choices and in Future work. New report table `tab:needreturn`.
2. **Threshold X** is Conditional on the Overview gauge, the 400 MW page and the report's tier table. The 400 MW page leads with the CBS trigger. Its metric shows X for the selected ICT share, and the chart has a dotted marker for the back-test-corrected median.
3. **Own firm capacity.** New wording everywhere. Corrected case (`results/v3_c2_firmness_corrected.csv`, corrected demand, ICT 25%, MVZ high new-site load 1.04 to 0.73 GW): the coordinated need returns in 73% of draws. Against the evidence-sized top-up V1 cuts consumer cost by 7 to 21 and changes system cost by +8 to -6. V2 +9 to -5. Only NL: consumer 10, system +5. Backup 0.5 GW: 23 to 26. We report it against the evidence-sized top-up only, because against the MVZ-high baseline the netted target falls below need in some draws. The backup bar carries the Bal 4.54 permit label.
4. **Volumes.** Same delivery year and draws. The report gives target volumes (14.46 and 15.31 GW). The price chart gave volumes cleared on the sloped demand curve (14.8 and 15.5 GW), which run past the target below net CONE. The chart now shows both, labelled, and the report and brief say "target, delivery year 2029-30".
5. **Range order.** Every bid-rule range runs default first, stated once per document and page. Ranges across other inputs are labelled (for example "41 to 58 default, 39 to 57 Belgian, across plant lists"). Two older ranges whose source split I could not recover (two auctions 21 to 27, hybrid 0.0 to 3.1) are labelled "lowest to highest across the two bid rules".
6. **Brief.** Figure 2 (trigger chart) on page 2, draws defined, footer with version, date, links and LinkedIn, baseline row with the pivotal-at-cap amounts (365 to 383 default, 506 to 525 Belgian). Still two pages.
7. **Overview.** "Five findings in two minutes", cards a to e. Chain card 3 is the compliant average price, 23 to 33 kEUR/MW/yr.
8. **Who pays.** "5.6 points". The single-node row reads "Sensitivity, timing from the single-node model (unreliable)".
9. **Demand page.** Corrected 2030 band, CBS 2018 to 2025 as points, and the MVZ path note in the subtitle.

Checks: 66 tests pass, report PDF 119 pages with no broken references, brief 2 pages, no em-dashes or semicolons in the documents or dashboard text, screenshots retaken.

## Open items

1. **Belgian IPC decree.** Still behind Elia's Cloudflare challenge. If you can download it, I will check the 0.28 calibration.
2. **Belgian Y-4 for the same delivery years as the Y-1 auctions** (2026-27, 2027-28). A like-for-like comparison would make the withholding evidence stronger. The reports are on elia.be, which blocks scripts.
3. **Value of lost computing.** No public figure, so break-even values are shown.

## Next

Committed to the local branch `v3`, not pushed. When you approve, I push `v3` and open a pull request to `main`, which updates the live dashboard.

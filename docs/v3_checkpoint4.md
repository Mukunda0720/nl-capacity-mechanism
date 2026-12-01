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
| Baseline: median residual supply index | 1.13 to 1.18 | 1.07 to 1.10 | 0.78 to 0.79 |
| Top-up to the evidence: draws with a pivotal owner | 0.4% to 0.6% | 2.1% to 2.7% | 7.5% to 8.9% |
| Top-up to the evidence: median residual supply index | 3.3 to 4.0 | 3.2 to 3.8 | 2.3 to 2.7 |
| Sizing saving, cost bids | 31 to 34 | 31 to 34 | 31 to 34 |
| Sizing saving, T-1 bids at the T-4 clearing price | 31 to 34 | 31 to 34 | 31 to 34 |
| Sizing saving, pivotal draws clear at net CONE | 39 to 41 | 42 to 44 | 57 to 58 |

- **This is a change from Checkpoint 3.** On the old reference T-1 bought almost nothing, so an owner was pivotal in 1.9% to 15% of draws. On the 90% baseline T-1 buys 1.2 to 1.3 GW of the 2.6 GW left uncontracted, so market power matters much more.
- **It strengthens the sizing lever.** Sizing the top-up to the evidence cuts T-1 volume to 0.3 to 0.4 GW and the pivotal share to at most 9%. If pivotal draws clear at net CONE, the baseline costs 7 to 27 more and the sizing saving rises to 39 to 58.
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
- **Wording to flag.** Your headline (c) gave the reference as "EUR 53 to 219 M". Those are two different quantities: the over-forecast cost is 53 to 195, and the saving against the reference is 85 to 219. The report and brief use the over-forecast cost, 53 to 195.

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

## Open items

1. **Belgian IPC decree.** Still behind Elia's Cloudflare challenge. If you can download it, I will check the 0.28 calibration.
2. **Belgian Y-4 for the same delivery years as the Y-1 auctions** (2026-27, 2027-28). A like-for-like comparison would make the withholding evidence stronger. The reports are on elia.be, which blocks scripts.
3. **Value of lost computing.** No public figure, so break-even values are shown.

## Next

Committed to the local branch `v3`, not pushed. When you approve, I push `v3` and open a pull request to `main`, which updates the live dashboard.

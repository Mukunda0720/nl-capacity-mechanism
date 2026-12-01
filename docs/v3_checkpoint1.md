# Study v3, Checkpoint 1: Phase 1 numbers

All results come from `results/`. New files:

- `procurement_saving_decomposition.csv`
- `procurement_policies_review.csv`
- `review_levers.csv`
- `review_new_load_2030.csv`
- `v3_cbs_trigger.csv`
- `v3_only_nl_knife_edge.csv`
- `v3_insurance.csv`
- `v3_r1_nl_levers.csv`
- `v3_low_income.csv`
- `v3_attrition.csv`
- `v3_lead_cap.csv`

Unless a line says otherwise:

- The design is pay-as-clear with sloped demand (the default).
- The case is coordinated.
- The mothball rate is 30%.
- The cost rule is R3. R2 combined is given in brackets.
- Euros are EUR M a year, or EUR per household a year excluding VAT.

## 1. The T-4/T-1 saving: decomposition (Exploratory)

| EUR M a year | Stepped | Sloped (default) |
|---|---|---|
| Buy for MVZ high at T-4 | 532.4 | 539.7 |
| Two-stage optimum | 320.9 | 320.9 |
| **Saving** | **211.6** | **218.8** |
| Over-forecast avoided (MVZ high less one-auction perfect foresight) | 202.5 | 194.7 |
| Segmentation part (one-auction less split perfect foresight) | 8.8 | 21.5 |
| Remaining uncertainty part (saving less segmentation) | 202.8 | 197.3 |
| Cost left by uncertainty (two-stage less split perfect foresight) | 0.3 | 2.5 |
| Saving with no segmentation (every MW paid one price) | 201.2 | 208.5 |

**Segmentation.** It explains why the two-stage policy beats one-auction perfect foresight. It is small: 4% of the saving under stepped supply and 10% under the sloped design.

**The literal bound.** Setting the T-1 price equal to the T-4 price changes nothing. T-1 bids already sit above the T-4 price on our curve. The single-price bound above is the stricter test.

**What this says.** The base case assumes no market power at T-1. Even with all segmentation removed, the saving is EUR 201 to 209 M. So the saving comes from not buying for MVZ high. The proposed headline "keeps existing units off the new-build price" is not supported for the coordinated case.

**Belgian check.** The Elia auction reports, both pay-as-bid, give:

| Auction | Volume | Average price |
|---|---|---|
| Y-1 2026-27 | 4,560 MW | 14.0 kEUR/MW |
| Y-4 2029-30 | 4,690 MW | 27.3 kEUR/MW |
| Y-1 2027-28 | 0 MW | none |

So "Belgian Y-1 volumes are small" holds for 2027-28 but not for 2026-27. We will say exactly that.

**Reliability.** This is the new column for Table 5.7, coordinated case.

| Policy | Draws meeting the standard | Expected shortfall | Shortfall when short |
|---|---|---|---|
| Every policy except the newsvendor | 100% | 0 MW | none |
| Newsvendor | 92% | 3 MW | 34 to 35 MW |

## 5. Only NL sits on a knife-edge (Exploratory)

| Only NL, EUR M (share of draws meeting the standard) | Stepped | Sloped |
|---|---|---|
| Buy for MVZ high | 1,116.9 (100%) | 1,116.9 (100%) |
| Two-stage optimum | 621.8 (69%) | 621.8 (69%) |
| P50 at T-4, rest at T-1 | 621.9 (66%) | 928.2 (72%) |
| Two-stage optimum meeting the standard in every draw | 1,084.8 (100%) | 1,084.8 (100%) |
| Single T-4 auction meeting the standard | 1,084.2 (100%) | 1,084.2 (100%) |

**What happens when the step moves.** The step is the end of the existing and retiring curve, at 17.77 GW.

| Step position | Two-stage optimum | Draws meeting the standard |
|---|---|---|
| +0.2 GW | 615.8 | 92% |
| −0.2 GW | 646.0 | 22% |
| 50% or 0% of closing gas available | 937.5 to 1,073.6 | 0% to 78% |

The reliable options stay at 1,084 to 1,085 in every variant.

**Conclusion.** The only-NL saving of about EUR 495 M is bought with shortfall. At the standard it is about EUR 32 M, and the knife-edge does not change that figure.

## 2. Levers on one design (sloped default, coordinated)

| Lever | EUR M | EUR per household, R3 (R2 combined) |
|---|---|---|
| Bill, buy for MVZ high | 539.7 | 17.2 (20.7) |
| Two-stage optimum | 218.8 | 7.0 (8.4) |
| of which segmentation | 21.5 | 0.7 (0.8) |
| Two-stage with no segmentation | 208.5 | 6.6 (8.0) |
| P50 at T-4, rest at T-1 | 197 | 6.3 (7.6) |
| Cap existing units at 25 | 150 | 4.8 (5.7) |
| Single T-4 auction meeting the standard | 19 | 0.6 (0.7) |
| Buy for MVZ low's data-centre path | 18 | 0.6 (0.7) |
| Pay-as-bid, as a lower bound only | 312 | 9.9 (12.0) |
| Home battery, household | | 4.6 (8.0) |
| Smart EV charging, household | | 0.3 (6.1) |

**Stepped design.** Only the MVZ-low-path and single-reliable-auction rows change a lot. Under stepped supply they are 6.0 and 6.0.

**Pay-as-bid.** The Kamerbrief of 19 June 2026 (Kamerstuk 29023 nr. 705) does not set the pricing rule. It names neither pay-as-clear, pay-as-bid nor CISAF. It does mention a "maximale prijs" for existing capacity. So pay-as-bid stays in the report only as a bound and leaves the executive-summary lever list.

**"Auction design removes more than any household device."** This holds under R3 (7.0 against 4.6). Under R2 combined the battery (8.0) is close to the two-stage saving (8.4). We will soften the sentence.

## 3. New load in 2030 (Conditional)

| | MVZ high | MVZ low |
|---|---|---|
| Growth beyond the median draw | 890 MW | 420 MW |
| New-site load needed (P50) | 1,090 MW | 630 MW |
| Times the 210 MW from visible routes | 5.2 | 3.0 |
| Contracted MW at 0.60 utilisation | 1,820 MW (12% of the queue) | 1,040 MW (7%) |
| Range at 0.80 to 0.44 utilisation | 9% to 17% of the queue | |

The old figure was 2,190 MW and 15%. It was computed on total growth.

## 4. Absolute CBS trigger (Robust)

The coordinated 0.4 GW returns when CBS-measured data-centre use passes these values.

| Year | Basis | ICT share | Data-centre growth since 2025 | CBS use | Share of draws above |
|---|---|---|---|---|---|
| 2030 | Growth | 0% | 8.0 TWh | **13.7 TWh** | 0% |
| 2030 | Growth | 25% | 5.1 TWh | **10.8 TWh** | 6.3% |
| 2030 | Level | none | | 16.5 TWh | 0% |
| Delivery year 2029-30 | Growth | 0% | 7.5 TWh | 13.1 TWh | 0% |
| Delivery year 2029-30 | Growth | 25% | 4.7 TWh | 10.4 TWh | 7.9% |
| Delivery year 2029-30 | Level | none | | 16.0 TWh | 0% |

- **Method.** CBS use = 5.664 TWh in 2025 + MVZ high growth × (1 − ICT share) − 0.4 GW × 8.76.
- **Test.** It is equal to X = 0 by construction, and a test asserts this.
- **Draws.** The P50 draw is 9.4 TWh in 2030 and the P90 is 10.6 TWh.
- **Band.** The dashboard band will be 10.8 to 13.7 TWh for 2030.

## Should-fix: lead time with a yearly connection cap (Conditional, cap is Working)

| Cap on MW connecting each year outside the 7 congested areas | Break-even lead time, MVZ low | Break-even lead time, MVZ high |
|---|---|---|
| None (old result) | 4.6 yr | 3.6 yr |
| 1,000 MW | 4.6 yr | 3.6 yr |
| 500 MW | 4.3 yr | 2.9 yr |
| 250 MW | 3.2 yr | not reachable |

We found no public figure for the cap, so it is a sweep.

## Review 2, item 1: R1 NL rerun

**Result.** The battery saves more than smart charging under R1 NL at every N (top 50, 100, 200 and 500 hours).

| R1 NL, top 100 hours | Saving per household |
|---|---|
| Home battery | 4.9 EUR |
| Smart EV charging | 3.9 EUR |

- **Bootstrap.** The battery wins in 100% of resamples.
- **Where the flip comes from.** It appears only under R2 NL single node, the model Section 6.2 calls unreliable.
- **Action.** The claim that "the ranking flips between national and regional scarcity" is dropped.

## Review 2, item 2: low-income archetype (Range)

The archetype is an all-electric rental household using 7,150 kWh a year: base use plus a 4,500 kWh heat pump. It has no PV, no battery, no EV and no smart control.

| Rule | Bill | Average household | Effect of others' flexibility (0.5 to 2 M households flexing) |
|---|---|---|---|
| R0 | 25.4 | 14.8 | +0.0 to +0.2 |
| R2 combined | 37.0 | 20.7 | +0.4 to +1.6 |
| R3 | 28.6 | 17.2 | −0.1 to −0.3 |

- **R3.** Under R3, flexibility lowers the small users' combined R2 share faster than it shifts the window weights, so the effect is slightly negative.
- **Honest size.** The archetype pays 1.7 to 1.8 times the average. Under no rule does more than 1.6 EUR of its bill come from others' flexibility.
- **Adoption numbers.** These are a Working assumption.

## Review 2, item 3: the insurance objection (Conditional)

| Sloped default | |
|---|---|
| Over-forecast cost | 194.7 |
| Volume part (extra MW bought) | 18.1 |
| Price part (paid to units that clear anyway) | 176.6 |
| Extra firm capacity above each draw's need | 0.78 GW on average |
| LOLE with that extra | 3.2 h instead of the 4.0 h standard |
| EENS avoided | 0.3 to 0.9 GWh |
| Value at VoLL (68,887 EUR/MWh) | EUR 23 to 64 M |

**Method.** LOLE is taken as exponential in added firm GW and fitted to TenneT's only-NL run (10.8 h at 0 GW, 4.0 h at 3.7 GW). EENS per hour of LOLE comes from MVZ 2028 and 2030 high.

**Reading.**

- The volume part is insurance, and at VoLL it is worth about its cost or more.
- The price part buys no MW and no reliability.
- The cabinet itself calls the mechanism a "verzekeringsmaatregel" (Kamerstuk 29023 nr. 705).

## Review 2, item 4: attrition

| Measure | Value |
|---|---|
| Queued MW below the realistic-chance cut | 49.3% (this is not total attrition) |
| Mean build chance | 0.32, so expected attrition is 68% |
| Initial queue built by 2035 (base) | 3.8% |
| Initial queue connected by 2030 (base) | 2.3% (P10 to P90: 1.6% to 3.0%) |
| Initial queue connected by 2030, with a 4.6-year lead time outside the congested areas | 11.8% |

## Item 6: sources

| Item | Finding | Action |
|---|---|---|
| 15 GW queue | Primary is NOS/Nieuwsuur, **15 October 2026** (not 16 October). The figures come from the grid operators. | Replace Gadget Review. |
| Greunsven | Solar Magazine (20 June 2026) gives "manager of TenneT's market analysis team". | Use that title. Our text said "head". |
| "Three times the Belgian volume" | The letter says Belgium contracts "bijna drie keer minder vermogen dan in Nederland nodig kan zijn" (Kamerstuk 29023 nr. 705, 19 June 2026). | Quote it as written. |
| Appendix B.3 | MVZ high 2028 = 15.9 and MVZ low 2028 = 8.5 match `Scenario - Demand - Overview yearly.csv` in MVZ2026-Datasets.zip exactly. The corrigendum replaces only LOLE and EENS results (table 3-1), not demand. | No change. 3.64 GW stands. |
| AEP Ohio | The AEP Ohio letter of 7 November 2025 (PUCO Case 24-508-EL-ATA) confirms 36 sites and 13,022.7 MW. The 5,642 MW signed is in AEP's February 2026 update on the PUCO docket, which refused automated access. | Marietta Times kept only for critics. The 5,642 MW is cited to the PUCO filing, or "as reported by" until you can open it. |
| TenneT (2025c), 38 GW | **Issue.** Netbeheer Nederland, Stand van de Uitvoering, September 2025 (stable URL) gives the TenneT demand queue as 212 requests, 38.0 GW, **on 1 September 2025, before** the November 2025 clean-up. The queue after the clean-up was 35.0 GW at end-2025. | Calibration change below. |
| Netbeheer (2026e) | No stable URL found (404). | Keep "as reported by Solar Magazine (2026b)". |

**Calibration change from the 38 GW issue.** Our calibration treats 38 GW as the queue left after the clean-up. A primary-sourced base would be 37 / (37 + 35) = 0.514 instead of 0.493. It lowers demand slightly, so it strengthens the findings. I propose 0.514 as the new base, with 0.493 and 0.562 kept as sweeps. I have not rerun this yet.

## Headline numbers that change (v2 to v3)

| Headline | v2 | v3 |
|---|---|---|
| T-4/T-1 saving | ~EUR 210 M (stepped) | EUR 219 M sloped (212 stepped). Segmentation 22 (9). Without segmentation 209 (201). |
| Two-stage lever per household | 6.7 EUR (stepped) | 7.0 EUR sloped, R3 |
| MVZ-low-path lever | 6.0 EUR (stepped) | 0.6 EUR sloped |
| Only-NL two-stage saving | ~EUR 495 M | EUR 32 M at the standard. 495 M only with shortfall in 31% of draws. |
| "1,090 MW beyond the median" | as stated | 1,090 MW new-site load. 890 MW beyond the median. MVZ low 630 / 420. |
| Contracted MW for MVZ high | 2,190 MW, 15% of queue | 1,820 MW, 12% (range 9% to 17%) |
| Threshold headline | X = 160 to 490 MW | CBS trigger 10.8 to 13.7 TWh in 2030 (Robust). X stays as the Conditional reading. |
| Lead-time break-even | 4.6 yr | 4.6 yr with no cap, 4.3 yr at 500 MW/yr, 3.2 yr at 250 MW/yr |
| Lever ranking flips with scarcity definition | claimed | dropped. It holds only on the single-node model. |
| Pay-as-bid in lever list | 9.9 EUR | removed from the summary. Kept as a bound. |
| Attrition | "49.3%" | 49.3% below cut. 68% expected attrition. 2.3% of the queue connected by 2030. |
| Unchanged | | 540 M bill, 194.7 M over-forecast, 91% price share, 17.2 EUR, 0.4 GW to 0, 3.64 to 2.79 GW, 9.4 TWh |

## Done and not done

**Done**

- The analysis for every Phase 1 item.
- Source checks.
- "Phantom" renamed to "over-forecast" in report.md, the app, README and code (0 hits left). headline.csv was regenerated.
- The new modules are wired into `src/pipeline.py`.
- 3 new tests. 50 pass.

**Not done, by design**

- The prose rewrite of report sections 5.1.2, 5.2.2, 5.4, 8.1, the recommendations, the executive summary and the abstract. Phase 5 rewrites them all against these numbers, so they are only rewritten once.
- The dashboard text, which Phase 4 changes.
- The `exit_target` recalibration, which is waiting for your decision.

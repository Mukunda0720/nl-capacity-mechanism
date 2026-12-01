# Study v3, Checkpoint 2: changes made before Phase 2, and D1 to D6

All numbers come from `results/`. Unless a line says otherwise:

- the design is pay-as-clear with sloped demand
- the case is coordinated
- the mothball rate is 30%
- euros are EUR M a year

Tests: 51 pass. The PDF builds with no broken references (94 pages).

## 0. The new base: 0.514

**Arithmetic.** It is shown in the assumption register (`src/screening_params.py`, `src/dc_demand.py`) and in report Section 2.5 and Table 3.2.

| Step | Value | Source |
|---|---|---|
| Queue before the clean-up, 1 Sep 2025 | 212 requests, 38.0 GW | Netbeheer NL, Stand van de uitvoering, Sep 2025, p.4 and p.11 |
| Removed, Nov 2025 | 143 requests, 37 GW | TenneT, as reported by Solar Magazine, 7 Nov 2025 |
| Left, end-2025 | 210 requests, 35.0 GW | Netbeheer NL, H1 2026, p.17 |
| Target | 37 / (37 + 35.0) = **0.514** | v2 used 37 / (37 + 38) = 0.493, now a sweep |

38.0 less 37 is not 35.0, so we use removed plus left, not the September count.

**What moved.** It moved little.

| Quantity | v2 | v3 |
|---|---|---|
| Fitted mean build chance (cut 0.25) | 0.32, Beta(0.64, 1.36) | 0.31, Beta(0.62, 1.38) |
| Expected attrition | 68% | 69% |
| Queued MW connected by 2030 | 2.3% | 2.2% (1.6% to 2.8%) |
| 2030 P50 | 9.40 TWh | 9.36 TWh |
| 2030 P10 to P90 | 7.4 to 10.6 TWh | 7.4 to 10.6 TWh |
| Delivery year P50 | 9.20 TWh | 9.16 TWh |
| Gap to MVZ high / low, 2030 | 890 / 420 MW | 890 / 420 MW |
| X P50, ICT 0 | 490 MW | 490 MW |
| X P50, ICT 25% | 160 MW | 160 MW |
| X P10 to P90 | 350 to 710 MW | 350 to 710 MW |
| Draws with X < 0 (ICT 25%) | 6.3% | 5.6% |
| Only-NL need, delivery year P50 | 2.79 GW | 2.79 GW |
| Over-forecast cost, stepped | 202 | 203 |
| Over-forecast cost, sloped | 195 | 195 |
| Over-forecast cost, only NL stepped | 377 | 384 |
| Household bill, R3 | 16.9 EUR | 16.9 EUR |
| Lead-time break-even, growth basis | 4.6 yr | 4.5 yr |
| Lead-time break-even, level basis | 3.9 yr | 3.9 yr |
| Two-stage saving, sloped | 219 | 219 |
| Segmentation part | 21 | 21 |

The lead-time break-even depends on how much can connect each year:

| Cap on yearly connections | Break-even, MVZ low | Break-even, MVZ high |
|---|---|---|
| None | 4.5 yr | 3.6 yr |
| 1,000 MW/yr | 4.5 yr | 3.5 yr |
| 500 MW/yr | 4.2 yr | 2.8 yr |
| 250 MW/yr | 3.1 yr | out of reach |

## 1. One lever: buy for the evidence, top up at T-1 (Exploratory)

Report Table 5.8 and the executive summary now list one lever.

| EUR M a year | Coordinated, stepped | Coordinated, sloped | Only NL, stepped | Only NL, sloped |
|---|---|---|---|---|
| Bias: C_H less one-auction perfect foresight | 203 | 195 | 385 | 242 |
| Segmentation: one-auction less split perfect foresight | 9 | 21 | 12 | 8 |
| Uncertainty, at equal reliability | 0 | 0 | 364 | 219 |
| **Saving at equal reliability** | **212** | **219** | **32** | **32** |

- **Coordinated.** The bias drives the saving. Not knowing the draw costs close to nothing while T-1 can top up from existing units. The split adds EUR 9 to 21 M.
- **Households.** The lever is worth 7.0 EUR per household (R3) and 8.4 EUR (R2 combined). Of that, the split is 0.7 / 0.8 EUR.
- **Only NL.** The v2 figure of EUR 495 M meets the standard in only 71% of draws. At equal reliability the saving is **EUR 32 M**.
- **The knife-edge.** The target sits against the end of the existing and closing fleet at 17.77 GW. Moving that step by 0.2 GW moves the share of draws that meet the standard sharply (`v3_only_nl_knife_edge.csv`).

## 2. Value of information, C1 (Exploratory)

Uncertainty cost at equal reliability (two-stage less split perfect foresight), by mothball rate:

| Mothball | Coord stepped | Coord sloped | Only NL stepped | Only NL sloped |
|---|---|---|---|---|
| 0% | 0 | 0 | 467 | 467 |
| 30% | 0 | 0 | 364 | 219 |
| 60% | 0 | 0 | 353 | 211 |

- **When information matters.** Information about the draw is worth little while T-1 can top up. It becomes large when T-1 cannot top up.
- **Without T-1** (single reliable auction less perfect foresight), it is worth:
  - coordinated: 13 (stepped) / 176 (sloped)
  - only NL: 352 / 210
- **Bias, reported separately.** The value of correcting the bias is 203 / 195 coordinated and 385 / 242 only NL. In only NL the value of information is about as large as the bias.

## 3. Insurance (Conditional)

- **Which model gave 4.0 to 3.2 h.** It was an exponential fitted to TenneT's own only-NL coupled run (10.8 h with nothing added, 4.0 h with 3.7 GW added). It was not the single node. The single node would give about 0.8 h, because it is about eight times too steep.
- **Volume part: fair insurance.** EUR 18 M buys 0.78 GW of margin. That is 23 kEUR/MW, against a marginal value of 220 to 276 kEUR/MW (LOLE × VoLL). Avoided EENS is 0.3 to 0.9 GWh, worth EUR 23 to 64 M.
- **Link to Section 7.5.** Net CONE / VoLL = 0.87 h.
- **Price part: buys nothing.** EUR 177 M pays EUR 10 in price for every EUR 1 of margin.

## 4. The other changes requested before Phase 2

- **Low-income archetype.** All-electric renter, 7,150 kWh. The rule changes its bill by 11.6 EUR (25.4 / 28.6 / 37.0). Others' flexibility adds at most 1.6 EUR.
- **R1 NL.** The flip claim is removed from 7.7 and from rec 6. The battery leads under every rule we can defend. Smart charging is worth 0.3 EUR under R3 against 6.1 EUR under R2 combined.
- **AEP Ohio.** The text cites:
  - AEP Ohio's press release of 13 February 2026: 5,642 MW signed by 12 February 2026.
  - The PUCO chair's testimony of 27 May 2026 to the Ohio House Select Committee on Data Centers.
  - The OMA counterpoint of February 2026: counting contracted MW at 85% rather than 60% added about 3.3 GW to AEP's PJM forecast.
- **Other source fixes:**
  - Gadget Review is replaced by NOS/Nieuwsuur, 15 October 2026.
  - Marietta Times is removed.
  - Greunsven is now "manager of TenneT's market analysis team".
  - The Kamerbrief is quoted exactly ("bijna drie keer minder vermogen...") and cited as Kamerstuk 29023 nr. 705.

## 5. Phase 2 results

### D1. Identity under coupling (Robust, confirmed)

**Proof.** Section 4.4 has a formal statement and proof for NTC and flow-based coupling. The network sees zones only through their net positions, so cases A and B have the same feasible set.

**Toy model** (3 zones, PTDF, 2,000 hours, about 1,200 of them short):

| Coupling | EENS, A = B | Largest difference | EENS if the capacity is not firm |
|---|---|---|---|
| Flow-based | 4,029.3 | below 1e-13 | 4,080.3 |
| NTC | 4,006.8 | below 1e-13 | 4,058.5 |

**New caveat.** Under load-proportional curtailment sharing, the Dutch share of a shared shortfall moves by about 3% for 0.5 GW. MVZ high has 160.2 TWh of Dutch demand in 2030, an average load of 18.3 GW.

### D2. Belgian back-test (Conditional)

- **What Belgium paid.** In the Y-4 2029-30 auction, existing bids subject to the intermediate price cap averaged 25.4 kEUR/MW.
- **What our rule gives.** At our default r = 0.5, our rule applied to the Belgian selected mix gives 17.7 (Elia mid costs).
- **Implied r.** Belgium implies r = 0.21 to 0.37. The Belgian Y-1 2026-27 auction, at 14.0, fits our default.
- **Effect on the over-forecast cost.** A lower r raises existing bids and shrinks the step. At r = 0.25 the coordinated over-forecast cost (stepped) falls from 203 to 38, and the price share from 90% to 20%.
- **Other checks.**
  - The highest Belgian bid, 74.3, lies between our net CONE (60.2) and our cap (90.3).
  - New build was 3.8% of selected MW.
- **Not done.** We cannot rebuild the Belgian volume: 3,000 MW of opt-out correction, set by ministerial decree.

### D3. Step rule and supply-curve Monte Carlo (Range)

- **Setup.** 300 supply curves, varying r_exist, r_ret, retiring availability, new-build rent and derating.
- **Coordinated, sloped.**
  - Over-forecast cost P10 to P90 is **44 to 511** (median 232).
  - The price part is more than half in 87% of markets.
  - In Belgian-like markets (r 0.25 to 0.4) the range is 34 to 408 (median 101), with price more than half in 64%.
- **Only NL.** The median is 54 and the price share is 0 in most markets. The 384 default sits on the knife-edge.
- **Step rule.** Price share = s / (s + f) reproduces every market with an error below 0.001.
- **Report.** Figure in Section 6 (`fig_6_step_rule.png`).

### D4. T-1 market power (Conditional)

- **Ownership.** OPSD 2020, CC BY, built from TenneT's list.

| Owner | Share of Dutch gas fleet |
|---|---|
| Vattenfall | 33% |
| RWE | 24% |
| Engie | 21% |
| Uniper | 10% |

- **Coordinated, pro-rata ownership.** No pivotal supplier in any draw. RSI P10 is 2.1 (sloped).
- **Coordinated, worst case** (one owner holds all T-1 supply and bids net CONE). The saving falls from 219 to 192.
- **Only NL.** Pivotal in 32% of draws, but the T-1 volume is close to zero, so the saving barely moves.
- **New finding: the cap.** A 25 kEUR cap lies below the closing-gas bid of 34.8. If closing units leave rather than accept the cap, MVZ high costs **EUR 922 M**, not 390 M. Rec 4 and Section 6 now require an exemption for closing units.

### D5. Demand back-test (Conditional)

- **Two years ahead.** Errors are −6.5, −6.0, +3.9, −8.0 and −3.7%.
- **Longer horizons.** The model falls 11% to 42% short, because it leaves out new sites.
- **Reading.** This supports reading the fan as a floor.

### D6. Anticipated objections

- **Where.** A new Discussion section answers the ten red-team objections, each pointing to its analysis.
- **Moved to limitations** because we cannot fully answer them:
  - Shapley attribution (Limitation 3)
  - cross-border participation (new Limitation 9)
  - the two data-centre bases (new Limitation 10)
  - net cost (future work)

## 6. Tier changes

| Result | v2 tier | v3 tier | Why |
|---|---|---|---|
| CBS trigger 10.8 to 13.7 TWh | (new) | Robust | rests only on TenneT's runs and the identity |
| Identity under coupling | Robust | Robust, now proved for NTC and flow-based | D1 |
| Threshold X 160 to 490 MW | Robust | Conditional | uses our demand model |
| 91% price share | stated generally | Range: more than half in 87% of markets, 64% if Belgian-like | D3, D2 |
| Only-NL over-forecast EUR 384 M | Exploratory | Exploratory, flagged knife-edge (median 54 across markets) | D3 |
| Two-stage saving | Exploratory | Exploratory, robust to market power (worst case 192) | D4 |
| Only-NL saving 495 | Exploratory | replaced by 32 at equal reliability | change 2 |
| Cap lever 4.8 EUR | Exploratory | Conditional on an exemption for closing units | D4 |
| Demand fan as floor | Conditional | Conditional, supported by back-test | D5 |
| Insurance value of the volume part | (new) | Conditional | TenneT-run response |

## 7. Open items and flags

- **Not opened by us.** The AEP press release of 13 February 2026 and the PUCO testimony PDF could not be opened by us (site refusals). We cite them as you directed. The reference list says so for AEP. The OMA report was opened and read.
- **Length.** The report is now about 35,000 words in the PDF, tables and references included. Phase 5 must cut it to 15,000 to 22,000.
- **Dashboard.** The dashboard still shows threshold X as the headline volume number. The CBS gauge comes in Phase 4.
- **Fig 5.9.** It still uses the v2 policy set. It will be regenerated in Phase 5.
- **Git.** Nothing is committed. A new raw file, `data/raw/opsd/` (CC BY, 1.3 MB), would need attribution if committed.

Next is Phase 3: C2 bring-your-own-firmness (CRU decision, Kamerstuk 29023 nr. 739), C3 reservation charge, C4 flip table. C1 is above.

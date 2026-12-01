# Study v3, Checkpoint 3: the Checkpoint 2 changes, and C1 to C4

All numbers come from `results/`. Unless a line says otherwise:

- the case is coordinated
- the design is pay-as-clear with sloped demand
- the mothball rate is 30%
- euros are EUR M a year
- every cost is given at both ends of the bid rule: the default rule (r = 0.5) first, then the Belgian-calibrated rule (r = 0.28)

Tests: 62 pass. New modules: `src/c2_firmness.py`, `src/c3_c4_v3.py`, `src/cisaf_v3.py`. Charts: `report/make_cp3_figures.py`, written to `report/figures/fig_cp3_*.png`.

## 0. What changed after Checkpoint 2

All eight changes are in the report, and the PDF builds with no broken references.

| Change | Where | Result |
|---|---|---|
| 1. Belgian bids | `src/checkpoint2_v3.py`, Ch. 5 and Validation | Every cost headline is now a range. Over-forecast cost 195 to 53 (reference, 100% at T-4, not CISAF-compliant). Price share 91% to 46%. Household over-forecast part 6.2 to 1.7 EUR. The step rule s/(s+f) is the main Chapter 5 cost result (Exploratory). Cost at MVZ high is 540 at both ends. |
| 2. Cap with an exemption | Validation, recommendation 4 | Once closing units are exempt, a cap of 25 or 30 saves 0. Paying exempt units their own bid saves 146 to 173 (4.3 to 5.5 EUR per household), but CISAF criterion 14 requires pay-as-clear. Recommendation 4 is now "Do not count on a cap". |
| 3. Demand back-test | Validation, abstract, executive summary | Five pairs at 4 to 5 years. Mean error -20.3%. Corrected 2030 median 11.7 TWh. 70% of draws above the 10.8 TWh trigger. The coordinated need is positive in 5.6% of draws (0% to 36.8%). The trigger is now the first finding. |
| 4. T-1 market power | `src/t1_ownership.py`, new appendix | Plant-level ownership for 24 plants, each with a source. Pivotal in 1.9% of draws (15.4% with confirmed plants only). The saving against the reference stays at 193 to 219. Superseded by the rerun on the compliant baseline (Checkpoint 4 memo). |
| 5. Insurance | Discussion | Method line added. The linear shape gives 2.4 to 2.6 h, against 3.2 to 3.3 h for the exponential shape. |
| 6. AEP Ohio | References | Cited to the press release of 13 February 2026, with the pubt.io mirror as the accessed copy. Also reported by AOL and New Project Media. |
| 7. Phase 3 scope | This memo | Both ends of the bid rule appear in C2 and C3. The flip table has the three new rows. |
| 8. Phase 5 scope | Not started | The cut to about 20,000 words and the brief come in Phase 5. |

## C1. What a T-1 top-up is worth, and why (Robust for the identity, Range for the euros)

![C1](../report/figures/fig_cp3_c1_value_of_information.png)

*Reference row: 100% at T-4, not CISAF-compliant. The compliant baseline is in the CISAF section below.* Buying for the evidence at T-4 and topping up at T-1 saves 219 to 85 against buying MVZ high at T-4. Most of that saving is the over-forecast cost (195 to 53). Running two auctions instead of one adds 21 to 27. Not knowing demand costs almost nothing once a T-1 auction exists. The remainder is 3 to 6, and its sign favours the two-stage design. Only NL saves 496 at both ends, of which 242 is over-forecast cost.

**So the value of the T-1 top-up is mostly not "value of information".** It is the value of not buying for a demand path the evidence does not show.

## CISAF. The band for the main auction (Range)

**Primary text.** European Commission, C/2025/3602, OJ C 4 July 2025, Annex I, criterion 10. It applies to market-wide mechanisms:

> "One main competitive bidding process for 75 %-90 % of the estimated target demand for the delivery window should take place 4-6 years ahead of the delivery window."

- **What it limits.** The band is both a minimum (75%) and a maximum (90%) on the share of the target that the main auction buys.
- **Adjustment auctions.** They may follow closer to delivery, "taking into account the lead time for developing demand response and storage".
- **Exception (footnote 6).** If cross-border capacity cannot take part in the main auctions, at least 10% of the estimated volume plus the maximum entry capacity must go to the adjustment auctions.
- **Criterion 9, footnote 5.** Member States are free to procure less than the maximum target demand.
- **Point 111.** A mechanism that meets all Annex I criteria is compatible with the internal market. Otherwise it gets a full assessment.

So the band binds for the fast-track route. Buying all of MVZ high at T-4 (100%) is not compliant. Nor is the only-NL two-stage optimum (94% to 96%).

**Compliant policies** (`src/cisaf_v3.py`, `results/v3_cisaf_policies.csv`). These are sloped-design results, EUR M a year, default / Belgian. Every row meets the standard in 100% of draws unless stated.

| Policy | Coordinated | Only NL |
|---|---|---|
| Reference: all of MVZ high at T-4 (not compliant) | 540 / 540 | 1,117 / 1,117 |
| **Baseline: 90% at T-4, top-up to MVZ high** | **359 / 498** | **672 / 672** |
| 90% at T-4, top-up to the evidence | 324 / 467 | 619 / 619 |
| Best share in the band, top-up to the evidence | 321 / 435 | 462 / 605 |
| 90% at T-4, top-up to the evidence, no new resources at T-1 | 324 / 467 | 656 / 656 (14% meet the standard) |

- **The band removes most of the over-forecast cost.** 90% of MVZ high is 13.78 GW. That lies below the median need of the draws, 14.46 GW, which is 94% of MVZ high. In the coordinated case the compliant baseline costs 181 / 42 less than the reference. This rests on competitive T-1 bids.
- **The open choice is what the T-1 top-up is sized to.** Sizing it to the evidence instead of MVZ high saves **34 / 31** at equal reliability in the coordinated case. Over the band the saving is 30 to 37. In the only-NL case it saves **53** at both ends. Per household (R3) that is 1.1 / 1.0 EUR in the coordinated case and 1.7 EUR in the only-NL case.
- **Only NL needs new resources at T-1.** Without them, a 90% main auction leaves too little existing capacity for T-1, and the standard is met in at most 14% of draws. We price new short-lead resources at net CONE (Working).
- **In the report.** The compliant baseline is now the baseline in Section 5.4 (new Table `tab:cisaf`), in the household numbers (11.4 to 15.8 EUR under R3, 21.4 EUR only NL) and in the lever table. The old baseline stays as a reference row.
  - **Cap under the new baseline.** A cap with the cost-based exception of criterion 9 saves 0. The hybrid saves 0.0 to 3.1 EUR per household.
  - **Lever ranking.** The battery (4.6 EUR) now saves more than the system lever (1.0 to 2.0 EUR) at both ends.

## C2. Data centres that cover their own scarcity load (Exploratory)

### Sources

- **CRU decision CRU/2025236 (12 December 2025).** New sites of 10 MVA or more need dispatchable onsite or nearby capacity matching their import capacity, on a derated basis. The asset must take part in the energy and capacity markets (p.52).
- **Motion Kamerstuk 29023 nr. 739** (Van Oosterhout and Kathmann). Submitted at the notaoverleg of 26 October 2026. It asks that new data centres add no peak-hour load. It was held (aangehouden) and has not been voted on (Tweede Kamer case 2026Z22981). It is not adopted policy.
- **Backup diesel.** Since 1 January 2024 the Besluit activiteiten leefomgeving (Bal) applies under the Omgevingswet. Bal article 4.54 (wetten.overheid.nl, BWBR0041330, version of 1 July 2026) exempts gas turbines, gas engines and diesel engines from the emission limits only if two conditions hold. They must be intended for emergencies under their environmental permit, and they must run less than 500 hours a year. The hours must be registered. So a genset that runs for adequacy would need emergency status under its permit, or it would have to meet the emission limits. The statement that an emergency genset may run only when the public grid is unavailable is as reported by TNO-2026-18185. TNO also gives about 4,000 MW of gensets above 1 MW, not split by data centres.

### Two products, kept apart

| | (a) Time-duration-linked transport right | (b) Adequacy-only interruptible contract |
|---|---|---|
| Status | **Exists.** Staatscourant 2024, 23594 (ACM, 16 July 2024), Netcode art. 7.1c, in force 1 April 2025 | **Proposal.** Does not exist in the Netherlands today. Designing it is the policy option. |
| What it is for | Congestion: curtailed when the next day's forecast shows no spare grid capacity, notified a day ahead | Adequacy: curtailed only in scarcity events |
| Curtailed hours | Up to 15% of hours, about 1,310 h a year | About 4.1 to 4.4 h a year (LOLE of a system holding that MW less firm capacity) |
| Does the identity apply? | No. Curtailment follows grid capacity, not scarcity. | Yes. The load leaves the adequacy need. |
| Break-even value of lost computing against an onsite gas unit (net CONE / hours) | **46 EUR/MWh** at the full 1,310 h | **13,800 to 14,700 EUR/MWh** |

V2 below is product (b).

### Results in EUR M a year

These are sloped-design results, default / Belgian. "All new sites" means every new site covers its own load (MVZ high new-site load 1,040 MW, draw mean 190 MW).

| | Coordinated | | Only NL | |
|---|---|---|---|---|
| | Consumer cost | System resource cost | Consumer cost | System resource cost |
| **V1 own firm capacity, all new sites** | | | | |
| against the compliant baseline | -41 / -48 | -29 / -36 | -49 / -49 | -38 / -38 |
| against the compliant policy sized to the evidence | -14 / -24 | -2 / -12 | -5 / -5 | +7 / +7 |
| **V2 interruptible contract (proposal), all new sites** | | | | |
| against the compliant baseline | -41 / -48 | -29 / -35 | -49 / -49 | -37 / -37 |
| against the compliant policy sized to the evidence | -14 / -24 | -1 / -12 | -5 / -5 | +8 / +8 |
| **V3 existing backup, 500 MW derated** | | | | |
| against the compliant baseline | -19 / -26 | -19 / -26 | -27 / -27 | -27 / -27 |
| against the compliant policy sized to the evidence | -18 / -26 | -18 / -26 | -22 / -22 | -22 / -22 |

- **Two bases.** A negative number is a fall in cost. *Consumer cost* is the auction cost recovered through tariffs. *System resource cost* is consumer cost plus the cost borne by data centres: 12 for V1 (net CONE on their actual new load) and 12 for V2 (lost computing at 15,000 EUR/MWh).
- **Why the system gains little in the coordinated case.** The Dutch need there is zero up to the CBS trigger. So the 12 that data centres spend on their own firm capacity buys MW the system does not need. Whatever saving remains comes from TenneT no longer buying for forecast new-site load, which sizing the top-up to the evidence achieves anyway. The Irish rule suits a system that is short on its own capacity. In the only-NL case, against the evidence-sized policy, V1 and V2 raise system cost by 7 to 8.
- **Transfers, kept apart from system savings.** Against the reference of buying all of MVZ high at T-4, a rule that every new site covers its own load lowers consumer cost by 205 / 61. Data centres pay 12. That 12 is the transfer from consumers to data centres. The system cost falls by 194 / 49, because TenneT stops buying for 1,040 MW of forecast load that the draws do not show. This is the over-forecast cost being removed, not a transfer. The compliant baseline already removes most of it.
- **Design caveat.** The CRU rule pays the onsite asset through the capacity market. If the Dutch rule did the same, consumers would keep paying for that MW, and the consumer saving would shrink towards the transfer.

![C2](../report/figures/fig_cp3_c2_firmness.png)

## C3. A forecast-risk charge on queue holders (Exploratory)

**Finding first.** A queue charge cleans the queue but barely moves the over-forecast cost. At an Ohio-level exit (57% of queued MW) the over-forecast cost of buying all of MVZ high at T-4 falls by only 20 to 21, at both ends of the bid rule (195 to 175, 53 to 32). The auction is sized on MVZ, not on the queue. A 590 MW drop in the forecast does not cross the closing-gas step that sets most of the cost. The lever is the target that sizes the auction, and under CISAF the size of the T-1 top-up.

### Evidence (Sourced)

- **Spain, Royal Decree-law 7/2026 (BOE-A-2026-6544, art. 11).** Holders of demand access permits at 1 kV or more pay a monthly charge from the permit until they sign an access contract. The rate is the P1 power toll times a factor k (0.4 to 1.5 at first, rising every six months). It is an advance on tolls, later offset against them. Old bank guarantees are returned once cumulative payments pass 40 EUR/kW.
- **Red Eléctrica (1 July 2026).** 16 facilities gave up 1,040 MW of transmission access before the charge applied.
- **AEP Ohio (13 February 2026).** 5,642 MW signed under the take-or-pay tariff, against 13,023 MW of load studies, so 57% left.
- **Ohio Manufacturers' Association.** AEP's forecast to PJM rose by about 3.3 GW, because contracted MW now count at 85% instead of 60%.

### Assumptions (Working)

- A share e of the queued new-site MW behind MVZ high leaves.
- Those that leave would not have built, so the draws and their spread do not change.
- The counterpoint: the forecast rises by 85/60.

![C3](../report/figures/fig_cp3_c3_reservation.png)

| | Over-forecast cost (reference) | Household over-forecast part (R3) | Consumer saving if TenneT buys MVZ high |
|---|---|---|---|
| No exit | 195 / 53 | 6.2 / 1.7 EUR | 0 |
| A quarter leaves | 186 / 44 | 5.9 / 1.4 EUR | 9 (0.3 EUR) |
| AEP share leaves (57%) | 175 / 32 | 5.6 / 1.0 EUR | 21 (0.7 EUR) |
| Counterpoint: forecast rises | 210 / 68 | 6.7 / 2.2 EUR | -15 (-0.5 EUR) |

- **What a full charge would cost.** A charge that recovered the whole over-forecast cost would be 93 / 25 kEUR per MW-yr on the 2,100 MW contracted but not in service in Noord-Holland (TenneT, 2025b). At the default end that is more than net CONE (60).
- **The cost of not knowing demand is unchanged** (-3 / -6).
- **Under the compliant baseline** the over-forecast cost is already down to the 31 to 34 that sizing the top-up to the evidence removes. A queue charge would at most clean part of that.

## C4. What you would have to believe

![C4](../report/figures/fig_cp3_c4_flip_demand.png)

Each row comes from a scan of one input, with the others at their base. The chart scales every demand draw by the same factor. The back-test correction is a factor of 1.25.

| Headline | Current value | Flip value | Plausible on public evidence? |
|---|---|---|---|
| MVZ high is out of reach in 2030 | 0% of draws reach 20.0 TWh | 11% of draws at a median of 17.8 TWh (x1.9), 50% at x2.15 | No. The back-test correction is x1.25 (median 11.7 TWh). |
| No coordinated need | 0% of draws | Need in 15% of draws at a median of 12.2 TWh (x1.3), in 42% at 13.1 TWh (x1.4) | Partly. The back-test case gives 5.6% (0% to 36.8%). |
| **New:** back-test-corrected demand brings the coordinated need back | 5.6% of draws (0% to 36.8%) | More than half of draws needs x1.45, beyond the largest back-test error (x1.38) | Not on the back-test alone. With the 25% ICT reading, 70% of corrected draws pass the 10.8 TWh trigger. |
| Reference only (100% at T-4, not CISAF-compliant): the two-stage saving | 219 / 85 | Never flips in the scans. Lowest 38 at r = 0.20. 176 at x2.2 demand. 204 if every uncontracted unit closes. | No. |
| Battery beats smart charging under R3 | 3.0 to 4.2 against 0.2 to 0.3 EUR (compliant baseline) | Only under the single-node rule R2 NL (0.5 against 2.8 EUR) | No. That rule fails the timing checks. |
| Bringing your own firmness costs consumers no more than the auction | Consumer cost falls by 14 / 24 against the evidence-sized compliant policy | Consumers pay for the MW again if the onsite asset is paid by the capacity market, as in Ireland | Yes. This is a design choice. System resource cost changes by -2 / -12 in the coordinated case and +7 in the only-NL case. |
| **New:** the over-forecast cost is mostly price | Price share 91% (r = 0.5) | Price share below half for r below about 0.29 (r = 0.25 gives 9%, r = 0.30 gives 58%) | Yes. The Belgian calibration gives 46%, and Belgian pay-as-bid bids are an upper bound. |
| **New:** a cap lowers the cost at MVZ high | Cap 25 / 30 saves 150 / 73 | 0 once closing units are exempt | Yes. CISAF criterion 9 requires an exception route. |
| **New (CISAF):** sizing the T-1 top-up to the evidence saves money | 34 / 31 coordinated, 53 only NL | Only NL: 0 if new short-lead resources cannot bid at T-1 (standard met in at most 14% of draws) | Plausible risk. CISAF expects adjustment auctions to admit demand response and storage, but the Dutch rules are not yet public. |

## Open items for you

1. **Belgian IPC level.** The Ministerial Decree of 28 March 2025 is behind a Cloudflare challenge on elia.be, which we did not bypass. If you can download it or the IPC calibration report, I will check the 0.28 calibration against it.
2. **Engie plants.** They are kept in the range. With Engie's uncertain units assigned to Engie an owner is pivotal at T-1 in 1.9% of coordinated draws. With them removed, 5.8%. With confirmed plants only, 15.4%. The saving against the reference is 219, 218 and 215 in those three cases. See the Checkpoint 4 memo for the compliant baseline. The uncertain plants are named under Table `tab:plants` in the appendix.
3. **Value of lost computing.** There is no public figure, so V2 shows break-even values and a sweep from 5,000 EUR/MWh up to VoLL.
4. **The T-1 market in the only-NL case.** The compliant result there depends on new short-lead resources at T-1, priced at net CONE (Working).

## Next

Approved with changes on 1 December 2026, and committed to the local branch `v3`, not pushed. The changes are in the CISAF, C2 and C3 sections above and in the report (Section 5.4, households, levers, market power, appendix). Phase 4 follows: the dashboard v3, with the compliant baseline on the policy page, both bid-rule ends on every euro figure, and transfers shown apart from system savings.

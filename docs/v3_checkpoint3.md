# Study v3, Checkpoint 3: the Checkpoint 2 changes, and C1 to C4

All numbers come from `results/`. Unless a line says otherwise:

- the case is coordinated
- the design is pay-as-clear with sloped demand
- the mothball rate is 30%
- euros are EUR M a year
- every cost is given at both ends of the bid rule: the default rule (r = 0.5) first, then the Belgian-calibrated rule (r = 0.28)

Tests: 62 pass. New modules: `src/c2_firmness.py`, `src/c3_c4_v3.py`. Charts: `report/make_cp3_figures.py`, written to `report/figures/fig_cp3_*.png`.

## 0. What changed after Checkpoint 2

All eight changes are in the report, and the PDF builds with no broken references.

| Change | Where | Result |
|---|---|---|
| 1. Belgian bids | `src/checkpoint2_v3.py`, Ch. 5 and Validation | Every cost headline is now a range. Over-forecast cost 195 to 53. Price share 91% to 46%. Household over-forecast part 6.2 to 1.7 EUR. The step rule s/(s+f) is the main Chapter 5 cost result (Exploratory). Cost at MVZ high is 540 at both ends. |
| 2. Cap with an exemption | Validation, recommendation 4 | Once closing units are exempt, a cap of 25 or 30 saves 0. Paying exempt units their own bid saves 146 to 173 (4.3 to 5.5 EUR per household), but CISAF criterion 14 requires pay-as-clear. Recommendation 4 is now "Do not count on a cap". |
| 3. Demand back-test | Validation, abstract, executive summary | Five pairs at 4 to 5 years. Mean error -20.3%. Corrected 2030 median 11.7 TWh. 70% of draws above the 10.8 TWh trigger. The coordinated need is positive in 5.6% of draws (0% to 36.8%). The trigger is now the first finding. |
| 4. T-1 market power | `src/t1_ownership.py`, new appendix | Plant-level ownership for 24 plants, each with a source. Pivotal in 1.9% of draws (15.4% with confirmed plants only). The saving stays at 193 to 219. |
| 5. Insurance | Discussion | Method line added. The linear shape gives 2.4 to 2.6 h, against 3.2 to 3.3 h for the exponential shape. |
| 6. AEP Ohio | References | Cited to the press release of 13 February 2026, with the pubt.io mirror as the accessed copy. Also reported by AOL and New Project Media. |
| 7. Phase 3 scope | This memo | Both ends of the bid rule appear in C2 and C3. The flip table has the three new rows. |
| 8. Phase 5 scope | Not started | The cut to about 20,000 words and the brief come in Phase 5. |

## C1. What a T-1 top-up is worth, and why (Robust for the identity, Range for the euros)

![C1](../report/figures/fig_cp3_c1_value_of_information.png)

Buying for the evidence at T-4 and topping up at T-1 saves **219 to 85** against buying MVZ high at T-4. Most of that saving is the over-forecast cost (195 to 53). Running two auctions instead of one adds 21 to 27. Not knowing demand costs almost nothing once a T-1 auction exists. The remainder is 3 to 6, and its sign favours the two-stage design. Only NL saves 496 at both ends, of which 242 is over-forecast cost.

**So the value of the T-1 top-up is mostly not "value of information".** It is the value of not buying for a demand path the evidence does not show.

## C2. Data centres that cover their own scarcity load (Exploratory)

### Sources checked

- **CRU decision CRU/2025236 (12 December 2025).** New sites of 10 MVA or more need dispatchable onsite or nearby generation or storage matching their import capacity, on a derated basis. The asset must take part in the energy and capacity markets (p.52).
- **Kamerstuk 29023 nr. 739.** A motion by Van Oosterhout and Kathmann. It asks that new data centres add no peak-hour load. Its status is "aangehouden" (held, not voted).
- **ACM codebesluit alternatieve transportrechten (Staatscourant 2024, 23594, 16 July 2024).** It defines a time-duration-linked transport right on TenneT's grid. The right guarantees transport in at least 85% of the hours of a year (Netcode art. 7.1c), with curtailment notified a day ahead. It covers offtake as well as feed-in, carries a reduced tariff for offtake, and has applied since 1 April 2025.
- **TNO-2026-18185.** About 4,000 MW of diesel gensets above 1 MW, not split by data centres. Under the Bal an emergency genset may run only when the public grid is unavailable. We have not yet verified the Bal article numbers on wetten.overheid.nl (still open).

### Method

We apply the identity. A MW of load that brings its own firm MW, or that TenneT may curtail at scarcity, leaves the target volume.

- **V1 and V2** take the new-site load out of TenneT's target. At MVZ high that is 1,040 MW in the delivery year. In each draw it is the draw's own new-site load (mean 190 MW).
- **V3** takes a fixed derated MW out of both the target and each draw's need.

| Variant | Who pays | Cost to data centres (Working) |
|---|---|---|
| V1 Bring your own firmness | The data centre | Net CONE (60 kEUR/MW-yr derated) per MW of its actual load |
| V2 Non-firm connection | The data centre | Lost compute = MW x hours curtailed x value of lost compute |
| V3 Existing backup counts | Nobody new | 0. The legal default is 0 MW, so 250 and 500 MW are a sweep. |

For V2, the hours curtailed are the LOLE of a system holding that much less firm capacity. We read them from the exponential shape through TenneT's two only-NL points (4.1 to 4.2 h), with the linear shape as a check (4.2 to 4.4 h). Both are far below the 1,314 h the 85% right allows.

![C2](../report/figures/fig_cp3_c2_firmness.png)

### Results: all new sites covered (V1 and V2), and 500 MW of existing backup (V3)

| | V1 own firmness | V2 non-firm | V3 backup 500 MW |
|---|---|---|---|
| Need at MVZ high, coordinated | 400 to 0 MW | 400 to 0 MW | 400 to 0 MW |
| Mean need, only NL | 2,770 to 2,570 MW | 2,770 to 2,570 MW | 2,770 to 2,270 MW |
| Draws above the 10.8 TWh CBS trigger | 6% to 0% | 6% to 0% | 6% to 0% |
| Trigger in total data-centre use | 12.6 TWh | 12.6 TWh | 15.2 TWh |
| Cost if TenneT still buys MVZ high | 540 to 334 / 479 | as V1 | 540 to 522 / 522 |
| Consumer saving, buying for the evidence | 10 / 7 | 10 / 7 | 21 / 26 |
| Per household (R3) | 0.3 / 0.2 EUR | 0.3 / 0.2 EUR | 0.7 / 0.8 EUR |
| Cost to data centres | 12 | 12 (at 15,000 EUR/MWh) | 0 |
| System net (consumer saving less data-centre cost) | -1 / -4 | -2 / -5 | +21 / +26 |
| Only NL: system net | +2 | +1 | +24 |
| Draws meeting the standard, only NL | 71% to 100% | 71% to 100% | 71% to 100% |

### The headline question

Is it cheaper for the system to buy firm capacity for data-centre load, or to make that load flexible?

- **Against the auction.** In the coordinated case, existing units clear the auction below net CONE. Buying for data-centre load through the auction is then 1 to 5 cheaper for the system than making new sites build their own. Only where new build is needed (only NL) do V1 and V2 come out 1 to 2 ahead. The amounts are small either way, because new sites in the model add only 190 MW by the delivery year.
- **Firm against flexible.** A non-firm connection beats an onsite gas unit if the data centre values lost compute below **14,000 to 14,700 EUR/MWh**. That is net CONE divided by about 4 h. We have no public evidence on that value. Household VoLL (68,890 EUR/MWh) is not the right measure for a data centre that can move work between sites.
- **What the rule really buys.** If TenneT keeps buying MVZ high, a rule that covers all new sites removes **205 to 61** of cost. That is the over-forecast cost moving from consumers to the party that holds the forecast. Under buying for the evidence that cost is already gone, so the rule adds little.
- **Design caveat.** The CRU rule makes the onsite asset take part in the capacity market. If the Dutch rule did the same, the asset would be paid the clearing price and consumers would keep paying for that MW. The saving to consumers then falls towards 0.
- **Existing backup.** Counting existing backup is the cheapest MW (21 to 26 saved, no new cost). Under the Bal emergency-use rule, however, it is 0 MW today.

## C3. A forecast-risk charge on queue holders (Exploratory)

### Evidence (Sourced)

- **Spain, Royal Decree-law 7/2026 (BOE-A-2026-6544, art. 11).** Holders of demand access permits at 1 kV or more pay a monthly charge from the permit until they sign an access contract. The rate is the P1 power toll times a factor k (0.4 to 1.5 at first, rising every six months). It is an advance on tolls and is later offset against them. Old bank guarantees are returned once cumulative payments pass 40 EUR/kW.
- **Red Eléctrica (1 July 2026).** 16 facilities gave up 1,040 MW of transmission access before the charge applied.
- **AEP Ohio (13 February 2026).** 5,642 MW signed under the take-or-pay tariff, against 13,023 MW of load studies before it, so 57% left.
- **Ohio Manufacturers' Association (counterpoint).** AEP's forecast to PJM rose by about 3.3 GW, because contracted MW now count at 85% instead of 60%.

### Assumptions (Working)

- A Dutch charge makes a share e of the queued new-site MW behind MVZ high leave.
- Those who leave would not have built, which is what the AEP holdout test of our build-chance model shows. So the demand draws and their spread do not change. Only the forecast falls.
- The counterpoint lets the forecast rise by 85/60 on the new-site part.

![C3](../report/figures/fig_cp3_c3_reservation.png)

### Results

| | Over-forecast cost | Household over-forecast part (R3) | Consumer saving if TenneT buys MVZ high |
|---|---|---|---|
| No exit | 195 / 53 | 6.2 / 1.7 EUR | 0 |
| A quarter leaves | 186 / 44 | 5.9 / 1.4 EUR | 9 (0.3 EUR) |
| AEP share leaves (57%) | 175 / 32 | 5.6 / 1.0 EUR | 21 (0.7 EUR) |
| Counterpoint: forecast rises | 210 / 68 | 6.7 / 2.2 EUR | -15 (-0.5 EUR) |

- **What a full charge would cost.** A charge that recovered the whole over-forecast cost would be **93 / 25 kEUR per MW-yr** on the 2,100 MW contracted but not in service in Noord-Holland (TenneT, 2025b). On the 1,690 MW of new-site contracted capacity behind MVZ high it would be 116 / 31. At the default end, that is more than net CONE (60). At the Belgian end it is about 25 to 31 kEUR per MW-yr, close to the 40 EUR/kW at which Spain returns guarantees.
- **The cost of not knowing demand does not change** (-3 / -6). The charge cleans the forecast, not the demand spread.
- **Reading.** Even if the AEP share of the queue left, the over-forecast cost would fall by only 20 at both ends. The forecast drop (590 MW) does not cross the closing-gas step that sets most of the over-forecast cost. A reservation charge is a queue tool. It cannot stand in for setting the volume from the evidence. And if contracted MW then enter the forecast at a higher factor, as in Ohio, it can make the over-forecast worse.

## C4. What you would have to believe

![C4](../report/figures/fig_cp3_c4_flip_demand.png)

Each row comes from a scan of one input, with the others at their base. The chart scales every demand draw by the same factor. The back-test correction is a factor of 1.25.

| Headline | Current value | Flip value | Plausible on public evidence? |
|---|---|---|---|
| MVZ high is out of reach in 2030 | 0% of draws reach 20.0 TWh | 11% of draws at a median of 17.8 TWh (x1.9), 50% at x2.15 | No. The back-test correction is x1.25 (median 11.7 TWh). |
| No coordinated need | 0% of draws | Need in 15% of draws at a median of 12.2 TWh (x1.3), in 42% at 13.1 TWh (x1.4) | Partly. The back-test case gives 5.6% (0% to 36.8%). |
| **New:** back-test-corrected demand brings the coordinated need back | 5.6% of draws (0% to 36.8%) | More than half of draws needs x1.45, beyond the largest back-test error (x1.38) | Not on the back-test alone. With the 25% ICT reading, 70% of corrected draws pass the 10.8 TWh trigger. |
| The two-stage saving | 219 / 85 | Never flips in the scans. Lowest 38 at r = 0.20. 176 at x2.2 demand. 204 if every uncontracted unit closes. | No. |
| Battery beats smart charging under R3 | 4.6 against 0.3 EUR | Only under the single-node rule R2 NL (0.5 against 2.8 EUR) | No. That rule fails the timing checks. |
| Bringing your own firmness costs consumers no more than the auction | Consumers save 7 to 10 | Consumers pay for the MW again if the onsite asset is paid by the capacity market, as in Ireland | Yes. This is a design choice. For the system the auction is already 1 to 5 cheaper in the coordinated case. |
| **New:** the over-forecast cost is mostly price | Price share 91% (r = 0.5) | Price share below half for r below about 0.29 (r = 0.25 gives 9%, r = 0.30 gives 58%) | Yes. The Belgian calibration gives 46%, and Belgian pay-as-bid bids are an upper bound. |
| **New:** a cap lowers the cost at MVZ high | Cap 25 / 30 saves 150 / 73 | 0 once closing units are exempt | Yes. CISAF criterion 9 requires an exception route. |

## Open items for you

1. **Belgian IPC level.** The Ministerial Decree of 28 March 2025 is behind a Cloudflare challenge on elia.be, which we did not bypass. If you can download it or the IPC calibration report, I will check the 0.28 calibration against it.
2. **Engie plants.** Maxima and the Eemscentrale units are still marked uncertain in the ownership list.
3. **Bal articles.** The 500-hour and emergency-use rules come from secondary sources so far. I will verify the article numbers on wetten.overheid.nl before Phase 5.
4. **Value of lost compute.** There is no public figure, so V2 shows the break-even (14,000 to 14,700 EUR/MWh) and a sweep from 5,000 EUR/MWh up to VoLL.

## Next

Phase 4 is the dashboard v3. It shows both bid-rule ends on every cost, the CBS trigger gauge, and C2 and C3 as presets. I stop here for your go-ahead.

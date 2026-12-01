# Phase 4b checkpoint: connections, pricing design, combined scarcity

Date: 1 December 2026. Delivery year 2029-30. Tests: 31 pass. Euros are per year, excluding VAT unless stated.
Main allocation rule is now R2 on combined-region scarcity. The data-centre growth basis still attributes all
MVZ "Datacenters & ICT" growth to data centres, except in the ICT sweep (item 4).

## 1. The coordinated headline as a threshold

Zero new connections outside the seven areas is a floor, so it is now a sweep. X is computed per draw: the extra new
data-centre load (average MW, beyond the existing contracted pool and the time-bound headroom sites) that the draw can
take before the Netherlands' own share in the coordinated run comes back.

**In TenneT's coordinated run, the Netherlands' own 400 MW disappears as long as new data-centre load running by 2030
stays below about 490 MW (P10 350 MW, P50 486 MW, P90 710 MW).**

| X, MW average | P10 | P50 | P90 |
|---|---|---|---|
| Calendar 2030 (the MVZ run) | 349 | 486 | 710 |
| Delivery year 2029-30 | 323 | 450 | 665 |
| 2030, if 25% of MVZ DC & ICT growth is not data centres | 21 | 158 | 381 |

Check: MVZ high needs about 1,095 MW of new load running by 2030. The base model connects 210 MW through time-bound
sites. 1,095 − 400 − 210 ≈ 490. The two results agree.

Connection sweep (DY2029-30, pay-as-clear, R2 combined, households' euros when TenneT buys for MVZ high and at the
P50 draw's own need):

| Extra new DC load | Coordinated: draws with zero NL need | Only NL: need P50 | Only NL: EUR at MVZ high / own need | Coordinated: EUR at MVZ high / own need |
|---|---|---|---|---|
| 0 MW | 100% | 2.79 GW | 42.9 / 23.6 | 20.4 / 12.7 |
| 250 MW | 99% | 3.04 GW | 42.4 / 41.0 | 20.2 / 12.9 |
| 500 MW | 37% | 3.29 GW | 41.9 / 41.1 | 20.0 / 19.5 |
| 750 MW | 1% | 3.54 GW | 41.4 / 41.1 | 19.7 / 19.6 |
| 1,000 MW | 0% | 3.79 GW | 40.9 / 41.2 | 19.5 / 19.7 |

The own-need cost jumps in one step, not smoothly. Only NL tips to new build between 0 and 250 MW. The coordinated
case tips from existing to closing gas between 250 and 500 MW. So the phantom cost is large only while connections
stay low. Above about 500 MW it is almost gone.

## 2. Pricing rule and demand curve

**Belgium pays each unit its own bid.** The Elia Y-4 2029-30 auction report says: "each retained CMU will receive its
own Bid Price". That explains an average of 27.3 kEUR against a highest accepted bid of 74.3. Guidehouse/Frontier
(Jan 2026) note that Belgium has asked the European Commission to move to pay-as-cleared. They also note that the
fast-track state-aid route (CISAF) requires pay-as-cleared. **The Dutch pricing rule is not yet decided.**

Inputs for the designs:
- **Sloped demand, Belgian style:** global cap at point A, net-CONE at the target volume (point B, as in the Elia
  explanatory note), zero at point C. Cap = net-CONE × 1.5 (Guidehouse gives 1.25 to 1.5). A and C sit 0.5 GW either
  side of the target (working).
- **Cap for existing units:** swept at 25 and 30 kEUR. I could not confirm Belgium's 2029-30 intermediate price cap.
  Elia's site refuses automated reading. Selected bids subject to it averaged 25.4 kEUR, so the cap is at least that.

Over-forecast cost (buy for MVZ high minus each draw's own need, mean over draws), zero extra connections:

| Design | Only NL: cost at MVZ high | Only NL: over-forecast | Price-effect share | Coordinated: cost at MVZ high | Coordinated: over-forecast | Price-effect share |
|---|---|---|---|---|---|---|
| Pay-as-clear, stepped supply | 1,117 M | 377 M | 91% | 532 M | 202 M | 90% |
| ... existing capped at 25 | 1,117 M | 501 M | 94% | 383 M | 53 M | 62% |
| ... existing capped at 30 | 1,117 M | 438 M | 93% | 459 M | 129 M | 85% |
| Pay-as-bid | 360 M | 50 M | 69% | 227 M | 25 M | 51% |
| ... existing capped at 25 | 332 M | 49 M | 71% | 224 M | 21 M | 41% |
| Pay-as-clear, sloped demand | 1,117 M | 238 M | 84% | 540 M | 195 M | 91% |
| ... existing capped at 25 | 1,117 M | 262 M | 86% | 390 M | 48 M | 58% |

What this shows:
- **The price effect dominates under every design.** It is 41% to 94% of the over-forecast cost. It is largest under
  pay-as-clear, because one step in the price is paid on every MW.
- **Pay-as-bid cuts total cost by two thirds here, but this is a lower bound.** It assumes units bid their true costs.
  Under pay-as-bid, bidders raise bids towards the price they expect to clear. Belgium's average of 27.3 kEUR is well
  above my truthful pay-as-bid average of 15 to 19 kEUR.
- **A cap on existing units shrinks the coordinated over-forecast cost by up to three quarters.** It does nothing for
  only NL, where the MVZ-high volume needs new build anyway. There the cap even widens the gap, because it lowers the
  own-need cost.
- **A sloped demand curve softens the cliff a little for only NL** (238 M instead of 377 M). Near the cliff, the
  curve buys a little less and the price follows the demand curve.

At 500 MW of extra connections the over-forecast cost falls to 0 to 77 M under every design.

## 3. R2 on combined-region scarcity

R2 now uses a LOLP-style weight on the combined NL + BE + DE + GB + DK residual load. The weight is the probability
that residual load plus a random outage shock exceeds a level K. The shock spread is 1.7 GW, from 128 GW of thermal
plant in the five countries (ERAA 2025, 400 MW units, 6% outage rate). K is set so the expected scarce hours per year
equal the MVZ 2030 high LOLE of 10.8 h. The NL single-node R2 is kept as a sensitivity.

| | Combined R2 | NL single-node R2 |
|---|---|---|
| Weight in 17-22 h | 69% | 41% |
| Weight in 7-10 h | 13% | 16% |
| Hours a year with weight above 1% | 16 | 37 |
| Overlap of the two weights | 14% | |

Group shares (P50 draw):

| | Households | Other small users | Industry | Data centres |
|---|---|---|---|---|
| Energy share | 23.3% | 34.5% | 34.3% | 7.9% |
| **R2 combined** | **32.5%** | 31.5% | 29.2% | 6.7% |
| R2 combined, outage spread × 3 | 32.3% | 31.7% | 29.3% | 6.8% |
| R2 NL single node | 28.4% | 35.5% | 29.3% | 6.8% |
| R3 windows, large users on R2 combined | 26.9% | 37.1% | 29.2% | 6.7% |

Archetypes and levers, only-NL case, TenneT buys for MVZ high (coordinated is 48% of these):

| | R2 combined | R2 NL single node |
|---|---|---|
| Base (2,650 kWh) | 27.4 | 23.8 |
| + EV unmanaged / smart | 53.7 / 41.1 | 45.0 / 39.2 |
| + heat pump / flexible | 60.2 / 55.0 | 54.3 / 52.2 |
| + PV / PV and home battery | 26.2 / 9.6 | 21.1 / 20.0 |
| **Saving: smart EV** | **12.5** | 5.7 |
| **Saving: flexible heat pump** | **5.2** | 2.1 |
| **Saving: home battery** | **16.6** | 1.0 |

**The ranking flips.** On the NL single node, smart EV charging saves more than a battery. On combined scarcity, the
battery saves more (16.6 against 12.5). It holds with a three times wider outage spread (16.2 against 12.2). The
combined weight sits on a few short winter evening peaks, which a 5 kWh battery covers. The NL single node has
longer events, and the battery runs empty. The combined weight does not model storage running empty across Europe in
a long cold, still spell, so it may flatter the battery.

## 4. Smaller items

- **New policy: MVZ high system with the MVZ low data-centre path.** By the identity this is 0.515 GW less for
  DY2029-30 (0.47 GW for calendar 2030). Cost: 1,086 M (only NL, against 1,117 M) and **343 M (coordinated, against
  532 M)**. In the coordinated case this one change captures almost all the saving the two-stage optimum finds
  (321 M). **The volume TenneT will actually use is not public.**
- **Warning on the cost-minimising rule.** With 500 MW of extra connections, the only-NL "optimum" deliberately stays
  0.41 GW short. The next MW would tip all 18 GW to net-CONE, which costs more than the shortfall valued at
  4 h × VoLL. A buyer bound by the standard would not do this. It shows how strong the pay-as-clear cliff is.
- **ICT share sweep.** If 25% of MVZ "Datacenters & ICT" growth is not data centres, the DY gap P50 falls from
  0.85 to 0.54 GW. The over-forecast cost falls to 60 M (only NL, 46% price effect) and 178 M (coordinated,
  93% price effect). X P50 falls to 158 MW, and in 6% of draws the coordinated 400 MW is partly back even with no
  extra connections.
- **Caveat on the standard.** With these inputs the cost-based reliability standard (CONE ÷ VoLL) comes out near
  1 hour, not 4. If the 2027 standard tightens, the volume effect would be far larger than the data-centre effect.
- **EV profile label.** Correct. The profiles are real ElaadNL Charging Profiles Generator exports that you made by
  hand on 30 November (home, BEV, 11 kW, 100 profiles, 2030). The Phase 1 note that ElaadNL was unavailable is now
  marked resolved. The parametric substitute was never built.

## 5. Updated euros per household (main rule R2 combined, TenneT buys for MVZ high)

| | Only NL | Coordinated |
|---|---|---|
| EUR per household (incl. 21% VAT) | **42.9 (51.9)** | **20.4 (24.7)** |
| of which phantom DC demand | 14.5 | 7.8 |
| of which price effect | 13.1 | 7.0 |
| Saving from the two-stage optimum | 19.0 | 8.1 |
| At 500 MW extra connections | 41.9 | 20.0 |
| Same with pay-as-bid (truthful bids, lower bound) | 13.8 | 8.7 |

The figure rises from Phase 4 (37.4 and 17.8) because households carry 32.5% of the cost under combined scarcity,
up from 28.4%.

## Files

New: `results/volume_threshold_x.csv`, `procurement_designs.csv`, `procurement_connection_sweep.csv`,
`procurement_ict_sweep.csv`, `headline_connection_sweep.csv`. Updated: `procurement_policies.csv`,
`allocation_group_shares.csv`, `allocation_eur_per_archetype.csv`, `headline.csv`, `headline_flex_savings.csv`,
`scarcity_hours_comparison.csv`.

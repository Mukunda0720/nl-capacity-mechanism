# Phase 4 checkpoint: volume, price, procurement and who pays

Date: 30 November 2026. Delivery year 2029-30 on the MVZ 2030 high system. Code: `src/volume.py`,
`src/scarcity.py`, `src/procurement.py`, `src/allocation.py`, `src/headline.py`. Tests: 25 pass.

All money is in euros per year. Prices are kEUR per derated MW per year. "Working" marks an assumption with a sweep.

## 1. What I checked in the MVZ documentation

- **The added capacity is perfectly firm.** MVZ 2026 footnote 20 defines "firm vermogen" as capacity that is always
  available, with no outages and no maintenance. So the identity applies directly: 1 GW less flat data-centre load
  means 1 GW less firm capacity. Real plants need derating to count as firm. Section 4.1.3 says the same. I derate in
  the procurement step (section 5).
- **The 2035 only-NL figure (15.1 GW) is from the June run.** Its start LOLE is 46.0 h, not the corrected 32.4 h.
  The October corrigendum re-ran only the European variant. So 15.1 GW is pre-correction. I left 2035 out.
- 2033 has no run. It is left out of the volume results.

## 2. Volume: coordinated and only-NL cases (option 2)

Growth basis: model growth since 2025 is compared with MVZ growth from its 8.5 TWh base. **This attributes all
growth in the MVZ "Datacenters & ICT" category to data centres.**

Gap = how far a draw sits below MVZ high, in GW of flat load. 10,000 draws.

| | 2030 | DY2029-30 |
|---|---|---|
| Gap to MVZ high, P10 / P50 / P90 (GW) | 0.75 / 0.89 / 1.11 | 0.72 / 0.85 / 1.07 |
| **Only NL:** need at MVZ high (GW firm) | 3.70 | 3.64 |
| **Only NL:** need per draw, P10 / P50 / P90 | 2.59 / 2.81 / 2.95 | 2.58 / 2.79 / 2.92 |
| **Coordinated:** need at MVZ high (Europe adds 12.8 GW abroad) | 0.40 | 0.40 |
| **Coordinated:** share of draws at least 0.4 GW below MVZ high | **100%** | **100%** |
| **Coordinated:** need per draw | 0 in every draw | 0 in every draw |

**Question 5.** How much of the need disappears if DY2029-30 demand is below MVZ high:

| Below MVZ high | Only NL: need left | Only NL: share gone | Coordinated: need left | Coordinated: share gone |
|---|---|---|---|---|
| 0.39 GW | 3.25 GW | 11% | 0.01 GW | 97.5% |
| 0.61 GW | 3.03 GW | 17% | 0 | 100% |
| 0.87 GW | 2.77 GW | 24% | 0 | 100% |

## 3. MW that must be running by 2030

Base case: the queue outside the seven congested areas gets no connection date. Eemshaven counts only sourced
projects, and none with a public MW figure and date was found. New data-centre load beyond the existing fleet's
contracted pool that must run by 2030 for each MVZ path to hold (growth basis):

| | Average MW, P10 / P50 / P90 | Contracted MW (at the draw's utilisation), P10 / P50 / P90 |
|---|---|---|
| MVZ low (15.9 TWh) | 550 / 627 / 818 | 739 / 1,017 / 1,645 |
| MVZ high (20.0 TWh) | 1,018 / 1,095 / 1,287 | 1,356 / 1,777 / 2,613 |
| What the base model connects (time-bound headroom sites) | 145 / 210 / 292 | |
| For reference: existing-fleet growth since 2025 | 26 / 218 / 295 | |

So MVZ low needs about three times what the base model connects by 2030. MVZ high needs about five times.

## 4. The single node: what it is used for, and the finding

The single node is used only for the timing shape of scarcity (R2). I do not report its LOLE levels.

**Finding.** A single Dutch node with a fixed import level overstates Dutch sensitivity to the capacity margin about
sevenfold for 2030. In my model 0.5 GW of firm capacity takes 2030 LOLE from 11 h to 4 h. The MVZ only-NL run
needs 3.7 GW for the same move. The cause is shared shortage. The MVZ shares curtailment across Europe. Dutch
shortage hours coincide with German ones 98% of the time, Danish 94% and Belgian 71%. Capacity added in the
Netherlands alone partly flows out to neighbours. A single node cannot show this. Any study that sizes a Dutch
mechanism on a single node will understate the volume and overstate what a small change in demand does to LOLE.

**R1 on the combined residual load.** I built the residual load of NL plus BE, DE, GB and DK (ERAA 2025 demand,
PECD and final capacities) and compared its scarce hours with the NL-only version (36 weather years):

| Top-N hours per year | Overlap NL vs combined | NL only: 17-22 h / 7-10 h | Combined: 17-22 h / 7-10 h |
|---|---|---|---|
| 50 | 37% | 46% / 34% | 61% / 18% |
| 100 | 44% | 48% / 29% | 57% / 19% |
| 250 | 54% | 48% / 22% | 50% / 17% |

Both pick winter hours (99% October to March). They agree on fewer than half of the hours. The combined version
moves scarcity from the morning into the evening peak, because German and British demand peak then.

## 5. Price: the Dutch capacity supply curve

Volume in a market-wide mechanism is the total derated capacity needed at the standard, not only the missing part:
**V = E_exist + R_case − gap.** Every contracted MW is paid the clearing price.

| Supply block (derated GW) | Bid (kEUR/MW/yr) | Basis |
|---|---|---|
| Nuclear 0.5, waste and other RES 1.08, batteries 0.61 | 0 | price takers (batteries earn arbitrage) |
| DSR 0.86 | 6.5 | Elia fixed cost 13 × (1 − 0.5) |
| Existing gas 11.86 | 11.9 to 23.2 | Elia fixed cost OCGT low 20 to CCGT high 39, × (1 − 0.5) / 0.84 |
| Gas the MVZ expects to close by 2030, if kept: 2.86 | 34.8 | 39 × (1 − 0.25) / 0.84 |
| New OCGT, unlimited | **60.2 (net-CONE)** | ERAA gross CONE 65.0 × (1 − 0.15) / (1 − 0.082) |

- Derating = the MVZ's own average contribution during Dutch shortages, between its 2028 and 2035 figures. Gas 0.84,
  other 0.72, batteries 0.07, DSR 0.43. Elia-style derating is a sweep.
- E_exist (derated MVZ 2030 fleet) = **14.9 GW**.
- Working: existing units earn 50% of fixed cost in the energy market, closing units 25%, new OCGT 15%.
- **Belgian check.** The existing-gas bids (12 to 23) sit between Belgium's Y-1 2026-27 average (14.0) and its Y-4
  2029-30 average (27.3, 4,690 MW). The bid of closing gas (34.8) is above the Belgian Y-4 average but well below its
  highest accepted bid (74.3).

## 6. Cost per draw, and the over-forecast split into volume and price

"Buy for MVZ high" is what the MVZ volume implies. "Own need" is the draw's true volume. Over-forecast cost =
volume part (V_H − V_i) × P_i plus price part V_H × (P_H − P_i). The split is exact (tested).

| | Only NL | Coordinated |
|---|---|---|
| Buy for MVZ high: volume / price / marginal unit | 18.55 GW / 60.2 / new OCGT | 15.31 GW / 34.8 / closing gas kept |
| **Buy for MVZ high: total cost** | **EUR 1,117 M** | **EUR 532 M** |
| Own need: P50 volume / price / marginal unit | 17.70 GW / 34.8 / closing gas kept | 14.46 GW / 22.9 / existing gas |
| Own need: total cost P10 / P50 / P90 | 608 / 616 / 1,073 M | 323 / 332 / 335 M |
| Mean over-forecast cost | EUR 377 M | EUR 202 M |
| of which volume effect | 35 M (9%) | 20 M (10%) |
| of which price effect | **341 M (91%)** | **183 M (90%)** |
| Share of draws where the over-forecast changes the marginal unit | 72% (new build → closing gas) | 100% (closing gas → existing gas) |

**The price effect is about nine tenths of the cost of over-forecasting.** The phantom MW are cheap. What is expensive
is that they push the clearing price up a step, and every contracted MW is paid that price.

**Check against EUR 300 to 600 M.** The coordinated case lands inside the range: 332 M at the draws' own need and
532 M if TenneT buys for MVZ high. The only-NL case lands above it, at 616 M (P50 own need) to 1,117 M. The reason is
pay-as-clear. Once the last 0.8 GW must be new build, net-CONE is paid on all 18.5 GW. The cabinet range implies an
average of about 20 to 40 kEUR/MW on about 15 GW, which is a market cleared by existing units, not by new build.

Sensitivities (`results/procurement_cost_split.csv`):
- **The closing gas fleet is the swing factor.** If none of the 3.4 GW the MVZ expects to close can be kept, the
  coordinated case at MVZ high tips to new build: EUR 922 M instead of 532 M. If half can be kept, only-NL never
  tips (all draws need new build).
- Existing units earning 25% or 75% of fixed cost in the market moves the coordinated own-need cost to 498 M or 166 M.
- New OCGT earning 0% or 40% in the market moves only-NL at MVZ high to 1,314 M or 788 M.

## 7. Procurement: newsvendor and T-4 / T-1

Shortfall cost = 4 h × VoLL EUR 68,887/MWh (ACM) = 275.5 kEUR per MW short per year.

**Validation 5.** Single-stage newsvendor at a constant net-CONE: critical fractile = 1 − 60.2 / 275.5 = 0.78. The
closed form gives 17.791 GW (only NL) and 14.549 GW (coordinated). The grid search gives 17.791 and 14.550. They match.

T-1: only existing units not cleared at T-4 can offer, minus a mothballed share (working 30%, swept 0% and 60%). No
new build at T-1. Expected cost over the 10,000 draws, mothball 30%:

| Policy | Only NL | Coordinated |
|---|---|---|
| Buy MVZ high at T-4 | 1,117 M, no shortfall | 532 M, no shortfall |
| Buy the P50 need at T-4, rest at T-1 | 622 M (expected shortfall 0.02 GW) | 333 M, no shortfall |
| Newsvendor at T-4 only, with supply-curve prices | 622 M | 336 M |
| **Two-stage optimum** | **622 M** (17.74 GW at T-4) | **321 M** (13.65 GW at T-4, 0.79 GW at T-1) |

- Buying for the forecast distribution instead of for MVZ high saves about **EUR 495 M** (only NL) and **EUR 211 M**
  (coordinated) a year. Most of it is the price effect from section 6.
- In the only-NL case the optimum keeps a 31% chance of a small shortfall (expected 0.02 GW). It is cheaper than paying
  net-CONE on all 18.5 GW.
- The T-1 stage adds little in the only-NL case. There is almost no uncleared existing capacity left to buy at T-1.
- **Timing caveat.** The first Dutch tender is in 2028 for 2029-30. That is about T-1.5, not T-4. A new OCGT cannot be
  built in time. For the first delivery year the "new build" step is in practice the price cap, which is not public.

## 8. Who pays

Groups: households (CBS dwellings 22.4 TWh on the E1A shape, plus working shares of 70% of ERAA heat-pump and 60% of
ERAA EV demand), industry (MVZ industry plus energy, flat), data centres (flat, P50 draw: 12.0 TWh on the MVZ
definition), other small users (the rest). **Every rule allocates exactly 100%** (checked in the output and tested).

| Share of cost | Households | Other small users | Industry | Data centres |
|---|---|---|---|---|
| Energy share (= R0) | 23.3% | 34.5% | 34.3% | 7.9% |
| R1 top 100 hours, NL | 28.5% | 35.7% | 29.1% | 6.7% |
| R1 top 100 hours, combined | 30.1% | 32.8% | 30.1% | 6.9% |
| R2 LOLP | 28.4% | 35.5% | 29.3% | 6.8% |
| R3 ACM windows (weights 1 to 5), large users on R2 | 26.9% | 37.0% | 29.3% | 6.8% |

Any scarcity rule moves about 5 points of cost from flat users (industry, data centres) to households. Data centres
pay less than their energy share, because flat load is light in scarce hours compared with peaky load.

## 9. Euros per household (DY2029-30, TenneT buys for MVZ high)

Average household, excluding / including 21% VAT:

| Rule | Only NL | Coordinated | Phantom part (only NL / coordinated) |
|---|---|---|---|
| R0 per kWh | 30.7 / 37.1 | 14.6 / 17.7 | 10.4 / 5.6 |
| R1 top 100, NL | 37.6 / 45.4 | 17.9 / 21.7 | 12.7 / 6.8 |
| R1 top 100, combined | 39.7 / 48.0 | 18.9 / 22.9 | 13.4 / 7.2 |
| **R2 LOLP** | **37.4 / 45.3** | **17.8 / 21.6** | **12.6 / 6.8** |
| R3 ACM windows, large on R2 | 35.5 / 42.9 | 16.9 / 20.5 | 12.0 / 6.4 |

**Headline (R2, excluding VAT): EUR 37 per household per year if only NL adds capacity, EUR 18 in the coordinated
case.** About a third of it pays for data-centre demand that does not show up: EUR 12.6 and EUR 6.8. Of that phantom
part, 91% is the price effect. Better volume decisions (two-stage optimum) save EUR 16.6 and EUR 7.1.

The average household here uses about 4,600 kWh, because it carries the working heat-pump and EV shares. The
archetype figures below do not depend on those shares.

Archetypes, only-NL case, EUR per year excluding VAT (coordinated is about 48% of these):

| Archetype | R0 | R1 top 100 NL | R2 LOLP | R3 windows |
|---|---|---|---|---|
| Base (2,650 kWh, E1A) | 19.4 | 24.0 | 23.8 | 22.6 |
| + EV unmanaged (ElaadNL) | 34.6 | 46.3 | 45.0 | 42.2 |
| + EV smart (ElaadNL 17-23 h) | 34.3 | 38.1 | 39.2 | 41.6 |
| + heat pump (3,000 kWh, working) | 41.5 | 52.8 | 54.3 | 46.9 |
| + heat pump, flexible (30% moved out of winter 17-22 h) | 41.5 | 49.9 | 52.2 | 46.4 |
| + PV (4 kWp) | 11.1 | 22.2 | 21.1 | 15.8 |
| + PV and home battery (5 kWh) | 4.4 | 12.1 | 20.0 | 6.4 |

Savings from each lever (only NL):

| Lever | R0 | R1 top 100 NL | R2 LOLP | R3 windows |
|---|---|---|---|---|
| EV smart charging | 0.3 | 8.1 | 5.7 | 0.6 |
| Flexible heat pump | 0 | 2.9 | 2.1 | 0.5 |
| Home battery (on top of PV) | 6.7 | 10.1 | 1.0 | 9.4 |

What the levers show:
- **The rule decides which lever pays.** A home battery saves EUR 10 under R1 and R3 but only EUR 1 under R2. LOLP
  events last many hours and a 5 kWh battery is empty long before they end. Fixed peak hours reward the battery for
  something that does not help much in a real shortage.
- **Smart EV charging is rewarded by R1 and R2 but hardly by the ACM windows.** ElaadNL smart charging moves load to
  after 23:00, which the windows still price in a high band.
- **Flexibility is small next to forecasting.** The biggest household lever is about EUR 6 to 10 a year, and only for
  households that own the device. Buying for the forecast distribution instead of MVZ high saves EUR 7 to 17 for every
  household.

## 10. Scope and caveats

- A single-node model, not a substitute for PLEXOS. The volume comes from TenneT's own runs plus the identity.
- Only data-centre demand is uncertain here. Weather, other demand and imports are held at the MVZ values.
- The supply curve is mine. Its key working inputs are the energy-market rent shares and how much closing gas can be
  kept. The cost results move most with these, and the sweeps show by how much.
- Cross-border participation in the Dutch mechanism is not modelled.
- Households: the heat-pump profile comes from the ERAA heat-pump demand part on the same 36 weather years, not from
  KNMI. This keeps it aligned with the scarcity hours. The heat-pump size, PV size, battery size and R3 window weights
  are working values. The ACM has not yet published the weights.

## 11. Files

`results/volume_summary.csv`, `volume_question5.csv`, `dc_required_running_2030.csv`,
`scarcity_hours_comparison.csv`, `procurement_supply_curve.csv`, `procurement_price_check.csv`,
`procurement_cost_split.csv`, `procurement_policies.csv`, `procurement_newsvendor_check.csv`,
`allocation_group_shares.csv`, `allocation_eur_per_archetype.csv`, `headline.csv`, `headline_flex_savings.csv`.

## Next (Phase 5, after your go)

Dashboard, README, the `src.pipeline` entry point and deployment.

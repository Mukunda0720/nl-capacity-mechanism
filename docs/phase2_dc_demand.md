# Phase 2: data-centre demand model (v2)

Date: 30 November 2026. Code: `src/dc_demand.py`. Tests: `tests/test_dc_demand.py` (12 pass).
Outputs in `results/`: `dc_demand_summary.csv`, `dc_mvz_comparison.csv`, `dc_implied_build_rate.csv`,
`dc_lead_time_scan.csv`, `dc_demand_sweeps.csv`, `dc_demand_assumptions.csv`, `figures/dc_fan_chart.png`.
The first version is tagged `phase-2-v1`. This version changes five things, listed at the end.

## How the model works

1. **Existing fleet.** In 2025 it uses 5.664 TWh (CBS), an average load of 647 MW. It also holds contracted grid
   capacity it does not use yet: 0.5 to 1.2 GW, drawn per run. This pool needs no new grid. Utilisation of the
   fleet's contracted MW rises from its 2025 level towards the drawn utilisation. The speed is set so that
   2025 to 2026 growth equals the 12% CBS saw from 2024 to 2025.
   Cross-check: 647 MW at Ember's 44% utilisation means 1.47 GW contracted, so 0.82 GW unused. That sits inside
   the 0.5 to 1.2 GW range.
2. **Queue.** About 15 GW of data-centre requests wait. In the seven congested TenneT areas, data centres are
   34% of each area's demand queue (2.7 GW). The other 12.3 GW is in areas without a TenneT demand limit.
3. **Build chance.** Each 50 MW block gets a build chance from the screening model's Beta distribution. Its
   mean (0.32) is fitted so that 49% of queued MW sits below a 25% chance, as in TenneT's 2025 clean-up.
   The chance falls every year the block waits.
4. **Timing.** Congested areas connect in their relief year (2034 to 2036). About 820 MW connects from 2028 on
   time-bound headroom. Other areas connect after a lead time of 5 years on average (working assumption,
   swept 2 to 6). Noord-Holland is capped at 550 MW.
5. **Use.** New sites ramp up over 3 years to a utilisation between 0.44 and 0.80 of contracted MW.
6. **Closed queue** in the base case. A sweep lets new requests keep arriving.

10,000 draws with a fixed seed. Every input, its status and its sweep range are in `dc_demand_assumptions.csv`.

## Fan chart

![fan chart](../results/figures/dc_fan_chart.png)

**Primary comparison: growth from each source's own 2025 base.** The growth basis attributes all growth in the MVZ
"Datacenters & ICT" category to data centres. MVZ starts from 8.5 TWh and CBS from 5.66 TWh.

| Growth from 2025 (TWh) | Model P10 | Model P50 | Model P90 | MVZ low | MVZ high | MVZ low at model pct | MVZ high at model pct |
|---|---|---|---|---|---|---|---|
| 2028 | 0.8 | 2.1 | 2.6 | 0.0 | 7.4 | 0 | 100 |
| 2030 | 3.9 | 6.3 | 8.5 | 7.4 | 11.5 | 72 | 100 |
| Delivery year 2029-30 | 3.4 | 5.6 | 7.6 | 6.5 | 11.0 | 70 | 100 |
| 2033 | 10.8 | 16.0 | 22.2 | 11.5 | 15.6 | 14 | 47 |
| 2035 | 12.4 | 18.5 | 25.8 | 15.6 | 18.3 | 30 | 49 |

**Secondary comparison: levels.** MVZ includes ICT. CBS counts data centres only.

| TWh | Model P10 | Model P50 | Model P90 | MVZ low | MVZ high | MVZ low at model pct | MVZ high at model pct |
|---|---|---|---|---|---|---|---|
| 2028 | 6.4 | 7.8 | 8.2 | 8.5 | 15.9 | 99 | 100 |
| 2030 | 9.5 | 12.0 | 14.2 | 15.9 | 20.0 | 99 | 100 |
| Delivery year 2029-30 | 9.1 | 11.3 | 13.2 | 15.0 | 19.5 | 100 | 100 |
| 2033 | 16.5 | 21.7 | 27.9 | 20.0 | 24.1 | 36 | 69 |
| 2035 | 18.1 | 24.2 | 31.5 | 24.1 | 26.8 | 50 | 68 |

Data-centre load is near-flat, so MW = TWh / 8.76. P50 is about 1,370 MW in 2030 and 2,760 MW in 2035.

## Connection lead time outside congested areas

This input is not published. The scan (`dc_lead_time_scan.csv`, 4,000 draws per point):

| Mean lead time (yr) | 2 | 3 | 4 | 4.5 | 5 | 6 |
|---|---|---|---|---|---|---|
| 2030 P50 (TWh) | 24.4 | 20.2 | 15.6 | 13.4 | 12.0 | 10.0 |

**The model's 2030 P50 reaches MVZ low at a mean lead time of 4.6 years on the growth basis (13.1 TWh), and
3.9 years on the level basis (15.9 TWh).** TenneT can test this. If data-centre connections outside the
congested areas typically take less than about 4.5 years from request to energisation, the MVZ low path for 2030
is consistent with the queue.

## Open queue

New data-centre requests keep arriving after 2026 at the end-2022 to mid-2026 rate of the TenneT demand queue
(Netbeheer Nederland, Stand van de Uitvoering), times the data-centre share.

| Sweep | Rate (MW of DC requests per year) | 2033 P50 | 2034 P50 | 2035 P50 | Change in 2035 |
|---|---|---|---|---|---|
| Closed queue (base) | 0 | 21.7 | 23.3 | 24.1 | |
| Net rate (queue growth only) | 760 | 22.4 | 24.6 | 26.0 | +1.9 TWh |
| Gross rate (growth plus the 37 GW removed in the 2025 clean-up) | 4,340 | 25.9 | 30.6 | 34.8 | +10.7 TWh |

The gross rate is a lower bound on all requests filed, because sites that connected also left the queue. The net
rate is the cautious reading. Nothing changes before 2031, because new requests need a lead time too.

## Implied build rate

The share of the 15 GW queue that must be built and running to give the MVZ growth (growth basis). This ignores the
existing fleet's own growth, so it is an upper bound.

| Scenario | Year | At 44% use | At 60% use | At 80% use |
|---|---|---|---|---|
| High | 2028 | 13% (1.9 GW) | 9% (1.4 GW) | 7% (1.1 GW) |
| High | 2030 | 20% (3.0 GW) | 15% (2.2 GW) | 11% (1.6 GW) |
| High | 2035 | 32% (4.7 GW) | 23% (3.5 GW) | 17% (2.6 GW) |
| Low | 2030 | 13% (1.9 GW) | 9% (1.4 GW) | 7% (1.1 GW) |
| Low | 2035 | 27% (4.0 GW) | 20% (3.0 GW) | 15% (2.2 GW) |

The model builds 22% of the initial queue by 2035.

## Three findings

**1. The MVZ high path is ahead of the queue until about 2032. The MVZ low path is not.**
With the existing fleet growing into its unused contracts, MVZ low in 2030 sits at the model's 72nd percentile
(growth basis). It is consistent with the queue. MVZ high is above every draw in 2028, 2030 and the 2029-30
delivery year. By 2033 and 2035 both MVZ paths sit inside the model's range. For the 2029-30 delivery year the
P50 gap to MVZ high is about 610 MW of flat load (P10 to P90 of the model: about 390 to 870 MW).

**2. The comparison basis is as important as the scenario.** MVZ's 2025 base is 8.5 TWh. CBS measures 5.66 TWh.
The 2.8 TWh gap is larger than the 2.7 TWh between MVZ low and high in 2035. On the level basis, MVZ low in 2030
sits at the 99th percentile. On the growth basis it sits at the 72nd. The basis decides whether MVZ low looks
high or plausible.

**3. One unpublished number decides 2030.** Moving the mean connection lead time outside congested areas from
2 to 6 years moves 2030 P50 from 24.4 to 10.0 TWh. The break-even with MVZ low is about 4.6 years. Policy caps
hardly matter: the Noord-Holland 550 MW cap never binds (the model builds about 220 MW there). After 2032 the
open-queue question takes over: the gross request rate adds 10.7 TWh by 2035.

## Validation and limits

- Validation 1 passes. 2025 equals CBS 5,664 GWh in every draw. 2026 P50 is 6.34 TWh, 12% above 2025 by construction.
- Reproduced calibration matches the original: mean build chance 0.32, 49% of queued MW below 25% (test).
- Build outcomes are independent across blocks once a draw's parameters are set. A market-wide boom or bust only
  enters through the drawn parameters.
- The data-centre share of each congested area's queue is the national share (34%). Area values are not public.
- The TenneT Noord-Holland study counts 2,100 MW contracted but not yet in service at TenneT, mostly data centres.
  As a sweep for the unused pool it lifts 2035 P50 from 24.1 to 26.7 TWh.

## Question carried into Phase 3

If data-centre demand in the 2029-30 delivery year is X GW below MVZ high (model P50: about 0.6 GW, range about
0.4 to 0.9 GW), how much of the extra capacity need disappears? Phase 3 will answer this with the adequacy model,
after imports and batteries, by rerunning the volume calculation with MVZ high less X GW of flat load.

## What changed from v1

1. The existing fleet grows into 0.5 to 1.2 GW of contracted but unused capacity, calibrated to CBS's 12%.
   Slow (6%) and fast (20%) ramps are swept. This lifts 2030 P50 from 10.7 to 12.0 TWh.
2. Growth basis is primary and level basis secondary, both shown.
3. Lead time outside congested areas is swept from 2 to 6 years, with the break-even against MVZ low.
4. The demand gap is no longer compared with a capacity shortfall. It becomes a Phase 3 question.
5. An open-queue sweep at the 2022 to 2026 request rate.
6. A test that the reproduced calibration matches the original.

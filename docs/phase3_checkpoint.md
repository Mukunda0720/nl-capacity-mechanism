# Phase 3 checkpoint: calibration does not pass. Stopped as instructed.

Date: 1 December 2026. Code: `src/adequacy.py`, `src/dc_demand.py`. Tests: 16 pass.

## Part A: share of the queue inside congestion, and Eemshaven

**Superseded (Phase 4 decisions).** The Eemshaven one-step connection was dropped. The queue outside the seven areas
now gets no connection date in the base case. See `docs/phase4_checkpoint.md` section 3.

Changes to `src/dc_demand.py`:
- The data-centre share of the seven congested areas' queue is a lever (34%, 50%, 70%). Extra share goes to
  Noord-Holland first, up to 90% of its queue (28 requests averaging 107 MW), then to the other six areas.
- The queue outside the seven areas no longer connects at a generic lead time. It waits for new capacity at the
  Eemshaven hub and connects in one step. The step year is drawn per run (base 2031, +/- 1 year).
- **Base lead time: 5 years (step in 2031).** No date is public. RVO (Dec 2025) lists a new 380 kV station in the
  Eemshaven Oostpolder as "in development", with dates to follow in TenneT's 2026 investment plan. Five years is
  the middle of the 2 to 6 year sweep, and earlier than the 2034 to 2036 relief years, because Eemshaven is not on
  the capacity map's list of congested demand areas.

| DC share of congested queue | Queue outside the 7 areas | 2030 P50 growth at 5 yr | Threshold lead time (2030 P50 = MVZ low, 7.4 TWh) | 2035 P50 growth |
|---|---|---|---|---|
| 34% | 12.3 GW | 4.2 TWh | 4.2 yr | 18.4 TWh |
| 50% | 11.1 GW | 4.2 TWh | 4.1 yr | 16.9 TWh |
| 70% | 9.5 GW | 4.7 TWh | 4.1 yr | 15.9 TWh |

The threshold hardly moves. Even at 70%, 9.5 GW still waits outside congestion. So the joint condition reduces
to one statement TenneT can test: **MVZ low in 2030 needs new grid capacity for data centres outside the congested
areas (in practice Eemshaven) energised by about 2030.** A higher congested share lowers 2033 to 2035, because the
Noord-Holland 550 MW permit cap now binds.

The step connection widens the 2030 fan (P10 7.7, P50 9.9, P90 15.1 TWh). The new base moves MVZ low 2030 to the
82nd percentile on the growth basis. The delivery-year 2029-30 P50 gap to MVZ high becomes 0.80 GW.

## Part B: adequacy model built, calibration fails for one structural reason

The model follows your rules. MVZ 2026 inputs are used for everything except data centres:
- Non-data-centre demand per sector total, with the ERAA 2025 hourly shape for the same year.
- Solar, onshore and offshore wind (MVZ GW, ERAA PECD capacity factors).
- The thermal fleet as two-state Markov units: gas 300 MW, FOR 6% (ERAA), repair time 110 h (Elia).
- Batteries 8.7 GW and 23.1 GWh with 85% round-trip efficiency.
- DSR shed 0.8 GW and DSR shift 1.2 GW.
- One import availability per year, shared by both scenarios.

It uses 36 weather years and 10 outage draws, so 360 simulated years per case, the same as the MVZ.

### Calibration fit (`results/adequacy_calibration.csv`)

| Year | Import (GW) | Scenario | LOLE model (h) | MC SE (h) | LOLE MVZ (h) | Error in TenneT SE | EENS model / MVZ (GWh) |
|---|---|---|---|---|---|---|---|
| 2028 | 0.0 | high | 0.2 | 0.05 | 2.8 | -5.1 | 0.2 / 1.9 |
| 2028 | 0.0 | low | 0.0 | 0.00 | 0.6 | -4.7 | 0.0 / 0.3 |
| 2030 | 3.05 | high | 11.1 | 0.91 | 10.8 | +0.3 | 14.7 / 13.4 |
| 2030 | 3.05 | low | 0.1 | 0.05 | 7.2 | -7.1 | 0.1 / 8.0 |
| 2033 | 6.75 | high | 21.9 | 1.49 | 21.8 | +0.0 | 37.6 / 48.2 |
| 2033 | 6.75 | low | 0.0 | 0.00 | 10.9 | -6.3 | 0.0 / 15.5 |
| 2035 | 8.60 | high | 35.0 | 2.10 | 32.4 | +0.8 | 73.4 / 80.5 |
| 2035 | 8.60 | low | 1.8 | 0.31 | 22.6 | -7.3 | 2.7 / 43.5 |

The high scenario fits in 2030, 2033 and 2035 (within 1 TenneT standard error). **The low scenario fails in every
year (5 to 7 standard errors off). 2028 fails even with zero imports.** By the tolerance I set in Phase 1 (2 TenneT
standard errors), this does not pass.

### Why it fails

My model's LOLE is far too sensitive to the margin.

| 2030 high, from the calibrated point | This model | MVZ 2026 |
|---|---|---|
| Added NL firm capacity to go from about 11 h to 4 h | 0.5 GW | 3.7 GW ("only NL" run) |
| Same for 2035 (32 to 46 h to 4 h) | about 2.3 GW | 15.1 GW |
| LOLE change for the 13.5 TWh low/high demand gap | 11.1 to 0.1 h | 10.8 to 7.2 h |

The MVZ curve is about seven times flatter. The likely reason is that the MVZ is a coupled European model that
shares curtailment between countries. When neighbours are short, the Netherlands sheds load with them, even in
hours where the Dutch system alone would cope. The MVZ shows the signs of this:
- In 2028 the Netherlands imports 1.1 GW in shortage hours and still has 2.8 h of LOLE.
- NL capacity added on its own leaks out to neighbours, so 3.7 GW is needed.
- The October corrigendum was itself about this curtailment-sharing step.

A single node with a fixed import level cannot reproduce that. A second import parameter could fit the numbers,
but you asked me not to force it that way, so I stopped.

### What already holds whatever the calibration

- **Capacity per GW of flat data-centre demand = 1.00 for perfectly firm capacity.** Flat load and flat firm
  capacity at the same node cancel in every hour. The test confirms it numerically (1,000 MW more load needs
  1,000 MW ± 25 MW more firm capacity). This is an identity of the node, so it also holds inside the MVZ model.
  The ratio is above 1 for real technologies (outages, battery energy limits). I have not reported those numbers
  yet, because they depend on the calibrated curve.
- **Monte Carlo error.** 36 weather years x 10 outage draws = 360 years. SE on LOLE: 0.9 h (2030 high), 1.5 h
  (2033), 2.1 h (2035).
- **Monotonicity (validation 5, first half) passes.**

### Question 5, on TenneT's own numbers (provisional, not from my calibrated model)

Because the ratio is 1, the MVZ "only NL" need falls one for one with flat data-centre demand. MVZ high 2030 needs
3.7 GW. Moving from calendar 2030 to the delivery year subtracts about 0.06 GW.

| DY2029-30 data-centre demand below MVZ high | Need left (GW firm) | Share of the need that disappears |
|---|---|---|
| 0.39 GW | about 3.25 | about 11% |
| 0.61 GW | about 3.03 | about 17% |
| 0.87 GW | about 2.77 | about 24% |

This holds only for the MVZ "only NL" case, where the Netherlands adds capacity alone. In the European case, the
answer depends on the coupled model and I cannot give it.

## Options to continue (your decision)

1. **Two-node model: NL plus a "rest of Europe" node with curtailment sharing.** Build the neighbour node from
   ERAA 2025 data (in the zips we already have). Calibrate one parameter per year to MVZ LOLE, and use the MVZ
   "only NL" 3.7 GW (2030) and 15.1 GW (2035) as out-of-sample tests of the slope. This fixes the cause. It is
   the biggest build, about one phase of work.
2. **Use TenneT's published response directly.** Volume per data-centre draw = MVZ "only NL" need minus the
   draw's gap to MVZ high (ratio 1). This is transparent and quick. It has only 2030 and 2035, no 2033, and it
   relies on TenneT's numbers rather than our own model.
3. **Allow a second import parameter** (spread of import availability). Fit it to the published slope. It is
   quick, but it is the "extra parameter" route you ruled out.

My recommendation is 1, with 2 as the cross-check it must match.

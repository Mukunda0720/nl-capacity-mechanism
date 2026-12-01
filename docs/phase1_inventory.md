# Phase 1: data inventory

Date: 30 November 2026. All sources are listed with URLs in `DATA_SOURCES.md`.

## What I found

**TenneT publishes the MVZ 2026 data as a CSV zip.** This is the most useful find. It holds demand by sector and
scenario, installed capacity, batteries in GW and GWh, demand response, LOLE per weather draw (360 draws per case),
the missing-capacity runs, and imports during shortage hours. I turned it into tidy tables in
`data/processed/mvz2026_*.csv` (script: `src/io/extract_mvz.py`).

**TenneT corrected the MVZ 2026 on 9 October 2026.** A model error in the curtailment-sharing step changed LOLE and
EENS for 2028, 2033 and 2035. Only 2030 is unchanged. Corrected LOLE (h/yr):

| Year | High demand | Low demand | Published in June (high / low) |
|---|---|---|---|
| 2028 | 2.8 | 0.6 | 4.5 / 0.7 |
| 2030 | 10.8 | 7.2 | unchanged |
| 2033 | 21.8 | 10.9 | 31.1 / 18.9 |
| 2035 | 32.4 | 22.6 | 46.0 / 37.3 |

EENS barely moved (2030: 13.4 and 8.0 GWh). The high scenario in 2028 now meets the 4-hour standard.

**The MVZ demand scenarios are confirmed.** Low: 120.3 TWh (2028), 146.7 (2030), 188.3 (2035). These match the
figures in the public critique. The low scenario is the high scenario shifted two years later, with the same supply.

**Data-centre demand in the MVZ:**

| TWh | 2025 | 2028 | 2030 | 2033 | 2035 |
|---|---|---|---|---|---|
| MVZ low | 8.5 (ref) | 8.5 | 15.9 | 20.0 | 24.1 |
| MVZ high | 8.5 (ref) | 15.9 | 20.0 | 24.1 | 26.8 |
| CBS actual | 5.66 | | | | |
| PBL KEV 2025 (via VVT) | | | 16.9 | | 19.5 |

**The cabinet's numbers are confirmed.** EUR 300 to 600 M a year (letter of 19 June 2026). Belgium paid EUR 183 M
for 2025-26 and EUR 125 M for 2026-27. The progress letter is Kamerstuk 29023 nr. 753, dated 3 November 2026.

**Joost's 400 MW is in the dataset.** It is the Dutch share of a run where Europe adds 12.8 GW abroad and the
Netherlands adds 0.4 GW (LOLE 10.8 to 3.9 h). If only the Netherlands adds capacity, it needs **3.7 GW** to reach
4 h in 2030. Validation item 3 has its answer: the 400 MW and the 3.7 GW are two different questions.

**Other confirmed inputs:** 8,474,674 households (CBS). CBS data centres 5,664 GWh in 2025. Ember 44% utilisation.
Noord-Holland 550 MW permit cap. MLZ 2025 results. VoLL NL EUR 68,887/MWh (ACM 2022, cited by Guidehouse).
Belgian clearing prices and derating references. ERAA 2025 CONE inputs and Dutch forced-outage rates. KNMI hourly
weather. MFFBAS 2026 household profiles. The ACM month-by-hour tariff windows for small users.

## Three corrections to the prompt

1. The progress letter is dated **3 November** 2026. Solar Magazine reported it on 5 November.
2. The ACM's independent study is for the **VoLL**, not CONE. The letter says CONE can be computed from recent ACER
   datasets.
3. The MVZ 2030 solar figure in the dataset is 42.2 GW (30.5 GW feed-in plus 11.7 GW overplanting). The press
   figure of 42.4 GWp is panel capacity. Batteries 2030 sum to 8.7 GW in the dataset (press: 8.6 GW).

## Three early observations (not yet analysed)

1. **The MVZ base year for data centres is 2.8 TWh above CBS.** MVZ uses 8.5 TWh for 2025. CBS counts 5.66 TWh. The
   8.5 TWh is the Netbeheer Nederland scenario value for "Datacenters & ICT", a wider category. So the MVZ low path
   assumes no data-centre growth from 2025 to 2028 on its own definition. Phase 2 must put both on one definition.
2. **The two MVZ scenarios give a demand sensitivity for free.** In 2030 the supply is the same in both, and
   13.5 TWh more demand raises LOLE from 7.2 to 10.8 h. That is about 0.27 h per TWh. It is a second calibration
   target for the marginal capacity need per TWh of data-centre load.
3. **TenneT's own Monte Carlo error is large.** The 2030 high LOLE of 10.8 h has a standard error of about 1.3 h
   (360 draws). A calibration tolerance of ±2 standard errors (about ±2.5 h) is defensible on TenneT's own numbers.

## What is missing, and the substitute I propose

| Gap | Why it matters | Proposed substitute |
|---|---|---|
| ERAA 2025 PECD wind and solar capacity factors (1.27 GB) | 36 climate years of renewables, matching TenneT's weather set | **Needs your approval** (over 1 GB). Without it: Energy-Charts 2023-25 plus OPSD 2016-19 gives only 7 weather years, too few for the tails |
| ERAA 2025 demand data (442 MB) | hourly demand shape for 36 climate years | downloading now |
| Elia's official auction reports | Belgian volumes and prices | elia.be shows a bot check, which I will not bypass. I use Elia's slides (public copy) and the press-release figures (~4,690 MW at ~27.3 kEUR/MW/yr for 2029-30 Y-4). You could save the Y-4 report PDF from your own browser if you want it confirmed |
| ElaadNL charging data | EV profile | download area has moved or needs a form. Substitute: a parametric home-charging profile (arrival times, 7.4 kW, kWh per day) with the MVZ EV shift capacity as a check. Labelled working **Resolved 30 Nov 2026:** the user exported real ElaadNL Charging Profiles Generator profiles by hand (home, BEV, 11 kW, 100 profiles, 2030, unmanaged and smart 17-23 h), stored in `data/raw/elaad/`. The parametric substitute was never built. |
| Tariff weight values per window (W1 to W5) | R3 allocation | ACM ordered new weights in July 2026. Not yet public. Use the windows with weights as a swept working parameter |
| Per-unit thermal fleet | two-state outages | MVZ gives totals only (gas 14.1 GW in 2030). Split into units of a working size (sweep 200 to 450 MW) with the ERAA Dutch forced-outage rate of about 6% |
| Hourly LOLP from MVZ | R2 check | not published. MVZ gives the event and duration distributions, which I will use as a shape check |
| Contracted data-centre MW today | starting base | not public. Derive from 5,664 GWh at 44 to 80% utilisation (0.8 to 1.5 GW) |
| GB derating factors | reference | not collected yet. Belgian values are enough for a first pass |

## Recommended next step

Approve the 1.27 GB PECD download, then start Phase 2 (data-centre demand model and comparison with MVZ).

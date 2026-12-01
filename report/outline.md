# Report outline

**Title:** Sizing and sharing the Dutch capacity mechanism: data-centre demand uncertainty, auction design and who pays

**Author:** Mukunda Badarinath, MSc Sustainable Energy Technology (TU Delft). December 2026. Independent study using public data only.

**Target length:** about 17,000 words of main text, plus appendices. Voice: first person plural ("we") throughout.

**Robustness tiers, used in every chapter and already on the dashboard:**

| Tier | Label | Applies to |
|---|---|---|
| Robust | Built on TenneT's runs plus the identity | Coordinated and only-NL needs, threshold X, question 5 |
| Conditional | The queue compared with MVZ | Demand fan, MW that must run by 2030, pool sweep, lead-time break-even |
| Range | Depends on tariff weights not yet public | Group shares, euros per household and archetype, lever savings |
| Exploratory | Depends on our own supply curve | Total cost, over-forecast split, pricing designs, caps, procurement policies |

---

## Front matter

- **Title page.** Title, author, date, "Independent study using public data only", repository and dashboard links.
- **Abstract (250 to 300 words).** Problem, method in three steps, four findings with tiers and numbers, one-line implication.
- **Executive summary (one page).** Three findings as on the dashboard, the headline euros per household with its range, three recommendations, and what the study is not.
- **Contents, list of figures, list of tables.**
- **Abbreviations.** ACM, ACER, CBS, CISAF, CONE, CRM, DSR, DY, EENS, ERAA, IPC, LOLE, LOLP, MLZ, MVZ, NTC, OCGT, PECD, TDTR, VoLL, VVT and others.
- **Nomenclature.** Symbols and units for every equation: demand draws, gap, threshold X, volume V, price P, cost C, derating d, rent share, critical fractile, allocation weights, shares, household count.

## Chapter 1. Introduction (about 1,800 words)

- **1.1 Context.** MVZ 2026 finds the 4-hour LOLE standard exceeded in every scenario by 2030. The cabinet chose a market-wide mechanism (first auction 2028, delivery year 2029-30, EUR 300 to 600 M a year). Costs reach end users through tariffs tied to consumption at scarcity. Data centres are about one third of the demand queue. The public debate on MVZ demand assumptions.
- **1.2 The problem.** Volume, cost and allocation all hang on uncertain demand. Data centres are the most uncertain block, and the one with the clearest public evidence trail.
- **1.3 Research questions.** RQ1, RQ2, RQ3 and the combined question, verbatim from the study prompt. Sub-questions actually answered: the comparison basis (growth or level), threshold X, the over-forecast split into volume and price, pricing design, the T-4 and T-1 split under a T-1 supply limit, scarcity definition and lever ranking.
- **1.4 Scope.** Delivery year 2029-30 on the MVZ 2030 high system. Only data-centre demand is uncertain. Not an adequacy model to rival PLEXOS. Public data only.
- **1.5 Contribution.** New public evidence: a bottom-up data-centre demand distribution for the Netherlands, its link to TenneT's own capacity runs through an exact identity, threshold X, a public estimate of who pays, and the finding that a single node overstates Dutch sensitivity about sevenfold. Known methods applied: the newsvendor rule, the PJM over-procurement lens, Belgian demand-curve design and LOLP-weighted allocation.
- **1.6 Reading guide.**

## Chapter 2. Background and literature (about 2,800 words)

- **2.1 Resource adequacy.** LOLE, EENS, LOLP. Reliability standards and the ACER method linking VoLL and CONE. Why CONE over VoLL with these inputs gives about 1 hour, not 4.
- **2.2 Capacity mechanisms in Europe.** Strategic reserve against market-wide. The Belgian CRM: pay-as-bid, demand curve points A, B and C, intermediate price cap, Y-4, Y-2 and Y-1 auctions with observed results. The GB capacity market and derating. EU state-aid rules and CISAF, including pay-as-cleared on the fast track (as reported by Guidehouse and Frontier).
- **2.3 Demand forecasting in capacity markets.** Evidence of systematic over-forecasting in PJM and its cost, and the newsvendor view of procurement. Only sources we can verify. If a PJM source cannot be confirmed, the section says so and keeps to what can.
- **2.4 Data-centre demand.** CBS actuals, IEA and Ember utilisation, Dutch policy (hyperscale locations, Noord-Holland 550 MW permit cap, TenneT's pause on requests and the April 2026 court ruling).
- **2.5 Connection queues and attrition.** TenneT's 2025 queue clean-up, the Beta build-chance model, and AEP Ohio as holdout.
- **2.6 Cost allocation and network tariffs.** The cabinet rule, ACM time-dependent tariffs for small users (windows W1 to W5, weights not yet public), and the Berenschot household study.
- **2.7 The gap this study fills.** No public bottom-up data-centre distribution, no public link from it to TenneT's need, and no public estimate of who pays.

## Chapter 3. Data (about 2,000 words)

- **3.1 Overview and licence approach.** What is committed, what is rebuilt by script, and why.
- **3.2 to 3.11 One section per source.** What it is, version and access date, licence, processing and known limits: MVZ 2026 datasets and the October correction, ERAA 2025 (demand, PECD, capacities, CONE, outages), CBS (data centres, households, energy balance), Elia CRM reports and calibration note, Guidehouse and Frontier, ACM VoLL and tariff windows, MFFBAS profiles, ElaadNL, KNMI, the capacity map and TenneT queue figures (including the Noord-Holland congestion study).
- **3.12 Definitions.** MVZ "Datacenters & ICT" (8.5 TWh in 2025) against CBS data centres (5.66 TWh). Growth basis and level basis, and why the growth basis is primary.
- **3.13 Assumption register (summary table).** Every input with value, status (sourced, derived, working), source and sweep. The full register is Appendix A.

## Chapter 4. Methodology (about 3,500 words, numbered equations)

- **4.1 Overview.** The chain from demand draws to euros per household, as one diagram.
- **4.2 Data-centre demand model.** Existing fleet and unused contracted pool with the ramp calibrated to CBS growth (Eq.). Queue blocks, Beta(0.685, 1.456) build chance calibrated to the 2025 clean-up, AEP holdout. Decay while waiting. Connection timing: relief years, time-bound headroom, no assumed date outside the seven areas. Utilisation and ramp. Monte Carlo design (10,000 draws, fixed seed).
- **4.3 Comparison with MVZ.** Growth and level bases. "MW that must be running by 2030". Threshold X (Eq.).
- **4.4 The identity.** Proof that 1 MW less flat load equals 1 MW less perfectly firm capacity in every hour, in any model. Its use with MVZ footnote 20 for the coordinated and only-NL runs. Why 2033 (no run) and 2035 (pre-correction only-NL run) are excluded.
- **4.5 The single-node adequacy model.** Structure, the failed calibration, the cause (shared curtailment across Europe), and its limited use for scarcity timing.
- **4.6 Supply curve and price.** Blocks, bids, derating and energy-market rent shares. Pay-as-clear with stepped supply and with a sloped demand curve, pay-as-bid, the existing-unit cap. The exact split of the over-forecast cost into volume and price (Eq. and proof).
- **4.7 Procurement.** Newsvendor critical fractile (Eq.). Two-stage T-4 and T-1 rule with the T-1 supply limit and mothballing.
- **4.8 Cost allocation.** Rules R0, R1, R2 combined (LOLP-style weight), R2 on the NL single node, R3. User groups, profiles, archetypes and levers. Weather bootstrap.
- **4.9 Headline metric.** Euros per household as volume times price times household share, divided by households. VAT. Phantom part.
- **4.10 Software and reproducibility.** Pipeline, tests, seeds, pinned environment, manual inputs.

## Chapter 5. Results (about 4,500 words)

Each section opens with its finding in one sentence and its tier.

- **5.1 RQ1a: data-centre demand against MVZ (Conditional).** Demand fan, needed against visible, MW that must run by 2030, contracted-pool sensitivity, lead-time scan and break-even, congested-share grid, open-queue sweep, implied build rate.
- **5.2 RQ1b: firm capacity per MW and the Dutch need (Robust).** The identity result, coordinated and only-NL needs per draw, threshold X with P10 to P90 and the ICT sweep, question 5, the pool sweep's effect on X.
- **5.3 RQ2a: cost and the price of over-forecasting (Exploratory).** Supply curve, total cost per design, over-forecast split into volume and price, existing-unit cap, demand-curve width sweep, connection sweep (the cliff), comparison with EUR 300 to 600 M.
- **5.4 RQ2b: procurement policies (Exploratory).** Newsvendor check, T-4 and T-1 policies, the MVZ-low-path policy, the warning on the unconstrained rule, mothball sweep, timing at T-1.5.
- **5.5 RQ3: who pays (Range).** Scarcity hours (NL against combined), group shares under every rule, euros per archetype, lever savings, the bootstrap ranking.
- **5.6 Combined: euros per household (Exploratory times Range).** The headline, its decomposition (volume, price, household share, phantom part, price effect), the range across designs and rules, and VAT.

## Chapter 6. Validation (about 900 words)

- **6.1 Validation table.** The seven items from the study prompt with pass, fail or explained.
- **6.2 The failed single-node calibration.** What failed, why, and why it does not affect the volume results.
- **6.3 Internal checks.** Exact cost split, allocation sums to 100%, pool sweep reproduces the base, tests.

## Chapter 7. Discussion (about 2,200 words)

- **7.1 Volume setting.** What threshold X and the conditional queue result mean for TenneT's volume.
- **7.2 Auction design.** Pay-as-clear and the price effect, caps, sloped demand, pay-as-bid as a lower bound.
- **7.3 Tariff design.** Planned windows against cost-reflective scarcity, and which lever pays.
- **7.4 The public debate.** The MVZ demand critique, the cabinet cost range, the Belgian experience, PJM.
- **7.5 Limitations.** Working assumptions that move results most, own supply curve, no cross-border participation, copper-plate combined scarcity without storage depletion, unpublished tariff weights, data-centre and ICT split, the reliability standard, the first auction at T-1.5.
- **7.6 Sensitivity summary.** Tornado chart of the headline euros per household against all working assumptions.

## Chapter 8. Conclusions and recommendations (about 1,200 words)

- **8.1 Answers.** One per research question, with numbers, ranges and tiers.
- **8.2 Recommendations.** For TenneT, ACM and the ministry, each traced to a result.
- **8.3 Future work.** Forecast track record, probabilistic supply curve, large users paying on contracted capacity, cross-border participation, the reliability standard, the same lens on industry and hydrogen demand.

## References

APA style, author-date in the text. Every entry has a URL and an access date. Only sources listed in `DATA_SOURCES.md` or otherwise verified. Literature that cannot be verified is left out.

## Appendices

- **A.** Full assumption register.
- **B.** Equations and derivations in detail (calibration of the Beta mean, ramp rate, exact cost split, newsvendor fractile, LOLP weight).
- **C.** Extra sensitivity tables (all demand sweeps, design and cap grid, connection and ICT sweeps, mothball sweep, archetypes under every rule).
- **D.** The dashboard: screenshots and a guide to each page.
- **E.** Code structure, how to rerun, and the test list.
- **F.** The October 2026 MVZ correction and how it was handled.

---

## List of figures (all new, Plotly-matched colours, made by `report/make_figures.py` from `results/`)

1. Method chain from demand draws to euros per household (Ch. 4)
2. Data-centre demand fan 2025 to 2030 with MVZ paths and CBS actuals, growth basis (Ch. 5.1)
3. Same fan on the level basis (Ch. 5.1)
4. New load needed by 2030 against visible routes (Ch. 5.1)
5. Contracted-pool sensitivity: 2030 growth by pool size against MVZ needs (Ch. 5.1)
6. Lead-time scan: 2030 P50 against mean lead time outside congested areas, with the MVZ low break-even (Ch. 5.1)
7. Open-queue sweep, 2030 to 2035 (Ch. 5.1)
8. Distribution of the gap to MVZ high, DY2029-30 (Ch. 5.2)
9. Dutch need against extra data-centre load, coordinated and only NL, with the X band (Ch. 5.2)
10. Threshold X by ICT share and pool size (Ch. 5.2)
11. Supply curve with own-need and MVZ-high volumes, price and volume rectangles (Ch. 5.3)
12. Over-forecast cost by design, split into volume and price (Ch. 5.3)
13. Connection sweep: over-forecast cost against extra load, showing the cliff (Ch. 5.3)
14. Demand-curve width sweep (Ch. 5.3)
15. Procurement policies: expected cost and shortfall (Ch. 5.4)
16. Scarcity timing: hour-of-day weight, NL single node against combined region (Ch. 5.5)
17. Group shares under every allocation rule (Ch. 5.5)
18. Euros per archetype under each rule (Ch. 5.5)
19. Lever savings and the bootstrap ranking (Ch. 5.5)
20. Euros per household decomposition, waterfall (Ch. 5.6)
21. Tornado chart of the headline against working assumptions (Ch. 7.6)
22. to 27. Dashboard screenshots (Appendix D)

## List of tables (main text)

Research questions and sub-questions, robustness tiers, source register, assumption register summary, model growth against MVZ, MW needed by 2030, pool sweep, coordinated and only-NL needs, threshold X, question 5, supply-curve blocks, designs, policies, group shares, archetypes, headline decomposition, validation, sensitivity ranking.

## Build plan

- Markdown in `report/report.md`, figures in `report/figures/`, built with Pandoc to LaTeX and XeLaTeX (MiKTeX is installed). Pandoc is not installed yet: we would add it with `pip install pypandoc-binary` (about 30 MB).
- Numbered equations and figure and table cross-references use raw LaTeX labels inside the Markdown, so no extra Pandoc filter is needed.
- `report/build.py` makes the figures and the PDF in one command. It is committed.

## Before drafting, three points for you

1. **Dashboard figures against `headline.csv`.** The dashboard's default (sloped demand curve) gives EUR 540 M and EUR 17.2 per household. `headline.csv` uses the stepped design (EUR 532 M, EUR 16.9). The report will lead with the dashboard default and show the stepped design beside it, so the numbers match what readers see.
2. **Literature we cannot reach.** Wilson (2020) and the PJM market monitor reports are not in the repository. We will try to verify them online before citing. If they cannot be verified, Section 2.3 keeps only what can.
3. **Names.** The report cites Joost Greunsven's public interview as a source ("Greunsven, 2026, in Solar Magazine"). It does not mention the call or the vacancy text.

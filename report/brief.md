---
title: "Data-centre demand and the Dutch capacity mechanism"
subtitle: "A two-page brief for market design"
author: "Mukunda Badarinath, MSc Sustainable Energy Technology (TU Delft). December 2026. Public data only."
documentclass: article
classoption: [10pt, a4paper]
geometry: "margin=1.7cm"
linestretch: 1.0
colorlinks: true
urlcolor: blue
header-includes:
  - \usepackage{graphicx}
  - \usepackage{float}
  - \usepackage{caption}
  - \captionsetup{font=small,labelfont=bf}
  - \usepackage{titling}
  - \setlength{\droptitle}{-2.2cm}
  - \pretitle{\begin{center}\Large\bfseries}
  - \posttitle{\end{center}\vspace{-0.6em}}
  - \preauthor{\begin{center}\small}
  - \postauthor{\end{center}\vspace{-1.2em}}
  - \predate{}
  - \postdate{}
  - \usepackage{etoolbox}
  - \AtBeginEnvironment{longtable}{\small}
  - \setlength{\parskip}{0.35em}
  - \setlength{\parindent}{0pt}
---

**The question.** TenneT's Monitor Voorzieningszekerheid 2026 (MVZ 2026) has Dutch data-centre use rising from 8.5 TWh in 2025 to 20.0 TWh in 2030 in the high scenario. Statistics Netherlands (CBS) measured 5.7 TWh in 2025. We ask what that uncertainty means for the volume, the cost and the household bill of the first capacity auction, for delivery year 2029-30. Every number traces to a public source or to a results file in the repository. Our demand model produces 10,000 Monte Carlo draws of data-centre demand ("draws"). Every euro range runs from our default bid rule (first) to a rule calibrated to Belgian Y-4 bids (second), so a range can fall. The design already protects consumers well. The study shows where the remaining choices lie.

**1. A trigger to watch (Robust).** In TenneT's coordinated run the Dutch need of 0.4 GW returns only when CBS-measured data-centre use passes about **10.8 to 13.7 TWh in 2030**, against **5.7 TWh today**. The lower end applies if a quarter of MVZ's 'Datacenters & ICT' growth is ICT rather than data centres. The trigger rests only on TenneT's runs and the identity below. Our bottom-up model puts 2030 use at 9.4 TWh on the routes visible in public data (Figure 2). On our model as published the Dutch need stays at zero if none of that category is ICT, and returns in only 6% of draws if a quarter is. A back-test against CBS shows that the model runs low. Corrected for that error, the need probably returns if a quarter of the category is ICT (70% of draws in 2030) and rarely if none is (4%). The split of that category is the input that decides it, and TenneT holds it. So the trigger, not our forecast, is the number to track each year.

**2. The identity holds in TenneT's model (Robust).** One MW of flat load needs exactly one MW of perfectly firm capacity, under transfer limits and under flow-based coupling, because the network sees a zone only through its net position. So the identity moves TenneT's published needs with any demand level. In the only-NL run the need for the delivery year falls from 3.64 GW at MVZ high to 2.79 GW at our median draw.

**3. Forecast error under a CISAF-compliant auction (Range).** The Commission's target model sets the main auction at 75% to 90% of the target demand (CISAF, C/2025/3602, Annex I, criterion 10), so a T-1 auction is part of any compliant design. Ninety percent of MVZ high is 13.78 GW, below the median need of our draws (14.46 GW, both target volumes for delivery year 2029-30). So the T-1 share already absorbs most of the forecast error. What remains is the demand the T-1 top-up is sized to.

\begin{figure}[H]
\centering
\includegraphics[width=0.74\textwidth]{figures/fig_5_9_cisaf.png}
\caption{Expected cost of compliant policies against the 100\%-at-T-4 reference. Bars: default bid rule. Diamonds: Belgian-calibrated rule. EUR M a year, sloped demand curve, every policy meets the 4-hour standard in all draws.}
\end{figure}

| EUR M a year | Coordinated | Only NL |
|:----------------------------------------|:------------------------------------|:--------|
| Compliant baseline: 90% of MVZ high at T-4, T-1 top-up to MVZ high | 359 to 498, more if pivotal T-1 owners bid up (365 to 383 default, 506 to 525 Belgian) | 672 |
| Saving from sizing the T-1 top-up to the evidence, equal reliability | **34 to 31** | **53** |
| Same, if pivotal T-1 owners clear at net CONE (across plant lists) | 41 to 58 default, 39 to 57 Belgian | 53 |
| Reference only: over-forecast cost of 100% at T-4 (not compliant) | 195 to 53 | 242 |

*Why forecast error can be expensive.* Under pay-as-clear a forecast error lifts the clearing price on every MW when it crosses a step in the supply curve. The share of the cost that is price is $s/(s+f)$: the relative price step against the relative volume error. On the 100%-at-T-4 reference that is 91% to 46%. The band keeps that cost small.

*Market power at T-1 (Conditional).* With 24 Dutch gas plants assigned to their owners, an owner is pivotal at T-1 in 22% to 81% of coordinated draws when the top-up is sized to MVZ high, depending on which uncertain Engie plants are in service. Sized to the evidence, in at most 9%. Belgian Y-1 prices have stayed below Y-4 prices (14.0 against 18.1 to 27.3 kEUR/MW a year), partial evidence that units have not held back from Y-4 there.

**4. Policy options for data-centre load (Exploratory).** *Own firm capacity*, as Ireland's CRU now requires, lowers consumer cost by EUR 41 to 48 M against the compliant baseline, mostly because TenneT stops buying for forecast load. Data centres bear EUR 12 M. Against a top-up already sized to the evidence, it saves only EUR 2 to 12 M of system cost, because the coordinated need is zero on our model up to the trigger. That changes if the ICT share and the back-test correction bring the need back. It then cuts consumer cost by EUR 7 to 21 M and changes system cost by EUR +8 to -6 M, roughly breaking even. *The existing time-duration-linked transport right* (Staatscourant 2024, 23594) curtails up to about 1,310 hours a year and breaks even at a value of lost computing of EUR 46 per MWh, so it is no adequacy product. *An adequacy-only interruptible contract*, curtailed in about 4 scarcity hours a year, breaks even at EUR 13,800 to 14,700 per MWh. It does not exist in the Netherlands today. *A charge on queue holders*, as in Spain, cleans the queue but changes the over-forecast cost by only EUR 20 to 21 M, because the auction is sized on MVZ, not on the queue. Counting backup gensets as capacity needs a permit change under Bal article 4.54.

**5. Who pays (Range).** Households use 23% of electricity and would pay 27% under the planned tariff windows and 33% under a cost-reflective scarcity rule. On the compliant baseline the average household pays **EUR 11.4 to 15.8 a year** excluding VAT (EUR 21.4 in the only-NL case). The scarcity rule moves an all-electric renter's bill by EUR 7.7 to 10.7, more than anyone's battery does. A home battery saves its owner EUR 3.0 to 4.2 a year under the planned windows, smart EV charging EUR 0.2 to 0.3.

**Choices that remain.**

1. Track CBS data-centre use against the 10.8 to 13.7 TWh trigger every year.
2. Publish which TenneT run sizes the first auction. The only-NL run raises the household bill by a third to nearly double.
3. Size the T-1 top-up to the evidence, let new batteries and demand response bid at T-1, and put an offer obligation on existing units at T-1.
4. Design an adequacy-only interruptible contract before asking data centres for their own firm capacity.
5. Choose the scarcity definition before the tariff weights.
6. Open question: the data-centre share of MVZ's 'Datacenters & ICT' category. It decides whether the Dutch need returns, and TenneT holds it.

\begin{figure}[H]
\centering
\includegraphics[width=\textwidth]{figures/fig_brief_trigger.png}
\caption{The trigger to watch. CBS-measured data-centre use 2018 to 2025, our model's P50 and P10 to P90 on visible routes, the back-test-corrected 2030 band, the 2030 trigger band from TenneT's coordinated run, and MVZ high as growth on the CBS 2025 base. TWh a year.}
\end{figure}

\vfill

\small Version v3, 2 December 2026. Report, code and data: [github.com/Mukunda0720/nl-capacity-mechanism](https://github.com/Mukunda0720/nl-capacity-mechanism). Dashboard: [nl-capacity-mechanism.streamlit.app](https://nl-capacity-mechanism.streamlit.app). The cost results rest on a public supply curve and are exploratory. Contact: Mukunda Badarinath, [LinkedIn](https://www.linkedin.com/in/mukunda-badarinath-79b282213). Comments welcome.

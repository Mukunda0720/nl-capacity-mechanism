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

**The question.** TenneT's Monitor Voorzieningszekerheid 2026 (MVZ 2026) has Dutch data-centre use rising from 8.5 TWh in 2025 to 20.0 TWh in 2030 in the high scenario. Statistics Netherlands (CBS) measured 5.7 TWh in 2025. We ask what that uncertainty means for the volume, the cost and the household bill of the first capacity auction, for delivery year 2029-30. Every number traces to a public source or to a results file in the repository. Our demand model produces 10,000 Monte Carlo draws of data-centre demand ("draws"). Costs follow the design direction that TenneT, the ministry and ACM published in July 2026. Its ranges run from the lowest to the highest combination of bid rule (our default or one calibrated to Belgian Y-4 bids) and bidding (cost-based or raised). Pay-as-clear reference ranges run from our default rule (first) to the Belgian-calibrated rule (second), so they can fall. The design already protects consumers well. The study shows where the remaining choices lie.

**1. A trigger to watch (Robust).** In TenneT's coordinated run the Dutch need of 0.4 GW returns only when CBS-measured data-centre use passes about **10.8 to 13.7 TWh in 2030**, against **5.7 TWh today**. The lower end applies if a quarter of MVZ's 'Datacenters & ICT' growth is ICT rather than data centres. The trigger rests only on TenneT's runs and the identity below. Our bottom-up model puts 2030 use at 9.4 TWh on the routes visible in public data (Figure 1). On our model as published the Dutch need stays at zero if none of that category is ICT, and returns in only 6% of draws if a quarter is. A back-test against CBS shows that the model runs low. Corrected for that error, the need probably returns if a quarter of the category is ICT (70% of draws in 2030) and rarely if none is (4%). The split of that category decides it. If a split of this category is published, it would settle the question. So the trigger, not our forecast, is the number to track each year.

**2. The identity holds in TenneT's model (Robust).** One MW of flat load needs exactly one MW of perfectly firm capacity, under transfer limits and under flow-based coupling, because the network sees a zone only through its net position. So the identity moves TenneT's published needs with any demand level. In the only-NL run the need for the delivery year falls from 3.64 GW at MVZ high to 2.79 GW at our median draw.

**3. The design direction for 2029-30 (Range).** The design direction (TenneT, High-level design CRM, July 2026) pays as bid, with an intermediate price cap (IPC) for existing units and an exemption above it on proven missing money, and buys the whole volume for the first three delivery years one year ahead (Y-1). We model 2029-30 that way, with an IPC of 30 kEUR/MW a year (a working value, swept at 25) and bids from cost-based to raised towards the expected marginal price.

| EUR M a year | Coordinated | Only NL |
|:----------------------------------------|:------------------------------------|:--------|
| Cost bought for MVZ high, cost-based to raised bids | 224 to 450 | 357 to 583 |
| Saving from sizing the Y-1 volume to the evidence | **25 to 128** | **50** |
| Same, with an IPC of 25 | 25 to 56 | 50 |
| Largest owner's mark-up above cost-based bids, with the IPC (without) | 16 to 53 (91 to 186) | 16 to 53 (113 to 209) |
| Payback on generation, strike 500 EUR/MWh, bids held fixed | 201 to 249 | 245 to 293 |
| Reference only: over-forecast cost of 100% at T-4, pay-as-clear | 189 to 52 | 237 |

*Why forecast error can be expensive.* When a forecast error crosses a step in the supply curve it lifts the price on every MW. The share of the cost that is price is $s/(s+f)$: the relative price step against the relative volume error. On the pay-as-clear reference that is 90% to 45%. Most is a transfer to MW bought anyway, about 0.7 to 6 euros per euro of extra capacity: who pays, not reliability. At the published VoLL the extra MW are worth six to seven times their cost. Pay-as-bid with cost-based bids removes most of the transfer. Raised bids bring part of it back, because closing gas that is exempt from the IPC sets the price others bid towards. That is where the EUR 128 M comes from.

*Market power and payback.* With the whole volume at Y-1 the largest owner (RWE, or EP Netherlands on confirmed plants only) is pivotal in every draw (Conditional). The IPC, not competition, bounds the mark-up. A payback obligation on generation (Exploratory) returns most of the payment with bids held fixed, but bidders would add the expected payback to their bids. Cross-border participation is out of scope, as a derogation is planned.

**4. Policy options for data-centre load (Exploratory).** We test these on the design for later delivery years (75% to 90% at Y-4, from 2032-33). *Own firm capacity*, as Ireland's CRU now requires, lowers consumer cost by EUR 40 to 47 M against the compliant baseline, mostly because TenneT stops buying for forecast load. Data centres bear EUR 12 M. Against a top-up already sized to the evidence, it saves only EUR 2 to 12 M of system cost, because the coordinated need is zero on our model up to the trigger. That changes if the ICT share and the back-test correction bring the need back. It then cuts consumer cost by EUR 7 to 16 M and changes system cost by EUR +8 to -1 M, roughly breaking even. *The existing time-duration-linked transport right* (Staatscourant 2024, 23594) curtails up to about 1,310 hours a year and breaks even at a value of lost computing of EUR 46 per MWh, so it is no adequacy product. *An adequacy-only interruptible contract*, curtailed in about 4 scarcity hours a year, breaks even at EUR 13,800 to 14,700 per MWh. It does not exist in the Netherlands today. *A charge on queue holders*, as in Spain, cleans the queue but changes the over-forecast cost by only EUR 21 M, because the auction is sized on MVZ, not on the queue. Counting backup gensets as capacity needs a permit change under Bal article 4.54.

**5. Who pays (Range).** The planned rule puts at least 90% of the cost on the scarcest 1% to 5% of hours. With no price series for 2029-30, we use the loss-of-load weight of the combined region as the closest proxy. Households use 23% of electricity and would pay 32%, or 27% if small users pay through ACM's tariff windows. Under the design direction the average household pays **EUR 8.4 to 16.8 a year** excluding VAT (EUR 13.3 to 21.7 in the only-NL case). The rule moves an all-electric renter's bill by EUR 4.4 to 8.8 against a charge per kWh. A home battery saves its owner EUR 3.1 to 6.3 a year and smart EV charging EUR 2.3 to 4.6, so the planned rule rewards household flexibility. Under the ACM windows smart charging would earn EUR 0.1 to 0.2.

**Questions the analysis raises.**

1. How close is CBS data-centre use to the 10.8 to 13.7 TWh trigger each year?
2. Which run sizes the first volume? The only-NL run raises the household bill by about 30% to 60%.
3. Could the Y-1 volume for 2029-30 be sized to the evidence rather than to MVZ high?
4. Where will the IPC be set, now that it bounds both raised bids and market power at Y-1?
5. Will small users pay on the scarcest hours or through the ACM windows?
6. What share of MVZ's 'Datacenters & ICT' category is data centres? It decides whether the Dutch need returns. If a split of this category is published, it would settle the question.

\begin{figure}[H]
\centering
\includegraphics[width=\textwidth]{figures/fig_brief_trigger.png}
\caption{The trigger to watch. CBS-measured data-centre use 2018 to 2025, our model's P50 and P10 to P90 on visible routes, the back-test-corrected 2030 band, the 2030 trigger band from TenneT's coordinated run, and MVZ high as growth on the CBS 2025 base. TWh a year.}
\end{figure}

\vfill

\small Version v3.1, 4 December 2026. Report, code and data: [github.com/Mukunda0720/nl-capacity-mechanism](https://github.com/Mukunda0720/nl-capacity-mechanism). Dashboard: [nl-capacity-mechanism.streamlit.app](https://nl-capacity-mechanism.streamlit.app). The cost results rest on a public supply curve and are exploratory. Contact: Mukunda Badarinath, [LinkedIn](https://www.linkedin.com/in/mukunda-badarinath-79b282213). Comments welcome.

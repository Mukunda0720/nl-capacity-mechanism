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

**The question.** TenneT's Monitor Voorzieningszekerheid 2026 (MVZ 2026) has Dutch data-centre use rising from 8.5 TWh in 2025 to 20.0 TWh in 2030 in the high scenario. Statistics Netherlands (CBS) measured 5.7 TWh in 2025. We ask what that uncertainty means for the volume, the cost and the household bill of the first capacity auction, for delivery year 2029-30. Every number traces to a public source or to a results file in the repository. Our demand model produces 10,000 Monte Carlo draws of data-centre demand ("draws"). Costs are for 2029-30 with the whole volume bought one year ahead (Y-1), as in the published design direction, and compare its pay-as-bid rule like for like with pay-as-cleared. Pay-as-bid ranges run from the lowest to the highest combination of bid rule (our default or one calibrated to Belgian Y-4 bids) and bidding (cost-based or shaded towards the expected clearing price). The study shows where the remaining choices lie.

**1. A trigger to watch (Robust).** In TenneT's coordinated run the Dutch need of 0.4 GW returns only when CBS-measured data-centre use passes about **10.8 to 13.7 TWh in 2030**, against **5.7 TWh today**. The lower end applies if a quarter of MVZ's 'Datacenters & ICT' growth is ICT rather than data centres. The trigger rests only on TenneT's runs and the identity below. Our bottom-up model puts 2030 use at 9.4 TWh on the routes visible in public data (Figure 1). On our model as published the Dutch need stays at zero if none of that category is ICT, and returns in only 6% of draws if a quarter is. A back-test against CBS shows that the model runs low. Corrected for that error, the need probably returns if a quarter of the category is ICT (70% of draws in 2030) and rarely if none is (4%). The split of that category decides it. If a split of this category is published, it would settle the question. So the trigger, not our forecast, is the number to track each year.

**2. The identity holds in TenneT's model (Robust).** One MW of flat load needs exactly one MW of perfectly firm capacity, under transfer limits and under flow-based coupling, because the network sees a zone only through its net position. So the identity moves TenneT's published needs with any demand level. In the only-NL run the need for the delivery year falls from 3.64 GW at MVZ high to 2.79 GW at our median draw.

**3. The pricing rule, like for like (Range).** Pay-as-bid is the published design direction (TenneT, 6 July 2026), with an intermediate price cap (IPC) for existing units and an exemption above it. Pay-as-cleared is the CISAF fast-track design and the position argued by Energie-Nederland. The rule is still in the design phase: Energie-Nederland held a pay-as-cleared workshop at TenneT's technical sounding board of 18 November 2026, and design notes are planned for 31 March 2027. Both columns below use the same volumes, all bought at Y-1, the same IPC of 30 kEUR/MW a year (a working value), the same exemption for closing units and the same demand curve.

| EUR M a year | Pay-as-bid (published design direction) | Pay-as-cleared (CISAF fast track, Energie-Nederland) |
|:----------------------------------------|:------------------------------------|:--------|
| Coordinated, bought for MVZ high | 224 to 450 | 514 |
| Only NL, bought for MVZ high | 357 to 583 | 1,086 |
| Saving from sizing the Y-1 volume to the evidence, coordinated | **25 to 128** | **56 to 196** |
| Household bill a year, coordinated, planned rule (EUR) | 8.4 to 16.8 | 19.2 |

*The stake in the pricing decision.* Pay-as-cleared less pay-as-bid is EUR 198 to 290 M a year with cost-based bids and EUR 64 to 69 M with fully shaded bids in the coordinated case. Most of the pay-as-bid range is the shading assumption: shading moves the cost by EUR 134 to 222 M, the bid rule by EUR 5 to 92 M. With full shading the two designs cost about the same, and what is left is the IPC holding shaded bids below the price that exempt closing gas sets. In the only-NL case the stake stays above EUR 500 M, because new resources set the clearing price at net CONE.

*Why forecast error can be expensive.* When a forecast error crosses a step in the supply curve it lifts the price on every MW. The share of the cost that is price is $s/(s+f)$: the relative price step against the relative volume error. Under pay-as-cleared the whole step is paid on capacity that would be bought anyway, a transfer rather than extra reliability. Under pay-as-bid shading brings part of it back.

*Market power (Conditional).* With the whole volume at Y-1 the largest owner (RWE, or EP Netherlands on confirmed plants only) is pivotal in every draw. Under pay-as-bid the IPC bounds its mark-up to EUR 16 to 53 M above cost-based bids (91 to 209 without it). Cross-border participation is out of scope.

**4. Policy options for data-centre load (Exploratory).** We test these on the design for later delivery years (75% to 90% at Y-4, from 2032-33). *Own firm capacity*, as Ireland's CRU now requires, lowers consumer cost by EUR 40 to 47 M against the compliant baseline, mostly because TenneT stops buying for forecast load. Data centres bear EUR 12 M. Against a top-up already sized to the evidence, it saves only EUR 2 to 12 M of system cost, because the coordinated need is zero on our model up to the trigger. That changes if the ICT share and the back-test correction bring the need back. It then cuts consumer cost by EUR 7 to 16 M and changes system cost by EUR +8 to -1 M, roughly breaking even. *The existing time-duration-linked transport right* (Staatscourant 2024, 23594) curtails up to about 1,310 hours a year and breaks even at a value of lost computing of EUR 46 per MWh, so it is no adequacy product. *An adequacy-only interruptible contract*, curtailed in about 4 scarcity hours a year, breaks even at EUR 13,800 to 14,700 per MWh. It does not exist in the Netherlands today. *A charge on queue holders*, as in Spain, cleans the queue but changes the over-forecast cost by only EUR 21 M, because the auction is sized on MVZ, not on the queue. Counting backup gensets as capacity needs a permit change under Bal article 4.54.

**5. Who pays (Range).** The planned rule puts at least 90% of the cost on the scarcest 1% to 5% of hours. With no price series for 2029-30, we use the loss-of-load weight of the combined region as the closest proxy. Households use 23% of electricity and would pay 32%, or 27% if small users pay through ACM's tariff windows. The average household pays **EUR 8.4 to 16.8 a year** excluding VAT under pay-as-bid and EUR 19.2 under pay-as-cleared (EUR 13.3 to 21.7 and 40.5 in the only-NL case). The rule moves an all-electric renter's bill by EUR 4.4 to 8.8 against a charge per kWh. A home battery saves its owner EUR 3.1 to 6.3 a year and smart EV charging EUR 2.3 to 4.6, so the planned rule rewards household flexibility. Under the ACM windows smart charging would earn EUR 0.1 to 0.2.

**Questions the analysis raises.**

1. How far would bids shade under pay-as-bid? That decides whether the pricing rule is worth EUR 64 M or EUR 290 M a year.
2. How close is CBS data-centre use to the 10.8 to 13.7 TWh trigger each year?
3. Which run sizes the first volume? The only-NL run raises the household bill by about 30% to 60%.
4. Could the Y-1 volume for 2029-30 be sized to the evidence rather than to MVZ high?
5. Will small users pay on the scarcest hours or through the ACM windows?
6. What share of MVZ's 'Datacenters & ICT' category is data centres? It decides whether the Dutch need returns. If a split of this category is published, it would settle the question.

\begin{figure}[H]
\centering
\includegraphics[width=\textwidth]{figures/fig_brief_trigger.png}
\caption{The trigger to watch. CBS-measured data-centre use 2018 to 2025, our model's P50 and P10 to P90 on visible routes, the back-test-corrected 2030 band, the 2030 trigger band from TenneT's coordinated run, and MVZ high as growth on the CBS 2025 base. TWh a year.}
\end{figure}

\vfill

\small Version v3.1, 4 December 2026. Report, code and data: [github.com/Mukunda0720/nl-capacity-mechanism](https://github.com/Mukunda0720/nl-capacity-mechanism). Dashboard: [nl-capacity-mechanism.streamlit.app](https://nl-capacity-mechanism.streamlit.app). The cost results rest on a public supply curve and are exploratory. Contact: Mukunda Badarinath, [LinkedIn](https://www.linkedin.com/in/mukunda-badarinath-79b282213). Comments welcome.

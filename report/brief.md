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

**The question.** TenneT's Monitor Voorzieningszekerheid 2026 (MVZ 2026) has Dutch data-centre use rising from 8.5 TWh in 2025 to 20.0 TWh in 2030 in the high scenario. Statistics Netherlands (CBS) measured 5.7 TWh in 2025. We ask what that uncertainty means for the volume, the cost and the household bill of the first capacity auction, for delivery year 2029-30. Every number traces to a public source or to a results file in the repository. Every euro figure runs from our default bid rule to a rule calibrated to Belgian Y-4 bids. The design already protects consumers well. The study shows where the remaining choices lie.

**1. A trigger to watch (Robust).** In TenneT's coordinated run the Dutch need of 0.4 GW returns only when CBS-measured data-centre use passes about **10.8 to 13.7 TWh in 2030**, against **5.7 TWh today**. The lower end applies if a quarter of MVZ's 'Datacenters & ICT' growth is not data centres. The trigger rests only on TenneT's runs and the identity below. Our bottom-up model puts 2030 use at 9.4 TWh on the routes visible in public data. A back-test against CBS shows that the model runs low, and corrected for that error its median is 11.7 TWh, inside the band. So the trigger, not our forecast, is the number to track each year.

**2. The identity holds in TenneT's model (Robust).** One MW of flat load needs exactly one MW of perfectly firm capacity. The proof holds for any adequacy model with transfer limits and with flow-based coupling, because the network sees a zone only through its net position. A three-zone check under both schemes agrees to rounding. TenneT's added capacity is perfectly firm by definition, so the identity moves TenneT's published needs with any demand level. In the only-NL run the need for the delivery year falls from 3.64 GW at MVZ high to 2.79 GW at our median draw.

**3. Forecast error under a CISAF-compliant auction (Range).** The Commission's target model sets the main auction at 75% to 90% of the target demand, four to six years ahead (CISAF, C/2025/3602, Annex I, criterion 10). A T-1 auction is therefore part of any compliant design. Ninety percent of MVZ high is 13.78 GW, below the median need of our draws (14.46 GW). So the T-1 share already absorbs most of the forecast error. What remains is the demand the T-1 top-up is sized to.

\begin{figure}[H]
\centering
\includegraphics[width=0.86\textwidth]{figures/fig_5_9_cisaf.png}
\caption{Expected cost of compliant policies against the 100\%-at-T-4 reference. Bars: default bid rule. Diamonds: Belgian-calibrated rule. EUR M a year, sloped demand curve, every policy meets the 4-hour standard in all draws.}
\end{figure}

| EUR M a year | Coordinated | Only NL |
|--------------------------------------------------------------------|-------------|-------------|
| Compliant baseline: 90% of MVZ high at T-4, T-1 top-up to MVZ high | 359 to 498 | 672 |
| Saving from sizing the T-1 top-up to the evidence, equal reliability | **31 to 34** | **53** |
| Same, if pivotal T-1 owners clear at net CONE | 39 to 58 | 53 |
| Reference only: over-forecast cost of 100% at T-4 (not compliant) | 53 to 195 | 242 |

*Why forecast error can be expensive.* Under pay-as-clear a forecast error lifts the clearing price on every MW when it crosses a step in the supply curve, such as the step from existing gas to closing gas. The share of the cost that is price is $s/(s+f)$: the relative price step against the relative volume error. On the 100%-at-T-4 reference that is 46% to 91%. The band is what keeps that cost small.

*Market power at T-1 (Conditional).* With 24 Dutch gas plants assigned to their current owners and 2,000 random merit orders, an owner is pivotal at T-1 in 22% to 81% of coordinated draws when the top-up is sized to MVZ high, depending on which uncertain Engie plants are in service. Sized to the evidence, T-1 buys less and an owner is pivotal in at most 9%. Existing units could also hold back from T-4 to sell at T-1. Belgian Y-1 prices have stayed below Y-4 prices (14.0 against 18.1 to 27.3 kEUR/MW a year), which is partial evidence that this has not happened there.

**4. Policy options for data-centre load (Exploratory).** *Own firm capacity*, as Ireland's CRU now requires, lowers consumer cost by EUR 41 to 48 M against the compliant baseline, but data centres bear EUR 12 M, and against a top-up sized to the evidence system cost falls by only EUR 2 to 12 M. In a coordinated Netherlands the Dutch need is zero up to the trigger, so own firm capacity buys MW the system does not need. *The existing time-duration-linked transport right* (Staatscourant 2024, 23594) is a congestion product with up to about 1,310 curtailed hours a year. Its break-even value of lost computing is EUR 46 per MWh, so it is no adequacy product. *An adequacy-only interruptible contract*, curtailed only in about 4 scarcity hours a year, breaks even at EUR 13,800 to 14,700 per MWh. It does not exist in the Netherlands today and is the missing product. *A charge on queue holders*, as in Spain, cleans the queue but barely changes the over-forecast cost (by EUR 20 to 21 M at an Ohio-level exit), because the auction is sized on MVZ, not on the queue. Backup gensets keep their emission exemption under Bal article 4.54 only as emergency units running under 500 hours a year.

**5. Who pays (Range).** Households use 23% of electricity and would pay 27% under the planned tariff windows and 33% under a cost-reflective scarcity rule. On the compliant baseline the average household pays **EUR 11.4 to 15.8 a year** excluding VAT (EUR 21.4 in the only-NL case). The scarcity rule moves an all-electric renter's bill by EUR 7.7 to 10.7, more than anyone's battery does. A home battery saves its owner EUR 3.0 to 4.2 a year under the planned windows, smart EV charging EUR 0.2 to 0.3.

**Choices that remain.**

1. Track CBS data-centre use against the 10.8 to 13.7 TWh trigger every year.
2. Publish which TenneT run sizes the first auction. The only-NL run raises the household bill by a third to nearly double.
3. Size the T-1 top-up to the evidence, let new batteries and demand response bid at T-1, and put an offer obligation on existing units at T-1.
4. Design an adequacy-only interruptible contract before asking data centres for their own firm capacity.
5. Choose the scarcity definition before the tariff weights.

*Full report, code and dashboard:* github.com/Mukunda0720/nl-capacity-mechanism and nl-capacity-mechanism.streamlit.app. The cost results rest on a public supply curve and are exploratory. Comments welcome.

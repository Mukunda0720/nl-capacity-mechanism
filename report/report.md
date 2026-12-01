---
title: "Sizing and sharing the Dutch capacity mechanism"
subtitle: "Data-centre demand uncertainty, auction design and who pays"
author: "Mukunda Badarinath, MSc Sustainable Energy Technology (TU Delft)"
date: "December 2026"
documentclass: report
classoption: [11pt, a4paper, oneside]
geometry: "margin=2.5cm"
linestretch: 1.15
numbersections: true
toc-depth: 2
colorlinks: true
linkcolor: blue
urlcolor: blue
header-includes:
  - \usepackage{amsmath}
  - \usepackage{graphicx}
  - \usepackage{xurl}
  - \usepackage{etoolbox}
  - \AtBeginEnvironment{longtable}{\small}
  - \usepackage{float}
  - \usepackage{placeins}
  - \usepackage{caption}
  - \captionsetup{font=small,labelfont=bf,width=0.95\textwidth}
  - \usepackage{titlesec}
  - \titleformat{\chapter}[hang]{\normalfont\huge\bfseries}{\thechapter}{0.8em}{}
  - \titlespacing*{\chapter}{0pt}{-10pt}{18pt}
  - \renewcommand{\arraystretch}{1.15}
---

\begin{center}
\emph{Independent study using public data only.}

Repository: \url{https://github.com/Mukunda0720/nl-capacity-mechanism}

Dashboard: \url{https://nl-capacity-mechanism.streamlit.app}
\end{center}

\pagenumbering{roman}

# Abstract {-}

The Netherlands plans a capacity mechanism, with a first auction in 2028 for delivery year 2029-30. Its volume rests on TenneT's Monitor Voorzieningszekerheid 2026 (MVZ 2026), in which data-centre electricity use more than doubles by 2030. We ask how the uncertainty in that demand carries through to the volume, the cost and the household bill. We build a bottom-up distribution of Dutch data-centre demand from measured use, the public queue, queue attrition, permit caps and grid-relief dates. An identity between flat load and perfectly firm capacity, which holds in any adequacy model, lets us read the Dutch capacity need of each draw from TenneT's two published runs. A public supply curve turns volumes into prices, and five allocation rules share the cost between user groups.

On the connection routes visible in public data, data-centre use reaches 9.4 TWh in 2030 (P10 to P90: 7.4 to 10.6 TWh), below both MVZ paths in every draw. The Dutch need of 0.4 GW in TenneT's coordinated run falls to zero in every draw and returns only after a further 160 to 490 MW of data-centre load. In the run in which only the Netherlands acts, the need for the delivery year falls from 3.64 GW to 2.79 GW. Buying for MVZ high in the coordinated case costs about EUR 540 M a year. Of its over-forecast part, 91% is a higher clearing price rather than extra MW. Splitting the purchase between four years and one year ahead saves about EUR 210 M a year. The average household pays about 17.2 EUR a year excluding VAT, of which 6.2 EUR pays for this phantom demand. Every scarcity rule raises the household share above its 23% share of energy, and the best household lever depends on whether scarcity is defined nationally or regionally.

# Executive summary {-}

**Why this matters.** The cabinet intends to introduce a Dutch capacity mechanism, with the cost recovered through network tariffs tied to consumption at scarcity. TenneT will size it on MVZ 2026, in which data-centre use grows from 8.5 TWh in 2025 to 20.0 TWh in 2030 in the high scenario. Statistics Netherlands measured 5.7 TWh in 2025. If the forecast is too high, consumers pay for capacity that guards against load that never arrives.

**What we did.** We drew 10,000 paths of data-centre demand from public evidence. We moved TenneT's own capacity needs with each draw through an exact identity, priced the volumes on a public supply curve under several auction designs, and shared the cost under five definitions of scarcity.

**What we found.**

- *Demand (Conditional).* On visible routes, data-centre use is 9.2 TWh in the first delivery year and 9.4 TWh in 2030, below both MVZ paths in every draw. MVZ high needs about 1,090 MW of extra new load running by 2030. MVZ low becomes plausible if regional grids connect large users within about 4.6 years.
- *Volume (Robust).* In TenneT's coordinated run the Dutch addition of 0.4 GW falls to zero in every draw. It returns after a further 160 to 490 MW of data-centre load, which we call threshold X. In the only-NL run the need falls from 3.64 GW to 2.79 GW.
- *Cost (Exploratory).* Buying for MVZ high costs about EUR 540 M a year in the coordinated case and EUR 1,117 M in the only-NL case. In the coordinated default, EUR 195 M pays for demand the draws do not show, and 91% of that is price, not volume. A T-4 and T-1 split saves about EUR 210 M a year.
- *Who pays (Range).* Households use 23% of electricity but pay 27% under the planned tariff windows and 33% under a cost-reflective rule. The average household pays 17.2 EUR a year excluding VAT, 6.2 EUR of it for phantom demand. In the only-NL case the bill doubles to 35.5 EUR.
- *Levers.* Auction design removes more than any household device: up to 9.9 EUR with pay-as-bid, 6.7 EUR with a T-4 and T-1 split and 4.8 EUR with a cap on existing units. Under the planned windows a home battery saves 4.6 EUR and smart charging 0.3 EUR. Under a regional scarcity rule smart charging saves 6.1 EUR.

**What we recommend.** Publish which TenneT run sizes the first auction, because it doubles the bill. Track new data-centre connections against threshold X every year. Buy the uncertain part at T-1 and keep the top-up to the true need. Consider a cap on existing units. Publish connection lead times outside the congested areas. Choose the scarcity definition before the tariff weights, and publish the weights early.

\tableofcontents
\listoffigures
\listoftables

# Abbreviations {-}

| Abbreviation | Meaning |
|--------------------------|--------------------------------------------------------------------------|
| ACER | European Union Agency for the Cooperation of Energy Regulators |
| ACM | Autoriteit Consument en Markt, the Dutch regulator |
| CBS | Centraal Bureau voor de Statistiek, Statistics Netherlands |
| CONE | Cost of new entry |
| CRM | Capacity remuneration mechanism (Belgium) |
| DSO | Distribution system operator |
| DSR | Demand-side response |
| DY | Delivery year |
| EENS | Expected energy not served |
| ERAA | European Resource Adequacy Assessment |
| EV | Electric vehicle |
| FOR | Forced outage rate |
| ICT | Information and communication technology |
| LOLE | Loss of load expectation |
| LOLP | Loss of load probability |
| MVZ | Monitor Voorzieningszekerheid, TenneT's adequacy monitor |
| NL | The Netherlands |
| OCGT | Open-cycle gas turbine |
| PECD | Pan-European Climate Database |
| PV | Photovoltaic (solar) |
| T-1, T-4 | Auctions one and four years ahead of delivery |
| TDTR | Time-bound transport right (tijdsduurgebonden transportrecht) |
| TSO | Transmission system operator |
| VAT | Value-added tax |
| VoLL | Value of lost load |
| WACC | Weighted average cost of capital |

# Nomenclature {-}

| Symbol | Meaning | Unit |
|----------------------------------|-------------------------------------------------|-----------------|
| $L_{25}$ | Average load of the existing fleet in 2025 | MW |
| $U_i$ | Unused contracted capacity of the existing fleet, draw $i$ | MW |
| $u_i$ | Utilisation of contracted MW at full use, draw $i$ | none |
| $G_i$ | Load still to come from the existing fleet | MW |
| $E_i(t)$ | Load of the existing fleet $t$ years after 2025 | MW |
| $k_i$ | Fill rate of the unused pool | per year |
| $g_1$ | First-year growth of the existing fleet (12%) | none |
| $p$, $p^*$ | Build chance of a queue block, realistic-chance cut | none |
| $a$, $b$, $m$ | Beta shape parameters and mean | none |
| $\delta_i$ | Yearly decay of the build chance | per year |
| $M_j$, $c_j$ | Contracted MW and connection year of block $j$ | MW, year |
| $D_i(y)$ | Data-centre use of draw $i$ in year $y$ | TWh |
| $M_H(y)$ | MVZ high data-centre level | TWh |
| $s$ | Share of MVZ "Datacenters \& ICT" growth that is ICT | none |
| $g_i$ | Gap of draw $i$ to MVZ high | GW |
| $X_i$ | Threshold X, extra load before the coordinated need returns | MW |
| $R_{\mathrm{NL}}$, $R_{\mathrm{co}}$ | Dutch need, only-NL and coordinated | GW |
| $Z_h$, $A_h$, $L_h$ | Margin, available supply and demand in hour $h$ | MW |
| $b$, $F$, $r$, $d$ | Bid, fixed cost, energy-market share, derating | kEUR/MW/yr |
| $E_{\mathrm{exist}}$ | Derated existing fleet in 2030 | GW |
| $V_i$, $V_H$ | Volume for draw $i$ and for MVZ high | GW |
| $Q$, $P$, $C$ | Cleared volume, average price, total cost | GW, kEUR/MW/yr, EUR M |
| $c_{\mathrm{short}}$, $c_{\mathrm{over}}$ | Value of a MW short, cost of a MW bought | kEUR/MW/yr |
| $Q_4$, $Y_i$ | Volume bought at T-4 and at T-1 | GW |
| $w_h$ | Scarcity weight of hour $h$ | none |
| $L_{g,h}$ | Demand of group $g$ in hour $h$ | MW |
| $S_g$ | Cost share of group $g$ | none |
| $R_h$, $K$, $\sigma$ | Combined residual load, threshold, outage spread | MW |
| $N_{\mathrm{hh}}$ | Number of households (8,474,674) | none |

\clearpage
\pagenumbering{arabic}

# Introduction

## Context

The Netherlands is about to buy electricity capacity it has never bought before. In June 2026 TenneT published the Monitor Voorzieningszekerheid 2026 (MVZ 2026). It found that the Dutch reliability standard of 4 hours of loss of load expectation (LOLE) a year is exceeded by 2030 in every scenario. In the high-demand scenario the Dutch LOLE reaches 10.8 hours in 2030, and in the low-demand scenario 7.2 hours (TenneT, 2026a). Nine days later the cabinet told parliament that it intends to introduce a market-wide capacity mechanism. It put the cost at roughly EUR 300 to 600 M a year (Ministerie van Klimaat en Groene Groei, 2026a). In November 2026 a second letter set out the design path. The first auction is planned for 2028, for delivery year 2029-30. The cost will reach end users through network tariffs, tied to their consumption at times of scarcity (Ministerie van Klimaat en Groene Groei, 2026b). Figure \ref{fig:timeline} shows these events and the other public documents this study draws on.

\begin{figure}[htbp]
\centering
\includegraphics[width=0.92\textwidth]{figures/fig_2_1_timeline.png}
\caption[Timeline of the Dutch capacity mechanism and the evidence used]{The Dutch capacity mechanism moved from diagnosis to design within five months of 2026. Dates of publication. Source: TenneT (2025a, 2026a, 2026c), Guidehouse and Frontier Economics (2026), Rechtbank Gelderland (2026), Ministerie van Klimaat en Groene Groei (2026a, 2026b), ACM (2026a), Gadget Review (2026), CBS (2026a).}
\label{fig:timeline}
\end{figure}

Three numbers decide what such a mechanism costs a Dutch household. The first is the volume, how many megawatts of firm capacity TenneT buys. The second is the price at which the auction clears. The third is the share of the total that households pay. Each of the three depends on a forecast of demand. The volume depends on it directly, because TenneT sizes the purchase so that LOLE meets the standard with the demand it expects. The price depends on it through the supply curve, because a larger purchase reaches more expensive capacity. The household share depends on it because the cost is spread by consumption in scarce hours, and the mix of users in those hours changes with demand.

Data centres are the most uncertain block of that demand. In MVZ 2026 the category "Datacenters & ICT" grows from 8.5 TWh in 2025 to 20.0 TWh in 2030 in the high scenario and to 15.9 TWh in the low scenario (TenneT, 2026b). Statistics Netherlands (CBS) measured 5.7 TWh of data-centre use in 2025, up 12% on 2024 (CBS, 2026a). About 15 GW of data-centre requests wait for a grid connection, close to one third of all demand requests in the queue (Gadget Review, 2026). Figure \ref{fig:mvzpaths} sets the MVZ paths against the CBS measurements. The gap between the two lines is the subject of this study.

\begin{figure}[htbp]
\centering
\includegraphics[width=0.85\textwidth]{figures/fig_1_1_mvz_paths.png}
\caption[MVZ 2026 data-centre paths against CBS actuals]{MVZ 2026 expects data-centre use to more than double between 2025 and 2030 in both scenarios, while CBS measured 12\% growth in 2025. The low path is the high path two years later. TWh per year. The MVZ base of 8.5 TWh covers "Datacenters \& ICT", the CBS figure covers data centres only. Source: TenneT (2026b), CBS (2026a).}
\label{fig:mvzpaths}
\end{figure}

TenneT expects data-centre demand to rise more than industrial demand, partly driven by AI. Its head of market analysis also notes that data centres run almost continuously (Solar Magazine, 2026a). The cabinet notes that the Dutch mechanism would have to buy roughly three times the Belgian volume (Ministerie van Klimaat en Groene Groei, 2026a). If the data-centre forecast behind that volume is too high, consumers pay for it. The point is not new. In the United States, consumer advocates have argued for years that the PJM capacity market buys for load forecasts that turn out too high, and that consumers pay for capacity that is never needed (Wilson, 2020, Joint Consumer Advocates, 2024).

## The problem

Volume, cost and allocation all hang on uncertain demand. If TenneT buys for MVZ high and data-centre demand arrives more slowly, consumers pay for capacity that guards against load that does not exist. We call this load "phantom demand". If TenneT buys too little and the load does arrive, LOLE exceeds the standard. The right answer depends on how likely each outcome is, on what each costs, and on how the auction turns a volume into a price.

Data centres are a good place to study this trade-off for two reasons. They are the largest single source of growth in the MVZ high scenario between 2025 and 2030. They also leave a clearer public evidence trail than most other demand. There are measured actuals (CBS), a public queue with connection dates by area (the capacity map of Netbeheer Nederland), a public record of queue attrition (TenneT's 2025 queue clean-up), permit caps (Noord-Holland) and recent court rulings. That evidence lets us build a distribution of data-centre demand from the bottom up, instead of choosing a single path.

## Research questions

The study answers three research questions and one combined question, as set in the study brief.

**RQ1 (volume).** For delivery years 2029-30, 2030, 2033 and 2035, what is the probability distribution of Dutch data-centre electricity demand, built bottom-up from queue, permit, grid-relief and actual-consumption evidence? How does it compare with the data-centre component of the MVZ 2026 scenarios, and how much firm capacity does each MW or TWh of that demand require to keep LOLE at or below 4 hours?

**RQ2 (procurement under uncertainty).** Given that distribution, what procurement volume minimises the expected cost to consumers when you weigh capacity bought for demand that does not come against shortfall costs? How much is saved by splitting purchases between a four-years-ahead (T-4) and a one-year-ahead (T-1) auction, as Belgium does?

**RQ3 (who pays).** Under the cabinet's rule (cost tied to consumption at scarcity), how is the total cost shared between households, other small users, industry and data centres under several defensible definitions of "scarcity"? What does a typical household pay, and how much less with EV smart charging, a flexible heat pump or a home battery?

**Combined.** Euros per household per year from the capacity mechanism, how much of it comes from data-centre demand that is forecast but never connects ("phantom demand"), and how much each lever removes.

Working through these questions raised sub-questions that the brief did not name but that the answers depend on. Table \ref{tab:subq} lists them.

| Question | Sub-question answered | Section |
|-----------------|--------------------------------------------------------------------|---------------|
| RQ1 | Should the model be compared with MVZ on growth since 2025 or on the level of use? | 3.11, 4.3 |
| RQ1 | How much extra data-centre load can the system take before the Dutch share of TenneT's coordinated run returns (threshold X)? | 4.3, 5.2 |
| RQ1 | Does the result change if the existing fleet holds more unused contracted capacity? | 5.1 |
| RQ2 | How much of the cost of over-forecasting is extra volume, and how much is a higher price on all volume? | 4.6, 5.3 |
| RQ2 | How much does the pricing design (stepped, sloped, pay-as-bid, caps) change that cost? | 5.3 |
| RQ2 | What does a T-4 and T-1 split save when the T-1 auction can only reach the capacity still on the system? | 4.7, 5.4 |
| RQ3 | Which hours are scarce: the Dutch single node or the combined region around it? | 4.8, 5.5 |
| RQ3 | Which household lever saves most, and is the ranking robust to the weather? | 5.5 |

Table: Sub-questions answered in this study, beyond those named in the brief. \label{tab:subq}

## Scope

We study delivery year 2029-30 on the MVZ 2030 high system. That is the first year the mechanism delivers, and the only year for which TenneT published both a coordinated run and a run in which only the Netherlands acts that remain valid after the October 2026 correction (TenneT, 2026c). Section 4.4 explains why 2033 and 2035 drop out of the volume analysis. The demand model itself runs from 2025 to 2035, so RQ1's demand distribution covers all four years.

Only data-centre demand is uncertain in this study. Weather, other demand, imports and the rest of the fleet stay at their MVZ 2026 values. This is a deliberate choice. It isolates the effect of the most uncertain input, and it lets every result be traced back to TenneT's published runs.

This is not an adequacy model to rival TenneT's. TenneT runs a coupled European market model over 36 weather years and 10 outage draws. We built a single-node model as a check and found that it cannot reproduce TenneT's sensitivity to the margin (Section 4.5). We therefore take volumes from TenneT's own runs and use our model only for the timing of scarcity. All data are public. No source behind a login was used.

## Contribution

The study adds five pieces of public evidence.

1. A bottom-up probability distribution of Dutch data-centre demand to 2035, built from measured use, the public connection queue, the 2025 queue clean-up, permit caps and grid-relief dates. Every input without a public value is a labelled working assumption with a sweep.
2. An exact link from that distribution to TenneT's own capacity runs. One MW less flat load needs one MW less perfectly firm capacity, in any model (Section 4.4). With this identity we can read the Dutch need for each demand draw from TenneT's two published runs, without our own adequacy model.
3. Threshold X. In TenneT's coordinated run the Netherlands adds 0.4 GW. We find the amount of extra data-centre load that the system can take before that need returns. In 2030 it is 160 to 490 MW at the median draw, depending on how much of MVZ's "Datacenters & ICT" growth is ICT rather than data centres.
4. A public estimate of who pays, with the household share under several definitions of scarcity and under the small-user tariff windows that ACM has ordered.
5. A negative finding with a practical use. A single-node adequacy model overstates the Dutch sensitivity to the capacity margin about sevenfold against MVZ 2026. Studies that size Dutch capacity with such a model should expect volumes that are far too small.

We also apply known methods to the Dutch case. These are the newsvendor rule for procurement under uncertainty, the over-procurement lens from the PJM debate, the sloped demand curve of the Belgian capacity remuneration mechanism (CRM), and allocation of cost by loss-of-load probability (LOLP).

Not every result is equally firm. We sort them into four tiers, used in every chapter and on the dashboard (Table \ref{tab:tiers}).

| Tier | Label | Applies to |
|----------------|----------------------------------|--------------------------------------------------|
| Robust | Built on TenneT's runs plus the identity | Coordinated and only-NL needs, threshold X |
| Conditional | The queue compared with MVZ | Demand distribution, MW that must run by 2030, pool sweep, lead-time break-even |
| Range | Depends on tariff weights not yet public | Group shares, euros per household and archetype, lever savings |
| Exploratory | Depends on our own supply curve | Total cost, over-forecast split, pricing designs, caps, procurement policies |

Table: Robustness tiers used throughout the report. \label{tab:tiers}

## Reading guide

Chapter 2 reviews resource adequacy, capacity mechanisms, demand forecasting, data-centre demand, queues and tariffs, and states the gap this study fills. Chapter 3 describes every data source, its licence and its limits, and closes with the assumption register. Chapter 4 sets out the method, from the demand draws to euros per household, with numbered equations. Chapter 5 gives the results per research question, Chapter 6 the validation, Chapter 7 the discussion and limits, and Chapter 8 the conclusions and recommendations. The appendices hold the full assumption register, derivations, extra sensitivities, a guide to the dashboard, the code structure and the handling of the October 2026 MVZ correction.

Euros are per year and exclude VAT unless stated. MW are rounded to the nearest 10, TWh to one decimal, EUR M to whole numbers and euros per household to one decimal. Ranges are written "160 to 490 MW". Uncertainty is given as P10 to P90 of the Monte Carlo draws, with the median (P50).

# Background and literature

## Resource adequacy

Resource adequacy is the ability of a power system to meet demand at all times with the capacity, storage, demand response and imports it has. It is measured with probabilistic indicators over many weather years and outage draws. LOLE is the expected number of hours a year in which some demand cannot be served. Expected energy not served (EENS) is the expected volume of that unserved demand, in MWh or GWh a year. The loss-of-load probability (LOLP) of an hour is the chance that the hour is short. LOLE is the sum of the hourly LOLPs over a year.

A reliability standard sets the LOLE a country accepts. The Netherlands uses 4 hours a year. Under the EU electricity regulation, member states that introduce a capacity mechanism must set their standard with the method that ACER adopted in Decision 23/2020. That method links three quantities: the value of lost load (VoLL), the cost of new entry (CONE) of a reference technology, and the reliability standard itself (ACER, 2020). The intuition is simple. One more MW of peaking capacity costs CONE a year. It prevents roughly one MWh of lost load for each hour of LOLE at the margin, valued at VoLL. At the optimum the two match, so the efficient LOLE is close to CONE divided by VoLL.

With the inputs used in this study, that ratio is far below 4 hours. ACM's VoLL for the Netherlands is 68,887 EUR/MWh (cited in Guidehouse and Frontier Economics, 2026). Our net CONE for a new open-cycle gas turbine (OCGT) is 60.2 kEUR/MW a year (Section 4.6). The ratio is 60,200 divided by 68,887, or about 0.9 hours. The gross CONE of 65.0 kEUR/MW gives about 0.9 hours too. We do not re-estimate the Dutch standard. We note it because the cabinet's November letter says the standard will be reviewed, with VoLL from an external ACM study and CONE from ACER data (Ministerie van Klimaat en Groene Groei, 2026b). A tighter standard would move the volume far more than any data-centre forecast. We return to this in Chapter 7.

TenneT's MVZ follows the European Resource Adequacy Assessment (ERAA) method. It simulates the coupled European market for each target year over 36 climate years and 10 random outage draws, or 360 simulations a year (TenneT, 2026a, 2026d). Because the model is coupled, scarcity in one country affects its neighbours. When the region is short, a curtailment-sharing rule spreads the shortfall over the countries that are short together. This feature matters later. It is the reason a single-node model of the Netherlands cannot reproduce TenneT's results (Section 4.5).

## Capacity mechanisms in Europe

A capacity mechanism pays providers for being available in scarce hours, on top of what they earn in the energy market. European practice falls into two families. A strategic reserve keeps a small set of plants outside the market and dispatches them only when the market fails to clear. A market-wide mechanism pays all eligible capacity, existing and new, through a central auction. The Netherlands chose the second family (Ministerie van Klimaat en Groene Groei, 2026a). Guidehouse and Frontier Economics (2026) compared the options for the ministry and set out the main design choices.

**The Belgian CRM.** Belgium is the closest example in design and geography. Elia runs a market-wide CRM with a four-years-ahead auction (Y-4) and a one-year-ahead auction (Y-1), and has added a two-years-ahead auction (Y-2). It pays as bid. Demand is a sloped curve, defined by points A, B and C. Point A sets the volume at which the price reaches the global cap. Point B sits at the target volume with a price equal to net CONE. Point C is the volume at which the price falls to zero. Existing capacity faces an intermediate price cap, so that units with low fixed costs cannot bid as high as new build (Elia, 2024). Elia's calibration for delivery year 2029-30 also assumes that half of the extra data-centre load is flexible (Elia, 2024). The auction results are public. Figure \ref{fig:becrm} summarises those relevant to the first Dutch delivery year.

\begin{figure}[htbp]
\centering
\includegraphics[width=0.95\textwidth]{figures/fig_2_2_belgian_crm.png}
\caption[Belgian CRM auction results, 2025 and 2026]{Belgian CRM auctions selected 0.0 to 4.7 GW of derated capacity at average prices of 14.0 to 27.3 kEUR/MW a year. Volumes in GW derated, prices are pay-as-bid volume-weighted averages in kEUR per derated MW a year. The Y-1 auction for 2027-28 selected no capacity. Source: Elia CRM auction reports (Elia, 2025, 2026).}
\label{fig:becrm}
\end{figure}

The Y-4 auction for 2029-30 selected 4,690 MW of derated capacity at an average of 27.3 kEUR/MW a year, with a highest selected bid of 74.3 kEUR/MW (Elia, 2025). Across all auctions, Belgium has contracted 7,200 MW of derated capacity for 2029-30. The cabinet quotes the annual Belgian cost as EUR 183 M for 2025-26 and EUR 125 M for 2026-27 (Ministerie van Klimaat en Groene Groei, 2026a). The Belgian prices give a first check on our supply curve (Chapter 6).

**The GB capacity market and derating.** Great Britain runs a market-wide capacity market with a T-4 and a T-1 auction and a pay-as-clear price. Each technology counts only at a derating factor, the share of its nameplate capacity that is expected to be available when the system is short. The method is reviewed every year by an independent panel (Panel of Technical Experts, 2026). Derating matters for this study because battery storage, demand response and variable renewables count for much less than their installed capacity. We take derating from TenneT's own data, as the average contribution of each technology during Dutch shortage hours in MVZ 2026 (Section 4.6). As a check, a Belgian market party reports Elia's factors of 27% for 2-hour batteries and 42% for 4-hour batteries (Flexcity, 2026).

**State-aid rules.** A capacity mechanism is state aid and needs European Commission approval. The Clean Industrial Deal State Aid Framework (CISAF) offers a fast-track route. Guidehouse and Frontier Economics (2026) report that the fast track requires pay-as-cleared pricing. They also suggest a global price cap of 1.25 to 1.5 times net CONE. The Dutch pricing rule is not yet decided. We therefore model several designs (Section 4.6).

## Demand forecasting in capacity markets

A capacity auction is a bet on future demand. The auctioneer must fix the volume years before the delivery year. If demand turns out lower, the extra volume was bought for nothing. If it turns out higher, the system is short. This is the classic newsvendor problem from operations research. A seller orders stock before demand is known. Each unit ordered but unsold costs the order price. Each unit of unmet demand costs the lost margin. The order that minimises expected cost is the quantile of the demand distribution at the critical fractile, the shortage cost divided by the sum of the shortage and excess costs. We apply this rule to capacity in Section 4.7.

The PJM capacity market in the United States offers the longest public record of forecast error in capacity procurement. In a report for the Sierra Club and the Natural Resources Defense Council, Wilson (2020) argued that PJM procured far more capacity than needed, in part because its peak load forecasts were too high. In 2024 a group of state consumer advocates filed a complaint at the Federal Energy Regulatory Commission (FERC). They stated that PJM's load forecast at the time of each base residual auction had been overstated by an average of 6.25% (Joint Consumer Advocates, 2024). We do not take the PJM numbers into the Dutch case. Markets, forecasting methods and demand drivers differ. We take two lessons. First, forecast error in capacity markets has been systematic, not random, in at least one large market. Second, the cost of that error is not only the extra volume. Under a pay-as-clear price the extra volume also raises the price paid on all capacity. Section 4.6 splits the cost of over-forecasting into these two parts exactly.

## Data-centre demand

Global data-centre electricity use is expected to rise steeply. The International Energy Agency projects it to more than double to about 945 TWh by 2030 (IEA, 2025). Most of that growth is in the United States and China. Europe's growth depends heavily on grid access. Ember (2025) reports that European data centres used about 44% of their nominal grid capacity in 2024. That utilisation gap is the reason a fleet's contracted capacity overstates its consumption, and it is one of the inputs of our model.

In the Netherlands, CBS reports that data centres used 5,664 GWh in 2025, or 5.0% of national electricity use, up from 4.6% in 2024 (CBS, 2026a). Around 50 large sites account for more than 90% of the total. The growth of 12% in 2025 came from sites already connected, since few new connections were possible in the congested areas where most data centres sit.

Policy limits new large data centres in three ways. National planning policy limits hyperscale data centres to designated locations. In Noord-Holland, municipalities have agreed to cap new data-centre permits at 550 MW, a figure that Netbeheer Nederland uses in a recent code proposal (Netbeheer Nederland, 2026b). And in large parts of the country, TenneT cannot offer new firm connections until grid reinforcements are finished.

The courts have backed TenneT's queue. In April 2026, a summary-proceedings judge in the Gelderland court ruled that TenneT may keep developer Goodman's 70 MW data-centre project at Vijfhuizen in Noord-Holland on the waiting list. The judge found that TenneT's public tasks outweighed the developer's financial interest (Rechtbank Gelderland, 2026). The developer has appealed (NL Times, 2026). The ruling matters for our model because it confirms that a place in the queue is not a connection date.

## Connection queues and attrition

Grid connection queues hold far more capacity than will ever be built. Developers request capacity at several sites, keep options open and drop projects that lose their customer or financing. The question for a forecaster is how much of a queue to believe.

The Dutch queue was cleaned up in 2025. When TenneT allocated time-bound transport rights in its congested areas, it asked every party in the queue whether its request was still viable. It removed 143 requests, totalling 37 GW of demand (Solar Magazine, 2025). About 38 GW of demand requests remained (TenneT, 2025c). So 49% of the queued demand MW were judged to have no realistic economic chance. That share is the calibration target of our build-chance model (Section 4.2).

An independent case from the United States gives a check on that model. In 2025 AEP Ohio introduced a data-centre tariff with a minimum take-or-pay obligation of 85% of contracted demand. Before the tariff took effect, data-centre developers had asked for load studies totalling 13,023 MW at 36 sites (AEP Ohio, 2025). Under the tariff, 5,642 MW signed service agreements (Marietta Times, 2026). So 57% of the requested MW left once developers had to commit money. The earlier screening model on which our build-chance model rests used this case as a holdout test, not as a calibration target.

Queues are not only cleaned. They also grow. Netbeheer Nederland reports that TenneT's demand queue grew from 26.4 GW at the end of 2022 to 34.2 GW in mid-2026, after the 37 GW clean-up. Regional grid operators hold another 10.0 GW (Netbeheer Nederland, 2026e, as reported by Solar Magazine, 2026b). We use these figures for the sweep in which new requests keep arriving after 2026 (Section 4.2).

## Cost allocation and network tariffs

The cabinet decided that the cost of the mechanism will be recovered through network tariffs, in proportion to each user's consumption at times of scarcity (Ministerie van Klimaat en Groene Groei, 2026b). For small users, the cost will follow the time-dependent tariff that ACM is introducing. In July 2026 ACM ordered the grid operators to change their proposal for that tariff (ACM, 2026a). The order defines five time windows, W1 to W5, for each month and hour. The highest window, W5, covers 17:00 to 22:00 in the winter months (Figure \ref{fig:windows}). The weight that each window carries in the tariff is not yet public.

\begin{figure}[htbp]
\centering
\includegraphics[width=0.95\textwidth]{figures/fig_2_3_acm_windows.png}
\caption[ACM small-user tariff windows W1 to W5]{ACM's planned small-user tariff puts the highest window (W5) on winter evenings from 17:00 to 22:00. Window number by month and starting hour. The weight of each window is not yet public. Source: ACM (2026a), digitised in this study.}
\label{fig:windows}
\end{figure}

Berenschot studied the effect of time-dependent network tariffs on households for the ministry. It found that the effect on a household's bill depends strongly on its appliances and on whether it can shift use (Berenschot, 2026). The cabinet's response kept the time-dependent tariff and asked for attention to vulnerable households (Ministerie van Klimaat en Groene Groei, 2026c). Neither study covers the capacity mechanism, but both supply household archetypes and context.

How scarcity hours are defined decides who pays. If scarcity is defined on the Dutch system alone, the scarce hours are those with high Dutch demand and little Dutch wind and sun. If it is defined on the combined region, they are the hours in which the Netherlands and its neighbours are short together. MVZ 2026 reports that Dutch shortage hours coincide with German shortage hours 98% of the time, with Danish 94% and with Belgian 71% (TenneT, 2026a). That is the case for a combined definition. We test both (Section 4.8).

## The gap this study fills

Three gaps stand out in the public evidence.

First, there is no public bottom-up distribution of Dutch data-centre demand. MVZ 2026 gives two scenarios. The Netbeheer Nederland scenarios give single paths (Netbeheer Nederland, 2026a). None of them gives a probability for each level, and none is built from the queue and its attrition.

Second, there is no public link from data-centre demand to the Dutch capacity need. TenneT published two runs for 2030, one coordinated and one in which only the Netherlands acts. Neither shows how the need changes with data-centre demand. The cabinet's cost range is not broken down by its drivers.

Third, there is no public estimate of who pays. The cabinet has chosen the principle but not the scarcity definition or the tariff weights. Households, other small users, industry and data centres cannot yet see their share.

This study fills these three gaps with public data, and publishes the code and results so that each step can be checked and rerun.

# Data

## Overview and licence approach

Every input of this study is public. We downloaded or saved each file on or before 30 November 2026, recorded its URL, and checked its terms of reuse before deciding what to publish with the code. The repository follows one rule. Our own derived results are committed. Raw inputs are committed only where the licence clearly allows it. Everything else is rebuilt by a committed script. Table \ref{tab:sources} lists the sources by role. The full register with URLs, licences and key numbers is `DATA_SOURCES.md` in the repository.

| Source | Version and date | What it feeds | Committed |
|--------------------------|-----------------------|---------------------------------|------------------|
| TenneT MVZ 2026 report and datasets | v3.0, 10 Jun 2026 | Demand by sector, fleet, LOLE and EENS, added firm capacity | Script only |
| TenneT MVZ 2026 corrigendum | v1.1, 9 Oct 2026 | Corrected LOLE and EENS for 2028, 2033, 2035 | Script only |
| ENTSO-E ERAA 2025 | Final data release | Hourly demand, wind and solar factors, CONE, outages, neighbour capacities | Script only |
| CBS news release and StatLine | 18 Nov 2026, tables 86290NED and 83989NED | Data-centre use, households, use by sector | Yes (CC BY 4.0) |
| Capacity map, TenneT demand layer | Read 20 Nov 2026 | Queues and relief years in the 7 congested areas | No |
| Netbeheer Nederland scenarios and code proposal | Apr and Oct 2026 | MVZ category definition, Noord-Holland permit cap | Cited |
| Elia CRM auction reports and calibration files | 2024 to 2026 | Belgian prices, fixed costs, outage rates | Extracted numbers only, by script |
| Guidehouse and Frontier Economics | Jan 2026 | VoLL, price cap range | Cited |
| ACM tariff change order | 21 Jul 2026 | Small-user windows W1 to W5 | Yes (digitised table) |
| MFFBAS standard profiles | 2026 v1.01 | Household load shape | Script only |
| ElaadNL charging profiles | Exported 30 Nov 2026 | EV charging, unmanaged and smart | No |
| KNMI hourly weather, De Bilt | 2011 to 2026 | Heat-pump profile check | Script only |
| Ember, IEA, AEP Ohio, court ruling, news | 2025 to 2026 | Utilisation, queue attrition, context | Cited |

Table: Data sources by role. "Script only" means the repository holds the download or extraction script, not the data. \label{tab:sources}

The dashboard and every figure in this report read only the committed `results/` folder. A reader can therefore check every number in the report from a fresh copy of the repository without the raw data.

## TenneT MVZ 2026 and its correction

MVZ 2026 is TenneT's yearly adequacy monitor. The report describes the method and the scenarios. The dataset zip that accompanies it holds the numbers we use: electricity demand by sector, scenario and target year, installed capacity by technology, battery power and energy, demand response, LOLE and EENS per weather year, the missing capacity in each scenario, and net imports during shortage hours (TenneT, 2026a, 2026b). We extract these tables into `data/processed/mvz2026_*.csv` with a committed script. TenneT states no reuse licence for the data, so we do not commit the extracts.

On 9 October 2026 TenneT published a corrigendum. It corrected an error in the curtailment-sharing step of the European model and replaced the LOLE and EENS for 2028, 2033 and 2035. The 2030 results are unchanged. In the high scenario LOLE is now 2.8, 10.8, 21.8 and 32.4 hours in 2028, 2030, 2033 and 2035 (TenneT, 2026c). The corrigendum re-ran only the European variant. The run in which only the Netherlands adds capacity for 2035 still uses the uncorrected start point. We use the 2030 runs only. Appendix F describes the correction and how we handled it.

Two numbers from MVZ 2026 carry the volume analysis. In the high scenario for 2030, the Netherlands must add 3.7 GW of firm capacity to reach 4 hours of LOLE if it acts alone. If the rest of Europe also acts and adds 12.8 GW, the Netherlands needs to add only 0.4 GW (TenneT, 2026a). We call these the only-NL and the coordinated runs. TenneT defines the added firm capacity as always available, with no outages and no maintenance. That definition makes it perfectly firm, which is what the identity in Section 4.4 needs.

## ERAA 2025

ENTSO-E publishes the inputs of the European Resource Adequacy Assessment. We use five parts of the ERAA 2025 data release (ENTSO-E, 2025). The demand data give the hourly Dutch demand for 2030 for 36 climate years, and the heat-pump and electric-vehicle parts of that demand. The Pan-European Climate Database (PECD) gives hourly capacity factors for onshore wind, offshore wind and solar for the same years. The economic parameters give the investment and fixed cost of reference technologies, from which we derive CONE. The other data give forced outage rates. The dashboard raw data give the installed wind and solar capacity of Belgium, Germany, Great Britain and Denmark, which we need for the combined scarcity definition. The PECD file is over 1 GB. It was downloaded once after approval and only the Dutch and neighbour files were kept.

## CBS

CBS provides three inputs. Its news release of 18 November 2026 reports that data centres used 5,664 GWh in 2025, 5.0% of Dutch electricity use, and 12% more than in 2024 (CBS, 2026a). This is a provisional figure and the anchor of the demand model. StatLine table 86290NED gives 8,474,674 households on 1 January 2026, the denominator of the headline (CBS, 2026b). StatLine table 83989NED gives final electricity use by sector in 2025: 22.4 TWh for dwellings, 36.0 TWh for services, 30.9 TWh for industry, 8.6 TWh for agriculture and 5.5 TWh for transport (CBS, 2026c). CBS publishes under a Creative Commons Attribution 4.0 licence, so the extracts are committed.

## Elia CRM reports

Elia publishes a report for each CRM auction. We saved the six reports that bear on the 2029-30 delivery year by hand, because Elia's website refuses automated downloads. A committed script extracts the volumes and prices. Elia's terms do not allow the reports to be republished, so only the script is committed. From Elia's calibration files for delivery year 2029 we take the fixed costs of existing units used in setting the intermediate price cap (for example 20 kEUR/MW a year for an existing OCGT at the low end and 39 kEUR/MW for a CCGT at the high end), the fixed cost of demand response (13 kEUR/MW), and the forced outage rate of an OCGT (8.2%) (Elia, 2024). The calibration files contain no derating factors, so we take derating from MVZ 2026 instead (Section 4.6).

## Guidehouse and Frontier Economics

The study that Guidehouse and Frontier Economics wrote for the ministry gives two numbers we use. The first is the Dutch VoLL of 68,887 EUR/MWh, which it attributes to an ACM study from 2022. The second is the range of the global price cap, 1.25 to 1.5 times net CONE (Guidehouse and Frontier Economics, 2026). We use the upper end for the sloped demand curve. The study's own rough cost estimate of about EUR 1,250 M a year assumes 25 GW at 50 EUR/kW with no derating. It is not comparable with our derated volumes, and we do not use it.

## ACM tariff windows and household studies

ACM's change order of 21 July 2026 sets out the time windows of the future small-user network tariff as a matrix of month by hour, with five windows W1 to W5 (ACM, 2026a). We digitised the matrix (Figure \ref{fig:windows}) and commit it. The weight of each window is not public. We use linear weights of 1 to 5 and sweep two alternatives (Section 4.8). The grid operators' annex to their tariff proposal gives the share of kWh in each window for the standard household profiles (Netbeheer Nederland, 2026c). We use it as a check on our household profile.

## Household and EV profiles

MFFBAS publishes standard load profiles for small connections each year. We use the 2026 E1A profile for a household without heat pump or electric vehicle, at 15-minute resolution, and scale it to the CBS average of about 2,650 kWh a year (MFFBAS, 2026). Electric-vehicle charging comes from the ElaadNL charging profiles generator, which we used to export 100 home charging profiles for a battery electric car at 11 kW in 2030, once unmanaged and once with smart charging that limits charging to 4 kW between 17:00 and 23:00 (ElaadNL, 2025). The generator's terms do not cover redistribution, so the exports are not committed. Heat-pump demand takes the ERAA 2025 heat-pump shape, which already varies with the weather year. KNMI hourly temperatures for De Bilt were used to check that shape (KNMI, 2026).

## The capacity map and the queue

Netbeheer Nederland's capacity map shows, for each congested area, the demand queue at TenneT in MW, the number of requests and the year in which TenneT expects to relieve the congestion (Netbeheer Nederland, 2026d). We read the TenneT demand layer on 20 November 2026. Seven areas have a TenneT demand queue and a relief year. Together they hold 7.9 GW of queued demand, with relief between 2034 and 2036 (Figure \ref{fig:queue}).

\begin{figure}[htbp]
\centering
\includegraphics[width=0.92\textwidth]{figures/fig_3_1_queue.png}
\caption[TenneT demand queue in the seven congested areas]{Seven congested TenneT areas hold 7.9 GW of queued demand, with relief between 2034 and 2036. Noord-Holland alone holds 3.0 GW. MW of queued demand. The data-centre part applies the national data-centre share of 34\% to each area. Source: capacity map of Netbeheer Nederland, TenneT demand layer, read 20 November 2026 (Netbeheer Nederland, 2026d), and own calculation.}
\label{fig:queue}
\end{figure}

The map does not split the queue by type of user. The national data-centre queue is about 15 GW (Gadget Review, 2026, reporting figures that Nieuwsuur attributed to Netbeheer Nederland). Against the total demand queue of 34.2 GW at TenneT and 10.0 GW at the regional operators, that gives a data-centre share of 15 divided by 44.2, or 34%. We apply this share to each congested area as a base and sweep higher shares (Section 4.2). That leaves about 12.3 GW of data-centre requests outside the seven areas, mostly in regional queues that are also congested.

Three further queue inputs come from TenneT and Netbeheer Nederland. TenneT's 2025 time-bound transport rights round in the seven areas offered about 2.4 GW of non-firm headroom, of which about two thirds went to batteries. The 2025 queue clean-up removed 37 GW of demand requests and left 38 GW (Solar Magazine, 2025). And TenneT's own congestion study for Noord-Holland reports 2,100 MW of capacity that is contracted at TenneT but not yet in service, mostly for data centres (TenneT, 2025b). We use this last figure in the sensitivity on the existing fleet's unused contracted capacity.

## Data-centre utilisation

Ember reports that European data centres used 44% of their nominal grid capacity in 2024, citing IEA and McKinsey estimates (Ember, 2025). We use 44% as the lower bound of the utilisation that new sites reach at full ramp, and as a check on the existing fleet. At 44%, the 2025 average load of 647 MW implies about 1.47 GW of contracted capacity, of which about 0.82 GW is unused. That check falls inside the base range of 0.5 to 1.2 GW for the unused pool, which comes from the author's earlier screening study.

## Definitions: what MVZ counts as a data centre

MVZ 2026 uses the category "Datacenters & ICT". The Netbeheer Nederland scenario report that MVZ draws on gives that category 8.5 TWh in 2025 (Netbeheer Nederland, 2026a). CBS counts 5.664 TWh for data centres in the same year. The two numbers measure different things. The MVZ category includes ICT use outside data centres, and its 2025 value is a scenario value rather than a measurement. No public source splits the MVZ category into data centres and other ICT.

This difference forces a choice of comparison basis. On the **level basis**, the model's total data-centre use in a year is compared with MVZ's level in the same year. On the **growth basis**, the model's growth since 2025 is compared with MVZ's growth since its own 2025 value. The level basis mixes the definitional gap of 2.8 TWh in 2025 into every later year. The growth basis removes it, on the assumption that the definitional gap stays constant. We use the growth basis as the primary comparison and show the level basis as a check. On the growth basis we also attribute all growth in the MVZ category to data centres. That is the conservative reading for our question, because it makes MVZ's data-centre growth as large as it can be. A sweep assigns 25% of the category's growth to ICT outside data centres (Section 4.3).

## Assumption register

Table \ref{tab:assumptions} summarises every input of the data-centre model, with its status. "Sourced" means read from a document. "Derived" means computed from sourced numbers. "Fitted" means fitted to a sourced target. "Working" means that no public value exists, so we chose a value and swept it. The register of the cost and allocation models follows the same format and is in Appendix A.

| Input | Value | Status | Source or reason | Sweep |
|----------------------------|----------------------|--------|---------------------------|---------------|
| 2025 data-centre use | 5.664 TWh | Sourced | CBS (2026a) | |
| Unused contracted pool of the existing fleet | U(0.5, 1.2) GW per draw | Working | Earlier study, check 0.82 GW from Ember 44% | 2.1 GW, 3.0 GW |
| Existing-fleet growth 2025 to 2026 | 12% | Fitted | CBS growth in 2025 | 6%, 20% |
| National data-centre queue | 15 GW | Sourced | Gadget Review (2026) | 11.6 GW |
| Data-centre share of queue | 34% | Derived | 15 / (34.2 + 10.0) GW | |
| Congested areas | 7 areas, 7.9 GW, relief 2034 to 2036 | Sourced | Capacity map | relief +2 yr |
| Build chance | Beta, a + b = 2, mean fitted | Fitted | 49% of MW removed in 2025 clean-up | a + b = 1, 8 |
| Realistic-chance cut | U(0.15, 0.35) per draw | Working | Screening study base 0.25 | fixed 0.15, 0.35 |
| Decay of build chance while waiting | U(4%, 12%) a year per draw | Working | Brief's base 8% | fixed 4%, 8%, 12% |
| Utilisation of contracted MW | U(0.44, 0.80) per draw | Working | Ember 44% as floor | fixed 0.44, 0.80 |
| Data-centre share in congested areas | 34% | Working | National share | 50%, 70% |
| Queue outside the 7 areas | No connection date | Working | Regional queues also congested | connects after 2 to 6 yr |
| Time-bound headroom for data centres | 820 MW from 2028 | Derived | 2.4 GW TDTR round less 66% batteries | 0%, 100% batteries |
| Noord-Holland permit cap | 550 MW | Sourced | Netbeheer Nederland (2026b) | no cap |
| Hyperscale location rule | 0% of queue blocked | Working | Rule predates the queue | 25% |
| Ramp of new sites to full use | 3 years, linear | Working | No public figure | 2, 5 yr |
| Site block size | 50 MW | Working | Between colocation and hyperscale | 100 MW |
| New requests after 2026 | None (closed queue) | Working | | 590 or 3,380 MW a year |

Table: Assumption register of the data-centre demand model (summary). U(a, b) is a uniform draw between a and b. Full register in Appendix A and in `results/dc_demand_assumptions.csv`. \label{tab:assumptions}

# Methodology

## Overview

The method is a chain of eight steps (Figure \ref{fig:method}). It starts from 10,000 draws of data-centre demand and ends with euros per household per year. Each step takes the output of the step before it and adds one public input or one modelling choice. The chain splits into three parts that match the research questions. The volume part (steps 1 to 3) answers RQ1. The cost part (steps 4 and 5) answers RQ2. The allocation part (steps 6 to 8) answers RQ3 and the combined question.

\begin{figure}[htbp]
\centering
\includegraphics[width=0.95\textwidth]{figures/fig_4_1_method.png}
\caption[Method chain from demand draws to euros per household]{The method turns each data-centre demand draw into a Dutch capacity need, a volume, a cost and a household bill, and each step carries the robustness tier of its result. Source: own work.}
\label{fig:method}
\end{figure}

The key design choice sits in step 3. We do not compute the Dutch capacity need with our own adequacy model. We take it from TenneT's two published runs and move it with each draw through an identity that holds in any model (Section 4.4). That choice is why the volume results are robust. The cost results rest on our own supply curve and are exploratory. The allocation results depend on tariff weights that are not yet public and are given as a range.

## Data-centre demand model

The model builds Dutch data-centre electricity use for each year from 2025 to 2035 out of two parts: the existing fleet and new connections from the queue. Every draw of the Monte Carlo samples the uncertain inputs once. We run 10,000 draws with a fixed seed (20261130), so every result can be reproduced exactly. Data-centre load is close to flat across the hours of a year, so we treat average load in MW and energy in TWh as interchangeable, with 1 TWh a year equal to 114 MW of average load.

### The existing fleet and its unused contracted capacity

In 2025 the existing fleet used 5.664 TWh, an average load $L_{25}$ of 647 MW. It also holds grid capacity that it has contracted but does not use yet. We call this the unused pool $U$. Because the pool needs no new grid, the fleet can grow into it before any queued site connects. That is how CBS's 12% growth in 2025 happened with almost no new connections.

For each draw $i$ we sample the pool $U_i$ from a uniform distribution between 0.5 and 1.2 GW and the utilisation $u_i$ that a site reaches at full use from a uniform distribution between 0.44 and 0.80. The fleet's contracted capacity is $L_{25} + U_i$. The load still to come is the gap between its utilised contracted capacity and its 2025 load:
\begin{equation}
G_i = \max\big(u_i (L_{25} + U_i) - L_{25},\, 0\big).
\label{eq:gap_existing}
\end{equation}
The fleet closes this gap exponentially. The rate $k_i$ is set so that growth in the first year equals the CBS growth rate $g_1 = 12\%$ of the 2025 load:
\begin{equation}
E_i(t) = L_{25} + G_i \left(1 - e^{-k_i t}\right), \qquad k_i = -\ln\!\left(1 - \frac{g_1 L_{25}}{G_i}\right),
\label{eq:existing}
\end{equation}
where $t$ is the number of years since 2025. If $G_i$ is smaller than one year's growth, the gap closes in the first year. Figure \ref{fig:poolramp} shows the path for several pool sizes at the middle utilisation. A larger pool does not speed up the first years, because the CBS calibration fixes the first-year step. It raises the level the fleet can reach later.

\begin{figure}[htbp]
\centering
\includegraphics[width=0.85\textwidth]{figures/fig_4_3_pool_ramp.png}
\caption[Existing-fleet growth into its unused contracted capacity]{The existing fleet grows into its unused contracted capacity at the pace CBS measured in 2025, so a larger pool raises the later level but not the early growth. Average load in MW, at the middle utilisation of 0.62. The base draws the pool between 0.5 and 1.2 GW. Source: own model, calibrated to CBS (2026a).}
\label{fig:poolramp}
\end{figure}

### Queue blocks and their build chance

The queue of 15 GW is split into blocks of 50 MW. Each block belongs either to one of the seven congested areas or to the rest of the country. The number of blocks in each congested area follows its TenneT demand queue times the data-centre share of 34%. The remaining MW sit outside the seven areas.

Each block has a build chance $p$, the probability that the project behind it is built if it gets a connection. We draw $p$ from a Beta distribution with shape parameters $a$ and $b$. Their sum $a + b$ sets how spread out the chances are. We fix it at 2, as in the earlier screening study, and sweep 1 and 8. The mean $m = a / (a + b)$ is fitted to TenneT's 2025 queue clean-up. In that clean-up TenneT removed 49.3% of queued demand MW as having no realistic economic chance. We call the chance below which a request counts as unrealistic the realistic-chance cut $p^*$. The mean is then the value at which the Beta distribution puts 49.3% of its mass below $p^*$:
\begin{equation}
F_{\mathrm{Beta}}\big(p^* \mid m (a{+}b),\, (1{-}m)(a{+}b)\big) = 0.493.
\label{eq:beta}
\end{equation}
The cut itself has no public value. We draw it per draw from a uniform distribution between 0.15 and 0.35. At the middle value of 0.25 the fitted mean is 0.32 and the distribution is Beta(0.64, 1.36) (Figure \ref{fig:beta}). Each draw first samples $p^*$, solves Equation \ref{eq:beta} for the mean, and then samples a build chance for every block.

\begin{figure}[htbp]
\centering
\includegraphics[width=0.85\textwidth]{figures/fig_4_2_beta.png}
\caption[Build chance of a queued data-centre block]{Calibrating to TenneT's 2025 clean-up gives a build-chance distribution in which most queued MW have a low chance and a long tail has a high one. Probability density of the build chance of a 50 MW block, for three values of the realistic-chance cut. Shaded: the 49\% of MW below a 25\% chance at the middle cut. Source: own model, calibrated to the TenneT 2025 queue clean-up as reported by Solar Magazine (2025).}
\label{fig:beta}
\end{figure}

The build chance decays while a project waits. Customers move elsewhere and financing lapses. For each draw we sample a yearly decay $\delta_i$ from a uniform distribution between 4% and 12%. A block that connects in year $c$ after joining the queue in year $r$ is built if a uniform random number falls below its decayed chance:
\begin{equation}
\text{built} \iff \mathcal{U}(0,1) < p\, e^{-\delta_i (c - r)}.
\label{eq:built}
\end{equation}
The earlier screening model tested this structure on the AEP Ohio case, where 57% of requested data-centre MW left once a take-or-pay tariff applied. The test was out of sample. The AEP case was not used to fit the parameters.

### Connection timing

When a block can connect is the most important driver of demand before 2030. We use only sourced connection routes in the base case.

- **Congested areas.** A block in one of the seven areas connects firm in that area's relief year, between 2034 and 2036.
- **Time-bound headroom.** From 2028 a block in a congested area can connect earlier on non-firm, time-bound headroom. Each area's headroom equals its share of TenneT's 2025 round, less the two thirds taken by batteries. Across the seven areas this is about 820 MW. Blocks that would be built anyway take this headroom in random order until it is full.
- **Outside the seven areas.** The rest of the queue sits mostly in regional grids that are also congested, and no public source gives connection dates for it. We assume no connection date in the base case. A sweep lets these blocks connect after a lead time of 2 to 6 years (Chapter 5).
- **Noord-Holland.** New data-centre permits in Noord-Holland are capped at 550 MW. Blocks in that area are taken in random order until the cap is reached.

The base case therefore counts what we call visible routes: the existing fleet growing into its pool, time-bound headroom from 2028, and firm connections in the congested areas from 2034. It is a floor, not a forecast. Section 5.1 shows how much new load beyond the floor MVZ high would need.

### Utilisation, ramp and the closed queue

A new site ramps up linearly to full use over three years, and at full use draws the utilisation $u_i$ of its contracted MW. The load of draw $i$ in year $y$ is
\begin{equation}
D_i(y) = E_i(y - 2025) + u_i \sum_{j \in \text{built}} M_j \min\!\left(\frac{y - c_j + 1}{3},\, 1\right) \mathbb{1}[y \geq c_j],
\label{eq:demand}
\end{equation}
where $M_j$ is the contracted MW of block $j$ and $c_j$ its connection year. In the base case no new requests join the queue after 2026. A sweep adds new requests at the net rate observed from 2022 to 2026 (about 590 MW a year of data-centre requests) and at the gross rate that counts the cleaned-up MW as well (about 3,380 MW a year).

The first delivery year, 2029-30, spans two calendar years. We weight 2029 by one quarter and 2030 by three quarters, as for a delivery year that starts in the last quarter of 2029:
\begin{equation}
D_i(\mathrm{DY}) = 0.25\, D_i(2029) + 0.75\, D_i(2030).
\label{eq:dy}
\end{equation}
The same weights apply to the MVZ paths, with MVZ's 2029 value interpolated between 2028 and 2030.

## Comparison with MVZ

On the growth basis (Section 3.11), the gap of draw $i$ to MVZ high in year $y$ is the difference between MVZ's growth since 2025 and the draw's growth since 2025, in GW of flat load:
\begin{equation}
g_i(y) = \frac{\big(M_H(y) - 8.5\big)(1 - s) - \big(D_i(y) - 5.664\big)}{8.76},
\label{eq:gapmvz}
\end{equation}
with $M_H(y)$ the MVZ high level in TWh, 5.664 TWh the CBS value for 2025, 8.5 TWh the MVZ value for 2025, and 8.76 the number of thousands of hours in a year, which turns TWh a year into GW. The parameter $s$ is the share of MVZ's "Datacenters & ICT" growth that is not data centres. It is 0 in the base and 25% in the sweep. A positive gap means the draw sits below MVZ high.

A gap can be read as the new data-centre load that would have to be running by 2030, beyond the model's own draw, for MVZ high to come true. We report it as "MW that must be running by 2030". It is conditional on the queue evidence and on the visible routes, so it sits in the Conditional tier.

**Threshold X.** In TenneT's coordinated run the Netherlands adds 0.4 GW. By the identity in Section 4.4, a draw whose gap exceeds 0.4 GW needs no Dutch addition at all. The threshold X of draw $i$ is the extra data-centre load, beyond that draw, that the system can take before the 0.4 GW returns:
\begin{equation}
X_i(y) = 1000 \times \big(g_i(y) - 0.4\big) \quad \text{MW}.
\label{eq:threshold}
\end{equation}
We report the P10, P50 and P90 of $X_i$ for calendar 2030 and for the delivery year, with $s$ at 0% and 25%.

## The identity

The volume analysis rests on one identity. In any adequacy model, at any node, removing 1 MW of perfectly flat load and removing 1 MW of perfectly firm capacity leave every hour's margin unchanged.

The proof is short. Let $L_h$ be the demand at the node in hour $h$, $A_h$ the available supply at that node from all sources including imports, and $Z_h$ the margin $A_h - L_h$. Shortage occurs in hour $h$ when $Z_h < 0$, and its size is $\max(-Z_h, 0)$. LOLE counts the hours with $Z_h < 0$ over the simulated years, and EENS sums the shortage sizes. Now reduce flat load by $\Delta$ in every hour, so $L'_h = L_h - \Delta$. Also reduce perfectly firm capacity by $\Delta$, capacity that is available in every hour with no outages, so $A'_h = A_h - \Delta$. Then
\begin{equation}
Z'_h = A'_h - L'_h = (A_h - \Delta) - (L_h - \Delta) = Z_h \quad \text{for every } h.
\label{eq:identity}
\end{equation}
Every hour's margin is the same, so LOLE and EENS are the same. This holds in a coupled model too. The neighbours see the same Dutch margin in every hour, so imports, exports and the curtailment-sharing step all behave the same. Figure \ref{fig:identity} illustrates it.

\begin{figure}[htbp]
\centering
\includegraphics[width=0.95\textwidth]{figures/fig_4_4_identity.png}
\caption[Illustration of the identity between flat load and firm capacity]{Lowering flat data-centre load and perfectly firm capacity by the same amount leaves the shortfall in every hour unchanged. GW, one illustrative week with stylised data. Source: own illustration.}
\label{fig:identity}
\end{figure}

Two conditions must hold. The load must be flat, and the capacity must be perfectly firm. Data-centre load is close to flat. TenneT's added capacity is perfectly firm by definition, since MVZ 2026 defines it as always available, with no outages or maintenance (TenneT, 2026a, footnote 20). So for each draw the Dutch need moves one for one with the draw's gap. In the only-NL case,
\begin{equation}
R_{\mathrm{NL},i}(y) = \max\big(R_{\mathrm{NL}}(y) - g_i(y),\, 0\big),
\label{eq:onlynl}
\end{equation}
with $R_{\mathrm{NL}}(2030) = 3.7$ GW from MVZ 2026. For the delivery year we lower it by the difference between MVZ high in 2030 and in the delivery year, which gives 3.64 GW. In the coordinated case,
\begin{equation}
R_{\mathrm{co},i} = \max\big(0.4 - g_i,\, 0\big).
\label{eq:coord}
\end{equation}

The identity is exact for flat load. Real data-centre load varies a little with cooling demand and computing workload. Because scarce hours fall on cold winter evenings, when cooling demand is low, the identity if anything slightly overstates the firm capacity that each MW of data-centre load needs. The derating of other capacity does not enter, because the identity compares flat load only with perfectly firm capacity.

**Why 2033 and 2035 drop out.** TenneT published no added-capacity run for 2033. For 2035 the only-NL run of 15.1 GW starts from the uncorrected LOLE of 46.0 hours, not the corrected 32.4 hours, and the corrigendum re-ran only the European variant (TenneT, 2026c). Using it would mix a corrected scenario with an uncorrected need. We therefore give the demand distribution for 2033 and 2035 (RQ1) but no capacity need for those years.

## The single-node adequacy model

Before we chose the identity, we built our own adequacy model of the Netherlands as a single node. It uses the ERAA 2025 hourly demand and the PECD wind and solar factors for 36 weather years, the MVZ 2026 fleet with ERAA outage rates and 10 random outage draws per weather year, batteries dispatched against the residual load, and a fixed import level fitted to reproduce MVZ high LOLE in each target year.

The calibration failed. The fitted import level reproduces MVZ high LOLE in 2030, 2033 and 2035 within one TenneT standard error. But the low scenario fails by 5 to 7 standard errors in every year, and 2028 fails even with zero imports. The reason shows in the response to added capacity (Figure \ref{fig:singlenode}). In our model, 0.5 GW of added firm capacity brings the 2030 LOLE from 11.1 to 3.9 hours. In MVZ 2026, the same step needs 3.7 GW. Our model is about seven times too sensitive to the margin.

\begin{figure}[htbp]
\centering
\includegraphics[width=0.85\textwidth]{figures/fig_4_6_single_node.png}
\caption[Single-node model against MVZ 2026, response to added capacity]{A single-node model needs about 0.5 GW to bring the 2030 LOLE to the standard, where MVZ 2026 needs 3.7 GW, so it is about seven times too sensitive to the margin. Dutch LOLE in hours a year against added perfectly firm capacity in GW, MVZ 2030 high. Band: 95\% interval over 360 simulated years. The MVZ line joins its two published points and does not show its shape between them. Source: own model, TenneT (2026a, 2026b).}
\label{fig:singlenode}
\end{figure}

The likely cause is curtailment sharing in the coupled European model. When neighbours are short, the Netherlands sheds load with them, even in hours in which the Dutch system alone could cope. Capacity added in the Netherlands alone leaks to neighbours through the interconnectors. Both effects flatten the Dutch response to added capacity. MVZ 2026 shows the signs: the Netherlands imports 1.1 GW during its shortage hours in 2028 and still has 2.8 hours of LOLE. A single node with a fixed import level cannot reproduce this. A second import parameter could be fitted to the published slope, but with only two published points it would be fitted, not tested.

So we use the single-node model for one purpose only: the timing of scarcity within the year, which drives one of the allocation rules (Section 4.8). Its LOLE levels are not used anywhere. Section 6.2 discusses what the failure means for the results.

## Supply curve and price

### The supply curve

The capacity auction for delivery year 2029-30 buys derated MW. Each MW of installed capacity counts only for its derating factor, its expected contribution in scarce hours. We take derating from MVZ 2026, as the average contribution of each technology during Dutch shortage hours, interpolated between the two published years 2028 and 2035. For 2030 this gives 0.84 for gas, 0.72 for waste and other renewables, 0.43 for demand response, 0.07 for batteries and 1.0 for nuclear. The battery factor is low because MVZ's batteries are often empty in long shortage spells.

We build a supply curve of derated MW against bids, in kEUR per derated MW a year, from five blocks (Table \ref{tab:supply}). Each existing unit bids the part of its fixed cost that the energy market does not cover, divided by its derating:
\begin{equation}
b = \frac{F (1 - r)}{d},
\label{eq:bid}
\end{equation}
with $F$ the fixed cost per installed MW, $r$ the share of fixed cost earned in the energy market and $d$ the derating factor. New capacity bids net CONE. For a new OCGT we take the ERAA 2025 investment cost of 536 EUR/kW, fixed operation and maintenance of 22.4 EUR/kW a year, a weighted average cost of capital of 6.17% and a life of 25 years (ENTSO-E, 2025). The annuity plus fixed cost gives a gross CONE of 65.0 kEUR/MW a year. Net CONE subtracts an energy-market rent of 15% and divides by the availability $1 - \mathrm{FOR}$, with a forced outage rate of 8.2% (Elia, 2024):
\begin{equation}
\mathrm{CONE}_{\mathrm{net}} = \frac{\mathrm{CONE}_{\mathrm{gross}} (1 - r_{\mathrm{new}})}{1 - \mathrm{FOR}} = \frac{65.0 \times 0.85}{0.918} = 60.2 \ \text{kEUR/MW/yr}.
\label{eq:cone}
\end{equation}

| Block | Derated GW | Bid | Basis |
|--------------------------------|-------------|----------|---------------------------------------------|
| Nuclear, waste, other renewables, batteries | 2.2 | 0 | Price takers, earn enough in the energy market |
| Demand response | 0.9 | 6.5 | Elia fixed cost 13, half earned in the energy market |
| Existing gas | 11.9 | 11.9 to 23.2 | Elia fixed cost 20 to 39, half earned in the market, derating 0.84 |
| Gas the MVZ fleet loses by 2030, if kept | 2.9 | 34.8 | Fixed cost 39, a quarter earned in the market |
| New OCGT | unlimited | 60.2 | Net CONE |

Table: Supply curve for delivery year 2029-30. Bids in kEUR per derated MW a year. The existing fleet without the gas that closes by 2030 holds 14.9 GW derated. Energy-market shares are working assumptions, swept in Chapter 5. Source: own model from TenneT (2026b), Elia (2024) and ENTSO-E (2025). \label{tab:supply}

The existing fleet that MVZ 2030 high counts on holds $E_{\mathrm{exist}} = 14.9$ GW derated. The gas that MVZ expects to close between 2025 and 2030 (3.4 GW installed, 2.9 GW derated) can be kept by a capacity contract, at a higher bid. The shares of fixed cost earned in the energy market (one half for existing units, one quarter for closing units, 15% for new build) have no public value. They are working assumptions and are swept.

### Volume per draw

The volume that meets the standard for draw $i$ is the existing fleet plus the Dutch need of Equation \ref{eq:onlynl} or \ref{eq:coord}:
\begin{equation}
V_i = E_{\mathrm{exist}} + R_{\mathrm{case}} - g_i,
\label{eq:volume}
\end{equation}
where $R_{\mathrm{case}}$ is 3.64 GW or 0.4 GW. We do not floor $V_i$ at the existing fleet. A draw with lower demand needs less volume, and some existing units then go without a contract. Buying for MVZ high means $g = 0$, so $V_H = E_{\mathrm{exist}} + R_{\mathrm{case}}$, or 15.3 GW in the coordinated case and 18.6 GW in the only-NL case.

### Pricing designs

The Dutch pricing rule is not decided. We model three designs and one variant.

1. **Pay-as-clear with stepped supply.** Demand is vertical at the target volume. Every accepted MW is paid the bid of the marginal block.
2. **Pay-as-clear with a sloped demand curve.** As in Belgium, demand slopes. The price is at the global cap, 1.5 times net CONE, up to point A at 0.5 GW below the target. It falls to net CONE at the target (point B) and to zero at point C, 0.5 GW above it. The auction clears where supply meets this curve. The width of 0.5 GW either side is a working assumption, swept from 0.25 to 1 GW. This is the dashboard's default design.
3. **Pay-as-bid.** Every accepted block is paid its own bid. We assume truthful bids. Real bidders in a pay-as-bid auction raise their bids towards the expected clearing price, so this design gives a lower bound on cost, not an estimate.
4. **Cap on existing units.** In any design, the bids of existing units can be capped at 25 or 30 kEUR/MW a year, following the Belgian intermediate price cap.

The total cost of a design for volume $V$ is the cleared volume $Q$ times the average price paid $P$:
\begin{equation}
C = Q \times P.
\label{eq:cost}
\end{equation}

### The exact split of the over-forecast cost

The cost of buying for MVZ high when draw $i$ turns out to be the truth is $C_H - C_i$. We split it into a volume part and a price part. Let $Q_H$, $P_H$ be the cleared volume and average price when buying for MVZ high, and $Q_i$, $P_i$ those when buying for draw $i$'s own need. Then
\begin{equation}
C_H - C_i = Q_H P_H - Q_i P_i = \underbrace{(Q_H - Q_i)\, P_i}_{\text{volume part}} + \underbrace{Q_H\, (P_H - P_i)}_{\text{price part}}.
\label{eq:split}
\end{equation}
The proof is to expand the right-hand side: $Q_H P_i - Q_i P_i + Q_H P_H - Q_H P_i = Q_H P_H - Q_i P_i$. The split is exact, with no residual term. The volume part is the extra MW, paid at the price the draw's own need would have cleared at. The price part is the higher price paid on every MW bought, because the extra MW reach further up the supply curve. Under pay-as-clear the price part can be far larger than the volume part, because it applies to all 15 GW and not only to the extra MW. Figure \ref{fig:split} shows the two parts on a stylised supply curve. Chapter 5 gives their size.

\begin{figure}[htbp]
\centering
\includegraphics[width=0.8\textwidth]{figures/fig_4_5_split.png}
\caption[Exact split of the over-forecast cost into volume and price]{Under pay-as-clear, buying $V_H$ instead of $V_i$ costs the extra volume at the old price plus the price rise on every MW bought. kEUR per derated MW a year against derated GW, stylised supply curve. Source: own illustration of Equation \ref{eq:split}.}
\label{fig:split}
\end{figure}

## Procurement

### The newsvendor rule

TenneT fixes the volume before it knows the true need. Each MW bought costs the clearing price. Each MW short raises LOLE above the standard. To weigh the two, we value a MW short at the standard times VoLL. At the margin, a MW short adds roughly one MWh of unserved energy for each hour of LOLE, so with 4 hours at the standard:
\begin{equation}
c_{\mathrm{short}} = 4 \ \text{h} \times 68{,}887 \ \text{EUR/MWh} = 275.5 \ \text{kEUR/MW/yr}.
\label{eq:cshort}
\end{equation}
If each MW bought costs net CONE, $c_{\mathrm{over}} = 60.2$ kEUR/MW a year, the volume that minimises expected cost is the quantile of the need at the critical fractile:
\begin{equation}
F_V(Q^*) = \frac{c_{\mathrm{short}} - c_{\mathrm{over}}}{c_{\mathrm{short}}} = 1 - \frac{60.2}{275.5} = 0.78.
\label{eq:fractile}
\end{equation}
This closed form assumes a constant price. With a supply curve, the price rises with the volume, and we find the optimum by searching over volumes and computing the expected cost over all draws. The closed form serves as a check: at a constant price the search must reproduce it (Chapter 6).

The cost of shortage in Equation \ref{eq:cshort} is a valuation, not a payment. It weighs a shortfall in the policy comparison. Every volume policy that we report as a design option also meets the 4-hour standard in each draw. TenneT buys the policy volume and tops up to each draw's need where that is higher.

### Two-stage procurement

Belgium buys most of its volume four years ahead and the rest one year ahead. We model the same split. At T-4 TenneT buys a volume $Q_4$ at the pay-as-clear price of the full supply curve, with new build allowed. At T-1 it learns the need $V_i$ of the draw. If $V_i > Q_4$ it buys the rest at T-1. At T-1 new build is no longer possible, so only existing units not contracted at T-4 can offer. Some of those will have closed in the meantime. We assume that 30% of uncontracted existing units mothball before T-1, and sweep 0% and 60%. Any need that T-1 cannot cover is short and valued at $c_{\mathrm{short}}$. The expected cost of a policy is
\begin{equation}
\mathbb{E}[C(Q_4)] = Q_4 P_4(Q_4) + \mathbb{E}\big[Y_i P_1(Y_i)\big] + c_{\mathrm{short}}\, \mathbb{E}\big[\max(V_i - Q_4 - Y_i,\, 0)\big],
\label{eq:twostage}
\end{equation}
with $Y_i$ the volume bought at T-1 and $P_1$ the T-1 price. We compare five policies: buy MVZ high at T-4, buy the P50 need at T-4 and the rest at T-1, the newsvendor volume at T-4 with no T-1 auction, the MVZ high system with MVZ low's data-centre path at T-4, and the two-stage optimum.

## Cost allocation

### User groups

We split Dutch demand in the delivery year into four groups, each with an hourly profile over the 36 ERAA weather years.

- **Households.** The CBS dwellings total of 22.4 TWh on the MFFBAS E1A shape, plus 70% of the ERAA heat-pump demand and 60% of the ERAA electric-vehicle demand (both working assumptions, swept).
- **Industry.** MVZ 2030 high industry and energy, 52.2 TWh, flat.
- **Data centres.** Flat, at the MVZ 2025 value of 8.5 TWh plus each draw's growth since 2025. Allocation uses the P50 draw.
- **Other small users.** All remaining Dutch demand: services, small businesses, agriculture and transport other than home charging, on the residual of the ERAA demand shape.

### Allocation rules

Each rule gives a weight $w_h$ to every hour and allocates the total cost $C$ to group $g$ in proportion to its weighted consumption:
\begin{equation}
S_g = \frac{\sum_h w_h L_{g,h}}{\sum_{g'} \sum_h w_h L_{g',h}}, \qquad \sum_g S_g = 1.
\label{eq:share}
\end{equation}
The sum runs over all hours of all 36 weather years. We test five rules.

- **R0, per kWh.** $w_h = 1$ in every hour. Each group pays its share of energy.
- **R1, top hours.** $w_h = 1$ in the $N$ hours of highest residual load in each weather year, and 0 otherwise, with $N$ of 50, 100, 200 or 500. Residual load is demand minus wind and solar, either for the Netherlands alone or for the combined region of the Netherlands, Belgium, Germany, Great Britain and Denmark.
- **R2 combined, LOLP weight.** The weight is a loss-of-load probability on the combined residual load $R_h$. We add a normal shock for thermal outages with standard deviation $\sigma$ and set a threshold $K$ so that the expected number of scarce hours per weather year equals the MVZ 2030 high LOLE of 10.8 hours:
\begin{equation}
w_h = \Phi\!\left(\frac{R_h - K}{\sigma}\right), \qquad \frac{1}{36} \sum_h w_h = 10.8,
\label{eq:lolp}
\end{equation}
where $\Phi$ is the standard normal distribution function. We take $\sigma$ from the thermal fleet of the five countries in ERAA 2025, as independent 400 MW units each with a 6% outage rate. A sensitivity triples $\sigma$. This is our main cost-reflective rule. Dutch shortages coincide with German ones 98% of the time in MVZ 2026, so the combined region is closer to the hours in which the Netherlands is actually short than the Dutch node alone.
- **R2 on the NL single node.** The same weight, but taken from the single-node model's hourly LOLP. It uses only the model's timing (Section 4.5).
- **R3, planned tariff windows.** Large users (industry and data centres) pay on R2 combined. The small users' combined share under R2 combined is then split between households and other small users by their consumption weighted with the ACM windows. Window $W_k$ gets weight $k$ (linear weights 1 to 5). Two alternatives are swept: steep weights of 0.25, 0.5, 1, 2 and 4, and peak-only weights that count only W5.

R3 is our best reading of the cabinet's rule. Large users would pay on consumption at scarcity, which needs a definition of scarcity, and small users would pay through the time-dependent tariff. The weights are the main open input. All results under R3 sit in the Range tier.

### Household archetypes and levers

We price seven household archetypes under each rule: a base household of 2,650 kWh a year without heat pump or electric vehicle, and the same household with an unmanaged electric vehicle, with smart EV charging that avoids 17:00 to 23:00, with a heat pump, with a flexible heat pump that moves 30% of its winter evening load to the early afternoon, with 4 kWp of rooftop solar, and with solar plus a 5 kWh home battery. The euros an archetype pays are the cost per weighted MWh of its rule times its own weighted consumption. A lever's saving is the difference between two archetypes, for example the electric-vehicle household with and without smart charging.

### Weather bootstrap

Lever rankings could depend on a few extreme weather years. To test this, we resample the 36 weather years with replacement 10,000 times and count how often each lever saves more than another. Because the cost per weighted MWh is common to both levers, the ranking depends only on the weighted kWh each lever removes.

## Headline metric

The headline is the euros per household per year:
\begin{equation}
\mathrm{EUR}_{\mathrm{hh}} = \frac{C \times S_{\mathrm{hh}}}{N_{\mathrm{hh}}},
\label{eq:headline}
\end{equation}
with $C$ the total cost of buying for MVZ high under the chosen design, $S_{\mathrm{hh}}$ the households' share under the chosen rule and $N_{\mathrm{hh}} = 8{,}474{,}674$ households. It excludes VAT. With 21% VAT it is 1.21 times higher.

We decompose it in three ways. The **phantom part** is the share that comes from data-centre demand that is forecast but does not arrive. It is the cost of buying for MVZ high less the mean cost of buying each draw's own need, times the household share, per household. The **price part** is the price term of Equation \ref{eq:split} within the phantom part. The **lever savings** are the archetype differences above. The default view matches the dashboard: the coordinated case, pay-as-clear with the sloped demand curve, R3 with linear weights, and no extra connections beyond the model's draws. Chapter 5 shows the other designs and rules beside it.

## Software and reproducibility

The study runs as one Python pipeline, `python -m src.pipeline`, which runs the steps in order and writes every result to `results/`. The data-centre model, the pool sweep, the volume step, the scarcity weights, the procurement step, the allocation step and the headline each have their own module. Random draws use fixed seeds (20261130 for the demand draws and 20261201 for the weather bootstrap). The Python environment is pinned in `requirements.txt`. A test suite of 47 tests checks, among other things, that the 2025 demand reproduces CBS in every draw, that the cost split of Equation \ref{eq:split} is exact, and that every allocation rule sums to 100%.

Some inputs must be prepared by hand. Elia's website refuses scripts, so the six auction reports must be saved manually, and the ElaadNL profiles are exports from an online tool. `DATA_SOURCES.md` lists these steps. The dashboard reads only `results/`. Appendix E describes the code structure and how to rerun every step.


# Results

This chapter gives the results in the order of the research questions. Each section names its robustness tier from Table \ref{tab:tiers}. Unless stated otherwise, the numbers are the dashboard defaults: the coordinated case, pay-as-clear with the sloped demand curve, R3 with linear window weights, no extra connections beyond the model's draws, and no cap. Demand and volume results use all 10,000 draws. Cost results use the 2,000-draw grid that the dashboard reads, which matches the full run to within a few EUR M.

## Data-centre demand (RQ1)

*Tier: Conditional.* The demand results depend on the queue evidence and on the visible routes of Section 4.2. They are a floor for what those routes can deliver, not a forecast of all routes.

### The distribution to 2035

Figure \ref{fig:fan} shows the demand fan against both MVZ paths, on the growth basis and on the level basis. Table \ref{tab:demand} gives the numbers. In the first delivery year the median draw uses 9.2 TWh (P10 to P90: 7.3 to 10.3 TWh). In 2030 it uses 9.4 TWh (7.4 to 10.6 TWh), an average load of 1,070 MW (850 to 1,210 MW). Growth then slows. The time-bound headroom is used up by 2030, and firm connections in the congested areas do not arrive before 2034. By 2035 the median reaches 10.1 TWh (7.7 to 12.1 TWh).

\begin{figure}[htbp]
\centering
\includegraphics[width=\textwidth]{figures/fig_5_1_fan.png}
\caption[Data-centre demand distribution against MVZ 2026]{On the visible routes, data-centre use grows to about 9.4 TWh in 2030, below both MVZ paths on either basis. TWh per year. Bands: P10 to P90 and P25 to P75 of 10,000 draws. Left: MVZ shifted to the CBS 2025 value (growth basis). Right: MVZ as published (level basis). Source: own model, TenneT (2026b), CBS (2026a).}
\label{fig:fan}
\end{figure}

| Year | Model P10 | Model P50 | Model P90 | MVZ low | MVZ high |
|---------------------------------|-------------|-------------|-------------|-------------|-------------|
| Level, delivery year 2029-30 | 7.3 | 9.2 | 10.3 | 15.0 | 19.5 |
| Level, 2030 | 7.4 | 9.4 | 10.6 | 15.9 | 20.0 |
| Level, 2033 | 7.4 | 9.7 | 11.4 | 20.0 | 24.1 |
| Level, 2035 | 7.7 | 10.1 | 12.1 | 24.1 | 26.8 |
| Growth since 2025, delivery year | 1.7 | 3.5 | 4.7 | 6.5 | 11.0 |
| Growth since 2025, 2030 | 1.8 | 3.7 | 4.9 | 7.4 | 11.5 |
| Growth since 2025, 2033 | 1.8 | 4.0 | 5.7 | 11.5 | 15.6 |
| Growth since 2025, 2035 | 2.0 | 4.4 | 6.4 | 15.6 | 18.3 |

Table: Data-centre electricity use, model against MVZ 2026. TWh per year. Growth is measured from each source's own 2025 base (CBS 5.7 TWh for the model, 8.5 TWh for MVZ). Source: own model, TenneT (2026b), CBS (2026a). \label{tab:demand}

On either basis, MVZ low and MVZ high sit above every one of the 10,000 draws in 2030. On the growth basis, the median draw reaches half of MVZ low's growth and a third of MVZ high's. The comparison is not a verdict on MVZ. MVZ is a scenario study. It does not claim to forecast which queued sites connect. What the comparison shows is that the visible routes cannot deliver the MVZ paths. Some other route would have to.

### How much new load the MVZ paths need

Of the median draw's 2030 load, about 220 MW of growth comes from the existing fleet filling its unused pool (30 to 290 MW). Another 210 MW comes from sites on time-bound headroom (140 to 290 MW). For MVZ low to come true on the growth basis, a further 630 MW of new data-centre load would have to be running in 2030, beyond the model's own draw (P10 to P90: 550 to 820 MW). For MVZ high it would take 1,090 MW (1,020 to 1,290 MW). Figure \ref{fig:needed} compares these amounts.

\begin{figure}[htbp]
\centering
\includegraphics[width=0.85\textwidth]{figures/fig_5_2_needed.png}
\caption[New data-centre load that must run by 2030 for each MVZ path]{MVZ high needs about five times the new load that the visible routes deliver by 2030. Average MW of new data-centre load running in 2030 beyond the model's median draw, growth basis. The visible-routes bar is the load of sites on time-bound headroom. Source: own model, TenneT (2026b).}
\label{fig:needed}
\end{figure}

In contracted MW, at each draw's own utilisation, these amounts are 1,020 MW for MVZ low and 1,780 MW for MVZ high at the median. Put another way, MVZ high's growth of 11.5 TWh by 2030 implies 2,190 MW of new data-centre capacity running at a utilisation of 0.60. That is 15% of the 15 GW in the queue, connected and in use within four years. At a utilisation of 0.44 it would be 2,980 MW, or 20% of the queue. MVZ low needs 1,410 MW at 0.60, or 9% of the queue. None of these is impossible. But the public record of connection dates does not show where these MW would connect.

### Lead time outside the congested areas

The base case gives the queue outside the seven congested areas no connection date. That choice decides more than any other input. Figure \ref{fig:lead} lets those blocks connect after a mean lead time of 2 to 6 years. With a lead time of 6 years the median 2030 use is 10.0 TWh, little above the base. With 5 years it is 12.0 TWh, and with 2 years it is 24.4 TWh, above MVZ high.

\begin{figure}[htbp]
\centering
\includegraphics[width=0.85\textwidth]{figures/fig_5_4_lead.png}
\caption[Data-centre use in 2030 against lead time outside the congested areas]{If the queue outside the seven congested areas connects within about 4.6 years, the median draw reaches MVZ low in 2030. TWh in 2030, median draw, against the mean lead time from request to connection outside the congested areas. MVZ lines on the growth basis. Source: own model, TenneT (2026b).}
\label{fig:lead}
\end{figure}

The median draw reaches MVZ low in 2030 at a lead time of 4.6 years on the growth basis and 3.9 years on the level basis. Those break-even values barely move with the share of data centres in the congested areas. At a share of 34%, 50% and 70% the break-even is 4.59, 4.46 and 4.44 years. So the question of whether MVZ low is plausible becomes a question with an observable answer: do regional grids outside the seven areas connect large users within about four and a half years? No public source answers it today. Grid operators could.

### Unused contracted capacity of the existing fleet

The base draws the existing fleet's unused pool between 0.5 and 1.2 GW. A TenneT study of Noord-Holland suggests that this region alone holds about 2.1 GW of contracted capacity that is not used (TenneT, 2025b). We swept the pool at 2.1 GW and at a national working value of 3.0 GW (Figure \ref{fig:pool}, Table \ref{tab:pool}).

\begin{figure}[htbp]
\centering
\includegraphics[width=0.85\textwidth]{figures/fig_5_3_pool.png}
\caption[Data-centre growth to 2030 for three sizes of the unused pool]{A larger unused pool raises 2030 growth, but no pool size brings any draw to MVZ low at the pace CBS measured. Average MW of growth from 2025 to 2030, median draw with P10 to P90. MVZ growth on the growth basis. Source: own model, TenneT (2025b, 2026b), CBS (2026a).}
\label{fig:pool}
\end{figure}

| Pool | Growth 2030 (MW) | Existing-fleet growth (MW) | X 2030, ICT 0% / 25% (MW) | X delivery year, ICT 0% / 25% (MW) | Only-NL need 2030 (GW) |
|-------------|-----------|------------------|------------------|------------------------|---------------|
| Base, 0.5 to 1.2 GW | 430 (200 to 560) | 220 | 490 / 160 | 450 / 140 | 2.81 |
| 2.1 GW | 540 (460 to 640) | 330 | 370 / 40 | 340 / 30 | 2.93 |
| 3.0 GW | 560 (490 to 650) | 350 | 350 / 20 | 330 / 10 | 2.95 |

Table: Pool sweep. Growth as median with P10 to P90. X and need at the median draw. Source: own model. \label{tab:pool}

A larger pool lifts median growth from 430 MW to 540 MW and 560 MW. It also narrows the spread, because the pool, not the utilisation, then limits growth. No draw at any pool size reaches MVZ low (840 MW of growth) or MVZ high (1,310 MW). The reason is the calibration. The fleet fills its pool at the pace CBS measured in 2025, 12% of the 2025 load in the first year. To reach MVZ low by 2030 from a 2.1 GW pool, the first-year growth would have to be 27.5%. From a 3.0 GW pool it would have to be 24.0%. MVZ high is reachable only from the 3.0 GW pool, at 51.2% in the first year. With the base pool, no pace of fill reaches MVZ low. A large pool therefore makes MVZ more plausible only if the fleet also fills it two to four times faster than it did in 2025.

The pool matters for threshold X. A larger pool leaves less room before the Dutch coordinated need returns: X at the median falls from 160 to 490 MW in the base to 20 to 350 MW at 3.0 GW. Even so, the coordinated need stays at zero in every draw at every pool size. Section 5.2 gives the reason.

### Other sweeps

Table \ref{tab:sweeps} lists the sweeps that move the 2030 median by more than 0.2 TWh. All others stay between 9.2 and 9.9 TWh. They include the realistic-chance cut, the decay rate, the Beta spread, the size of the queue, the open queue at both the net and gross rates, the Noord-Holland cap and later relief years.

| Sweep | 2030 P50 (TWh) |
|-----------------------------------------------------------------|-----------------------------------|
| Base | 9.4 |
| Utilisation fixed at 0.44 / 0.80 | 7.3 / 10.6 |
| No time-bound headroom for data centres / all of it | 7.6 / 11.0 |
| Existing fleet flat at its 2025 load | 7.5 |
| Existing fleet ramps at 6% in year one | 8.7 |
| New sites ramp over 5 years | 8.7 |
| Unused pool 2.1 GW | 10.4 |
| Queue outside the congested areas connects after 6 / 5 / 4 / 3 / 2 years | 10.0 / 12.0 / 15.6 / 20.2 / 24.4 |

Table: Demand sweeps with a material effect on 2030 use. One input changed at a time. Source: own model. \label{tab:sweeps}

Two inputs stand out besides lead time. Utilisation moves 2030 use by more than 3 TWh between its limits, because it scales both the existing fleet's target and every new site. Time-bound headroom moves it by 3.4 TWh between none and all. How TenneT allocates the remaining time-bound capacity between batteries and data centres therefore matters for the first delivery year.

## Dutch capacity need and threshold X (RQ1)

*Tier: Robust.* These results rest on TenneT's two published runs and the identity of Section 4.4. They do not depend on our own adequacy or supply model.

### The gap and the Dutch need

In the first delivery year the median draw sits 0.85 GW below MVZ high (P10 to P90: 0.72 to 1.06 GW). In 2030 the gap is 0.89 GW (0.75 to 1.11 GW). By the identity, each of those GW removes one GW from the Dutch need. In the only-NL case the need for the delivery year falls from 3.64 GW at MVZ high to 2.79 GW at the median draw (2.58 to 2.92 GW, mean 2.77 GW). For 2030 it falls from 3.7 GW to 2.81 GW (2.59 to 2.95 GW).

In the coordinated case TenneT adds 0.4 GW in the Netherlands. Every draw's gap is larger than 0.4 GW, so the Dutch coordinated need is zero in all 10,000 draws (Figure \ref{fig:need}, left). This does not mean that the Netherlands needs no capacity mechanism. The coordinated run still adds 12.8 GW abroad (TenneT, 2026a), and the Dutch existing fleet must stay. It means that on the visible routes the Netherlands needs no added capacity beyond its 2030 fleet, if its neighbours act as TenneT assumes.

\begin{figure}[htbp]
\centering
\includegraphics[width=\textwidth]{figures/fig_5_5_need.png}
\caption[Gap to MVZ high and the Dutch need per draw]{Every draw sits more than 0.4 GW below MVZ high, so the Dutch coordinated need is zero, and it returns only after a further 160 to 490 MW of data-centre load. Left: gap to MVZ high in 2030, MW of flat load, 10,000 draws. Right: Dutch firm capacity to add at the median draw against extra data-centre load. Band: threshold X for an ICT share of 25\% to 0\%. Source: own model, TenneT (2026a, 2026b).}
\label{fig:need}
\end{figure}

### Threshold X

Threshold X is the extra data-centre load that the system can take before the Dutch coordinated need of 0.4 GW returns. Table \ref{tab:x} gives it. In 2030, if all of MVZ's growth in "Datacenters & ICT" is data centres, X is 490 MW at the median draw (350 to 710 MW). If a quarter of that growth is ICT, the MVZ high data-centre path is lower and X falls to 160 MW (20 to 380 MW). In 6.3% of draws it is then below zero. For the delivery year the values are 30 to 40 MW lower.

| Period | ICT share | X P10 (MW) | X P50 (MW) | X P90 (MW) | Draws with X below 0 |
|-----------------------|--------------|--------------|--------------|--------------|----------------------|
| 2030 | 0% | 350 | 490 | 710 | 0% |
| 2030 | 25% | 20 | 160 | 380 | 6.3% |
| Delivery year 2029-30 | 0% | 320 | 450 | 660 | 0% |
| Delivery year 2029-30 | 25% | 10 | 140 | 350 | 7.9% |

Table: Threshold X, the extra data-centre load before the Dutch coordinated need returns. MW of flat load. Source: own model, TenneT (2026a, 2026b). \label{tab:x}

X is the most decision-relevant number in this study. It says how much new data-centre load could connect by 2030 before the Netherlands, in a coordinated Europe, would need to add capacity. It is 160 to 490 MW at the median, which is 3 to 10 sites of 50 MW at full use, or roughly 260 to 790 MW of contracted capacity at a utilisation of 0.62. That is small next to a 15 GW queue. A single regional grid that connects large users faster than we assume could use it up. So the result is robust but not comfortable.

### Three gaps named in the brief

The study brief asked what share of the Dutch need disappears for three gaps between MVZ high and actual demand. Table \ref{tab:q5} answers it for the delivery year.

| Gap (GW) | Only-NL need (GW) | Share of only-NL need gone | Coordinated need (GW) | Share of coordinated need gone |
|------------|----------------|------------------------|--------------------|----------------------------|
| 0.39 | 3.25 | 11% | 0.01 | 97.5% |
| 0.61 | 3.03 | 17% | 0 | 100% |
| 0.87 | 2.77 | 24% | 0 | 100% |

Table: Dutch need for three gaps to MVZ high, delivery year 2029-30. Source: own model, TenneT (2026a). \label{tab:q5}

The contrast between the two cases is the point. In the only-NL case a gap of 0.87 GW removes a quarter of the need. In the coordinated case a gap of 0.4 GW removes all of it. Whether TenneT plans on the only-NL or the coordinated run therefore matters far more for the Dutch volume than any data-centre forecast.

## Cost and the price of over-forecasting (RQ2)

*Tier: Exploratory.* These results depend on our own supply curve. The structure of the results, in particular the size of the price part, is more robust than the euro amounts.

### Where the auction clears

Figure \ref{fig:supply} shows the supply curve with the volumes that meet the standard. Buying for MVZ high, the coordinated case needs 15.3 GW. That is 0.4 GW more than the existing fleet, so the auction must keep some of the gas that would otherwise close. It clears in that block, at 34.8 kEUR/MW a year under the stepped design. The cost is EUR 532 M under the stepped design and EUR 540 M under the sloped design. The only-NL case needs 18.6 GW, beyond all existing and closing capacity. It clears on new OCGT at net CONE, 60.2 kEUR/MW a year, and costs EUR 1,117 M under either design.

\begin{figure}[tbp]
\centering
\includegraphics[width=0.9\textwidth]{figures/fig_5_6_supply.png}
\caption[Supply curve for delivery year 2029-30 with the target volumes]{Buying for MVZ high clears on closing gas in the coordinated case and on new OCGT in the only-NL case, while the median draw's need clears on existing gas. kEUR per derated MW a year against derated GW. Solid lines: volume for MVZ high. Dotted lines: volume for the median draw. Source: own model from TenneT (2026b), Elia (2024) and ENTSO-E (2025).}
\label{fig:supply}
\end{figure}

The median draw's coordinated need of 14.5 GW sits inside the existing gas block. Its price is the bid of the marginal existing gas unit, about 23 kEUR/MW a year. So the move from the median draw to MVZ high crosses a step in the supply curve. That step is where the price part comes from.

### The over-forecast cost and its split

Table \ref{tab:designs} gives the cost of buying for MVZ high, the mean cost of buying each draw's own need, and the difference between them, which is the over-forecast cost. Equation \ref{eq:split} splits it exactly into a volume part and a price part.

\FloatBarrier

| Design | Case | Cost for MVZ high | Mean cost of own need | Over-forecast cost | Volume part | Price part | Price share |
|-------------|--------------|------------|---------------|-----------------|---------|---------|---------|
| Sloped (default) | Coordinated | 540 | 345 | 195 | 18 | 176 | 91% |
| Sloped, cap 30 | Coordinated | 467 | 345 | 122 | 19 | 103 | 84% |
| Sloped, cap 25 | Coordinated | 390 | 343 | 48 | 20 | 28 | 58% |
| Stepped | Coordinated | 532 | 330 | 202 | 20 | 183 | 90% |
| Pay-as-bid | Coordinated | 227 | 203 | 25 | 12 | 13 | 51% |
| Sloped (default) | Only NL | 1,117 | 880 | 237 | 38 | 199 | 84% |
| Stepped | Only NL | 1,117 | 734 | 382 | 35 | 347 | 91% |
| Pay-as-bid | Only NL | 360 | 310 | 50 | 15 | 35 | 69% |

Table: Cost of buying for MVZ high and its over-forecast part by pricing design. EUR M per year, mean over draws. Caps apply to existing units, in kEUR/MW a year. Pay-as-bid assumes truthful bids and is a lower bound. Source: own model. \label{tab:designs}

In the default design the over-forecast cost is EUR 195 M a year, 36% of the total. Of that, EUR 18 M is the volume part, the extra 0.85 GW paid at the median draw's price. EUR 176 M, or 91%, is the price part: the higher price paid on all 15.3 GW because the extra MW reach the closing-gas block. The pattern holds in every pay-as-clear design and in both cases (Figure \ref{fig:designs}). Over-forecasting data-centre demand costs consumers mainly through the price, not through the MW.

Three design results follow.

1. **Caps on existing units cut the coordinated over-forecast cost.** A cap of 30 kEUR/MW a year cuts it from EUR 195 M to EUR 122 M, and a cap of 25 to EUR 48 M. The cap limits the closing-gas bid, and that bid sets the price at MVZ high. In the only-NL case the cap does the opposite. The price at MVZ high is still net CONE, while the price of each draw's own need falls. The over-forecast cost rises from EUR 237 M to EUR 262 M with a cap of 25.
2. **The sloped curve barely changes the coordinated cost but lowers the only-NL over-forecast cost.** In the only-NL case the stepped design pays net CONE only when new build is marginal, while the sloped curve pays close to net CONE for most draws. So the own-need cost is higher and the over-forecast cost lower under the sloped curve.
3. **Pay-as-bid gives the lowest numbers, but they are a lower bound.** With truthful bids the coordinated cost is EUR 227 M. Real bidders would raise their bids towards the expected clearing price, so the real cost would lie between this and pay-as-clear.

\begin{figure}[htbp]
\centering
\includegraphics[width=\textwidth]{figures/fig_5_7_designs.png}
\caption[Over-forecast cost by pricing design, split into volume and price]{Under pay-as-clear, nine tenths of the over-forecast cost is a higher price on all MW, not the extra MW. EUR M per year, mean over 10,000 draws, so values differ from Table \ref{tab:designs} by up to EUR 5 M. Labels give the price part as a share of the total. Source: own model.}
\label{fig:designs}
\end{figure}

### Extra connections

The over-forecast cost assumes that the model's draws are the truth. Figure \ref{fig:connection} adds extra new data-centre load beyond each draw. In the coordinated sloped case the over-forecast cost falls from EUR 195 M with no extra load to EUR 80 M with 250 MW, EUR 14 M with 500 MW, about EUR 4 M with 750 MW, and below zero with 1,000 MW. At 500 MW only 37% of draws still clear below the price of buying for MVZ high.

\begin{figure}[htbp]
\centering
\includegraphics[width=0.85\textwidth]{figures/fig_5_8_connection.png}
\caption[Over-forecast cost against extra data-centre connections]{The over-forecast cost falls to almost zero once about 750 MW of extra data-centre load runs by 2030. EUR M per year against extra average MW running by 2030 beyond the model's draws. Source: own model.}
\label{fig:connection}
\end{figure}

If a quarter of MVZ's "Datacenters & ICT" growth is ICT, the MVZ high data-centre path is lower, and so is the over-forecast cost. Under the stepped design it falls to EUR 178 M in the coordinated case and to EUR 60 M in the only-NL case.

### Market assumptions

Four market assumptions move the cost of buying for MVZ high under the stepped design. If none of the closing gas can be kept, the coordinated case clears on new OCGT and costs EUR 922 M. If closing gas earns nothing in the energy market, its bid rises and the coordinated cost is EUR 710 M. With Elia-style derating instead of MVZ's, the coordinated cost is EUR 631 M and the only-NL cost EUR 1,423 M. With a new OCGT energy rent of 0% or 40%, the only-NL cost is EUR 1,314 M or EUR 788 M. The share of fixed cost that existing units earn in the energy market has no effect on the coordinated cost at MVZ high, because closing gas sets the price there. Section 7.1 shows how these assumptions carry through to the household bill.

### A check against Belgium and the cabinet

Our coordinated average price at MVZ high, about 35 kEUR/MW a year, compares with the Belgian Y-4 average of 27.3 kEUR/MW for 2029-30 and the Y-1 average of 14.0 for 2026-27 (Elia, 2025). Our price is higher because the Dutch volume reaches closing gas. The cabinet put the cost at roughly EUR 300 to 600 M a year (Ministerie van Klimaat en Groene Groei, 2026a). Our coordinated range, from EUR 345 M for the mean own need to EUR 540 M for MVZ high, sits inside it. The only-NL case, at EUR 1,117 M, sits well above it.

## Procurement under uncertainty (RQ2)

*Tier: Exploratory.* The policy comparison uses the stepped design, a mothball rate of 30% and no extra connections. Figure \ref{fig:policies} and Table \ref{tab:policies} give the expected cost of five policies.

\begin{figure}[htbp]
\centering
\includegraphics[width=\textwidth]{figures/fig_5_9_policies.png}
\caption[Expected cost of five procurement policies]{In the coordinated case, splitting the purchase between T-4 and T-1 saves about EUR 210 M a year against buying MVZ high at T-4. EUR M per year, stepped design, 30\% of uncontracted units mothball before T-1. The shortfall value is the valuation of Equation \ref{eq:cshort}, not a payment. Source: own model.}
\label{fig:policies}
\end{figure}

| Policy | Coordinated | Only NL |
|---------------------------------------------------------------|----------------------|---------------|
| Buy MVZ high at T-4 | 532 | 1,117 |
| MVZ high system with MVZ low's data-centre path, at T-4 | 343 | 1,086 |
| P50 need at T-4, rest at T-1 | 333 | 622 |
| Newsvendor volume at T-4, no T-1 | 336 | 622 |
| Two-stage optimum | 321 | 622 |

Table: Expected cost of five procurement policies. EUR M per year, stepped design. Source: own model. \label{tab:policies}

**Coordinated case.** Buying MVZ high at T-4 costs EUR 532 M. Every other policy costs EUR 321 to 343 M. The two-stage optimum buys 13.65 GW at T-4 and on average 0.79 GW at T-1, for EUR 321 M. It saves EUR 211 M a year, or 6.7 EUR per average household under R3. Its T-4 volume is below the existing fleet. It leaves part of the existing gas to the T-1 auction, where it competes only with other existing units. The newsvendor volume at T-4 costs EUR 336 M, but it leaves 8% of draws short of the standard. Buying for MVZ low's data-centre path at T-4 costs EUR 343 M. With no mothballing before T-1 the optimum falls to EUR 312 M.

**Only-NL case.** Here the three uncertainty-aware policies all cost EUR 622 M. The reason is that new OCGT is marginal for every draw, so the price is close to constant at net CONE. With a constant price the two-stage problem collapses to the newsvendor problem, and the critical fractile of Equation \ref{eq:fractile} gives the answer. The saving against MVZ high is EUR 495 M a year. Buying for MVZ low's data-centre path saves only EUR 31 M, because MVZ low still lies far above every draw.

**A warning.** The two-stage optimum is optimal for the model's own distribution. If that distribution is too low, the optimum is too low. With 500 MW of extra data-centre load beyond the draws, the only-NL two-stage optimum falls 0.41 GW short in every draw. An optimum fitted to one forecast must not replace the T-1 top-up rule that protects the standard. Every policy in this study therefore tops up to each draw's need where that is higher (Section 4.7).

## Who pays (RQ3)

*Tier: Range.* The shares depend on the scarcity definition and, for small users, on tariff weights that are not yet public.

### Which hours are scarce

The definition of scarcity changes which hours count. Under the top 100 hours of Dutch residual load (R1 NL), 48% of the hours fall between 17:00 and 22:00 and 29% between 07:00 and 10:00. Under the top 100 hours of the combined region, 57% fall in the evening and 19% in the morning. Only 44 of the 100 hours are the same. Under every definition, 99% of scarce hours fall between October and March. The combined region puts more weight on the winter evening, when household demand peaks.

### Group shares

Figure \ref{fig:shares} gives the shares of the four groups under each rule. Households pay 23.3% of the cost per kWh (R0). Every scarcity rule raises that share: to 28.4% to 30.1% under the Dutch single node and the top 100 hours, and to 32.5% under R2 combined. Under R3 with linear weights the household share is 26.9%. Steep weights give 28.7%, and peak-only weights give 34.5%. Industry pays 29.2% under R2 combined and R3, against 34.3% per kWh. Data centres pay 6.7% under R2 combined and R3, against 7.9% per kWh, because flat load is a smaller share of demand in peak hours than in an average hour.

\begin{figure}[htbp]
\centering
\includegraphics[width=0.95\textwidth]{figures/fig_5_10_shares.png}
\caption[Cost shares of the four user groups under each allocation rule]{Every scarcity rule shifts cost towards households, from 23\% per kWh to between 27\% and 35\%. Share of total cost, median data-centre draw. R3 shares of industry and data centres equal R2 combined by construction. Source: own model, ERAA 2025, MFFBAS (2026), ACM (2026a).}
\label{fig:shares}
\end{figure}

R3 gives households a lower share than R2 combined. Under the ACM windows, households and other small users are weighted by their own use in the five windows. The likely reason is that other small users use relatively more electricity in the daytime windows, which carry a weight above zero under linear weights, so cost moves from households to them. With peak-only weights the household share is above R2 combined. The window weights are therefore the largest open input for the household share. Tripling the outage spread $\sigma$ in R2 moves the household share by only 0.2 points, to 32.3%.

### Archetypes

Figure \ref{fig:archetypes} gives what seven household archetypes pay in the coordinated default. The base household of 2,650 kWh pays 10.9 EUR a year under R3 and 13.2 EUR under R2 combined. An unmanaged electric vehicle adds about 9.5 EUR under R3 and 12.7 EUR under R2 combined. A heat pump adds 11.8 EUR and 15.9 EUR. Rooftop solar cuts the bill by 3.3 EUR under R3, because R3 gives daytime hours a weight above zero, but by only 0.5 EUR under R2 combined, because the scarce hours are winter evenings without sun.

\begin{figure}[htbp]
\centering
\includegraphics[width=0.95\textwidth]{figures/fig_5_11_archetypes.png}
\caption[Euros per year for seven household archetypes]{A household with a heat pump or an unmanaged electric vehicle pays about twice what the base household pays, and the rule decides how much smart charging and flexibility save. EUR per household per year excluding VAT, coordinated case, sloped design, cost EUR 540 M. Source: own model.}
\label{fig:archetypes}
\end{figure}

### Levers

Figure \ref{fig:levers} gives the saving of each household lever. The ranking depends on the rule. Under R3 the home battery saves 4.6 EUR a year, while smart EV charging and a flexible heat pump save 0.3 EUR each. Smart charging and the flexible heat pump move load between hours whose window weights differ less than their scarcity weights under R2 combined, so under R3 they gain little. Under R2 combined the battery saves 8.0 EUR, smart charging 6.1 EUR and the flexible heat pump 2.5 EUR. Under the Dutch single node the order changes: smart charging saves 2.7 EUR and the battery only 0.5 EUR.

\begin{figure}[htbp]
\centering
\includegraphics[width=0.85\textwidth]{figures/fig_5_12_levers.png}
\caption[Household lever savings under the planned windows and the cost-reflective rule]{Under the planned tariff windows only the home battery saves more than a few tens of cents, while under the cost-reflective rule smart charging saves 6.1 EUR. EUR per household per year excluding VAT, coordinated case. Source: own model.}
\label{fig:levers}
\end{figure}

The weather bootstrap tests whether the battery's lead is robust. Under R2 combined the battery saves more than smart charging in 99.98% of 10,000 resamples of the 36 weather years. It wins in 25 of the 36 years. With three times the outage spread, and under the top 100 combined hours, it wins in 100% of resamples. Under the Dutch single node it wins in none. There it wins in only 4 of 36 years, and 3 years have no scarcity at all. The ranking is thus robust to the weather but not to the definition of scarcity. Which lever helps most depends on whether scarcity is defined for the Netherlands alone or for the region around it.

## Euros per household (combined question)

*Tier: Range, on an Exploratory cost.* In the default view the average household pays 17.2 EUR a year, or 20.8 EUR with 21% VAT. Under R2 combined it pays 20.7 EUR, or 25.1 EUR with VAT. In the only-NL case the amounts are 35.5 EUR under R3 and 42.9 EUR under R2 combined, or 43.0 EUR and 51.9 EUR with VAT. The lowest value in the grid is 8.7 EUR, for pay-as-bid in the coordinated case under R2 combined, and it is a lower bound.

### The phantom part

Of the 17.2 EUR, 6.2 EUR comes from phantom demand: the data-centre demand that MVZ high expects but the draws do not. Figure \ref{fig:waterfall} shows the split. Each draw's own need costs 11.0 EUR per household. The phantom volume part adds 0.6 EUR and the phantom price part 5.6 EUR. Under R2 combined the phantom part is 7.5 EUR. In the only-NL case it is 7.5 EUR under R3 and 9.1 EUR under R2 combined.

\begin{figure}[htbp]
\centering
\includegraphics[width=0.8\textwidth]{figures/fig_5_13_waterfall.png}
\caption[Decomposition of the household bill into own need and phantom demand]{About a third of the household bill pays for data-centre demand that the draws do not show, and almost all of that third is a higher price rather than extra MW. EUR per household per year excluding VAT, coordinated case, sloped design, R3 linear weights. Source: own model.}
\label{fig:waterfall}
\end{figure}

### What each lever removes

Table \ref{tab:hhlevers} sets the system levers beside the household levers. Each saving is against the default of 17.2 EUR under R3 and 20.7 EUR under R2 combined.

| Lever | Saving under R3 (EUR) | Saving under R2 combined (EUR) |
|-----------------------------------------------------|-------------------|----------------------------|
| Pay-as-bid instead of pay-as-clear (lower bound) | 9.9 | 12.0 |
| Two-stage procurement instead of MVZ high at T-4 (stepped) | 6.7 | 8.1 |
| Buy for MVZ low's data-centre path, stepped design | 6.0 | 7.3 |
| Cap existing units at 25 kEUR/MW a year | 4.8 | 5.7 |
| Buy for MVZ low's data-centre path, sloped design | 0.6 | 0.7 |
| Home battery with solar | 4.6 | 8.0 |
| Smart EV charging | 0.3 | 6.1 |
| Flexible heat pump | 0.3 | 2.5 |

Table: Savings per household per year from system and household levers. EUR excluding VAT, coordinated case. Household levers are the saving for a household that has the device. Source: own model. \label{tab:hhlevers}

Two results stand out. First, buying for MVZ low's data-centre path saves 6.0 EUR under the stepped design but only 0.6 EUR under the sloped design. Under the sloped curve a lower target moves the clearing point much less than under a vertical demand line, so the price barely changes. The saving depends on the width of the curve. In the coordinated case without cap, a width of 0.25 GW saves EUR 48 M, widths of 0.5 and 1 GW save EUR 18 M, and a vertical curve saves EUR 189 M. Second, the system levers act on every household, while the household levers act only on households with the device. For the average household, the design of the auction matters more than any device it owns.

# Validation

## Internal checks

The code carries 47 automated tests. Five of them check results that this report relies on.

1. **CBS 2025.** Every draw reproduces the CBS 2025 value of 5.664 TWh (\path{test_2025_reproduces_cbs}).
2. **The identity.** In the single-node model, adding 1,000 MW of flat data-centre load raises the perfectly firm capacity needed for the standard by 1,000 MW, within the 25 MW tolerance of the search (\path{test_flat_load_and_firm_capacity_cancel}). This is a numerical check of Equation \ref{eq:identity}, not a proof. The proof is in Section 4.4.
3. **The cost split.** The volume part and the price part sum to the over-forecast cost with no residual, in every draw and every design (\path{test_cost_split_is_exact}).
4. **The newsvendor rule.** With a constant price, the search over volumes reproduces the closed form of Equation \ref{eq:fractile}: 14.549 GW against 14.550 GW in the coordinated case, and 17.791 GW against 17.791 GW in the only-NL case (\path{test_newsvendor_closed_form_matches_simulation}).
5. **Shares.** Every allocation rule gives shares that sum to one (\path{test_shares_sum_to_one}).

The demand model has one more check. Its structure for queue attrition was tested out of sample on the AEP Ohio case, where 57% of requested data-centre MW left once a take-or-pay tariff applied (AEP Ohio, 2025). The case was not used to fit the parameters.

## The single-node model and what its failure means

Section 4.5 showed that our single-node model fits MVZ 2030 high at 11.1 hours against TenneT's 10.8, within 0.27 standard errors, but fails MVZ low by 7.1 standard errors and fails 2028 altogether. Its response to added capacity is about seven times steeper than MVZ's. Three consequences follow for this study.

First, no volume result uses it. The Dutch need comes from TenneT's runs through the identity, which holds in TenneT's coupled model as much as in ours. So the failure does not touch the Robust tier.

Second, one allocation rule uses its timing. R2 on the NL single node, and the lever ranking under it, rest on the hours in which our model is short. Those hours are plausible, with 99% of them in the winter half-year. But a model that cannot reproduce MVZ's sensitivity may not reproduce its timing either. That is one reason we prefer R2 combined. In MVZ 2026, Dutch shortages coincide with German ones 98% of the time (TenneT, 2026a), and the combined region captures that.

Third, the failure is a finding in its own right. A study that sizes Dutch capacity with a single node and a fixed import level, and calibrates it to one LOLE value, would find a need near 0.5 GW where MVZ finds 3.7 GW in the only-NL case. Any such estimate should be read with that bias in mind.

## External benchmarks

Three external checks support the cost results, although none of them validates the Exploratory tier.

- **Belgian prices.** Our coordinated average price at MVZ high, about 35 kEUR/MW a year, is above the Belgian Y-4 average for 2029-30 (27.3) and the Y-1 average for 2026-27 (14.0) (Elia, 2025). In our model the difference comes from the closing-gas block, which the Dutch volume must reach.
- **The cabinet range.** The coordinated cost of EUR 345 to 540 M sits inside the cabinet's range of EUR 300 to 600 M (Ministerie van Klimaat en Groene Groei, 2026a). The only-NL cost of EUR 1,117 M sits above it. Either the cabinet assumes a coordinated Europe, or it assumes a lower price.
- **The timing of scarcity.** Under every rule, 99% of scarce hours fall between October and March. That is where a winter-peaking system with a large share of solar power should be short.

What we could not check is the supply curve itself. The bids of Dutch units are not public, and nor are their energy-market rents. Section 7.1 shows which of these assumptions matter.

# Discussion

## What drives the household bill

Figure \ref{fig:tornado} ranks the assumptions by their effect on the default household bill of 17.2 EUR. The largest is whether the gas that MVZ expects to close by 2030 can be kept by a capacity contract. If none of it can, the coordinated volume clears on new OCGT and the bill rises to 29.3 EUR. If the closing gas earns nothing in the energy market, its bid rises and the bill is 22.7 EUR. The R3 window weights move it to 18.3 EUR with steep weights and to 22.0 EUR with peak-only weights. Elia-style derating raises it to 20.3 EUR. The width of the sloped curve and the energy rent of new OCGT move it by less than 0.4 EUR. The energy-market share of existing units and a lower global cap have no effect, because neither changes the closing-gas bid that sets the price.

\begin{figure}[htbp]
\centering
\includegraphics[width=\textwidth]{figures/fig_7_1_tornado.png}
\caption[Sensitivity of the household bill to the main assumptions]{Whether closing gas can be kept on a capacity contract moves the household bill more than any other assumption. EUR per household per year excluding VAT, coordinated case, sloped design, R3. Blue: the low setting is below the default. Vermillion: above it. Source: own model, values in \texttt{report/figures/tornado\_values.csv}.}
\label{fig:tornado}
\end{figure}

The data-centre forecast is not on this chart, because it is the subject of the whole study. Its effect through the phantom part is 6.2 EUR in the default, about the size of the window-weight effect. Its effect through the coordinated-versus-only-NL choice is larger. The bill doubles from 17.2 EUR to 35.5 EUR if TenneT buys for the only-NL run. That choice is a policy decision, not a forecast, and it sits outside every sensitivity in this study.

## Phantom demand is a price effect

The PJM debate frames over-forecasting as over-procurement: too many MW bought (Wilson, 2020). Our results add a second channel that is larger in the Dutch case. Under pay-as-clear, the extra MW are cheap, but they move the clearing price for all MW. In the default, 91% of the over-forecast cost is price. The same holds in the only-NL case, at 84%.

This has two practical consequences. First, it matters where on the supply curve the forecast error lands. An over-forecast that stays inside a flat part of the curve costs little. One that crosses a step, as from existing gas to closing gas, costs a lot. Second, the most effective protection is in the auction design rather than in the forecast. A cap on existing units, a sloped curve of the right width or a T-1 auction for the uncertain part each limit how far a forecast error can lift the price.

## How firm the demand result is

The demand distribution is conditional on the visible routes. It is a floor, and we have tried to say so wherever it appears. Three things could raise it. Regional grids outside the seven congested areas could connect large users faster than we assume. The break-even lead time for MVZ low is about 4.6 years. TenneT could allocate more of the remaining time-bound headroom to data centres. And the existing fleet could fill a larger pool faster than CBS measured in 2025.

None of these routes is ruled out. But none is visible in the public record either. The honest reading is not that MVZ is too high. It is that the public evidence does not show where MVZ's growth would connect, and that the gap is large enough to change the Dutch volume. On the robust side, threshold X gives a number that does not depend on how the gap closes. If more than 160 to 490 MW of extra data-centre load connects by 2030, the Dutch coordinated need returns.

## Coordinated or only NL

The largest single number in this study is not about data centres. It is the difference between TenneT's two runs. In the only-NL run the Netherlands must add 3.7 GW in 2030. In the coordinated run it must add 0.4 GW, and neighbours add 12.8 GW. The cabinet's cost range fits the coordinated case. We cannot tell from the public documents which case TenneT will size the first auction on. We recommend that the choice be made explicit and published, with the volume it implies (Chapter 8).

## The reliability standard

Chapter 2 noted that, with the inputs of this study, the ratio of net CONE to VoLL is about 0.9 hours, far below the Dutch standard of 4 hours. The cabinet's November letter says the standard will be reviewed (Ministerie van Klimaat en Groene Groei, 2026b). Every volume in this study is sized to 4 hours, because TenneT's runs are. A tighter standard would raise the volume in every draw, and it would raise it by more than any plausible error in the data-centre forecast. We cannot size that effect from the published runs, which target 4 hours only. The identity would still hold. Threshold X would then be measured against a larger coordinated need, and the shortage value of Equation \ref{eq:cshort} would change with the standard. The order of the decisions matters. The standard should be set before the first volume is fixed, or the first auction will be sized for a target that is about to move.

## Limitations

The main limits are listed below, in rough order of their effect on the headline.

1. **Supply curve.** Bids, energy-market rents and the availability of closing gas are working assumptions. They drive the Exploratory tier. The tornado shows the range.
2. **Tariff weights.** The weights that will turn the ACM windows into cost shares are not public. R3 uses linear weights and sweeps two alternatives.
3. **Only data centres are uncertain.** Other demand, weather, imports and the fleet stay at their MVZ values. The demand-side uncertainty in the volume is therefore understated. Our result is the part of it that comes from data centres.
4. **The identity is exact only for flat load and perfectly firm capacity.** Data-centre load varies a little with cooling and workload. At winter scarcity, cooling demand is low, so the identity if anything overstates the need per MW.
5. **2033 and 2035 have no capacity need.** TenneT published no valid run for those years after the correction (Section 4.4 and Appendix F).
6. **Single delivery year.** We study one delivery year. Contracts for new build that span several delivery years could change the case for new build in the only-NL case.
7. **Storage in long cold spells.** R2 combined does not model storage that runs empty in long cold and still spells across Europe. This may flatter the home battery.
8. **Public data only.** No confidential queue data or grid-operator plans were used. Connection dates outside the seven congested areas are the most valuable missing input.

## Relation to the literature

The study extends three strands of work. On capacity mechanisms, it applies the Belgian sloped demand curve to the Dutch case and shows that its width changes how much a lower volume target saves. On demand forecasting, it carries the PJM over-procurement argument to a European setting and separates the volume and price parts exactly. On cost allocation, it tests the cabinet's rule under several definitions of scarcity and finds that the lever ranking depends on whether scarcity is defined nationally or regionally. That last result has not, to our knowledge, appeared in the Dutch debate on time-dependent tariffs.

# Conclusions and recommendations

## Answers to the research questions

**RQ1 (volume).** On the visible routes, Dutch data-centre use reaches 9.2 TWh in delivery year 2029-30 (P10 to P90: 7.3 to 10.3 TWh), 9.4 TWh in 2030, 9.7 TWh in 2033 and 10.1 TWh in 2035. Every draw sits below both MVZ paths. For MVZ high to come true by 2030, a further 1,090 MW of new load would have to run beyond the median draw. By the identity, each MW of flat load needs one MW of perfectly firm capacity. The only-NL need for the delivery year falls from 3.64 GW at MVZ high to 2.79 GW at the median draw. The coordinated need of 0.4 GW falls to zero in every draw and returns only after a further 160 to 490 MW of data-centre load. That threshold is the most robust and the most useful number in this study.

**RQ2 (procurement).** Buying for MVZ high in the coordinated case costs about EUR 540 M a year, of which EUR 195 M pays for demand that the draws do not show. About 91% of that is a higher price on all MW, not the cost of the extra MW. A split between T-4 and T-1 saves about EUR 211 M a year in the coordinated case and EUR 495 M in the only-NL case, provided the T-1 auction tops up to the true need. These euro amounts depend on our supply curve and are exploratory.

**RQ3 (who pays).** Every scarcity rule shifts cost towards households. Their share rises from 23% per kWh to 27% under the planned windows with linear weights and to 33% under the cost-reflective rule. The base household pays 10.9 EUR a year under the planned windows. A home battery saves 4.6 EUR. Smart EV charging saves 0.3 EUR under the planned windows but 6.1 EUR under the cost-reflective rule. The lever ranking is robust to the weather but not to the definition of scarcity.

**Combined.** The average household pays 17.2 EUR a year excluding VAT, or 20.8 EUR with VAT, in the coordinated default. About 6.2 EUR of that pays for phantom data-centre demand. In the only-NL case the bill is about twice as high, at 35.5 EUR. The auction design removes more than any household device: pay-as-bid would remove at most 9.9 EUR, two-stage procurement 6.7 EUR, and a cap of 25 kEUR/MW on existing units 4.8 EUR.

## Recommendations

For TenneT and the ministry:

1. **Publish which run sizes the first auction.** The difference between the coordinated and only-NL runs doubles the household bill. It should be an explicit, public choice.
2. **Track threshold X.** Report each year how much new data-centre load has connected since 2025, against the 160 to 490 MW margin. If connections approach it, the Dutch coordinated need returns.
3. **Buy the uncertain part at T-1.** Buying the median need at T-4 and topping up at T-1 removes most of the over-forecast cost. The T-1 top-up must stay, because an optimum fitted to one forecast can fall short.
4. **Consider a cap on existing units.** In the coordinated case a cap of 25 to 30 kEUR/MW a year cuts the over-forecast cost by EUR 73 to 147 M a year.
5. **Publish connection lead times outside the congested areas.** The break-even of about 4.6 years makes MVZ low testable. Grid operators hold the data.

For ACM and the network operators:

6. **Choose the scarcity definition before the tariff weights.** A regional definition rewards smart charging. The planned windows reward batteries. Households should know which behaviour the tariff rewards before they invest.
7. **Publish the window weights early.** They move the household share by more than seven points.

## Future work

Four extensions would make the results firmer. A coupled adequacy model, or TenneT's own runs for more volumes, would replace the identity with a full response curve and add 2033 and 2035. Public bids from the first Dutch auction would replace the working supply curve. Connection dates from regional grid operators would replace the visible-routes floor with a forecast. And a multi-year procurement model would test whether contracts for new build change the only-NL result.

# References {-}

All web sources were accessed on 30 November 2026 unless stated otherwise.

\begingroup
\setlength{\parindent}{-1.5em}
\setlength{\leftskip}{1.5em}

ACER. (2020). *Decision No 23/2020 of 2 October 2020 on the methodology for calculating the value of lost load, the cost of new entry, and the reliability standard*. European Union Agency for the Cooperation of Energy Regulators. https://www.acer.europa.eu/sites/default/files/documents/Individual%20Decisions/ACER%20Decision%2023-2020%20on%20VOLL%20CONE%20RS_1.pdf (accessed 1 December 2026)

ACM. (2026a). *Wijzigingsopdracht voorstel volume- en tijdsafhankelijke tarieven voor kleine aansluitingen* (ACM/UIT/683602, 21 July 2026). Autoriteit Consument & Markt. https://www.acm.nl/system/files/documents/wijzigingsopdracht-voorstel-volume-en-tijdsafhankelijke-tarieven-voor-kleine-aansluitingen_0.pdf

AEP Ohio. (2025). *Data center tariff load study letter* (7 November 2025). https://www.aepohio.com/lib/docs/ratesandtariffs/ohio/AEP-Ohio_DCT_Load_Study_Letter_25.11.7.pdf (accessed 1 December 2026)

Berenschot (Meijering, A., & van Leeuwen, M.). (2026). *Financiële effecten tijdsafhankelijke nettarieven voor huishoudens: Eindrapport* (21 August 2026). Tweede Kamer, 2026D43639. https://www.tweedekamer.nl/downloads/document?id=2026D43639

CBS. (2026a, November 18). *Data centres consume 5 percent of the Netherlands' electricity*. Statistics Netherlands. https://www.cbs.nl/en-gb/news/2026/47/data-centres-consume-5-percent-of-the-netherlands-electricity

CBS. (2026b). *Huishoudens, table 86290NED* [Data set, CC BY 4.0]. Statistics Netherlands. https://opendata.cbs.nl/ODataApi/odata/86290NED

CBS. (2026c). *Energiebalans, table 83989NED* [Data set, CC BY 4.0]. Statistics Netherlands. https://opendata.cbs.nl/ODataApi/odata/83989NED

ElaadNL. (2025). *Charging profiles generator* [Online tool, update November 2025, exported 30 November 2026]. https://elaad.nl/en/data/tools-dashboards

Elia. (2024). *CRM calibration: assumptions workbook and explanatory note for the Y-4 auction for delivery period 2029-2030* [Public consultation, 12 April 2024]. Elia Transmission Belgium. https://www.elia.be/-/media/project/elia/elia-site/public-consultations/2024/20240412_crm_explanatory_note_dy2026_y-1_dy2027_y-2_dy2029_y-4_auction_en.pdf

Elia. (2025). *CRM auction results: Y-1 2026-2027, Y-2 2027-2028 and Y-4 2029-2030* [Auction reports, October 2025]. https://www.elia.be/en/grid-data/adequacy/crm-auction-results

Elia. (2026). *CRM auction results: Y-1 2027-2028, Y-2 2028-2029 and Y-4 2030-2031* [Auction reports, October 2026]. https://www.elia.be/en/grid-data/adequacy/crm-auction-results

Ember. (2025). *Grids for data centres in Europe* (June 2025). https://ember-energy.org/app/uploads/2025/06/Grids-for-data-centres-in-Europe.pdf

ENTSO-E. (2025). *European Resource Adequacy Assessment 2025: Data release* (demand, PECD, economic and technical parameters, other data, dashboard raw data). https://eepublicdownloads.blob.core.windows.net/public-cdn-container/clean-documents/sdc-documents/ERAA

Flexcity. (2026). *CRM: presentation for COGEN Vlaanderen* (21 May 2026). https://cdn.nimbu.io/s/uo3nd3c/assets/1779350442478/20260521-crm-flexcity-cogen-vlaanderen.pdf

Gadget Review. (2026, October 16). *Nearly a third of Dutch grid waiting list is taken up by data centers*. https://www.gadgetreview.com/nearly-a-third-of-dutch-grid-waiting-list-is-taken-up-by-data-centers

Guidehouse & Frontier Economics. (2026). *Onderzoek naar capaciteitsmechanismen voor Nederland* (January 2026). https://zoek.officielebekendmakingen.nl/blg-1234978.pdf

IEA. (2025). *Energy and AI* (April 2025). International Energy Agency. https://www.iea.org/reports/energy-and-ai/executive-summary (accessed 1 December 2026)

Joint Consumer Advocates. (2024). *Complaint of the Joint Consumer Advocates against PJM Interconnection, L.L.C.* (FERC Docket EL24-118-000, 29 July 2024). https://pjm.com/-/media/documents/ferc/filings/2024/20240729-el24-118-000.ashx (accessed 1 December 2026)

KNMI. (2026). *Uurgegevens van het weer in Nederland, station De Bilt (260)* [Data set, CC BY 4.0]. https://cdn.knmi.nl/knmi/map/page/klimatologie/gegevens/uurgegevens

Marietta Times. (2026, February). *AEP Ohio says new data center tariff is working, critics aren't buying it*. https://www.mariettatimes.com/news/2026/02/aep-ohio-says-new-data-center-tariff-is-working-critics-arent-buying-it (accessed 1 December 2026)

MFFBAS. (2026). *Profielen elektriciteit 2026, version 1.01*. https://energiedatawijzer.nl/app/uploads/Documenten/Profielen/Profielen/Profielen-elektriciteit-2026-v1.01.zip

Ministerie van Klimaat en Groene Groei. (2026a). *Voorzieningszekerheid van elektriciteit* [Letter to parliament, 19 June 2026]. https://app.1848.nl/static/pdf/ce/e9/cee95b0393b9944f20ec263579ebe6db0f04ca17.pdf

Ministerie van Klimaat en Groene Groei. (2026b). *Voortgang capaciteitsmechanisme* [Letter to parliament, Kamerstuk 29023 nr. 753, 3 November 2026]. https://www.tweedekamer.nl/downloads/document?id=2026D54980

Ministerie van Klimaat en Groene Groei. (2026c). *Kabinetsreactie ontwikkeling tijdsafhankelijke nettarieven* (15 September 2026). https://www.eerstekamer.nl/brief_in/20260915/kabinetsreactie_ontwikkeling/f=/vn0za1ufw3uv.pdf

Netbeheer Nederland. (2026a). *Scenario's editie 2025: Verkenning vertraagde transitie* (April 2026). https://www.netbeheernederland.nl/sites/default/files/2026-04/netbeheer_nederland_scenarios_editie_2025_-_verkenning_vertraagde_transitie.pdf

Netbeheer Nederland. (2026b). *Codewijzigingsvoorstel uitbreiding GOTORK transmissiesysteembeheerder* (BR-2026-2283, 8 October 2026). https://www.acm.nl/system/files/documents/codewijzigingsvoorstel-uitbreiding-gotork-transmissiesysteembeheerder.pdf

Netbeheer Nederland. (2026c). *Nazending bijlage 5, codewijzigingsvoorstel volume- en tijdsafhankelijke transporttarieven voor kleinverbruikers* (BR-2026-2242). https://www.acm.nl/system/files/documents/nazending-bijlage-5-codewijzigingsvoorstel-volume-en-tijdsafhankelijke-transporttarieven-voor-kleinverbruikers.pdf

Netbeheer Nederland. (2026d). *Capaciteitskaart, TenneT afname layer* [Interactive map, read 20 November 2026]. https://capaciteitskaart.netbeheernederland.nl

Netbeheer Nederland. (2026e). *Stand van de uitvoering, halfjaarpublicatie 2026* (5 October 2026). We could not find a stable public URL for this edition. The queue figures we use are also reported by Solar Magazine (2026b).

NL Times. (2026, April 29). *Judge rules electricity grid Haarlemmermeer full, data centre connection delayed*. https://nltimes.nl/2026/04/29/judge-rules-electricity-grid-haarlemmermeer-full-data-centre-connection-delayed (accessed 1 December 2026)

Panel of Technical Experts. (2026). *Report on the NESO Electricity Capacity Report 2026* (July 2026). https://assets.publishing.service.gov.uk/media/6a5e1a5013cf36b2315a5e6e/panel-of-technical-experts-report-on-the-NESO-electricity-capacity-report-2026.pdf

Rechtbank Gelderland. (2026, April 29). *TenneT niet gehouden tot hervatten aansluittraject projectontwikkelaar*. https://www.rechtspraak.nl/organisatie-en-contact/organisatie/rechtbanken/rechtbank-gelderland/nieuws/2026/04/tennet-niet-gehouden-tot-hervatten-aansluittraject-projectontwikkelaar (accessed 1 December 2026)

Solar Magazine. (2025, November 7). *TenneT wijst batterijen groot deel van 9 gigawatt restruimte stroomnet toe*. https://solarmagazine.nl/nieuws-zonne-energie/i42128/tennet-wijst-batterijen-groot-deel-van-9-gigawatt-restruimte-stroomnet-toe (accessed 1 December 2026)

Solar Magazine. (2026a, June 20). *Het dilemma: Nederlands capaciteitsmechanisme in 2029, is dat haalbaar?* [Interview with J. Greunsven, TenneT]. https://solarmagazine.nl/nieuws-zonne-energie/i44074/het-dilemma-nederlands-capaciteitsmechanisme-in-2029-is-dat-haalbaar

Solar Magazine. (2026b). *Alle feiten en cijfers over het stroomnet: van groeiende wachtrijen tot explosief gestegen transportrechten*. https://solarmagazine.nl/nieuws-zonne-energie/i45175/alle-feiten-en-cijfers-over-het-stroomnet-van-groeiende-wachtrijen-tot-explosief-gestegen-transportrechten (accessed 1 December 2026)

TenneT. (2025a). *Monitor Leveringszekerheid 2025* (15 May 2025). https://tennet-drupal.s3.eu-central-1.amazonaws.com/default/2025-05/20250515%20TenneT%20Monitor%20Leveringszekerheid%202025%20final.pdf

TenneT. (2025b). *Congestieonderzoek Noord-Holland, afname* [Copy hosted by Regio Gooi en Vechtstreek]. https://www.regiogv.nl/wp-content/uploads/2025/04/Congestieonderzoek-Noord-Holland-afname-gecomprimeerd.pdf (accessed 1 December 2026)

TenneT. (2025c). *Nieuwsbrief netcongestie* (December 2025). We could not find a stable public URL for this newsletter. It is the source of the 38 GW of demand requests left after the 2025 clean-up.

TenneT. (2026a). *Monitor Voorzieningszekerheid 2026* (report version 3.0, 10 June 2026). https://tennet-drupal.s3.eu-central-1.amazonaws.com/default/2026-06/Rapport%20Monitor%20Voorzieningszekerheid%202026.pdf

TenneT. (2026b). *MVZ 2026 datasets* [Data set, 10 June 2026]. https://tennet-drupal.s3.eu-central-1.amazonaws.com/default/2026-06/MVZ2026-Datasets.zip

TenneT. (2026c). *MVZ 2026 corrigendum, version 1.1* (9 October 2026). https://tennet-drupal.s3.eu-central-1.amazonaws.com/default/2026-10/MVZ%202026%20corrigendum%20-%20final%20-%201.1_0.pdf

TenneT. (2026d). *Persbericht Monitor Voorzieningszekerheid 2026* (10 June 2026). https://tennet-drupal.s3.eu-central-1.amazonaws.com/default/2026-06/Persbericht%20Monitor%20Voorzieningszekerheid%202026.pdf

Wilson, J. F. (2020). *Over-procurement of capacity in PJM* [Report prepared for the Sierra Club and the Natural Resources Defense Council, February 2020]. https://sierraclub.org/sites/www.sierraclub.org/files/blog/Wilson%20Overprocurement%20of%20Capacity%20in%20PJM.PDF (accessed 1 December 2026)

\endgroup

\appendix

# Full assumption register

This appendix lists every input of the study with its status, using the four labels of Section 3.12: Sourced, Derived, Fitted and Working. Working assumptions have no public value. Each one is swept, and the sweep is given. The data-centre model's register is Table \ref{tab:assumptions} in Chapter 3. Its full version, with the detailed source of each value, is `results/dc_demand_assumptions.csv`. The tables below cover the other steps.

## Volume and adequacy

| Input | Value | Status | Source or reason | Sweep |
|------------------------------|---------------------|----------|-----------------------------|----------|
| MVZ data-centre level, 2025 | 8.5 TWh | Sourced | TenneT (2026b) | |
| MVZ high and low, 2030 | 20.0 and 15.9 TWh | Sourced | TenneT (2026b) | |
| Only-NL Dutch need, 2030 high | 3.7 GW | Sourced | TenneT (2026a) | |
| Coordinated Dutch need, 2030 high | 0.4 GW, with 12.8 GW abroad | Sourced | TenneT (2026a) | |
| LOLE, 2030 high and low | 10.8 and 7.2 h | Sourced | TenneT (2026a, 2026c) | |
| ICT share of "Datacenters \& ICT" growth | 0% | Working | No public split | 25% |
| Delivery-year weights | 0.25 for 2029, 0.75 for 2030 | Working | Delivery from the last quarter of 2029 | |
| Only-NL need, delivery year | 3.64 GW | Derived | Appendix B.3 | |

Table: Register of the volume and adequacy inputs. \label{tab:regvol}

## Supply curve and procurement

| Input | Value | Status | Source or reason | Sweep |
|-------------------------|-----------------|--------|--------------------------------------|-----------|
| New OCGT investment cost | 536 EUR/kW | Sourced | ENTSO-E (2025) | |
| New OCGT fixed operation and maintenance | 22.4 EUR/kW a year | Sourced | ENTSO-E (2025) | |
| WACC and economic life | 6.17%, 25 years | Sourced | ENTSO-E (2025) | |
| Gross CONE | 65.0 kEUR/MW a year | Derived | Annuity plus fixed cost | |
| Forced outage rate of new OCGT | 8.2% | Sourced | Elia (2024) | |
| Energy-market rent of new OCGT | 15% of gross CONE | Working | No Dutch value | 0%, 40% |
| Net CONE | 60.2 kEUR/MW a year | Derived | Equation \ref{eq:cone} | |
| Fixed cost of demand response | 13 kEUR/MW a year | Sourced | Elia (2024) | |
| Fixed cost of existing gas | 20 to 39 kEUR/MW a year | Sourced | Elia (2024) | |
| Energy-market share, existing units | 50% | Working | No Dutch value | 25%, 75% |
| Energy-market share, closing gas | 25% | Working | No Dutch value | 0% |
| Closing gas available on contract | All 2.9 GW derated | Working | MVZ fleet change 2025 to 2030 | 0%, 50% |
| Derating factors | MVZ shortage contributions | Derived | TenneT (2026b) | Elia-style |
| Sloped curve width | 0.5 GW either side | Working | Belgian design, Dutch width not set | 0.25, 1 GW |
| Global price cap | 1.5 times net CONE | Sourced | Upper end of the range in Guidehouse and Frontier Economics (2026) | 1.25 times |
| Cap on existing units | none | Working | Belgian intermediate cap as model | 25, 30 kEUR/MW |
| VoLL | 68,887 EUR/MWh | Sourced | ACM, cited in Guidehouse and Frontier Economics (2026) | |
| Mothball rate before T-1 | 30% of uncontracted units | Working | No public value | 0%, 60% |

Table: Register of the supply-curve and procurement inputs. \label{tab:regsupply}

## Allocation and the headline

| Input | Value | Status | Source or reason | Sweep |
|-------------------------------|-------------------------|----------|---------------------|-------------|
| Number of households | 8,474,674 | Sourced | CBS (2026b), 1 January 2026 | |
| Household use, dwellings | 22.4 TWh | Sourced | CBS (2026c) | |
| Household share of heat-pump demand | 70% | Working | No public split | 50%, 90% |
| Home-charged share of EV demand | 60% | Working | No public split | 40%, 80% |
| Industry and energy demand, 2030 high | 52.2 TWh, flat | Sourced | TenneT (2026b) | |
| Thermal unit size for the outage spread | 400 MW | Working | Typical unit size | spread times 3 |
| Thermal forced outage rate | 6% | Sourced | ENTSO-E (2025) | |
| R3 window weights | 1 to 5, linear | Working | Weights not public | steep, peak only |
| Base household use | 2,650 kWh a year | Derived | CBS (2026b, 2026c) | |
| Rooftop PV, home battery | 4 kWp, 5 kWh and 2.5 kW | Working | Typical sizes | |
| Flexible heat pump | 30% of winter evening load moved | Working | No public value | |
| VAT | 21% | Sourced | Dutch standard rate | |

Table: Register of the allocation and headline inputs. \label{tab:regalloc}

# Derivations

## Fill rate of the unused pool

The existing fleet closes its gap $G_i$ exponentially, $E_i(t) = L_{25} + G_i(1 - e^{-k_i t})$. Growth in the first year must equal $g_1 L_{25}$, so $G_i(1 - e^{-k_i}) = g_1 L_{25}$. Solving for $k_i$ gives
\begin{equation*}
k_i = -\ln\!\left(1 - \frac{g_1 L_{25}}{G_i}\right),
\end{equation*}
which exists when $G_i > g_1 L_{25}$. When it does not, the gap closes within the first year.

## From TWh to GW of flat load

A flat load of 1 GW for a year of 8,760 hours uses 8.76 TWh. So a gap of $\Delta$ TWh a year is $\Delta / 8.76$ GW of flat load, and 1 TWh a year equals 114 MW.

## Delivery-year values

MVZ gives values for 2028 and 2030. We take MVZ high in 2029 as the mean of the two, $(15.9 + 20.0)/2 = 17.95$ TWh. For the delivery year, $M_H(\mathrm{DY}) = 0.25 \times 17.95 + 0.75 \times 20.0 = 19.49$ TWh. MVZ low is 8.5 TWh in 2028, so $M_L(\mathrm{DY}) = 0.25 \times 12.2 + 0.75 \times 15.9 = 14.98$ TWh. The only-NL need for the delivery year lowers the 2030 need by the drop in flat load:
\begin{equation*}
R_{\mathrm{NL}}(\mathrm{DY}) = 3.7 - \frac{20.0 - 19.49}{8.76} = 3.64 \ \text{GW}.
\end{equation*}

## The critical fractile

With a constant cost $c_{\mathrm{over}}$ per MW bought and a value $c_{\mathrm{short}}$ per MW short, the expected cost of buying $Q$ against an uncertain need $V$ is
\begin{equation*}
\mathbb{E}[C(Q)] = c_{\mathrm{over}}\, Q + c_{\mathrm{short}}\, \mathbb{E}\big[\max(V - Q, 0)\big].
\end{equation*}
Its derivative is $c_{\mathrm{over}} - c_{\mathrm{short}}\big(1 - F_V(Q)\big)$. Setting it to zero gives $F_V(Q^*) = 1 - c_{\mathrm{over}} / c_{\mathrm{short}}$, which is Equation \ref{eq:fractile}.

## The sloped demand curve

Let $V$ be the target volume and $w$ the width. The demand price is $1.5\,\mathrm{CONE}_{\mathrm{net}}$ for volumes up to $V - w$. It falls linearly to $\mathrm{CONE}_{\mathrm{net}}$ at $V$, and on to zero at $V + w$. The auction clears at the volume where the supply bid first exceeds the demand price. Under pay-as-clear every accepted MW receives the demand price at that volume.

## The scarcity threshold of R2

For the combined fleet of $n$ thermal units of 400 MW, each out with probability 0.06, the outage spread is
\begin{equation*}
\sigma = 400 \sqrt{n \times 0.06 \times 0.94} \ \text{MW}.
\end{equation*}
The threshold $K$ solves $\frac{1}{36} \sum_h \Phi\big((R_h - K)/\sigma\big) = 10.8$ by bisection, since the left side falls as $K$ rises.

## The phantom part per household

The phantom part is the over-forecast cost times the household share, per household:
\begin{equation*}
\mathrm{EUR}_{\mathrm{phantom}} = \frac{\big(C_H - \overline{C_i}\big)\, S_{\mathrm{hh}}}{N_{\mathrm{hh}}},
\end{equation*}
with $\overline{C_i}$ the mean over draws of the cost of each draw's own need. The price part replaces $C_H - \overline{C_i}$ by the mean price term of Equation \ref{eq:split}.

# Sensitivity tables

## Demand sweeps

| Sweep | 2030 P50 | Delivery year P50 | 2035 P50 | 2035 P10 to P90 |
|-----------------------------------------|-------------|-----------------|-------------|---------------|
| Base | 9.4 | 9.2 | 10.1 | 7.7 to 12.1 |
| Existing fleet flat at its 2025 load | 7.5 | 7.3 | 7.8 | 7.1 to 8.6 |
| Existing fleet ramps at 6% in year one | 8.7 | 8.5 | 9.6 | 7.7 to 10.9 |
| Existing fleet ramps at 20% in year one | 9.8 | 9.6 | 10.2 | 7.7 to 12.8 |
| Unused pool 2.1 GW | 10.4 | 10.1 | 12.7 | 11.4 to 13.9 |
| Outside queue connects after 2 years | 24.4 | 23.3 | 27.8 | 20.9 to 36.0 |
| Outside queue connects after 3 years | 20.2 | 18.9 | 26.6 | 20.0 to 34.6 |
| Outside queue connects after 4 years | 15.6 | 14.5 | 25.3 | 19.1 to 33.1 |
| Outside queue connects after 5 years | 12.0 | 11.3 | 24.1 | 18.1 to 31.8 |
| Outside queue connects after 6 years | 10.0 | 9.7 | 22.6 | 16.9 to 29.8 |
| Data-centre share in congested areas 50% | 9.4 | 9.2 | 10.1 | 7.7 to 12.2 |
| Data-centre share in congested areas 70% | 9.9 | 9.7 | 10.9 | 8.4 to 13.2 |
| Open queue at the net 2022 to 2026 rate | 9.4 | 9.2 | 10.2 | 7.7 to 12.3 |
| Open queue at the gross 2022 to 2026 rate | 9.4 | 9.2 | 10.7 | 8.2 to 12.9 |
| Realistic-chance cut fixed at 0.15 | 9.2 | 9.0 | 9.7 | 7.4 to 11.7 |
| Realistic-chance cut fixed at 0.35 | 9.6 | 9.4 | 10.4 | 8.0 to 12.4 |
| Decay fixed at 4% a year | 9.5 | 9.3 | 10.2 | 7.9 to 12.4 |
| Decay fixed at 8% a year | 9.4 | 9.2 | 10.1 | 7.7 to 12.1 |
| Decay fixed at 12% a year | 9.3 | 9.1 | 9.9 | 7.6 to 11.9 |
| Utilisation fixed at 0.44 | 7.3 | 7.1 | 7.5 | 6.9 to 8.4 |
| Utilisation fixed at 0.80 | 10.6 | 10.3 | 12.2 | 10.9 to 13.2 |
| Queue of 11.6 GW (TenneT only) | 9.4 | 9.2 | 10.1 | 7.7 to 12.1 |
| Beta spread a + b = 1 | 9.5 | 9.3 | 10.2 | 7.9 to 12.3 |
| Beta spread a + b = 8 | 9.3 | 9.1 | 9.8 | 7.5 to 11.9 |
| Clean-up target 56% | 9.3 | 9.1 | 9.9 | 7.6 to 11.9 |
| Relief years 2 years later | 9.4 | 9.2 | 9.8 | 7.5 to 11.7 |
| No time-bound headroom for data centres | 7.6 | 7.5 | 8.6 | 6.5 to 10.3 |
| All time-bound headroom to data centres | 11.0 | 10.7 | 11.5 | 8.9 to 14.2 |
| No Noord-Holland permit cap | 9.4 | 9.2 | 10.1 | 7.7 to 12.1 |
| Hyperscale location rule blocks 25% | 9.4 | 9.2 | 10.1 | 7.7 to 12.1 |
| New sites ramp over 2 years | 9.4 | 9.4 | 10.2 | 7.8 to 12.3 |
| New sites ramp over 5 years | 8.7 | 8.5 | 10.0 | 7.6 to 12.0 |
| Blocks of 100 MW | 9.3 | 9.1 | 9.9 | 7.6 to 12.1 |

Table: All demand sweeps. TWh per year, one input changed at a time, 10,000 draws. Source: own model, `results/dc_demand_sweeps.csv`. \label{tab:allsweeps}

## Cost by design and cap

| Case | Design | Cap | Cost for MVZ high | Mean own-need cost | Over-forecast cost | Price part |
|----------------|---------------|-----------|--------------|---------------|-------------------|-----------|
| Coordinated | Sloped | none | 540 | 345 | 195 | 176 |
| Coordinated | Sloped | 30 | 467 | 345 | 122 | 103 |
| Coordinated | Sloped | 25 | 390 | 343 | 48 | 28 |
| Coordinated | Stepped | none | 532 | 330 | 202 | 183 |
| Coordinated | Stepped | 30 | 459 | 330 | 129 | 110 |
| Coordinated | Stepped | 25 | 383 | 330 | 53 | 33 |
| Coordinated | Pay-as-bid | none | 227 | 203 | 25 | 13 |
| Only NL | Sloped | none | 1,117 | 880 | 237 | 199 |
| Only NL | Sloped | 30 | 1,117 | 865 | 252 | 214 |
| Only NL | Sloped | 25 | 1,117 | 855 | 262 | 225 |
| Only NL | Stepped | none | 1,117 | 734 | 382 | 347 |
| Only NL | Stepped | 30 | 1,117 | 673 | 444 | 412 |
| Only NL | Stepped | 25 | 1,117 | 608 | 509 | 481 |
| Only NL | Pay-as-bid | none | 360 | 310 | 50 | 35 |

Table: Cost of buying for MVZ high by case, design and cap on existing units. EUR M per year, 2,000 draws as on the dashboard. Caps in kEUR/MW a year. Source: own model. \label{tab:costgrid}

## Household bill

| Assumption | Low setting (EUR) | High setting (EUR) |
|-----------------------------------------------------------|--------------------|---------------------|
| Default | 17.2 | 17.2 |
| Closing gas kept, 0% / 50% | 29.3 | 17.2 |
| Closing gas earns nothing in the market | 22.7 | |
| R3 window weights, steep / peak only | 18.3 | 22.0 |
| Elia-style derating instead of MVZ | 20.3 | |
| Sloped curve width, 0.25 / 1 GW | 17.0 | 17.4 |
| New OCGT energy rent, 0% / 40% | 17.2 | 17.0 |
| Global price cap 1.25 times net CONE | 17.2 | |
| Energy-market share of existing units, 0.25 / 0.75 | 17.2 | 17.2 |

Table: Household bill under the main assumptions. EUR per household per year excluding VAT, coordinated case, sloped design, R3. Source: own model, `report/figures/tornado_values.csv`. \label{tab:tornado}

## Scarcity hours

| Rule | Hours a year | October to March | 17:00 to 22:00 | 07:00 to 10:00 |
|--------------------------|-----------------|---------------------|------------------|------------------|
| R1 top 50, NL | 50 | 99.5% | 46% | 34% |
| R1 top 50, combined | 50 | 99.8% | 61% | 18% |
| R1 top 100, NL | 100 | 98.8% | 48% | 29% |
| R1 top 100, combined | 100 | 99.2% | 57% | 19% |
| R1 top 250, NL | 250 | 94.7% | 48% | 22% |
| R1 top 250, combined | 250 | 96.4% | 50% | 17% |

Table: Timing of scarce hours under the top-hours rules, over 36 weather years. The NL and combined top 50, 100 and 250 hours share 18, 44 and 136 hours a year. Source: own model, `results/scarcity_hours_comparison.csv`. \label{tab:scarcity}

# Guide to the dashboard

The dashboard at \url{https://nl-capacity-mechanism.streamlit.app} shows every result of this report and lets the reader change the main choices: the case, the pricing design, the cap, the volume policy, the extra data-centre load and the allocation rule. It reads only the files in `results/`. Each page opens with its finding as the title and shows the robustness tier of each number. Figures \ref{fig:dash0} to \ref{fig:dash5} show the six pages in their default state.

\begin{figure}[H]
\centering
\includegraphics[height=0.8\textheight,keepaspectratio]{../docs/screenshots/v2_0_overview.png}
\caption[Dashboard: Overview]{The Overview page traces the chain from the data-centre forecast to the household bill and states the three main findings with their tiers. Source: dashboard, default view.}
\label{fig:dash0}
\end{figure}

\begin{figure}[H]
\centering
\includegraphics[height=0.8\textheight,keepaspectratio]{../docs/screenshots/v2_1_demand.png}
\caption[Dashboard: Data-centre demand]{The Data-centre demand page shows the demand fan against MVZ, the new load MVZ needs, the lead-time scan and the pool sweep. Source: dashboard, default view.}
\label{fig:dash1}
\end{figure}

\begin{figure}[H]
\centering
\includegraphics[height=0.8\textheight,keepaspectratio]{../docs/screenshots/v2_2_threshold.png}
\caption[Dashboard: The 400 MW]{The 400 MW page shows the Dutch need in both TenneT runs and threshold X. Source: dashboard, default view.}
\label{fig:dash2}
\end{figure}

\begin{figure}[H]
\centering
\includegraphics[height=0.8\textheight,keepaspectratio]{../docs/screenshots/v2_3_price.png}
\caption[Dashboard: Price and auction design]{The Price and auction design page shows the supply curve, the split of the over-forecast cost and the effect of the demand-curve width. Source: dashboard, default view.}
\label{fig:dash3}
\end{figure}

\begin{figure}[H]
\centering
\includegraphics[height=0.8\textheight,keepaspectratio]{../docs/screenshots/v2_4_households.png}
\caption[Dashboard: Who pays]{The Who pays page shows the group shares, the archetypes and the household levers under each rule. Source: dashboard, default view.}
\label{fig:dash4}
\end{figure}

\begin{figure}[H]
\centering
\includegraphics[height=0.8\textheight,keepaspectratio]{../docs/screenshots/v2_5_method.png}
\caption[Dashboard: How it works]{The How it works page explains the method, the tiers and the caveats. Source: dashboard, default view.}
\label{fig:dash5}
\end{figure}

# Code structure and tests

The repository at \url{https://github.com/Mukunda0720/nl-capacity-mechanism} holds the code, the processed data whose licence allows it, the download scripts for the rest, and this report. Table \ref{tab:code} lists the main modules.

| Path | Role |
|--------------------------------------------------|--------------------------------------------------|
| `src/io/download.py` | Downloads the public datasets |
| `src/io/extract_mvz.py`, `extract_eraa.py`, `extract_elia.py` | Turn the raw MVZ, ERAA and Elia files into tables in `data/processed/` |
| `src/dc_demand.py` | Data-centre demand model and its sweeps (Section 4.2) |
| `src/pool_sweep.py` | Sweep of the unused contracted pool |
| `src/volume.py` | Gap, Dutch need and threshold X (Sections 4.3 and 4.4) |
| `src/adequacy.py` | Single-node adequacy model (Section 4.5) |
| `src/procurement.py` | Supply curve, pricing designs, cost split and policies (Sections 4.6 and 4.7) |
| `src/scarcity.py` | Scarcity weights R1 and R2 |
| `src/allocation.py` | Group shares, archetypes, levers and bootstrap (Section 4.8) |
| `src/headline.py` | Euros per household and its decomposition (Section 4.9) |
| `src/dashboard_data.py`, `dashboard_model.py` | Grids and functions that the dashboard reads |
| `src/pipeline.py` | Runs every step in order |
| `app/` | Streamlit dashboard |
| `tests/` | 47 automated tests |
| `report/` | This report, its figures and its build script |

Table: Main modules of the repository. \label{tab:code}

To reproduce every result, install the pinned environment, fetch the data and run the pipeline. The pipeline flag `--with-adequacy` adds the slow single-node calibration.

```
pip install -r requirements.txt
python -m src.io.download
python -m src.pipeline
python -m pytest
python report/build.py
```

`DATA_SOURCES.md` lists the few inputs that must be saved by hand: the Elia auction reports, whose website refuses scripts, and the ElaadNL profiles, which come from an online tool. Random draws use fixed seeds, so a rerun gives the same numbers.

The tests fall into four groups. The demand tests check the CBS 2025 value, the Beta calibration against TenneT's clean-up, the fit to CBS growth, that a fixed seed reproduces the draws, and that demand responds in the right direction to each input. The adequacy tests check the MVZ inputs, that LOLE falls as capacity is added, that storage never creates energy, and the identity between flat load and firm capacity. The cost tests check the exact cost split, the newsvendor closed form, that pay-as-bid never costs more than pay-as-clear, that a T-1 purchase never beats perfect foresight, and that threshold X matches the coordinated need. The allocation and dashboard tests check that shares sum to one, that R3 keeps large users on R2 combined, the VAT factor, and that every dashboard page renders.

# The October 2026 MVZ correction

TenneT published MVZ 2026 on 10 June 2026 and a corrigendum on 9 October 2026 (TenneT, 2026a, 2026c). The corrigendum fixed an error in the curtailment-sharing step of the European model, the step that decides how a shortage is shared between countries in the same hour. It replaced the LOLE and EENS of 2028, 2033 and 2035. The 2030 values did not change (Table \ref{tab:corr}).

| Year | Scenario | LOLE June (h) | LOLE October (h) | EENS June (GWh) | EENS October (GWh) |
|--------------|-----------------|--------------|------------------|-----------------|--------------------|
| 2028 | High | 4.5 | 2.8 | 2.0 | 1.9 |
| 2028 | Low | 0.7 | 0.6 | 0.3 | 0.3 |
| 2030 | High | 10.8 | 10.8 | 13.4 | 13.4 |
| 2030 | Low | 7.2 | 7.2 | 8.0 | 8.0 |
| 2033 | High | 31.2 | 21.8 | 44.7 | 48.2 |
| 2033 | Low | 18.9 | 10.9 | 18.4 | 15.5 |
| 2035 | High | 46.0 | 32.4 | 78.1 | 80.5 |
| 2035 | Low | 37.3 | 22.6 | 50.8 | 43.5 |

Table: Dutch LOLE and EENS in MVZ 2026 before and after the October correction. Source: TenneT (2026b, 2026c). \label{tab:corr}

The corrigendum re-ran only the European variant. TenneT's run in which only the Netherlands adds capacity was not repeated. For 2035 that run needs 15.1 GW, starting from the uncorrected LOLE of 46.0 hours. Using it with the corrected 32.4 hours would mix two versions of the scenario. For 2033 TenneT published no added-capacity run at all.

We handled the correction in three ways. First, all volume results use 2030 or the delivery year, whose MVZ values are unchanged. Second, the demand distribution for 2033 and 2035 is still reported, because it does not depend on the adequacy runs. Third, our single-node calibration uses the corrected values for every year. If TenneT publishes corrected only-NL runs, the identity of Section 4.4 can carry them through to 2033 and 2035 with no change to the method.

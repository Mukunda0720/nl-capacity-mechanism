---
title: "Sizing and sharing the Dutch capacity mechanism"
subtitle: "Data-centre demand uncertainty, auction design and who pays"
author: "Mukunda Badarinath, MSc Sustainable Energy Technology (TU Delft)"
date: "December 2026"
documentclass: report
classoption: [11pt, a4paper, oneside]
geometry: "top=2.5cm, bottom=2.5cm, left=2.6cm, right=2.4cm, headheight=14pt"
linestretch: 1.15
numbersections: true
toc-depth: 2
colorlinks: true
linkcolor: tudelftnavy
urlcolor: tudelftnavy
citecolor: tudelftnavy
header-includes:
  - |
    ```{=latex}
    \usepackage{xcolor}
    \definecolor{tudelftcyan}{HTML}{00A6D6}
    \definecolor{tudelftnavy}{HTML}{0C2340}
    \usepackage{microtype}
    \usepackage{booktabs}
    \usepackage{amsmath}
    \usepackage{graphicx}
    \usepackage{xurl}
    \usepackage{etoolbox}
    \AtBeginEnvironment{longtable}{\small}
    \usepackage{float}
    \usepackage{placeins}
    \usepackage{caption}
    \captionsetup{font=small,labelfont=bf,width=0.95\textwidth}
    \usepackage{titlesec}
    \titleformat{\chapter}[hang]{\normalfont\huge\bfseries\color{tudelftnavy}}{\color{tudelftcyan}\thechapter}{0.8em}{}[\vspace{4pt}{\color{tudelftcyan}\titlerule[0.8pt]}]
    \titlespacing*{\chapter}{0pt}{-12pt}{18pt}
    \titleformat{\section}{\normalfont\Large\bfseries\color{tudelftnavy}}{\thesection}{0.7em}{}
    \titleformat{\subsection}{\normalfont\large\bfseries\color{tudelftnavy}}{\thesubsection}{0.6em}{}
    \usepackage{fancyhdr}
    \pagestyle{fancy}
    \fancyhf{}
    \fancyhead[L]{\small\color{black!65}\nouppercase{\leftmark}}
    \fancyhead[R]{\small\color{black!65}Dutch Capacity Mechanism --- Public Study}
    \fancyfoot[C]{\small\color{black!70}\thepage}
    \renewcommand{\headrulewidth}{0.4pt}
    \renewcommand{\headrule}{\hbox to\headwidth{\color{tudelftcyan!70}\leaders\hrule height \headrulewidth\hfill}}
    \fancypagestyle{plain}{\fancyhf{}\fancyfoot[C]{\small\color{black!70}\thepage}\renewcommand{\headrulewidth}{0pt}}
    \renewcommand{\arraystretch}{1.18}
    \setlength{\parskip}{0.35em}
    ```
---

\begin{center}
\emph{Independent study using public data only.}

Repository: \url{https://github.com/Mukunda0720/nl-capacity-mechanism}

Dashboard: \url{https://nl-capacity-mechanism.streamlit.app}
\end{center}

\pagenumbering{roman}

# Abstract {-}

The Netherlands plans a capacity mechanism, with a first auction in 2028 for delivery year 2029-30. Its volume rests on TenneT's Monitor Voorzieningszekerheid 2026 (MVZ 2026), in which data-centre electricity use more than doubles by 2030. We ask how the uncertainty in that demand carries through to the volume, the cost and the household bill, using public data only. An identity between flat load and perfectly firm capacity lets us read the Dutch capacity need of any demand level from TenneT's two published runs. A bottom-up distribution of data-centre demand, a public supply curve and five allocation rules carry it to euros per household.

Five results follow. First, in TenneT's coordinated run the Dutch need of 0.4 GW returns only when CBS-measured data-centre use passes about 10.8 to 13.7 TWh in 2030, against 5.7 TWh in 2025 (9.8 TWh at 33% ICT share; 15.4 TWh if the 2023 base gap holds constant; and PBL KEV 2026's 15.6 [8.1–19.4] TWh projection, p. 112). This trigger is robust as arithmetic on TenneT's 2030 high-demand run, though the level depends on the 2025 base, the ICT share (9.8 TWh at 33% ICT), and MVZ sampling uncertainty (about ±4 to 6 TWh, a 90% range from TenneT's own method; our calculation). On our visible-routes floor as published, the Dutch need stays at zero if none of MVZ's 'Datacenters & ICT' growth is ICT, and returns in only 6% of draws if a quarter is. Corrected for the back-test error across all 9 four-to-five-year CBS pairs (mean error -25.3%), it returns in 80% of draws in 2030 if a quarter of that growth is ICT and in 21% if none is. The split of that category largely decides it. Publishing the split would narrow the trigger band directly. Second, the identity holds under flow-based coupling as well as under transfer limits: 1 MW of flat load equals 1 MW of perfectly firm capacity in TenneT's model. Third, the pricing rule is still being decided. The published design direction (TenneT, 6 July 2026) pays as bid, with an intermediate price cap (IPC) for existing units and an exemption above it. Pay-as-cleared is the CISAF fast-track design and the preference Energie-Nederland stated in the technical sounding board minutes of 29 October 2026, with a workshop on the agenda for 18 November 2026 (TenneT slides 3, 21). On the same volumes for 2029-30, all bought one year ahead (Y-1) with the same IPC and exemption, the coordinated case costs EUR 224 to 450 M a year under pay-as-bid and EUR 514 M (343 to 686 across the closing-gas energy-income sweep) under pay-as-cleared. Most of the pay-as-bid range comes from the assumption on bid shading. With cost-based bids the stake in the pricing decision is EUR 198 to 290 M a year. With bids shaded fully towards the clearing price it is EUR 64 to 69 M—a gap that exists only because the 30 kEUR/MW IPC sits below the 34.8 kEUR/MW closing-gas bid (gap = 0 at IPC >= 34.8)—and the two designs cost about the same. Forecast error costs EUR 25 to 128 M under pay-as-bid and EUR 56 to 196 M under pay-as-cleared. With the whole volume at Y-1 the largest owner is pivotal in every draw. Fourth, on the design for later delivery years, requiring new data centres to bring their own firm capacity, as Ireland does, lowers consumer cost mostly because the auction no longer buys for forecast load. Against a top-up already sized to our visible-routes floor it saves little system cost while the coordinated need is zero on our model, and roughly breaks even if the need returns. The existing non-firm transport right is a congestion product rather than an adequacy product; an adequacy-only interruptible contract (analogous to Ireland's CRU/2025236 curtailment provisions, pp. 60–61, 82) does not exist in the Netherlands today. A charge on queue holders cleans the queue but barely changes the over-forecast cost. Fifth, under the planned rule, which follows the CISAF requirement to put at least 90% of the cost on the scarcest hours, households (on the PBL KEV 2026 22.8 TWh base, p. 107) use 20% of electricity and would pay 27%, or EUR 7.1 to 14.4 a year under pay-as-bid and EUR 16.4 under pay-as-cleared. A home battery saves its owner EUR 3.1 to 6.3 and smart EV charging EUR 2.3 to 4.6, so the rule rewards household flexibility, unless small users pay through ACM's tariff windows instead. The study shows where the remaining choices lie.

# Executive summary {-}

**Why this matters.** The cabinet intends to introduce a Dutch capacity mechanism, with the cost recovered through network tariffs tied to consumption at scarcity. The Minister decides the procurement scenario on ACM's proposal (TenneT, 2026g, slide 12); sizing to MVZ 2026 high is our modelling assumption (and MVZ 2026, p. 62 notes that the only-NL figure is "very likely an overestimate"). In MVZ 2026 high, data-centre use grows from 8.5 TWh in 2025 to 20.0 TWh in 2030; PBL's *Klimaat- en Energieverkenning 2026* (KEV 2026, p. 112) projects 56 [29–70] PJ (15.6 [8.1–19.4] TWh) in 2030, while Statistics Netherlands measured 5.7 TWh in 2025. If the procurement forecast is too high, consumers pay for capacity that guards against load that never arrives.

**What we did.** We drew 10,000 paths of data-centre demand from public evidence. We moved TenneT's own capacity needs with each draw through an exact identity, priced the volumes on a public supply curve under several auction designs, and shared the cost under five definitions of scarcity.

**What we found.** Each finding carries its robustness tier (Table \ref{tab:tiers}). Euros are a year, excluding VAT, coordinated case unless stated, and every euro range runs from our default bid rule (first) to a rule calibrated to Belgian bids (second), so a range can fall.

1. *The CBS trigger (Robust as arithmetic on TenneT's 2030 high-demand run).* In TenneT's coordinated run the Dutch addition of 0.4 GW returns only when CBS-measured data-centre use passes about 13.7 TWh in 2030, or about 10.8 TWh if a quarter of MVZ's 'Datacenters & ICT' growth is not data centres (9.8 TWh at 33% ICT; 15.4 TWh if the 2023 base gap holds constant). CBS measured 5.7 TWh in 2025, and PBL KEV 2026 projects 15.6 [8.1–19.4] TWh in 2030. The trigger is robust as arithmetic on TenneT's 2030 high-demand run and needs no demand model of ours, though the level depends on the 2025 base, ICT share, and MVZ sampling uncertainty (about ±4 to 6 TWh, a 90% range from TenneT's own method; our calculation). *(Conditional)* Our visible-routes floor puts 2030 use at 9.4 TWh on the routes visible in public data (a second sensitivity case with ~4 GW contracted in 2026 and 36–51% utilisation gives 9.9 to 10.6 TWh). Back-tested against CBS it runs low. On our model as published, the Dutch need stays at zero if none of MVZ's 'Datacenters & ICT' growth is ICT, and returns in only 6% of draws if a quarter is. Corrected for the back-test error across all 9 four-to-five-year CBS pairs (mean error -25.3%), it returns in 80% of draws in 2030 if a quarter of that growth is ICT and in 21% if none is. The split of that category largely decides it. Publishing the split would narrow the trigger band directly.
2. *The identity (Robust).* One MW of flat load needs exactly one MW of perfectly firm capacity (Tindemans et al., 2019). This holds in any adequacy model with transfer limits, and under flow-based coupling as in TenneT's model. It turns TenneT's two published runs into a capacity need for any demand level. In the only-NL run the need for the delivery year falls from 3.64 GW at MVZ high to 2.79 GW at our visible-routes median.
3. *The pricing rule for 2029-30, like for like (Range on an Exploratory cost).* The published design direction (TenneT, 6 July 2026) pays as bid, with an intermediate price cap (IPC) for existing units, an exemption above the IPC for units that prove missing money, and a global cap. The first three delivery years buy 100% at Y-1. Pay-as-cleared is the CISAF fast-track design and the preference Energie-Nederland stated in the technical sounding board minutes of 29 October 2026, with a workshop on the agenda for 18 November 2026 (TenneT, 2026g, slides 3, 21; 2026k). The design is still in its design phase, with design notes planned for 31 March 2027 (TenneT, 2026g). We compare three cases on the same volumes, the same IPC of 30 kEUR/MW a year (a working value, swept at 25), the same exemption for closing units and the same vertical demand: (a) pay-as-bid with cost-based bids, (b) pay-as-bid with bids shaded towards the expected clearing price and capped by the IPC, and (c) pay-as-cleared.

| EUR M a year, bought for MVZ high | Pay-as-bid (a to b) | Pay-as-cleared (c) | Stake in the pricing decision |
|------------------------------------|-----------------|---------------------|--------------------------|
| Coordinated | 224 to 450 | 514 (343 to 686) | 64 to 290 |
| Only NL (1-yr Y-1 non-bankable, auction) | 280 to 506 | 1,481 | 975 to 1,201 |
| Only NL (incl. EUR 452 M shortfall value) | 732 to 958 | 1,932 | 975 to 1,201 |

Most of the pay-as-bid range comes from the shading assumption. In the coordinated case, shading moves the cost by EUR 134 to 222 M and the bid rule by EUR 5 to 92 M. With full shading the two designs cost about the same: the stake falls to EUR 64 to 69 M, which exists only because the 30 kEUR/MW IPC sits below the 34.8 kEUR/MW closing-gas bid (gap = 0 at IPC >= 34.8). Across TenneT's four public sounding board sessions (27 August to 29 October 2026; TenneT, 2026h–k), no numeric IPC level is published (calibration is deferred, with participants in Session 3 favouring a uniform IPC plus ex-ante ACM derogation), strategic bidding under pay-as-bid is recognized without a quantified shading factor, and Session 4 restricts cross-border Y-1 participation to 1-year contracts while flagging lead-time constraints even at Y-4. In the only-NL case, a 1-year Y-1 contract cannot finance new build (1.64 GW sits unserved, valued at EUR 452 M = 1.64 GW x 4 h x VoLL per year), so the global price cap of 90.3 kEUR/MW sets the pay-as-cleared price at EUR 1,481 M auction cost (EUR 1,932 M total social cost), keeping the pricing stake at EUR 975 to 1,201 M. With a 15-year backstop sensitivity for new build, only NL clears with zero shortfall at EUR 378 to 605 M under pay-as-bid and EUR 1,086 M under pay-as-cleared. Sizing the Y-1 volume to our visible-routes floor instead of MVZ high saves EUR 25 to 128 M under pay-as-bid and EUR 56 to 196 M under pay-as-cleared in the coordinated case. In the only-NL case it saves nothing under 1-year Y-1, where either volume buys every available MW (EUR 53 M under a multi-year backstop). *(Exploratory, with a Range rule)* The step rule $s/(s+f)$ says when forecast error is expensive: when it crosses a step in the supply curve, most of its cost is a higher price on every MW. *(Conditional)* With the whole volume at Y-1, the largest owner is pivotal in every draw on all three plant lists. Under pay-as-bid the IPC bounds what that is worth: at most EUR 16 to 53 M a year above cost-based bids, against EUR 113 to 201 M with no IPC. *(Exploratory, sensitivity)* A payback obligation returns part of the payment in scarce hours when bids are fixed, whereas endogenous pass-through restores cost-based net consumer cost to its no-payback level (EUR 224 to 317 M) unless the IPC blocks pass-through, which leaves an uncompensated missing-money wedge of EUR 107 to 194 M at 6.8 infra-cap hours (EUR 33 to 111 M at 0 h; EUR 231 to 318 M under the 6,500 EUR/MWh sensitivity). *(Exploratory, cross-border & regulatory)* Explicit Y-1 cross-border entry up to 3.7 GW (18 November proposal) adds EUR 52 to 129 M in the coordinated case while eliminating the 1.64 GW only-NL shortfall once entry reaches 2.5 GW. Excluding SDE++ units cuts shaded cost by EUR 32 M, whereas an illustrative older-gas proxy for Article 22 CO2 limits that excludes retiring gas produces a 0.4 to 1.6 GW shortfall even in the coordinated case.
4. *Policy options for data-centre load (Exploratory).* We test these on the design for later delivery years, from 2032-33, when the main auction buys 75% to 90% at Y-4 (the compliant baseline). Requiring new data centres to bring their own firm capacity, as Ireland's CRU now does, lowers consumer cost by EUR 40 to 47 M against the compliant baseline, mostly because the auction no longer buys for forecast load. Data centres bear EUR 12 M. Against a top-up already sized to our visible-routes floor, own firm capacity saves only EUR 2 to 12 M of system cost, because the coordinated need is zero on our model up to the trigger. That changes if the ICT share and the back-test correction bring the need back. It then cuts consumer cost by EUR 7 to 17 M and changes system cost by EUR +8 to -1 M, so it roughly breaks even (Section \ref{policy-options-for-data-centre-load-rq2}). The existing time-duration-linked transport right is a congestion product with up to about 1,310 curtailed hours a year. Its break-even value of lost computing is EUR 46 per MWh, so it is no adequacy product. An adequacy-only interruptible contract would be curtailed about 4 hours a year, with a break-even of EUR 13,800 to 14,700 per MWh; it does not exist in the Netherlands today (for comparison, Ireland's CRU/2025236, pp. 60–61, 82, sets out curtailment rules for large energy users). A charge on queue holders, as in Spain, cleans the queue but barely changes the over-forecast cost, by EUR 21 M at an Ohio-level exit, because the auction is sized on MVZ, not on the queue.
5. *Who pays (Range).* The planned rule follows the CISAF requirement to put at least 90% of the cost on consumption in the scarcest 1% to 5% of hours. With no price series for 2029-30, we put that 90% on the loss-of-load weight of the combined region (R2 combined) as the closest proxy, and the rest per kWh. On the PBL KEV 2026 household base (22.8 TWh in 2030 with heat pumps inside and home EV outside, p. 107), households use 20% (19.9%) of electricity but would pay 27% (27.0%) under this rule, 23% to 25% if the 90% falls on the literal top 500 or top 100 combined hours, and 24% (23.5%) if small users pay through ACM's 8 October 2026 draft tariff windows (0 / 0.31 / 0.48 / 0.65 / 1.00). Under the design direction the average household pays EUR 7.1 to 14.4 in the coordinated case (EUR 16.4 under pay-as-cleared), and EUR 8.9 to 16.1 under pay-as-bid and EUR 47.2 under pay-as-cleared in the only-NL auction (plus EUR 14.4 of unserved shortfall value, or EUR 34.6 clear under a multi-year backstop). The rule moves an all-electric renter's bill by EUR 4.4 to 8.8 against a charge per kWh. A home battery saves its owner EUR 3.1 to 6.3 and smart EV charging EUR 2.3 to 4.6, so the planned rule is a usable signal for household flexibility. If small users pay through the ACM windows instead, smart charging earns EUR 0.2 to 0.5.

**What it means (systemic affordability and regulatory stakes).** Dividing coordinated sizing savings (EUR 25 to 128 M/yr) by 8.47 million households yields single-digit euros (EUR 0.8 to 4.1 per household), whereas coordinated pricing (EUR 64 to 290 M/yr) reaches EUR 9.2 per household (EUR 2.0 to 9.2 per household) and the unilateral Only-NL social cost addition (EUR 1,418 M * 27% / 8.47 M) is ~EUR 45 per household (not single-digit euros)—arriving alongside ACM's 2027 network tariffs rising by roughly +20% (~EUR 89/yr electricity, ~EUR 52/yr gas, ~EUR 140/yr combined; ACM, 2026b). Five systemic metrics highlight the design trade-offs: (1) **Inframarginal rent containment:** under coordinated pay-as-clear (default), 85.7% (EUR 162 M of EUR 189 M/yr) of over-forecast cost is an inframarginal transfer (c), or EUR 6.0 of rent per EUR 1 of extra firm capacity (5.98:1), while the 2029-30 pricing, shading, and IPC stake (EUR 64 to 290 M/yr) dwarfs stochastic demand uncertainty (EUR 1.8 M/yr). (2) **Actuarial insurance and VoLL sensitivity:** physical insurance (a + b) returns 6.5x to 7.1x at ACM's 68.9 kEUR/MWh VoLL, whereas consumer cost (a + b + c) sits at 0.93x to 1.02x and drops below break-even (0.40x to 0.45x) at peer-EU VoLL (30 kEUR/MWh), a critical sensitivity given ACM's 3 November 2026 new national VoLL study. (3) **Unilateral only-NL cost premium (+EUR 966 M/yr auction / +EUR 1,418 M/yr social under 1-year Y-1, +EUR 572 M/yr with multi-year backstop):** Only NL nearly triples pay-as-cleared auction cost (EUR 514 M to EUR 1,481 M) unless cross-border relief of at least 2.5 GW removes the 1.64 GW shortfall, while floor-sized T-1 top-ups cut later Y-4/Y-1 pivotal-supplier draws from 20-80% to <=8%. (4) **Value of Information:** 89.2% (EUR 189 M/yr) of coordinated two-stage savings comes from closing the gap between MVZ high and our visible-routes floor versus 0.86% (EUR 1.8 M/yr) from stochastic demand uncertainty. (5) **Cost-causation and state-aid timeline:** flat data-centre load lowers their scarcity share (7.9% to 6.7%) while shifting cost onto households (19.9% to 27.0%) and SMEs (40.5% under R3), and departing from CISAF Annex I (pay-as-bid and 100% Y-1 procurement; note CISAF Annex I criterion 9 requires a cost-justified IPC exemption) may require a full CEEAG Section 4.8 review (which took Belgium 24 months) alongside the October 2026 EC consultation on Dutch gas profitability (where viable closing gas cuts shaded cost by EUR 103 M/yr while excluding retiring gas under an illustrative older-gas proxy for Article 22 creates a 0.4 to 1.6 GW shortfall).

**Questions the analysis raises.** How far would bids under pay-as-bid move towards the clearing price, which decides how much the pricing rule matters? How close is CBS data-centre use to the trigger of about 10.8 to 13.7 TWh each year? Which run sizes the first volume? The only-NL run drives auction cost to EUR 280 to 506 M under pay-as-bid (with EUR 452 M unserved shortfall) and EUR 1,481 M under pay-as-cleared. Could the Y-1 volume for 2029-30 be sized to the evidence rather than to MVZ high? Where will the IPC be set, now that it bounds both shaded bids and market power while the whole volume is bought at Y-1? How will explicit Y-1 cross-border entry, Article 22 CO2 limits, and endogenous payback pass-through be handled? Would an adequacy-only interruptible contract be an option before data centres are asked for their own firm capacity? Would published connection lead times outside the congested areas make MVZ low testable? Will small users pay on the scarcest hours or through the ACM windows?

\tableofcontents
\listoffigures
\listoftables

# Abbreviations {-}

| Abbreviation | Meaning |
|--------------------------|--------------------------------------------------------------------------|
| ACER | European Union Agency for the Cooperation of Energy Regulators |
| ACM | Autoriteit Consument en Markt, the Dutch regulator |
| CBS | Centraal Bureau voor de Statistiek, Statistics Netherlands |
| CEEAG | Guidelines on State aid for climate, environmental protection and energy |
| CISAF | Clean Industrial Deal State Aid Framework |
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
| IPC | Intermediate price cap (Belgium) |
| LOLE | Loss of load expectation |
| LOLP | Loss of load probability |
| MVZ | Monitor Voorzieningszekerheid, TenneT's adequacy monitor |
| NL | The Netherlands |
| OCGT | Open-cycle gas turbine |
| PECD | Pan-European Climate Database |
| PV | Photovoltaic (solar) |
| RSI | Residual supply index |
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

The Netherlands is about to buy electricity capacity it has never bought before. In June 2026 TenneT published the Monitor Voorzieningszekerheid 2026 (MVZ 2026). It found that the Dutch reliability standard of 4 hours of loss of load expectation (LOLE) a year is exceeded by 2030 in every scenario. In the high-demand scenario the Dutch LOLE reaches 10.8 hours in 2030, and in the low-demand scenario 7.2 hours (TenneT, 2026a). Nine days later the cabinet told parliament that it intends to introduce a market-wide capacity mechanism. It put the cost at roughly EUR 300 to 600 M a year (Ministerie van Klimaat en Groene Groei, 2026a). In November 2026 a second letter set out the design path. The first auction is planned for 2028, for delivery year 2029-30. The cost will reach end users through network tariffs, tied to their consumption at times of scarcity (Ministerie van Klimaat en Groene Groei, 2026b). In July 2026 TenneT published the design direction that it, the ministry and ACM have set for the mechanism, still in the design phase (TenneT, 2026f). Its pricing rule is still debated, so we compare it like for like with pay-as-cleared. Figure \ref{fig:timeline} shows these events and the other public documents this study draws on.

\begin{figure}[htbp]
\centering
\includegraphics[width=0.92\textwidth]{figures/fig_2_1_timeline.png}
\caption[Timeline of the Dutch capacity mechanism and the evidence used]{The Dutch capacity mechanism moved from diagnosis to design within five months of 2026. Dates of publication. Source: TenneT (2025a, 2026a, 2026c), Guidehouse and Frontier Economics (2026), Rechtbank Gelderland (2026), Ministerie van Klimaat en Groene Groei (2026a, 2026b), ACM (2026a), NOS (2026), CBS (2026a).}
\label{fig:timeline}
\end{figure}

Three numbers decide what such a mechanism costs a Dutch household. The first is the volume, how many megawatts of firm capacity TenneT buys. The second is the price at which the auction clears. The third is the share of the total that households pay. Each of the three depends on a forecast of demand. The volume depends on it directly, because the purchase is sized so that LOLE meets the standard with the demand it expects. The price depends on it through the supply curve, because a larger purchase reaches more expensive capacity. The household share depends on it because the cost is spread by consumption in scarce hours, and the mix of users in those hours changes with demand.

Data centres are the most uncertain block of that demand. In MVZ 2026 the category "Datacenters & ICT" grows from 8.5 TWh in 2025 to 20.0 TWh in 2030 in the high scenario and to 15.9 TWh in the low scenario (TenneT, 2026b). PBL's *Klimaat- en Energieverkenning 2026* (KEV 2026, p. 112) projects 56 [29–70] PJ (15.6 [8.1–19.4] TWh) in 2030, from 21 PJ in 2025. Statistics Netherlands (CBS) measured 5.7 TWh of data-centre use in 2025, up 12% on 2024 (CBS, 2026a). About 15 GW of data-centre requests wait for a grid connection, close to one third of all demand requests in the queue (NOS, 2026). Figure \ref{fig:mvzpaths} sets the MVZ paths and PBL KEV 2026 against the CBS measurements. The gap between the two lines is the subject of this study.

\begin{figure}[htbp]
\centering
\includegraphics[width=0.85\textwidth]{figures/fig_1_1_mvz_paths.png}
\caption[MVZ 2026 data-centre paths against CBS actuals]{MVZ 2026 expects data-centre use to more than double between 2025 and 2030 in both scenarios, while CBS measured 12\% growth in 2025. The low path is the high path two years later. TWh per year. The MVZ base of 8.5 TWh covers "Datacenters \& ICT", the CBS figure covers data centres only. Source: TenneT (2026b), CBS (2026a).}
\label{fig:mvzpaths}
\end{figure}

TenneT expects data-centre demand to rise more than industrial demand, partly driven by AI, and notes that data centres run almost continuously (Solar Magazine, 2026a). The cabinet writes that the Belgian mechanism contracts \"bijna drie keer minder vermogen dan in Nederland nodig kan zijn\", almost three times less capacity than the Netherlands may need (Ministerie van Klimaat en Groene Groei, 2026a). If the data-centre forecast behind that volume is too high, consumers pay for it. The point is not new. In the United States, consumer advocates have argued for years that the PJM capacity market buys for load forecasts that turn out too high, and that consumers pay for capacity that is never needed (Wilson, 2020, Joint Consumer Advocates, 2024).

## The problem

Volume, cost and allocation all hang on uncertain demand. If TenneT buys for MVZ high and data-centre demand arrives more slowly, consumers pay for capacity that guards against load that does not exist. We call this load "over-forecast demand". If TenneT buys too little and the load does arrive, LOLE exceeds the standard. The right answer depends on how likely each outcome is, on what each costs, and on how the auction turns a volume into a price.

Data centres are a good place to study this trade-off for two reasons. They are the largest single source of growth in the MVZ high scenario between 2025 and 2030. They also leave a clearer public evidence trail than most other demand. There are measured actuals (CBS), a public queue with connection dates by area (the capacity map of Netbeheer Nederland), a public record of queue attrition (TenneT's 2025 queue clean-up), permit caps (Noord-Holland) and recent court rulings. That evidence lets us build a distribution of data-centre demand from the bottom up, instead of choosing a single path.

## Research questions

The study answers three research questions and one combined question, as set in the study brief.

**RQ1 (volume).** For delivery years 2029-30, 2030, 2033 and 2035, what is the probability distribution of Dutch data-centre electricity demand, built bottom-up from queue, permit, grid-relief and actual-consumption evidence? How does it compare with the data-centre component of the MVZ 2026 scenarios, and how much firm capacity does each MW or TWh of that demand require to keep LOLE at or below 4 hours?

**RQ2 (procurement under uncertainty).** Given that distribution, what procurement volume minimises the expected cost to consumers when you weigh capacity bought for demand that does not come against shortfall costs? How much is saved by splitting purchases between a four-years-ahead (T-4) and a one-year-ahead (T-1) auction, as Belgium does?

**RQ3 (who pays).** Under the cabinet's rule (cost tied to consumption at scarcity), how is the total cost shared between households, other small users, industry and data centres under several defensible definitions of "scarcity"? What does a typical household pay, and how much less with EV smart charging, a flexible heat pump or a home battery?

**Combined.** Euros per household per year from the capacity mechanism, how much of it comes from data-centre demand that is forecast but never connects ("over-forecast demand"), and how much each lever removes.

Working through these questions raised sub-questions that the brief did not name but that the answers depend on. Table \ref{tab:subq} lists them.

| Question | Sub-question answered | Section |
|-----------------|--------------------------------------------------------------------|---------------|
| RQ1 | Should the model be compared with MVZ on growth since 2025 or on the level of use? | 3.11, 4.3 |
| RQ1 | How much extra data-centre load can the system take before the Dutch share of TenneT's coordinated run returns (threshold X)? | 4.3, 5.2 |
| RQ1 | Does the result change if the existing fleet holds more unused contracted capacity? | 5.1 |
| RQ2 | How much of the cost of over-forecasting is extra volume, and how much is a higher price on all volume? | 4.6, 5.3 |
| RQ2 | How much does the pricing design (stepped, sloped, pay-as-bid, caps) change that cost? | 5.3 |
| RQ2 | What does the design direction cost for 2029-30, with the whole volume at Y-1, and how much market power does that leave? | 4.6, 5.4 |
| RQ2 | What does a T-4 and T-1 split save when the T-1 auction can only reach the capacity still on the system? | 4.7, 5.4 |
| RQ3 | Which hours are scarce: the Dutch single node or the combined region around it? | 4.8, 5.5 |
| RQ3 | Which household lever saves most, and is the ranking robust to the weather? | 5.5 |

Table: Sub-questions answered in this study, beyond those named in the brief. \label{tab:subq}

## Scope

We study delivery year 2029-30 on the MVZ 2030 high system. That is the first year the mechanism delivers, and the only year for which TenneT published both a coordinated run and a run in which only the Netherlands acts that remain valid after the October 2026 correction (TenneT, 2026c). Section 4.4 explains why 2033 and 2035 drop out of the volume analysis. The demand model itself runs from 2025 to 2035, so RQ1's demand distribution covers all four years.

Only data-centre demand is uncertain in this study. Weather, other demand, imports and the rest of the fleet stay at their MVZ 2026 values in the baseline, while Section \ref{dd-results} tests cross-border Y-1 entry, an illustrative older-gas proxy for Article 22 CO2 limits, SDE++ exclusion, DSR derating, and VoLL-sloped demand explicitly. This is a deliberate choice. It isolates the effect of the most uncertain input, and it lets every result be traced back to TenneT's published runs.

This is not an adequacy model to rival TenneT's. TenneT runs a coupled European market model over 36 weather years and 10 outage draws. We built a single-node model as a check and found that it cannot reproduce TenneT's sensitivity to the margin (Section 4.5). We therefore take volumes from TenneT's own runs and use our model only for the timing of scarcity. All data are public. No source behind a login was used.

## Contribution

The study adds five pieces of public evidence.

1. A bottom-up probability distribution of Dutch data-centre demand to 2035, built from measured use, the public connection queue, the 2025 queue clean-up, permit caps and grid-relief dates. Every input without a public value is a labelled working assumption with a sweep.
2. An exact link from that distribution to TenneT's own capacity runs. One MW less flat load needs one MW less perfectly firm capacity, in any model (Section 4.4). With this identity we can read the Dutch need for each demand draw from TenneT's two published runs, without our own adequacy model.
3. Threshold X. In TenneT's coordinated run the Netherlands adds 0.4 GW. We find the amount of extra data-centre load that the system can take before that need returns. In 2030 it is 160 to 490 MW at the median draw, depending on how much of MVZ's "Datacenters & ICT" growth is ICT rather than data centres.
4. A public estimate of who pays, with the household share under several definitions of scarcity and under the small-user tariff windows that ACM has ordered.
5. A negative finding with a practical use. A single-node adequacy model overstates the Dutch sensitivity to the capacity margin about sevenfold against MVZ 2026. Studies that size Dutch capacity with such a model should expect volumes that are far too small.

We also apply known methods to the Dutch case. These are the newsvendor rule for procurement under uncertainty (alongside Great Britain's "least-worst regret" procurement approach; Panel of Technical Experts, 2026, pp. 4, 12), the over-procurement lens from the PJM debate, the sloped demand curve of the Belgian capacity remuneration mechanism (CRM), and allocation of cost by loss-of-load probability (LOLP).

Not every result is equally firm. We sort them into four tiers, used in every chapter (Table \ref{tab:tiers}).

| Tier | Label | Applies to |
|----------------|----------------------------------|--------------------------------------------------|
| Robust | Built on TenneT's runs plus the identity | Coordinated and only-NL needs, the CBS trigger |
| Conditional | The queue compared with MVZ | Demand distribution, threshold X, MW that must run by 2030, pool sweep, lead-time break-even |
| Range | Depends on scarcity definition and draft ACM tariff weights | Group shares, euros per household and archetype, lever savings |
| Exploratory | Depends on our own supply curve | Total cost, over-forecast split, pricing designs, caps, procurement policies, payback obligation |

Table: Robustness tiers used throughout the report. \label{tab:tiers}

## Reading guide

Chapter 2 reviews resource adequacy, capacity mechanisms, demand forecasting, data-centre demand, queues and tariffs, and states the gap this study fills. Chapter 3 describes every data source, its licence and its limits, and closes with the assumption register. Chapter 4 sets out the method, from the demand draws to euros per household, with numbered equations. Chapter 5 gives the results per research question, Chapter 6 the validation, Chapter 7 the discussion and limits, and Chapter 8 the conclusions and the questions the analysis raises. The appendices hold the full assumption register, derivations, extra sensitivities, a guide to the dashboard, the code structure and the handling of the October 2026 MVZ correction.

Euros are per year and exclude VAT unless stated. MW are rounded to the nearest 10, TWh to one decimal, EUR M to whole numbers and euros per household to one decimal. Ranges are written "160 to 490 MW". Uncertainty is given as P10 to P90 of the Monte Carlo draws, with the median (P50).

# Background and literature

## Resource adequacy

Resource adequacy is the ability of a power system to meet demand at all times with the capacity, storage, demand response and imports it has. It is measured with probabilistic indicators over many weather years and outage draws. LOLE is the expected number of hours a year in which some demand cannot be served. Expected energy not served (EENS) is the expected volume of that unserved demand, in MWh or GWh a year. The loss-of-load probability (LOLP) of an hour is the chance that the hour is short. LOLE is the sum of the hourly LOLPs over a year.

A reliability standard sets the LOLE a country accepts. The Netherlands uses 4 hours a year. This norm is applied in practice, in TenneT's monitoring and in the cabinet's letters, but the government has not yet set it formally with the European method. Under the EU electricity regulation, member states that introduce a capacity mechanism must set their standard with the method that ACER adopted in Decision 23/2020. That method links three quantities: the value of lost load (VoLL), the cost of new entry (CONE) of a reference technology, and the reliability standard itself (ACER, 2020). The intuition is simple. One more MW of peaking capacity costs CONE a year. It prevents roughly one MWh of lost load for each hour of LOLE at the margin, valued at VoLL. At the optimum the two match, so the efficient LOLE is close to CONE divided by VoLL.

With the inputs used in this study, that ratio is about 0.9 hours. ACM's VoLL for the Netherlands is 68,887 EUR/MWh (cited in Guidehouse and Frontier Economics, 2026). Our net CONE for a new open-cycle gas turbine (OCGT) is 60.2 kEUR/MW a year (Section 4.6). The ratio is 60,200 divided by 68,887, or about 0.9 hours. The gross CONE of 65.0 kEUR/MW gives about 0.9 hours too. Both inputs may have risen since they were published. Turbine prices have gone up, which raises CONE, and VoLL is from a 2022 study. So the economic standard is uncertain, and this simple ratio is not an estimate of it. The ACER method also weighs other factors that we do not model. We do not re-estimate the Dutch standard. We note it because the cabinet's November letter says the government will set the standard formally, with VoLL from an external ACM study and CONE from ACER data (Ministerie van Klimaat en Groene Groei, 2026b). Any change to the standard would move the volume. We return to this in Chapter 7.

TenneT's MVZ follows the European Resource Adequacy Assessment (ERAA) method. It simulates the coupled European market for each target year over 36 climate years and 10 random outage draws, or 360 simulations a year (TenneT, 2026a, 2026d). Because the model is coupled, scarcity in one country affects its neighbours. When the region is short, a curtailment-sharing rule spreads the shortfall over the countries that are short together. This feature matters later. It is the reason a single-node model of the Netherlands cannot reproduce TenneT's results (Section 4.5).

## Capacity mechanisms in Europe

A capacity mechanism pays providers for being available in scarce hours, on top of what they earn in the energy market. European practice falls into two families. A strategic reserve keeps a small set of plants outside the market and dispatches them only when the market fails to clear. A market-wide mechanism pays all eligible capacity, existing and new, through a central auction. The Netherlands chose the second family (Ministerie van Klimaat en Groene Groei, 2026a). Guidehouse and Frontier Economics (2026) compared the options for the ministry and set out the main design choices.

**The Belgian CRM.** Belgium is the closest example in design and geography. Elia runs a market-wide CRM with a four-years-ahead auction (Y-4) and a one-year-ahead auction (Y-1), and has added a two-years-ahead auction (Y-2). It pays as bid. Demand is a sloped curve, defined by points A, B and C. Point A sets the volume at which the price reaches the global cap. Point B sits at the target volume with a price equal to net CONE. Point C is the volume at which the price falls to zero. Existing capacity faces an intermediate price cap, so that units with low fixed costs cannot bid as high as new build (Elia, 2024). Elia's calibration for delivery year 2029-30 also assumes that half of the extra data-centre load is flexible (Elia, 2024). The auction results are public. Figure \ref{fig:becrm} summarises those relevant to the first Dutch delivery year.

\begin{figure}[htbp]
\centering
\includegraphics[width=0.95\textwidth]{figures/fig_2_2_belgian_crm.png}
\caption[Belgian CRM auction results, 2025 and 2026]{Belgian CRM auctions selected 0.0 to 4.7 GW of derated capacity at average prices of 14.0 to 27.3 kEUR/MW a year. Volumes in GW derated, prices are pay-as-bid volume-weighted averages in kEUR per derated MW a year. The Y-1 auction for 2027-28 selected no capacity. Source: Elia CRM auction reports (Elia, 2025a, 2026).}
\label{fig:becrm}
\end{figure}

The Y-4 auction for 2029-30 selected 4,690 MW of derated capacity at an average of 27.3 kEUR/MW a year, with a highest selected bid of 74.3 kEUR/MW (Elia, 2025a). Across all auctions, Belgium has contracted 7,200 MW of derated capacity for 2029-30. The cabinet quotes the annual Belgian cost as EUR 183 M for 2025-26 and EUR 125 M for 2026-27 (Ministerie van Klimaat en Groene Groei, 2026a). The Belgian prices give a first check on our supply curve (Chapter 6).

**The GB capacity market and derating.** Great Britain runs a market-wide capacity market with a T-4 and a T-1 auction and a pay-as-clear price. Each technology counts only at a derating factor, the share of its nameplate capacity that is expected to be available when the system is short. The method is reviewed every year by an independent panel (Panel of Technical Experts, 2026). Derating matters for this study because battery storage, demand response and variable renewables count for much less than their installed capacity. We take derating from TenneT's own data, as the average contribution of each technology during Dutch shortage hours in MVZ 2026 (Section 4.6). As a check, a Belgian market party reports Elia's factors of 27% for 2-hour batteries and 42% for 4-hour batteries (Flexcity, 2026).

**State-aid rules and the 2026 legislative track.** A capacity mechanism is state aid and needs European Commission approval, alongside a national legal mandate initiated via the **7 July 2026 Electricity Market Design (*EMD*) bill** amending *Energiewet* art. 5.12. Under Regulation (EU) 2019/943 Art. 20(3), the Netherlands submitted its **Market Reform Plan / Implementation Plan on 8 September 2026**, and during the Commission's public consultation (closed **12 October 2026**), University of Groningen (RUG) researchers and Beyond Fossil Fuels challenged empirical claims of missing operational profitability for Dutch gas plants over 2015–2025, directly testing the robustness of retaining retiring gas capacity. For state-aid clearance, the **Clean Industrial Deal State Aid Framework (CISAF, OJ C/2025/3602)** offers a fast-track route (6–12 months) that assumes *pay-as-cleared* pricing, 75–90% main procurement at T-4/T-6, ERAA central-reference de-rating, and cross-border participation (or >=10% + max entry capacity in adjustment auctions). Guidehouse and Frontier Economics (2026) suggest a global price cap of 1.25 to 1.5 times net CONE and warn that departing from CISAF Annex I—as the July 2026 design direction does via pay-as-bid and 100% Y-1 procurement (whereas CISAF Annex I criterion 9 *requires* a cost-justified exemption for bid caps)—may require a full **CEEAG Section 4.8** review (which took Belgium **24 months**, July 2019–August 2021), creating timeline risk for the Cabinet's Q3 2027 EC approval and 2028 tender targets unless aligned with CISAF or granted a Commission derogation. Notably, both neighboring mechanisms confirm that early pricing choices remain contested: Belgium's October 2026 CRM auction (0.8 GW for Y-4 2030–31 at 18.1 kEUR/MW/yr, heavily won by ~0.5 GW BESS) and Germany's **StromVKG** (enacted July 2026, EC State Aid approved September 2026 for initial 9 GW 15-year pay-as-bid tenders up to 244 kEUR/MW/yr before market-wide auctions) both use pay-as-bid for initial or current procurement.

**The Dutch design direction.** In July 2026 TenneT published the high-level design of the Dutch mechanism, the design direction of TenneT, the ministry and ACM (TenneT, 2026f). The document states that it is still in the design phase. It pays as bid, with an intermediate price cap (IPC) for existing units, an exemption above the IPC for units that prove missing money, and a global price cap. The first three delivery years buy 100% of the volume one year ahead (Y-1). From then on the main auction buys 75% to 90% four years ahead (Y-4), with a Y-1 adjustment auction. At least 90% of the cost goes to consumption in the 1% to 5% of hours that are scarcest or most expensive in the day-ahead market, and small connections are linked to time-of-use tariffs. A payback obligation, a reliability option, applies to generation, capped at the annual payment, with batteries exempt and a possible bidding obligation for demand response. A derogation from cross-border participation was planned. Volume and derating are calibrated on the MVZ, and the reliability standard follows from VoLL and CONE. The cabinet's November letter confirms the first auction in 2028 for 2029-30, the cost on use in the scarcest hours, the link between small connections and time-of-use tariffs with a proposal of the grid operators to come, and a design to be completed in December 2026 with Commission approval targeted for the third quarter of 2027 (Ministerie van Klimaat en Groene Groei, 2026b). We take the design direction as the base for 2029-30 and compare its pricing rule like for like with pay-as-cleared (Section \ref{dd-method}).

**The debate on the pricing rule.** The pricing rule is still contested. Pay-as-bid is the published design direction (TenneT, 2026f). Pay-as-cleared is the design of the CISAF fast track and the preference Energie-Nederland stated in the technical sounding board minutes of 29 October 2026, with a workshop on the agenda for 18 November 2026 (TenneT, 2026g, slides 3, 21; 2026k). The slides of that session state that the information shared is still in the design phase and confers no rights. They plan the design notes for 31 March 2027. The same session proposed a dimensioning method that treats cross-border capacity differently from the July document: the expected foreign contribution is subtracted from the volume, and on explicit borders foreign capacity may bid in the Y-1 auction up to its maximum entry capacity. It also proposed a demand curve that values avoided unmet demand at VoLL, and a default reservation of 25% for Y-1 in later Y-4 auctions (TenneT, 2026g). We treat both pricing rules as open and favour neither.

**TenneT sounding board sessions 1 to 4 (August–October 2026).** We inspected the four public *Technische Klankbordgroep Capaciteitsmechanisme* session archives preceding Session 5—Session 1 (27 August 2026 kick-off), Session 2 (17 September 2026), Session 3 (8 October 2026), and Session 4 (29 October 2026, published in December 2026; TenneT, 2026h–k)—specifically for TenneT's stance on three parameters central to our model:

- *IPC level:* Addressed qualitatively in Session 1 (proposing an IPC, a global price cap, and a missing-money derogation process, with the calculation method to be developed), **unaddressed** in Session 2 (whose agenda covered only scope, availability monitoring, CO2 limits, and payback obligations), addressed in depth in Session 3 (where sounding board participants favour a uniform IPC over technology-specific caps, paired with ex-ante ACM missing-money derogations for 1-year capacity market units, while deferring numeric values to the future calibration report), and addressed briefly as a bid-compliance requirement and strategic-bidding mitigation in Session 4. None of Sessions 1–4 publishes a numeric EUR/MW-yr IPC value.
- *Bid shading:* The literal English phrase "bid shading" is absent across all four archives, but strategic bidding (*strategisch biedgedrag*) under pay-as-bid is recognized in Sessions 1, 3, and 4 (and **unaddressed** as an auction-design item in Session 2, save for a passing VNO-NCW question on literature linking strike prices to bidding behaviour). In Session 3, TenneT notes that mixing 1-year and multi-year contracts under an IPC still leaves *"de optie om strategisch te bieden"* and distributes Elia's 2019 IPC Design Note describing rational bidding up toward the anticipated clearing price. In Session 4, TenneT defends pay-as-bid on unit heterogeneity and Belgian/German alignment while noting that *"Strategic bidding may weaken this link"* and relying qualitatively on transparency, competition, REMIT compliance, price caps, and periodic evaluation, without quantifying any shading factor.
- *Y-1 contract length:* Addressed in general terms in Session 1 (100% Y-1 procurement for the first three delivery years, 75–90% Y-4 / Y-1 thereafter, and multi-year contracts up to 15 years, with participants asking to distinguish auction timing from contract duration), **unaddressed** in Session 2, addressed on general contract-duration rules (+1 year per EUR 25,000/derated MW of eligible CAPEX, capped at 8 years for fossil and 15 years for new non-fossil capacity) and a 1-year delivery window (1 November–31 October) in Session 3, and addressed explicitly in Session 4: foreign cross-border capacity is restricted to **Y-1 auctions and 1-year contracts only** (*"No multi-year contracts for foreign capacities"*), the 100% Y-1 transition period is reiterated, and market parties warn that even **Y-4** may provide too tight a lead time for new-build equipment and permitting—prompting TenneT to commit to a lead-time study—while domestic Y-1 multi-year eligibility is not explicitly closed in Sessions 1–4.

## Demand forecasting in capacity markets

A capacity auction is a bet on future demand. The auctioneer must fix the volume years before the delivery year. If demand turns out lower, consumers pay for more capacity than the standard needs. If it turns out higher, the system is short. This is the classic newsvendor problem from operations research. A seller orders stock before demand is known. Each unit ordered but unsold costs the order price. Each unit of unmet demand costs the lost margin. The order that minimises expected cost is the quantile of the demand distribution at the critical fractile, the shortage cost divided by the sum of the shortage and excess costs. We apply this rule to capacity in Section 4.7.

The PJM capacity market in the United States offers the longest public record of forecast error in capacity procurement. In a report for the Sierra Club and the Natural Resources Defense Council, Wilson (2020) argued that PJM procured far more capacity than needed, in part because its peak load forecasts were too high. In 2024 a group of state consumer advocates filed a complaint at the Federal Energy Regulatory Commission (FERC). They stated that PJM's load forecast at the time of each base residual auction had been overstated by an average of 6.25% (Joint Consumer Advocates, 2024). We do not take the PJM numbers into the Dutch case. Markets, forecasting methods and demand drivers differ. We take two lessons. First, forecast error in capacity markets has been systematic, not random, in at least one large market. Second, the cost of that error is not only the extra volume. Under a pay-as-clear price the extra volume also raises the price paid on all capacity. Section 4.6 splits the cost of over-forecasting into these two parts exactly.

## Data-centre demand

Global data-centre electricity use is expected to rise steeply. The International Energy Agency projects it to more than double to about 945 TWh by 2030 (IEA, 2025). Most of that growth is in the United States and China. Europe's growth depends heavily on grid access. Ember (2025) reports that European data centres used about 44% of their nominal grid capacity in 2024. That utilisation gap is the reason a fleet's contracted capacity overstates its consumption, and it is one of the inputs of our model.

In the Netherlands, CBS reports that data centres used 5,664 GWh in 2025, or 5.0% of national electricity use, up from 4.6% in 2024 (CBS, 2026a). Around 50 large sites account for more than 90% of the total. The growth of 12% in 2025 came from sites already connected, since few new connections were possible in the congested areas where most data centres sit.

Policy limits new large data centres in three ways. National planning policy limits hyperscale data centres to designated locations. In Noord-Holland, municipalities have agreed to cap new data-centre permits at 550 MW, a figure that Netbeheer Nederland uses in a recent code proposal (Netbeheer Nederland, 2026b). And in large parts of the country, TenneT cannot offer new firm connections until grid reinforcements are finished.

The courts have backed TenneT's queue. In April 2026, a summary-proceedings judge in the Gelderland court ruled that TenneT may keep developer Goodman's 70 MW data-centre project at Vijfhuizen in Noord-Holland on the waiting list. The judge found that TenneT's public tasks outweighed the developer's financial interest (Rechtbank Gelderland, 2026). The developer has appealed (NL Times, 2026). The ruling matters for our model because it confirms that a place in the queue is not a connection date.

## Connection queues and attrition

Grid connection queues hold far more capacity than will ever be built. Developers request capacity at several sites, keep options open and drop projects that lose their customer or financing. The question for a forecaster is how much of a queue to believe.

The Dutch queue was cleaned up in 2025. When TenneT allocated time-bound transport rights in its congested areas, it asked every party in the queue whether its request was still viable. It removed 143 requests, totalling 37 GW of demand (TenneT, as reported by Solar Magazine, 2025). At the end of 2025, 35.0 GW of demand requests remained (Netbeheer Nederland, 2026e). So 37 of 72 GW, or 51.4% of the queued demand MW, were judged to have no realistic economic chance. That share is the calibration target of our build-chance model (Section 4.2). It is not total attrition. On our fitted model the mean build chance is 0.31, so the expected attrition of the whole queue is about 69%, and only about 2% of the queued MW connects by 2030 (P10 to P90: 1.6% to 2.8%). In v2 we read a figure of 38 GW as the queue left after the clean-up. Netbeheer Nederland gives 38.0 GW as the TenneT demand queue on 1 September 2025, before the clean-up (Netbeheer Nederland, 2025), so we now use the end-2025 figure. Since 38.0 less 37 is not 35.0, the 37 GW removed must also have covered requests outside the September count.

An independent case from the United States gives a check on that model. In 2025 AEP Ohio introduced a data-centre tariff with a minimum take-or-pay obligation of 85% of contracted demand. Before the tariff took effect, data-centre developers had asked for load studies totalling 13,023 MW at 36 sites (AEP Ohio, 2025). By 12 February 2026, 5,642 MW had signed electric service agreements under the tariff (AEP Ohio, 2026), a figure the chair of the Ohio regulator repeated to the Ohio House (Public Utilities Commission of Ohio, 2026). So 57% of the requested MW left once developers had to commit money. The Ohio Manufacturers' Association points to the other side: AEP raised its large-load forecast to PJM by about 3.3 GW because it now counts contracted MW at the 85% minimum demand rather than 60% (Ohio Manufacturers' Association, 2026). A take-or-pay charge cleans the queue, but contracted MW may still not run. The earlier screening model on which our build-chance model rests used this case as a holdout test, not as a calibration target.

Queues are not only cleaned. They also grow. Netbeheer Nederland reports that TenneT's demand queue grew from 26.4 GW at the end of 2022 to 34.2 GW in mid-2026, after the 37 GW clean-up. Regional grid operators hold another 10.0 GW (Netbeheer Nederland, 2026e, as reported by Solar Magazine, 2026b). We use these figures for the sweep in which new requests keep arriving after 2026 (Section 4.2).

## Cost allocation and network tariffs

The cabinet decided that the cost of the mechanism will be recovered through network tariffs, in proportion to each user's consumption at times of scarcity (Ministerie van Klimaat en Groene Groei, 2026b). For small users, the cost will follow the time-dependent tariff (TDT) that ACM is introducing. In July 2026 ACM ordered the grid operators to change their proposal for that tariff (ACM/UIT/683602, ACM, 2026a), defining five windows W1 to W5 (W5 covers 17:00 to 22:00 in winter, dropping the morning 07:00 to 10:00 peak, Figure \ref{fig:windows}). In October 2026 ACM published its small-user draft TDT decision (ACM/UIT/683604, 8 October 2026, p. 4; targeting **1 January 2029**) alongside its **8 October 2026** large-user TDT draft (ACM/UIT/674739, targeting **1 January 2028**), meaning TDT will be live right as DY 2029–30 opens; the small-user draft sets relative window weights of `0 / 0.31 / 0.48 / 0.65 / 1.00` (giving a 23.5% household share under R3), while final small-user window weights remain to be confirmed.

\begin{figure}[htbp]
\centering
\includegraphics[width=0.95\textwidth]{figures/fig_2_3_acm_windows.png}
\caption[ACM small-user tariff windows W1 to W5]{ACM's planned small-user tariff puts the highest window (W5) on winter evenings from 17:00 to 22:00. Window number by month and starting hour. ACM's 8 October 2026 draft sets relative weights of 0 / 0.31 / 0.48 / 0.65 / 1.00 (final small-user weights pending adoption). Source: ACM (2026a), digitised in this study.}
\label{fig:windows}
\end{figure}

Berenschot studied the effect of time-dependent network tariffs on households for the ministry (Berenschot, 2026, pp. 27, 35–36). It found strong bill dispersion by appliance mix and flexibility, and flagged medically dependent, zero-flexibility households: the up to +EUR 290/yr figure applies to roughly 220 patients on 24-hour home ventilation (not dialysis), while 50,000 to 70,000 oxygen-concentrator users face EUR 114 to 256/yr, which is currently compensated by health insurers. The cabinet's response kept TDT and asked for attention to vulnerable households (Ministerie van Klimaat en Groene Groei, 2026c). Neither study covers the capacity mechanism, but both establish why morning scarcity (19–29% of adequacy hours in 07:00–10:00) and non-flexible households create immediate TenneT/ACM tariff-alignment risk.

How scarcity hours are defined decides who pays. If scarcity is defined on the Dutch system alone, the scarce hours are those with high Dutch demand and little Dutch wind and sun. If it is defined on the combined region, they are the hours in which the Netherlands and its neighbours are short together. MVZ 2026 reports that Dutch shortage hours coincide with German shortage hours 98% of the time, with Danish 94% and with Belgian 71% (TenneT, 2026a). That is the case for a combined definition. We test both (Section 4.8).

## The gap this study fills

Three gaps stand out in the public evidence.

First, there is no open, reproducible probabilistic distribution of Dutch data-centre demand. MVZ 2026 gives two scenarios. Netbeheer Nederland's *Scenario's editie 2025* (section 4.4.3; Netbeheer Nederland, 2026a) does build demand from connection requests multiplied by realisation probability—and MVZ high uses its "extra low" path—but publishes deterministic scenario paths without an open probability distribution or reproducible queue-attrition code. PBL's *Klimaat- en Energieverkenning 2026* (p. 112) publishes a central range (`56 [29–70] PJ`, or `15.6 [8.1–19.4] TWh` in 2030) without a public bottom-up queue model. Our model is an open, reproducible visible-routes floor built from public queue and clean-up data.

Second, there is no public link from data-centre demand to the Dutch capacity need. TenneT published two runs for 2030, one coordinated and one in which only the Netherlands acts. Neither shows how the need changes with data-centre demand. The cabinet's cost range is not broken down by its drivers.

Third, there is no public estimate of who pays. The cabinet has chosen the principle but not the scarcity definition or the tariff weights. Households, other small users, industry and data centres cannot yet see their share.

This study fills these three gaps with public data, and publishes the code and results so that each step can be checked and rerun.

# Data

## Overview and licence approach

Every input of this study is public. We downloaded or saved each file on or before 30 November 2026, recorded its URL, and checked its terms of reuse before deciding what to publish with the code. The repository follows one rule. Our own derived results are committed. Raw inputs are committed only where the licence clearly allows it. Everything else is rebuilt by a committed script. Table \ref{tab:sources} lists the sources by role. The full register with URLs, licences and key numbers is `DATA_SOURCES.md` in the repository.

| Source | Version and date | What it feeds | Committed |
|---------------------------|----------------------|---------------------------------|------------------|
| TenneT MVZ 2026 report and datasets | v3.0, 10 Jun 2026 | Demand by sector, fleet, LOLE and EENS, added firm capacity | Script only |
| TenneT MVZ 2026 corrigendum | v1.1, 9 Oct 2026 | Corrected LOLE and EENS for 2028, 2033, 2035 | Script only |
| ENTSO-E ERAA 2025 | Final data release | Hourly demand, wind and solar factors, CONE, outages, neighbour capacities | Script only |
| CBS news release and StatLine | 18 Nov 2026, tables 86290NED and 83989NED | Data-centre use, households, use by sector | Yes (CC BY 4.0) |
| Capacity map, TenneT demand layer | Read 20 Nov 2026 | Queues and relief years in the 7 congested areas | No |
| Netbeheer Nederland scenarios and code proposal | Apr and Oct 2026 | MVZ category definition, Noord-Holland permit cap | Cited |
| Elia CRM auction reports and calibration files | 2024 to 2026 | Belgian prices, fixed costs, outage rates | Extracted numbers only, by script |
| Guidehouse and Frontier Economics | Jan 2026 | VoLL, price cap range | Cited |
| TenneT high-level design of the capacity mechanism | Published 6 Jul 2026 | Design direction: pricing, Y-1 share, cost allocation, payback | Cited |
| TenneT technical sounding board, sessions 1–4 | 27 Aug – 29 Oct 2026 | IPC design, strategic bidding, Y-1 and cross-border contract length | Cited |
| TenneT technical sounding board, session 5 | 18 Nov 2026 | Status of the pricing debate, dimensioning proposal, timeline | Cited |
| ACER Decision 02/2026 & ENTSO-E notice on the day-ahead price cap | 4 Feb 2026 / 13 Sep 2022 | Maximum SDAC clearing price, 4,000 EUR/MWh (6,500 EUR/MWh sensitivity per MVZ p. 85) | Cited |
| ACM tariff change order | 21 Jul 2026 | Small-user windows W1 to W5 | Yes (digitised table) |
| MFFBAS standard profiles | 2026 v1.01 | Household load shape | Script only |
| ElaadNL charging profiles | Exported 30 Nov 2026 | EV charging, unmanaged and smart | No |
| KNMI hourly weather, De Bilt | 2011 to 2026 | Heat-pump profile check | Script only |
| Ember, IEA, AEP Ohio, court ruling, news | 2025 to 2026 | Utilisation, queue attrition, context | Cited |

Table: Data sources by role. "Script only" means the repository holds the download or extraction script, not the data. \label{tab:sources}

The dashboard and every figure in this report read only the committed `results/` folder. A reader can therefore check every number in the report from a fresh copy of the repository without the raw data. Appendix \ref{data-sources-in-detail} describes each source, including TenneT's October 2026 correction of MVZ 2026 and the definition of what MVZ counts as a data centre.

**Demand shedding and demand shifting.** MVZ 2026 models two kinds of demand response (TenneT, 2026a, Annex 3). Demand shedding (vraagafschakeling) is industrial load that switches off above an activation price, about 0.8 GW in 2030 (TenneT, 2026b). Demand shifting (vraagverschuiving) moves load to cheaper hours without changing the total: electric vehicles, heat pumps, horticulture under lights and data centres. In the high scenario MVZ assumes up to 1.3 GW of shifting in 2030 and 2.0 GW in 2035 (TenneT, 2026a, Figure B3-3). MVZ models demand shifting inside the demand of mobility, the built environment, horticulture and data centres, so its market runs already net it against demand. The need we take from TenneT's runs therefore already counts it. For that reason we call demand shifting "implicit" demand response in this study, and demand shedding "explicit". Our supply curve holds only demand shedding, the part that could bid in the auction (Section \ref{the-supply-curve}).

## Assumption register

Table \ref{tab:assumptions} summarises every input of the data-centre model, with its status. "Sourced" means read from a document. "Derived" means computed from sourced numbers. "Fitted" means fitted to a sourced target. "Working" means that no public value exists, so we chose a value and swept it. The register of the cost and allocation models follows the same format and is in Appendix \ref{full-assumption-register}.

| Input | Value | Status | Source or reason | Sweep |
|------------------------|-------------------|-------|--------------------------------|------------------|
| 2025 data-centre use | 5.664 TWh | Sourced | CBS (2026a) | |
| Unused contracted pool of the existing fleet | U(0.5, 1.2) GW per draw | Working | Earlier study, check 0.82 GW from Ember 44% | 2.1 GW, 3.0 GW |
| Existing-fleet growth 2025 to 2026 | 12% | Fitted | CBS growth in 2025 | 6%, 20% |
| National data-centre queue | 15 GW | Sourced | NOS (2026), grid operators' figures | 11.6 GW |
| Data-centre share of queue | 34% | Derived | 15 / (34.2 + 10.0) GW | |
| Congested areas | 7 areas, 7.9 GW, relief 2034 to 2036 | Sourced | Capacity map | relief +2 yr |
| Build chance | Beta, a + b = 2, mean fitted | Fitted | 37 GW removed / (37 + 35.0 GW left) = 51.4% of MW, 2025 clean-up | a + b = 1, 8, target 49.3%, 56.2% |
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

Table: Assumption register of the data-centre demand model (summary). U(a, b) is a uniform draw between a and b. Full register in Appendix \ref{full-assumption-register} and in `results/dc_demand_assumptions.csv`. \label{tab:assumptions}

# Methodology

## Overview

The method is a chain of eight steps (Figure \ref{fig:method}). It starts from 10,000 draws of data-centre demand and ends with euros per household per year. Each step takes the output of the step before it and adds one public input or one modelling choice. The chain splits into three parts that match the research questions. The volume part (steps 1 to 3) answers RQ1. The cost part (steps 4 and 5) answers RQ2. The allocation part (steps 6 to 8) answers RQ3 and the combined question.

\begin{figure}[htbp]
\centering
\includegraphics[width=0.95\textwidth]{figures/fig_4_1_method.png}
\caption[Method chain from demand draws to euros per household]{The method turns each data-centre demand draw into a Dutch capacity need, a volume, a cost and a household bill, and each step carries the robustness tier of its result. Source: own work.}
\label{fig:method}
\end{figure}

The key design choice sits in step 3. We do not compute the Dutch capacity need with our own adequacy model. We take it from TenneT's two published runs and move it with each draw through an identity that holds in any model (Section 4.4). That choice is why the volume results are robust. The cost results rest on our own supply curve and are exploratory. The allocation results depend on the scarcity definition and draft ACM tariff weights (`0 / 0.31 / 0.48 / 0.65 / 1.00`, 8 October 2026 draft) and are given as a range.

## Data-centre demand model

The model builds Dutch data-centre electricity use for each year from 2025 to 2035 out of two parts: the existing fleet and new connections from the queue. Every draw of the Monte Carlo samples the uncertain inputs once. We run 10,000 draws with a fixed seed (20261130), so every result can be reproduced exactly. Data-centre load is close to flat across the hours of a year, so we treat average load in MW and energy in TWh as interchangeable, with 1 TWh a year equal to 114 MW of average load.

The existing fleet grows into its unused contracted capacity at a fitted rate. New sites come from the public queue: each block of the queue has a build chance fitted to the 2025 queue clean-up, which decays while it waits, and a connection date set by grid relief in the seven congested areas or by the time-bound headroom that TenneT has offered. Sites ramp to their utilisation over three years. No new requests join after 2026. Appendix \ref{the-data-centre-demand-model-in-detail} gives each part, and Table \ref{tab:assumptions} lists the inputs.

## Comparison with MVZ

On the growth basis (Appendix \ref{definitions-what-mvz-counts-as-a-data-centre}), the gap of draw $i$ to MVZ high in year $y$ is the difference between MVZ's growth since 2025 and the draw's growth since 2025, in GW of flat load:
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

*Tier: Robust.* We state the identity for a coupled adequacy model, because MVZ 2026 is one.

**Statement.** Take any hour of any adequacy model in which zones are linked by NTC limits or by flow-based constraints. Compare two changes to zone $z$: case A lowers its load by $\delta$, and case B raises its perfectly firm capacity by $\delta$. Suppose (i) the load change is $\delta$ in every hour, (ii) the firm capacity is available in every hour at full output, and (iii) each zone may dispose of surplus energy. Then the set of feasible zonal net positions and unserved-energy levels is the same in A and B. So any rule that picks the hour's outcome from that set, whether it minimises unserved energy, total cost or both, gives the same unserved energy in every zone and the same flow on every line or critical branch. LOLE and EENS, which are sums over hours, are equal.

**Proof and check.** In both NTC and flow-based coupling the network constraints see a zone only through its net position, generation less served load less disposed energy. Lowering flat load by $\delta$ and adding $\delta$ of firm capacity leave every net position and every unserved-energy level unchanged, so the two feasible sets map onto each other one for one. In a three-zone toy model solved for 2,000 hours, under both schemes, the two cases differ by less than $10^{-13}$ in any hour. The single-node form is
\begin{equation}
Z'_h = A'_h - L'_h = (A_h - \Delta) - (L_h - \Delta) = Z_h \quad \text{for every } h.
\label{eq:identity}
\end{equation}
Appendix \ref{proof-of-the-identity} gives the proof, the toy model and where the identity can fail. Two points in MVZ 2026 work in our favour here: TenneT shares shortages across zones by local shortfall rather than by total load (MVZ 2026, p. 60), which removes the load-proportional sharing error, and TenneT's coupled LOLE slope predicts 7.2 hours at MVZ low's demand reduction, matching MVZ low's published 7.2 hours directly. Even under load-proportional sharing, the Dutch share of a shared shortfall moves by only about 3% for 0.5 GW.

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

The capacity auction for delivery year 2029-30 buys derated MW. Each MW of installed capacity counts only for its derating factor, its expected contribution in scarce hours. We take derating from MVZ 2026, as the average contribution of each technology during Dutch shortage hours, interpolated between the two published years 2028 and 2035. For 2030 this gives 0.84 for gas, 0.72 for waste and other renewables, 0.43 for demand response, 0.07 for batteries and 1.0 for nuclear. The battery factor is low because MVZ's batteries are often empty in long shortage spells. MVZ publishes one firm contribution for shedding and shifting together, so the 0.43 is their combined ratio.

We build a supply curve of derated MW against bids, in kEUR per derated MW a year, from five blocks (Table \ref{tab:supply}). The demand-response block holds only MVZ's 0.8 GW of demand shedding in 2030. MVZ's demand shifting (1.3 GW in 2030) is already netted in MVZ's demand and so in TenneT's need, and it would not bid in the auction, so it is in neither the supply curve nor $E_{\mathrm{exist}}$ (Chapter \ref{data}). Each existing unit bids the part of its fixed cost that the energy market does not cover, divided by its derating:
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
| Demand shedding | 0.3 | 6.5 | Elia fixed cost 13, half earned in the energy market |
| Existing gas | 11.9 | 11.9 to 23.2 | Elia fixed cost 20 to 39, half earned in the market, derating 0.84 |
| Gas the MVZ fleet loses by 2030, if kept | 2.9 | 34.8 | Fixed cost 39, a quarter earned in the market |
| New OCGT | unlimited | 60.2 | Net CONE |

Table: Supply curve for delivery year 2029-30. Bids in kEUR per derated MW a year. The existing fleet without the gas that closes by 2030 holds 14.4 GW derated. Demand shifting is netted in MVZ's demand and is not a block. Energy-market shares are working assumptions, swept in Chapter 5. Source: own model from TenneT (2026b), Elia (2024) and ENTSO-E (2025). \label{tab:supply}

The existing fleet that MVZ 2030 high counts on holds $E_{\mathrm{exist}} = 14.4$ GW derated. The gas that MVZ expects to close between 2025 and 2030 (3.4 GW installed, 2.9 GW derated) can be kept by a capacity contract, at a higher bid. TenneT's own `EVA - Detailed` files (`data/raw/mvz2026_datasets`; TenneT, 2026b) publish modelled Dutch gas-plant energy-market income and fixed costs; our base energy-market shares (one half for existing units, one quarter for closing units, 15% for new build) are working assumptions that we sweep against TenneT's EVA values in Chapter 5.

### Volume per draw

The volume that meets the standard for draw $i$ is the existing fleet plus the Dutch need of Equation \ref{eq:onlynl} or \ref{eq:coord}:
\begin{equation}
V_i = E_{\mathrm{exist}} + R_{\mathrm{case}} - g_i,
\label{eq:volume}
\end{equation}
where $R_{\mathrm{case}}$ is 3.64 GW or 0.4 GW. We do not floor $V_i$ at the existing fleet. A draw with lower demand needs less volume, and some existing units then go without a contract. Buying for MVZ high means $g = 0$, so $V_H = E_{\mathrm{exist}} + R_{\mathrm{case}}$, or 14.8 GW in the coordinated case and 18.0 GW in the only-NL case.

### Pricing designs

The published design direction pays as bid, with an intermediate price cap on existing units and a global cap (TenneT, 2026f). Pay-as-cleared is the CISAF fast-track design and the position argued by Energie-Nederland (Section \ref{capacity-mechanisms-in-europe}). For 2029-30 we compare three cases on the same volumes, the same IPC and exemption and the same vertical demand.

1. **(a) Pay-as-bid, cost-based bids, and (b) pay-as-bid, shaded bids (the published design direction).** Every accepted block is paid its own bid. Bids of existing units are capped at the IPC, 30 kEUR/MW a year. That is a working value, swept at 25, anchored on the Belgian Y-4 auction for 2029-30, where selected bids under the cap averaged 25.4 (Elia, 2025a). A unit whose cost-based bid lies above the IPC is exempt and bids its cost, as the design allows on proven missing money. The global cap of 1.25 to 1.5 times net CONE does not bind. In case (a) each block bids its cost. In case (b) each block shades its bid towards the expected clearing price $P^*$, the bid of the marginal accepted block or net CONE when new resources are needed, capped by the IPC: $b = \min(\max(c, P^*), \bar{b})$, with $c$ the cost-based bid and $\bar{b}$ the IPC, or the cost for an exempt unit. Case (b) is full shading. Real bids would lie between (a) and (b).
2. **(c) Pay-as-cleared (the CISAF fast-track design).** Every accepted MW is paid the clearing price, the bid of the marginal block or net CONE when new resources are needed. Bids are cost-based and capped at the IPC, and exempt units bid their cost, as in (a). The IPC caps bids, not the clearing price, so when an exempt unit is marginal every MW is paid its bid.

The earlier versions of this study used pay-as-clear with all of MVZ high bought at T-4. We keep those designs below to show the step rule, and as the reference in Appendix \ref{app-insurance}. They are not part of the like-for-like comparison.

3. **Pay-as-clear at T-4 with stepped supply (earlier reference).** Demand is vertical at the target volume. Every accepted MW is paid the bid of the marginal block.
4. **Pay-as-clear at T-4 with a sloped demand curve (earlier reference).** As in Belgium, demand slopes. The price is at the global cap, 1.5 times net CONE, up to point A at 0.5 GW below the target. It falls to net CONE at the target (point B) and to zero at point C, 0.5 GW above it. The auction clears where supply meets this curve. The width of 0.5 GW either side is a working assumption, swept from 0.25 to 1 GW. This is the pay-as-clear reference of the earlier dashboard.
5. **Cap on existing units under pay-as-clear at T-4.** The bids of existing units can be capped at 25 or 30 kEUR/MW a year, following the Belgian intermediate price cap.

The total cost of a design for volume $V$ is the cleared volume $Q$ times the average price paid $P$:
\begin{equation}
C = Q \times P.
\label{eq:cost}
\end{equation}

### The exact split of the over-forecast cost

The cost of buying for MVZ high when draw $i$ turns out to be the truth is $C_H - C_i$. We split it into three parts. Let $Q_H$, $P_H$ be the cleared volume and average price when buying for MVZ high, and $Q_i$, $P_i$ those when buying for draw $i$'s own need. Then
\begin{equation}
C_H - C_i = Q_H P_H - Q_i P_i = \underbrace{(Q_H - Q_i)\, P_i}_{a} + \underbrace{(Q_H - Q_i)\,(P_H - P_i)}_{b} + \underbrace{Q_i\, (P_H - P_i)}_{c}.
\label{eq:split}
\end{equation}
The proof is to expand the right-hand side: the terms in $Q_H P_i$ and $Q_i P_H$ cancel and leave $Q_H P_H - Q_i P_i$. The split is exact, with no residual term. Part $a$ is the extra MW at the price the draw's own need would have cleared at. Part $b$ is the price step paid on the extra MW themselves. The extra MW are the marginal units, and they need the higher price, so $a + b = (Q_H - Q_i) P_H$ is the cost of the extra capacity. Part $c$ is the price step paid on the MW that would have been bought anyway. It buys no extra MW. Parts $b$ and $c$ together are the price part, $Q_H (P_H - P_i)$, and $a$ alone is the volume part. Under pay-as-clear $c$ can be far larger than $a + b$, because it applies to all the MW of the draw's own need, about 14 GW in the coordinated case, and not only to the extra MW. Figure \ref{fig:split} shows the volume and price parts on a stylised supply curve. Chapter 5 gives the size of all three.

\begin{figure}[htbp]
\centering
\includegraphics[width=0.8\textwidth]{figures/fig_4_5_split.png}
\caption[Exact split of the over-forecast cost into volume and price]{Under pay-as-clear, buying $V_H$ instead of $V_i$ costs the extra volume at the old price plus the price rise on every MW bought. kEUR per derated MW a year against derated GW, stylised supply curve. Source: own illustration of Equation \ref{eq:split}.}
\label{fig:split}
\end{figure}

### The design direction for delivery year 2029-30 {#dd-method}

The design direction buys 100% of the volume for the first three delivery years at Y-1, and from the fourth on 75% to 90% at Y-4 with a Y-1 adjustment auction (TenneT, 2026f). The cabinet confirms a first auction in 2028 for 2029-30 (Ministerie van Klimaat en Groene Groei, 2026b). We therefore model 2029-30 as one Y-1 auction with vertical demand at the volume of Equation \ref{eq:volume} (\path{src/design_direction.py}). To keep the 2029-30 Y-1 stack consistent with the later Y-4/Y-1 runs, the primary specification applies symmetric 30% mothballing to closing gas (the closing-gas block shrinks from 2.86 to 2.00 GW derated, leaving 16.40 GW domestic Y-1 supply, with 0% mothballing reported as a sensitivity). Because a 1-year Y-1 contract awarded in 2028 for 2029-30 cannot finance utility-scale new build (zero Y-1 new-build capacity), any target above 16.40 GW in the primary 1-year non-bankable regime leaves unserved capacity valued at the shortage valuation of 275.5 kEUR/MW/yr and clears at the global price cap (1.5 x net CONE = 90.3 kEUR/MW/yr). We test a 15-year multi-year backstop sensitivity where new short-lead build clears at net CONE (60.2 kEUR/MW/yr). The over-forecast cost compares sizing the Y-1 volume to MVZ high with sizing it to each draw's own need, the evidence at Y-1, and uses the split of Equation \ref{eq:split} with average prices paid.

**Market power on the whole volume.** With no Y-4 auction, the Y-1 auction buys the whole volume from units already built. Each owner holds its share of the gas fleet from Appendix \ref{dutch-gas-plants-and-their-owners}, pro rata. An owner is pivotal if the existing capacity without its gas is less than the volume. We bound what a pivotal owner can gain by letting it bid all its accepted gas at its cap: the IPC, or its cost if it is exempt. Without an IPC the cap is net CONE.

**Payback obligation (fixed-bid and endogenous pass-through).** The design direction includes a payback obligation for generation, capped at the annual capacity payment. Batteries are exempt, and demand response may get a bidding obligation instead (TenneT, 2026f). We model three regimes: fixed bids, endogenous pass-through with IPC exemption (bidders add expected payback to their cost bids and exempt themselves above the IPC on proven missing money), and endogenous pass-through capped at the IPC (the IPC blocks pass-through above 30 kEUR/MW/yr, creating an uncompensated missing-money wedge). Expected payback is evaluated at both the 4-hour SDAC price-cap lower bound (the harmonised day-ahead maximum clearing price of 4,000 EUR/MWh under ACER Decision 02/2026, 4 February 2026, and ENTSO-E, 13 September 2022, giving 14.0 kEUR/MW/yr at a 500 EUR/MWh strike; swept at 6,500 EUR/MWh per MVZ p. 85, giving 24.0 kEUR/MW/yr) and with 6.8 infra-cap scarcity hours at 1,500 EUR/MWh (20.8 kEUR/MW/yr at 4,000 EUR/MWh, or 30.8 kEUR/MW/yr at 6,500 EUR/MWh).

**Cross-border participation and regulatory sensitivities.** We model both the July 2026 derogation and TenneT's proposal for explicit Y-1 cross-border entry (session 4 homework of 15 October 2026, kept in the slides of 18 November) across maximum entry capacities (MEC of 1.5, 2.5, and 3.7 GW) and Belgian benchmark entry prices (14.01 to 25.39 kEUR/MW/yr), plus EU Regulation 2019/943 Article 26 grossing up and the CISAF footnote 6 Y-1 reservation in `results/v3_cisaf_xb.csv`. We also sweep SDE++ support exclusion, an illustrative older-gas proxy for Article 22 CO2 emission limits (550 g/kWh, 350 kg/kW, implemented by scaling down the closing-gas block and trimming the top end of the existing gas stack rather than plant-level CO2 intensities), viable vs. irreversible closing gas (a 50% energy-market share vs. exit), ERAA-aligned 0.85 DSR shedding derating, and VoLL-sloped demand curves (68.9 vs. 30.0 kEUR/MWh).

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

- **Households.** PBL KEV 2026 (p. 107) projects 82 [72–92] PJ (22.8 TWh) of total household electricity use in 2030 with heat pumps inside and home EV charging outside. To avoid double-counting heat pumps on top of 2025 dwellings use, we set non-HP base household load to `22.8 TWh - heat_pumps` on the MFFBAS E1A shape, then add 70% of ERAA heat-pump demand and 60% of ERAA electric-vehicle demand (both working assumptions, swept).
- **Industry.** MVZ 2030 high industry and energy, 52.2 TWh, flat.
- **Data centres.** Flat, at the MVZ 2025 value of 8.5 TWh plus each draw's growth since 2025. Allocation uses the P50 draw.
- **Other small users.** All remaining Dutch demand: services, small businesses, agriculture and transport other than home charging, on the residual of the ERAA demand shape.

### Allocation rules

Each rule gives a weight $w_h$ to every hour and allocates the total cost $C$ to group $g$ in proportion to its weighted consumption:
\begin{equation}
S_g = \frac{\sum_h w_h L_{g,h}}{\sum_{g'} \sum_h w_h L_{g',h}}, \qquad \sum_g S_g = 1.
\label{eq:share}
\end{equation}
The sum runs over all hours of all 36 weather years. We test five rules and build the planned rule from them.

- **R0, per kWh.** $w_h = 1$ in every hour. Each group pays its share of energy.
- **R1, top hours.** $w_h = 1$ in the $N$ hours of highest residual load in each weather year, and 0 otherwise, with $N$ of 50, 100, 200 or 500. Residual load is demand minus wind and solar, either for the Netherlands alone or for the combined region of the Netherlands, Belgium, Germany, Great Britain and Denmark.
- **R2 combined, LOLP weight.** The weight is a loss-of-load probability on the combined residual load $R_h$. We add a normal shock for thermal outages with standard deviation $\sigma$ and set a threshold $K$ so that the expected number of scarce hours per weather year equals the MVZ 2030 high LOLE of 10.8 hours:
\begin{equation}
w_h = \Phi\!\left(\frac{R_h - K}{\sigma}\right), \qquad \frac{1}{36} \sum_h w_h = 10.8,
\label{eq:lolp}
\end{equation}
where $\Phi$ is the standard normal distribution function. We take $\sigma$ from the thermal fleet of the five countries in ERAA 2025, as independent 400 MW units each with a 6% outage rate. A sensitivity triples $\sigma$. This is our main cost-reflective rule. Dutch shortages coincide with German ones 98% of the time in MVZ 2026, so the combined region is closer to the hours in which the Netherlands is actually short than the Dutch node alone.
- **R2 on the NL single node.** The same weight, but taken from the single-node model's hourly LOLP. It uses only the model's timing (Section 4.5).
- **R3, ACM tariff windows (sensitivity).** Large users (industry and data centres) pay on R2 combined. The small users' combined share under R2 combined is then split between households and other small users by their consumption weighted with ACM's 8 October 2026 draft window weights (`0 / 0.31 / 0.48 / 0.65 / 1.00`). Two alternatives are swept: steep weights of 0.25, 0.5, 1, 2 and 4, and peak-only weights that count only W5.

- **Planned rule (default).** The design direction puts at least 90% of the cost on consumption in the 1% to 5% of hours that are scarcest or most expensive in the day-ahead market (TenneT, 2026f). The cabinet confirms cost on use in the scarcest hours, with small connections linked to time-of-use tariffs and a proposal of the grid operators still to come (Ministerie van Klimaat en Groene Groei, 2026b). There is no price series for 2029-30. As the closest proxy we put 90% of the cost on R2 combined and 10% per kWh. As a literal check we put the 90% on the top 100 (about 1% of hours) or top 500 (about 6%) hours of combined residual load.

R3 was the default of earlier versions of this study. It is now a sensitivity. It shows what small users pay if their share follows the ACM windows rather than the scarcest hours, which the link to time-of-use tariffs leaves open. The window weights are its main open input. All results under the planned rule and R3 sit in the Range tier.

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

We decompose it in three ways. The **over-forecast part** is the share that comes from data-centre demand that is forecast but does not arrive. It is the cost of buying for MVZ high less the mean cost of buying each draw's own need, times the household share, per household. The **price part** is the price term of Equation \ref{eq:split} within the over-forecast part. The **lever savings** are the archetype differences above. The default view is the coordinated case, the design direction for 2029-30 (pay-as-bid with an IPC of 30 kEUR/MW a year and the whole volume at Y-1, over the range of bids), the planned rule, and no extra connections beyond the model's draws. The archetypes and the waterfall use the pay-as-clear reference of buying all of MVZ high at T-4 under R3, while the Chapter 7 tornado uses the systemic EUR M/yr 2029-30 design-direction basis directly. Chapter 5 shows the other designs and rules beside it.

## Software and reproducibility

The study runs as one Python pipeline, `python -m src.pipeline`, which runs the steps in order and writes every result to `results/`. The data-centre model, the pool sweep, the volume step, the scarcity weights, the procurement step, the allocation step and the headline each have their own module. Random draws use fixed seeds (20261130 for the demand draws and 20261201 for the weather bootstrap). The Python environment is pinned in `requirements.txt`. A comprehensive automated test suite (over 600 tests) checks, among other things, that the 2025 demand reproduces CBS in every draw, that the cost split of Equation \ref{eq:split} is exact, and that every allocation rule sums to 100%.

Some inputs must be prepared by hand. Elia's website refuses scripts, so the six auction reports must be saved manually, and the ElaadNL profiles are exports from an online tool. `DATA_SOURCES.md` lists these steps. The dashboard reads only `results/`. Appendix \ref{code-structure-and-tests} describes the code structure and how to rerun every step.


# Results

This chapter gives the results in the order of the research questions. Each section names its robustness tier from Table \ref{tab:tiers}. Unless stated otherwise, costs are for 2029-30 under the design direction of Section \ref{dd-method}: the whole volume at Y-1 with an IPC of 30 kEUR/MW a year, coordinated case, with pay-as-bid and pay-as-cleared side by side. Pay-as-bid ranges run from the lowest to the highest of four combinations: cost-based or shaded bids, on our default bid rule or the rule calibrated to Belgian bids. Household amounts use the planned rule. Pay-as-clear results at T-4 are the earlier reference and say so. Their euro ranges run from our default bid rule (first) to the Belgian-calibrated rule (second), so a range can fall. The design with 75% to 90% at Y-4 is the design for later delivery years, and its results say so (Section \ref{the-commissions-band-for-the-main-auction}). Demand and volume results use all 10,000 draws. Cost results use the 2,000-draw grid that the dashboard reads, which matches the full run to within a few EUR M.

## Data-centre demand (RQ1)

*Tier: Conditional.* The demand results depend on the queue evidence and on the visible routes of Section 4.2. They are a floor for what those routes can deliver, not a forecast of all routes.

### The distribution to 2035

Figure \ref{fig:fan} shows the demand fan against both MVZ paths, on the growth basis and on the level basis. Table \ref{tab:demand} gives the numbers. In the first delivery year the median draw uses 9.2 TWh (P10 to P90: 7.3 to 10.3 TWh). In 2030 it uses 9.4 TWh (7.4 to 10.6 TWh), an average load of 1,070 MW (850 to 1,210 MW). A second contracted-capacity sensitivity case (~4 GW contracted in 2026) puts 2030 median use at 10.6 TWh under base utilisation and 9.9 TWh with a 36–51% used share (Appendix \ref{demand-sweeps}). Growth then slows. The time-bound headroom is used up by 2030, and firm connections in the congested areas do not arrive before 2034. By 2035 the median reaches 10.0 TWh (7.6 to 12.0 TWh).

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
| Level, 2033 | 7.4 | 9.7 | 11.3 | 20.0 | 24.1 |
| Level, 2035 | 7.6 | 10.0 | 12.0 | 24.1 | 26.8 |
| Growth since 2025, delivery year | 1.6 | 3.5 | 4.6 | 6.5 | 11.0 |
| Growth since 2025, 2030 | 1.8 | 3.7 | 4.9 | 7.4 | 11.5 |
| Growth since 2025, 2033 | 1.8 | 4.0 | 5.7 | 11.5 | 15.6 |
| Growth since 2025, 2035 | 2.0 | 4.3 | 6.4 | 15.6 | 18.3 |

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

The base case gives the queue outside the seven congested areas no connection date. That choice decides more than any other input. Figure \ref{fig:lead} lets those blocks connect after a mean lead time of 2 to 6 years. With a lead time of 6 years the median 2030 use is 10.0 TWh, little above the base. With 5 years it is 11.9 TWh, and with 2 years it is 23.7 TWh, above MVZ high.

\begin{figure}[htbp]
\centering
\includegraphics[width=0.85\textwidth]{figures/fig_5_4_lead.png}
\caption[Data-centre use in 2030 against lead time outside the congested areas]{If the queue outside the seven congested areas connects within about 4.5 years, the median draw reaches MVZ low in 2030. TWh in 2030, median draw, against the mean lead time from request to connection outside the congested areas. MVZ lines on the growth basis. Source: own model, TenneT (2026b).}
\label{fig:lead}
\end{figure}

The median draw reaches MVZ low in 2030 at a lead time of 4.5 years on the growth basis and 3.9 years on the level basis. Those break-even values barely move with the share of data centres in the congested areas. At a share of 34%, 50% and 70% the break-even is 4.5, 4.4 and 4.4 years. They do depend on how much the regional grids can connect each year. With at most 1,000 MW a year the break-even stays at 4.5 years. With 500 MW a year it falls to 4.2 years, and with 250 MW a year to 3.1 years, while MVZ high is then out of reach at any lead time (results/v3_lead_cap.csv). So the question of whether MVZ low is plausible becomes a question with an observable answer: do regional grids outside the seven areas connect large users within about four and a half years? No public source answers it today. Grid operators could.

### Other inputs

A larger unused contracted pool of the existing fleet, 2.1 or 3.0 GW instead of 0.5 to 1.2 GW, lifts 2030 growth from about 420 MW to 540 or 560 MW, but no draw reaches MVZ low unless the fleet fills that pool two to four times faster than CBS measured in 2025. Appendix \ref{demand-sweeps} gives this and the other sweeps.

## Dutch capacity need and threshold X (RQ1)

*Tier: Robust (as arithmetic on TenneT's 2030 high-demand run) for the needs and the CBS trigger, Conditional for threshold X.* The needs and the trigger rest on TenneT's two published runs and the identity of Section 4.4, and do not depend on our own adequacy or supply model; however, the trigger level depends on the 2025 base (15.4 TWh if the 2023 base gap holds constant), the ICT share (9.8 TWh at 33% ICT), and MVZ sampling uncertainty (about ±4 to 6 TWh, a 90% range from TenneT's own method; our calculation). Note also that MVZ 2026 (p. 62) explicitly calls the only-NL figure "very likely an overestimate". Threshold X is measured from our visible-routes median draw, so it is the room left on our model and is only as good as that model.

**How far the trigger could be off.** TenneT simulates 360 years. Another set of years would give a slightly different answer. We repeat TenneT's own bootstrap (TenneT, 2026a, p. 58), which redraws the 360 years, and it reproduces its published range for 2028 (3.7 to 5.4 hours against 3.7 to 5.3). At the 4-hour norm the 90% range is about ±0.74 hours. One GW changes the shortage hours there by 1.07 to 1.84 hours, taken from TenneT's only-NL run (10.8 to 4.0 hours with 3.7 GW). So the need could be off by 0.40 to 0.68 GW, or ±3.5 to 6.0 TWh of flat load. With the same weather and other random outages the range is only ±0.9 to 1.5 TWh. With other weather scenarios it is ±11 to 18 TWh, which TenneT's method leaves out. TenneT published no simulated years for the runs with added capacity, so we use the spread of its 2028 high run (`src/trigger_uncertainty.py`, `results/trigger_uncertainty.csv`).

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

Threshold X is the extra data-centre load that the system can take before the Dutch coordinated need of 0.4 GW returns. Table \ref{tab:x} gives it. In 2030, if all of MVZ's growth in "Datacenters & ICT" is data centres, X is 490 MW at the median draw (350 to 710 MW). If a quarter of that growth is ICT, the MVZ high data-centre path is lower and X falls to 160 MW (20 to 380 MW). In 5.6% of draws it is then below zero. For the delivery year the values are 20 to 40 MW lower.

| Period | ICT share | X P10 (MW) | X P50 (MW) | X P90 (MW) | Draws with X below 0 |
|-----------------------|--------------|--------------|--------------|--------------|----------------------|
| 2030 | 0% | 350 | 490 | 710 | 0% |
| 2030 | 25% | 20 | 160 | 380 | 5.6% |
| Delivery year 2029-30 | 0% | 330 | 450 | 670 | 0% |
| Delivery year 2029-30 | 25% | 10 | 140 | 350 | 7.2% |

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

*Tier: Exploratory.* These results depend on our own supply curve. The structure of the results, in particular the size of the price part, is more robust than the euro amounts. This section uses the earlier pay-as-clear designs at T-4, where the price effect is clearest, to show the step rule. The like-for-like comparison of pricing rules for 2029-30 is in Section \ref{dd-results}.

### Where the auction clears

Figure \ref{fig:supply} shows the supply curve with the volumes that meet the standard. Buying for MVZ high, the coordinated case needs 14.8 GW (target volume, delivery year 2029-30). That is 0.4 GW more than the existing fleet, so the auction must keep some of the gas that would otherwise close. It clears in that block, at 34.8 kEUR/MW a year under the stepped design. The cost is EUR 514 M under the stepped design and EUR 522 M under the sloped design. The only-NL case needs 18.0 GW, beyond all existing and closing capacity. It clears on new OCGT at net CONE, 60.2 kEUR/MW a year, and costs EUR 1,086 M under either design.

\begin{figure}[tbp]
\centering
\includegraphics[width=0.9\textwidth]{figures/fig_5_6_supply.png}
\caption[Supply curve for delivery year 2029-30 with the target volumes]{Buying for MVZ high clears on closing gas in the coordinated case and on new OCGT in the only-NL case, while the median draw's need clears on existing gas. kEUR per derated MW a year against derated GW. Solid lines: volume for MVZ high. Dotted lines: volume for the median draw. Source: own model from TenneT (2026b), Elia (2024) and ENTSO-E (2025).}
\label{fig:supply}
\end{figure}

The median draw's coordinated need of 13.9 GW sits inside the existing gas block. Its price is the bid of the marginal existing gas unit, about 23 kEUR/MW a year under our default bid rule. So the move from the median draw to MVZ high crosses a step in the supply curve. That step is where the price part comes from.

### The step rule

*Tier: Range.* The over-forecast cost has three parts (Equation \ref{eq:split}). Part $a$ pays for the extra MW at the price of the draw's own need. Parts $b$ and $c$ together, the price part, are the higher price paid on all MW, because the extra MW move the clearing price. Let $p_i$ be the average price at a draw's own need and $p_H$ the price at MVZ high. Let $s = (p_H - p_i)/p_i$ be the relative price step between them and $f = (q_H - q_i)/q_H$ the relative volume difference. Then Equation \ref{eq:split} gives the price share of the over-forecast cost exactly as
\begin{equation}
\text{price share} = \frac{s}{s + f}.
\label{eq:steprule}
\end{equation}
The price share is large when the forecast error crosses a step that is large compared with the volume error, and small when the error stays on a flat part of the curve. The step rule is an exact accounting identity rather than an empirical regularity: it holds algebraically for any supply curve, so across 300 drawn supply curves it matches the computed price share to rounding precision (mean absolute error below 0.001; Figure \ref{fig:steprule}, Section \ref{how-general-the-price-effect-is}). It frames the cost results below, which illustrate it on two bid rules.

\begin{figure}[htbp]
\centering
\includegraphics[width=0.85\textwidth]{figures/fig_6_step_rule.png}
\caption[The step rule for the price share]{The share of the over-forecast cost that is price follows from the relative price step and the relative volume difference. Each dot is one of 300 supply curves, coordinated and only-NL cases. Line: Equation \ref{eq:steprule}. Source: own model, results/v3\_price\_rule\_mc.csv.}
\label{fig:steprule}
\end{figure}

### The over-forecast cost at both ends of the bid rule

One assumption of the supply curve cannot be settled from Dutch data: the share $r$ of fixed cost that existing units earn in the energy market. Our default is 0.5. Belgian existing units in the Y-4 auction for 2029-30 bid as if $r$ were 0.28 (Section \ref{back-test-of-the-bid-rule-against-belgium}). Belgium pays as bid, so those bids include any strategic mark-up, and 0.28 is a lower bound on a cost-based $r$. We report every cost headline at both ends: the Belgian-calibrated rule ($r = 0.28$) and our default ($r = 0.5$). Table \ref{tab:designs} gives the cost of buying for MVZ high, the mean cost of buying each draw's own need, and the difference, which is the over-forecast cost.

\FloatBarrier

| Design | Case | Cost for MVZ high | Mean cost of own need | Over-forecast cost | (a) Extra MW, old price | (b) Step on extra MW | (c) Step on MW bought anyway | Price share | c / (a + b) |
|---------------|---------|--------|----------|-----------|-----------|----------|-------------|------|------|
| Sloped, default bids | Coordinated | 522 | 332 | 189 | 18 | 9 | 162 | 90% | 6.0 |
| Sloped, Belgian-calibrated bids | Coordinated | 522 | 470 | 52 | 29 | 1 | 22 | 45% | 0.7 |
| Sloped, cap 30 | Coordinated | 451 | 332 | 119 | 19 | 6 | 95 | 84% | 3.8 |
| Sloped, cap 25 | Coordinated | 377 | 330 | 47 | 20 | 2 | 25 | 57% | 1.2 |
| Stepped, default bids | Coordinated | 514 | 318 | 196 | 20 | 10 | 166 | 90% | 5.5 |
| Stepped, Belgian-calibrated bids | Coordinated | 514 | 458 | 56 | 29 | 2 | 26 | 49% | 0.9 |
| Pay-as-bid, cost-based bids | Coordinated | 224 | 199 | 25 | 13 | 1 | 12 | 50% | 0.9 |
| Sloped, either bid rule | Only NL | 1,086 | 849 | 237 | 38 | 9 | 189 | 84% | 4.0 |
| Stepped, either bid rule | Only NL | 1,086 | 711 | 375 | 35 | 17 | 322 | 91% | 6.1 |
| Pay-as-bid, cost-based bids | Only NL | 357 | 307 | 50 | 16 | 2 | 33 | 69% | 1.9 |

Table: Cost of buying for MVZ high and its over-forecast part by pricing design and bid rule. EUR M per year, mean over draws. Default bids: existing units earn half their fixed cost in the energy market. Belgian-calibrated bids: they earn 28%. Caps apply to existing units, in kEUR/MW a year, with closing units accepting the cap (Section \ref{the-cap-and-the-closing-units} shows what happens when they do not). The pay-as-bid rows have cost-based bids, the low end of the design direction (Table \ref{tab:dd}). Parts $a$, $b$ and $c$ follow Equation \ref{eq:split}, and may not sum to the total because of rounding. Under pay-as-bid the prices are averages paid. Source: own model, results/procurement\_designs.csv and results/v3\_bid\_rule\_range.csv. \label{tab:designs}

The cost of buying for MVZ high is the same at both ends of the bid rule. In the coordinated case closing gas sets the price at MVZ high, and its bid depends on the closing units' own energy rent, not on $r$. In the only-NL case new build sets it. What the bid rule moves is the cost of each draw's own need. Under the default rule existing gas bids 11 to 21 kEUR/MW a year, far below the closing-gas bid of 34.8, so the step is large. Under the Belgian-calibrated rule existing gas bids 15 to 30, and the step shrinks.

In the coordinated case under the sloped design, the over-forecast cost is EUR 52 M a year at the Belgian end and EUR 189 M at the default. The price share is 45% and 90%, as Equation \ref{eq:steprule} predicts. In the only-NL case existing bids set neither price, so the over-forecast cost is the same at both ends, EUR 237 M under the sloped design and EUR 375 M under stepped supply. Over-forecasting data-centre demand costs consumers mainly through the price when the error crosses a step. How large that step is in the Dutch market is what the public data tell us least.

**What the extra MW cost, and the transfer to capacity bought anyway.** The extra capacity, $a + b$, costs EUR 27 M a year in the coordinated case under the sloped design on our default rule and EUR 30 M with Belgian-calibrated bids. Part $c$, the price step paid on capacity that would have been bought anyway, is EUR 162 M and EUR 22 M. It buys no extra MW. It is a transfer from consumers to the owners of that capacity, so it is a question of who pays, not of reliability. For each euro of extra capacity the auction transfers EUR 6.0 to inframarginal capacity on our default rule and EUR 0.7 on the Belgian-calibrated rule, and EUR 5.5 and 0.9 under stepped supply. In the only-NL case the ratio is 4.0 under the sloped design at both ends. In a single pay-as-clear auction $a + b$ cannot be bought without $c$. That is why the T-4/T-1 split, an intermediate price cap on existing units and the CISAF band matter: each limits how far buying the extra MW lifts the price paid on all the others.

Three design results follow.

1. **Caps on existing units cut the coordinated over-forecast cost only if closing units accept them.** A cap of 30 kEUR/MW a year cuts it from EUR 189 M to EUR 119 M, and a cap of 25 to EUR 47 M, because the cap limits the closing-gas bid. Section \ref{the-cap-and-the-closing-units} shows that this saving disappears once closing units are exempt from the cap, as the Commission's target model requires. In the only-NL case the cap does the opposite. The price at MVZ high is still net CONE, while the price of each draw's own need falls. The over-forecast cost rises from EUR 237 M to EUR 261 M with a cap of 25.
2. **The sloped curve barely changes the coordinated cost but lowers the only-NL over-forecast cost.** In the only-NL case the stepped design pays net CONE only when new build is marginal, while the sloped curve pays close to net CONE for most draws. So the own-need cost is higher and the over-forecast cost lower under the sloped curve.
3. **Pay-as-bid with cost-based bids gives the lowest numbers.** With cost-based bids the coordinated cost is EUR 224 M. With bids shaded towards the expected clearing price, up to the IPC, the cost runs from EUR 224 to 450 M, against EUR 514 M under pay-as-cleared on the same Y-1 volumes (Section \ref{dd-results}).

\begin{figure}[htbp]
\centering
\includegraphics[width=\textwidth]{figures/fig_5_7_designs.png}
\caption[Over-forecast cost by pricing design, in three parts]{Under pay-as-clear and our default bid rule, most of the over-forecast cost is the price step paid on MW that would have been bought anyway ($c$), not the cost of the extra MW ($a + b$). With Belgian-calibrated bids $c$ is smaller than $a + b$ (Table \ref{tab:designs}). EUR M per year, mean over 10,000 draws, so values differ from Table \ref{tab:designs} by up to EUR 5 M. Labels give the total and the ratio $c/(a+b)$. Source: own model.}
\label{fig:designs}
\end{figure}

### Extra connections

The over-forecast cost assumes that the model's draws are the truth. Figure \ref{fig:connection} adds extra new data-centre load beyond each draw. In the coordinated sloped case the over-forecast cost falls from EUR 189 M with no extra load to EUR 81 M with 250 MW, EUR 14 M with 500 MW, about EUR 4 M with 750 MW, and below zero with 1,000 MW. At 500 MW only 37% of draws still clear below the price of buying for MVZ high. If every draw is scaled up by the mean back-test error of Section \ref{back-test-of-the-demand-model} (-25.3% across all 9 four-to-five-year pairs), the coordinated sloped over-forecast cost falls to EUR 57 M at the default bid rule and EUR 24 M at the Belgian end (0% ICT).

\begin{figure}[htbp]
\centering
\includegraphics[width=0.85\textwidth]{figures/fig_5_8_connection.png}
\caption[Over-forecast cost against extra data-centre connections]{The over-forecast cost falls to almost zero once about 750 MW of extra data-centre load runs by 2030. EUR M per year against extra average MW running by 2030 beyond the model's draws. Source: own model.}
\label{fig:connection}
\end{figure}

If a quarter of MVZ's "Datacenters & ICT" growth is ICT, the MVZ high data-centre path is lower, and so is the over-forecast cost. Under the stepped design it falls to EUR 172 M in the coordinated case and to EUR 62 M in the only-NL case.

### Market assumptions

Four market assumptions move the cost of buying for MVZ high under the stepped design. If none of the closing gas can be kept, the coordinated case clears on new OCGT and costs EUR 891 M. If closing gas earns nothing in the energy market, its bid rises and the coordinated cost is EUR 686 M. With Elia-style derating instead of MVZ's, the coordinated cost is EUR 594 M and the only-NL cost EUR 1,351 M. With a new OCGT energy rent of 0% or 40%, the only-NL cost is EUR 1,277 M or EUR 766 M. The share of fixed cost that existing units earn in the energy market has no effect on the coordinated cost at MVZ high, because closing gas sets the price there. Section 7.1 shows how these assumptions carry through to the household bill.

### A check against Belgium and the cabinet

Our coordinated average price at MVZ high, about 35 kEUR/MW a year, compares with the Belgian Y-4 average of 27.3 kEUR/MW for 2029-30 and the Y-1 average of 14.0 for 2026-27 (Elia, 2025a). Our price is higher because the Dutch volume reaches closing gas. The cabinet put the cost at roughly EUR 300 to 600 M a year (Ministerie van Klimaat en Groene Groei, 2026a). Our coordinated range, from EUR 333 M for the mean own need to EUR 522 M for MVZ high, sits inside it. The only-NL case, at EUR 1,086 M, sits well above it. On the Y-1 volumes for 2029-30, the coordinated cost of EUR 224 to 450 M under pay-as-bid and EUR 514 M under pay-as-cleared sits inside it. The only-NL auction cost of EUR 280 to 506 M under pay-as-bid sits inside it on auction outlay alone, yet leaves EUR 452 M a year of unserved shortfall (EUR 732 to 958 M total social cost), while pay-as-cleared jumps to EUR 1,481 M auction cost (EUR 1,932 M social cost) under 1-year Y-1 non-bankability, or EUR 378 to 605 M and EUR 1,086 M under a multi-year backstop.

## The pricing rule for delivery year 2029-30, like for like (RQ2) {#dd-results}

*Tier: Range on an Exploratory cost.* The costs rest on our supply curve. All three cases buy the whole volume for 2029-30 at Y-1, with the same volumes, the same IPC of 30 kEUR/MW a year, the same exemption for closing units and the same vertical demand. Pay-as-bid is the published design direction (TenneT, 2026f). Pay-as-cleared is the CISAF fast-track design and the position argued by Energie-Nederland (TenneT, 2026k). We favour neither.

**Alignment with TenneT sounding board sessions 1 to 4.** Inspection of the four preceding public sounding board archives (27 August to 29 October 2026; TenneT, 2026h–k) confirms why our working parameters stand without change: (1) Sessions 1–4 publish no numeric IPC or global price cap—deferring calibration to TenneT's future calibration report—while participants in Session 3 favour a uniform IPC paired with ex-ante ACM missing-money derogations for 1-year capacity units, matching our working assumption (30 kEUR/MW/yr, swept at 25) and cost-based exemption rule; (2) Sessions 1, 3, and 4 recognize strategic bidding under pay-as-bid (with Session 3 distributing Elia's IPC note and Session 4 noting that strategic bidding may weaken the link between bids and unit-specific missing money) without quantifying a shading factor, matching our choice to bound results between cost-based and shaded bids; and (3) Session 4 restricts foreign cross-border Y-1 participation to 1-year contracts only while market parties question whether even Y-4 suffices for new-build lead times (prompting a TenneT lead-time study), supporting our 1-year non-bankable primary regime for 2029-30 alongside the 15-year multi-year backstop sensitivity (even though domestic Y-1 multi-year eligibility was not explicitly closed in Sessions 1–4). Table \ref{tab:dd} gives the three cases for both bid rules and both cases.

| Bid rule, pricing | Coord.: MVZ high | Coord.: evidence | Coord.: over-forecast | Coord.: stake | Only NL: auction (social) | Only NL: stake |
|------------------------------|----------|----------|---------------|--------|----------------|---------|
| Default, (a) pay-as-bid, cost-based | 224 | 199 | 25 | 290 | 280 (732) | 1,201 |
| Default, (b) pay-as-bid, shaded | 446 | 318 | 128 | 69 | 502 (953) | 979 |
| Default, (c) pay-as-cleared | 514 | 318 | 196 | | 1,481 (1,932) | |
| Belgian-calibrated, (a) pay-as-bid, cost-based | 317 | 287 | 30 | 198 | 372 (824) | 1,108 |
| Belgian-calibrated, (b) pay-as-bid, shaded | 450 | 421 | 30 | 64 | 506 (958) | 975 |
| Belgian-calibrated, (c) pay-as-cleared | 514 | 458 | 56 | | 1,481 (1,932) | |

Table: Pricing rules for delivery year 2029-30 on the same volumes, 100\% at Y-1, symmetric 30\% mothballing (16.40 GW domestic stack), IPC of 30 kEUR/MW a year, cost-based exemption above IPC, vertical demand, primary 1-year non-bankable regime. EUR M a year, mean over draws. In the only-NL column, auction payments sit in front and total social cost (including EUR 452 M/yr = 1.64 GW x 4 h x VoLL for 1.64 GW unserved capacity) sits in brackets. Stake in the pricing decision: pay-as-cleared less pay-as-bid, bought for MVZ high. Source: own model, results/dd\_pricing.csv and results/dd\_costs.csv. \label{tab:dd}

**Cost and Y-1 bankability.** Bought for MVZ high, the coordinated case clears cleanly with zero new build and zero shortfall at EUR 224 to 450 M under pay-as-bid and EUR 514 M (343 to 686 across the closing-gas energy-income sweep) under pay-as-cleared. Closing gas sets the clearing price at 34.8 kEUR/MW a year, exempt from the IPC on proven missing money (cost-based exemption). In the only-NL case, however, symmetric 30% mothballing trims the closing-gas block from 2.86 to 2.00 GW derated, leaving 16.40 GW of domestic Y-1 supply against an 18.04 GW target. Because a 1-year contract awarded in 2028 cannot finance 1.64 GW derated of utility-scale new build by 2029-30 (which would require about 23 GW of installed BESS at MVZ's 7% derating), 1.64 GW goes unserved in the primary 1-year non-bankable regime (EUR 452 M = 1.64 GW x 4 h x VoLL per year shortfall value) and the global price cap of 90.3 kEUR/MW binds. Only-NL auction cost then reaches EUR 280 to 506 M under pay-as-bid (EUR 732 to 958 M total social cost) and EUR 1,481 M under pay-as-cleared (EUR 1,932 M social cost). Under a 15-year multi-year backstop sensitivity for short-lead build, only NL clears with zero shortfall at EUR 378 to 605 M under pay-as-bid and EUR 1,086 M under pay-as-cleared (EUR 357 to 583 M and EUR 1,086 M at 0% mothballing). Pay-as-cleared costs the same at both ends of the bid rule in either case because exempt closing gas or the price cap/net CONE sets the marginal price.

**TenneT EVA gas-plant income and fixed-cost sensitivity.** TenneT's own `EVA - Detailed` files (`data/raw/mvz2026_datasets/EVA - Detailed - Annual net income - High demand.csv` and `Fixed cost - High demand.csv`; TenneT, 2026b) publish modelled Dutch CCGT (44/52/58% efficiency) annual net energy-market income of 36.5 to 60.4 kEUR/MW/yr (median 50.5) in 2028 and 115.1 to 154.5 kEUR/MW/yr (median 144.3) in 2030 under High demand, alongside gas fixed costs of 39.7 (low), 53.4 (medium), and 67.1 (high) kEUR/MW/yr. Table \ref{tab:evasens} varies both gas fixed costs and energy-market income shares jointly—from 50% (low) to 70–100% (central) for existing gas and 0–50% for closing gas (`results/eva_gas_income_sensitivity.csv`). Higher existing-gas energy income lowers *cost-based* pay-as-bid sharply (down to EUR 9–32 M/yr at 100% existing-gas income), because inframarginal gas units bid near zero. By contrast, *pay-as-cleared* and *shaded pay-as-bid* remain governed by the marginal closing-gas bid and the 30 kEUR/MW IPC (spanning EUR 349–698 M at EVA low fixed cost, EUR 470–939 M at medium, and EUR 590–1,180 M at high across closing-gas shares of 0–50%).

| Gas fixed cost & energy-market share (exist. / closing) | Cost-based PAB (EUR M/yr) | Shaded PAB (EUR M/yr) | Pay-as-cleared (EUR M/yr) |
|---------------------------------------------------------|---------------------------|-----------------------|---------------------------|
| Study default (Elia IPC 20–39), 50% / 25% | 224.1 | 445.8 | 514.4 |
| EVA low (39.7), 50% / 0–50% | 291.6 to 301.0 | 349.1 to 450.8 | 349.1 to 698.2 |
| EVA low (39.7), 70–100% / 0–50% | 9.4 to 188.2 | 349.1 to 450.8 | 349.1 to 698.2 |
| EVA med (53.4), 50% / 0–50% | 391.4 to 404.1 | 465.2 to 477.9 | 469.6 to 939.2 |
| EVA med (53.4), 70–100% / 0–50% | 12.7 to 252.6 | 444.6 to 457.3 | 469.6 to 939.2 |
| EVA high (67.1), 50% / 0–50% | 491.2 to 507.2 | 565.0 to 581.0 | 590.1 to 1,180.1 |
| EVA high (67.1), 70–100% / 0–50% | 16.0 to 317.1 | 447.9 to 463.8 | 590.1 to 1,180.1 |

Table: Coordinated DY 2029-30 Y-1 auction cost joint sensitivity to TenneT `EVA - Detailed` gas fixed costs (39.7 / 53.4 / 67.1 kEUR/MW/yr) and energy-market income shares (50% low to 70–100% central for existing gas; 0–50% for closing gas). EUR M a year, IPC 30 kEUR/MW/yr, 30\% mothballing, 1-year non-bankable regime. Source: own model, `results/eva_gas_income_sensitivity.csv`. \label{tab:evasens}

Across all 31 cases in `results/eva_gas_income_sensitivity.csv`, pay-as-cleared never costs less than pay-as-bid for the same bids. The direction holds by definition. The size depends on the bids: the gap runs from EUR 58 to 1,148 M with cost-based bids and EUR 0 to 716 M with full shading across 31 cases.

**The stake in the pricing decision.** The stake is the gap between pay-as-cleared and pay-as-bid. In the coordinated case it is EUR 198 to 290 M a year with cost-based bids and EUR 64 to 69 M with shaded bids, or 6.3 to 9.2 EUR and 2.0 to 2.2 EUR per household under the planned rule. Notably, that EUR 64 to 69 M shaded gap exists only because the 30 kEUR/MW IPC sits below the 34.8 kEUR/MW closing-gas bid (the gap falls to EUR 0 M once the IPC is at or above 34.8 kEUR/MW). In the only-NL case it expands to EUR 1,108 to 1,201 M (cost-based) and EUR 975 to 979 M (shaded) under 1-year Y-1 non-bankability because the global cap lifts clearing prices to 90.3 kEUR/MW while the IPC caps existing units at 30, or EUR 615 to 707 M and EUR 481 to 486 M under the multi-year backstop. Most of the pay-as-bid range is the shading assumption, not the market. In the coordinated case shading moves the cost by EUR 134 to 222 M, the bid rule by EUR 5 to 92 M. With full shading the two designs cost about the same in the coordinated case. An IPC of 25 widens the coordinated gap with shaded bids to EUR 114 to 141 M. How far real bids would shade is not known. Belgian pay-as-bid bids under the cap averaged 25.4 kEUR/MW a year (Elia, 2025a), between our cost-based bids and full shading.

**Forecast error.** Sizing the Y-1 volume to the evidence instead of MVZ high saves EUR 25 to 128 M a year under pay-as-bid and EUR 56 to 196 M under pay-as-cleared in the coordinated case. In the only-NL 1-year non-bankable regime, both MVZ high (18.04 GW) and evidence (17.16 GW) exceed the 16.40 GW domestic stack, so the auction buys the same capacity at the same price whichever volume it is sized to. **Sizing to the evidence saves nothing in that case.** The unserved capacity depends on the demand that turns up (1.64 GW at MVZ high, 0.76 GW on average at the evidence), not on the volume the auction aims for. Under a multi-year backstop, sizing to the evidence saves EUR 53 M a year across all pricing modes in the only-NL case. Under pay-as-bid with cost-based bids in the coordinated case the saving is small, EUR 25 to 30 M, because each MW is paid its own bid and $c$ is 0.6 to 0.9 euros per euro of extra capacity. With shaded bids on our default rule it is EUR 128 M, because at MVZ high exempt closing gas sets the expected clearing price and every other existing unit shades up to the IPC. Under pay-as-cleared the whole step from existing to closing gas is paid on every MW, so the saving is EUR 196 M on our default rule and $c$ is 5.5 euros per euro. An IPC of 25 cuts the shaded case on our default rule to EUR 56 M.

**Market power on the whole volume.** *Tier: Conditional.* With the whole volume bought at Y-1 there is no Y-4 auction that contracts most units first. We test it under pay-as-bid at symmetric 30% mothballing. The largest owner is pivotal in every draw, sized to MVZ high or to the evidence, on all three plant lists: RWE with 27% of the gas fleet on all plants and 33% with the uncertain Engie plants removed, and EP Netherlands with 36% on the confirmed plants only. The median residual supply index is 0.77 to 0.86 in the coordinated case (0.82 to 0.91 at the evidence) and 0.63 to 0.70 in the only-NL case. The IPC bounds what that is worth. If the largest owner bids all its accepted gas at the IPC, or at its cost where it is exempt, the cost rises by EUR 16 to 53 M a year above cost-based bids, and by EUR 0 to 29 M above shaded bids, which already sit at or near the IPC. With no IPC, the same owner bidding at net CONE adds EUR 113 to 186 M above cost-based bids in the coordinated case at MVZ high and EUR 124 to 201 M in the only-NL case (EUR 113 to 201 M like-for-like above cost-based bids). An IPC of 25 lowers the bound above cost-based bids to EUR 6 to 32 M. So in the first delivery years the IPC, rather than competition, protects consumers from market power. Section \ref{market-power-at-t-1} gives the test on the design for later delivery years.

**Payback obligation (fixed-bid vs. endogenous pass-through).** *Tier: Exploratory.* We model three reliability-option (RO) regimes on a 500 EUR/MWh strike across 4 hours at the 4,000 EUR/MWh SDAC day-ahead cap (ACER Decision 02/2026, 4 February 2026; ENTSO-E, 13 September 2022; expected payback 14.0 kEUR/MW/yr, rising to 20.8 kEUR/MW/yr with 6.8 infra-cap scarcity hours at 1,500 EUR/MWh) and a 6,500 EUR/MWh sensitivity (MVZ 2026, p. 85; expected payback 24.0 to 30.8 kEUR/MW/yr). Table \ref{tab:payback} contrasts fixed-bid accounting against endogenous pass-through.

| Coordinated, MVZ high, strike 500, EUR M/yr | Gross cost | Net consumer cost | Uncompensated IPC wedge |
|---------------------------------------------|------------|-------------------|-------------------------|
| Fixed bids (4,000 cap, 0 / 6.8 infra-cap h), PAB / clear | 224–450 / 514 | 55–257 / 321 (0 h); 11–162 / 227 (6.8 h) | 0 |
| Endogenous, IPC exempt (4,000 cap, 6.8 h), PAB / clear | 512–644 / 822 | 224–357 / 534 | 0 |
| Endogenous, IPC capped (4,000 cap, 0 h) | 385–450 / 514 | 191–257 / 321 | 33 to 111 |
| Sensitivity: 6,500 cap (MVZ p. 85), fixed (6.8 h) / IPC capped (0–6.8 h) | 224–450 / 514 | 4–33 / 88 (fixed, 6.8 h) | 146–233 (0 h); 231–318 (6.8 h) |

Table: Payback obligation on generation at a strike of 500 EUR/MWh under the 4,000 EUR/MWh SDAC price cap (ACER, 2026a; ENTSO-E, 2022) and the 6,500 EUR/MWh sensitivity (MVZ 2026, p. 85), capped at each unit's annual payment, batteries and DSR exempt. Source: own model, `results/dd_payback.csv`. \label{tab:payback}

Holding bids fixed makes a payback look like a free discount (at the 4,000 EUR/MWh cap, net cost EUR 55 to 257 M at zero infra-cap hours, or EUR 11 to 162 M with 6.8 infra-cap hours). Once bidders pass expected payback through and prove missing money above the IPC (endogenous pass-through with IPC exemption), net cost under cost-based pay-as-bid converges identically back to the no-payback gross baseline (EUR 224.1 M default, EUR 316.6 M Belgian), while gross payments climb to EUR 512 to 644 M under pay-as-bid and EUR 822 M under pay-as-cleared (6.8 h). Blocking pass-through at the IPC leaves an uncompensated missing-money wedge of **EUR 33 to 111 M/yr** at the 4,000 EUR/MWh cap (0 h), rising to **EUR 146 to 233 M/yr (0 h) and EUR 231 to 318 M/yr (6.8 h)** under the 6,500 EUR/MWh MVZ sensitivity. The RO therefore functions as a consumer hedge against scarcity price spikes rather than an expected cost reduction.

**Cross-border participation at Y-1.** *Tier: Exploratory.* We model both the July 2026 derogation and TenneT's proposal for explicit Y-1 cross-border entry (session 4 homework of 15 October 2026, kept in the slides of 18 November) across maximum entry capacities (MEC of 1.5, 2.5, and 3.7 GW) and Belgian benchmark prices (14.01 to 25.39 kEUR/MW/yr, `results/dd_cross_border.csv` and Figure \ref{fig:xbreg}, left). Grossing up demand under EU Regulation 2019/943 Article 26 (explicit Y-1 cross-border entry, V = 14.80 + MEC) raises coordinated auction outlay at MEC = 3.7 GW by **+EUR 52 to 94 M/yr** (cost-based pay-as-bid), **+EUR 111 M/yr** (shaded, IPC 30), and **+EUR 129 M/yr** (pay-as-cleared, EUR 643 M vs. 514 M). Under an un-grossed only-NL requirement (only NL with cross-border relief), admitting foreign Y-1 capacity eliminates the 1.64 GW shortfall completely once MEC >= 2.5 GW, dropping total social cost from EUR 1,932 M to **EUR 627 M (MEC = 2.5 GW) and EUR 418 to 458 M (MEC = 3.7 GW)** under pay-as-cleared (saving EUR 1,305 to 1,514 M/yr) and raising median RSI from 0.70 to 0.84 to 0.91. In later Y-4/Y-1 auctions under CISAF Annex I footnote 6 (`results/v3_cisaf_xb.csv`), capping Y-4 at max(0, 0.90 - MEC/V_H) gives a 75.0% Y-4 / 25.0% Y-1 split at MEC = 2.22 GW (matching TenneT's 18 November default) and removes all T-1 new build in only NL, saving EUR 192 to 277 M/yr on the sloped curve.

**Empirical Core Flow-Based cross-check (JAO, 2024–2026 winters).** *Tier: Exploratory.* To test whether 2.5 to 3.7 GW of NL import headroom appears inside the historical Flow-Based Market Coupling domain when neighbouring markets are tight, we query 2,928 peak-winter hours (Nov–Jan 2024–25, Dec–Jan 2025–26, and Nov–Dec 2026) from the JAO Core Publication Tool API (maximum net position, net position, and shadow prices; `src/jao_fbmc_check.py`, Joint Allocation Office, 2026). Using the Core sign convention (maximum import headroom equal to -minNL divided by 1,000 in GW), Table \ref{tab:jao_fbmc} is consistent with (grid domain only; NL was net exporting in the 2024-25 Dunkelflaute episodes and this does not prove foreign generation availability) **2.5 GW** of NL import headroom appearing in **97.2% to 98.5%** of stressed winter hours (and 100% during the Nov/Dec 2024 Dunkelflaute and Jan 2025 cold spell), whereas **3.7 GW** tightens in **23% to 35%** of stressed hours (dropping to 65.1% in Winter 2025–26). Three essential qualifications apply. First, Stressed (shadowPrice >= 50 EUR/MWh) covers **2,397 of 2,928 hours (82% = routine Core congestion, not scarcity)**. Second, in all three named Dunkelflaute and cold-spell episodes (Nov 2024 Dunkelflaute, Dec 2024 Dunkelflaute, Jan 2025 Cold Spell), mean_realized_import_gw is **negative (-3.2 to -4.2 GW; specifically -4.16, -3.21, and -3.78 GW, meaning NL was net exporting)**. Third, -minNL measures the **grid domain corner** (commercial import headroom inside Core FBMC) rather than foreign generation availability during shared scarcity. Among binding Core CNECs during stressed NL import hours, TenneT's Meeden phase-shifting transformer (PST MEE 2) ranks third overall (48 binding hours, mean shadow price EUR 158.5/MWh, max EUR 409.2/MWh, mean NL max import 4.09 GW), alongside French (Rte) and German (TennetGmbh, 50Hertz) constraints. Historical 2024–2026 Core FBMC reflects today's grid and commercial domain rather than 2030 reinforcements or ACER's official CRM MEC methodology.

| Winter slice (JAO Core FBMC, 2024–2026) | Hours | P10 max import (GW) | Median (GW) | Mean realized import (GW) | >= 2.5 GW | >= 3.7 GW |
|-----------------------------|----------|--------------|----------|-------------------|----------|----------|
| All winter hours (2024–2026) | 2,928 | 3.21 | 5.20 | -2.60 | 98.7% | 76.9% |
| Stressed (shadowPrice >= 50 EUR/MWh) | 2,397 | 3.15 | 4.88 | -2.58 | 98.5% | 73.9% |
| NL net importing & stressed | 318 | 3.21 | 4.49 | 1.25 | 97.2% | 77.4% |
| Nov 2024 Dunkelflaute (Nov 5–8) | 96 | 5.67 | 6.78 | -4.16 | 100.0% | 100.0% |
| Dec 2024 Dunkelflaute (Dec 10–14) | 120 | 3.61 | 5.12 | -3.21 | 100.0% | 85.8% |
| Jan 2025 Cold Spell (Jan 14–22) | 216 | 3.56 | 7.52 | -3.78 | 100.0% | 88.4% |
| Winter 2025–26 stressed | 949 | 3.11 | 4.08 | -2.92 | 99.1% | 65.1% |

Table: Empirical NL Core Flow-Based maximum import headroom (-minNL, grid domain corner only) and realized net import across 2,928 winter hours (2024–2026). Source: JAO Core Publication Tool API, `results/jao_fbmc_summary.csv`. \label{tab:jao_fbmc}

**Regulatory and market sensitivities for 2029-30.** *Tier: Exploratory.* Figure \ref{fig:xbreg} (right) and `results/dd_regulatory.csv` quantify six structural risks under the 2029-30 design direction at IPC 30. (1) **SDE++ cumulation exclusion:** keeping Waste & other RES in physical supply while setting their CRM payment to EUR 0 cuts coordinated shaded pay-as-bid by **-EUR 32.4 M/yr** (-EUR 37.5 M under pay-as-cleared, -EUR 97.5 M in only NL). (2) **Closing-gas viability (EC consultation):** if closing gas remains viable without exit and earns 50% of fixed cost in the energy market, as claimed in the October 2026 Market Reform Plan dispute, coordinated shaded pay-as-bid drops **-EUR 102.8 M/yr** (EUR 343 M vs. 446 M) and pay-as-cleared drops **-EUR 171.5 M/yr**. (3) **Article 22 CO2 limits (illustrative older-gas proxy) or irreversible exit:** scaling retiring gas down by half under this illustrative older-gas proxy preserves coordinated feasibility while widening only NL's shortfall to 2.64 GW, whereas 100% retiring-gas exclusion under the proxy triggers a **0.40 GW coordinated shortfall** and spikes pay-as-cleared to EUR 1,300 M (+EUR 785 M), rising to a **1.60 GW shortfall** if 1.2 GW of older OCGT is also excluded by the proxy. (4) **ERAA 0.85 DSR shedding split:** separating explicit shedding at 0.85 derating expands DSR supply from 0.34 to 0.68 GW, trimming coordinated cost-based bids by EUR 9.5 to 8.5 M and narrowing only NL's shortfall from 1.64 to **1.30 GW**. (5) **VoLL-sloped demand:** replacing vertical demand with a VoLL-derived sloped curve at zero Y-1 new-build adds **+EUR 14.2 M/yr** at 68.9 kEUR/MWh (+EUR 32.5 M at 30.0 kEUR/MWh) in the coordinated case, while in the only-NL case pay-as-cleared remains pinned at the global price cap of **EUR 1,481 M (saving = EUR 0 M)** under both VoLL values because the 1.64 GW physical shortfall persists. (6) **1.3 GW closing-gas case (our own case, from the fall in the gas fleet between 2028 and 2030, 15.4 to 14.1 GW, in MVZ Table B3-2, p. 80):** restricting closing gas to 1.3 GW installed (`mvz_p80_1.3gw_closing_gas`) leaves the coordinated case unaffected (0.0 GW unserved) while widening the only-NL shortfall from 1.64 GW to **2.88 GW** at 30% mothballing (~2.55 GW at 0% mothballing, i.e., **2.6 to 2.9 GW**).

\begin{figure}[htbp]
\centering
\includegraphics[width=\textwidth]{figures/fig_5_14_xb_reg.png}
\caption[Cross-border relief and 2029-30 regulatory levers]{Left: admitting explicit foreign Y-1 capacity removes the 1.64 GW only-NL shortfall once MEC reaches 2.5 GW, while Article 26 grossing up adds EUR 52 to 129 M/yr in the coordinated case. Right: regulatory levers around the EUR 446 M coordinated shaded pay-as-bid base (IPC = 30 kEUR/MW/yr, default 50\% energy-market share). Source: own model, results/dd\_cross\_border.csv and results/dd\_regulatory.csv.}
\label{fig:xbreg}
\end{figure}

## Procurement under uncertainty (RQ2)

*Tier: Exploratory, with a Range for the bid rule.* All policies use a mothball rate of 30% and no extra connections. Every comparison is made at equal reliability, or reports the cost and the share of draws that meet the standard side by side.

### Later delivery years: the Commission's band {#the-commissions-band-for-the-main-auction}

*This section is the design for later delivery years.* Under the design direction the main auction buys 75% to 90% at Y-4 from the fourth delivery year on, so the first Y-4 auction is for 2032-33 (TenneT, 2026f). We model it on the 2029-30 system, the only year with valid TenneT runs, so the euro amounts show the effect of the design rather than a forecast for 2032-33. They use pay-as-clear with the sloped demand curve, the default of earlier versions of this study, so they are a reference for that design rather than its cost. The dimensioning proposal of 18 November 2026 reserves 25% of the net requirement for Y-1 by default, the 75% rows of Table \ref{tab:cisaf} (TenneT, 2026g).

The cabinet aligns the Dutch mechanism with the Commission's target model (Kamerstuk 29023 nr. 753). For a market-wide mechanism, Annex I of the framework states: "One main competitive bidding process for 75 %-90 % of the estimated target demand for the delivery window should take place 4-6 years ahead of the delivery window" (European Commission, 2025, Annex I, criterion 10). Adjustment auctions may follow closer to delivery, "taking into account the lead time for developing demand response and storage". The band is both a floor and a ceiling on the share of the target that the main auction buys. The criterion names one exception: if cross-border capacity cannot take part in the main auctions, at least 10% of the estimated volume plus the maximum entry capacity must go to the adjustment auctions (footnote 6). Criterion 9 adds that Member States are free to procure less than the maximum target demand (footnote 5). A mechanism that meets every Annex I criterion is compatible with the internal market under point 111. One that does not is assessed in full. So buying all of MVZ high at T-4 is not a compliant design, and neither is the only-NL two-stage optimum, which buys 94% to 96% at T-4. A T-1 auction is part of any compliant design. The open choice is the demand that the T-1 top-up is sized to.

We compare two compliant families (\path{src/cisaf_v3.py}). Both take MVZ high as the target and buy 75%, 87.5% or 90% of it at T-4. The first tops up to MVZ high at T-1 in every draw. The second tops up to the draw's own need, which is the evidence at T-1. T-1 buys first from existing units left over at T-4. CISAF expects adjustment auctions to admit demand response and storage, so new short-lead resources can also bid at T-1, at net CONE (a working assumption). Shortfall is always measured against the draw's own need. The *compliant baseline* is 90% at T-4 with a top-up to MVZ high, the compliant policy closest to the earlier practice of buying all of MVZ high at T-4. Table \ref{tab:cisaf} gives the results.

| EUR M a year (draws meeting the standard) | Coord., default | Coord., Belgian | Only NL, default | Only NL, Belgian |
|-------------------------------------------------|------------|------------|-------------|-------------|
| Reference: all of MVZ high at T-4 (not compliant) | 522 (100%) | 522 (100%) | 1,086 (100%) | 1,086 (100%) |
| **Baseline: 90% at T-4, top-up to MVZ high** | **346 (100%)** | **481 (100%)** | **653 (100%)** | **653 (100%)** |
| 87.5% at T-4, top-up to MVZ high | 348 (100%) | 477 (100%) | 657 (100%) | 657 (100%) |
| 75% at T-4, top-up to MVZ high | 351 (100%) | 450 (100%) | 506 (100%) | 645 (100%) |
| 90% at T-4, top-up to the evidence | 313 (100%) | 450 (100%) | 601 (100%) | 601 (100%) |
| 87.5% at T-4, top-up to the evidence | 311 (100%) | 446 (100%) | 604 (100%) | 604 (100%) |
| 75% at T-4, top-up to the evidence | 321 (100%) | 420 (100%) | 453 (100%) | 592 (100%) |
| Only-NL two-stage optimum capped at 90% at T-4 | 309 (100%) | 438 (100%) | 601 (100%) | 601 (100%) |
| 90% at T-4, top-up to the evidence, no new resources at T-1 | 313 (100%) | 450 (100%) | 635 (16%) | 635 (16%) |

Table: CISAF-compliant procurement policies, sloped design, mothball rate 30\%. Expected cost in EUR M a year, with the share of draws that meet the standard in brackets. T-1 buys from existing units left at T-4 and, except in the last row, from new short-lead resources at net CONE. In the coordinated case the two-stage optimum already lies inside the band (85\% to 87\%). Source: own model, results/v3\_cisaf\_policies.csv. \label{tab:cisaf}

\begin{figure}[htbp]
\centering
\includegraphics[width=\textwidth]{figures/fig_5_9_cisaf.png}
\caption[Expected cost of the CISAF-compliant policies]{Under the Commission's band most of the cost of buying all of MVZ high at T-4 is gone, and the open choice is what the T-1 top-up is sized to. Bars: T-4 and T-1 cost on our default bid rule. Diamonds: total on the Belgian-calibrated rule. EUR M a year, sloped design, mothball rate 30\%, new short-lead resources can bid at T-1. Every policy meets the standard in all draws. Source: own model, results/v3\_cisaf\_policies.csv.}
\label{fig:cisaf}
\end{figure}

Figure \ref{fig:cisaf} shows the main policies. **The band removes most of the over-forecast cost.** Ninety percent of the MVZ high volume, 13.32 GW, lies below the median need of the draws, 13.94 GW, which is 94% of MVZ high. Both are target volumes for delivery year 2029-30. On the sloped demand curve the auction clears slightly more than the target while the price is below net CONE, so the cleared volumes are 14.2 and 15.0 GW. In the coordinated case the compliant baseline therefore buys at T-4 little that the evidence does not support, and it costs EUR 175 M less than buying all of MVZ high at T-4 on our default bid rule (EUR 41 M less on the Belgian-calibrated rule). That gain rests on competitive T-1 bids from existing units, which Section \ref{market-power-at-t-1} tests.

**Sizing the top-up to the evidence.** At equal reliability, sizing the T-1 top-up to the evidence instead of MVZ high saves EUR 34 M a year on our default bid rule and EUR 31 M on the Belgian-calibrated rule, at 90% at T-4. Over the band the saving is EUR 30 to 37 M at both ends. Choosing the T-4 share within the band as well saves EUR 37 M (default, best share 86.5%) to EUR 61 M (Belgian, best share 75%).

**Why the baseline uses 90%.** Table \ref{tab:cisafshare} gives the sizing saving at each share. The baseline uses 90% because it is the compliant share closest to a single T-4 purchase of MVZ high, the practice the band replaces. It is not the share at which sizing the top-up matters most. On our default bid rule the saving peaks at 87.5% (EUR 37 M), and it is EUR 30 to 37 M across the band at both ends. In the only-NL case it is EUR 52 to 53 M at every share.

| Sizing saving, EUR M a year | 75% at T-4 | 87.5% at T-4 | 90% at T-4 |
|---------------------------------------------------|----------------|----------------|----------------|
| Coordinated, default bid rule | 30 | 37 | 34 |
| Coordinated, Belgian-calibrated bid rule | 30 | 31 | 31 |
| Only NL, both bid rules | 53 | 53 | 52 |

Table: Saving from sizing the T-1 top-up to the evidence instead of MVZ high, at equal reliability, by T-4 share. Sloped design, new short-lead resources can bid at T-1. Source: own model, results/v3\_cisaf\_sizing.csv. \label{tab:cisafshare}

Per household under the ACM windows (R3) the sizing saving is 0.9 EUR at both ends, or 1.0 to 1.7 EUR with the best share. The bid rule moves these amounts much less than it moves the over-forecast cost of buying all of MVZ high at T-4, because the top-up is bought from the same leftover units at both ends. In the only-NL case sizing the top-up to the evidence saves EUR 52 M at both ends. There the T-1 auction must admit new short-lead resources. Without them a 90% main auction leaves too little existing capacity for T-1, and the standard is met in at most 16% of draws.

### The policies against the reference

Against the reference of buying all of MVZ high at T-4, which is not CISAF-compliant, buying for the evidence at T-4 and topping up at T-1 saves EUR 212 M a year in the coordinated case on our default bid rule and EUR 84 M on the Belgian-calibrated rule, at equal reliability. Almost all of it is the over-forecast cost, EUR 189 M and EUR 52 M. Running two auctions instead of one is worth EUR 25 to 32 M (default to Belgian-calibrated bid rule), and not knowing the draw costs EUR 2 M or less while T-1 can top up. In the only-NL case the saving at equal reliability is EUR 32 M. There not knowing the draw costs EUR 342 M, but EUR 329 M of that is the price step at the end of the fleet, the knife-edge of Appendix \ref{the-only-nl-knife-edge}, not a general value of information. The v2 figure of EUR 495 M came from a policy that meets the standard in only 71% of draws. Appendix \ref{procurement-policies-against-the-reference} gives the policies, the three-part split of the saving and the only-NL knife-edge.

## Policy options for data-centre load (RQ2)

*Tier: Exploratory.* Two kinds of rule are discussed for new data centres: rules on firmness, which ask them to cover their own scarcity load, and charges on queue holders. We test both on the design for later delivery years, against the compliant baseline, at both ends of the bid rule. A new data centre could hardly bring firm capacity within the one year of a Y-1 auction, so these options matter from the first Y-4 auction on. Every result is in EUR M a year, sloped design, and states its basis. *Consumer cost* is the auction cost recovered through tariffs. *System resource cost* adds the cost that data centres bear themselves.

### Two products for flexible load

Two products are easily confused, and they must be kept apart.

| | (a) Time-duration-linked transport right | (b) Adequacy-only interruptible contract |
|-----------------------------------|-----------------------------------|------------------------------|
| Status | Exists. Netcode art. 7.1c, in force 1 April 2025 (ACM, 2024) | Proposal. It does not exist in the Netherlands today |
| What it is for | Congestion. Transport is curtailed when the day-ahead forecast shows no spare grid capacity | Adequacy. Load is curtailed only in scarcity events |
| Curtailed hours | Up to 15% of hours, about 1,310 a year | About 4.1 to 4.4 a year |
| Does the identity apply? | No. Curtailment follows grid capacity, not scarcity | Yes. The load leaves the adequacy need |
| Break-even value of lost computing against an onsite gas unit | 46 EUR/MWh at 1,310 h | 13,800 to 14,700 EUR/MWh |

Table: The existing non-firm transport right and the proposed adequacy-only contract. The break-even divides net CONE (60.2 kEUR/MW a year) by the hours curtailed. The adequacy-only hours are the LOLE of a system that holds that MW less firm capacity. Source: ACM (2024), own model, results/v3\_c2\_firmness.csv. \label{tab:twoproducts}

The time-duration-linked transport right guarantees transport in at least 85% of hours, on TenneT's national grid, notified a day ahead on the basis of residual grid capacity (ACM, 2024, art. 7.1c; up to 1,314 curtailed hours a year). A data centre that took it as its adequacy product would accept up to about 1,310 curtailed hours a year to avoid paying net CONE, which pays only if an hour of its computing is worth less than 46 EUR/MWh. An adequacy-only contract curtails only in the few hours when the system is short. No such contract exists in the Netherlands today; Ireland's CRU/2025236 (pp. 60–61, 82) provides a European precedent for curtailment rules on large energy users.

**Four hours is a long-run average, not a yearly cap.** The 4-hour Dutch reliability standard is an average across weather and outage years. Most simulated years have no shortages at all, while a cold, still year can have dozens of shortage hours. Table \ref{tab:shortagespread} shows the distribution across 360 simulated years in TenneT's MVZ 2026 dataset (\path{src/shortage_hours_spread.py}, \path{results/shortage_hours_spread.csv}). We show TenneT's 2030 low-demand and high-demand runs, which the October correction did not affect (before capacity is added), alongside the June 2026 2028 high-demand CSV, which is flagged as pre-corrigendum because TenneT's correction of 9 October 2026 (DEN-26-041 v1.1, PDF pp. 2-4; TenneT, 2026c) lowered 2028 high-demand LOLE from 4.5 to 2.8 hours without reissuing the per-year CSV, while leaving 2030 unchanged.

| MVZ 2026 run (360 simulated years) | Mean (h) | Zero-shortage years | Years > 30 h | Max (h) | Share of shortage hours covered by a yearly cap of 4 / 10 / 20 / 30 / 40 h |
|------------------------------------|----------|---------------------|--------------|---------|---------------------------------------------------------------------------|
| 2030 low demand (valid, unchanged) | 7.25 | 61% | 21 of 360 (1 in 17) | 118 | 20% / 37% / 53% / 63% / 70% |
| 2030 high demand (valid, unchanged) | 10.79 | 52% | 35 of 360 (1 in 10) | 154 | 16% / 34% / 52% / 63% / 70% |
| 2028 high demand (June 2026, pre-corrigendum; corrected to 2.8 h in Oct 2026) | 4.51 | 59% | 20 of 360 (1 in 18) | 58 | 30% / 55% / 75% / 89% / 97% |

Table: Distribution of simulated yearly shortage hours across 360 weather and outage years in TenneT MVZ 2026, and the share of total shortage hours covered by a yearly curtailment limit. The 2030 runs are unaffected by TenneT's 9 October 2026 corrigendum (TenneT, 2026c, PDF pp. 2-4) and are before capacity is added; a system at the 4-hour standard would have fewer hours. Source: TenneT (2026b, 2026c), `src/shortage_hours_spread.py`, `results/shortage_hours_spread.csv`. \label{tab:shortagespread}

Only a contract without a yearly limit equals 1 MW of firm capacity; a capped contract would be derated in proportion to the shortage hours it covers, as with duration-limited demand response in capacity markets. At 10.8 hours, TenneT's 2030 high-demand run before capacity is added, the break-even value of lost computing falls from about EUR 14,300/MWh to about EUR 5,600/MWh.

### Bringing your own firmness

Ireland's regulator requires new sites of 10 MVA or more to provide dispatchable onsite or nearby capacity that matches their import capacity, on a derated basis. The asset must take part in the energy and capacity markets (Commission for Regulation of Utilities, 2025, p. 52). A Dutch motion asking that new data centres add no load at peak hours was submitted at the notaoverleg of 26 October 2026 and held (aangehouden). It has not been voted on (Tweede Kamer, 2026, case 2026Z22981). It is not adopted policy.

We test three variants (\path{src/c2_firmness.py}). In V1 every new site covers its own load with firm capacity at net CONE (EUR 11.6 M a year on average). In V2 every new site takes the adequacy-only contract of Table \ref{tab:twoproducts}. The 15,000 EUR/MWh used as the default in `src/c2_firmness.py` is our working value, not a sourced one. Published values span nearly two orders of magnitude: Tselentis et al. (2026, PDF pp. 5-6, Tables II-III) use USD 8 M per MW-year (about USD 913/MWh, sensitivity USD 114 to 1,712/MWh) for annual delayed energization and USD 183/MWh for four-hour deferred computing; Mishra, Omidi, and Almassalkhi (2026, PDF pp. 1, 4) report USD 4,300 to 7,100/MWh for H100 GPU rental on chip power alone (lower once server overhead and cooling are counted, with job tiers of USD 1,500, 3,000 and 6,000/MWh); and Ecorys and SEO (2022, PDF pp. 41-42, 66) estimate EUR 68,887/MWh for Dutch electricity users on average and EUR 84,942/MWh for the Dutch commercial and service sector (which pools SBI J information and communication). Banks, hospitals and payment systems could face higher costs, and Dutch sector interviews by Magnus Energy (2026, PDF pp. 25-26, Section 3.3.3) report minimal current willingness to shift workloads (0% shifting today, and realistic flexibility of at most a few percent of total consumption due to strict service-level agreements and compliance rules). The break-even of about EUR 14,000/MWh does not use the 15,000 working value. Across the sweep in `results/v3_c2_firmness.csv` (0.193 GW mean new-site load, 4.21 hours), yearly V2 cost to data centres runs from EUR 0.8 M at 1,000 EUR/MWh and EUR 1.6 M at 2,000 EUR/MWh, through EUR 4.1 M at 5,000 and EUR 12.2 M at our 15,000 working value, to EUR 56.2 M at Dutch VoLL (68,887 EUR/MWh), against EUR 11.6 M for an own turbine (V1). In V3, 0.5 GW of existing backup generators count, after derating. Under the Besluit activiteiten leefomgeving, article 4.54, gas turbines and gas and diesel engines are exempt from the emission limits only if they are intended for emergencies under their environmental permit and run less than 500 hours a year (Bal, 2026). A genset that runs for adequacy would therefore need emergency status under its permit, or would have to meet the limits. That it may then run only when the public grid is unavailable is as reported by TNO (2026).

| EUR M a year | Coordinated, consumer cost | Coordinated, system resource cost | Only NL, consumer cost | Only NL, system resource cost |
|-----------------------------------|---------------|--------------------|-------------|-----------------|
| V1 own firm capacity, against the compliant baseline | $-40$ to $-47$ | $-28$ to $-35$ | $-49$ | $-38$ |
| V1, against the top-up sized to the evidence | $-13$ to $-23$ | $-2$ to $-12$ | $-5$ | $+7$ |
| V2 adequacy-only contract, against the compliant baseline | $-40$ to $-47$ | $-38$ to $-45$ (at 2k); $+16$ to $+9$ (at VoLL) | $-49$ | $-48$ (at 2k); $+7$ (at VoLL) |
| V2, against the top-up sized to the evidence | $-13$ to $-23$ | $-12$ to $-22$ (at 2k); $+43$ to $+33$ (at VoLL) | $-5$ | $-3$ (at 2k); $+52$ (at VoLL) |
| V3 existing backup, 0.5 GW, against the compliant baseline | $-15$ to $-26$ | $-15$ to $-26$ | $-27$ | $-27$ |
| V3, against the top-up sized to the evidence | $-15$ to $-26$ | $-15$ to $-26$ | $-21$ | $-21$ |

Table: Change in cost when every new data centre covers its own load (V1, V2) or existing backup counts (V3). A negative number is a fall in cost. Ranges run from our default to the Belgian-calibrated bid rule. Only-NL values are equal at both ends. Data centres bear EUR 12 M in V1 (exact: EUR 11.6 M) and EUR 0.8 to 56.2 M in V2 across 1,000 to 68,887 EUR/MWh (EUR 1.6 M at 2,000, EUR 12.2 M at the 15,000 working value, and EUR 56.2 M at Dutch VoLL of 68,887 EUR/MWh). At the 15,000 working value, V2 system resource cost is $-28$ to $-35$ (coord. vs baseline), $-1$ to $-11$ (coord. vs evidence), $-37$ (only NL vs baseline), and $+8$ (only NL vs evidence). Source: own model, results/v3\_c2\_firmness.csv. \label{tab:c2}

\begin{figure}[htbp]
\centering
\includegraphics[width=0.9\textwidth]{figures/fig_cp3_c2_firmness.png}
\caption[Who saves and who pays when data centres cover their own load]{Against the compliant baseline, consumers save more than the system does, because part of the saving is paid by data centres. Coordinated case, sloped design, EUR M a year, both bid-rule ends. Source: own model.}
\label{fig:c2}
\end{figure}

**Own firm capacity saves little system cost while the coordinated need is zero.** Against the compliant baseline consumer cost falls by EUR 40 to 47 M, mostly because the auction no longer buys for forecast new-site load. Sizing the top-up to the evidence achieves that anyway. Against a top-up already sized to the evidence, own firm capacity saves only EUR 2 to 12 M of system cost, because the coordinated need is zero on our model up to the CBS trigger. Data centres spend EUR 12 M on it. In the only-NL case V1 and V2 raise system cost by EUR 7 to 8 M. The Irish rule suits a system that is short of capacity on its own.

**If the need returns.** The result changes if the ICT share and the back-test correction bring the coordinated need back. We rerun C2 with every draw scaled by the mean back-test error and a quarter of MVZ's 'Datacenters & ICT' growth treated as ICT, which cuts the new-site load of MVZ high from 1.04 to 0.73 GW (\path{results/v3_c2_firmness_corrected.csv}). The coordinated need then returns in 82% of draws, with a mean of 0.20 GW. Against the top-up sized to our visible-routes floor, own firm capacity (V1) cuts consumer cost by EUR 7 to 17 M and changes system cost by EUR +8 to -1 M. The adequacy-only contract (V2) changes it by EUR +9 to 0 M. So own firm capacity roughly breaks even for the system. In the only-NL case V1 cuts consumer cost by EUR 11 M and raises system cost by EUR 5 M. Counting 0.5 GW of existing backup lowers cost by EUR 18 to 26 M. We report this case against the evidence-sized top-up only. Against the baseline sized to MVZ high, netting the new-site load moves the target below the need in some draws, so the two policies would not meet the standard equally.

**Transfers are not savings.** Against the reference of buying all of MVZ high at T-4, a rule that every new site covers its own load lowers consumer cost by EUR 199 M on our default bid rule and EUR 60 M on the Belgian-calibrated rule. Of that, EUR 12 M is a transfer from consumers to data centres, who now pay for the MW. The system cost falls by EUR 188 to 48 M, because the auction no longer buys for 1,040 MW of forecast new-site load that the draws do not show. That fall is the over-forecast cost being removed, and the compliant baseline already removes most of it. If the onsite asset were paid through the capacity market, as in Ireland, consumers would keep paying for that MW and their saving would shrink towards the transfer.

**Existing backup is the cheapest MW, within its permit.** Counting 0.5 GW of derated backup generators lowers consumer and system cost by EUR 15 to 26 M, at no new cost, but only within the 500 hours and the emergency status of article 4.54.

### A charge on queue holders

Spain charges holders of demand access permits of 1 kV or more a monthly amount from the permit until they sign an access contract. The rate is the P1 power toll times a factor that starts at 0.4 to 1.5 and rises every six months. It is an advance on tolls, offset later (Royal Decree-law 7/2026, art. 11). Before it applied, 16 facilities gave up 1,040 MW of transmission access (Red Eléctrica, 2026). In Ohio, 5,642 MW signed under AEP's take-or-pay data-centre tariff, against 13,023 MW of load studies, so 57% left (AEP Ohio, 2026). We let a share of the queued new-site MW behind MVZ high leave, and assume those projects would not have built, so the draws do not change (\path{src/c3_c4_v3.py}).

\begin{figure}[htbp]
\centering
\includegraphics[width=0.85\textwidth]{figures/fig_cp3_c3_reservation.png}
\caption[Over-forecast cost when queue holders leave]{A queue charge cleans the queue but barely moves the over-forecast cost, at either end of the bid rule. Reference of buying all of MVZ high at T-4, coordinated case, sloped design, EUR M a year. Source: own model.}
\label{fig:c3}
\end{figure}

**A queue charge cleans the queue but barely moves the over-forecast cost.** At an Ohio-level exit the over-forecast cost of the reference falls by only EUR 21 M at both ends of the bid rule, from 189 to 169 on our default bid rule and from 52 to 31 on the Belgian-calibrated rule. The auction is sized on MVZ, not on the queue. A 590 MW drop in the forecast does not cross the closing-gas step that sets most of the cost. A charge that recovered the whole over-forecast cost would have to be 90 to 25 kEUR per MW a year on the 2,100 MW contracted but not in service in Noord-Holland, at the default end more than net CONE. In the other direction, if contracted MW counted at 85% instead of 60% of requests, as happened in AEP's forecast to PJM (Ohio Manufacturers' Association, 2026), the over-forecast cost would rise to 205 and 67. Under the compliant baseline the over-forecast cost is already down to the EUR 34 to 31 M of the sizing choice, so the lever is the target the T-1 top-up is sized to, not the queue.

## Who pays (RQ3)

*Tier: Range.* The shares depend on the scarcity definition and, for small users, on ACM's 8 October 2026 draft tariff weights (`0 / 0.31 / 0.48 / 0.65 / 1.00`, final adoption pending).

### Which hours are scarce

The definition of scarcity changes which hours count. Under the top 100 hours of Dutch residual load (R1 NL), 48% of the hours fall between 17:00 and 22:00 and 29% between 07:00 and 10:00. Under the top 100 hours of the combined region, 57% fall in the evening and 19% in the morning. Only 44 of the 100 hours are the same. Under every definition, 99% of scarce hours fall between October and March. The combined region puts more weight on the winter evening, when household demand peaks, yet **19% to 29% of adequacy scarcity hours still fall in morning 07:00–10:00**, which does not align with ACM's July 2026 small-user order (ACM/UIT/683602) dropping morning W4 and retaining only evening W5 (17:00–22:00).

### Group shares

Under the planned rule, 90% on R2 combined and 10% per kWh, households (on the PBL KEV 2026 22.8 TWh base, p. 107) pay 27.0% of the cost. With the 90% on the literal top 100 combined hours (about 1% of hours) they pay 25.1%, and on the top 500 (about 6%) 23.2%. With all of it on R2 combined they pay 27.8%. Figure \ref{fig:shares} gives the shares of the four groups under each rule. Households pay 19.9% of the cost per kWh (R0). Every scarcity rule raises that share: to 24.3% to 25.7% under the Dutch single node and the top 100 hours, and to 27.8% under R2 combined. Under R3 with ACM's 8 October 2026 draft weights (`0 / 0.31 / 0.48 / 0.65 / 1.00`) the household share is 23.5%. Steep weights give 24.5%, and peak-only weights give 29.3%. Industry pays 29.3% under R2 combined and R3, against 34.3% per kWh. Data centres pay 6.7% under R2 combined and R3, against 7.9% per kWh, because flat load is a smaller share of demand in peak hours than in an average hour.

\begin{figure}[htbp]
\centering
\includegraphics[width=0.95\textwidth]{figures/fig_5_10_shares.png}
\caption[Cost shares of the four user groups under each allocation rule]{Every scarcity rule shifts cost towards households, from 20\% per kWh to between 24\% and 29\%. Share of total cost, median data-centre draw. R3 shares of industry and data centres equal R2 combined by construction. Source: own model, ERAA 2025, PBL KEV 2026, MFFBAS (2026), ACM (2026a).}
\label{fig:shares}
\end{figure}

R3 gives households a lower share than R2 combined, but highlights a **cost-causation and incidence trade-off**. First, while data centres drive adequacy growth past the 10.8–13.7 TWh trigger, flat baseload *lowers* their scarcity-weighted share from 7.9% (R0) to 6.7% (R2/R3), shifting cost onto households (+7.9 pp under R2, +7.1 pp under the planned rule). Second, under R3, cutting the aggregate household share to 23.5% shifts **+4.3 percentage points onto other small users** (SMEs and public buildings, 40.5% in `results/allocation_group_shares.csv`) because daytime windows retain positive weights. Meanwhile, R3 reduces smart-EV flexibility rewards sharply (EUR 2.3–4.6 down to EUR 0.2–0.5/yr under the design direction). With peak-only weights the household share rises to 29.3%. The window weights, now scheduled for a 1 January 2029 small-user TDT launch, are therefore a first-order distributional lever. Tripling the outage spread $\sigma$ in R2 moves the household share by only 0.2 points, to 27.6%.

### Archetypes

Figure \ref{fig:archetypes} gives what seven household archetypes pay on the pay-as-clear reference cost of EUR 522 M under R3. Under the design direction every amount scales with the cost, by a factor of 0.43 to 0.86 in the coordinated case. We add an eighth, an all-electric rental household with high use (7,150 kWh: base use plus a 4,500 kWh heat pump), no solar panels, no battery, no smart control and no capital to buy any of them. Under the design direction the scarcity rule changes its bill by 4.4 to 8.8 EUR a year: it pays 10.5 to 21.2 EUR on a charge per kWh, 12.0 to 24.2 EUR under R3 and 14.9 to 29.9 EUR under the planned rule (a +46.1% jump under R2 from EUR 24.51 to EUR 35.82/yr on the reference). Beyond this archetype, Berenschot (2026, pp. 27, 35–36) documents medically dependent households with zero shifting elasticity: the up to +EUR 290/yr impact applies to roughly 220 patients on 24-hour home ventilation (not dialysis), while 50,000 to 70,000 oxygen-concentrator users face EUR 114 to 256/yr, which is currently compensated by health insurers. On the reference cost, other households' flexibility adds at most 1.6 EUR to its bill. That maximum is under R2 combined, with two million smart chargers, one million batteries and one million flexible heat pumps, an adoption range that is a working assumption. Under R3 the same flexibility lowers its bill slightly, by up to 0.2 EUR, because it lowers the small users' combined share. The rule matters several times more to this household than its neighbours' devices. A heat pump or an unmanaged electric vehicle roughly doubles the bill of the base household of 2,650 kWh. Rooftop solar cuts the bill more under R3, which gives daytime hours a weight above zero, than under R2 combined or the planned rule, because the scarce hours are winter evenings without sun.

\begin{figure}[htbp]
\centering
\includegraphics[width=0.95\textwidth]{figures/fig_5_11_archetypes.png}
\caption[Euros per year for seven household archetypes]{A household with a heat pump or an unmanaged electric vehicle pays about twice what the base household pays, and the rule decides how much smart charging and flexibility save. EUR per household per year excluding VAT, coordinated case, sloped design, cost EUR 522 M. Source: own model.}
\label{fig:archetypes}
\end{figure}

### Levers

Table \ref{tab:hhlevers} gives the saving of each household lever under the design direction. Under the planned rule the home battery saves 3.1 to 6.3 EUR a year, smart EV charging 2.3 to 4.6 EUR and a flexible heat pump 0.9 to 1.9 EUR. With the 90% on the top 500 combined hours the battery saves 2.1 to 4.1 EUR and smart charging 1.0 to 2.0 EUR. Under R3 smart charging saves only 0.2 to 0.5 EUR and the flexible heat pump 0.2 to 0.4 EUR. Figure \ref{fig:levers} gives the savings on the pay-as-clear reference cost of 14.5 EUR per household under R3. The ranking depends on the rule. Under R3 the home battery saves 4.8 EUR a year, while smart EV charging saves 0.5 EUR and a flexible heat pump 0.4 EUR. Smart charging and the flexible heat pump move load between hours whose window weights differ less than their scarcity weights under R2 combined, so under R3 they gain little. Under R2 combined the battery saves 7.8 EUR, smart charging 5.9 EUR and the flexible heat pump 2.4 EUR. Under R1 NL, the top Dutch residual-load hours with no adequacy model, the battery also leads at every number of hours we tested (50 to 500). For the top 100 hours it saves 4.7 EUR against 3.8 EUR for smart charging. Only the single-node rule R2 NL puts smart charging first (2.7 EUR against 0.5 EUR), and Section \ref{the-single-node-model-and-what-its-failure-means} shows that this model is unreliable for timing.

\begin{figure}[htbp]
\centering
\includegraphics[width=0.85\textwidth]{figures/fig_5_12_levers.png}
\caption[Household lever savings under the ACM windows and the cost-reflective rule]{Under the ACM tariff windows (R3) only the home battery saves much more than half a euro, while under the cost-reflective rule smart charging saves 5.9 EUR. EUR per household per year excluding VAT, coordinated case. Source: own model.}
\label{fig:levers}
\end{figure}

The weather bootstrap tests whether the battery's lead is robust. Under R2 combined the battery saves more than smart charging in 99.98% of 10,000 resamples of the 36 weather years. It wins in 25 of the 36 years. With three times the outage spread, and under the top 100 combined hours, it wins in 100% of resamples. Under R1 NL with the top 100 hours it also wins in 100% of resamples. Only under the single-node rule does it win in none, and that rule rests on the model that Section \ref{the-single-node-model-and-what-its-failure-means} sets aside. The battery therefore leads under every rule we can defend, the planned rule included. The rule decides how much smart charging is worth: on the reference 0.5 EUR under R3 against 5.9 EUR under R2 combined, and under the design direction 0.2 to 0.5 EUR under R3 against 2.3 to 4.6 EUR under the planned rule.

## Euros per household (combined question)

*Tier: Range, on an Exploratory cost.* For 2029-30 the average household pays 7.1 to 14.4 EUR a year under pay-as-bid and the planned rule, or 8.6 to 17.4 EUR with 21% VAT, and 16.4 EUR under pay-as-cleared. In the only-NL 1-year Y-1 auction it pays 8.9 to 16.1 EUR under pay-as-bid and 47.2 EUR under pay-as-cleared (excluding 14.4 EUR of unserved shortfall value, or 34.6 EUR under a multi-year backstop). Under R3 (ACM 8 October draft weights) the coordinated bill would be 6.2 to 12.5 EUR. On the compliant baseline for later delivery years the household pays 9.6 to 13.4 EUR under R3. Against the pay-as-clear reference of buying all of MVZ high at T-4, it would pay 14.5 EUR under R3 and 17.1 EUR under R2 combined in the coordinated case, and 30.1 EUR and 35.6 EUR in the only-NL case. The archetypes, the waterfall below and the tornado of Chapter 7 use that reference or the 2029-30 design direction explicitly as stated.

### The over-forecast part

Under the design direction the over-forecast part is the cost of sizing the Y-1 volume to MVZ high rather than the evidence: 0.8 to 4.1 EUR under the planned rule, and 0.0 EUR on auction outlay in the only-NL 1-year Y-1 case (both volumes hit the global cap, and the size of the shortfall depends on demand, not on the target; under a multi-year backstop it is 1.7 EUR). On the compliant baseline for later delivery years it is 0.9 to 0.9 EUR under R3. Against the T-4 reference, of the 14.5 EUR, 5.3 EUR comes from over-forecast demand on our default bid rule: the data-centre demand that MVZ high expects but the draws do not. Figure \ref{fig:waterfall} shows the split. Each draw's own need costs 9.2 EUR per household. Of the over-forecast part, the extra MW at the old price add 0.5 EUR ($a$), the price step on those MW 0.2 EUR ($b$) and the price step on MW that would have been bought anyway 4.5 EUR ($c$). With Belgian-calibrated bids the total stays at 14.5 EUR, but the over-forecast part falls to 1.4 EUR, because each draw's own need costs more. Under R2 combined the over-forecast part is 6.2 to 1.7 EUR. In the only-NL T-4 reference it is 6.6 EUR under R3 and 7.8 EUR under R2 combined, at both ends.

\begin{figure}[htbp]
\centering
\includegraphics[width=0.8\textwidth]{figures/fig_5_13_waterfall.png}
\caption[Decomposition of the household bill into own need and over-forecast demand]{About a third of the household bill pays for data-centre demand that the draws do not show, and almost all of that third is the price step paid on MW that would have been bought anyway, not the extra MW. EUR per household per year excluding VAT, coordinated case, sloped design, R3 ACM draft weights. Source: own model.}
\label{fig:waterfall}
\end{figure}

### What each lever removes

Table \ref{tab:hhlevers} sets the system levers beside the household levers under the design direction, coordinated case.

| Lever | Saving under the planned rule (EUR) | Saving under R3, ACM windows (EUR) |
|----------------------------------|----------------------------------|---------------------------------|
| Size the Y-1 volume to the evidence | 0.8 to 4.1 | 0.7 to 3.5 |
| IPC of 25 instead of 30 | 0.0 to 2.3 | 0.0 to 2.0 |
| Home battery with solar | 3.1 to 6.3 | 2.1 to 4.2 |
| Smart EV charging | 2.3 to 4.6 | 0.2 to 0.5 |
| Flexible heat pump | 0.9 to 1.9 | 0.2 to 0.4 |

Table: Savings per household per year under the design direction for 2029-30, coordinated case, EUR excluding VAT. System levers act on every household. Household levers are the saving for a household that has the device. They scale with the cost, so they run from the low end (cost-based bids, default rule, EUR 224 M) to the high end (shaded bids, Belgian-calibrated rule, EUR 450 M). The levers of the design for later delivery years are in Sections \ref{the-commissions-band-for-the-main-auction} and \ref{the-cap-and-the-closing-units}. Source: own model, results/dd\_costs.csv and results/dd\_household.csv. \label{tab:hhlevers}

Under the design direction the two system levers are the demand the Y-1 volume is sized to and the level of the IPC. Both matter most when bids are shaded on our default rule, where closing gas that is exempt from the IPC sets the price that others bid towards. With cost-based bids neither saves much. On the compliant baseline for later delivery years, sizing the T-1 top-up to the evidence saves 0.9 to 0.9 EUR under R3, or 1.0 to 1.7 EUR when the T-4 share is chosen within the band as well. A cap with the cost-based exception saves nothing there under pay-as-clear, because the exempt closing units still set the price. Against the reference of buying all of MVZ high at T-4, buying for the evidence would save 5.9 to 2.3 EUR under R3, but that reference is not a compliant design.

Under the planned rule the home battery saves its owner about as much as sizing the Y-1 volume to the evidence saves each household (3.1 to 6.3 EUR against 0.8 to 4.1 EUR). The system lever acts on every household, the household levers only on households with the device.

**A usable signal for household flexibility.** Under the planned rule a home battery earns 3.1 to 6.3 EUR a year and smart EV charging 2.3 to 4.6 EUR, so the capacity charge rewards both. That depends on small users paying on the scarcest hours. If their share follows the ACM windows (R3), smart charging earns 0.2 to 0.5 EUR and the battery 2.1 to 4.2 EUR. The design direction links small connections to time-of-use tariffs, and the grid operators' proposal is still to come, so which of the two applies is open.

# Validation

## Internal checks

The code carries an automated test suite (over 600 tests). Five of them check results that this report relies on.

1. **CBS 2025.** Every draw reproduces the CBS 2025 value of 5.664 TWh (\path{test_2025_reproduces_cbs}).
2. **The identity.** In the single-node model, adding 1,000 MW of flat data-centre load raises the perfectly firm capacity needed for the standard by 1,000 MW, within the 25 MW tolerance of the search (\path{test_flat_load_and_firm_capacity_cancel}). In the three-zone toy model, cases A and B agree to within $10^{-13}$ under both NTC and flow-based coupling (\path{test_identity_flow_based_and_ntc}). These are numerical checks of Equation \ref{eq:identity}. The proof is in Section 4.4.
3. **The cost split.** The three parts $a$, $b$ and $c$ sum to the over-forecast cost with no residual, in every draw and every design (\path{test_cost_split_is_exact}).
4. **The newsvendor rule.** With a constant price, the search over volumes reproduces the closed form of Equation \ref{eq:fractile}: 14.028 GW against 14.029 GW in the coordinated case, and 17.269 GW against 17.270 GW in the only-NL case (\path{test_newsvendor_closed_form_matches_simulation}).
5. **Shares.** Every allocation rule gives shares that sum to one (\path{test_shares_sum_to_one}).

The demand model has one more check. Its structure for queue attrition was tested out of sample on the AEP Ohio case, where 57% of requested data-centre MW left once a take-or-pay tariff applied (AEP Ohio, 2025). The case was not used to fit the parameters.

## The single-node model and what its failure means

Section 4.5 showed that our single-node model fits MVZ 2030 high at 11.1 hours against TenneT's 10.8, within 0.27 standard errors, but fails MVZ low by 7.1 standard errors and fails 2028 altogether. Its response to added capacity is about seven times steeper than MVZ's. Three consequences follow for this study.

First, no volume result uses it. The Dutch need comes from TenneT's runs through the identity, which holds in TenneT's coupled model as much as in ours. So the failure does not touch the Robust tier.

Second, one allocation rule uses its timing. R2 on the NL single node, and the lever ranking under it, rest on the hours in which our model is short. Those hours are plausible, with 99% of them in the winter half-year. But a model that cannot reproduce MVZ's sensitivity may not reproduce its timing either. That is one reason we prefer R2 combined. In MVZ 2026, Dutch shortages coincide with German ones 98% of the time (TenneT, 2026a), and the combined region captures that.

Third, the failure is a finding in its own right. A study that sizes Dutch capacity with a single node and a fixed import level, and calibrates it to one LOLE value, would find a need near 0.5 GW where MVZ finds 3.7 GW in the only-NL case. Any such estimate should be read with that bias in mind.

## External benchmarks

Three external checks support the cost results, although none of them validates the Exploratory tier.

- **Belgian prices.** Our coordinated average price at MVZ high, about 35 kEUR/MW a year, is above the Belgian Y-4 average for 2029-30 (27.3) and the Y-1 average for 2026-27 (14.0) (Elia, 2025a). In our model the difference comes from the closing-gas block, which the Dutch volume must reach.
- **The cabinet range.** The coordinated cost of EUR 333 to 522 M sits inside the cabinet's range of EUR 300 to 600 M (Ministerie van Klimaat en Groene Groei, 2026a). The only-NL cost of EUR 1,086 M sits above it. Either the cabinet assumes a coordinated Europe, or it assumes a lower price.
- **The timing of scarcity.** Under every rule, 99% of scarce hours fall between October and March. That is where a winter-peaking system with a large share of solar power should be short.

The bids of Dutch units are not public, and nor are their energy-market rents. We therefore test the supply curve in three indirect ways below.

## Back-test of the bid rule against Belgium

*Tier: Conditional.* Our supply curve prices an existing unit at its fixed cost from Elia's intermediate-price-cap list, times one minus the share $r$ that it earns in the energy market, divided by its derating. Belgium publishes what its existing units actually bid. In the Y-4 auction for 2029-30, the selected bids subject to the intermediate price cap averaged 25.4 kEUR/MW a year, and the other selected bids 32.3 (Elia, 2025a). We apply our rule to the Belgian selected mix, using the 88% of selected MW whose technology is on Elia's list: CCGT, OCGT, demand response and large batteries (\path{src/backtest_belgium.py}).

At our default $r$ of 0.5, the rule gives an average bid of 17.7 kEUR/MW a year with Elia's middle cost values, against 25.4 in Belgium. The rule matches Belgium at $r$ between 0.21 and 0.37, depending on whether Elia's low, middle or high cost values apply. So Belgian existing units bid as if they earn a smaller share of their fixed cost in the energy market than we assume. Belgium's Y-1 auction for 2026-27, at 14.0 kEUR/MW a year, fits our default better. A Y-4 bid four years ahead carries more risk than a Y-1 bid, so the two are not in conflict.

Two features of the Belgian auction bear on this test. First, Belgium pays as bid: each selected unit receives its own bid (Elia, 2025a). A bidder that expects to be selected has a reason to bid towards the price it expects the last selected unit to get, not its own cost. So the Belgian bids are an upper bound on cost-based bids, and the implied $r$ of 0.21 to 0.37 is a lower bound on a cost-based $r$. Second, the intermediate price cap limits that mark-up. Selected bids subject to the cap averaged 25.4 kEUR/MW a year, against 32.3 for selected bids with a derogation from it and 42.9 for all submitted bids with a derogation. That gap suggests the cap was binding on part of the volume. The cap is calibrated on the missing money of the existing technology with the highest missing money on Elia's shortlist (Elia, 2024, section 3.3), so it should not lie below cost. We could not check its level for this auction. It is set in the ministerial decree of 28 March 2025 that Elia's report names, and Elia's website did not let us open its calibration report. The Belgian-calibrated rule is therefore bounded above by the cap and below by cost. We use it as the high-bid end of our range.

This matters for the over-forecast cost, and not in the direction a critic of the model might expect. A lower $r$ raises every existing bid towards the closing-gas bid, and so shrinks the step that the MVZ high volume crosses. At the implied $r$ of 0.28 the coordinated over-forecast cost under the sloped design falls from EUR 189 M to EUR 52 M, and the price share from 90% to 45%. We therefore report every cost headline at both ends of this range (Section \ref{the-over-forecast-cost-at-both-ends-of-the-bid-rule}). The highest Belgian bid, 74.3 kEUR/MW a year, sits between our net CONE of 60.2 and our global cap of 90.3. New build was 3.8% of the selected MW and 10.3% of the offered MW.

What the test cannot do is size the Belgian volume. The Belgian demand curve is set by ministerial decree and then corrected for opt-outs, which removed 3,000 MW from the 2029-30 Y-4 curve. We have no public way to rebuild that step.

**Cross-check across all ten published Belgian pay-as-bid auctions.** Table \ref{tab:belgiancheck} puts all ten published Belgian CRM auction averages beside our DY 2029-30 coordinated pay-as-bid range (`src/belgian_price_check.py`, `results/belgian_price_check.csv`). Applied to our coordinated Dutch volume of 14.797 GW, our model's average price runs from 15.1 kEUR/MW/yr (default, cost-based; EUR 224 M) and 21.4 (Belgian-calibrated, cost-based; EUR 317 M) to 30.1 and 30.4 kEUR/MW/yr under full shading (EUR 446 to 450 M). Across the nine Belgian auctions with selected capacity, average selected bids under the intermediate price cap ranged from 14.01 kEUR/MW/yr (Y-1 2026-27) to 25.83 kEUR/MW/yr (Y-4 2028-29). Applied to 14.797 GW, those Belgian prices correspond to EUR 207 to 382 M/yr, overlapping our EUR 224 to 450 M/yr range, with both Belgian Y-1 results (14.01 and 15.70) sitting at our cost-based low end. Guidehouse and Frontier Economics (2026, PDF p. 167, citing Elia 2025) report the Belgian IPC range as about EUR 21 to 26/kW/yr, so tight Belgian Y-4 auctions (25.39 to 25.83) hugged the top of the IPC band while ample Y-1 auctions cleared well below it.

| Belgian CRM auction | Avg selected bid (kEUR/MW/yr) | Scope of bids | Implied NL coord. cost at 14.797 GW (EUR M/yr) | Source (PDF page) |
|---------------|-----------------|-------------------------------|-----------------|-----------------|
| Y-1 2025-26 | 15.70 | Existing units under IPC | 232 | Elia (2025b, p. 3, Slide 11) |
| Y-1 2026-27 | 14.01 | Selected under IPC (submitted 15.43) | 207 | Elia (2025a, pp. 6-7) |
| Y-1 2027-28 | none (0 MW) | Submitted under IPC avg 10.11 | -- | Elia (2026, pp. 6-7) |
| Y-2 2027-28 | 25.12 | All selected (IPC split not published) | 372 | Elia (2025a, p. 6) |
| Y-2 2028-29 | 21.64 | Selected under IPC (submitted 25.72) | 320 | Elia (2026, pp. 6-7) |
| Y-4 2025-26 | 19.89* | Existing units under IPC (*pre-re-run) | 294 | Elia (2025b, p. 3, Slide 11) |
| Y-4 2027-28 | 25.83 | Existing units under IPC | 382 | Elia (2025b, p. 3, Slide 11) |
| Y-4 2028-29 | 25.83 | Existing units under IPC | 382 | Elia (2025b, p. 3, Slide 11) |
| Y-4 2029-30 | 25.39 | Selected under IPC (non-IPC 32.33) | 376 | Elia (2025a, pp. 6-7) |
| Y-4 2030-31 | 18.91 | Selected under IPC (non-IPC 16.26) | 280 | Elia (2026, pp. 6-7) |

Table: Published Belgian CRM pay-as-bid auction averages compared with our DY 2029-30 coordinated volume (14.797 GW). Footnote * on Y-4 2025-26 (19.893 kEUR/MW/yr): Elia notes "Prices have not been updated after the re-run." For Y-2 2027-28, Elia masked the IPC / non-IPC split for confidentiality. Source: Elia (2025a, 2025b, 2026), `src/belgian_price_check.py`, `results/belgian_price_check.csv`. \label{tab:belgiancheck}

Four caveats limit this comparison. First, Belgium buys most of its volume at Y-4 and Y-2, leaving Y-1 as a residual top-up, whereas the Netherlands plans 100% Y-1 for the first three delivery years, so Dutch Y-1 bids could be higher. Second, plant mix, derating factors, and the IPC level differ (Belgium's IPC of about EUR 21 to 26/kW/yr sits below our working 30 kEUR/MW/yr). Third, the cabinet's EUR 300 to 600 M/yr estimate (Ministerie van Klimaat en Groene Groei, 2026a, PDF p. 9) itself scales Belgian costs (EUR 183 M and EUR 125 M/yr) by roughly three times, so it is not an independent second check. Fourth, Belgian non-IPC bids averaged 32.3 kEUR/MW in Y-4 2029-30 and 16.3 in Y-4 2030-31, which neither proves nor disproves our 34.8 kEUR/MW closing-gas bid.

Other European capacity markets (Great Britain, Ireland's SEM, Poland, and Italy) are pay-as-cleared rather than pay-as-bid, so their published clearing prices reflect the marginal unit or locational scarcity rather than existing-plant pay-as-bid offers. Great Britain, for example, runs a descending-clock pay-as-cleared auction with a GBP 25/kW/yr price-taker threshold for existing assets and a GBP 75/kW/yr global cap (Guidehouse and Frontier Economics, 2026, PDF p. 166). Because pay-as-cleared prices jump to the marginal new-build or scarcity price when margins tighten and drop toward zero when supply is ample, Belgium remains the only directly comparable European pay-as-bid benchmark for Dutch existing-unit bids.

## Back-test of the demand model

*Tier: Conditional.* We ran the fleet-growth part of the demand model from earlier CBS years and compared it with the CBS series from 2017 to 2025 (CBS, 2026a). Two years ahead, the errors are $-6.5\%$, $-6.0\%$, $+3.9\%$, $-8.0\%$ and $-3.7\%$. Over longer horizons the model falls short by 11% to 42%, because the back-test leaves out new sites, which the full model adds from the queue (\path{src/backtest_demand.py}).

The horizon that matters is four to five years, from 2025 to delivery year 2029-30 and to 2030. Nine back-test pairs have that horizon across all five base years from 2017 to 2021 (Table \ref{tab:backtest}). They span CBS growth of 11.0% to 22.6% a year. None covers the years after 2025, which is the period the forecast is for. At this horizon the model falls short by 11.3% to 46.0%, and by 25.3% on average.

| Base year | End year | Horizon (years) | CBS growth a year | Model error at P50 |
|-----------------|-----------------|--------------------|----------------------|------------------------|
| 2017 | 2021 | 4 | 22.6% | $-37.7\%$ |
| 2017 | 2022 | 5 | 21.1% | $-46.0\%$ |
| 2018 | 2022 | 4 | 16.1% | $-25.7\%$ |
| 2018 | 2023 | 5 | 13.7% | $-27.6\%$ |
| 2019 | 2023 | 4 | 13.1% | $-17.4\%$ |
| 2019 | 2024 | 5 | 13.0% | $-25.5\%$ |
| 2020 | 2024 | 4 | 12.3% | $-14.3\%$ |
| 2020 | 2025 | 5 | 12.2% | $-22.4\%$ |
| 2021 | 2025 | 4 | 11.0% | $-11.3\%$ |

Table: All nine back-test pairs at a horizon of four to five years. The model's fleet-growth mechanism is run from each base year and compared with CBS in the end year. Source: own model, results/v3\_backtest\_horizon.csv, from CBS (2026a). \label{tab:backtest}

**A back-test corrected case.** We scale every draw by $1/(1+e)$, with $e$ the mean error of $-25.3\%$ (scale factor $1.34$), and use the smallest ($-11.3\%$) and largest ($-46.0\%$) errors as a range. This overstates the correction, because the back-test leaves out new sites while the full model adds them. The corrected median for 2030 is 12.5 TWh (P10 to P90: 9.9 to 14.2 TWh; 10.5 to 17.3 TWh across the three errors). Table \ref{tab:needreturn} gives the share of draws in which the coordinated need returns. With none of MVZ's 'Datacenters & ICT' growth as ICT it returns in 21% of corrected draws in 2030 (mean 14 MW) and 25% in the delivery year (mean 17 MW). With a quarter as ICT it returns in 80% and 82%, with a mean of 192 and 201 MW. So, on our visible-routes floor as published, the Dutch need stays at zero if none of the category is ICT, and returns in 6% to 7% of draws if a quarter is. Corrected for the back-test error across all 9 pairs, it returns in 80% of 2030 draws if a quarter is ICT and in 21% if none is. The split of that category largely decides it. Publishing the split would narrow the trigger band directly.

| Draws in which the coordinated need returns | ICT 0%, 2030 | ICT 0%, delivery year | ICT 25%, 2030 | ICT 25%, delivery year |
|--------------------------------------|------------|-------------------|------------|--------------------|
| Model as published | 0% | 0% | 6% | 7% |
| Corrected, mean error (-25.3%) | 21% | 25% | 80% | 82% |
| Corrected, smallest to largest error | 0% to 90% | 0% to 93% | 43% to 100% | 48% to 100% |

Table: Share of the 10,000 draws in which the coordinated Dutch need returns, on our visible-routes floor as published and corrected for the back-test error against CBS across all 9 four-to-five-year pairs. Source: own model, results/v3\_backtest\_corrected.csv. \label{tab:needreturn}

With the mean correction and no ICT share, the mean coordinated need is 17 MW in the delivery year. Under the DY 2029-30 Y-1 design direction (IPC 30, 30% mothballing), back-test corrected coordinated sizing savings fall to EUR 17 to 91 M a year under pay-as-bid and EUR 34 to 142 M under pay-as-cleared at 0% ICT, and to EUR 7 to 25 M under pay-as-bid and EUR 11 to 37 M under pay-as-cleared at 25% ICT. Under the T-4 sloped reference (0% ICT), the coordinated over-forecast cost falls to EUR 57 M at the default bid rule (EUR 0 to 136 M) and EUR 24 M at the Belgian end (EUR 0 to 42 M) (\path{src/checkpoint2_v3.py}).

So part of the gap between our model and MVZ high may be our model running low. This is why the CBS trigger, which does not use our demand model, is the Robust headline, and why we read the demand fan as a floor rather than a forecast.

## How general the price effect is

*Tier: Range.* The 90% price share in the default comes from one supply curve. To test how general it is, we drew 300 supply curves, varying the energy-market share of existing units between 0.25 and 0.75, that of closing units between 0 and 0.5, the share of closing gas that a contract can keep between 0 and 1, the energy rent of new OCGT between 0 and 0.4, and the derating source (\path{src/price_rule.py}).

In the coordinated case under the sloped design, the over-forecast cost ranges from EUR 43 M to EUR 482 M across these markets (P10 to P90), with a median of EUR 225 M. The price part is more than half of it in 87% of markets. In the markets closest to the Belgian bids, with $r$ between 0.25 and 0.4, the range is EUR 34 to 388 M, with a median of EUR 97 M, and the price part is more than half in 64% of them. In the only-NL case the median over-forecast cost is EUR 54 M, and the price share is zero in most markets, because the target lies on the flat new-build part of the curve. Our default only-NL figure of EUR 375 M sits on the knife-edge of Section \ref{procurement-under-uncertainty-rq2}.

The step rule of Equation \ref{eq:steprule} is an algebraic accounting identity that holds by construction across every one of these 300 markets (mean absolute error below 0.001, Figure \ref{fig:steprule}).

## Market power at T-1

*Tier: Conditional.* This section tests the design for later delivery years. Section \ref{dd-results} tests the whole volume at Y-1 for 2029-30, where the largest owner is pivotal in every draw and the IPC bounds the mark-up. Under the Commission's band the T-1 auction carries part of every compliant result, so the case for any compliant policy assumes competitive T-1 bids. A T-1 auction buys from units that are already built, which is where market power is easiest to use. An owner is pivotal at T-1 if the volume to be bought from existing units cannot be met without it. The residual supply index (RSI) is the uncontracted existing capacity left without the largest owner, divided by that volume.

**Plant-level ownership.** We list each Dutch gas plant with its current owner and a public source for it (Appendix \ref{dutch-gas-plants-and-their-owners}, results/v3\_gas\_plants\_ownership.csv). RWE bought the Magnum plant from Vattenfall in 2022 (RWE, 2022), and EP Netherlands owns Sloe, Rijnmond and MaasStroom and half of Enecogen (EP Power Europe, n.d.). On our list RWE holds 27% of the Dutch gas capacity, EP Netherlands 22%, Engie 20%, Vattenfall 13% and Uniper 4%. For 14 plants, 60% of the capacity, the owner and capacity come from the owner's own website or press release. For the other 10, including Engie's Eemscentrale and Maxima plants, we found only a third-party listing, or the operating state is unclear. We run the test three ways: all plants, with the uncertain Engie plants assigned to Engie, the uncertain Engie plants removed, and the confirmed plants only.

**Which plants are left for T-1.** Pay-as-clear accepts the cheapest bids first, so the T-1 supply is the dearest part of the gas stack. The bids that set that order are not public. We therefore draw 2,000 random merit orders of the plants, each plant one block, and read off for every demand draw how much of the uncontracted capacity each owner holds (\path{src/t1_power_cisaf.py}). We bound the cost two ways. At the low bound T-1 units bid their own costs. At the high bound every existing unit at T-1 is paid at least the T-4 clearing price, and, separately, every draw with a pivotal owner clears its existing T-1 volume at net CONE.

| Coordinated, sloped, mothball 30% | All plants | Uncertain Engie plants removed | Confirmed plants only |
|-----------------------------------------------|-----------|-------------------------|-----------------|
| Baseline (top-up to MVZ high): draws with a pivotal owner | 20% to 23% | 30% to 33% | 76% to 80% |
| Baseline: median RSI | 1.21 to 1.17 | 1.14 to 1.09 | 0.79 to 0.79 |
| Top-up to the evidence: draws with a pivotal owner | 0.3% to 0.5% | 1.8% to 2.3% | 6.6% to 8.0% |
| Top-up to the evidence: median RSI | 4.5 to 3.7 | 4.3 to 3.5 | 3.1 to 2.6 |
| Sizing saving, cost bids or T-4 price (EUR M) | 34 to 31 | 34 to 31 | 34 to 31 |
| Sizing saving, pivotal draws at net CONE (EUR M) | 40 to 38 | 43 to 41 | 56 to 55 |

Table: T-1 market power on the CISAF-compliant baseline, 90\% of MVZ high at T-4. Ranges run across the two ends of the bid rule. Shares are means over 2,000 merit orders. Source: own model, results/v3\_t1\_power\_cisaf.csv. \label{tab:t1power}

**The baseline leans on T-1.** When the top-up is sized to MVZ high, T-1 buys on average about 1.2 GW of the 2.5 to 2.6 GW of existing capacity left uncontracted at T-4. With all plants an owner is then pivotal in 20% to 23% of draws, and with the confirmed plants only in 76% to 80%. Sized to the evidence, T-1 buys 0.3 to 0.4 GW and an owner is pivotal in at most 8% of draws. If every pivotal draw clears at net CONE, the baseline costs EUR 6 to 23 M more on our default rule and EUR 7 to 25 M more at the Belgian end, and the saving from sizing the top-up to the evidence rises from EUR 34 to 31 M to EUR 40 to 56 M on our default rule and EUR 38 to 55 M at the Belgian end, across the three plant lists. So market power at T-1 strengthens the case for sizing the top-up to the evidence. Paying T-1 units at least the T-4 clearing price changes nothing, because the units left for T-1 already bid above it. With no mothballing the pivotal share on the baseline falls to 5% to 36%, and with 60% mothballing an owner is pivotal in almost every draw.

**Only NL.** At 90% at T-4 the T-1 auction needs every existing unit that is left, about 0.6 GW, so an owner is pivotal in every draw, whatever the plant list. The rest comes from new short-lead resources at net CONE. If the existing T-1 volume clears at net CONE as well, both policies cost EUR 14 M more and the sizing saving stays at EUR 53 M.

**Withholding from T-4.** The test takes the T-4 bids as given. An existing unit could instead hold back from T-4 in order to sell at T-1, where fewer units compete. We do not model that. The Belgian results are partial evidence that it has not happened there. Belgian Y-1 auctions cleared below the Y-4 auctions: the Y-1 auction for 2026-27 selected 4.6 GW at an average of 14.0 kEUR/MW a year, and the Y-1 auction for 2027-28 selected none, against Y-4 averages of 27.3 kEUR/MW for 2029-30 and 18.1 for 2030-31 (Elia, 2025a, 2026). The comparison is partial, because the delivery years differ and Belgium pays as bid. Options for a Dutch T-1 auction are therefore an offer obligation or a price cap for existing units at T-1, as the Belgian Y-1 auction has, and a rule that units which do not offer at T-4 cannot sell at T-1 above the T-4 clearing price.

## The cap and the closing units

*Tier: Conditional.* A cap on existing units below the bid that keeps closing gas in the market drives those units out, unless they are exempt. The Commission's target model allows bid caps only with a route through which a unit can justify an exception on its own costs (European Commission, 2025, Annex I, criterion 9). With closing units exempt, the cap saves nothing under pay-as-clear, because their bid still sets the price. On the compliant baseline it saves 0. A hybrid that pays exempt units their own bid, outside the clearing price, saves 0.0 to 2.9 EUR per household on the compliant baseline (lowest to highest across the two bid rules), but criterion 14 requires one clearing price, so it would need a full state-aid assessment. Under the design direction, which pays as bid, the cap works differently. An exempt unit is paid its own bid and no longer sets the price of others, so the IPC binds the bids of all other existing units, and an IPC of 25 instead of 30 saves EUR 0 to 72 M (Section \ref{dd-results}). Appendix \ref{the-cap-and-the-closing-units} gives the detail.

## Summary of assumptions and outside checks

Table \ref{tab:evidence} brings together the main headline numbers, what each rests on, the best public outside check, and what single change would move it most.

| Number | Rests on | Outside check | What would change it |
|----------------|--------------------|------------------------------------|------------------------|
| Trigger 10.8 to 13.7 TWh | TenneT's two 2030 runs and 1:1 identity | None possible until MVZ's 'Datacenters & ICT' split is published | ICT share (9.8 TWh at 33%), 2025 base (15.4 TWh), MVZ sampling uncertainty (about ±4 to 6 TWh, a 90% range from TenneT's own method; our calculation) |
| 9.4 TWh in 2030 | Our queue model, visible routes only | PBL KEV 2026: 15.6 [8.1 to 19.4] TWh (p. 112); 9-pair back-test runs 25.3% low | Contracted capacity (9.9 to 10.6 TWh), faster regional lead times |
| EUR 224 to 450 M | Assumed supply curve and bids | Belgian pay-as-bid prices give EUR 207 to 382 M (Elia, 2025a, 2025b, 2026); cabinet range EUR 300 to 600 M (also based on Belgium; Ministerie van Klimaat en Groene Groei, 2026a, p. 9) | How far bidders shade toward the clearing price |
| EUR 514 M | One closing-gas bid (34.8 kEUR/MW) | None direct; Belgian non-IPC bids averaged 32.3 (2029-30) and 16.3 (2030-31) | Closing-gas energy income (EUR 343 to 686 M); EVA fixed cost (EUR 349 to 1,180 M) |
| Net CONE 60.2 kEUR/MW | ERAA 2025 EU reference OCGT | ACER Dutch OCGT parameters give 77.4 kEUR/MW (\path{results/dutch_cone_sensitivity.csv}) | Technology cost and WACC; moves Only NL, leaves Coordinated unchanged |
| Households 27% | PBL KEV 2026 base (p. 107), ERAA profiles, 90% rule | ACM 8 October draft tariff weights (ACM/UIT/683604, p. 4) give 24% (23.5%) | Final ACM small-user tariff weights |
| 4 hours | De facto Dutch reliability standard | Average, not a cap: TenneT's 2030 runs without added capacity give 7.2 and 10.8 h (2028 corrected to 2.8 h in Oct 2026; TenneT, 2026c) | Formal standard set by government; whether added capacity meets it |
| Value of computing (15,000) | Working value, no source | About USD 913/MWh delayed compute (Tselentis et al., 2026), USD 4,300 to 7,100 chip rent (Mishra et al., 2026), EUR 68,887 Dutch VoLL and EUR 84,942 commercial/service sector (Ecorys & SEO, 2022) | Type of workload (pausable AI training vs critical cloud/colocation) |

Table: Summary of headline numbers, what each rests on, public outside checks, and key sensitivities. \label{tab:evidence}

# Discussion

## What drives systemic cost and the household bill

Figure \ref{fig:tornado} ranks the systemic design, regulatory, and market assumptions in EUR M per year around the 2029-30 design-direction base (EUR 446 M/yr, coordinated case, 100% Y-1, IPC = 30 kEUR/MW/yr, default 50% energy-market share, shaded pay-as-bid, 30% mothballing). Dividing coordinated sizing (EUR 25 to 128 M/yr) by 8.47 million households yields single-digit euros (EUR 0.8 to 4.1 per household), whereas coordinated pricing (EUR 64 to 290 M/yr) reaches EUR 9.2 per household (EUR 2.0 to 9.2 per household) and the unilateral Only-NL social cost addition (EUR 1,418 M * 27% / 8.47 M) is ~EUR 45 per household (not single-digit euros); the underlying **systemic cost swings (EUR 32 to 290 M/yr within the coordinated case, and up to +EUR 966 M auction / +EUR 1,418 M social under unilateral Only NL)** represent material network-tariff pressure alongside ACM's +20% (~EUR 89/yr electricity, ~EUR 52/yr gas, ~EUR 140/yr combined) 2027 grid tariff increases. The largest coordinated driver is pricing and bid shading (EUR 224 M/yr at cost-based pay-as-bid to EUR 514 M/yr under pay-as-cleared, spanning EUR 290 M/yr). Second is the regulatory fate of closing gas (EUR 199 M/yr span): if closing gas remains energy-market viable at a 50% energy-market share (EUR 343 M/yr), as University of Groningen researchers and Beyond Fossil Fuels argued in the 12 October 2026 EC consultation on the Netherlands' Market Reform Plan, shaded pay-as-bid drops by EUR 103 M/yr, whereas excluding 100% of retiring gas under an illustrative older-gas proxy for Article 22 CO2 limits or irreversible exit produces a 0.40 GW shortfall (EUR 542 M/yr social cost under shaded pay-as-bid, or EUR 1,300 M/yr auction / EUR 1,410 M/yr social under pay-as-cleared). Sizing Y-1 to the evidence saves EUR 128 M/yr (EUR 318 M vs. EUR 446 M), ahead of explicit Y-1 cross-border entry under Article 26 grossing up (+EUR 111 M/yr to EUR 557 M at MEC = 3.7 GW), lowering the IPC to 25 (-EUR 72 M/yr to EUR 374 M), excluding SDE++ units (-EUR 32 M/yr to EUR 413 M), and moving to a VoLL-sloped curve at 30 kEUR/MWh (+EUR 33 M/yr to EUR 478 M). Once bids shade up to the IPC, the bid rule (50% vs. 28% energy-market share, EUR 4.5 M) and ERAA 0.85 DSR shedding (-EUR 1.6 M) barely move the coordinated total. Under an AEP-scale queue exit (56.7%) on the T-4 sloped reference, a 0.5 GW demand width still absorbs 89% of forecast-reduction savings (EUR 189 M down to EUR 20.5 M) by extending cleared volume onto retiring gas.

\begin{figure}[htbp]
\centering
\includegraphics[width=\textwidth]{figures/fig_7_1_tornado.png}
\caption[Sensitivity of systemic annual cost to 2029-30 design and regulatory assumptions]{Pricing and bid shading (EUR 290 M/yr), closing-gas viability versus an illustrative older-gas proxy for Article 22 exit (EUR 199 M/yr), and evidence sizing (EUR 128 M/yr) dominate systemic annual cost under the 2029-30 design direction. EUR M per year, coordinated 2029-30 Y-1 base (EUR 446 M, shaded pay-as-bid, IPC 30, default 50\% energy-market share, 30\% mothballing). Blue: below base. Vermillion: above base. Source: own model, values in \texttt{report/figures/tornado\_values.csv}.}
\label{fig:tornado}
\end{figure}

The coordinated-versus-only-NL choice sits outside this sensitivity chart because it is a policy decision rather than a supply assumption. Under the 1-year Y-1 design direction, buying for the only-NL run raises the household bill under the planned rule from 7.1 to 14.4 EUR (16.4 EUR clear) to **8.9 to 16.1 EUR under pay-as-bid and 47.2 EUR under pay-as-cleared** (plus 14.4 EUR per household of unserved shortfall value, or 34.6 EUR clear under a multi-year backstop). Without at least 2.5 GW of cross-border relief, that unilateral choice adds EUR 1,418 M/yr in social cost.

## Over-forecast demand is a price effect

The PJM debate frames over-forecasting as over-procurement: too many MW bought (Wilson, 2020). Our results add a second channel that is larger in the Dutch case. Under pay-as-clear, the extra MW cost EUR 27 to 30 M a year, including the price step they need themselves, but they move the clearing price for all MW. In the default, 90% of the over-forecast cost is price, and with Belgian-calibrated bids 45%. Most of that price is paid on capacity that would have been bought anyway: EUR 6.0 per euro of extra capacity on our default rule and EUR 0.7 on the Belgian-calibrated rule. Across 300 supply curves the price part is more than half in 87% of coordinated markets (Section \ref{how-general-the-price-effect-is}). The step rule of Equation \ref{eq:steprule} says when it is large. Pay-as-bid removes much of this channel when bids follow cost, and shaded bids bring part of it back. Under the design direction $c$ is 0.1 to 3.8 euros per euro of extra capacity (Section \ref{dd-results}).

This has two practical consequences. First, it matters where on the supply curve the forecast error lands. An over-forecast that stays inside a flat part of the curve costs little. One that crosses a step, as from existing gas to closing gas, costs a lot. Second, the most effective protection is in the auction design rather than in the forecast. A sloped curve of the right width or a T-1 auction for the uncertain part each limit how far a forecast error can lift the price. Under pay-as-clear a cap on existing units does not, once closing units are exempt from it (Section \ref{the-cap-and-the-closing-units}). Under pay-as-bid the IPC does, because it bounds how far bids can rise towards the marginal price.

## How firm the demand result is

The demand distribution is conditional on the visible routes. It is a floor, and we have tried to say so wherever it appears. Three things could raise it. Regional grids outside the seven congested areas could connect large users faster than we assume. The break-even lead time for MVZ low is about 4.5 years. TenneT could allocate more of the remaining time-bound headroom to data centres. And the existing fleet could fill a larger pool faster than CBS measured in 2025.

None of these routes is ruled out. But none is visible in the public record either. The honest reading is not that MVZ is too high. It is that the public evidence does not show where MVZ's growth would connect, and that the gap is large enough to change the Dutch volume. On the robust side, the CBS trigger gives a number that does not depend on how the gap closes. If CBS-measured data-centre use passes about 10.8 to 13.7 TWh in 2030, the Dutch coordinated need returns, whatever the route.

## Coordinated or only NL

The largest single number in this study is not about data centres. It is the difference between TenneT's two runs. In the only-NL run the Netherlands must add 3.7 GW in 2030. In the coordinated run it must add 0.4 GW, and neighbours add 12.8 GW. The cabinet's cost range fits the coordinated case. We cannot tell from the public documents which case the Minister will choose for the first auction, on ACM's proposal. Knowing that choice early, with the volume it implies, would help market parties plan (Chapter 8).

## The reliability standard

*Tier: Range.* The Dutch standard of 4 hours is a de facto norm. The government still has to set it formally with the ACER method, and the cabinet's November letter says it will (Ministerie van Klimaat en Groene Groei, 2026b). Every volume in this study is sized to 4 hours, because TenneT's runs are.

Chapter 2 noted that, with the inputs of this study, the ratio of net CONE to VoLL is about 0.9 hours. Both inputs may have risen since their published values. Table \ref{tab:cone} shows the effect of a higher investment cost for a new OCGT, 30% and 50% above the ERAA 2025 value of 536 EUR/kW, with VoLL held at 68,887 EUR/MWh. The ratio rises to about 1.0 to 1.2 hours on net CONE. A higher VoLL would lower it again. The economic standard is therefore uncertain, and this study takes no view on where it should be set.

| New OCGT investment cost | EUR/kW | Gross CONE (kEUR/MW) | Net CONE (kEUR/MW) | Net CONE / VoLL (hours) | Compliant cost, only NL (EUR M) | Compliant cost, coordinated (EUR M) |
|---------------|--------|------------|-----------|--------------|-------------------|---------------------|
| ERAA 2025 (EU reference) | 536 | 65.0 | 60.2 | 0.9 | 653 | 346 to 481 |
| +30% | 697 | 77.8 | 72.0 | 1.0 | 665 | 349 to 481 |
| +50% | 804 | 86.3 | 79.9 | 1.2 | 672 | 349 to 481 |
| ACER Dutch OCGT (consistent) | 956.4 | 83.6 | 77.4 | 1.1 | DY29-30 clear: 1,904 / 1,396 | DY29-30: unchanged (514 clear) |

Table: CONE sensitivity, including consistent ACER Dutch OCGT parameters (CAPEX 956.41 EUR/kW, FOM 31.39 EUR/kW/yr, WACC 3.53% real, 30-year life; `results/dutch_cone_sensitivity.csv`). Compliant cost is the baseline policy for later delivery years, 90% of MVZ high at T-4 with a top-up to MVZ high, sloped demand curve. Coordinated ranges run default bid rule first, then Belgian. VoLL held at 68,887 EUR/MWh. Source: own model, results/v3\_cone\_sensitivity.csv, results/dutch\_cone\_sensitivity.csv and src/cone\_sensitivity.py. \label{tab:cone}

On the DY 2029-30 Y-1 design direction, using consistent ACER Dutch Gas OCGT parameters (CAPEX 956.41 EUR/kW, FOM 31.39 EUR/kW/yr, WACC 3.53% real, 30-year economic life, 15% energy rent, and 8.2% FOR) lifts Gross CONE to 83.6 kEUR/MW/yr, Net CONE to 77.4 kEUR/MW/yr (1.12 hours of VoLL), and the 1.5x global price cap to 116.1 kEUR/MW/yr (ACER, 2026b; `results/dutch_cone_sensitivity.csv`). Because the only-NL auction clears at the global price cap (1-year non-bankable regime) or Net CONE (multi-year backstop), only-NL pay-as-cleared outlay rises from EUR 1,481 M to **EUR 1,904 M** (1-year cap) and from EUR 1,086 M to **EUR 1,396 M** (multi-year backstop). By contrast, coordinated costs across all three bid modes remain **unchanged** (EUR 514 M clear, EUR 446–450 M shaded, EUR 224–317 M cost-based), because closing gas rather than new build sets the coordinated clearing price. On the later-year compliant baseline, the cost effect is also small: in the only-NL case it rises by EUR 12 M at +30% and EUR 19 M at +50%, because new build at net CONE fills only the T-1 top-up above the existing fleet. In the coordinated case it changes by at most EUR 3 M, because existing bids set the price. A change in the standard itself would act differently, because it changes the volume in every draw, not only the price of new build. We cannot size that effect from the published runs, which target 4 hours only. The identity would still hold. Threshold X would then be measured against a larger coordinated need, and the shortage value of Equation \ref{eq:cshort} would change with the standard. The order of the decisions matters. If the standard is set before the first volume is fixed, the first auction is not sized for a target that is about to move.

## Is the over-forecast cost insurance?

A system operator can fairly say that buying for MVZ high is insurance, and on TenneT's own numbers the extra capacity passes that test on physical resource cost (a + b = EUR 27 M/yr, returning 6.5x to 7.1x reliability value at ACM's 68.9 kEUR/MWh VoLL). The question arises most sharply on the earlier reference of buying all of MVZ high at T-4 under pay-as-clear, so we answer it in Appendix \ref{app-insurance}. Counting the **5.98:1 inframarginal transfer (part c = EUR 162 M/yr)**, however, consumer cost (a + b + c = EUR 189 M/yr) drops to **0.93x to 1.02x**, and falls **below break-even (0.40x to 0.45x at 30 kEUR/MWh)** at peer-EU VoLL levels. Because the Cabinet's 3 November 2026 letter announced that ACM has commissioned a fresh external national VoLL study (noting 68.9 kEUR/MWh is ~4x the EU peer average), the Cabinet's *"verzekeringsmaatregel"* is actuarially fair for consumers **only if auction design compresses c**. Across the two-stage Value-of-Information split, **89.2% (EUR 189 M/yr)** of coordinated savings comes from closing the gap between MVZ high and our visible-routes floor versus **0.86% (EUR 1.8 M/yr)** from stochastic demand uncertainty, meaning narrowing structural demand uncertainty (such as publishing the ICT split) yields ~100x more systemic value than refining demand dispersion. These multiples are arithmetic from the published VoLL and CONE, not a view on the 4-hour standard, which the government has still to set. A reviewer's objections and our answers are in Appendix \ref{anticipated-objections}.

## What would have to be true

*Tier: Exploratory.* Each headline can be turned around. Table \ref{tab:flip} gives the input value at which it would flip, from scans of one input at a time with the others at their base (\path{src/c3_c4_v3.py}).

| Headline | Flips when | Plausible on public evidence? |
|-------------------------------|---------------------------------|------------------------------------|
| MVZ high is out of reach in 2030 | All draws scaled by 1.9 (11% reach it) to 2.15 (half) | No. The 9-pair back-test correction is 1.34 |
| No coordinated need | Draws scaled by 1.3 (15% need it) to 1.45 (half) | Partly. The 9-pair back-test-corrected case gives 25% (0% to 93%) at 0% ICT in the delivery year (21% in calendar 2030) |
| Sizing the top-up to the evidence saves money | Only NL with no new short-lead resources at T-1 | A plausible risk. The Dutch T-1 rules are not public |
| The over-forecast cost is mostly price (reference) | Bid rule $r$ below about 0.29 | Yes. The Belgian calibration is 0.28 |
| Battery beats smart charging under R3 | Only under the single-node rule | No. That rule fails the timing checks |

Table: What would have to be true for each headline to flip. Source: own model, results/v3\_c4\_scans.csv. \label{tab:flip}

## Limitations

The main limits are listed below, in rough order of their effect on the headline.

1. **Supply curve.** Bids, energy-market rents and the availability of closing gas are working assumptions. They drive the Exploratory tier. We report every cost headline at both ends of the bid rule, and the tornado shows the other assumptions.
2. **Energy-market income is fixed.** Added capacity or lower demand would lower scarcity prices, which lowers plant income and could make some plants close earlier. The model does not follow that loop, so a fall in demand may lower the need by less than one for one. We sweep the income shares against TenneT's EVA files (Table \ref{tab:evasens}), but the euro totals compare designs and are not a budget estimate.
3. **The neighbours are held fixed.** The trigger assumes that demand abroad stays at its MVZ value and that the 12.8 GW abroad is built. Lower demand abroad would raise the trigger. Missing capacity abroad would lower it: on a straight line between TenneT's two runs, each missing GW adds about 0.26 GW to the Dutch need, or about 2 TWh off the trigger. Room on the interconnectors does not show that spare generation is available next door.
4. **The visible-routes floor is not a procurement target.** It leaves out the queue outside the seven congested areas and runs low in the back-test, and buying too little costs more than buying too much. The sizing savings show what over-forecasting would cost if demand followed the floor. They are not a recommended volume.
5. **The base case uses a European plant cost.** New build costs 536 EUR/kW in the base case (ERAA 2025). With the Dutch ACER parameters, only-NL pay-as-cleared costs EUR 310 to 423 M a year more, while the coordinated pay-as-cleared cost does not change. The break-even of an adequacy-only contract would rise from EUR 13,800 to 14,700/MWh to about EUR 17,800 to 18,900/MWh. A final version should use the Dutch parameters as its base case, once the cost of capital behind them is confirmed.
6. **Withholding under pay-as-cleared.** We model strategic bids only under pay-as-bid. A large owner could also hold back capacity to raise the single clearing price. In the coordinated case about 1.6 GW is spare at Y-1, less than the largest owner holds, so pay-as-cleared could cost more than we show. Pay-as-bid has its own risk, which we leave out too: if bidders misjudge the price, a dearer unit can win over a cheaper one.
7. **Withholding from T-4.** Existing units could hold back from T-4 to sell at T-1. We do not model that. Belgian Y-1 prices have stayed below Y-4 prices, which is partial evidence that it has not happened there (Section \ref{market-power-at-t-1}).
8. **Tariff weights.** R3 uses ACM's 8 October 2026 draft window weights (`0 / 0.31 / 0.48 / 0.65 / 1.00`, final small-user adoption pending) and sweeps linear, steep, and peak-only alternatives.
9. **Only data centres are uncertain.** Other demand, weather, imports and the fleet stay at their MVZ values. The demand-side uncertainty in the volume is therefore understated. Our result is the part of it that comes from data centres.
10. **The identity is exact only for flat load and perfectly firm capacity.** Data-centre load varies a little with cooling and workload. At winter scarcity, cooling demand is low, so the identity if anything overstates the need per MW.
11. **2033 and 2035 have no capacity need.** TenneT published no valid run for those years after the correction (Section \ref{the-identity} and Appendix \ref{the-october-2026-mvz-correction}).
12. **Single delivery year dynamics.** We study 2029-30 as a single auction year while explicitly testing Y-1 new-build non-bankability against a 15-year multi-year backstop, an illustrative older-gas proxy for EU Article 22 CO2 emission limits (550 g/kWh, 350 kg/kW), SDE++ cumulation exclusions, ERAA 0.85 DSR shedding derating, and endogenous reliability-option pass-through. Multi-year dynamic bidding across overlapping delivery windows (such as 3 to 8 year retrofits bidding across consecutive Y-4/Y-1 cohorts) is outside the single-year stack.
13. **Storage in long cold spells.** R2 combined does not model storage that runs empty in long cold and still spells across Europe. This may flatter the home battery.
14. **Public data only and state-aid timing.** No confidential queue data or grid-operator plans were used. Departing from CISAF Annex I (pay-as-bid and 100% Y-1 procurement; note CISAF Annex I criterion 9 requires a cost-justified IPC exemption) may require a full CEEAG Section 4.8 review (24 months in Belgium), creating timeline risk for the Q3 2027 EC approval and 2028 tender target alongside the October 2026 EC consultation on Dutch gas profitability.
15. **Vertical benchmark vs. VoLL-sloped demand and cross-border limits.** Section \ref{dd-results} models explicit Y-1 cross-border entry (MEC 1.5 to 3.7 GW), CISAF footnote 6 reservation, and VoLL-sloped demand (68.9 and 30.0 kEUR/MWh). Our main pricing tables keep vertical demand so that pay-as-bid and pay-as-cleared are compared on identical volumes.
16. **Two data-centre bases.** The demand model starts from CBS's 5.7 TWh in 2025, while the cost allocation uses MVZ's 8.5 TWh for 'Datacenters & ICT'. The allocation therefore gives data centres a larger share of energy than CBS measures.
17. **Bids under pay-as-bid.** We bound bids between cost and bids shaded fully to the expected clearing price. Real bids depend on what bidders expect, on the IPC and on the payback obligation. The first Dutch auction will show where they lie.
18. **Price years are mixed.** Cost inputs come from studies published between 2022 and 2026 and are used as published. We do not adjust them for inflation, so older inputs may be somewhat low in 2026 prices.
19. **Two small simplifications in the supply and volume inputs.** The demand-response bid of 6.5 kEUR is Elia's fixed cost net of market income, without the division by the derating factor in Equation \ref{eq:bid}. Dividing it would add about EUR 3 M a year to cost-based pay-as-bid. The coordinated need stays at TenneT's rounded 0.4 GW for the delivery year, while the only-NL need is lowered by 0.06 GW for the 2029 quarter. The same step in the coordinated case would lower its cost by about EUR 2 M a year.

## Relation to the literature

The study extends three strands of work. On capacity mechanisms, it applies the Belgian sloped demand curve to the Dutch case and shows that its width changes how much a lower volume target saves. On demand forecasting, it carries the PJM over-procurement argument to a European setting and separates the volume and price parts exactly. On cost allocation, it tests the cabinet's rule under several definitions of scarcity. It finds that the home battery leads under every rule we can defend, while the rule decides how much smart charging is worth.

# Conclusions and open questions

## Main findings

The five findings below answer the three research questions and the combined question. Each carries its robustness tier.

1. **The CBS trigger (Robust as arithmetic on TenneT's 2030 high-demand run, RQ1).** In TenneT's coordinated run the Dutch need of 0.4 GW returns only when CBS-measured data-centre use passes about 13.7 TWh in 2030, or about 10.8 TWh if a quarter of MVZ's 'Datacenters & ICT' growth is not data centres (9.8 TWh at 33% ICT; 15.4 TWh if the 2023 base gap holds constant). The level depends on the 2025 base, ICT share, and MVZ sampling uncertainty (about ±4 to 6 TWh, a 90% range from TenneT's own method; our calculation). CBS measured 5.7 TWh in 2025, and PBL KEV 2026 projects 15.6 [8.1–19.4] TWh in 2030. *Conditional:* on the visible routes our floor puts 2030 use at 9.4 TWh (P10 to P90: 7.4 to 10.6 TWh; a second sensitivity case with ~4 GW contracted in 2026 and 36–51% utilisation gives 9.9 to 10.6 TWh), below both MVZ paths in every draw, and MVZ high would need about 1,090 MW of new-site load running by 2030 against 210 MW that visible routes deliver. Part of the gap to MVZ high may be our model running low. On our model as published, the Dutch need stays at zero if none of MVZ's 'Datacenters & ICT' growth is ICT, and returns in only 6% of draws if a quarter is. Corrected for the back-test error across all 9 four-to-five-year CBS pairs (mean error -25.3%), it returns in 80% of draws in 2030 if a quarter of that growth is ICT and in 21% if none is. The split of that category largely decides it. Publishing the split would narrow the trigger band directly.
2. **The identity (Robust, RQ1).** One MW of flat load needs one MW of perfectly firm capacity, under transfer limits and under flow-based coupling. It moves TenneT's published needs with each demand draw. The only-NL need for the delivery year falls from 3.64 GW at MVZ high to 2.79 GW at the median draw.
3. **The pricing rule for 2029-30, like for like (Range on an Exploratory cost, RQ2).** On the same volumes, all bought at Y-1 with symmetric 30% mothballing and the same IPC and exemption, the coordinated case costs EUR 224 to 450 M a year under pay-as-bid, the published design direction, and EUR 514 M (343 to 686 across the closing-gas energy-income sweep) under pay-as-cleared, the CISAF fast-track design and the preference Energie-Nederland stated in the technical sounding board minutes of 29 October 2026, with a workshop on the agenda for 18 November 2026 (TenneT slides 3, 21). In the primary 1-year non-bankable regime, the only-NL case leaves 1.64 GW unserved (EUR 452 M = 1.64 GW x 4 h x VoLL shortfall value) and hits the global cap, costing EUR 280 to 506 M under pay-as-bid (EUR 732 to 958 M social cost) and EUR 1,481 M under pay-as-cleared (EUR 1,932 M social cost), or EUR 378 to 605 M and EUR 1,086 M under a multi-year backstop. TenneT's four preceding sounding board sessions (27 August to 29 October 2026; TenneT, 2026h–k) publish no numeric IPC (deferring calibration while participants in Session 3 favour a uniform IPC plus ex-ante ACM derogation), recognize strategic bidding under pay-as-bid without quantifying a shading factor, and restrict cross-border Y-1 capacity to 1-year contracts in Session 4 while questioning new-build lead times even at Y-4—leaving our working parameters unchanged. The stake in the pricing decision is EUR 198 to 290 M with cost-based bids and EUR 64 to 69 M with shaded bids in the coordinated case (a shaded gap that exists only because the 30 kEUR/MW IPC sits below the 34.8 kEUR/MW closing-gas bid; EUR 975 to 1,201 M in only NL). Most of the pay-as-bid range is the shading assumption, and with full shading the two designs cost about the same in the coordinated case. Sizing the Y-1 volume to our visible-routes floor saves EUR 25 to 128 M under pay-as-bid and EUR 56 to 196 M under pay-as-cleared in the coordinated case and nothing in the only-NL 1-year case. The step rule $s/(s+f)$ explains when forecast error is expensive: when it crosses a step in the supply curve, most of its cost is a higher price on every MW. *Conditional:* with the whole volume at Y-1 the largest owner is pivotal in every draw, and under pay-as-bid the IPC bounds the mark-up to EUR 16 to 53 M above cost-based bids, against EUR 113 to 201 M without it. *Exploratory, sensitivity:* endogenous payback pass-through restores cost-based net cost to EUR 224 to 317 M while an uncompensated IPC leaves a EUR 107 to 194 M missing-money wedge at 6.8 infra-cap hours (EUR 33 to 111 M at 0 h; EUR 231 to 318 M under the 6,500 EUR/MWh sensitivity). Explicit Y-1 cross-border entry up to 3.7 GW adds EUR 52 to 129 M in the coordinated case while eliminating the 1.64 GW only-NL shortfall once MEC reaches 2.5 GW. Excluding SDE++ saves EUR 32 M on shaded bids, viable closing gas cuts EUR 103 M, and an illustrative older-gas proxy for Article 22 retiring-gas exclusion produces a 0.4 to 1.6 GW coordinated shortfall. Appendix \ref{app-insurance} tests whether the extra MW bought for MVZ high are worth their cost as insurance on the earlier T-4 reference. On the design for later delivery years, 90% at Y-4, forecast error costs EUR 34 to 31 M in the coordinated case and EUR 52 M in the only-NL case.
4. **Policy options (Exploratory, RQ2).** On the design for later delivery years, against the compliant baseline, own firm capacity for new data centres lowers consumer cost by EUR 40 to 47 M, mostly because the auction no longer buys for forecast load. Against a top-up already sized to our visible-routes floor it saves only EUR 2 to 12 M of system cost, because the coordinated need is zero on our model up to the trigger, and it raises system cost by EUR 7 M in the only-NL case. If the ICT share and the back-test correction bring the need back, it roughly breaks even (system cost EUR +8 to -1 M). The existing non-firm transport right is a congestion product (break-even EUR 46 per MWh). An adequacy-only interruptible contract (break-even EUR 13,800 to 14,700 per MWh; cf. Ireland's CRU/2025236, pp. 60–61, 82) does not exist in the Netherlands today. The contract is cheaper than an own turbine only for computing worth less than about EUR 14,000/MWh, such as work that can be paused. A queue charge cleans the queue but changes the over-forecast cost by only EUR 21 M.
5. **Who pays (Range, RQ3 and the combined question).** Under the planned rule, following the CISAF requirement of at least 90% of the cost on the scarcest hours with R2 combined as the proxy, households (on the PBL KEV 2026 22.8 TWh base, p. 107) use 20% of electricity and would pay 27%, against 24% (23.5%) if small users pay through ACM's 8 October draft tariff windows (`0 / 0.31 / 0.48 / 0.65 / 1.00`). For 2029-30 the average household pays 7.1 to 14.4 EUR a year excluding VAT under pay-as-bid and 16.4 EUR under pay-as-cleared, and 8.9 to 16.1 EUR and 47.2 EUR in the only-NL 1-year Y-1 auction (34.6 EUR under a multi-year backstop). The scarcity rule moves an all-electric renter's bill by 4.4 to 8.8 EUR against a charge per kWh. A home battery saves its owner 3.1 to 6.3 EUR and smart EV charging 2.3 to 4.6 EUR under the planned rule, against 2.1 to 4.2 EUR and 0.2 to 0.5 EUR under the ACM windows. The battery leads under every rule we can defend.

The study shows where the remaining choices lie: **pricing rule (EUR 64 to 290 M/yr coordinated, EUR 975 to 1,201 M/yr only NL)**, **European coordination (+EUR 966 M/yr auction and +EUR 1,418 M/yr social under 1-year Y-1, or +EUR 572 M/yr with multi-year backstop)**, **inframarginal rent containment (5.98:1 transfer ratio vs VoLL sensitivity)**, **cross-border and Article 22 CO2 alignment (modeled via an illustrative older-gas proxy)**, and **CISAF fast-track vs. full CEEAG Section 4.8 review timeline**.

## Questions the analysis raises

On the volume, state-aid timeline, and auction design:

1. **How would departing from CISAF Annex I affect the Q3 2027 / 2028 auction schedule?** Pay-as-bid and 100% Y-1 procurement (whereas CISAF Annex I criterion 9 requires a cost-justified IPC exemption) may require a full CEEAG Section 4.8 review (24 months in Belgium), while the 12 October 2026 EC Market Reform Plan consultation (RUG / Beyond Fossil Fuels) tests the closing-gas assumption that drives a EUR 199 M/yr regulatory swing.
2. **How far would bids shade under pay-as-bid?** The stake in the pricing decision is EUR 198 to 290 M a year with cost-based bids and EUR 64 to 69 M with full shading in the coordinated case. Although TenneT's sounding board sessions 1, 3, and 4 explicitly acknowledge strategic bidding under pay-as-bid without quantifying a shading factor, empirical evidence on how far bids would move towards the clearing price would size the stake before the design notes of 31 March 2027.
3. **How close is CBS data-centre use to the trigger?** Comparing each year's CBS data-centre use with the trigger of about 10.8 to 13.7 TWh for 2030 shows whether the Dutch coordinated need returns. The trigger does not depend on our demand model.
4. **Which run sizes the first volume?** Knowing this early would help market parties plan. Under the design direction without cross-border relief, the only-NL run raises the household auction bill from 7.1 to 14.4 EUR (16.4 clear) to 8.9 to 16.1 EUR (47.2 EUR clear) and leaves 1.64 GW unserved.
5. **Could the Y-1 volume for 2029-30 be sized to the evidence?** With the whole volume at Y-1, sizing it to the evidence rather than MVZ high saves EUR 25 to 128 M a year in the coordinated case. In the only-NL case with 1-year contracts it saves nothing, because either volume already buys every available MW. For later delivery years the Commission's band makes a T-1 auction mandatory, and sizing its top-up to the evidence saves EUR 34 to 31 M a year in the coordinated case and EUR 52 M in the only-NL case. In the only-NL case, unless the T-1 auction admits cross-border capacity or new short-lead resources, a 90% main auction meets the standard in at most 16% of draws.
6. **Where will the IPC be set, and will domestic Y-1 contracts stay 1-year?** With the whole volume at Y-1 the largest owner is pivotal in every draw, so the IPC bounds both shaded bids and market power. Sessions 1–4 defer numeric IPC calibration while Session 3 favours a uniform IPC with ex-ante ACM derogations, and Session 4 restricts cross-border Y-1 capacity to 1-year contracts while launching a lead-time study even for Y-4. An IPC of 25 instead of 30 cuts the coordinated cost with shaded bids by EUR 50 to 72 M and the market-power bound above cost-based bids from EUR 16 to 53 M to EUR 6 to 32 M. For later delivery years, an offer obligation on existing units at T-1, or a rule that units which do not offer at Y-4 cannot sell at Y-1 above the Y-4 price, are further options.
7. **How will a payback obligation enter bids?** With bids held fixed it would return most of the payment to generation. Bidders would add the expected payback to their bids, up to the IPC or their exemption. How the IPC treats that addition decides whether the obligation lowers the cost or mainly hedges consumers against scarcity prices.
8. **Could an adequacy-only interruptible contract be introduced for data centres?** While the coordinated need is zero on our model, own firm capacity saves little system cost beyond sizing the top-up to our visible-routes floor. Such a contract (cf. Ireland's CRU/2025236, pp. 60–61, 82) could be designed before data centres are asked for their own firm capacity. The existing time-duration-linked transport right is a congestion product and does not do the job.
9. **How long do connections take outside the congested areas?** The break-even of about 4.5 years, with at least about 1,000 MW connected a year, would make MVZ low testable if lead times were published. Grid operators have the data.

On the tariff:

10. **Will small users pay on the scarcest hours or through the ACM windows?** The home battery leads under every rule. The rule decides how much smart charging is worth: 2.3 to 4.6 EUR a year under the planned rule against 0.2 to 0.5 EUR under the ACM windows, under the design direction. Settling this with the grid operators' proposal would let households know which behaviour the tariff rewards before they invest.
11. **When will the final window weights be confirmed?** If small users pay through the ACM windows, the weights move the household share by more than seven points, so knowing them early would help households plan.

## Further research

One open question matters most for the trigger: the data-centre share of MVZ's 'Datacenters & ICT' category. Neither the MVZ 2026 dataset nor TenneT's note on the differences with ERAA 2025 (TenneT, 2026e) splits it (checked 2 December 2026). Publishing the split would narrow the band in which the Dutch need returns.

Six extensions would make the results firmer:

1. **A coupled European model.** TenneT's own runs for more volumes, or a coupled adequacy model, would replace the identity with a full response curve, let plant income and closures react, and add 2033 and 2035.
2. **Strategic bidding under both pricing rules.** This would test withholding under pay-as-cleared next to shading under pay-as-bid. Public bids from the first Dutch auction would replace the working supply curve.
3. **Connection dates from regional grid operators.** These would replace the visible-routes floor with a forecast.
4. **Several delivery years together.** A multi-year procurement model would test whether contracts for new build change the only-NL result.
5. **Fast flexibility for the first auction.** Batteries, demand response and foreign capacity could close part of the 1.64 GW only-NL gap. How much each really adds in a long cold spell needs its own study.
6. **Flexibility against grid investment.** This study leaves out where data centres connect. An optimisation model with the high-voltage grid could show when flexible data centres are cheaper than new plants or new lines.

# References {-}

All web sources were accessed on 30 November 2026 unless stated otherwise.

\begingroup
\setlength{\parindent}{-1.5em}
\setlength{\leftskip}{1.5em}

ACER. (2020). *Decision No 23/2020 of 2 October 2020 on the methodology for calculating the value of lost load, the cost of new entry, and the reliability standard*. European Union Agency for the Cooperation of Energy Regulators. https://www.acer.europa.eu/sites/default/files/documents/Individual%20Decisions/ACER%20Decision%2023-2020%20on%20VOLL%20CONE%20RS_1.pdf (accessed 1 December 2026)

ACER. (2026a, February 4). *Decision No 02/2026 on the amendment to the methodology for harmonised maximum and minimum clearing prices for single day-ahead coupling* [Article 3(1) of Annex I: +4,000 EUR/MWh reference cap]. European Union Agency for the Cooperation of Energy Regulators.

ACER. (2026b, July 29). *Electricity investment parameters: EU CONE dataset* [Data set, techno-economic parameters, Dutch gas OCGT, new entry]. https://aegis.acer.europa.eu/chest/dataitems/1281/view (accessed 29 December 2026)

ACM. (2024). *Codebesluit alternatieve transportrechten* [ACM/UIT/619367, Staatscourant 2024, 23594, 16 July 2024]. https://zoek.officielebekendmakingen.nl/stcrt-2024-23594.html

ACM. (2026a). *Wijzigingsopdracht voorstel volume- en tijdsafhankelijke tarieven voor kleine aansluitingen* (ACM/UIT/683602, 21 July 2026). Autoriteit Consument & Markt. https://www.acm.nl/system/files/documents/wijzigingsopdracht-voorstel-volume-en-tijdsafhankelijke-tarieven-voor-kleine-aansluitingen_0.pdf

ACM. (2026b, November 27). *ACM stelt tarieven netbeheerders 2027 vast* [2027 network tariff decisions (Tarievenbesluiten 2027, dated 13 November 2026; DSO revenue case ACM/26/202096, e.g., Liander ACM/UIT/1127493 / ACM/UIT/1127479, Enexis ACM/UIT/1127489 / ACM/UIT/1127478, Stedin ACM/UIT/1127544 / ACM/UIT/1127482, TenneT ACM/UIT/1125474): ~20% regional transport increase, ~EUR 89/yr electricity and ~EUR 52/yr gas]. Autoriteit Consument & Markt. https://www.acm.nl/nl/publicaties/acm-stelt-tarieven-netbeheerders-2027-vast

ACM. (2026c, October 8). *Ontwerp codebesluit volume- en tijdsafhankelijke tarieven voor kleine aansluitingen* (ACM/UIT/683604, p. 4). Autoriteit Consument & Markt. https://www.acm.nl/system/files/documents/ontwerp-codebesluit-volume-en-tijdsafhankelijke-tarieven-voor-kleine-aansluitingen-acm.pdf

AEP Ohio. (2025). *Data center tariff load study letter* (7 November 2025, PUCO Case No. 24-508-EL-ATA). https://www.aepohio.com/lib/docs/ratesandtariffs/ohio/AEP-Ohio_DCT_Load_Study_Letter_25.11.7.pdf (accessed 1 December 2026)

AEP Ohio. (2026, February 13). *AEP Ohio updates PUCO on data center load under contract: Figures show data center tariff is working* [Press release]. Accessed copy: https://www.pubt.io/view/0CB19DA98AA47B1D47AFCC7B52BCE43009793749 (accessed 1 December 2026). Also reported by AOL and New Project Media.

Bal. (2026). *Besluit activiteiten leefomgeving*, article 4.54 [BWBR0041330, version of 1 July 2026]. https://wetten.overheid.nl/BWBR0041330/2026-07-01

Berenschot (Meijering, A., & van Leeuwen, M.). (2026). *Financiële effecten tijdsafhankelijke nettarieven voor huishoudens: Eindrapport* (21 August 2026). Tweede Kamer, 2026D43639. https://www.tweedekamer.nl/downloads/document?id=2026D43639

CBS. (2026a, November 18). *Data centres consume 5 percent of the Netherlands' electricity*. Statistics Netherlands. https://www.cbs.nl/en-gb/news/2026/47/data-centres-consume-5-percent-of-the-netherlands-electricity

CBS. (2026b). *Huishoudens, table 86290NED* [Data set, CC BY 4.0]. Statistics Netherlands. https://opendata.cbs.nl/ODataApi/odata/86290NED

CBS. (2026c). *Energiebalans, table 83989NED* [Data set, CC BY 4.0]. Statistics Netherlands. https://opendata.cbs.nl/ODataApi/odata/83989NED

Commission for Regulation of Utilities. (2025). *Large energy users connection policy: Decision paper* [CRU/2025236, 12 December 2025]. https://cruie-live-96ca64acab2247eca8a850a7e54b-5b34f62.divio-media.com/documents/CRU2025236_Large_Energy_User_connection_policy_decision_paper.pdf

Ecorys & SEO Amsterdam Economics. (2022, June 14). *The Value of Lost Load for Electricity in the Netherlands* [Report for ACM, PDF pp. 41-42, 66: national single VoLL EUR 68,887/MWh; commercial and service sector including SBI J EUR 84,942/MWh]. Autoriteit Consument & Markt. https://www.acm.nl/system/files/documents/bijlage-bij-besluit-rapport-the-value-of-lost-load-for-electricity-in-the-netherlands.pdf

ElaadNL. (2025). *Charging profiles generator* [Online tool, update November 2025, exported 30 November 2026]. https://elaad.nl/en/data/tools-dashboards

Elia. (2024). *CRM calibration: assumptions workbook and explanatory note for the Y-4 auction for delivery period 2029-2030* [Public consultation, 12 April 2024]. Elia Transmission Belgium. https://www.elia.be/-/media/project/elia/elia-site/public-consultations/2024/20240412_crm_explanatory_note_dy2026_y-1_dy2027_y-2_dy2029_y-4_auction_en.pdf

Elia. (2025a, October 30). *CRM auction results: Y-1 2026-2027, Y-2 2027-2028 and Y-4 2029-2030* [Auction reports, PDF pp. 6-7]. https://www.elia.be/en/grid-data/adequacy/crm-auction-results

Elia. (2025b, November 13). *CRM info session slides (COGEN Vlaanderen)* [PDF p. 3, Slide 11: existing-unit auction averages 15.695, 19.893*, 25.825, 25.832 kEUR/MW/yr]. https://cdn.nimbu.io/s/uo3nd3c/assets/1763022845980/3_elia_crm.pdf

Elia. (2026, October 29). *CRM auction results: Y-1 2027-2028, Y-2 2028-2029 and Y-4 2030-2031* [Auction reports, PDF pp. 6-7]. https://www.elia.be/en/grid-data/adequacy/crm-auction-results

Ember. (2025). *Grids for data centres in Europe* (June 2025). https://ember-energy.org/app/uploads/2025/06/Grids-for-data-centres-in-Europe.pdf

ENTSO-E. (2025). *European Resource Adequacy Assessment 2025: Data release* (demand, PECD, economic and technical parameters, other data, dashboard raw data). https://eepublicdownloads.blob.core.windows.net/public-cdn-container/clean-documents/sdc-documents/ERAA

EP Power Europe. (n.d.). *EP Netherlands*. https://www.eppowereurope.cz/en/companies/ep-netherlands/ (accessed 1 December 2026)

European Commission. (2025). *Framework for State Aid measures to support the Clean Industrial Deal (Clean Industrial Deal State Aid Framework)* (C/2025/3602). Official Journal of the European Union, C series, 4 July 2025. https://eur-lex.europa.eu/legal-content/EN/TXT/HTML/?uri=OJ:C_202503602 (accessed 1 December 2026)

European Commission. (2026). *Public consultation on the Market Reform Plan / Implementation Plan of the Netherlands under Article 20(3) of Regulation (EU) 2019/943* (submitted 8 September 2026; consultation 10 September–12 October 2026). Directorate-General for Energy. https://energy.ec.europa.eu

ENTSO-E. (2022, September 13). *Single Day-Ahead Coupling (SDAC) harmonised maximum clearing price set to 4,000 EUR/MWh* [Market notice]. European Network of Transmission System Operators for Electricity.

Flexcity. (2026). *CRM: presentation for COGEN Vlaanderen* (21 May 2026). https://cdn.nimbu.io/s/uo3nd3c/assets/1779350442478/20260521-crm-flexcity-cogen-vlaanderen.pdf

Guidehouse & Frontier Economics. (2026). *Onderzoek naar capaciteitsmechanismen voor Nederland* (January 2026; PDF pp. 166-167: GB capacity market caps and Belgian IPC range EUR 21-26/kW/yr). https://zoek.officielebekendmakingen.nl/blg-1234978.pdf

IEA. (2025). *Energy and AI* (April 2025). International Energy Agency. https://www.iea.org/reports/energy-and-ai/executive-summary (accessed 1 December 2026)

Joint Allocation Office. (2026). *Core Flow-Based Market Coupling Publication Tool API* (maxNetPos, netPos, shadowPrices, 2024–2026 winter dataset accessed 13 December 2026). https://publicationtool.jao.eu/core/api

Joint Consumer Advocates. (2024). *Complaint of the Joint Consumer Advocates against PJM Interconnection, L.L.C.* (FERC Docket EL24-118-000, 29 July 2024). https://pjm.com/-/media/documents/ferc/filings/2024/20240729-el24-118-000.ashx (accessed 1 December 2026)

KNMI. (2026). *Uurgegevens van het weer in Nederland, station De Bilt (260)* [Data set, CC BY 4.0]. https://cdn.knmi.nl/knmi/map/page/klimatologie/gegevens/uurgegevens

Magnus Energy. (2026, January). *Demand side response and security of supply in the Netherlands* [Report for the Ministry of Climate Policy and Green Growth, transmitted to parliament 4 February 2026, Kamerstuk 29023 nr. 627, PDF pp. 25-26, Section 3.3.3]. https://zoek.officielebekendmakingen.nl/kst-29023-627.html

MFFBAS. (2026). *Profielen elektriciteit 2026, version 1.01*. https://energiedatawijzer.nl/app/uploads/Documenten/Profielen/Profielen/Profielen-elektriciteit-2026-v1.01.zip

Ministerie van Klimaat en Groene Groei. (2026a). *Voorzieningszekerheid van elektriciteit* [Letter to parliament, Kamerstuk 29023 nr. 705, 19 June 2026, PDF p. 9: cabinet cost range EUR 300-600 M/yr, Belgium EUR 183 M and EUR 125 M]. https://www.tweedekamer.nl/kamerstukken/brieven_regering/detail?id=2026Z13925&did=2026D31210

Ministerie van Klimaat en Groene Groei. (2026b). *Voortgang capaciteitsmechanisme* [Letter to parliament, Kamerstuk 29023 nr. 753, 3 November 2026]. https://www.tweedekamer.nl/downloads/document?id=2026D54980

Ministerie van Klimaat en Groene Groei. (2026c). *Kabinetsreactie ontwikkeling tijdsafhankelijke nettarieven* (15 September 2026). https://www.eerstekamer.nl/brief_in/20260915/kabinetsreactie_ontwikkeling/f=/vn0za1ufw3uv.pdf

Mishra, T., Omidi, A., & Almassalkhi, M. R. (2026, November 14). *Job-Level Workload Allocation for Data Centers Under Flexible Interconnections* [arXiv:2611.19073v1, PDF p. 1, Introduction, and PDF p. 4, Table I: H100 GPU rental USD 4,300-7,100/MWh chip power only; job tiers USD 1,500 / 3,000 / 6,000/MWh]. https://arxiv.org/abs/2611.19073

Netbeheer Nederland. (2025). *Stand van de uitvoering, halfjaarpublicatie 2025* (September 2025, peildatum 1 September 2025). https://www.netbeheernederland.nl/sites/default/files/2025-10/stand_van_de_uitvoering_halfjaarpublicatie_2025.pdf

Netbeheer Nederland. (2026a). *Scenario's editie 2025: Verkenning vertraagde transitie* (April 2026). https://www.netbeheernederland.nl/sites/default/files/2026-04/netbeheer_nederland_scenarios_editie_2025_-_verkenning_vertraagde_transitie.pdf

Netbeheer Nederland. (2026b). *Codewijzigingsvoorstel uitbreiding GOTORK transmissiesysteembeheerder* (BR-2026-2283, 8 October 2026). https://www.acm.nl/system/files/documents/codewijzigingsvoorstel-uitbreiding-gotork-transmissiesysteembeheerder.pdf

Netbeheer Nederland. (2026c). *Nazending bijlage 5, codewijzigingsvoorstel volume- en tijdsafhankelijke transporttarieven voor kleinverbruikers* (BR-2026-2242). https://www.acm.nl/system/files/documents/nazending-bijlage-5-codewijzigingsvoorstel-volume-en-tijdsafhankelijke-transporttarieven-voor-kleinverbruikers.pdf

Netbeheer Nederland. (2026d). *Capaciteitskaart, TenneT afname layer* [Interactive map, read 20 November 2026]. https://capaciteitskaart.netbeheernederland.nl

Netbeheer Nederland. (2026e). *Stand van de uitvoering, halfjaarpublicatie 2026* (5 October 2026). We could not find a stable public URL for this edition. The queue figures we use are also reported by Solar Magazine (2026b).

NL Times. (2026, April 29). *Judge rules electricity grid Haarlemmermeer full, data centre connection delayed*. https://nltimes.nl/2026/04/29/judge-rules-electricity-grid-haarlemmermeer-full-data-centre-connection-delayed (accessed 1 December 2026)

NOS. (2026, October 15). *Een derde aangevraagde stroom komt van datacenters, genoeg voor 15 miljoen huishoudens* [Nieuwsuur]. https://nos.nl/nieuwsuur/artikel/2635097-een-derde-aangevraagde-stroom-komt-van-datacenters-genoeg-voor-15-miljoen-huishoudens

Ohio Manufacturers' Association. (2026, February). *Inflated Ohio utility load forecasts drive electric prices higher* [Retooling Ohio]. https://www.ohiomfg.com/wp-content/uploads/2026/02/RetoolingOhio_AEP_Feb.pdf

Open Power System Data. (2020). *Conventional power plants, version 2020-10-01* [Data package, CC BY 4.0]. https://data.open-power-system-data.org/conventional_power_plants/2020-10-01/

Panel of Technical Experts. (2026). *Report on the NESO Electricity Capacity Report 2026* (July 2026). https://assets.publishing.service.gov.uk/media/6a5e1a5013cf36b2315a5e6e/panel-of-technical-experts-report-on-the-NESO-electricity-capacity-report-2026.pdf

PBL. (2026). *Klimaat- en Energieverkenning 2026 (KEV 2026)* [Household electricity base, p. 107: 82 [72–92] PJ = 22.8 TWh in 2030; data-centre electricity demand projection, p. 112: 21 PJ in 2025, 56 [29–70] PJ = 15.6 [8.1–19.4] TWh in 2030]. Planbureau voor de Leefomgeving. https://www.pbl.nl/publicaties/klimaat-en-energieverkenning-2026

Public Utilities Commission of Ohio. (2026, May 27). *Comments of Chair Jenifer French before the Ohio House Select Committee on Data Centers*. https://ohiohouse.gov/committees/select-committee-on-data-centers/meetings/cmte_h_data_centers_1_2026-05-27-1000_1337

Rechtbank Gelderland. (2026, April 29). *TenneT niet gehouden tot hervatten aansluittraject projectontwikkelaar*. https://www.rechtspraak.nl/organisatie-en-contact/organisatie/rechtbanken/rechtbank-gelderland/nieuws/2026/04/tennet-niet-gehouden-tot-hervatten-aansluittraject-projectontwikkelaar (accessed 1 December 2026)

Red Eléctrica. (2026, July 1). *16 consumption facilities relinquish their access and connection permits, releasing more than 1 GW of granted capacity on the transmission grid* [Press release]. https://www.ree.es/en/press-office/news/press-release/2026/07/16-consumption-facilities-relinquish-their-access-connection-permits-releasing-more-than-1-gw-granted-capacity-transmission-grid

Royal Decree-law 7/2026. (2026, March 20). *Real Decreto-ley 7/2026*, article 11 [BOE-A-2026-6544]. https://www.boe.es/eli/es/rdl/2026/03/20/7

RWE. (2022, June 2). *RWE acquires 1.4 gigawatt power plant from Vattenfall* [Press release]. https://www.rwe.com/en/press/rwe-ag/2022-06-02-rwe-acquires-1-4-gigawatt-power-plant-from-vattenfall/ (accessed 1 December 2026)

Solar Magazine. (2025, November 7). *TenneT wijst batterijen groot deel van 9 gigawatt restruimte stroomnet toe*. https://solarmagazine.nl/nieuws-zonne-energie/i42128/tennet-wijst-batterijen-groot-deel-van-9-gigawatt-restruimte-stroomnet-toe (accessed 1 December 2026)

Solar Magazine. (2026a, June 20). *Het dilemma: Nederlands capaciteitsmechanisme in 2029, is dat haalbaar?* [Interview with TenneT market analysis]. https://solarmagazine.nl/nieuws-zonne-energie/i44074/het-dilemma-nederlands-capaciteitsmechanisme-in-2029-is-dat-haalbaar

Solar Magazine. (2026b). *Alle feiten en cijfers over het stroomnet: van groeiende wachtrijen tot explosief gestegen transportrechten*. https://solarmagazine.nl/nieuws-zonne-energie/i45175/alle-feiten-en-cijfers-over-het-stroomnet-van-groeiende-wachtrijen-tot-explosief-gestegen-transportrechten (accessed 1 December 2026)

TenneT. (2025a). *Monitor Leveringszekerheid 2025* (15 May 2025). https://tennet-drupal.s3.eu-central-1.amazonaws.com/default/2025-05/20250515%20TenneT%20Monitor%20Leveringszekerheid%202025%20final.pdf

TenneT. (2025b). *Congestieonderzoek Noord-Holland, afname* [Copy hosted by Regio Gooi en Vechtstreek]. https://www.regiogv.nl/wp-content/uploads/2025/04/Congestieonderzoek-Noord-Holland-afname-gecomprimeerd.pdf (accessed 1 December 2026)

TenneT. (2026a). *Monitor Voorzieningszekerheid 2026* (report version 3.0, 10 June 2026). https://tennet-drupal.s3.eu-central-1.amazonaws.com/default/2026-06/Rapport%20Monitor%20Voorzieningszekerheid%202026.pdf

TenneT. (2026b). *Dataset PowerBI dashboard - Monitor Voorzieningszekerheid 2026* [Data set, ZIP, 0.22 MB, 10 June 2026]. https://tennet-drupal.s3.eu-central-1.amazonaws.com/default/2026-06/MVZ2026-Datasets.zip

TenneT. (2026c). *MVZ 2026 corrigendum, version 1.1* (DEN-26-041 v1.1, 9 October 2026, PDF pp. 2-4, Tables 3-1 and 3-2). https://tennet-drupal.s3.eu-central-1.amazonaws.com/default/2026-10/MVZ%202026%20corrigendum%20-%20final%20-%201.1_0.pdf

TenneT. (2026d). *Persbericht Monitor Voorzieningszekerheid 2026* (10 June 2026). https://tennet-drupal.s3.eu-central-1.amazonaws.com/default/2026-06/Persbericht%20Monitor%20Voorzieningszekerheid%202026.pdf

TenneT. (2026e). *Explanation of the differences between the Monitoring Voorzieningszekerheid 2026 and the European Resource Adequacy Assessment 2025* (DEN-26-50, version 1.0, 14 October 2026). https://tennet-drupal.s3.eu-central-1.amazonaws.com/default/2026-10/Explanation%20of%20the%20differences%20between%20the%20MVZ%202026%20and%20ERAA%202025.pdf (accessed 2 December 2026)

TenneT. (2026f). *High-level design CRM* [Design direction of TenneT, the ministry and ACM, published 6 July 2026, design phase]. https://tennet-drupal.s3.eu-central-1.amazonaws.com/default/2026-07/High-level%20design%20CRM%20-%20Final.pdf (accessed 4 December 2026)

TenneT. (2026g). *Klankbordgroep 18 november 2026* [Technical sounding board, session 5, slides: dimensioning, Energie-Nederland workshop on pay-as-cleared, planning to 2028]. https://tennet-drupal.s3.eu-central-1.amazonaws.com/default/2026-11/Website%20Klankbordgroep%2018-11.pdf (accessed 4 December 2026)

TenneT. (2026h). *Documenten Technische Klankbordsessie 27 augustus 2026* [Technical sounding board, session 1 (kick-off): minutes, TenneT/EZK slides, stakeholder inputs; accessed 13 December 2026]. https://tennet-drupal.s3.eu-central-1.amazonaws.com/default/2026-09/Documenten%20Technische%20Klankbordsessie%20270826.zip

TenneT. (2026i). *Slides, notulen en voorbereiding TKBS 2 (17 september 2026)* [Technical sounding board, session 2: minutes, slides, availability monitoring, CO2 criteria, payback obligation; accessed 13 December 2026]. https://tennet-drupal.s3.eu-central-1.amazonaws.com/default/2026-10/Slides%2C%20notulen%20en%20voorbereiding%20TKBS%202.zip

TenneT. (2026j). *Notulen, slides, vraagstukken ter voorbereiding TKBS 3 (8 oktober 2026)* [Technical sounding board, session 3: minutes, slides, contract duration, IPC/derogation homework, Elia design notes; accessed 13 December 2026]. https://tennet-drupal.s3.eu-central-1.amazonaws.com/default/2026-11/Notulen%2C%20slides%2C%20vraagstukken%20ter%20voorbereiding%20TKBS%203.zip

TenneT. (2026k). *Klankbordgroep Capaciteitsmechanisme 29 oktober 2026* [Technical sounding board, session 4 (December 2026 upload): minutes, slides, de-rating and cross-border participation homework; accessed 13 December 2026]. https://tennet-drupal.s3.eu-central-1.amazonaws.com/default/2026-12/20261029%20Klankbordgroep%20Capaciteitsmechanisme.zip

Tindemans, S. H., Woolf, M., & Strbac, G. (2019). *Capacity Value of Interconnection Between Two Systems* [2019 IEEE Power & Energy Society General Meeting, `arXiv:1811.03131`]. https://arxiv.org/abs/1811.03131

TNO. (2026). *Flexibiliteitsrelevante assetbase van het Nederlandse bedrijfsleven* [TNO-2026-18185, 1 October 2026]. https://publications.tno.nl/publication/34646828/8KUunOcm/TNO-2026-18185.pdf

Tselentis, N., Macdonald, R., Palone, M., & Deka, D. (2026, December 4). *Delay-aware data center investments under flexible interconnections* [arXiv:2612.07601v1, PDF pp. 5-6, Tables II-III: unserved compute opportunity cost USD 8 M/MW-yr (~USD 913/MWh, sensitivity USD 114-1,712/MWh) for annual delayed energization; USD 183/MWh for four-hour deferral]. https://arxiv.org/abs/2612.07601

Tweede Kamer. (2026). *Motie van de leden Van Oosterhout en Kathmann* [Kamerstuk 29023 nr. 739, case 2026Z22981, held]. https://zoek.officielebekendmakingen.nl/kst-29023-739.html

Wilson, J. F. (2020). *Over-procurement of capacity in PJM* [Report prepared for the Sierra Club and the Natural Resources Defense Council, February 2020]. https://sierraclub.org/sites/www.sierraclub.org/files/blog/Wilson%20Overprocurement%20of%20Capacity%20in%20PJM.PDF (accessed 1 December 2026)

\endgroup

\appendix

# Full assumption register

This appendix lists every input of the study with its status, using the four labels of Section \ref{assumption-register}: Sourced, Derived, Fitted and Working. Working assumptions have no public value. Each one is swept, and the sweep is given. The data-centre model's register is Table \ref{tab:assumptions} in Chapter 3. Its full version, with the detailed source of each value, is `results/dc_demand_assumptions.csv`. The tables below cover the other steps.

## Volume and adequacy

| Input | Value | Status | Source or reason | Sweep |
|-----------------------------|---------------------|----------|-------------------------------|----------|
| MVZ data-centre level, 2025 | 8.5 TWh | Sourced | TenneT (2026b) | |
| MVZ high and low, 2030 | 20.0 and 15.9 TWh | Sourced | TenneT (2026b) | |
| Only-NL Dutch need, 2030 high | 3.7 GW | Sourced | TenneT (2026a) | |
| Coordinated Dutch need, 2030 high | 0.4 GW, with 12.8 GW abroad | Sourced | TenneT (2026a) | |
| LOLE, 2030 high and low | 10.8 and 7.2 h | Sourced | TenneT (2026a, 2026c) | |
| ICT share of "Datacenters \& ICT" growth | 0% | Working | No public split (checked 2 December 2026) | 25% |
| Delivery-year weights | 0.25 for 2029, 0.75 for 2030 | Working | Delivery from the last quarter of 2029 | |
| Only-NL need, delivery year | 3.64 GW | Derived | Appendix \ref{delivery-year-values} | |

Table: Register of the volume and adequacy inputs. \label{tab:regvol}

## Supply curve and procurement

| Input | Value | Status | Source or reason | Sweep |
|------------------|-----------------------|------|---------------------------|-------------------------|
| New OCGT investment cost | 536 EUR/kW | Sourced | ENTSO-E (2025) | |
| New OCGT fixed operation and maintenance | 22.4 EUR/kW a year | Sourced | ENTSO-E (2025) | |
| WACC and economic life | 6.17%, 25 years | Sourced | ENTSO-E (2025) | |
| Gross CONE | 65.0 kEUR/MW a year | Derived | Annuity plus fixed cost | |
| Forced outage rate of new OCGT | 8.2% | Sourced | Elia (2024) | |
| Energy-market rent of new OCGT | 15% of gross CONE | Working | No Dutch value | 0%, 40% |
| Net CONE | 60.2 kEUR/MW a year | Derived | Equation \ref{eq:cone} | |
| Fixed cost of demand response | 13 kEUR/MW a year | Sourced | Elia (2024) | |
| Fixed cost of existing gas | 20 to 39 kEUR/MW a year | Sourced | Elia (2024) | |
| Energy-market share, existing units | 50% | Working | Jointly swept with TenneT `EVA - Detailed` fixed costs (39.7–67.1 kEUR/MW/yr) | 50% (low) to 70–100% (central) |
| Energy-market share, closing gas | 25% | Working | Jointly swept with TenneT `EVA - Detailed` fixed costs (39.7–67.1 kEUR/MW/yr) | 0% to 50% |
| Closing gas available on contract | All 2.9 GW derated | Working | MVZ fleet change 2025 to 2030 | 0%, 50% |
| Derating factors | MVZ shortage contributions | Derived | TenneT (2026b) | Elia-style |
| Sloped curve width | 0.5 GW either side | Working | Belgian design, Dutch width not set | 0.25, 1 GW |
| Pricing rule | Pay-as-bid with IPC and exemption | Sourced | TenneT (2026f) | Pay-as-clear reference, endogenous payback |
| Share bought at Y-1, 2029-30 | 100% (30% mothballing, 1-yr non-bankable) | 100% sourced, rest working assumption | TenneT (2026f) for the 100% | Multi-year backstop, 75-90% Y-4, XB MEC 1.5-3.7 GW |
| Intermediate price cap (IPC) | 30 kEUR/MW a year | Working | Belgian selected bids under the cap averaged 25.4 (Elia, 2025a) | 25 |
| Bids under pay-as-bid | Cost-based to shaded to the expected clearing price | Working | No Dutch auction yet | Both ends reported |
| Payback strike price | 500 EUR/MWh | Working | No public value | 300, 1,000, endogenous pass-through, 6.8 infra-cap hours |
| Day-ahead price cap | 4,000 EUR/MWh | Sourced | ACER Decision 02/2026 (2026); ENTSO-E (2022) SDAC cap | 6,500 EUR/MWh (MVZ p. 85) |
| Hours at the price cap | 4 a year | Derived | Reliability standard | |
| Global price cap | 1.5 times net CONE | Sourced | Upper end of the range in Guidehouse and Frontier Economics (2026), global cap in TenneT (2026f) | 1.25 times |
| Cap on existing units | none | Working | Belgian intermediate cap as model | 25, 30 kEUR/MW |
| VoLL | 68,887 EUR/MWh | Sourced | ACM, cited in Guidehouse and Frontier Economics (2026) | 30, 50, 100 kEUR/MWh |
| Mothball rate before T-1 | 30% of uncontracted / retiring units | Working | Symmetric across Y-1 and Y-4/Y-1 | 0%, 60% |

Table: Register of the supply-curve and procurement inputs. \label{tab:regsupply}

## Allocation and the headline

| Input | Value | Status | Source or reason | Sweep |
|---------------------------|----------------------|---------|-------------------|-----------------------|
| Number of households | 8,474,674 | Sourced | CBS (2026b), 1 January 2026 | |
| Household use (2030 base, HP inside, EV outside) | 22.8 TWh | Sourced | PBL KEV 2026 (p. 107; 82 [72–92] PJ) | |
| Household share of heat-pump demand | 70% | Working | No public split | 50%, 90% |
| Home-charged share of EV demand | 60% | Working | No public split | 40%, 80% |
| Industry and energy demand, 2030 high | 52.2 TWh, flat | Sourced | TenneT (2026b) | |
| Thermal unit size for the outage spread | 400 MW | Working | Typical unit size | spread times 3 |
| Thermal forced outage rate | 6% | Sourced | ENTSO-E (2025) | |
| Share of cost on the scarcest hours | 90% | Sourced | TenneT (2026f), at least 90% | 100% |
| Proxy for the scarcest hours | R2 combined | Working | No price series for 2029-30 | Top 100 and 500 combined hours, R3 |
| R3 window weights | 0 / 0.31 / 0.48 / 0.65 / 1.00 | Sourced (draft) | ACM 8 October 2026 draft tariff weights | linear, steep, peak only |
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

## The over-forecast part per household

The over-forecast part is the over-forecast cost times the household share, per household:
\begin{equation*}
\mathrm{EUR}_{\mathrm{over\text{-}forecast}} = \frac{\big(C_H - \overline{C_i}\big)\, S_{\mathrm{hh}}}{N_{\mathrm{hh}}},
\end{equation*}
with $\overline{C_i}$ the mean over draws of the cost of each draw's own need. Each part, $a$, $b$ or $c$, replaces $C_H - \overline{C_i}$ by the mean of its term in Equation \ref{eq:split}.

# Sensitivity tables

## Demand sweeps

| Sweep | 2030 P50 | Delivery year P50 | 2035 P50 | 2035 P10 to P90 |
|-----------------------------------------|-------------|-----------------|-------------|---------------|
| Base | 9.4 | 9.2 | 10.0 | 7.7 to 12.1 |
| Existing fleet flat at its 2025 load | 7.5 | 7.3 | 7.7 | 7.0 to 8.6 |
| Existing fleet ramps at 6% in year one | 8.7 | 8.5 | 9.5 | 7.7 to 10.9 |
| Existing fleet ramps at 20% in year one | 9.7 | 9.6 | 10.1 | 7.7 to 12.8 |
| Unused pool 2.1 GW | 10.4 | 10.1 | 12.6 | 11.4 to 13.8 |
| Contracted capacity 4 GW in 2026 (base utilisation) | 10.6 | 10.3 | 13.3 | 11.9 to 14.8 |
| Contracted capacity 4 GW in 2026 + 36–51% used share | 9.9 | 9.7 | 12.1 | 10.8 to 13.5 |
| Outside queue connects after 2 years | 23.7 | 22.7 | 27.0 | 20.4 to 35.1 |
| Outside queue connects after 3 years | 19.7 | 18.5 | 25.9 | 19.4 to 33.7 |
| Outside queue connects after 4 years | 15.2 | 14.2 | 24.6 | 18.5 to 32.2 |
| Outside queue connects after 5 years | 11.9 | 11.2 | 23.5 | 17.6 to 30.9 |
| Outside queue connects after 6 years | 10.0 | 9.6 | 22.0 | 16.5 to 28.9 |
| Data-centre share in congested areas 50% | 9.4 | 9.2 | 10.0 | 7.6 to 12.1 |
| Data-centre share in congested areas 70% | 9.9 | 9.7 | 10.8 | 8.3 to 13.1 |
| Open queue at the net 2022 to 2026 rate | 9.4 | 9.2 | 10.1 | 7.7 to 12.2 |
| Open queue at the gross 2022 to 2026 rate | 9.4 | 9.2 | 10.6 | 8.2 to 12.8 |
| Realistic-chance cut fixed at 0.15 | 9.1 | 8.9 | 9.7 | 7.4 to 11.6 |
| Realistic-chance cut fixed at 0.35 | 9.6 | 9.4 | 10.3 | 7.9 to 12.3 |
| Decay fixed at 4% a year | 9.4 | 9.2 | 10.2 | 7.8 to 12.3 |
| Decay fixed at 8% a year | 9.4 | 9.2 | 10.0 | 7.7 to 12.0 |
| Decay fixed at 12% a year | 9.3 | 9.1 | 9.9 | 7.6 to 11.8 |
| Utilisation fixed at 0.44 | 7.3 | 7.1 | 7.5 | 6.9 to 8.4 |
| Utilisation fixed at 0.80 | 10.5 | 10.3 | 12.1 | 10.9 to 13.2 |
| Queue of 11.6 GW (TenneT only) | 9.4 | 9.2 | 10.0 | 7.7 to 12.1 |
| Beta spread a + b = 1 | 9.5 | 9.3 | 10.2 | 7.8 to 12.2 |
| Beta spread a + b = 8 | 9.2 | 9.0 | 9.8 | 7.5 to 11.8 |
| Clean-up target 56% | 9.3 | 9.1 | 9.9 | 7.6 to 11.9 |
| Relief years 2 years later | 9.4 | 9.2 | 9.8 | 7.5 to 11.7 |
| No time-bound headroom for data centres | 7.6 | 7.5 | 8.6 | 6.5 to 10.3 |
| All time-bound headroom to data centres | 10.9 | 10.6 | 11.4 | 8.8 to 14.1 |
| No Noord-Holland permit cap | 9.4 | 9.2 | 10.0 | 7.7 to 12.1 |
| Hyperscale location rule blocks 25% | 9.4 | 9.2 | 10.0 | 7.7 to 12.1 |
| New sites ramp over 2 years | 9.4 | 9.3 | 10.1 | 7.8 to 12.3 |
| New sites ramp over 5 years | 8.7 | 8.5 | 9.9 | 7.6 to 11.9 |
| Blocks of 100 MW | 9.2 | 9.0 | 9.9 | 7.5 to 12.0 |

Table: All demand sweeps. TWh per year, one input changed at a time, 10,000 draws. Source: own model, `results/dc_demand_sweeps.csv`. \label{tab:allsweeps}

## Cost by design and cap

| Case | Design | Cap | Cost for MVZ high | Mean own-need cost | Over-forecast cost | Price part (b + c) |
|---------------|--------------|----------|-------------|--------------|------------------|--------------|
| Coordinated | Sloped | none | 522 | 333 | 189 | 171 |
| Coordinated | Sloped | 30 | 451 | 332 | 119 | 100 |
| Coordinated | Sloped | 25 | 377 | 330 | 47 | 27 |
| Coordinated | Stepped | none | 514 | 318 | 196 | 176 |
| Coordinated | Stepped | 30 | 444 | 318 | 126 | 106 |
| Coordinated | Stepped | 25 | 370 | 318 | 52 | 32 |
| Coordinated | Pay-as-bid | none | 224 | 199 | 25 | 12 |
| Only NL | Sloped | none | 1,086 | 850 | 236 | 198 |
| Only NL | Sloped | 30 | 1,086 | 836 | 250 | 213 |
| Only NL | Sloped | 25 | 1,086 | 826 | 260 | 223 |
| Only NL | Stepped | none | 1,086 | 706 | 380 | 345 |
| Only NL | Stepped | 30 | 1,086 | 645 | 441 | 409 |
| Only NL | Stepped | 25 | 1,086 | 580 | 505 | 477 |
| Only NL | Pay-as-bid | none | 357 | 307 | 50 | 34 |

Table: Cost of buying for MVZ high by case, design and cap on existing units on the T-4 / dashboard pay-as-clear reference (where new OCGT is allowed). EUR M per year, 2,000 draws as on the dashboard. Caps in kEUR/MW a year. Source: own model. \label{tab:costgrid}

## Systemic cost tornado (2029-30 design direction)

| Assumption | Low setting (EUR M/yr) | High setting (EUR M/yr) |
|---------------------------------------------------------|---------------------|----------------------|
| Pricing & bid shading (cost PAB / pay-as-clear) | 224.1 | 514.4 |
| Closing gas viable (50% energy share) / Art. 22 older-gas proxy 0% ret. (social) | 343.0 | 542.1 |
| Sizing Y-1 volume to evidence vs MVZ high | 318.0 | 445.8 |
| Explicit Y-1 cross-border entry (MEC 0 / 3.7 GW) | 445.8 | 556.8 |
| Intermediate price cap IPC (25 / 30 kEUR/MW) | 373.8 | 445.8 |
| VoLL-sloped demand curve (vertical / 30 kEUR/MWh) | 445.8 | 478.3 |
| SDE++ support exclusion (Waste & RES CRM payment EUR 0) | 413.4 | 445.8 |
| Bid rule under shaded PAB (50% / 28% energy share) | 445.8 | 450.3 |
| DSR ERAA 0.85 split vs MVZ blended ratio | 444.2 | 445.8 |

Table: Systemic annual cost under the main 2029-30 design-direction and regulatory sensitivities, coordinated case, shaded pay-as-bid base of EUR 445.8 M/yr (IPC = 30 kEUR/MW/yr, default 50\% energy-market share, 30\% mothballing). Source: own model, `report/figures/tornado_values.csv`. \label{tab:tornado}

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

# Dutch gas plants and their owners

Table \ref{tab:plants} lists the Dutch gas plants used in the plant-level test of market power at T-1 (Section \ref{market-power-at-t-1}). Full URLs for each source are in results/v3\_gas\_plants\_ownership.csv. 'Confirmed' means the owner and the capacity are stated on the owner's own website or in its press release. 'Uncertain' means we found only a third-party listing, or the plant's current operating state is unclear. Enecogen is owned 50/50 by EP Netherlands and Eneco. We assign it to EP Netherlands in the main run.

| Plant | Owner | MW installed | Status | Source |
|-------------------------------|---------------|-------------|-------------|---------------------------|
| Claus C, Maasbracht | RWE | 1,304 | confirmed | RWE website |
| Magnum, Eemshaven | RWE | 1,410 | confirmed | RWE press release, 2 June 2022 |
| Moerdijk 1 and 2 | RWE | 774 | uncertain | RWE website |
| Swentibold, Geleen | RWE | 230 | confirmed | RWE website |
| Hemweg 9, Amsterdam | Vattenfall | 440 | confirmed | Vattenfall plant page |
| Diemen 33 and 34 | Vattenfall | 684 | confirmed | Vattenfall plant page |
| Velsen | Vattenfall | 725 | confirmed | Vattenfall plant page |
| Maxima, Lelystad | Engie | 880 | uncertain | Global Energy Monitor (third party) |
| Eemscentrale EC3 to EC7 | Engie | 1,798 | uncertain | Open Power System Data, 2020 |
| Eemscentrale EC20 | Engie | 131 | uncertain | Global Energy Monitor (third party) |
| Sloe, Vlissingen | EP Netherlands | 870 | confirmed | EP Power Europe website |
| Rijnmond, Rotterdam | EP Netherlands | 800 | confirmed | EP Power Europe website |
| MaasStroom, Rotterdam | EP Netherlands | 426 | confirmed | EP Power Europe website |
| Enecogen, Europoort (50/50 EP and Eneco) | EP Netherlands | 910 | confirmed | Eneco website |
| Lage Weide and Merwedekanaal, Utrecht | Eneco | 492 | uncertain | OpenInfraMap (third party) |
| Leiden | Uniper | 85 | confirmed | Uniper website |
| Rotterdam Capelle | Uniper | 264 | confirmed | Uniper website |
| The Hague | Uniper | 107 | confirmed | Uniper website |
| Maasvlakte Leftbank | Uniper | 70 | confirmed | Uniper website |
| Elsta, Hoek | Elsta (AES, Dow) | 460 | uncertain | Global Energy Monitor (third party) |
| Delesto, Farmsum | Delesto (Nouryon) | 530 | uncertain | OpenInfraMap (third party) |
| Small CHP units (Essent list, 2020) | Other | 251 | uncertain | Open Power System Data, 2020 |
| Bergum CB10 and CB20 | Other | 144 | uncertain | Open Power System Data, 2020 |
| Almere and Purmerend CHP | Other | 184 | uncertain | Open Power System Data, 2020 |

Table: Dutch gas plants, owners and sources, as found on 1 December 2026. Source: results/v3\_gas\_plants\_ownership.csv. \label{tab:plants}

Ten plants are marked uncertain: Moerdijk 1 and 2 (RWE), Maxima, Eemscentrale EC3 to EC7 and EC20 (Engie), Lage Weide and Merwedekanaal (Eneco), Elsta, Delesto, the small Essent CHP units, Bergum and the Almere and Purmerend CHP units. For Engie's units we found no statement by Engie of their current state. We keep them in the range: assigned to Engie, an owner is pivotal at T-1 in 1.9% of coordinated draws, and with them removed in 5.8%.

# Guide to the dashboard

The dashboard at \url{https://nl-capacity-mechanism.streamlit.app} shows the main results of this report on four pages. It has two reading modes. *Plain-English Story* needs no background and explains every term. *Technical Deep-Dive* uses the terms of this report and adds the method notes. Both modes show the same numbers. The dashboard gives costs for the whole country and shares of the total, and leaves the euro amounts per household to this report. It reads only the files in `results/`. Figures \ref{fig:dash0} to \ref{fig:dash3} show the top of each page in Technical mode.

The repository also keeps an earlier, more detailed version with seven pages, in \path{app/streamlit_app_v1.py}.

\begin{figure}[H]
\centering
\includegraphics[width=\textwidth,height=0.8\textheight,keepaspectratio]{figures/dashboard/0_story.png}
\caption[Dashboard: Executive Story]{The Executive Story page gives the main results in four steps: when the coordinated need starts, what the auction costs, who pays, and what a shortage-only contract would be worth. Source: dashboard, Technical mode, default view, top of the page.}
\label{fig:dash0}
\end{figure}

\begin{figure}[H]
\centering
\includegraphics[width=\textwidth,height=0.8\textheight,keepaspectratio]{figures/dashboard/1_auction_lab.png}
\caption[Dashboard: Auction Lab]{The Auction Lab page lets the reader choose the case, the pricing rule, the bids and the contract length, and shows the cost, the capacity still missing, the supply curve and what would change the cost most. Source: dashboard, Technical mode, default view, top of the page.}
\label{fig:dash1}
\end{figure}

\begin{figure}[H]
\centering
\includegraphics[width=\textwidth,height=0.8\textheight,keepaspectratio]{figures/dashboard/2_demand_grid.png}
\caption[Dashboard: Demand and Grid Reality]{The Demand and Grid Reality page shows data-centre demand against the trigger band, when the tightest hours fall, and the Dutch trade balance and import room. Source: dashboard, Technical mode, default view, top of the page.}
\label{fig:dash2}
\end{figure}

\begin{figure}[H]
\centering
\includegraphics[width=\textwidth,height=0.8\textheight,keepaspectratio]{figures/dashboard/3_fairness_flex.png}
\caption[Dashboard: Fairness and Flex Contracts]{The Fairness and Flex Contracts page shows the cost shares under each rule, how much of the household savings fixed time windows keep, and the break-even value of switching off computing. Source: dashboard, Technical mode, default view, top of the page.}
\label{fig:dash3}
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
| `app_v2/` | Streamlit dashboard: four pages, two reading modes (started by `app/streamlit_app.py`) |
| `app/streamlit_app_v1.py`, `app/views/` | Earlier seven-page dashboard |
| `tests/` | Automated test suite (over 600 tests) |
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

The tests fall into four groups. The demand tests check the CBS 2025 value, the Beta calibration against TenneT's clean-up, the fit to CBS growth, that a fixed seed reproduces the draws, and that demand responds in the right direction to each input. The adequacy tests check the MVZ inputs, that LOLE falls as capacity is added, that storage never creates energy, and the identity between flat load and firm capacity. The cost tests check the exact cost split, the newsvendor closed form, that pay-as-bid never costs more than pay-as-clear, that not knowing the draw never lowers the two-stage cost (the uncertainty part is never negative), that a split across the step to new build can cost less than one auction with perfect foresight (segmentation), and that threshold X matches the coordinated need. The allocation and dashboard tests check that shares sum to one, that R3 keeps large users on R2 combined, the VAT factor, and that every dashboard page renders. A number-trace test reads a registry of every headline number in the brief, the README and the dashboard Overview (\path{tests/numbers.yaml}), checks each against its results file, and checks that each appears in the documents as registered.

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

# Data sources in detail

This appendix describes each source of Table \ref{tab:sources}: what it is, which version we used and what we take from it.

## TenneT MVZ 2026 and its correction

MVZ 2026 is TenneT's yearly adequacy monitor. The report describes the method and the scenarios. The dataset zip that accompanies it holds the numbers we use: electricity demand by sector, scenario and target year, installed capacity by technology, battery power and energy, demand response, LOLE and EENS per weather year, the missing capacity in each scenario, and net imports during shortage hours (TenneT, 2026a, 2026b). We extract these tables into `data/processed/mvz2026_*.csv` with a committed script. TenneT states no reuse licence for the data, so we do not commit the extracts.

On 9 October 2026 TenneT published a corrigendum. It corrected an error in the curtailment-sharing step of the European model and replaced the LOLE and EENS for 2028, 2033 and 2035. The 2030 results are unchanged. In the high scenario LOLE is now 2.8, 10.8, 21.8 and 32.4 hours in 2028, 2030, 2033 and 2035 (TenneT, 2026c). The corrigendum re-ran only the European variant. The run in which only the Netherlands adds capacity for 2035 still uses the uncorrected start point. We use the 2030 runs only. Appendix \ref{the-october-2026-mvz-correction} describes the correction and how we handled it.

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

ACM's change order of 21 July 2026 sets out the time windows of the future small-user network tariff as a matrix of month by hour, with five windows W1 to W5 (ACM, 2026a). We digitised the matrix (Figure \ref{fig:windows}) and commit it. ACM's 8 October 2026 draft sets relative window weights of 0 / 0.31 / 0.48 / 0.65 / 1.00, which we use as the R3 base and sweep against steep and peak-only alternatives (Section 4.8). The grid operators' annex to their tariff proposal gives the share of kWh in each window for the standard household profiles (Netbeheer Nederland, 2026c). We use it as a check on our household profile.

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

The map does not split the queue by type of user. The national data-centre queue is about 15 GW, close to a third of the requested demand capacity (NOS, 2026, reporting figures from the grid operators). Against the total demand queue of 34.2 GW at TenneT and 10.0 GW at the regional operators, that gives a data-centre share of 15 divided by 44.2, or 34%. We apply this share to each congested area as a base and sweep higher shares (Section 4.2). That leaves about 12.3 GW of data-centre requests outside the seven areas, mostly in regional queues that are also congested.

Three further queue inputs come from TenneT and Netbeheer Nederland. TenneT's 2025 time-bound transport rights round in the seven areas offered about 2.4 GW of non-firm headroom, of which about two thirds went to batteries. The 2025 queue clean-up removed 37 GW of demand requests and left 35.0 GW at the end of 2025 (Solar Magazine, 2025, Netbeheer Nederland, 2026e). And TenneT's own congestion study for Noord-Holland reports 2,100 MW of capacity that is contracted at TenneT but not yet in service, mostly for data centres (TenneT, 2025b). We use this last figure in the sensitivity on the existing fleet's unused contracted capacity.

## Data-centre utilisation

Ember reports that European data centres used 44% of their nominal grid capacity in 2024, citing IEA and McKinsey estimates (Ember, 2025). We use 44% as the lower bound of the utilisation that new sites reach at full ramp, and as a check on the existing fleet. At 44%, the 2025 average load of 647 MW implies about 1.47 GW of contracted capacity, of which about 0.82 GW is unused. That check falls inside the base range of 0.5 to 1.2 GW for the unused pool, which comes from the author's earlier screening study.

## Definitions: what MVZ counts as a data centre

MVZ 2026 uses the category "Datacenters & ICT". The Netbeheer Nederland scenario report that MVZ draws on gives that category 8.5 TWh in 2025 (Netbeheer Nederland, 2026a). CBS counts 5.664 TWh for data centres in the same year. The two numbers measure different things. The MVZ category includes ICT use outside data centres, and its 2025 value is a scenario value rather than a measurement. No public source splits the MVZ category into data centres and other ICT. On 2 December 2026 we checked the two TenneT sources most likely to hold a split. The MVZ 2026 dataset (TenneT, 2026b, published 10 June 2026) is the 0.22 MB ZIP file that TenneT lists as "Dataset PowerBI dashboard - Monitor Voorzieningszekerheid 2026". Our copy has the same size (234,337 bytes). It has one demand line, "Datacenters", for each scenario and year, with no separate ICT line. The note explaining the differences between MVZ 2026 and ERAA 2025 (TenneT, 2026e, 14 October 2026) does not define or split the category. The label "Datacenters & ICT" comes from the Netbeheer Nederland scenario report, which uses the same values. We therefore keep the ICT share as a sweep of 0% and 25%.

This difference forces a choice of comparison basis. On the **level basis**, the model's total data-centre use in a year is compared with MVZ's level in the same year. On the **growth basis**, the model's growth since 2025 is compared with MVZ's growth since its own 2025 value. The level basis mixes the definitional gap of 2.8 TWh in 2025 into every later year. The growth basis removes it, on the assumption that the definitional gap stays constant. We use the growth basis as the primary comparison and show the level basis as a check. On the growth basis we also attribute all growth in the MVZ category to data centres. That is the conservative reading for our question, because it makes MVZ's data-centre growth as large as it can be. A sweep assigns 25% of the category's growth to ICT outside data centres (Section 4.3).

# The data-centre demand model in detail

This appendix gives the four parts of the demand model of Section \ref{data-centre-demand-model}.

## The existing fleet and its unused contracted capacity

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

## Queue blocks and their build chance

The queue of 15 GW is split into blocks of 50 MW. Each block belongs either to one of the seven congested areas or to the rest of the country. The number of blocks in each congested area follows its TenneT demand queue times the data-centre share of 34%. The remaining MW sit outside the seven areas.

Each block has a build chance $p$, the probability that the project behind it is built if it gets a connection. We draw $p$ from a Beta distribution with shape parameters $a$ and $b$. Their sum $a + b$ sets how spread out the chances are. We fix it at 2, as in the earlier screening study, and sweep 1 and 8. The mean $m = a / (a + b)$ is fitted to TenneT's 2025 queue clean-up. In that clean-up TenneT removed 51.4% of queued demand MW as having no realistic economic chance (37 GW removed, 35.0 GW left at the end of 2025). We call the chance below which a request counts as unrealistic the realistic-chance cut $p^*$. The mean is then the value at which the Beta distribution puts 51.4% of its mass below $p^*$:
\begin{equation}
F_{\mathrm{Beta}}\big(p^* \mid m (a{+}b),\, (1{-}m)(a{+}b)\big) = 0.514.
\label{eq:beta}
\end{equation}
The cut itself has no public value. We draw it per draw from a uniform distribution between 0.15 and 0.35. At the middle value of 0.25 the fitted mean is 0.31 and the distribution is Beta(0.62, 1.38) (Figure \ref{fig:beta}). Each draw first samples $p^*$, solves Equation \ref{eq:beta} for the mean, and then samples a build chance for every block.

\begin{figure}[htbp]
\centering
\includegraphics[width=0.85\textwidth]{figures/fig_4_2_beta.png}
\caption[Build chance of a queued data-centre block]{Calibrating to TenneT's 2025 clean-up gives a build-chance distribution in which most queued MW have a low chance and a long tail has a high one. Probability density of the build chance of a 50 MW block, for three values of the realistic-chance cut. Shaded: the 51\% of MW below a 25\% chance at the middle cut. Source: own model, calibrated to the TenneT 2025 queue clean-up as reported by Solar Magazine (2025), and to the 35.0 GW left at the end of 2025 (Netbeheer Nederland, 2026e).}
\label{fig:beta}
\end{figure}

The build chance decays while a project waits. Customers move elsewhere and financing lapses. For each draw we sample a yearly decay $\delta_i$ from a uniform distribution between 4% and 12%. A block that connects in year $c$ after joining the queue in year $r$ is built if a uniform random number falls below its decayed chance:
\begin{equation}
\text{built} \iff \mathcal{U}(0,1) < p\, e^{-\delta_i (c - r)}.
\label{eq:built}
\end{equation}
The earlier screening model tested this structure on the AEP Ohio case, where 57% of requested data-centre MW left once a take-or-pay tariff applied. The test was out of sample. The AEP case was not used to fit the parameters.

## Connection timing

When a block can connect is the most important driver of demand before 2030. We use only sourced connection routes in the base case.

- **Congested areas.** A block in one of the seven areas connects firm in that area's relief year, between 2034 and 2036.
- **Time-bound headroom.** From 2028 a block in a congested area can connect earlier on non-firm, time-bound headroom. Each area's headroom equals its share of TenneT's 2025 round, less the two thirds taken by batteries. Across the seven areas this is about 820 MW. Blocks that would be built anyway take this headroom in random order until it is full.
- **Outside the seven areas.** The rest of the queue sits mostly in regional grids that are also congested, and no public source gives connection dates for it. We assume no connection date in the base case. A sweep lets these blocks connect after a lead time of 2 to 6 years (Chapter 5).
- **Noord-Holland.** New data-centre permits in Noord-Holland are capped at 550 MW. Blocks in that area are taken in random order until the cap is reached.

The base case therefore counts what we call visible routes: the existing fleet growing into its pool, time-bound headroom from 2028, and firm connections in the congested areas from 2034. It is a floor, not a forecast. Section 5.1 shows how much new load beyond the floor MVZ high would need.

## Utilisation, ramp and the closed queue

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

# Demand sweeps

This appendix gives the demand sweeps behind Section \ref{data-centre-demand-rq1}.

## Unused contracted capacity of the existing fleet

The base draws the existing fleet's unused pool between 0.5 and 1.2 GW. A TenneT study of Noord-Holland suggests that this region alone holds about 2.1 GW of contracted capacity that is not used (TenneT, 2025b). We swept the pool at 2.1 GW and at a national working value of 3.0 GW (Figure \ref{fig:pool}, Table \ref{tab:pool}).

\begin{figure}[htbp]
\centering
\includegraphics[width=0.85\textwidth]{figures/fig_5_3_pool.png}
\caption[Data-centre growth to 2030 for three sizes of the unused pool]{A larger unused pool raises 2030 growth, but no pool size brings any draw to MVZ low at the pace CBS measured. Average MW of growth from 2025 to 2030, median draw with P10 to P90. MVZ growth on the growth basis. Source: own model, TenneT (2025b, 2026b), CBS (2026a).}
\label{fig:pool}
\end{figure}

| Pool | Growth 2030 (MW) | Existing-fleet growth (MW) | X 2030, ICT 0% / 25% (MW) | X delivery year, ICT 0% / 25% (MW) | Only-NL need 2030 (GW) |
|-------------|-----------|------------------|------------------|------------------------|---------------|
| Base, 0.5 to 1.2 GW | 420 (200 to 560) | 220 | 490 / 160 | 450 / 140 | 2.81 |
| 2.1 GW | 540 (460 to 630) | 330 | 370 / 50 | 350 / 30 | 2.93 |
| 3.0 GW | 560 (480 to 650) | 350 | 360 / 30 | 330 / 20 | 2.94 |

Table: Pool sweep. Growth as median with P10 to P90. X and need at the median draw. Source: own model. \label{tab:pool}

A larger pool lifts median growth from 420 MW to 540 MW and 560 MW. It also narrows the spread, because the pool, not the utilisation, then limits growth. No draw at any pool size reaches MVZ low (840 MW of growth) or MVZ high (1,310 MW). The reason is the calibration. The fleet fills its pool at the pace CBS measured in 2025, 12% of the 2025 load in the first year. To reach MVZ low by 2030 from a 2.1 GW pool, the first-year growth would have to be 27.9%. From a 3.0 GW pool it would have to be 24.2%. MVZ high is reachable only from the 3.0 GW pool, at 51.7% in the first year. With the base pool, no pace of fill reaches MVZ low. A large pool therefore makes MVZ more plausible only if the fleet also fills it two to four times faster than it did in 2025.

The pool matters for threshold X. A larger pool leaves less room before the Dutch coordinated need returns: X at the median falls from 160 to 490 MW in the base to 30 to 360 MW at 3.0 GW. Even so, the coordinated need stays at zero in every draw at every pool size. Section 5.2 gives the reason.

## Other sweeps

Table \ref{tab:sweeps} lists the sweeps that move the 2030 median by more than 0.2 TWh. All others stay between 9.1 and 9.9 TWh. They include the realistic-chance cut, the decay rate, the Beta spread, the size of the queue, the open queue at both the net and gross rates, the Noord-Holland cap and later relief years.

| Sweep | 2030 P50 (TWh) |
|-----------------------------------------------------------------|-----------------------------------|
| Base | 9.4 |
| Utilisation fixed at 0.44 / 0.80 | 7.3 / 10.5 |
| No time-bound headroom for data centres / all of it | 7.6 / 10.9 |
| Existing fleet flat at its 2025 load | 7.5 |
| Existing fleet ramps at 6% in year one | 8.7 |
| New sites ramp over 5 years | 8.7 |
| Unused pool 2.1 GW | 10.4 |
| Queue outside the congested areas connects after 6 / 5 / 4 / 3 / 2 years | 10.0 / 11.9 / 15.2 / 19.7 / 23.7 |

Table: Demand sweeps with a material effect on 2030 use. One input changed at a time. Source: own model. \label{tab:sweeps}

Two inputs stand out besides lead time. Utilisation moves 2030 use by more than 3 TWh between its limits, because it scales both the existing fleet's target and every new site. Time-bound headroom moves it by 3.4 TWh between none and all. How TenneT allocates the remaining time-bound capacity between batteries and data centres therefore matters for the first delivery year.

# Procurement policies against the reference

This appendix gives the detail behind Section \ref{the-policies-against-the-reference}. Every policy here is compared with the reference of buying all of MVZ high at T-4, which is not CISAF-compliant.


Figure \ref{fig:policies} and Table \ref{tab:policies} give the expected cost of each policy against the reference of buying all of MVZ high at T-4. The reference is not compliant with the Commission's band, but it shows where the over-forecast cost comes from.

\begin{figure}[htbp]
\centering
\includegraphics[width=\textwidth]{figures/fig_5_9_policies.png}
\caption[Expected cost of the procurement policies]{Against the reference of buying all of MVZ high at T-4, which the Commission's band does not allow, buying for the evidence and topping up at T-1 saves about EUR 210 M a year in the coordinated case on our default bid rule (EUR 84 M on Belgian-calibrated bids), and it meets the standard in every draw. EUR M per year, 30\% of uncontracted units mothball before T-1. The shortfall value is the valuation of Equation \ref{eq:cshort}, not a payment. Source: own model.}
\label{fig:policies}
\end{figure}

| Policy | Coord., stepped | Coord., sloped | Only NL, stepped | Only NL, sloped |
|----------------------------------------------|--------------|-------------|--------------|--------------|
| Buy MVZ high at T-4 | 514 (100%) | 522 (100%) | 1,086 (100%) | 1,086 (100%) |
| MVZ high system, MVZ low's data-centre path, at T-4 | 331 (100%) | 504 (100%) | 1,055 (100%) | 1,055 (100%) |
| Single T-4 auction meeting the standard | 330 (100%) | 503 (100%) | 1,053 (100%) | 1,053 (100%) |
| P50 need at T-4, rest at T-1 | 321 (100%) | 330 (100%) | 604 (66%) | 893 (74%) |
| Newsvendor volume at T-4, no T-1 | 324 (91%) | 324 (93%) | 604 (73%) | 604 (73%) |
| Two-stage optimum | 313 (100%) | 313 (100%) | 603 (71%) | 603 (71%) |
| Two-stage optimum meeting the standard | 313 (100%) | 313 (100%) | 1,054 (100%) | 1,054 (100%) |
| Perfect foresight, one auction | 318 (100%) | 332 (100%) | 711 (100%) | 849 (100%) |

Table: Expected cost of procurement policies, with the share of draws that meet the reliability standard in brackets. EUR M per year. Source: own model, results/procurement\_policies\_review.csv. \label{tab:policies}

**Three parts of the saving.** We split the saving of the two-stage policy against buying MVZ high at T-4 into three parts. The *bias* part is the cost of buying for MVZ high instead of each draw's own need, both with perfect foresight in one auction. The *segmentation* part is what the two-stage design saves when the need is known: each draw chooses its own best T-4 volume and tops up at T-1, against buying its need in one auction. It arises because units bought at T-1 do not set the T-4 price. The *uncertainty* part is the two-stage cost under uncertainty less that two-stage cost with perfect foresight. It cannot be negative, because the single T-4 volume chosen under uncertainty is one of the choices open to each draw with perfect foresight (\path{tests/test_phase4.py}). The saving equals bias plus segmentation less uncertainty. Table \ref{tab:decomp} gives the parts.

| EUR M a year | Coord., stepped | Coord., sloped | Only NL, stepped | Only NL, sloped |
|--------------------------------------------------|------------|------------|-------------|------------|
| Bias: MVZ high instead of the draws | 196 | 189 | 375 | 237 |
| Segmentation: split of the same purchase | 13 | 25 | 0 | 138 |
| Uncertainty: two-stage cost of not knowing the draw | 4 | 2 | 343 | 342 |
| of which the price step at the end of the fleet (knife-edge) | 0 | 0 | 329 | 329 |
| of which the remainder | 4 | 2 | 13 | 13 |
| Saving at equal reliability | 205 | 212 | 32 | 32 |

Table: The saving of the two-stage policy against buying MVZ high at T-4, in three parts, at equal reliability. Uncertainty is shown against the two-stage policy that meets the standard in every draw, and the perfect-foresight benchmark also meets it in every draw. The price step is the price part of the uncertainty in draws whose own need lies below the end of the fleet (17.26 GW) while the T-4 auction under uncertainty clears above it. Mothball rate 30\%. Source: own model, results/v3\_value\_of\_information.csv. \label{tab:decomp}

Table \ref{tab:voi} repeats the split for the three mothball rates under the sloped design.

| Mothball rate | Coord.: bias | Coord.: segmentation | Coord.: uncertainty | Coord.: saving | Only NL: bias | Only NL: segmentation | Only NL: uncertainty (price step) | Only NL: saving |
|---------|--------|-------------|------------|---------|--------|-------------|--------------------|---------|
| 0% | 189 | 26 | 0 | 215 | 237 | 138 | 343 (329) | 32 |
| 30% | 189 | 25 | 2 | 212 | 237 | 138 | 342 (329) | 32 |
| 60% | 189 | 18 | 1 | 207 | 237 | 137 | 342 (329) | 32 |

Table: The three parts of the saving at equal reliability for each mothball rate, sloped design, default bid rule. EUR M a year. A higher mothball rate leaves less existing capacity for T-1, so the split is worth less. Source: own model, results/v3\_value\_of\_information.csv. \label{tab:voi}

**Coordinated case.** Bias drives the saving. Buying for MVZ high instead of the draws costs EUR 189 M a year under the sloped design and EUR 196 M under stepped supply. The two-stage policy recovers almost all of it, because existing units left uncontracted at T-4 can top up at T-1. Not knowing the draw then costs close to nothing. The split itself is worth EUR 13 M under stepped supply and EUR 25 M under the sloped design. That part assumes competitive bids at T-1, which Chapter 7 tests against pivotal suppliers. With every MW paid one price, so that the split adds nothing, the saving is still EUR 195 M (stepped) and EUR 203 M (sloped). The over-forecast cost and the two-stage saving are therefore the same money. The lever is to buy for the evidence and to top up at T-1. The T-1 stage is insurance against our own demand model being too low, not a separate saving. Under the sloped design the T-1 stage is what makes the lever work: a single T-4 auction that meets the standard in every draw saves only EUR 19 M, because the slope of the demand curve pushes it into closing gas.

**Both ends of the bid rule.** With Belgian-calibrated bids the bias part is EUR 52 M, the segmentation part EUR 32 M, and the saving at equal reliability EUR 84 M under the sloped design (EUR 80 M under stepped supply). In the only-NL case the saving at equal reliability is EUR 32 M at both ends. The optimal T-4 target is 85% to 87% of the MVZ high volume in the coordinated case, inside the Commission's band. In the only-NL case it is 94% to 96%, above the band, and Table \ref{tab:cisaf} gives the compliant version.

**Only-NL case.** In v2 we reported a saving of EUR 495 M. That figure is not a saving at equal reliability. The two-stage optimum that produces it meets the standard in only 71% of draws, with an expected shortfall of 16 MW, or 53 MW in the draws that fall short. The model accepts that shortfall because covering it means crossing the step to new build, which raises the price on about 17.3 GW from 34.8 to 60.2 kEUR/MW. The two-stage policy that meets the standard in every draw costs EUR 1,054 M, and a single T-4 auction that does so costs EUR 1,053 M. The saving at equal reliability is EUR 32 M under both designs.

**The only-NL uncertainty part is the knife-edge.** The uncertainty part of EUR 342 M is not a general value of information. EUR 329 M of it is the price step. In 74% of draws the draw's own need lies below the end of the existing and closing fleet at 17.26 GW. With perfect foresight such a draw stays below the step and pays existing bids. Under uncertainty the T-4 auction that meets the standard in every draw must buy above the step, so net CONE sets the price on every MW. The remainder, EUR 13 M, is the usual cost of not knowing the draw. Section \ref{the-only-nl-knife-edge} shows how this depends on where the step lies.

## The only-NL knife-edge

The only-NL target sits against the end of the existing and closing fleet at 17.26 GW. Moving that step by 0.2 GW moves the share of draws in which the two-stage optimum meets the standard from 22% to 92%. With half or none of the closing gas available, the share falls to between 0% and 80%. In every variant the policies that meet the standard cost EUR 1,053 to 1,054 M. So the EUR 32 M at equal reliability does not depend on where the step lies, but any saving above it does.

**A warning.** The two-stage optimum is optimal for the model's own distribution. If that distribution is too low, the optimum is too low. With 500 MW of extra data-centre load beyond the draws, the only-NL two-stage optimum falls 0.41 GW short in every draw. An optimum fitted to one forecast must not replace the T-1 top-up rule that protects the standard. Every policy in Table \ref{tab:policies} except the newsvendor policy tops up at T-1 to each draw's need where it can.

# The cap and the closing units

*Tier: Conditional.* A cap of 25 kEUR/MW a year on existing units lies below the bid that keeps closing gas in the market, 34.8 kEUR/MW a year in the default. If closing units leave rather than accept the cap, MVZ high must be met by new build at net CONE, and buying for it costs EUR 891 M a year in the coordinated case instead of EUR 370 M under stepped supply. The Commission's target model for a market-wide mechanism allows bid caps only with a process through which a unit can justify an exception from the cap to the regulator on the basis of its own costs (European Commission, 2025, Annex I, criterion 9). Closing units would use that process. We therefore recompute the cap with closing units exempt, under pay-as-clear with vertical demand (Table \ref{tab:capexempt}, \path{src/checkpoint2_v3.py}).

| Design | Cap | Cost at MVZ high, default bids | Saving, default bids | Cost at MVZ high, Belgian-calibrated bids | Saving, Belgian-calibrated bids |
|-----------------------|-------|-----------------|-----------|-----------------------|------------------|
| No cap | none | 514 | 0 | 514 | 0 |
| Cap, closing units accept it | 25 | 370 | 145 | 370 | 145 |
| Cap, closing units accept it | 30 | 444 | 71 | 444 | 71 |
| Cap, closing units leave | 25 or 30 | 891 | $-376$ | 891 | $-376$ |
| Cap, closing units exempt (target model) | 25 or 30 | 514 | 0 | 514 | 0 |
| Hybrid: exempt units paid their own bid | 25 | 348 | 167 | 374 | 141 |
| Hybrid: exempt units paid their own bid | 30 | 348 | 167 | 446 | 69 |
| Hybrid: exempt units bid net CONE | 25 | 358 | 157 | 384 | 130 |
| Hybrid: exempt units bid net CONE | 30 | 358 | 157 | 456 | 58 |

Table: A cap on existing units with closing units exempt. Coordinated case, stepped supply with vertical demand, pay-as-clear. EUR M a year. Saving: against no cap, at MVZ high. A negative saving is a cost increase. Source: own model, results/v3\_cap\_exemption.csv. \label{tab:capexempt}

**With an exemption the cap saves nothing.** Under pay-as-clear the exempt closing-gas bid still sets the price at MVZ high in the coordinated case. So the cap saves nothing at MVZ high, at a cap of 25 or 30 and at both ends of the bid rule. Under the default rule the cap binds on no other unit, since the dearest existing gas bid is 21 kEUR/MW a year. At the Belgian end it trims the dearest existing bids, which lowers the cost of each draw's own need but not the cost at MVZ high. The coordinated over-forecast cost then rises, from EUR 56 M to EUR 166 M with a cap of 25.

**A design that works takes closing units out of price setting.** In a hybrid, exempt closing units are paid their own bid, outside the clearing price, and the other existing units are paid the highest accepted capped bid. This resembles the Belgian treatment of derogations, although in Belgium every unit is paid its own bid. In the coordinated case the hybrid lowers the cost of buying for MVZ high by EUR 167 M a year on our default rule, with a cap of 25 or 30. Under that rule the whole saving comes from taking closing units out of price setting, since the cap binds on no other unit. At the Belgian end it saves EUR 141 M with a cap of 25 and EUR 69 M with a cap of 30. Paid as bid and needed as a group, closing units have a reason to bid up towards the price of their alternative, new build at net CONE. If they bid net CONE, the saving falls to EUR 157 M on the default rule and to EUR 130 M or EUR 58 M at the Belgian end. Per household under R3 the hybrid saves 4.6 EUR a year on our default rule and 3.9 EUR at the Belgian end with a cap of 25, or 4.3 and 3.6 EUR if closing units bid net CONE. In the only-NL case it saves EUR 73 M.

**The hybrid does not fit the target model.** Criterion 14 of the Commission's target model says that in a market-wide mechanism support is paid according to the clearing price. The annex allows a separate clearing price only for resources that meet a flexibility requirement (footnote 7), not for closing units. A design outside the target model is not ruled out, but it would be assessed under section 4.8 of the CEEAG rather than through the faster route of the annex (European Commission, 2025, Annex I). The cabinet has said it will align the design with CISAF and has not published a pricing rule (Ministerie van Klimaat en Groene Groei, 2026b). Within the target model, therefore, a cap on existing units cuts the over-forecast cost only through units that do not set the price at MVZ high, and in our coordinated case those units do not move it. We drop the cap as a recommendation and list the hybrid as an option that needs a full state-aid assessment.

# Is the over-forecast cost insurance? {#app-insurance}

A system operator can fairly say that buying for MVZ high is insurance against a long cold spell with little wind. The cabinet itself calls the mechanism a "verzekeringsmaatregel", an insurance measure (Ministerie van Klimaat en Groene Groei, 2026a). This appendix works on the reference of buying all of MVZ high at T-4, which is not CISAF-compliant, because that is where the question arises. We answer with our own split of the over-forecast cost (Section \ref{the-over-forecast-cost-at-both-ends-of-the-bid-rule}). The reliability standard already covers such spells, because TenneT's LOLE is the average over 36 weather years. What buying for MVZ high adds is margin above the standard. What that margin costs is the extra capacity, parts $a$ and $b$ of Equation \ref{eq:split}: the extra MW at the old price and the price step on those MW, which they need because they are the marginal units.

*Tier: Conditional.* In the coordinated default the extra capacity costs EUR 27 M a year: EUR 18 M for the extra MW at the old price ($a$) and EUR 9 M for the price step on those MW ($b$). It buys on average 0.78 GW of firm capacity above each draw's need. To value that margin we fit LOLE as an exponential in added Dutch firm capacity to TenneT's own only-NL run for 2030: 10.8 hours with nothing added and 4.0 hours with 3.7 GW added, with the neighbours unchanged. This is a coupled-model response, not our single-node model. We take the two points that TenneT publishes for that run, LOLE with no added Dutch capacity and with the 3.7 GW that meets the standard, and interpolate between them on a log scale, so that each extra GW cuts LOLE by the same factor. On it the extra margin lowers Dutch LOLE from 4.0 to about 3.2 hours. A straight line through the same two points, so that each extra GW cuts the same number of hours, gives a fall to about 2.6 hours instead (results/v3\_insurance\_shape.csv). We keep the exponential shape because it values the extra margin less, which is the cautious choice for the argument below. The linear shape would make the extra margin worth more. The single-node model would give a fall to about 0.8 hours, because near the standard it is about eight times too steep (Section \ref{the-single-node-model-and-what-its-failure-means}), so we do not use it here.

Is that margin worth EUR 27 M? What it buys is the fall in expected unserved energy (EENS), valued at VoLL. Each added MW removes up to one MWh of unserved energy in every hour that is still short, so the first MW is worth about 4.0 hours times VoLL, 276 kEUR a year, and the last about 3.2 hours times VoLL, 224 kEUR. The fall in EENS is the sum over the added MW of LOLE at that volume. Counting only the shortage hours removed entirely, at an average depth, would miss that the hours still short become shallower, and would understate the value several times.

TenneT publishes no EENS for its only-NL run, so we bound the fall in EENS two ways. The upper bound integrates the exponential LOLE response over the added MW, $\int_0^{\Delta Q} 4\,e^{-kx}\,dx$. It is exact when every hour still short is at least as deep as the added MW, and an upper bound otherwise. The lower estimate uses TenneT's published ENS duration curve for 2030 in the high scenario, whose area is the 13.4 GWh of Table \ref{tab:corr}. We shave the curve to the standard, which takes 1.2 GW, and then by the extra MW of each draw. This counts the true depth of each hour. On that curve about two thirds of the standard's 4 hours are deeper than the extra MW, so the upper bound is not exact. The curve reaches the standard with less capacity than TenneT's coupled run needs, 1.2 GW against 3.7 GW, so on it LOLE falls faster and fewer hours remain to shave. That makes it the lower of the two.

**System view.** *Tier: Conditional.* In the coordinated default the extra 0.78 GW remove 2.6 to 2.8 GWh of unserved energy a year, worth EUR 176 to 194 M at VoLL, or 225 to 248 kEUR per MW. The extra capacity costs EUR 27 M, or 35 kEUR per MW, the price at MVZ high. With Belgian-calibrated bids it costs EUR 30 M for 0.86 GW against EUR 191 to 212 M. Under stepped supply it costs EUR 30 M for 0.88 GW against EUR 193 to 215 M at both ends of the bid rule. In all four the value is six to seven times the cost, at both ends of the value range (results/v3\_insurance.csv). It breaks even at a VoLL of about 10 to 11 kEUR/MWh. In this view $c$ does not count. It is a transfer between consumers and plant owners, not a resource the system uses up. So the extra capacity bought for MVZ high is fair insurance on TenneT's own LOLE response, and this supports the insurance argument for the extra capacity itself. It does not depend on which of the two bounds is right.

The multiple of six to seven is arithmetic, not a view on whether the 4-hour standard is right. It follows from the published VoLL of 68,887 EUR/MWh and from the auction cost of the extra MW, 35 kEUR per MW on our CONE-based supply curve. It is large because, with these inputs, net CONE over VoLL is about 0.9 hours, well below the 4-hour standard (Chapter 2). The government has still to set the standard formally, and VoLL and CONE are both uncertain (Table \ref{tab:cone}).

**The transfer.** The step paid on capacity that would have been bought anyway ($c$) is EUR 162 M a year in the coordinated default and EUR 22 M with Belgian-calibrated bids. It goes to units that would clear anyway, at the higher price that the extra volume sets. It buys no extra MW. It moves money from consumers to plant owners, so it is a question of who pays, not of reliability. For each euro of extra capacity it transfers EUR 6.0 to inframarginal capacity on our default rule and EUR 0.7 on the Belgian-calibrated rule. In a single pay-as-clear auction $a + b$ cannot be bought without $c$, which is why the T-4/T-1 split, an intermediate price cap on existing units and the CISAF band matter.

**Consumer view.** *Tier: Conditional.* Consumers pay $a + b + c$, the full over-forecast cost, for the extra MW. With default bids that is EUR 189 M under the sloped design against a value of EUR 176 to 194 M, and EUR 196 M under stepped supply against EUR 193 to 215 M. So it roughly breaks even. With Belgian-calibrated bids it is EUR 52 M against EUR 191 to 212 M under the sloped design, and EUR 56 M against EUR 193 to 215 M under stepped supply, so it passes clearly. Whether it passes for consumers depends on VoLL. The break-even VoLL, the full cost divided by the unserved energy removed, is 67 to 74 kEUR/MWh with default bids under the sloped design and 63 to 70 kEUR/MWh under stepped supply, against the published 68.9. With Belgian-calibrated bids it is 17 to 19 kEUR/MWh under the sloped design and 18 to 20 kEUR/MWh under stepped supply. In each range the lower value uses the upper bound on the unserved energy removed.

Table \ref{tab:vollsens} varies VoLL for both views. The system view passes at every VoLL tested. The consumer view passes at every VoLL with Belgian-calibrated bids, and with default bids only from about the published VoLL upwards.

| VoLL (kEUR/MWh) | System view, default bids | Consumer view, default bids | System view, Belgian-calibrated | Consumer view, Belgian-calibrated |
|--------------|-------------------|--------------------|-----------------------|------------------------|
| 30 | 2.8 to 3.1 | 0.40 to 0.45 | 2.8 to 3.1 | 1.6 to 1.8 |
| 50 | 4.7 to 5.2 | 0.67 to 0.74 | 4.6 to 5.1 | 2.7 to 3.0 |
| 68.9 (published) | 6.5 to 7.1 | 0.93 to 1.02 | 6.4 to 7.1 | 3.7 to 4.1 |
| 100 | 9.4 to 10.4 | 1.35 to 1.48 | 9.2 to 10.2 | 5.3 to 5.9 |

Table: Value of the unserved energy the extra capacity removes, divided by its cost, coordinated case, sloped design. System view: cost $a + b$. Consumer view: cost $a + b + c$, the full over-forecast cost in a single pay-as-clear auction. Each range runs from the lower to the upper estimate of the unserved energy removed. A value above 1 passes. Under stepped supply the system values are within 0.2 of these and the consumer values within 0.5. Source: own model, results/v3\_insurance\_voll.csv. \label{tab:vollsens}

# Anticipated objections

We gave the draft report, and nothing else, to a reviewer who had not worked on it and asked for the strongest objections. We list them here with our answers. Where we have no full answer, the objection also appears under the limitations.

1. **"Below MVZ in every draw holds by construction, because the queue outside the congested areas gets no connection date."** Partly fair. The demand result is labelled Conditional on the visible routes for that reason. We show what it would take to change it: MVZ low is reached in the median draw if the outside queue connects within about 4.5 years, and at least about 1,000 MW a year can connect (Section \ref{lead-time-outside-the-congested-areas}). The Robust result, the CBS trigger, does not use the demand model at all.
2. **"The over-forecast cost hinges on one step in an assumed supply curve."** Fair for the euro amount, which is why it is Exploratory. The step rule of Equation \ref{eq:steprule} is an exact accounting identity showing when the price share is large, independent of our bids. On the reference of buying all of MVZ high at T-4 the over-forecast cost runs from EUR 52 M with Belgian-calibrated bids to EUR 189 M on our default. Under the design direction for 2029-30 it is EUR 25 to 128 M, and on the CISAF-compliant baseline for later delivery years EUR 34 to 31 M. Across 300 supply curves the coordinated over-forecast cost runs from EUR 43 to 482 M, and the price part is more than half in 87% of them. The reviewer also asked for a Shapley attribution of the cost between data centres and other forecast errors. We have not done this, because only the data-centre forecast is varied (Limitation 4).
3. **"Nobody has said that TenneT will buy for MVZ high."** True. The cabinet's letter names no volume rule (Ministerie van Klimaat en Groene Groei, 2026a). We use MVZ high because it is the scenario in which TenneT reports the Dutch need. Every cost in this study is therefore a statement of the form "if the volume follows MVZ high". The volume and trigger results do not depend on it.
4. **"The identity ignores curtailment sharing, derating and negative needs."** Section \ref{the-identity} now proves the identity for NTC and flow-based coupling and checks it in a toy model. Load-proportional curtailment sharing changes the Dutch share of a shared shortfall by about 3% for 0.5 GW. Derating is a separate step. Needs below zero are floored at zero in Equations \ref{eq:onlynl} and \ref{eq:coord}.
5. **"The coordinated default leans on 12.8 GW of new capacity abroad."** It does, and we report both runs. Under the 1-year Y-1 design direction without cross-border relief, the only-NL run raises the household auction bill from 7.1 to 14.4 EUR (16.4 clear) to 8.9 to 16.1 EUR (47.2 clear) and leaves 1.64 GW unserved (which disappears once explicit Y-1 cross-border entry reaches 2.5 GW), which is why we ask which run sizes the first volume.
6. **"A T-1 auction invites market power."** Correct, and more so under the design direction, which buys the whole volume for 2029-30 at Y-1. The largest owner is then pivotal in every draw, and the IPC is what bounds the mark-up, to EUR 16 to 53 M above cost-based bids (Section \ref{dd-results}). Section \ref{market-power-at-t-1} tests the design for later delivery years with plant-level ownership. On the compliant baseline the objection has force: with the top-up sized to MVZ high an owner is pivotal at T-1 in 20% to 80% of coordinated draws. Sized to the evidence, in at most 8%. Market power therefore strengthens the case for sizing the top-up to the evidence, and an offer obligation at T-1 is one option that would protect it.
7. **"Pay-as-bid is not compatible with the state-aid guidelines, and the cap would drive out closing units."** The pricing rule is still debated. Pay-as-bid is the published design direction (TenneT, 2026f), and pay-as-cleared is the CISAF fast-track design and the position argued by Energie-Nederland (TenneT, 2026k). We therefore compare them like for like on the same Y-1 volumes, IPC and exemption, without favouring either (Section \ref{dd-results}). The cap objection is correct under pay-as-clear at T-4. Without an exemption for closing units, a 25 kEUR cap raises the cost of MVZ high to EUR 891 M. With the exemption, the cap saves nothing in the coordinated case there (Section \ref{the-cap-and-the-closing-units}). Under pay-as-bid the IPC does save, because exempt units are paid their own bid and no longer set the price of others. An IPC of 25 instead of 30 cuts the cost with shaded bids by EUR 50 to 72 M. Section \ref{dd-results} also models explicit Y-1 cross-border entry under both the July derogation and the 18 November proposal.
8. **"Data centres are modelled as flat and inflexible, and allocation uses MVZ's 8.5 TWh base rather than CBS's 5.7 TWh."** Flat load is the conservative case for the identity, since it needs the most firm capacity per MW. Data-centre flexibility would lower the need further. The allocation base is a known inconsistency, which we list under the limitations (Limitation 11).
9. **"The calibration pushes growth down."** The clean-up target now uses Netbeheer Nederland's own end-2025 figure, which raises the target from 49% to 51% and moves the 2030 median by less than 0.05 TWh. The demand back-test shows the model falls short of CBS, by 11% to 46% (mean 25.3%) across all 9 four-to-five-year pairs. Corrected for that error, the Dutch need returns in 80% of 2030 draws if a quarter of MVZ's 'Datacenters & ICT' growth is ICT and in 21% if none is. This is why the trigger, not the demand model, is the Robust headline.
10. **"The study reports gross cost, not net cost, and offers no causer-pays option."** True. A causer-pays charge on large new connections is the subject of the policy options in Chapter 8. The net cost, after lower energy prices, needs a market model that this study does not have.

# Proof of the identity

This appendix gives the proof behind Section \ref{the-identity}.

**Proof.** In both coupling schemes the network constraints act on the zones only through their net positions,
\begin{equation}
p_z = g_z - (L_z - u_z) - s_z,
\label{eq:netpos}
\end{equation}
with $g_z$ the generation, $L_z$ the load, $u_z$ the unserved load and $s_z \ge 0$ the energy disposed of. Under NTC the net positions are sums of bounded exchanges. Under flow-based coupling the flows are $\mathrm{PTDF}\cdot p$ and must stay within each branch's remaining margin. Neither constraint sees $g_z$, $L_z$ or $u_z$ apart from $p_z$. Take any feasible point of case A. In case B, run the new firm unit at $\delta$ and keep everything else the same. By Equation \ref{eq:netpos}, $p_z$ is unchanged, so every network constraint still holds, and $u_z$ is the same. Now take any feasible point of case B, with the firm unit at output $f \le \delta$. In case A, remove that output and dispose of $\delta - f$ more energy ($s_z^A = s_z + (\delta - f) \ge 0$, which is always feasible under free disposal). Then $p_z$ and $u_z$ are again unchanged. The two feasible sets map onto each other one for one, which proves the claim. The single-node form of Equation \ref{eq:identity} is the special case with no network.
\begin{equation}
Z'_h = A'_h - L'_h = (A_h - \Delta) - (L_h - \Delta) = Z_h \quad \text{for every } h.
\label{eq:identityapp}
\end{equation}

**Where it can fail.** Each condition can fail in practice, and each failure is small for our use. First, data-centre load is close to flat, but not exactly flat. Second, real capacity is not perfectly firm, and Section 4.6 turns derated MW into firm MW as a separate step. Third, when the model shares a shortage between zones in proportion to their load, as the ERAA curtailment-sharing rule does, total unserved energy is unchanged but the Dutch share of it moves with Dutch load. MVZ high has 160.2 TWh of Dutch demand in 2030, an average load of 18.3 GW. Against that, 0.5 GW moves the Dutch share of a shared shortfall by about 3%, and by less in winter hours, when load is above average. It applies only to hours in which shortage is shared. We cannot test this against MVZ, because TenneT does not publish the zonal split of shared shortfalls.

**A numerical check.** We built a toy model with three zones (NL, BE and DE), random outages, and both NTC limits and a four-branch flow-based domain, and solved it as a linear programme for 2,000 hours (\path{src/identity_flowbased.py}). About 1,200 of the hours have a shortage. Cases A and B give the same unserved energy in every hour: 4,029.3 MWh in total under flow-based coupling and 4,006.8 MWh under NTC. The largest difference in any net position, flow or unserved energy is below $10^{-13}$, which is rounding. When the added capacity is not firm but has the same outage rate as the other units, EENS rises to 4,080.3 MWh, so the check would catch a failure of condition (ii). Figure \ref{fig:identity} illustrates the identity.

\begin{figure}[htbp]
\centering
\includegraphics[width=0.95\textwidth]{figures/fig_4_4_identity.png}
\caption[Illustration of the identity between flat load and firm capacity]{Lowering flat data-centre load and perfectly firm capacity by the same amount leaves the shortfall in every hour unchanged. GW, one illustrative week with stylised data. Source: own illustration.}
\label{fig:identity}
\end{figure}

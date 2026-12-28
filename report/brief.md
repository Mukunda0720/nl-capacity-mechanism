---
title: "Data-centre demand and the Dutch capacity mechanism"
subtitle: "A two-page brief for market design"
author: "Mukunda Badarinath, MSc Sustainable Energy Technology (TU Delft) · December 2026 · Public data only"
documentclass: article
classoption: [11pt, a4paper]
geometry: "margin=1.55cm"
linestretch: 1.02
colorlinks: true
urlcolor: tudelftnavy
linkcolor: tudelftnavy
header-includes:
  - \usepackage{xcolor}
  - \definecolor{tudelftcyan}{HTML}{00A6D6}
  - \definecolor{tudelftnavy}{HTML}{0C2340}
  - \definecolor{slatebg}{HTML}{F3F7FA}
  - \usepackage{microtype}
  - \usepackage{needspace}
  - \usepackage{booktabs}
  - \usepackage{graphicx}
  - \usepackage{float}
  - \usepackage{caption}
  - \captionsetup{font=small,labelfont=bf}
  - \usepackage{titling}
  - \setlength{\droptitle}{-2.3cm}
  - \pretitle{\begin{center}\Large\bfseries\color{tudelftnavy}}
  - \posttitle{\end{center}\vspace{0.15em}}
  - \preauthor{\begin{center}\small\color{black!75}}
  - \postauthor{\end{center}\vspace{0.1em}\noindent{\color{tudelftcyan}\rule{\textwidth}{1.2pt}}\vspace{-0.4em}}
  - \predate{}
  - \postdate{}
  - \usepackage{etoolbox}
  - \AtBeginEnvironment{longtable}{\small}
  - \renewcommand{\arraystretch}{1.14}
  - \setlength{\parskip}{0.26em}
  - \setlength{\parindent}{0pt}
---

**In short**

- TenneT's Dutch capacity need in the coordinated run depends on data-centre growth. It is there only if data-centre use passes about 10.8 to 13.7 TWh in 2030, against 5.7 TWh in 2025.
- Whether that happens depends largely on a split that is not public: how much of MVZ's 'Datacenters & ICT' growth is data centres.
- Pay-as-bid costs less than pay-as-cleared in our estimates. In the coordinated run most of the difference disappears if bidders bid up towards the expected clearing price.

**The question.** TenneT's Monitor Voorzieningszekerheid 2026 (MVZ 2026) has Dutch data-centre use rising from 8.5 TWh in 2025 to 20.0 TWh in 2030 in the high scenario ("MVZ high"); PBL's *Klimaat- en Energieverkenning 2026* (KEV 2026, p. 112) projects 56 [29–70] PJ (15.6 [8.1–19.4] TWh) in 2030, while Statistics Netherlands (CBS) measured 5.7 TWh in 2025. The Minister decides the procurement scenario on ACM's proposal (TenneT 18 Nov slides, slide 12); sizing to MVZ high is our modelling assumption (and MVZ p. 62 calls the only-NL figure "very likely an overestimate"). This brief asks what that uncertainty means for the first capacity auction (2029-30) using TenneT's coordinated and only-NL runs. All data is public. Each finding is marked from Robust to Exploratory.

**1. A trigger to watch (Robust as arithmetic on TenneT's 2030 high-demand run).** At MVZ high the coordinated run has a Dutch need of 0.4 GW. At lower data-centre use that need disappears, returning only when CBS-measured use passes about **10.8 to 13.7 TWh in 2030**, against **5.7 TWh in 2025** (**9.8 TWh** at 33% ICT share; **15.4 TWh** if the 2023 base gap holds constant). The level depends on the 2025 base, ICT share, and MVZ sampling uncertainty (about ±4 to 6 TWh, 90% range by TenneT's method); it does not depend on our own demand model.

Our open, reproducible demand model, built from public connection data, puts 2030 use at a **9.4 TWh visible-routes floor** (Figure 1, below PBL KEV 2026's 15.6 [8.1–19.4] TWh; PBL's central projection of 15.6 TWh is above the trigger band, so on that path the need returns; a second sensitivity case with ~4 GW contracted in 2026 and 36–51% utilisation gives **9.9 to 10.6 TWh**). On the base floor the need stays at zero if none of the category's growth is ICT, and returns in 6% of draws if a quarter is. A 9-pair back-test against CBS runs low (mean -25.3%); corrected, the need returns in 80% of 2030 draws (25% ICT) and 21% (0% ICT). The split of the category decides it, and MVZ does not publish it.

**2. One MW of flat load needs one MW of firm capacity (Robust).** This holds in TenneT's model under transfer limits and under flow-based coupling, because the network sees a zone only through its net position. It lets the published needs be restated for any data-centre path. In the only-NL run the need for the delivery year falls from 3.64 GW at MVZ high to 2.79 GW at our visible-routes median.

**3. The pricing rule matters most if bidders bid their costs (Range, on exploratory costs).** Pay-as-bid is the published design direction (TenneT, 6 July 2026). Pay-as-cleared is the CISAF fast-track rule and the preference Energie-Nederland stated in the sounding board (29 October 2026 minutes; workshop on the agenda for 18 November 2026, TenneT slides 3, 21). We compare them on identical Y-1 volumes with a 30 kEUR/MW-yr intermediate price cap (IPC, our working assumption) and a cost-based exemption (required by CISAF).

| Auction cost, EUR M a year | Pay-as-bid | Pay-as-cleared |
|:--------------------------------------------------------|:-----------------|:-----------------|
| Coordinated, bought for MVZ high | 224 to 450 | 514 (343 to 686) |
| Only NL, 1-year Y-1 (no new build; leaves 1.64 GW short) | 280 to 506 | 1,481 |
| Only NL, if new capacity can be contracted at Y-1 | 378 to 605 | 1,086 |
| Saving from sizing to our visible-routes floor, coordinated | **25 to 128** | **56 to 196** |
| Saving after 9-pair back-test correction (0% / 25% ICT), coord. | **17 to 91** / **7 to 25** | **34 to 142** / **11 to 37** |

In the coordinated case pay-as-cleared costs EUR 514 M (343 to 686 over the closing-gas income sweep), or EUR 198 to 290 M/yr more than cost-based pay-as-bid, but only EUR 64 to 69 M more under full shading, a gap that exists only because the 30 kEUR/MW IPC sits below the 34.8 closing-gas bid (gap = 0 at IPC >= 34.8). Shading moves cost by EUR 134 to 222 M, and the bid rule by EUR 5 to 92 M. How far Dutch bidders would shade is not known. In Belgium's pay-as-bid auctions, average bids of existing units ranged from about 14 to 26 kEUR/MW (Elia, 2025-2026), against 15 to 30 in our range.

The only-NL need exceeds the existing fleet, so its cost depends on whether new capacity clears at Y-1. The first only-NL row omits the missing 1.64 GW (2.6–2.9 GW if only 1.3 GW of closing gas can be kept; our reading of MVZ p. 80); the shortfall pushes pay-as-cleared to the global price cap (90.3 kEUR/MW) whereas new build clears at net CONE (60.2 kEUR/MW). Using consistent ACER Dutch OCGT parameters (956.41 EUR/kW, FOM 31.39, WACC 3.53% real, 30 yr; net CONE 77.4 kEUR/MW), only-NL pay-as-cleared rises to EUR 1,904 M (1-year cap) or EUR 1,396 M (multi-year), while coordinated costs are unchanged.

*Market power (Conditional).* With all volume at Y-1 the largest owner is pivotal in every draw. Under pay-as-bid the IPC limits its mark-up to EUR 16 to 53 M a year above cost-based bids, against 113 to 201 without an IPC.

**4. Options for data-centre load (Exploratory).** Requiring new data centres to bring *their own firm capacity*, as in Ireland, lowers consumer cost by EUR 40 to 47 M a year in later delivery years, mostly because less is bought for forecast load. Against a top-up already sized to our visible-routes floor, the system saves only EUR 2 to 12 M. The existing *time-duration-linked transport right* can curtail up to ~1,310 hours/yr (break-even EUR 46/MWh). An *adequacy-only interruptible contract* (~4 hours/yr; break-even EUR 13,800 to 14,700/MWh; cf. Ireland's CRU/2025236, pp. 60–61, 82) does not exist in the Netherlands today. The 4 hours is an average, not a cap: in TenneT's 2030 low-demand run (mean 7.2 h, unchanged in October), 61% of simulated years have no shortages while 1 in 17 exceed 30 h.

**5. Who pays (Range).** Following the CISAF requirement, at least 90% of the cost falls on the scarcest hours. On the PBL KEV 2026 household base (22.8 TWh, p. 107), households use 20% of electricity and would pay 27% (EUR 7.1 to 14.4 a year under pay-as-bid, EUR 16.4 under pay-as-cleared, coordinated, excl. VAT), or 24% (23.5%; EUR 6.2 to 12.5 under pay-as-bid) through ACM's 8 October draft tariff windows (`0 / 0.31 / 0.48 / 0.65 / 1.00`).

\needspace{6\baselineskip}

**Where TenneT's view would help most**

1. Can the split of 'Datacenters & ICT' between data centres and ICT be shared or published?
2. Is our reading of the two added-capacity runs right?
3. Can new capacity get a multi-year contract in the Y-1 auctions?
4. What evidence is there on how far bidders would shade under pay-as-bid?

\begin{figure}[H]
\centering
\includegraphics[width=0.88\textwidth]{figures/fig_brief_trigger.png}
\caption{The trigger to watch, TWh a year. CBS-measured data-centre use 2018 to 2025, our visible-routes floor median (P50) and P10 to P90, the back-test-corrected 2030 band, PBL KEV 2026 (15.6 [8.1–19.4] TWh), the trigger band from TenneT's coordinated run, and MVZ high as growth on the CBS 2025 base.}
\end{figure}

\vfill

\small \textbf{Limits.} The cost results rest on a public supply curve and assumed bids. They hold energy-market income constant, so the savings are upper bounds. Report, code and data: [github.com/Mukunda0720/nl-capacity-mechanism](https://github.com/Mukunda0720/nl-capacity-mechanism). Dashboard: [nl-capacity-mechanism.streamlit.app](https://nl-capacity-mechanism.streamlit.app). Contact: Mukunda Badarinath, [LinkedIn](https://www.linkedin.com/in/mukunda-badarinath-79b282213). Version v3.5, 27 December 2026.

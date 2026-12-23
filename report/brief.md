---
title: "Data-centre demand and the Dutch capacity mechanism"
subtitle: "A two-page brief for market design"
author: "Mukunda Badarinath, MSc Sustainable Energy Technology (TU Delft) · December 2026 · Public data only"
documentclass: article
classoption: [11pt, a4paper]
geometry: "margin=1.65cm"
linestretch: 1.05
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
  - \renewcommand{\arraystretch}{1.18}
  - \setlength{\parskip}{0.32em}
  - \setlength{\parindent}{0pt}
---

**In short**

- TenneT's Dutch capacity need in the coordinated run depends on data-centre growth. It is there only if data-centre use passes about 10.8 to 13.7 TWh in 2030, against 5.7 TWh in 2025.
- Whether that happens depends largely on a split that is not public: how much of MVZ's 'Datacenters & ICT' growth is data centres.
- Pay-as-bid costs less than pay-as-cleared in our estimates. In the coordinated run most of the difference disappears if bidders bid up towards the expected clearing price.

**The question.** TenneT's Monitor Voorzieningszekerheid 2026 (MVZ 2026) has Dutch data-centre use rising from 8.5 TWh in 2025 to 20.0 TWh in 2030 in the high scenario ("MVZ high"). Statistics Netherlands (CBS) measured 5.7 TWh in 2025. This brief asks what that uncertainty means for the first capacity auction, for delivery year 2029-30. It uses TenneT's two published runs with added capacity: the coordinated run, where neighbouring countries add capacity too, and the only-NL run, where only the Netherlands does. All data is public. Each finding is marked by how firmly it holds, from Robust to Exploratory.

**1. A trigger to watch (Robust).** At MVZ high the coordinated run has a Dutch need of 0.4 GW. At lower data-centre use that need disappears. It returns only when CBS-measured data-centre use passes about **10.8 to 13.7 TWh in 2030**, against **5.7 TWh in 2025**. The lower end applies if a quarter of the growth in MVZ's 'Datacenters & ICT' category is ICT rather than data centres. The trigger rests on TenneT's runs and on finding 2, with all other demand as in MVZ. It does not depend on our own forecast.

Our demand model, built from public connection data, puts 2030 use at 9.4 TWh (Figure 1). On that forecast the need stays at zero if none of the category's growth is ICT, and returns in only 6% of draws if a quarter is. A back-test shows that the model runs low. Corrected for that, the need probably returns if a quarter is ICT (70% of draws in 2030) and rarely if none is (4%). The split of the category decides it, and MVZ does not publish it.

**2. One MW of flat load needs one MW of firm capacity (Robust).** This holds in TenneT's model under transfer limits and under flow-based coupling, because the network sees a zone only through its net position. It lets the published needs be restated for any data-centre forecast. In the only-NL run the need for the delivery year falls from 3.64 GW at MVZ high to 2.79 GW at our visible-routes median.

**3. The pricing rule matters most if bidders bid their costs (Range, on exploratory costs).** Pay-as-bid is the published design direction (TenneT, 6 July 2026). Pay-as-cleared is the pricing rule in the EU's CISAF framework and the preference Energie-Nederland stated in the sounding board (minutes of 29 October 2026). We compare them on the same volumes, all bought one year ahead (Y-1), with an intermediate price cap (IPC) for existing units and an exemption for units that need more. TenneT has not published an IPC level, so the 30 kEUR/MW a year is our assumption.

| Auction cost, EUR M a year | Pay-as-bid | Pay-as-cleared |
|:--------------------------------------------------------|:-----------------|:-----------------|
| Coordinated, bought for MVZ high | 224 to 450 | 514 |
| Only NL, 1-year Y-1 (no new build; leaves 1.64 GW short) | 280 to 506 | 1,481 |
| Only NL, if new capacity can be contracted at Y-1 | 378 to 605 | 1,086 |
| Saving from sizing to our visible-routes forecast, coordinated | **25 to 128** | **56 to 196** |

In the coordinated case pay-as-cleared costs EUR 198 to 290 M a year more if bidders bid their costs, but only EUR 64 to 69 M more if they bid up towards the expected clearing price ("shading"). Shading alone moves the cost by EUR 134 to 222 M, against EUR 5 to 92 M for our choice of cost-based bid levels. With full shading the two rules cost nearly the same. How far bidders would shade is not known.

The only-NL need is larger than the existing fleet, so its cost depends on whether new capacity can come through a Y-1 auction. One year is short to build, and the July design allows contracts of up to 15 years without saying whether Y-1 auctions will offer them. The first only-NL row leaves out the value of the missing 1.64 GW; the shortfall pushes pay-as-cleared to the global price cap (90.3 kEUR/MW) whereas new capacity clears at net CONE (60.2 kEUR/MW). Sizing savings above use our visible-routes forecast before back-test correction.

*Market power (Conditional).* With all volume at Y-1 the largest owner is pivotal in every draw, so the auction cannot fill without it. Under pay-as-bid the IPC limits its mark-up to EUR 16 to 53 M a year above cost-based bids, against 91 to 201 without an IPC.

**4. Options for data-centre load (Exploratory).** Requiring new data centres to bring *their own firm capacity*, as in Ireland, lowers consumer cost by EUR 40 to 47 M a year in later delivery years, mostly because less is bought for forecast load. If the volume already follows the evidence, the system saves only EUR 2 to 12 M. The existing *time-duration-linked transport right* can curtail up to about 1,310 hours a year, so it beats an onsite gas unit only if lost computing is worth less than EUR 46 per MWh. For an *interruptible contract for scarcity only*, about 4 hours a year, that limit is EUR 13,800 to 14,700 per MWh. This product does not exist in the Netherlands today.

**5. Who pays (Range).** The design direction puts at least 90% of the cost on the scarcest hours. Households use 23% of electricity and would pay 32%, or 27% if small users pay through ACM's proposed tariff windows. In the coordinated case that is EUR 8.4 to 16.8 a year for the average household under pay-as-bid and EUR 19.2 under pay-as-cleared, excluding VAT.

\needspace{6\baselineskip}

**Where TenneT's view would help most**

1. Can the split of 'Datacenters & ICT' between data centres and ICT be shared or published?
2. Is our reading of the two added-capacity runs right?
3. Can new capacity get a multi-year contract in the Y-1 auctions?
4. What evidence is there on how far bidders would shade under pay-as-bid?

\begin{figure}[H]
\centering
\includegraphics[width=\textwidth]{figures/fig_brief_trigger.png}
\caption{The trigger to watch, TWh a year. CBS-measured data-centre use 2018 to 2025, our model's median (P50) and P10 to P90, the same for 2030 corrected for the back-test, the trigger band from TenneT's coordinated run, and MVZ high as growth on the CBS 2025 base.}
\end{figure}

\vfill

\small \textbf{Limits.} The cost results rest on a public supply curve and assumed bids. They hold energy-market income constant, so the savings are upper bounds. Report, code and data: [github.com/Mukunda0720/nl-capacity-mechanism](https://github.com/Mukunda0720/nl-capacity-mechanism). Dashboard: [nl-capacity-mechanism.streamlit.app](https://nl-capacity-mechanism.streamlit.app). Contact: Mukunda Badarinath, [LinkedIn](https://www.linkedin.com/in/mukunda-badarinath-79b282213). Version v3.3, 23 December 2026.

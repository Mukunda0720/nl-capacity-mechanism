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

**The question.** TenneT's MVZ 2026 has Dutch data-centre use rising from 8.5 TWh in 2025 to 20.0 TWh in 2030 in the high scenario, while CBS measured 5.7 TWh in 2025. Using public data and 10,000 Monte Carlo draws, we quantify **systemic procurement cost (EUR M/yr), rent transfers, state-aid risk, and tariff incidence** for 2029-30 (bought 100% Y-1). We compare pay-as-bid (July 2026 design direction, cost-based to IPC-shaded across default and Belgian-calibrated bid rules) like for like against pay-as-cleared (CISAF fast track / Energie-Nederland). Dividing totals by 8.47 M households shrinks EUR 64-1,418 M/yr choices to single-digit euros against +20% (~EUR 140/yr) 2027 grid-tariff hikes, so systemic metrics lead below.

**1. A trigger to watch (Robust).** In TenneT's coordinated run the Dutch need of 0.4 GW returns only when CBS-measured data-centre use passes about **10.8 to 13.7 TWh in 2030**, against **5.7 TWh today**. The lower end applies if a quarter of MVZ's 'Datacenters & ICT' growth is ICT rather than data centres. The trigger rests only on TenneT's runs and the identity below. Our bottom-up model puts 2030 use at 9.4 TWh on the routes visible in public data (Figure 1). On our model as published the Dutch need stays at zero if none of that category is ICT, and returns in only 6% of draws if a quarter is. A back-test against CBS shows that the model runs low. Corrected for that error, the need probably returns if a quarter of the category is ICT (70% of draws in 2030) and rarely if none is (4%). The split of that category decides it. If a split of this category is published, it would settle the question. So the trigger, not our forecast, is the number to track each year.

**2. The identity holds in TenneT's model (Robust).** One MW of flat load needs exactly one MW of perfectly firm capacity, under transfer limits and under flow-based coupling, because the network sees a zone only through its net position. So the identity moves TenneT's published needs with any demand level. In the only-NL run the need for the delivery year falls from 3.64 GW at MVZ high to 2.79 GW at our median draw.

**3. The pricing rule, like for like (Range).** Pay-as-bid is the published design direction (TenneT, 6 July 2026), with an intermediate price cap (IPC) for existing units and an exemption above it. Pay-as-cleared is the CISAF fast-track design and the position argued by Energie-Nederland. The rule is still in the design phase: Energie-Nederland held a pay-as-cleared workshop at TenneT's technical sounding board of 18 November 2026, and design notes are planned for 31 March 2027. Both columns below use the same volumes, all bought at Y-1, symmetric 30% mothballing (16.40 GW domestic stack), IPC of 30 kEUR/MW a year, cost-based exemption above it, and vertical demand.

| EUR M a year | Pay-as-bid (published design direction) | Pay-as-cleared (CISAF fast track, Energie-Nederland) |
|:----------------------------------------|:------------------------------------|:--------|
| Coordinated, bought for MVZ high | 224 to 450 | 514 |
| Only NL (1-yr Y-1 auction / incl. EUR 452 M shortfall) | 280 to 506 (732 to 958) | 1,481 (1,932) |
| Saving from sizing Y-1 to evidence, coordinated | **25 to 128** | **56 to 196** |
| Household bill a year, coordinated / only NL, planned (EUR) | 8.4 to 16.8 / 10.4 to 18.9 | 19.2 / 55.2 |

*Pricing stake, Y-1 bankability, and EU timeline.* Pay-as-cleared less pay-as-bid is EUR 198 to 290 M a year with cost-based bids and EUR 64 to 69 M with fully shaded bids in the coordinated case (shading moves cost by EUR 134 to 222 M, the bid rule by EUR 5 to 92 M). Only NL leaves 1.64 GW unserved under 1-year Y-1 contracts (`EUR 452 M/yr` shortfall value, global cap 90.3 kEUR/MW binding), adding `+EUR 966 M/yr` auction cost (`+EUR 1,418 M/yr` social) under pay-as-cleared, or `+EUR 572 M/yr` (`EUR 1,086 M`) with a 15-year new-build backstop (`EUR 378 to 605 M` pay-as-bid). Departing from CISAF Annex I (pay-as-bid, 100% Y-1, IPC exemptions) risks a 24-month CEEAG Section 4.8 review against the Q3 2027 EC approval / 2028 tender target, while the Oct 2026 EC Market Reform Plan consultation challenges gas unprofitability (viable closing gas cuts shaded cost by EUR 103 M, whereas Article 22 retiring-gas exclusion triggers a 0.4 to 1.6 GW shortfall, and SDE++ exclusion saves EUR 32 M).

*Rent multiplier ($s/(s+f)$), VoLL, and endogenous payback.* Under pay-as-cleared, crossing the closing-gas step makes 85.7% (EUR 162 M of EUR 189 M) of over-forecast cost pure transfer (`5.98:1` rent per EUR 1 of physical capacity). At ACM's 68.9 kEUR/MWh VoLL, physical capacity passes as insurance (6.5x-7.1x), whereas consumer cost sits at 0.93x-1.02x and drops underwater (0.40x-0.45x) at 30 kEUR/MWh peer-EU VoLL, vital as ACM runs a fresh VoLL study. Eliminating systematic bias (EUR 189 M/yr) beats stochastic uncertainty (EUR 1.8 M/yr) by ~100x. Endogenous payback pass-through restores cost-based net cost to EUR 224 to 317 M, while blocking pass-through at the IPC leaves an uncompensated EUR 156 to 243 M missing-money wedge at 6.8 infra-cap hours.

*Market power and cross-border Y-1 entry (Conditional).* With the whole volume at Y-1 the largest owner (RWE, or EP Netherlands on confirmed plants only) is pivotal in every draw. Under pay-as-bid the IPC bounds its mark-up to EUR 16 to 53 M above cost-based bids (91 to 201 without it), whereas evidence-sized T-1 under Y-4/Y-1 cuts pivotal draws from 20-80% to at most 8%. TenneT's 18 Nov explicit Y-1 cross-border entry (`MEC` up to 3.7 GW) adds EUR 52 to 129 M in the coordinated case while eliminating the 1.64 GW only-NL shortfall once `MEC` reaches 2.5 GW (cutting social cost to EUR 418-627 M) and giving a 75% Y-4 / 25% Y-1 CISAF split at `MEC = 2.22 GW`.

**4. Policy options for data-centre load (Exploratory).** Tested on later delivery years (75% to 90% at Y-4, from 2032-33). *Own firm capacity*, as Ireland's CRU requires, cuts consumer cost by EUR 40 to 47 M against the compliant baseline because TenneT stops buying for forecast load (data centres bear EUR 12 M). Against a top-up sized to the evidence, it saves only EUR 2 to 12 M of system cost while coordinated need is zero, or cuts consumer cost by EUR 7 to 16 M and changes system cost by EUR +8 to -1 M when the ICT share and back-test correction return the need. *The time-duration-linked transport right* (Staatscourant 2024, 23594) curtails up to ~1,310 hours/yr (break-even EUR 46 per MWh), so it is no adequacy product. *An adequacy-only interruptible contract*, curtailed ~4 scarcity hours/yr, breaks even at EUR 13,800 to 14,700/MWh and is currently missing. *A queue charge* (Spain) cleans the queue but moves over-forecast cost by only EUR 21 M. Counting backup gensets needs a permit change under Bal article 4.54.

**5. Who pays and tariff incidence paradox (Range).** The planned rule puts >=90% of cost on the scarcest 1%-5% of hours (R2 combined proxy). Flat data-centre load lowers their scarcity share (7.9% to 6.7%), while households use 23% of electricity and would pay 32%, or 27% if small users pay through ACM's tariff windows (R3). Yet R3 cuts household share solely by shifting +5.6 pp onto SMEs (37.1%), erodes 95.5% of smart-EV rewards, misses 19-29% of morning scarcity (07:00-10:00), and overlooks Berenschot's 60,000+ medically dependent households. Average households pay **EUR 8.4 to 16.8/yr** excluding VAT under pay-as-bid and EUR 19.2 under pay-as-cleared (EUR 10.4 to 18.9 and 55.2 in the only-NL auction, or 40.5 with a backstop), moving an all-electric renter by EUR 4.4 to 8.8 (+46% under R2). A home battery saves EUR 3.1 to 6.3 and smart EV charging EUR 2.3 to 4.6 (0.1 to 0.2 under R3).

**Questions for TenneT's design team.** (1) Does departing from CISAF Annex I trigger a 24-month CEEAG review risking the 2028 tender, and how robust is closing gas to EC Market Reform Plan and Article 22 challenges? (2) Where will bids shade under pay-as-bid (EUR 64 M vs 290 M stake)? (3) Will TenneT publish the MVZ 'Datacenters & ICT' split and track CBS against 10.8 to 13.7 TWh? (4) Will 2029-30 size to coordinated (+EUR 966 M auction / +1,418 M social Only-NL penalty without XB relief) and evidence vs MVZ high? (5) How will ACM's 2029 TDT reconcile morning scarcity, EV signals, and medically dependent users?

\begin{figure}[H]
\centering
\includegraphics[width=\textwidth]{figures/fig_brief_trigger.png}
\caption{The trigger to watch. CBS-measured data-centre use 2018 to 2025, our model's P50 and P10 to P90 on visible routes, the back-test-corrected 2030 band, the 2030 trigger band from TenneT's coordinated run, and MVZ high as growth on the CBS 2025 base. TWh a year.}
\end{figure}

\vfill

\small Version v3.2, 5 December 2026. Report, code and data: [github.com/Mukunda0720/nl-capacity-mechanism](https://github.com/Mukunda0720/nl-capacity-mechanism). Dashboard: [nl-capacity-mechanism.streamlit.app](https://nl-capacity-mechanism.streamlit.app). The cost results rest on a public supply curve and are exploratory. Contact: Mukunda Badarinath, [LinkedIn](https://www.linkedin.com/in/mukunda-badarinath-79b282213). Comments welcome.

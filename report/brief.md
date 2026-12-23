---
title: "Data-centre demand and the Dutch capacity mechanism"
subtitle: "A two-page brief for market design"
author: "Mukunda Badarinath, MSc Sustainable Energy Technology (TU Delft) · December 2026 · Public data only"
documentclass: article
classoption: [10pt, a4paper]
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

**The question.** TenneT's MVZ 2026 has Dutch data-centre use rising from 8.5 TWh in 2025 to 20.0 TWh in 2030 (high), while CBS measured 5.7 TWh in 2025. Using public data and 10,000 Monte Carlo draws, we quantify systemic cost (EUR M/yr), rent transfers, state-aid timing, and tariff incidence for 2029-30 (100% Y-1), comparing pay-as-bid (July 2026 design direction, cost-based to IPC-shaded across default and Belgian-calibrated bid rules) like for like against pay-as-cleared (CISAF fast track / Energie-Nederland). At the 32% planned household share over 8.47 M households, unilateral Only-NL social cost (EUR 1,418 M * 32% / 8.47 M) is ~EUR 53/household (not single-digit), coordinated pricing (EUR 64 to 290 M/yr) reaches EUR 10.8/household (EUR 2.4 to 10.8), and only coordinated sizing (EUR 25 to 128 M/yr) is single-digit (EUR 0.9 to 4.8/household), vs ~EUR 89/yr (+20%) 2027 electricity grid-tariff increases (~EUR 140/yr with gas; ACM, Nov 2026), so systemic metrics lead. Caveat: the CBS trigger holds non-DC MVZ sectors fixed, and auction savings are partial-equilibrium upper bounds holding energy rents constant.

**1. A trigger to watch (Robust).** In TenneT's coordinated run the Dutch need of 0.4 GW returns only when CBS-measured data-centre use passes about **10.8 to 13.7 TWh in 2030**, against **5.7 TWh today**. The lower end applies if a quarter of MVZ's 'Datacenters & ICT' growth is ICT rather than data centres. The trigger rests only on TenneT's runs and the identity below. Our bottom-up model puts 2030 use at 9.4 TWh on the routes visible in public data (Figure 1). On our model as published the Dutch need stays at zero if none of that category is ICT, and returns in only 6% of draws if a quarter is. A back-test against CBS shows that the model runs low. Corrected for that error, the need probably returns if a quarter of the category is ICT (70% of draws in 2030) and rarely if none is (4%). The split of that category decides it. If a split of this category is published, it would settle the question. So the trigger, not our forecast, is the number to track each year.

**2. The identity holds in TenneT's model (Robust).** One MW of flat load needs exactly one MW of perfectly firm capacity, under transfer limits and under flow-based coupling, because the network sees a zone only through its net position. So the identity moves TenneT's published needs with any demand level. In the only-NL run the need for the delivery year falls from 3.64 GW at MVZ high to 2.79 GW at our median draw.

**3. The pricing rule, like for like (Range).** Pay-as-bid is the published design direction (TenneT, 6 July 2026), whereas pay-as-cleared is the CISAF fast-track design argued by Energie-Nederland at TenneT's 18 Nov 2026 sounding board (design notes due 31 March 2027). Both columns use identical 100% Y-1 volumes, 30% mothballing (16.40 GW domestic stack), 30 kEUR/MW/yr IPC with cost-based exemption above it, and vertical demand.

| EUR M a year | Pay-as-bid (published design direction) | Pay-as-cleared (CISAF fast track, Energie-Nederland) |
|:--------------------------------------------|:---------------------------|:---------------------------|
| Coordinated, bought for MVZ high | 224 to 450 | 514 |
| Only NL (1-yr Y-1 auction / incl. EUR 452 M shortfall) | 280 to 506 (732 to 958) | 1,481 (1,932) |
| Saving from sizing Y-1 to evidence, coordinated | **25 to 128** | **56 to 196** |

*Pricing stake, Y-1 bankability, and EU timeline.* Coordinated pay-as-cleared less pay-as-bid is EUR 198 to 290 M/yr with cost-based bids and EUR 64 to 69 M/yr with full bid shading (shading moves cost by EUR 134 to 222 M, the bid rule by EUR 5 to 92 M). Without coordination (only NL), 1-year Y-1 contracts cannot finance new build, leaving 1.64 GW unserved (EUR 452 M = 1.64 GW x 4 h x VoLL, 90.3 kEUR/MW global cap binding; EUR 378 to 605 M pay-as-bid / EUR 1,086 M cleared with a 15-year backstop). Departing from CISAF Annex I may require a full CEEAG review (24 months in Belgium) alongside the Q3 2027 approval / 2028 tender schedule; the Oct 2026 EC consultation tested closing-gas missing money (viable closing gas cuts shaded cost by EUR 103 M; an illustrative older-gas proxy for Article 22 exclusion leaves a 0.4 to 1.6 GW shortfall; SDE++ CRM-payment exclusion saves EUR 32 M).

*TenneT sounding board (Sessions 1–4, Aug–Oct 2026).* Across all four sessions, no numeric IPC or GPC value is set (deferred to calibration); Session 3 favours a uniform IPC with ex-ante ACM derogation for 1-year units. Sessions 1, 3, and 4 acknowledge strategic bidding (bid shading) under pay-as-bid (mitigated via transparency, competition, REMIT, and price caps) without quantifying a shading factor, motivating our cost-to-shaded bounds. TenneT reiterates a 100% Y-1 transition (first 3 delivery years, 1 Nov–31 Oct), restricts foreign capacity to Y-1 1-year contracts only (Session 4), leaves domestic Y-1 multi-year eligibility open, and commits to a lead-time study after parties question even Y-4.

*Market power and cross-border Y-1 entry (Conditional).* Buying 100% at Y-1 makes the largest owner (RWE, or EP Netherlands on confirmed plants) pivotal in every draw; the IPC caps its mark-up at EUR 16 to 53 M above cost-based bids (vs 91 to 201 without IPC). TenneT's 18 Nov explicit Y-1 cross-border proposal (MEC up to 3.7 GW) adds EUR 52 to 129 M in the coordinated case and eliminates the 1.64 GW only-NL shortfall once MEC reaches 2.5 GW.

*JAO Core FBMC cross-check (Exploratory).* Across 2,928 winter hours (2024–2026), stressed hours (shadowPrice >= 50 EUR/MWh) cover 2,397/2,928 hours (82% = routine Core congestion, not scarcity), and mean realized NL import is negative (-3.2 to -4.2 GW; NL net exporting) in all three 2024–25 Dunkelflaute episodes (Nov 2024, Dec 2024, Jan 2025). In 97–99% of stressed hours, the -minNL grid-domain corner (commercial import headroom inside Core FBMC; P10–P50: 3.21–4.49 GW when NL imports, PST MEE 2 top-binding; 3.7 GW tightens in 23–35%) reaches >= 2.5 GW, which is consistent with (grid domain only; NL was net exporting in the 2024-25 Dunkelflaute episodes and this does not prove foreign generation availability) TenneT's 2.5 GW threshold.

**4. Policy options for data-centre load (Exploratory).** Tested on later delivery years (75% to 90% at Y-4, from 2032-33). *Own firm capacity*, as Ireland's CRU requires, cuts consumer cost by EUR 40 to 47 M against the compliant baseline because TenneT stops buying for forecast load (data centres bear EUR 12 M). Against a top-up sized to the evidence, it saves only EUR 2 to 12 M of system cost while coordinated need is zero, or cuts consumer cost by EUR 7 to 16 M and changes system cost by EUR +8 to -1 M when the ICT share and back-test correction return the need. *The time-duration-linked transport right* (Staatscourant 2024, 23594) curtails up to ~1,310 hours/yr (break-even EUR 46 per MWh), so it is no adequacy product. *An adequacy-only interruptible contract*, curtailed ~4 scarcity hours/yr, breaks even at EUR 13,800 to 14,700/MWh and is currently missing. *A queue charge* (Spain) cleans the queue but moves over-forecast cost by only EUR 21 M. Counting backup gensets needs a permit change under Bal article 4.54.

**5. Who pays and tariff incidence (Range).** The planned rule puts >=90% of cost on the scarcest 1%-5% of hours (R2 combined proxy). Flat data-centre load lowers their scarcity share (7.9% to 6.7%), while households use 23% of electricity and would pay 32%, or 27% if small users pay through ACM's tariff windows (R3). Yet R3 lowers household share by shifting +5.6 pp onto SMEs (37.1%), erodes 95.5% of evening-avoiding EV scarcity signals, misses 19-29% of morning scarcity (07:00-10:00), and flags 60,000+ medically dependent households facing higher evening tariffs (Berenschot, 2026).

**Questions for TenneT's design team.** (1) Where do you expect bids to shade under pay-as-bid (EUR 64 M vs 290 M pricing stake)? (2) Could TenneT publish the MVZ 'Datacenters & ICT' split and track CBS against the 10.8 to 13.7 TWh trigger? (3) In 2029-30 Y-1 sizing, how will coordinated vs only-NL volumes and explicit cross-border MEC interact? (4) How does the design balance CISAF fast-track timing against IPC exemptions and EC scrutiny of closing gas? (5) How will ACM's 2029 TDT align with morning scarcity and vulnerable households?

\begin{figure}[H]
\centering
\includegraphics[width=\textwidth]{figures/fig_brief_trigger.png}
\caption{The trigger to watch. CBS-measured data-centre use 2018 to 2025, our model's P50 and P10 to P90 on visible routes, the back-test-corrected 2030 band, the 2030 trigger band from TenneT's coordinated run, and MVZ high as growth on the CBS 2025 base. TWh a year.}
\end{figure}

\vfill

\small Version v3.2, 13 December 2026. Report, code and data: [github.com/Mukunda0720/nl-capacity-mechanism](https://github.com/Mukunda0720/nl-capacity-mechanism). Dashboard: [nl-capacity-mechanism.streamlit.app](https://nl-capacity-mechanism.streamlit.app). The cost results rest on a public supply curve and are exploratory. Contact: Mukunda Badarinath, [LinkedIn](https://www.linkedin.com/in/mukunda-badarinath-79b282213). Comments welcome.

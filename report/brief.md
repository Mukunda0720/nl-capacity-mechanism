---
title: "When does data-centre growth create a Dutch capacity need?"
author: "Mukunda Badarinath"
documentclass: article
classoption: [10pt, a4paper]
geometry: "left=1.9cm,right=1.9cm,top=1.5cm,bottom=1.55cm,footskip=0.75cm"
linestretch: 1.08
mainfont: Arial
colorlinks: true
urlcolor: briefblue
linkcolor: briefblue
header-includes:
  - |
    ```{=latex}
    \definecolor{briefnavy}{HTML}{0C2340}
    \definecolor{briefblue}{HTML}{0072B2}
    \definecolor{briefgrey}{HTML}{5B6470}
    \definecolor{briefpale}{HTML}{EEF3F7}
    \usepackage{graphicx}
    \usepackage{tabularx}
    \usepackage{booktabs}
    \usepackage{enumitem}
    \usepackage[most]{tcolorbox}
    \usepackage{fancyhdr}
    \usepackage{microtype}
    \setlength{\emergencystretch}{2em}
    \pagestyle{fancy}
    \fancyhf{}
    \renewcommand{\headrulewidth}{0pt}
    \fancyfoot[L]{\footnotesize\color{briefgrey}Independent study with public data. Not a publication of TenneT or TU Delft.}
    \fancyfoot[R]{\footnotesize\color{briefgrey}\thepage\ / 3}
    \setlength{\parskip}{0.42em}
    \setlength{\parindent}{0pt}
    \setlist{nosep,leftmargin=1.5em}
    \newcommand{\finding}[2]{\vspace{0.55em}{\large\bfseries\color{briefnavy}#1}\hfill{\footnotesize\color{briefgrey}#2}\par\nopagebreak\vspace{-1.15em}{\color{briefblue}\rule{\textwidth}{0.8pt}}\par\nopagebreak\vspace{-0.1em}}
    \newcommand{\figtitle}[2]{{\small\bfseries\color{briefnavy}Figure #1. #2}\par\nopagebreak}
    \newcommand{\fignote}[1]{\nopagebreak{\footnotesize\color{briefgrey}#1\par}}
    \newcommand{\keynum}[2]{\begin{minipage}[t]{0.315\textwidth}\raggedright{\Large\bfseries\color{briefblue}#1}\par\vspace{0.15em}{\small #2\par}\end{minipage}}
    \renewcommand{\maketitle}{}
    \newcommand{\briefhead}{{\small\color{briefgrey}\textbf{POLICY BRIEF}\hfill 30 December 2026\par}\vspace{0.1em}{\fontsize{16}{20}\selectfont\bfseries\raggedright\color{briefnavy}When does data-centre growth create a Dutch capacity need?\par}\vspace{0.15em}{\small\color{briefgrey}The first Dutch capacity auction, delivery year 2029-30\\ Mukunda Badarinath, MSc Sustainable Energy Technology (TU Delft)\par}}
    \newcommand{\briefend}{{\small\color{briefgrey}\raggedright\textbf{Report, code and data:} \href{https://github.com/Mukunda0720/nl-capacity-mechanism}{github.com/Mukunda0720/nl-capacity-mechanism}\\ \textbf{Dashboard:} \href{https://nl-capacity-mechanism.streamlit.app}{nl-capacity-mechanism.streamlit.app}\quad\textbf{Contact:} \href{https://www.linkedin.com/in/mukunda-badarinath-79b282213}{LinkedIn}\quad Version 4.0. All sources are listed in the report.\par}}
    ```
---

\briefhead

\begin{tcolorbox}[colback=briefnavy,colframe=briefnavy,coltext=white,sharp corners,boxsep=1pt,left=9pt,right=9pt,top=6pt,bottom=6pt,before skip=0.7em,after skip=0.8em]
\textbf{In TenneT's high-demand scenario, if all of Europe adds capacity, the Netherlands needs to add its own only if data centres use more than about 10.8 to 13.7 TWh in 2030.} They used 5.7 TWh in 2025. Where in that range the point lies depends on a split that is not public: how much of the growth in TenneT's category ``Datacenters \& ICT'' is really data centres.
\end{tcolorbox}

\keynum{10.8 to 13.7 TWh}{data-centre use in 2030 at which a Dutch need appears}\hfill
\keynum{EUR 224 to 450 M}{a year for the auction under pay-as-bid, if all of Europe adds capacity}\hfill
\keynum{27\% of the cost}{paid by households, who use 20\% of the electricity}

\vspace{0.6em}

**The question.** TenneT's *Monitor Voorzieningszekerheid 2026* (MVZ) finds that by 2030 the Netherlands no longer meets its norm of 4 shortage hours a year on average (loss of load expectation, LOLE). The "need" is the firm capacity that brings it back to 4 hours. In the high-demand scenario that is **0.4 GW** if all of Europe adds capacity (the coordinated run) and **3.7 GW** if only the Netherlands does, which MVZ calls "very likely an overestimate" (p. 62). Both assume that data centres and ICT grow from 8.5 TWh in 2025 to 20.0 TWh in 2030. This brief asks what changes if they grow less.

\finding{1. Data-centre growth decides whether the need exists}{Confidence: robust arithmetic on TenneT's run}

\figtitle{1}{The 2030 estimates fall on both sides of the trigger range}
\includegraphics[width=\textwidth]{figures/fig_brief_trigger.png}
\fignote{Shaded areas and bars: 10th to 90th percentile for our model, published range for PBL (the Netherlands Environmental Assessment Agency). ``TenneT high'' is MVZ high-demand growth added to the 2025 CBS value. Sources: Statistics Netherlands (CBS), TenneT MVZ 2026, PBL KEV 2026 (p. 112), own model.}

- **Our floor is 9.4 TWh, below the range.** It counts only growth we can trace in public connection data. It is not a forecast, and not a volume to buy.
- **Corrected, it is 12.5 TWh, inside the range.** Against past CBS figures our method came out 25% too low on average. After correction the need returns in 80% of 2030 simulations if a quarter of the growth is ICT, and in 21% if none is.
- **PBL's central projection is 15.6 TWh, above the range.** On that path the need returns.

**How sure is it?** Sampling error in TenneT's simulations alone can move the trigger by about ±4 to 6 TWh. Other assumptions on the 2025 base and the ICT share give 9.8 to 15.4 TWh. Read it as a range to watch, not a threshold.

\newpage

\finding{2. The trigger follows from TenneT's own numbers}{Confidence: robust}

One MW less constant load means one MW less firm capacity needed. This holds in TenneT's model, because the grid sees a country only through its total import or export. So a need of 0.4 GW equals 3.5 TWh a year of constant load.

\figtitle{2}{From TenneT's high scenario to the trigger, in TWh a year}
\includegraphics[width=\textwidth]{figures/fig_brief_steps.png}
\fignote{0.4 GW $\times$ 8,760 hours = 3.5 TWh. The ICT share is not published, so 0\% and 25\% are our assumptions. Sources: CBS, TenneT MVZ 2026, own calculation.}

**If only the Netherlands adds capacity, the need shrinks but does not disappear.** For 2029-30 it falls from 3.64 GW in the high scenario to 2.79 GW at our floor.

\finding{3. The pricing rule matters most when supply is short}{Confidence: exploratory, own supply curve}

Under pay-as-bid each winner receives its own bid. Under pay-as-cleared all winners receive the same price, normally the highest accepted bid. Pay-as-bid is the published design direction (July 2026). Pay-as-cleared is the rule for the EU's fast-track approval (CISAF).

\figtitle{3}{Pay-as-cleared costs more on our central estimates, and far more when supply is short}
\includegraphics[width=\textwidth]{figures/fig_brief_cost.png}
\fignote{Volume bought for the high scenario, one year ahead, with a price cap of 30 kEUR/MW a year on existing plants (our assumption). Orange line: range over the income of closing gas plants. The cabinet range assumes a design like Belgium's. Sources: letter to parliament of 19 June 2026, own model.}

- **All of Europe adds capacity.** Pay-as-bid costs EUR 224 to 450 M a year, which overlaps the cabinet's EUR 300 to 600 M. Pay-as-cleared costs EUR 514 M (343 to 686). If owners bid up towards the expected price, the gap shrinks to EUR 64 to 69 M.
- **Only the Netherlands does.** Pay-as-bid costs EUR 280 to 506 M with one-year contracts, but 1.64 GW is missing. If new plants can win contracts it costs EUR 378 to 605 M. Pay-as-cleared costs EUR 1,481 M and EUR 1,086 M.
- **Buying for our floor instead** saves EUR 25 to 128 M a year under pay-as-bid in the coordinated case, and EUR 7 to 91 M after the correction in finding 1. If demand then turns out higher, the system could be short.

\newpage

\finding{4. Households pay more than their share of use}{Confidence: range, depends on the final tariff}

\begin{minipage}[t]{0.485\textwidth}
\figtitle{4}{Household share in 2029-30}
\includegraphics[width=\textwidth]{figures/fig_brief_shares.png}
\fignote{Sources: PBL KEV 2026 (p. 107), ACM draft of 8 October 2026, own model.}
\end{minipage}\hfill
\begin{minipage}[t]{0.475\textwidth}\setlength{\parskip}{0.42em}
The plan is that at least 90\% of the cost falls on use in the scarcest hours, when households use relatively much.

\textbf{They use 20\% of the electricity but would pay 27\%.} That is EUR 7.1 to 14.4 a year per household under pay-as-bid, or EUR 16.4 under pay-as-cleared (coordinated, excluding VAT).

Through the regulator ACM's draft tariff windows it is 24\%, or EUR 6.2 to 12.5 a year under pay-as-bid.
\end{minipage}

\finding{5. Data centres can lower the need, but the contract matters}{Confidence: exploratory}

\begin{minipage}[t]{0.485\textwidth}
\figtitle{5}{Shortage hours differ widely by year}
\includegraphics[width=\textwidth]{figures/fig_brief_hours.png}
\fignote{360 simulated years, 2030 high demand, before capacity is added. Source: TenneT MVZ 2026.}
\end{minipage}\hfill
\begin{minipage}[t]{0.475\textwidth}\setlength{\parskip}{0.42em}
The norm of 4 hours is an average, not a yearly limit.

\textbf{Half of the simulated years have no shortage, and one in ten has more than 30 hours.}

So a contract that lets data centres switch off for only a few hours a year would fall short in the worst years, when it is needed most.
\end{minipage}

\vspace{0.3em}
\begingroup\small\renewcommand{\arraystretch}{1.3}
\begin{tabularx}{\textwidth}{@{}>{\raggedright\arraybackslash}p{4.5cm}>{\raggedright\arraybackslash}X>{\raggedright\arraybackslash}X@{}}
\toprule
\textbf{Option} & \textbf{What it asks} & \textbf{What we find} \\
\midrule
Bring your own firm capacity & New data centres supply backup for their own load, as in Ireland & Consumers pay EUR 40 to 47 M a year less in later years. The system as a whole saves EUR 2 to 12 M \\
Existing time-limited grid contract & Up to about 1,310 hours a year without supply & Pays only if an hour without power costs less than EUR 46/MWh \\
Contract for shortages only (does not exist yet) & About 4 hours a year on average & Pays if it costs less than about EUR 13,800 to 14,700/MWh \\
\bottomrule
\end{tabularx}
\endgroup

\begin{tcolorbox}[colback=briefpale,colframe=briefpale,sharp corners,boxsep=1pt,left=9pt,right=9pt,top=7pt,bottom=7pt,before skip=1em,after skip=0.6em]
{\bfseries\color{briefnavy}Where TenneT's view would help most}
\begin{enumerate}
\item Can the split of ``Datacenters \& ICT'' between data centres and ICT be shared or published?
\item Is our reading of the two added-capacity runs right?
\item Can new capacity get a multi-year contract in the one-year-ahead auctions?
\item What evidence is there on how far owners would raise their bids under pay-as-bid?
\end{enumerate}
\end{tcolorbox}

\finding{Limits and further research}{}

- **Need.** We take it from TenneT's published runs. Our own one-country model could not reproduce them, so we use it only for the timing of shortages.
- **Cost.** It rests on a public supply curve and assumed bids. Energy-market income and neighbouring countries are held constant. With the gas-plant costs in TenneT's own data, pay-as-cleared could cost as much as EUR 1,180 M in the coordinated case. Use the costs to compare designs, not as a budget.
- **Market power.** The largest owner is needed to meet demand in every simulation (it is "pivotal"). Holding back capacity under pay-as-cleared is not modelled.
- **Next steps.** A coupled European model, strategic bidding under both pricing rules, and flexibility compared with grid investment.

\vspace{0.5em}
\briefend

---
title: "When does data-centre growth create a Dutch capacity need?"
author: "Mukunda Badarinath"
documentclass: article
classoption: [10pt, a4paper]
geometry: "left=2.0cm,right=2.0cm,top=1.5cm,bottom=1.5cm,footskip=0.72cm"
linestretch: 1.14
mainfont: Arial
colorlinks: true
urlcolor: briefblue
linkcolor: briefblue
header-includes:
  - |
    ```{=latex}
    \definecolor{briefnavy}{HTML}{0C2340}
    \definecolor{briefblue}{HTML}{0072B2}
    \definecolor{briefamber}{HTML}{D97706}
    \definecolor{briefemerald}{HTML}{0E7C66}
    \definecolor{briefgrey}{HTML}{5B6470}
    \definecolor{briefpale}{HTML}{EEF3F7}
    \definecolor{briefcard}{HTML}{F7F9FB}
    \definecolor{briefborder}{HTML}{D5DFE8}
    \usepackage{graphicx}
    \usepackage{tabularx}
    \usepackage{booktabs}
    \usepackage{enumitem}
    \usepackage[most]{tcolorbox}
    \usepackage{fancyhdr}
    \usepackage{microtype}
    \usepackage{needspace}
    \setlength{\emergencystretch}{2em}
    \pagestyle{fancy}
    \fancyhf{}
    \renewcommand{\headrulewidth}{0pt}
    \fancyfoot[L]{\footnotesize\color{briefgrey}Independent public-data study $\cdot$ Mukunda Badarinath $\cdot$ December 2026}
    \fancyfoot[R]{\footnotesize\color{briefgrey}\thepage\ / 5}
    \setlength{\parskip}{0.38em}
    \setlength{\parindent}{0pt}
    \setlist[itemize]{nosep,leftmargin=1.25em,itemsep=0.2em,topsep=0.18em}
    \setlist[enumerate]{nosep,leftmargin=1.5em,itemsep=0.16em,topsep=0.18em}
    \newcommand{\finding}[1]{\needspace{4\baselineskip}\vspace{0.35em}{\large\bfseries\color{briefnavy}#1}\par\nopagebreak\vspace{-1.02em}{\color{briefblue}\rule{\textwidth}{0.85pt}}\par\nopagebreak\vspace{0.05em}}
    \newcommand{\figtitle}[2]{{\small\bfseries\color{briefnavy}Figure #1. #2}\par\nopagebreak\vspace{0.1em}}
    \newcommand{\fignote}[1]{\nopagebreak\vspace{0.06em}{\footnotesize\color{briefgrey}#1\par}\vspace{0.18em}}
    \newcommand{\cfig}[2]{\par\nopagebreak\vspace{0.06em}\centerline{\includegraphics[width=#1\textwidth]{#2}}\par\nopagebreak}
    \newcommand{\kpicard}[3]{\begin{tcolorbox}[width=0.316\textwidth,nobeforeafter,equal height group=kpis,colback=briefcard,colframe=briefborder,boxrule=0.5pt,borderline north={2pt}{0pt}{#1},sharp corners,boxsep=1pt,left=8pt,right=8pt,top=6pt,bottom=6pt]\raggedright{\large\bfseries\color{briefnavy}#2}\par\vspace{0.2em}{\footnotesize\color{briefgrey}#3\par}\end{tcolorbox}}
    \renewcommand{\maketitle}{}
    \newcommand{\briefhead}{{\footnotesize\color{briefblue}\textbf{POLICY BRIEF}\hfill\color{briefgrey}31 December 2026\par}\vspace{0.16em}{\fontsize{15.5}{19.5}\selectfont\bfseries\raggedright\color{briefnavy}When does data-centre growth create a Dutch capacity need?\par}\vspace{0.16em}{\small\color{briefgrey}Volume, auction design, and who pays in the first Dutch capacity auction (delivery year 2029-30)\\ Mukunda Badarinath, MSc Sustainable Energy Technology (TU Delft)\par}\vspace{0.2em}{\color{briefborder}\rule{\textwidth}{0.6pt}}\par}
    \newcommand{\briefrefs}{{\scriptsize\color{briefgrey}\raggedright\textbf{Key references.} \textbf{ACER (2026)} CHEST EU CONE dataset, item 1281. \textbf{ACM (2024)} \textit{Staatscourant} 2024, 23594 (TDTR85). \textbf{ACM (2026)} \textit{Ontwerp-codebesluit volume- en tijdsafhankelijke tarieven}, ACM/UIT/683604, 8 Oct 2026, p. 4. \textbf{CBS (2026)} StatLine electricity use by data centres (5.7 TWh in 2025). \textbf{CRU (2025)} \textit{Large Energy User Connection Policy}, CRU/2025236, pp. 60--61, 82. \textbf{EC (2025)} Clean Industrial Deal State Aid Framework (CISAF), Annex I. \textbf{Elia (2025--2026)} Belgian CRM Y-4 / Y-1 auction reports. \textbf{JAO (2024--2026)} Core Flow-Based Market Coupling publication tool. \textbf{KGG (2026)} \textit{Kamerbrief capaciteitsmechanisme}, 19 Jun 2026, p. 9. \textbf{Netbeheer Nederland (2026)} \textit{Scenario's editie 2025: Verkenning vertraagde transitie}. \textbf{PBL (2026)} \textit{Klimaat- en Energieverkenning 2026}, pp. 107, 112. \textbf{TenneT (2026a)} \textit{MVZ 2026} (v3.0, Jun 2026; corrigendum DEN-26-041 v1.1, Oct 2026). \textbf{TenneT (2026b)} \textit{High-level design CRM} (6 Jul 2026).\par}}
    \newcommand{\briefend}{{\footnotesize\color{briefgrey}\raggedright\textbf{Interactive dashboard:} \href{https://nl-capacity-mechanism.streamlit.app}{nl-capacity-mechanism.streamlit.app}\;\;$\cdot$\;\;\textbf{Code \& data:} \href{https://github.com/Mukunda0720/nl-capacity-mechanism}{github.com/Mukunda0720/nl-capacity-mechanism}\;\;$\cdot$\;\;\textbf{Contact:} \href{https://www.linkedin.com/in/mukunda-badarinath-79b282213}{LinkedIn}\par}}
    ```
---

\briefhead

\begin{tcolorbox}[colback=briefnavy,colframe=briefnavy,coltext=white,sharp corners,boxsep=2pt,left=10pt,right=10pt,top=7pt,bottom=7pt,before skip=0.5em,after skip=0.55em]
{\large\raggedright If all of Europe adds capacity, the Netherlands needs to add its own only if data centres use more than about 10.8 to 13.7 TWh in 2030. In 2025 they used 5.7 TWh.\par}\vspace{0.25em}{\footnotesize Based on TenneT's high-demand scenario for 2030. The exact point depends on how much of the growth in TenneT's ``Datacenters'' category is really data centres, which is not public.\par}
\end{tcolorbox}

\noindent\kpicard{briefblue}{10.8 to 13.7 TWh}{Data-centre use in 2030 at which a Dutch need starts, if all of Europe adds capacity}\hfill\kpicard{briefamber}{EUR 224 to 450 M/yr}{Auction cost if winners are paid their own bid and all of Europe adds capacity}\hfill\kpicard{briefemerald}{27\% for 20\%}{Households would pay 27\% of the cost for 20\% of the electricity use}

\vspace{0.48em}

The Netherlands aims to hold its first capacity auction in 2028, for delivery year 2029-30 (KGG, 2026). The auction pays power plants, storage and flexible users to be available when supply is tight. How much to buy depends on demand, and data centres are one of its most uncertain parts. This brief follows that uncertainty through four questions: how much capacity is needed, what it costs, who pays, and what data centres can do themselves.

\finding{1. The need depends on how fast data centres grow}

TenneT's *Monitor Voorzieningszekerheid 2026* (MVZ; TenneT, 2026a) finds that by 2030 the Netherlands no longer meets its norm of 4 shortage hours a year on average (LOLE). TenneT calls the extra always-available capacity that solves this the "missing capacity". We call it "the need". With high demand it is 0.4 GW if all of Europe adds capacity (12.8 GW abroad) and 3.7 GW if only the Netherlands does. MVZ calls the second figure "very likely an overestimate" (p. 62).

TenneT gives these results for one level of data-centre use. Figure 1 extends them to every level. The rule behind it is simple: in every hour, one GW less constant demand leaves the system with the same margin as one GW more always-available capacity. So lower demand can replace added capacity one for one.

\figtitle{1}{With European coordination, data centres decide whether there is a Dutch need at all}
\cfig{0.91}{figures/fig_need.png}
\fignote{\textbf{How to read:} pick a level of data-centre use at the bottom and read the extra capacity on the left. The dots are TenneT's results, the lines are our extension. Lower edge of each band: all growth is data centres. Upper edge: a quarter is other ICT (see Section 3). Demand and added capacity abroad stay fixed. Sources: Statistics Netherlands (CBS, 2026), PBL (2026), TenneT (2026a), own calculation.}

- **With European coordination, data centres decide.** The need is zero until they pass the trigger. At the 15.6 TWh that PBL projects, it is 0.2 to 0.5 GW.
- **Without it, they do not.** Even with no data-centre growth after 2025, the Netherlands would need 2.4 GW.

\newpage

\finding{2. Data-centre use could end up on either side of the trigger}

\figtitle{2}{Public estimates for 2030 lie below, inside and above the trigger}
\cfig{0.80}{figures/fig_trigger.png}
\fignote{\textbf{How to read:} on the left, measured use up to 2025, our floor and TenneT's high path. On the right, the estimates for 2030 with their ranges. An estimate above the orange band means a Dutch need, below it means none. ``TenneT high'' is TenneT's growth added to the 2025 CBS figure. Ranges: 10th to 90th percentile for our model, published range for PBL. Sources: CBS (2026), TenneT (2026a), PBL (2026, p. 112), own model.}

- **Below: our floor of 9.4 TWh.** It counts only growth visible in public grid queues, less expected drop-out. It is a low estimate, not a forecast or a volume to buy.
- **Inside: 12.5 TWh after correction.** We tested the method on nine past periods and it came out 25% too low on average. The correction may go somewhat too far.
- **Above: PBL's 15.6 TWh.** The range is wide, though. At its low end (8.1 TWh) there is no need.

\finding{3. An unpublished split moves the trigger}

\begin{minipage}[t]{0.50\textwidth}
\figtitle{3}{The more other ICT, the sooner a Dutch need appears}
\includegraphics[width=\textwidth]{figures/fig_ict.png}
\end{minipage}\hfill
\begin{minipage}[t]{0.465\textwidth}\setlength{\parskip}{0.42em}
\vspace{0.1em}
TenneT publishes one demand line, called ``Datacenters''. Its values are the same as those of the grid operators' ``Datacenters \& ICT'' (Netbeheer Nederland, 2026). So we read it as data centres plus other ICT, but no public source says how much is which.

The split matters because other ICT uses up part of the growth in TenneT's scenario. The larger that part, the less room is left for data centres before a Dutch need appears.

With our corrected estimate of 12.5 TWh, a need appears once about 10\% of the growth is other ICT. At our floor it takes about 37\%. At PBL's 15.6 TWh there is a need whatever the split.
\end{minipage}

\vspace{0.35em}
\fignote{\textbf{How to read:} the orange line is the trigger. Follow a dashed estimate to the right: where it crosses into the shaded area, a Dutch need appears. The percentage at each dot is the share of other ICT at which that happens. All of Europe adds capacity. Sources: CBS (2026), PBL (2026), TenneT (2026a), own model.}

\begingroup\footnotesize\renewcommand{\arraystretch}{1.15}
\begin{tabularx}{\textwidth}{@{}>{\raggedright\arraybackslash}p{7.2cm}>{\centering\arraybackslash}X>{\centering\arraybackslash}X>{\centering\arraybackslash}X@{}}
\toprule
\textbf{Share of the growth that is other ICT} & \textbf{None} & \textbf{A quarter} & \textbf{A third} \\
\midrule
Trigger, TWh in 2030 & 13.7 & 10.8 & 9.8 \\
Simulations with a Dutch need, our floor & 0\% & 6\% & 34\% \\
Simulations with a Dutch need, corrected & 21\% & 80\% & 91\% \\
Dutch need at PBL's 15.6 TWh & 0.2 GW & 0.5 GW & 0.7 GW \\
\bottomrule
\end{tabularx}
\endgroup

\newpage

The trigger has other uncertainties too. Another set of simulated years could move it by about ±4 to 6 TWh (90% range; our calculation with the method of MVZ p. 58, on its 2028 run before the October correction). If the gap between TenneT's and CBS's figures stayed at its 2023 level, it would be 15.4 TWh. It is a range to follow in the yearly CBS data, not a sharp limit.

We start from TenneT's runs for a reason. Our own one-country model finds a need of only about 0.5 GW where TenneT finds 3.7 GW, most likely because it cannot show how countries share shortages. Imports are also not guaranteed. In the winters of 2024-25 and 2025-26 the mainland grid had room for 3.7 GW of imports in about two thirds of the congested hours we checked (JAO, 2024-2026), and room on the grid does not mean that neighbours have power to spare.

\finding{4. The auction rules decide what it costs}

Under pay-as-bid, the published Dutch direction (TenneT, 2026b), each winner gets its own bid. Under pay-as-cleared, the EU fast-track rule (CISAF; EC, 2025), all winners get the same price, normally the highest accepted bid. We compare both on the same volume, bought one year ahead (Y-1). Bids of existing plants are capped at 30 kEUR/MW a year (our assumption) unless they prove higher costs.

\figtitle{4}{Pay-as-cleared costs more on our central estimates, and far more when supply is short}
\cfig{0.84}{figures/fig_cost.png}
\fignote{\textbf{How to read:} each blue bar runs from the cost if plants bid their own cost to the cost if they bid up. Red diamonds show pay-as-cleared, and the red line its range for the market income of closing gas plants. The grey area is the cabinet's own estimate, for a design like Belgium's. The green line applies Belgian auction prices to our Dutch volume. Volume for high demand; 30\% of closing gas plants mothballed. Sources: KGG (2026, p. 9), Elia (2025--2026), own model.}

- **How plants bid decides the saving.** With European coordination, pay-as-bid costs EUR 224 to 450 M a year and pay-as-cleared EUR 514 M (343 to 686). If plants bid their cost, pay-as-bid saves EUR 198 to 290 M. If they bid up towards the expected price, EUR 64 to 69 M is left.
- **A price cap limits market power.** The auction cannot be filled without the largest owner. Under pay-as-bid that owner could add EUR 16 to 53 M a year with the cap we assume, and EUR 113 to 201 M without one.
- **Going alone costs more.** We assume nobody builds a new plant on a one-year contract, so 1.64 GW stays short. Pay-as-cleared then costs EUR 1,481 M, or EUR 1,086 M if multi-year contracts bring in new plants. With ACER's Dutch plant costs both are almost 30% higher (ACER, 2026).
- **Buying less saves money but adds risk.** If demand follows our floor, sizing to it saves EUR 25 to 128 M a year under pay-as-bid with European coordination, and EUR 7 to 91 M with our corrected estimate. If demand is higher, the system could be short.

\finding{5. Households would pay more than their share of use}

\figtitle{5}{Who pays (A), and the flexibility reward that is left under fixed tariff windows (B)}
\cfig{0.76}{figures/fig_shares_flex.png}
\fignote{\textbf{How to read:} in A, grey is the share of electricity use, blue the share of cost under ACM's draft tariff windows, and navy the share if cost falls on the scarcest hours. B shows how much of a household's saving from shifting its use is left under ACM's windows, compared with a charge on the scarcest hours only. Data centres: TenneT's category. Sources: PBL (2026, p. 107), ACM (2026, p. 4), own model.}

The plan puts at least 90% of the cost on the scarcest hours (CISAF; EC, 2025). Household use is relatively high then, while data-centre use is flat. So households would pay 27% of the cost, or EUR 61 to 122 M a year under pay-as-bid. Fixed tariff windows, as the regulator ACM drafts them (ACM, 2026), lower that to 24%, but they also weaken the reward for being flexible: a home battery keeps 62% of its saving, a heat pump 18% and smart EV charging 9%.

\finding{6. Data centres can lower the need, if the contract fits}

\begin{minipage}[t]{0.45\textwidth}
\figtitle{6}{Shortage hours vary sharply by year}
\includegraphics[width=\textwidth]{figures/fig_hours.png}
\fignote{\textbf{How to read:} each bar is the share of TenneT's 360 simulated years with that many shortage hours, for 2030 with high demand and before capacity is added. Source: TenneT (2026a).}
\end{minipage}\hfill
\begin{minipage}[t]{0.51\textwidth}\setlength{\parskip}{0.38em}
\vspace{0.15em}
The norm of 4 hours is a long-run average, not a yearly limit. Half of the simulated years have no shortage, and one in ten has more than 30 hours.

So a contract that can switch a data centre off for only a few hours a year would run out in a cold, still winter, when it is needed most. It would have to count for less than its full MW.
\end{minipage}

\vspace{0.18em}
\begingroup\footnotesize\renewcommand{\arraystretch}{1.18}
\begin{tabularx}{\textwidth}{@{}>{\raggedright\arraybackslash}p{4.3cm}>{\raggedright\arraybackslash}X>{\raggedright\arraybackslash}X@{}}
\toprule
\textbf{Contract option} & \textbf{What it asks} & \textbf{What we find} \\
\midrule
Own firm capacity, as in Ireland (CRU, 2025) & New data centres supply backup for their load in later delivery years & Consumers pay EUR 40 to 47 M/yr less; the system saves EUR 2 to 12 M/yr beyond sizing to our floor \\
Existing non-firm grid right (TDTR85; ACM, 2024) & Up to about 1,310 hours/yr without grid transport & Beats building a gas turbine only if lost computing costs less than EUR 46/MWh \\
Contract for shortages only (does not exist yet) & Switched off only when the whole system is short, about 4 hours/yr on average & Same test: less than about EUR 13,800 to 14,700/MWh. Could suit computing that can pause \\
\bottomrule
\end{tabularx}
\endgroup

\newpage

\begin{tcolorbox}[colback=briefpale,colframe=briefpale,borderline west={3pt}{0pt}{briefnavy},sharp corners,boxsep=1pt,left=10pt,right=9pt,top=6pt,bottom=6pt,before skip=1em,after skip=0.8em]
{\small\bfseries\color{briefnavy}Where TenneT's view would help most}
\begin{enumerate}\small
\item Can the split of TenneT's ``Datacenters'' category between data centres and other ICT be shared or published? It would narrow the trigger directly.
\item Is our reading of the two missing-capacity runs (0.4 GW and 3.7 GW) right?
\item Can new capacity receive a multi-year contract in the Y-1 auctions, or only in later Y-4 auctions?
\item What evidence is there on how far plants would bid above their cost under pay-as-bid?
\end{enumerate}
\end{tcolorbox}

\finding{How this study was built}

\figtitle{7}{One model, from grid queues to who pays}
\cfig{1.0}{figures/fig_method.png}

\fignote{\textbf{How to read:} each box takes the result of the box before it. The lines in a box show its main data and checks.}

All data is public, and the code can be checked on GitHub. More than 400 automated tests guard the model and its results.

\vspace{0.7em}

\begin{tcbraster}[raster columns=2, raster equal height, raster column skip=0.4cm, raster before skip=0pt, raster after skip=0.8em]
\begin{tcolorbox}[colback=briefcard,colframe=briefborder,boxrule=0.5pt,borderline north={2pt}{0pt}{briefgrey},sharp corners,boxsep=1pt,left=8pt,right=8pt,top=6pt,bottom=6pt]
{\small\bfseries\color{briefnavy}Limits of this study}\par\vspace{0.22em}
\footnotesize
\begin{itemize}[leftmargin=1.1em,itemsep=0.22em,topsep=0pt]
\item The need comes from TenneT's runs. Our own model only times the scarce hours.
\item Costs rest on our own supply curve, with market income and neighbours held fixed. They compare designs and are not a budget: with TenneT's highest gas-plant costs and no market income for closing plants, pay-as-cleared could reach EUR 1,180 M/yr even with European coordination.
\item Holding back capacity under pay-as-cleared is not modelled.
\end{itemize}
\end{tcolorbox}
\begin{tcolorbox}[colback=briefcard,colframe=briefborder,boxrule=0.5pt,borderline north={2pt}{0pt}{briefblue},sharp corners,boxsep=1pt,left=8pt,right=8pt,top=6pt,bottom=6pt]
{\small\bfseries\color{briefnavy}Further research}\par\vspace{0.22em}
\footnotesize
\begin{itemize}[leftmargin=1.1em,itemsep=0.22em,topsep=0pt]
\item A coupled European model in which plant closures and imports react to what is bought.
\item Strategic bidding under both pricing rules: bidding above cost against holding back capacity.
\item Flexible data centres and storage compared with faster grid expansion.
\end{itemize}
\end{tcolorbox}
\end{tcbraster}

\begin{tcolorbox}[colback=white,colframe=briefborder,boxrule=0.5pt,borderline north={2pt}{0pt}{briefnavy},sharp corners,boxsep=1pt,left=10pt,right=10pt,top=6pt,bottom=6pt,before skip=0pt,after skip=0.6em]
{\small\bfseries\color{briefnavy}About the author}\par\vspace{0.2em}
{\footnotesize Mukunda Badarinath holds an MSc in Sustainable Energy Technology from TU Delft and built this study independently, both the model and the dashboard. The MSc thesis (2025, with Tata Steel as external partner) developed a stochastic bidding model with risk management for the day-ahead electricity market.\par\vspace{0.3em}
\textbf{Dashboard:} \href{https://nl-capacity-mechanism.streamlit.app}{nl-capacity-mechanism.streamlit.app}\hfill\textbf{Code and data:} \href{https://github.com/Mukunda0720/nl-capacity-mechanism}{GitHub}\hfill\textbf{Contact:} \href{https://www.linkedin.com/in/mukunda-badarinath-79b282213}{LinkedIn}\par}
\end{tcolorbox}

\briefrefs

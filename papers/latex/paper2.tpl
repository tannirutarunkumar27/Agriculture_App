\documentclass[11pt,a4paper]{article}
\usepackage[utf8]{inputenc}
\usepackage{microtype}
\usepackage[margin=2.4cm]{geometry}
\usepackage{graphicx,booktabs,amsmath,amssymb,xcolor,array,caption,float}
\usepackage[colorlinks=true,linkcolor=blue!50!black,citecolor=blue!50!black,urlcolor=blue!50!black]{hyperref}
\captionsetup{font=small,labelfont=bf}
\setlength{\parskip}{3pt}
\title{State-Specific Crop Climate Envelopes with Shrinkage:\\ Controls, Season Effects and a Largely Negative Result for Indian Districts}
\author{G.~Sai Sagar, M.~Guna Varshith, T.~V.~Tarun Kumar\\[2pt]\small Affiliations and corresponding-author details to be added by the authors}
\date{Manuscript draft, December 2026 (not peer reviewed)}
\begin{document}
\maketitle

\begin{abstract}
A single national table of temperature and rainfall ranges for each crop ignores the fact that crops are grown under different conditions in different states. We estimate per-state envelopes (minimum, optimum low, optimum high, maximum) for crops from district crop-area records, blend each state's percentiles with a pooled national envelope using the weight $n/(n+K)$, and test them on held-out districts by how well they separate grown from not-grown crops (per-district AUC). The state envelope scores <<m('random_base','state_s')>> against <<m('random_base','pooled_s')>> for the pooled envelope, a gain of <<prm('random_base','state_s minus pooled_s')>> (interval over states <<iv('random_base','state_s minus pooled_s')>>) that shrinks to <<prm('spatial_base','state_s minus pooled_s')>> (<<iv('spatial_base','state_s minus pooled_s')>>) with spatially blocked folds. The gain needs the state's own growing season: without it the difference is <<prm('random_base','state_n minus pooled_n')>> (<<iv('random_base','state_n minus pooled_n')>>) with random folds. The state envelope clearly beats a shuffled-state placebo (<<prm('random_base','state_s minus shuffled_strict_s')>>), but it does not beat a climate-free indicator of whether the state records the crop at all (<<m('random_base','presence_indicator')>>) or a random forest with a state indicator (<<rob('random_district_folds','forest_state')>>). Choosing $K$ by nested cross-validation gave $K=5$ and the same accuracy as $K=20$. For an unseen state, a prior built from neighbouring states is worse than the pooled national envelope (difference <<sg(ALOS['paired']['regional_prior_neighbour_states minus pooled_observed_other_states']['mean'])>>, interval <<sg(ALOS['paired']['regional_prior_neighbour_states minus pooled_observed_other_states']['ci95'][0])>> to <<sg(ALOS['paired']['regional_prior_neighbour_states minus pooled_observed_other_states']['ci95'][1])>>). In short, state specificity carries a modest signal that is largely tied to state-specific seasons. It needs other districts of the same state and vanishes when whole regions are held out (<<prm('spatial_national_blocks','state_s minus pooled_s')>>). The envelopes are not better predictors, and they are not advice for individual fields.
\end{abstract}

\noindent\textbf{Keywords:} crop suitability; shrinkage; credibility; placebo control; out-of-time validation; India

\section{Introduction}
India spans many climates and farming systems, so a crop's temperature and rainfall range in Tamil Nadu differs from its range in Punjab. An obvious idea is to replace one national table by one table per state, estimated from where each crop is actually grown there. Three problems follow. States with few districts give noisy estimates. A state-specific table may fit no better than another state's table. And a table fitted to some districts may not hold for other districts, for later years or for another dataset. We deal with the first problem by shrinking state percentiles toward a pooled national envelope, and with the other two by adding controls: a shuffled-state placebo, a climate-free presence baseline, spatially blocked folds, a split by time, a second dataset, a held-out-state test and nested selection of the shrinkage constant.

\textbf{Contributions.} We describe a transparent state-envelope estimator and its construction. We show that most of the state-over-pooled gain depends on the state's own season. We add controls that bound what state specificity can contribute, and we report a negative result for transfer to unseen states. We do not claim a new estimator or a better predictor.

\textbf{Overlap with a companion manuscript.} A second manuscript asks what presence AUC measures and compares thresholds, envelopes and classifiers. It uses the same district data and shares the baseline numbers in Table~\ref{tab:states}. This paper adds the estimator, the season decomposition, nested $K$, the placebo and the unseen-state analyses.

\section{Related work}
Shrinking noisy local estimates toward a pooled one is a classical idea. Empirical-Bayes and James--Stein estimators shrink toward a common mean \cite{em73}, the Fay--Herriot model sets the pooling weight from the variance between areas \cite{fh79}, and the small-area literature compares ways of estimating that variance \cite{drs05,raomolina15}. The weight $n/(n+K)$ has the form of a credibility factor from actuarial science \cite{buhlmann67,buhlmann69}. We use it because it is simple and easy to read, not because it is new. Here $n$ counts districts, so an envelope percentile has no known sampling variance, and a bootstrap over districts or states is the natural substitute for the variance terms of the classical models.

Indian crop recommenders that use region usually treat it as an input feature or a grouping and are evaluated with random cross-validation. A Maharashtra system uses divisions with a random forest \cite{mah24}, a Karnataka zone-based classifier uses zones as inputs \cite{imlapc22}, and a comparison of nine classifiers reports 99.31\% for a random forest on a national table \cite{prity24}. A time-ordered split on one such table dropped random-forest accuracy from 99.96\% to 78.55\% \cite{sam25}. Evidence on transfer across regions comes mostly from yield prediction. A wheat study across Indian states reports a qualitative increase in error when a model trained in one state is tested in others \cite{wheat20}, and a study in eastern India examines geographic and temporal generalization of wheat-yield models \cite{tiwari26}. Those studies predict yields, not climate envelopes. Surveys of knowledge-guided learning encourage testing whether the knowledge actually helps \cite{karpatne17}, and a placebo prior is our way of doing that. We searched OpenAlex and Crossref in December 2026 (97 queries) and found no work that combines state envelopes, shrinkage, a shuffled-state placebo and held-out-state tests. We did not search Scopus or Google Scholar, so we make no claim to priority.

\section{Data}
Crop area comes from the Area--Production--Yield (APY) records for 2001--2014, as distributed in a public mirror whose original licence we have not verified (Section~\ref{sec:avail}). Of the <<N_DIST_APP>> districts in the app's district table, <<N_DIST>> in <<N_STATES>> states had matching records; the matching rules and lists are in \texttt{knowledge/data\_manifest}. Climate is NASA POWER monthly normals at district centroids \cite{nasapower}. A crop is ``grown'' in a district when its area is at least 0.5\% of the district's cropped area, and 25 of the 33 matched crops are scored. The replication uses 17 crops and 259 districts of the ICRISAT District Level Database \cite{dld21}, which overlaps the APY statistics and is not independent. The ``FAO-style'' table is the app's national four-parameter table, compiled from FAO Ecocrop and ICAR sources, and it serves as the fallback when no observed envelope exists \cite{ecocrop}.

\section{Method}
\begin{figure}[t]
\centering\includegraphics[width=0.98\linewidth]{figures/fig_flow.pdf}
\caption{Construction of a state envelope. The pooled observed envelope is the prior; the state estimate blends the state's own percentiles with the prior by the weight $w$; the FAO-style table is used only when no observed envelope exists. The result is scored as a trapezoid.}\label{fig:flow}
\end{figure}
\paragraph{Pooled envelope.} For a crop $c$ and each of two features (season temperature and annual rainfall), we take the area-weighted 5th, 25th, 75th and 95th percentiles over the training districts that record $c$. Temperature is fitted on both ends of the season's range of monthly means, because the app scores a range. The four values make up the pooled envelope.

\paragraph{State envelope.} For a state $s$, let $n$ be the number of training districts in $s$ that record $c$ (any positive area). If $n\geq 5$, the state estimate is the sorted vector $w\,q_{s}+(1-w)\,q_{\text{pooled}}$ with $w=n/(n+K)$ and $K=20$ (Figure~\ref{fig:flow}). Otherwise we use the pooled envelope. Figure~\ref{fig:weight} shows $w$ and the coverage, which is <<NEP>> state--crop envelopes in <<NEP_STATES>> states. Soil pH and other rules stay national.

\paragraph{Score and season.} An envelope is scored as in the app: the trapezoid score of the season's minimum and maximum monthly mean temperature and of annual rainfall, taking the worst of the three. A crop's season is kharif, rabi, summer or whole year. The \emph{state season} is the most common season of the crop over the state's training districts (falling back to the national one), and the \emph{national season} is the most common season over all training districts. Because the state season is computed from where the crop is recorded, it carries label information, so we score every method with both.

\begin{figure}[t]
\centering\includegraphics[width=0.9\linewidth]{figures/fig_weight.pdf}
\caption{Left: weight on the state's own estimate, $w=n/(n+K)$, for four values of $K$; at least five districts are required. Right: number of crops with a state envelope in the 12 best-covered states (<<NEP>> envelopes in <<NEP_STATES>> states in total).}\label{fig:weight}
\end{figure}

\paragraph{Controls and baselines.} We compare FAO-style thresholds and the pooled envelope with a \emph{shuffled-state placebo} (the envelope of a randomly chosen other state that has an envelope for that crop, averaged over eight draws), a \emph{presence indicator} (the share of the state's training districts that record the crop at all, with no climate), the crop's share of the state's cropped area, and per-crop logistic regression and random forest (120 trees, minimum leaf 3) on the same two climate numbers, with or without a state indicator.

\paragraph{Protocols and statistics.} The metric is the per-district AUC across crops (grown crops are the positives), averaged over held-out districts. We use five kinds of validation: random folds (five per state); spatially blocked folds (k-means clusters of district centroids inside each state); national blocks (five k-means clusters over all district centroids, which hold out whole regions); a split by time on the same held-out districts (fit on 2001--2008, label 2009--2014, climate normals fixed); and the ICRISAT dataset. A separate leave-one-state-out test builds the regional prior only from the other states of the same one of six coarse regions that we defined (North, Central, East, Northeast, West, South) and blends it with the pooled envelope of all other states. A data-efficiency test uses 5\% to 100\% of the training districts. Intervals are 95\% percentile bootstrap intervals that resample states ($N=$<<N_STATES>>) or districts, and differences are paired. We apply no multiplicity correction and use the intervals descriptively. $K$ was fixed at 20 before this analysis and is also selected by nested cross-validation (three inner folds over $K\in\{5,20,50\}$ inside each training set).

\section{Results}
\subsection{State versus pooled envelope, with and without the state's season}
\begin{table}[t]
\centering\small
\caption{Mean per-district AUC across 25 crops, and the paired state-minus-pooled difference. Intervals: bootstrap over states (random and spatial) or districts (out of time, ICRISAT, which use the state season only).}\label{tab:states}
\begin{tabular}{@{}p{3.1cm}ccc>{\raggedright\arraybackslash}p{5.6cm}@{}}\toprule
Protocol & FAO-style & Pooled & State & State minus pooled\\\midrule
Random, state season & <<m('random_base','FAO_s')>> & <<m('random_base','pooled_s')>> & <<m('random_base','state_s')>> & <<pr('random_base','state_s minus pooled_s')>>\\
Random, national season & <<m('random_base','FAO_n')>> & <<m('random_base','pooled_n')>> & <<m('random_base','state_n')>> & <<pr('random_base','state_n minus pooled_n')>>\\
Spatial, state season & <<m('spatial_base','FAO_s')>> & <<m('spatial_base','pooled_s')>> & <<m('spatial_base','state_s')>> & <<pr('spatial_base','state_s minus pooled_s')>>\\
Spatial, national season & <<m('spatial_base','FAO_n')>> & <<m('spatial_base','pooled_n')>> & <<m('spatial_base','state_n')>> & <<pr('spatial_base','state_n minus pooled_n')>>\\
National blocks, state season & <<m('spatial_national_blocks','FAO_s')>> & <<m('spatial_national_blocks','pooled_s')>> & <<m('spatial_national_blocks','state_s')>> & <<pr('spatial_national_blocks','state_s minus pooled_s')>>\\
National blocks, national season & <<m('spatial_national_blocks','FAO_n')>> & <<m('spatial_national_blocks','pooled_n')>> & <<m('spatial_national_blocks','state_n')>> & <<pr('spatial_national_blocks','state_n minus pooled_n')>>\\
Out of time (<<AOOT['districts']>>) & <<old(AOOT['auc']['FAO'])>> & <<old(AOOT['auc']['pooled_observed'])>> & <<old(AOOT['auc']['state_matrix'])>> & <<oldp(AOOT['paired']['state_matrix minus pooled_observed'])>>\\
ICRISAT (<<AICR['districts']>>) & <<old(AICR['auc']['FAO'])>> & <<old(AICR['auc']['pooled_observed'])>> & <<old(AICR['auc']['state_matrix'])>> & <<oldp(AICR['paired']['state_matrix minus pooled_observed'])>>\\\bottomrule
\end{tabular}
\end{table}
Table~\ref{tab:states} and Figure~\ref{fig:decomp} show that the state envelope is above the pooled one in every protocol when the state's season is used, but the gain is modest. With spatial blocks inside states its interval over states includes zero, and with national blocks, which hold out whole regions, it is <<prm('spatial_national_blocks','state_s minus pooled_s')>> (<<iv('spatial_national_blocks','state_s minus pooled_s')>>), which is nil. When the state's season is replaced by one national season per crop, the difference is close to zero or negative in both fold types. The state-season rule alone adds <<prm('random_base','state_s minus state_n')>> (<<iv('random_base','state_s minus state_n')>>) to the state envelope. The state-over-pooled gain is therefore not evidence that state-specific \emph{climate ranges} are better. It mostly reflects state-specific information about which season a crop is grown in. The out-of-time and ICRISAT runs use the state season only, so they cannot make this distinction.

\begin{figure}[t]
\centering\includegraphics[width=0.85\linewidth]{figures/fig_decomp.pdf}
\caption{State minus pooled envelope (difference in mean per-district AUC). Thick bars: bootstrap over states; thin black bars: bootstrap over districts. Blue: state season; orange: national season. Out-of-time and ICRISAT runs use the state season and district intervals only.}\label{fig:decomp}
\end{figure}

\subsection{Choice of K}
\begin{figure}[t]
\centering\includegraphics[width=0.98\linewidth]{figures/fig_k_data.pdf}
\caption{Left: mean AUC of the state envelope as a function of $K$ ($K=\infty$ is the pooled envelope), with the state season and with one national season; horizontal lines: pooled envelope. Right: AUC when a fraction of the training districts is used (state season; one random split).}\label{fig:k}
\end{figure}
With the state season, the AUC is <<num(REV['K_sweep_random']['0.0']['state_s'])>> at $K=0$, <<num(REV['K_sweep_random']['5.0']['state_s'])>> at $K=5$, <<num(REV['K_sweep_random']['20.0']['state_s'])>> at $K=20$, <<num(REV['K_sweep_random']['50.0']['state_s'])>> at $K=50$ and <<num(REV['K_sweep_random']['1000000000.0']['state_s'])>> for the pooled envelope (Figure~\ref{fig:k}, left). Values of $K$ from 5 to 20 agree to within <<'%.3f' % (max(REV['K_sweep_random'][k]['state_s'] for k in ('5.0','10.0','20.0')) - min(REV['K_sweep_random'][k]['state_s'] for k in ('5.0','10.0','20.0')))>>, so $K=20$ is not uniquely best. Nested cross-validation chose $K=<<int(REV['nested_K_random']['chosen_K'][0]) if len(set(REV['nested_K_random']['chosen_K']))==1 else 'varying'>>$ in all five outer folds and gave <<m('nested_K_random','state_s')>>, against <<m('random_base','state_s')>> for $K=20$. With the national season, the state envelope sits below the pooled one for $K$ up to 10 (<<num(REV['K_sweep_random']['10.0']['state_n'])>> against <<num(REV['K_sweep_random']['10.0']['pooled_n'])>> at $K=10$) and is about level at $K=20$ (<<num(REV['K_sweep_random']['20.0']['state_n'])>>).

\subsection{Controls}
\begin{figure}[t]
\centering\includegraphics[width=0.98\linewidth]{figures/fig_controls.pdf}
\caption{Other paired contrasts (random folds): thick bars bootstrap over states, thin bars over districts; the last row is the leave-one-state-out test with the regional prior (district bootstrap).}\label{fig:controls}
\end{figure}
Figure~\ref{fig:controls} shows four controls. First, the state envelope beats a shuffled-state placebo by <<prm('random_base','state_s minus shuffled_strict_s')>> (state season) and <<prm('random_base','state_n minus shuffled_strict_n')>> (national season), so the state's own data matter. The placebo itself scores <<m('random_base','shuffled_strict_s')>>, above FAO-style thresholds (<<m('random_base','FAO_s')>>), because any observed envelope says something about which crops grow in India. Second, a climate-free indicator of whether the state records the crop scores <<m('random_base','presence_indicator')>>, which is <<prm('random_base','presence_indicator minus state_s')>> above the state envelope (<<iv('random_base','presence_indicator minus state_s')>>). Third, the crop's share of state land scores <<m('random_base','practice_only')>>. Fourth, classifiers on the same two climate variables score <<rob('random_district_folds','logistic_climate')>> (logistic) and <<rob('random_district_folds','forest_climate')>> (forest), and <<rob('random_district_folds','logistic_state')>> and <<rob('random_district_folds','forest_state')>> with a state indicator, so the state envelopes are not the best predictors. That a climate-only forest beats the envelope suggests that part of the climate signal is nonlinear or involves interactions that a trapezoid cannot capture.

\subsection{Unseen states}
For a state with no data of its own, a regional prior built from the other states of the same region scores <<old(ALOS['auc']['regional_prior_neighbour_states'])>>. The pooled envelope of all other states scores <<old(ALOS['auc']['pooled_observed_other_states'])>> (difference <<sg(ALOS['paired']['regional_prior_neighbour_states minus pooled_observed_other_states']['mean'])>>, interval <<sg(ALOS['paired']['regional_prior_neighbour_states minus pooled_observed_other_states']['ci95'][0])>> to <<sg(ALOS['paired']['regional_prior_neighbour_states minus pooled_observed_other_states']['ci95'][1])>>), and FAO-style thresholds score <<old(ALOS['auc']['FAO'])>>. The regional prior beats the expert-style table but loses to the pool, which comes from more districts. The regions are our own coarse grouping, not official agro-climatic zones.

\subsection{Data efficiency}
With 5\% of the training districts, the state envelope scores <<old(AEFF['0.05']['auc']['state_matrix'])>>, the pooled envelope <<old(AEFF['0.05']['auc']['pooled_observed'])>> and a logistic regression with a state indicator <<old(AEFF['0.05']['auc']['logistic_state_aware'])>>. With all of them the values are <<old(AEFF['1.0']['auc']['state_matrix'])>>, <<old(AEFF['1.0']['auc']['pooled_observed'])>> and <<old(AEFF['1.0']['auc']['logistic_state_aware'])>> (Figure~\ref{fig:k}, right). Shrinkage was meant to help when data are scarce, but at 5\% the state envelope cannot be told apart from the pooled one.

\section{Discussion}
State-specific envelopes do capture some state-specific structure, but in this evaluation most of it is information about where, and in which season, a crop is recorded, not a better description of its climate range. The envelopes are readable, which a forest is not, but we did not test whether agronomists find them useful or can edit them, so we make no claim about usability. We see them as one transparent ingredient with measured limits. They transfer poorly to states without data.

\section{Limitations}
\begin{itemize}\setlength\itemsep{1pt}
\item \textbf{Grown is not suited.} Labels are area records, shaped by irrigation, markets and habit. Envelopes for irrigated crops (for example rice rainfall in some states) describe where the crop is irrigated.
\item \textbf{Season information.} The state season is derived from labels. The out-of-time and ICRISAT checks use it and cannot separate it from the envelope.
\item \textbf{Fit set.} Envelopes use every district that records any positive area of the crop, not only growing districts. Fitting only on growing districts gave a state envelope of <<m('fit_on_grown_only_random','state_s')>>.
\item \textbf{Dependence and independence.} Spatial blocks are formed within states; national blocks remove cross-border neighbours but use five arbitrary clusters. Intervals over states rest on <<N_STATES>> clusters. The out-of-time test changes only the labels, and ICRISAT overlaps APY.
\item \textbf{Shrinkage theory.} $K$ is not derived from within-state and between-state variance, and we did not verify the exact formula in the cited credibility papers.
\item \textbf{Ties and metric.} Envelope scores are exactly zero outside the envelope, so many scores tie and AUCs are coarse. Mean per-district AUC also weights districts equally, whatever the number of crops scored.
\item \textbf{Regions and scope.} Six self-defined regions, one country, and two climate variables taken from reanalysis values at centroids.
\item \textbf{Literature.} The novelty statement rests on a limited search, and several sources were read as abstracts only.
\end{itemize}

\section{Conflict of interest and intended use}
The authors built the app that contains the national and state tables, designed the analysis after seeing early results (the repository history shows this), and no outside group has reproduced it. The repository's app shows the state tables under an experimental label, with a note that a crop being grown is not the same as suiting a field. They are not in the publicly deployed version and should not be used to recommend crops to farmers. A rarely grown crop is not necessarily unsuitable, the data end in 2014, the within-state climate signal is weak, and the tables favour incumbent crops. Native speakers have not yet checked the translations of the caution.

\section{Data and code availability}\label{sec:avail}
Code, result files and manifests are in the project repository. The APY mirror's MIT licence covers its code and not the original statistics, whose licence we have not verified. A third-party repository reports the ICRISAT dataset \cite{dld21} as CC BY 4.0, and we have not confirmed this with ICRISAT. NASA POWER requires citation with the version and access date \cite{nasapower}. We therefore do not release the state tables as a stand-alone dataset, and we suggest that any release wait until the original licences are confirmed from their primary pages.

\section{Conclusion}
Shrinking state percentiles toward a pooled envelope gives a modest, reproducible advantage over the pooled envelope when the state's own season is used, and none that we can demonstrate without it. The state envelope beats a placebo but not a climate-free presence indicator or a classifier, it is insensitive to $K$ between 5 and 20, and it does not transfer to unseen states. State specificity in crop climate envelopes is mostly state-specific seasonal information, and it should be reported and tested as such.

%%BIBLIOGRAPHY%%
\end{document}

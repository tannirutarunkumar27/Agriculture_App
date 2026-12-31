\documentclass[11pt,a4paper]{article}
\usepackage[utf8]{inputenc}
\usepackage{microtype}
\usepackage[margin=2.4cm]{geometry}
\usepackage{graphicx,booktabs,amsmath,amssymb,xcolor,array,caption,float}
\usepackage[colorlinks=true,linkcolor=blue!50!black,citecolor=blue!50!black,urlcolor=blue!50!black]{hyperref}
\captionsetup{font=small,labelfont=bf}
\setlength{\parskip}{3pt}
\newcommand{\auc}{AUC}
\title{What Does Presence AUC Measure? Prevalence Baselines and Climate Priors\\ for Crop Suitability in Indian Districts}
\author{G.~Sai Sagar, M.~Guna Varshith, T.~V.~Tarun Kumar\\[2pt]\small Affiliations and corresponding-author details to be added by the authors}
\date{Manuscript draft, December 2026 (not peer reviewed)}
\begin{document}
\maketitle

\begin{abstract}
Crop recommenders and suitability priors are often judged by how well they separate crops that are grown in a place from crops that are not. Using crop-area records for <<N_DIST>> Indian districts (2001--2014), we show that this test mainly rewards knowledge of what is commonly grown nearby. Scored by the area under the ROC curve (AUC) per district, a lookup of each crop's share of its state's cropped area reaches <<m('random_base','practice_only')>>, and a climate-free indicator of whether the state records the crop at all reaches <<m('random_base','presence_indicator')>>. A national table of FAO-style temperature and rainfall thresholds reaches <<m('random_base','FAO_s')>>; envelopes learned from observed area reach <<m('random_base','pooled_s')>> (pooled over India) and <<m('random_base','state_s')>> (per state); a climate-only random forest reaches <<rob('random_district_folds','forest_climate')>>. The per-state advantage over the pooled envelope depends on giving it the state's own growing season (<<prm('random_base','state_s minus pooled_s')>> with it, <<prm('random_base','state_n minus pooled_n')>> without it). For one crop in one state, a question that prevalence cannot answer, thresholds and envelopes are weak (AUC <<rw('random_district_folds','FAO')>>--<<rw('random_district_folds','state_matrix')>> with random folds, <<wc('spatial_base','FAO_s','cell_ci').split(' ')[0]>> and <<wc('spatial_base','state_s','cell_ci').split(' ')[0]>> with spatial blocks) and a climate-only random forest reaches <<rw('random_district_folds','forest_climate')>> (<<rw('spatially_blocked_folds','forest_climate')>>). When whole regions are held out together, prevalence falls to <<m('spatial_national_blocks','practice_only')>> and none of the methods run exceeds <<m('spatial_national_blocks','state_s')>>, so these baselines are interpolation tools. Presence in area records is not agronomic suitability. We recommend that studies scoring suitability priors by presence report a prevalence baseline, a climate-free presence baseline and a within-state test.
\end{abstract}

\noindent\textbf{Keywords:} crop suitability; evaluation; baselines; AUC; spatial cross-validation; FAO Ecocrop; India

\section{Introduction}
Which crops suit a place? Many crop recommenders and suitability tools answer with a table of climate ranges per crop, such as the FAO Ecocrop thresholds \cite{ecocrop}, or with a classifier trained on where crops are grown. A common way to check such a tool is to ask how well it separates the crops that farmers actually grow in a district from the crops they do not. Studies using random splits of public recommendation tables report accuracies of 96\% to 99.5\%; when a time-ordered split is applied, random-forest accuracy on one such table fell from 99.96\% to 78.55\% \cite{sam25}. Another audit found that a historical-mean lookup almost matches a random forest for crop yield and beats it under a temporal split \cite{yadav26}. These results suggest that simple lookups can be strong baselines in agricultural prediction. We ask the analogous question for suitability priors scored by presence.

\textbf{Research questions.} (RQ1) How much of the presence AUC of a suitability prior is reached by knowing only what is commonly grown in the state, without any climate? (RQ2) How do a national table of expert-style thresholds, envelopes learned from observed area and flexible classifiers compare, including in a test that prevalence cannot answer (one crop in one state: which districts grow it)? (RQ3) Do the conclusions survive spatially blocked folds, an out-of-time split, a second dataset, a different label threshold, a different temperature rule and state-level (not only district-level) resampling?

\textbf{Contributions.} (i) We quantify prevalence and climate-free presence baselines for crop presence in Indian districts. (ii) We separate the contribution of the state's own growing season from that of climate envelopes. (iii) We report a within-state, one-crop test and its spatial-block variant. (iv) We state clearly what these labels can and cannot show. We do not propose a new model.

\textbf{Overlap statement.} A companion manuscript examines the construction of state-specific envelopes with shrinkage. It uses the same district data; the baseline numbers for FAO-style thresholds and for pooled and state envelopes in Table~\ref{tab:main} overlap with its results, and we declare this here. All other analyses in this paper are not in the companion.

\section{Background and related work}
\paragraph{Popularity baselines.} In recommender systems, a recommender that simply ranks items by popularity is a long-standing strong baseline for top-$N$ tasks \cite{cremonesi10}. A state-level crop share plays the same role here.

\paragraph{Evaluation of distribution models.} Species-distribution modelling has a long literature on evaluation with presence data. The AUC depends on the extent of the study area because extent changes the number of easy absences \cite{lobo08}, and it favours models of the realized over the potential distribution \cite{jv12}; precision--recall variants behave differently under rarity \cite{sofaer19}. Prevalence effects are documented mainly for threshold-based statistics: kappa varies with prevalence, and the true skill statistic (TSS) is independent of prevalence in theory but behaves differently without quality absence data \cite{allouche06,leroy18}. We therefore do not claim that AUC is mathematically prevalence-dependent. Our claim is empirical: in this setting, the ranking of crops within a district is largely explained by a category-level prior.

\paragraph{Null models and placebos.} Pseudo-predictors derived from paintings gave models that were rated as good as models with real climate \cite{fourcade18}; null models matched climate envelopes for most European bird species \cite{beale08}; and spatial interpolation rivalled niche-based models in other comparisons \cite{bahn07}. Flexible methods usually beat envelope-style models for presence data \cite{elith06}.

\paragraph{Spatial validation.} Random cross-validation overstates skill when data are spatially structured \cite{roberts17}, sometimes dramatically \cite{ploton20}, and random splits were reported to overstate AUC by up to 0.16 against spatially blocked ones \cite{koldas25}; tools exist to build blocks \cite{valavi19} and to judge where a model applies \cite{meyerpebesma21}. We use blocks of districts inside each state; neighbours across a state border can remain in training, which we list as a limitation.

\paragraph{Crop suitability and Ecocrop.} The Ecocrop model describes crops by temperature and rainfall ranges \cite{ecocrop}. Its calibration from georeferenced records for sorghum used histogram modes of climate at presence points, evaluated by true-positive and false-negative rates against statistics that included Indian districts; the authors note that the FAO parameter sets had not been validated \cite{rv13}. A study of 41 Danish specialty crops reports a mean AUC of 0.56 for Ecocrop against 0.70 for Maxent on presence and absence points \cite{moller21}. Another combined expert thresholds with more than 100{,}000 occurrence records for 40 crops \cite{jahanshiri20}. Global studies of crop climatic niches under warming are related work \cite{heikonen25,kummu21}. Our test differs in region (India), unit (district area records), label (area share) and scope (a within-state, one-crop test).

\paragraph{Search statement.} In a logged search of OpenAlex and Crossref (27 queries plus targeted lookups, 26--27 December 2026) we found no crop-suitability study that scores climate or threshold priors against a state-level prevalence lookup in a presence-AUC framework; the nearest work is \cite{yadav26}, which audits recommendation accuracy and yield. The search did not cover Scopus or Google Scholar, so we make no priority claim.

\section{Data}
\paragraph{Crop area.} District-level crop area for 2001--2014 comes from the Area--Production--Yield (APY) records of the Directorate of Economics and Statistics, as distributed in a public mirror covering 1997--2015. The mirror's licence covers its repository code and not the underlying statistics; the original licence has not been verified (Section~\ref{sec:avail}). Of the <<N_DIST_APP>> districts in the app's district table, <<N_DIST>> in <<N_STATES>> states had matching records after normalising names (accents, punctuation, ``and'' versus ``\&'') and fuzzy matching within the state (similarity $\geq 0.85$); <<N_UNMATCHED>> distinct APY district names could not be matched. The district list and the unmatched names are in the repository (\texttt{knowledge/data\_manifest}). Boundary changes between years are not modelled, so some matches may combine or split districts.

\paragraph{Label.} A crop is ``grown'' in a district when its area is at least 0.5\% of the district's cropped area in 2001--2014. Section~\ref{sec:sens} varies this threshold. Of the 33 crops that can be matched to the app's crop list, 25 satisfy the evaluation rule (at least 8 growing and 3 non-growing training districts) in every fold and are scored.

\paragraph{Climate.} Temperature and rainfall are monthly normals from NASA POWER at each district's centroid \cite{nasapower}; the pull date and API version must be recorded in the repository before submission. Each crop has a season (kharif, rabi, summer or whole-year) from the APY season field. The ``national season'' of a crop is its modal season over training districts; the ``state season'' is its modal season over the training districts of the state, falling back to the national one.

\begin{figure}[t]
\centering\includegraphics[width=0.98\linewidth]{figures/fig_maps.pdf}
\caption{Share of each state's cropped area under rice, wheat and cotton (APY, 2001--2014), drawn at the centroids of the <<N_DIST>> analysed districts. Grey crosses: districts without matching records. All districts of a state share one value, and colour scales differ by panel. Crop area is organised by state, which is the pattern a prevalence baseline uses.}\label{fig:maps}
\end{figure}

\paragraph{FAO-style thresholds.} The ``FAO-style'' table is the national four-parameter table (minimum, optimum low, optimum high, maximum for season temperature and annual rainfall) shipped with our app, compiled from FAO Ecocrop and ICAR sources at app build time. It was not re-derived from the raw Ecocrop database, and we could not open the FAO pages to check individual values; per-crop values are in the repository (\texttt{lovable-app/src/data/engine-data.json}). All statements about ``FAO-style thresholds'' refer to this table scored with the app's rule, not to Ecocrop itself.

\paragraph{Second dataset.} For replication we use 17 crops and 259 districts of the ICRISAT District Level Database \cite{dld21}. It is built from overlapping official statistics, so it is a check of robustness to file and crop set, not an independent test.

\section{Methods}\label{sec:methods}
\begin{figure}[t]
\centering\includegraphics[width=0.98\linewidth]{figures/fig_design.pdf}
\caption{Study design. Priors and baselines are scored for each district and crop against one label. Two tests ask different questions, and the validation protocols apply to both.}\label{fig:design}
\end{figure}

\paragraph{Priors and baselines.} (i) \emph{FAO-style thresholds} as above. (ii) \emph{Pooled observed envelope}: for each crop, the area-weighted 5th, 25th, 75th and 95th percentiles of the season temperature range (both ends) and annual rainfall over the training districts that record the crop. (iii) \emph{State envelope}: the same percentiles within a state, blended with the pooled envelope by the weight $w=n/(n+K)$ with $K=20$ and $n$ the number of districts in the state that record the crop; states with $n<5$ keep the pooled envelope. (iv) \emph{Shuffled-state placebo}: the envelope of a randomly chosen other state that has an envelope for that crop, averaged over eight draws. (v) \emph{Prevalence}: the crop's share of the state's cropped area in the training districts. (vi) \emph{Presence indicator}: the share of the state's training districts that record the crop at all, with no climate and no area. (vii) \emph{Logistic regression} and \emph{random forest} (120 trees, minimum leaf 3) per crop on season temperature range and rainfall, with or without a state indicator. An envelope is turned into a score as in the app: the trapezoid score of the season's minimum and maximum monthly mean temperature and of annual rainfall, taking the worst of the three. Each envelope method is scored twice, with the state season and with the national season.

\paragraph{Tests.} \emph{Test 1}: for each held-out district, the AUC of the scores across crops, with grown crops as positives; we average over districts. Districts in which all or none of the scored crops are grown are skipped, and tied scores receive half credit; because a trapezoid score is exactly zero outside the envelope, many envelope scores tie, which makes envelope AUCs coarse. \emph{Test 2}: for each state--crop cell with at least three growing and three non-growing held-out districts (232 cells), the AUC across districts; we average over cells.

\paragraph{Protocols.} (a) \emph{Random folds}: five folds within each state. (b) \emph{Spatial blocks}: inside each state, districts are clustered by centroid (k-means, up to five clusters, fewer in small states; states too small to cluster use random folds) and each cluster is one test fold. (b$'$) \emph{National blocks}: k-means with five clusters over all district centroids, each cluster one test fold, so whole regions are held out together and states can be split; state-level shares and seasons then come from other regions. (c) \emph{Out of time}: on the same held-out districts, fit with labels of 2001--2008 and score labels of 2009--2014; climate normals are fixed, so only the labels change. (d) \emph{ICRISAT}. Every quantity (envelopes, shares, seasons, classifiers) is fitted on training districts only.

\paragraph{Statistics.} Intervals are 95\% percentile bootstrap intervals, resampling either districts or, to respect clustering, whole states (<<N_STATES>> clusters). Differences are paired. We apply no multiplicity correction; intervals are descriptive and we avoid the word ``significant''. $K$ was fixed at 20 in advance of this paper; Section~\ref{sec:sens} also reports $K$ chosen by nested cross-validation.

\section{Results}
\subsection{Across crops, prevalence and presence dominate}
\begin{table}[t]
\centering\small
\caption{Mean per-district AUC across 25 crops (Test 1). Intervals: bootstrap over states for rows marked with no symbol; $^\dagger$ bootstrap over districts (classifiers were not re-run with state-level resampling). Chance is 0.5. National blocks hold out whole regions (Section~\ref{sec:methods}).}\label{tab:main}
\begin{tabular}{@{}p{4.4cm}ccc@{}}\toprule
Method & Random folds & Spatial blocks & National blocks\\\midrule
FAO-style thresholds (state season) & <<sci('random_base','FAO_s')>> & <<sci('spatial_base','FAO_s')>> & <<sci('spatial_national_blocks','FAO_s')>>\\
FAO-style, national season & <<sci('random_base','FAO_n')>> & <<sci('spatial_base','FAO_n')>> & <<sci('spatial_national_blocks','FAO_n')>>\\
Shuffled-state placebo (state season) & <<sci('random_base','shuffled_strict_s')>> & <<sci('spatial_base','shuffled_strict_s')>> & <<sci('spatial_national_blocks','shuffled_strict_s')>>\\
Pooled observed envelope (state season) & <<sci('random_base','pooled_s')>> & <<sci('spatial_base','pooled_s')>> & <<sci('spatial_national_blocks','pooled_s')>>\\
Pooled envelope, national season & <<sci('random_base','pooled_n')>> & <<sci('spatial_base','pooled_n')>> & <<sci('spatial_national_blocks','pooled_n')>>\\
State envelope (state season) & <<sci('random_base','state_s')>> & <<sci('spatial_base','state_s')>> & <<sci('spatial_national_blocks','state_s')>>\\
State envelope, national season & <<sci('random_base','state_n')>> & <<sci('spatial_base','state_n')>> & <<sci('spatial_national_blocks','state_n')>>\\\midrule
State records the crop (no climate) & <<sci('random_base','presence_indicator')>> & <<sci('spatial_base','presence_indicator')>> & <<sci('spatial_national_blocks','presence_indicator')>>\\
Crop's share of state land (no climate) & <<sci('random_base','practice_only')>> & <<sci('spatial_base','practice_only')>> & <<sci('spatial_national_blocks','practice_only')>>\\\midrule
Logistic regression, climate only$^\dagger$ & <<robci('random_district_folds','logistic_climate')>> & <<robci('spatially_blocked_folds','logistic_climate')>> & not run\\
Random forest, climate only$^\dagger$ & <<robci('random_district_folds','forest_climate')>> & <<robci('spatially_blocked_folds','forest_climate')>> & not run\\
Logistic regression + state$^\dagger$ & <<robci('random_district_folds','logistic_state')>> & <<robci('spatially_blocked_folds','logistic_state')>> & not run\\
Random forest + state$^\dagger$ & <<robci('random_district_folds','forest_state')>> & <<robci('spatially_blocked_folds','forest_state')>> & not run\\\bottomrule
\end{tabular}
\end{table}

Table~\ref{tab:main} and Figure~\ref{fig:ladder} give the main comparison (Figure~\ref{fig:maps} shows why state-level prevalence is informative). With random folds, a crop's share of state land reaches <<m('random_base','practice_only')>> and the climate-free presence indicator <<m('random_base','presence_indicator')>>, against <<m('random_base','FAO_s')>> for FAO-style thresholds and <<m('random_base','state_s')>> for the state envelope. The presence indicator exceeds the state envelope by <<prm('random_base','presence_indicator minus state_s')>> (interval over states <<iv('random_base','presence_indicator minus state_s')>>). Prevalence adds a further <<prm('random_base','practice_only minus presence_indicator')>> over presence. Climate does carry information: a climate-only random forest reaches <<rob('random_district_folds','forest_climate')>>, slightly above prevalence, and adding a state indicator lifts it to <<rob('random_district_folds','forest_state')>>. The paired gain of the state-aware forest over prevalence is <<robp('random_district_folds','forest_state minus practice_only')>>. So prevalence and presence are hard to beat with a trapezoid envelope, but not with a flexible classifier.

\begin{figure}[t]
\centering\includegraphics[width=0.98\linewidth]{figures/fig_ladder.pdf}
\caption{Mean per-district AUC across 25 crops for all methods, ordered by the random-fold value. Filled markers: random held-out districts; open markers: spatially blocked folds; bars: 95\% bootstrap intervals over districts. Methods without climate (presence indicator, prevalence) rank above the trapezoid envelopes.}\label{fig:ladder}
\end{figure}

With spatial blocks inside states every envelope method loses a little, the order is unchanged, and the state envelope's lead over the pooled one shrinks (Table~\ref{tab:main}). FAO-style thresholds remain far below observed envelopes: the pooled envelope with the national season is <<pr('random_base','pooled_n minus FAO_n')>> above FAO-style thresholds scored the same way (random folds; interval over states).

\paragraph{Holding out whole regions.} With national blocks (last column of Table~\ref{tab:main}) the picture changes. The prevalence lookup falls to <<m('spatial_national_blocks','practice_only')>> and the presence indicator to <<m('spatial_national_blocks','presence_indicator')>>, because most of a held-out district's state is held out with it; the state envelope scores <<m('spatial_national_blocks','state_s')>>, the pooled envelope <<m('spatial_national_blocks','pooled_s')>> and FAO-style thresholds <<m('spatial_national_blocks','FAO_s')>>. Observed envelopes keep a modest lead over thresholds (pooled minus FAO-style with the national season <<pr('spatial_national_blocks','pooled_n minus FAO_n')>>), and the state envelope is level with the pooled one (<<pr('spatial_national_blocks','state_s minus pooled_s')>>). In the within-state test, FAO-style thresholds, the pooled envelope and the state envelope score <<wc('spatial_national_blocks','FAO_s').split(' ')[0]>>, <<wc('spatial_national_blocks','pooled_s').split(' ')[0]>> and <<wc('spatial_national_blocks','state_s').split(' ')[0]>>. State-level lookups are therefore interpolation tools: they work when other districts of the same state are known, not for a new region.

\subsection{The state envelope's advantage depends on the state's own season}
Table~\ref{tab:season} separates the envelope from the season. With the state season, the state envelope is <<prm('random_base','state_s minus pooled_s')>> above the pooled envelope with random folds (interval over states <<iv('random_base','state_s minus pooled_s')>>) and <<prm('spatial_base','state_s minus pooled_s')>> with spatial blocks (<<iv('spatial_base','state_s minus pooled_s')>>). With the national season, which carries no state information, the difference is <<prm('random_base','state_n minus pooled_n')>> (<<iv('random_base','state_n minus pooled_n')>>) and <<prm('spatial_base','state_n minus pooled_n')>> (<<iv('spatial_base','state_n minus pooled_n')>>). The state season is derived from where the crop is recorded in the state's training districts, so it carries label information of its own; the envelope itself adds little once that information is withheld. The state envelope beats a shuffled-state placebo with either season (<<prm('random_base','state_s minus shuffled_strict_s')>> and <<prm('random_base','state_n minus shuffled_strict_n')>>, random folds), so the state's own data matter, but this contrast mostly reflects that another state's envelope is a poor description of this state.

\begin{table}[t]
\centering\small
\caption{Paired differences in mean per-district AUC (95\% bootstrap interval over states).}\label{tab:season}
\begin{tabular}{@{}p{6.3cm}cc@{}}\toprule
Contrast & Random folds & Spatial blocks\\\midrule
State minus pooled envelope, state season & <<pr('random_base','state_s minus pooled_s')>> & <<pr('spatial_base','state_s minus pooled_s')>>\\
State minus pooled envelope, national season & <<pr('random_base','state_n minus pooled_n')>> & <<pr('spatial_base','state_n minus pooled_n')>>\\
State minus shuffled placebo, state season & <<pr('random_base','state_s minus shuffled_strict_s')>> & <<pr('spatial_base','state_s minus shuffled_strict_s')>>\\
State season minus national season, state envelope & <<pr('random_base','state_s minus state_n')>> & <<pr('spatial_base','state_s minus state_n')>>\\
Presence indicator minus state envelope & <<pr('random_base','presence_indicator minus state_s')>> & <<pr('spatial_base','presence_indicator minus state_s')>>\\
Prevalence minus presence indicator & <<pr('random_base','practice_only minus presence_indicator')>> & <<pr('spatial_base','practice_only minus presence_indicator')>>\\\bottomrule
\end{tabular}
\end{table}

\subsection{Within a state, for one crop, every climate method is weak}
\begin{table}[t]
\centering\small
\caption{Test 2: mean AUC across held-out districts for one crop in one state (232 state--crop cells). Intervals: bootstrap over cells; the paired rows also give the interval over states. Prevalence and presence are constant within a state and are therefore not defined here.}\label{tab:within}
\begin{tabular}{@{}p{5.2cm}cc@{}}\toprule
Method & Random folds & Spatial blocks\\\midrule
FAO-style thresholds & <<wc('random_base','FAO_s')>> & <<wc('spatial_base','FAO_s')>>\\
Pooled observed envelope & <<wc('random_base','pooled_s')>> & <<wc('spatial_base','pooled_s')>>\\
State envelope & <<wc('random_base','state_s')>> & <<wc('spatial_base','state_s')>>\\
Logistic regression, climate & <<num(ROB['random_district_folds']['within_state_one_crop']['auc']['logistic_climate']['mean'])>> & <<num(ROB['spatially_blocked_folds']['within_state_one_crop']['auc']['logistic_climate']['mean'])>>\\
Random forest, climate & <<num(ROB['random_district_folds']['within_state_one_crop']['auc']['forest_climate']['mean'])>> & <<num(ROB['spatially_blocked_folds']['within_state_one_crop']['auc']['forest_climate']['mean'])>>\\\midrule
State minus pooled envelope & <<wp('random_base','state_s minus pooled_s')>> & <<wp('spatial_base','state_s minus pooled_s')>>\\
State envelope minus FAO-style & <<wp('random_base','state_s minus FAO_s')>> & <<wp('spatial_base','state_s minus FAO_s')>>\\
Pooled envelope minus FAO-style & <<wp('random_base','pooled_s minus FAO_s')>> & <<wp('spatial_base','pooled_s minus FAO_s')>>\\\bottomrule
\end{tabular}
\end{table}

When prevalence cannot help, the trapezoid methods are close to each other and to chance (Table~\ref{tab:within}, Figure~\ref{fig:within}). FAO-style thresholds score <<wc('random_base','FAO_s').split(' ')[0]>> and the state envelope <<wc('random_base','state_s').split(' ')[0]>> with random folds; with spatial blocks they score <<wc('spatial_base','FAO_s').split(' ')[0]>> and <<wc('spatial_base','state_s').split(' ')[0]>>. The paired difference between the state envelope and FAO-style thresholds is <<wp('random_base','state_s minus FAO_s','cell_ci')>> over cells and <<wp('random_base','state_s minus FAO_s')>> over states; its interval over states includes zero, so we do not claim that one is better. A random forest on the same two climate variables scores <<rw('random_district_folds','forest_climate')>> with random folds and <<rw('spatially_blocked_folds','forest_climate')>> with spatial blocks, so more of the within-state signal is available to a nonlinear model than to a trapezoid. We caution that cell scores pool predictions from models fitted on different folds, and that the 232 cells overlap (some states contribute many cells), so the cell-level intervals are optimistic.

\begin{figure}[t]
\centering\includegraphics[width=0.85\linewidth]{figures/fig_within.pdf}
\caption{Test 2 (one crop in one state): mean AUC with 95\% bootstrap intervals over cells. Filled markers: random folds; open markers: spatial blocks.}\label{fig:within}
\end{figure}

\subsection{Out-of-time and second-dataset checks}
\begin{table}[t]
\centering\small
\caption{Across-crop AUC out of time (fit 2001--2008, label 2009--2014; <<AOOT['districts']>> districts) and on the ICRISAT dataset (<<AICR['districts']>> districts, 17 crops). Both use the state season; intervals are bootstrap over districts. Placebo: one random other state.}\label{tab:oot}
\begin{tabular}{@{}p{5.4cm}cc@{}}\toprule
Method & Out of time & ICRISAT\\\midrule
FAO-style thresholds & <<old(AOOT['auc']['FAO'])>> & <<old(AICR['auc']['FAO'])>>\\
Pooled observed envelope & <<old(AOOT['auc']['pooled_observed'])>> & <<old(AICR['auc']['pooled_observed'])>>\\
State envelope & <<old(AOOT['auc']['state_matrix'])>> & <<old(AICR['auc']['state_matrix'])>>\\
Shuffled-state placebo & <<old(AOOT['auc']['shuffled_state'])>> & <<old(AICR['auc']['shuffled_state'])>>\\
Crop's share of state land & <<old(OOT['auc']['practice_only'])>> & <<old(ICR['auc']['practice_only'])>>\\
Logistic regression, climate & <<old(AOOT['auc']['logistic_pooled'])>> & <<old(AICR['auc']['logistic_pooled'])>>\\\midrule
State minus pooled envelope & <<oldp(AOOT['paired']['state_matrix minus pooled_observed'])>> & <<oldp(AICR['paired']['state_matrix minus pooled_observed'])>>\\\bottomrule
\end{tabular}
\end{table}
The ordering of methods is the same out of time and on ICRISAT (Table~\ref{tab:oot}): thresholds lowest, then pooled and state envelopes, then prevalence. The out-of-time test changes only the labels, because climate normals span 2001--2025, and the ICRISAT data overlap the APY statistics; neither is an independent replication.

\subsection{Sensitivity analyses}\label{sec:sens}
\begin{table}[t]
\centering\small
\caption{Sensitivity of Test 1 (random folds, mean per-district AUC). The last column is the paired state-minus-pooled difference with the national season (no state information).}\label{tab:sens}
\begin{tabular}{@{}p{5.1cm}ccccc@{}}\toprule
Variant & FAO-style & Pooled & State & Presence & State$-$pooled (nat.)\\\midrule
Base (threshold 0.5\%, $K=20$) & <<m('random_base','FAO_s')>> & <<m('random_base','pooled_s')>> & <<m('random_base','state_s')>> & <<m('random_base','presence_indicator')>> & <<prm('random_base','state_n minus pooled_n','district_ci')>>\\
Label threshold 0.1\% & <<m('label_threshold_0.001','FAO_s')>> & <<m('label_threshold_0.001','pooled_s')>> & <<m('label_threshold_0.001','state_s')>> & <<m('label_threshold_0.001','presence_indicator')>> & <<prm('label_threshold_0.001','state_n minus pooled_n','district_ci')>>\\
Label threshold 1\% & <<m('label_threshold_0.01','FAO_s')>> & <<m('label_threshold_0.01','pooled_s')>> & <<m('label_threshold_0.01','state_s')>> & <<m('label_threshold_0.01','presence_indicator')>> & <<prm('label_threshold_0.01','state_n minus pooled_n','district_ci')>>\\
Label threshold 2\% & <<m('label_threshold_0.02','FAO_s')>> & <<m('label_threshold_0.02','pooled_s')>> & <<m('label_threshold_0.02','state_s')>> & <<m('label_threshold_0.02','presence_indicator')>> & <<prm('label_threshold_0.02','state_n minus pooled_n','district_ci')>>\\
Fit only on growing districts$^\ddagger$ & <<m('fit_on_grown_only_random','FAO_s')>> & <<m('fit_on_grown_only_random','pooled_s')>> & <<m('fit_on_grown_only_random','state_s')>> & <<m('fit_on_grown_only_random','presence_indicator')>> & <<prm('fit_on_grown_only_random','state_n minus pooled_n','district_ci')>>\\
Temperature as season mean & <<m('temperature_as_season_mean_random','FAO_s')>> & <<m('temperature_as_season_mean_random','pooled_s')>> & <<m('temperature_as_season_mean_random','state_s')>> & <<m('temperature_as_season_mean_random','presence_indicator')>> & <<prm('temperature_as_season_mean_random','state_n minus pooled_n','district_ci')>>\\
$K$ by nested cross-validation & <<m('nested_K_random','FAO_s')>> & <<m('nested_K_random','pooled_s')>> & <<m('nested_K_random','state_s')>> & <<m('nested_K_random','presence_indicator')>> & <<prm('nested_K_random','state_n minus pooled_n','district_ci')>>\\\bottomrule
\end{tabular}

\smallskip\noindent\footnotesize $^\ddagger$ The presence indicator then counts only growing districts, so it is close to a restatement of the label; ignore that cell.
\end{table}
Table~\ref{tab:sens} shows that the conclusions are stable. Raising the label threshold lowers FAO-style thresholds (<<m('label_threshold_0.001','FAO_s')>> at 0.1\% to <<m('label_threshold_0.02','FAO_s')>> at 2\%), because rarer crops are removed from the positives that thresholds ranked highest, and leaves the pooled and state envelopes nearly unchanged. Scoring temperature by the season mean (closer to the Ecocrop convention) does not rescue the thresholds: they fall from <<m('random_base','FAO_s')>> to <<m('temperature_as_season_mean_random','FAO_s')>>, so the app's min--max temperature rule is not what makes them weak. Fitting envelopes only on growing districts leaves the state envelope at <<m('fit_on_grown_only_random','state_s')>>. Choosing $K$ by nested cross-validation (3 inner folds over $K\in\{5,20,50\}$) selected $K=5$ in all five outer folds and gave <<m('nested_K_random','state_s')>>, essentially the same as $K=20$; the state-minus-pooled gain is insensitive to $K$ between 5 and 20.

\subsection{Yield check}
Among growing districts, the Spearman correlation of score with district yield, averaged over <<YLD['crops']>> crops with at least 30 such districts, is <<YLD['mean']['FAO']>> for FAO-style thresholds, <<YLD['mean']['pooled_observed']>> for the pooled envelope and <<YLD['mean']['state_matrix (fit only)']>> for the state envelope. These values are small and heterogeneous across crops; yield also depends on irrigation, inputs and management, and we do not interpret them further.

\section{Discussion}
\paragraph{What presence AUC measures.} A district grows a few crops that cover most of its area, and these are largely the crops that dominate the state. A model that knows only the state's crop mix therefore ranks crops well within a district, and even a climate-free ``is this crop recorded in the state'' indicator beats a trapezoid envelope. A suitability prior scored by presence should be compared with such baselines; otherwise the AUC mostly reports local practice.

\paragraph{Interpolation versus extrapolation.} Which benchmark is relevant depends on the use. Recommending crops in a state with recorded districts is an interpolation task, and prevalence and presence baselines are very strong. Recommending for a region with no records is extrapolation; there every method, including prevalence, is near <<m('spatial_national_blocks','pooled_s')>> and only observed envelopes keep a clear lead over thresholds.

\paragraph{Realized versus potential.} Ecocrop-style tables describe where a crop can grow, whereas area records show where it is grown, which also reflects markets, subsidies, irrigation and habit. A threshold table scoring poorly against area records is therefore not necessarily wrong about biology \cite{jv12}. Annual rainfall in particular is a poor descriptor for irrigated crops: Figure~\ref{fig:env} shows rice-rainfall optimum bands of <<'%.0f'%band('rice')[2]>>--<<'%.0f'%band('rice')[3]>> mm to <<'%.0f'%band('rice')[4]>>--<<'%.0f'%band('rice')[5]>> mm in the seven states with the most rice districts, against a national optimum of <<'%.0f'%band('rice')[0]>>--<<'%.0f'%band('rice')[1]>> mm. Such bands describe where rice is grown with irrigation and should not be read as agronomic advice.

\begin{figure}[t]
\centering\includegraphics[width=0.98\linewidth]{figures/fig_envelopes.pdf}
\caption{National table (grey) and state envelopes (blue) for the seven states with the most districts recording the crop (number of districts in brackets). Thick bars: optimum range; thin bars: minimum to maximum. State bands describe where the crop is grown, including with irrigation, and are not advice.}\label{fig:env}
\end{figure}

\paragraph{Recommendations.} When scoring suitability priors by presence: (1) report a prevalence baseline and a climate-free presence baseline built from the training region; (2) add a test that prevalence cannot answer, such as the within-state, one-crop test; (3) use spatially blocked folds and resample at the level of the clusters (here, states); (4) include a placebo prior in the same spirit as null models in distribution modelling; and (5) state how the season or any other label-derived setting was chosen.

\section{Limitations}
\begin{itemize}\setlength\itemsep{1pt}
\item \textbf{Grown is not suited.} Area reflects markets, subsidies, irrigation, rainfed versus irrigated systems, intercropping and habit. A fixed 0.5\% threshold under-counts minor and intercropped crops and treats perennials like annuals; Table~\ref{tab:sens} varies it but cannot remove the issue.
\item \textbf{Scope.} One country, district aggregates, 2001--2014 labels, two climate variables from reanalysis values at district centroids (which may misfit hill districts), and no soil or irrigation variables in this paper.
\item \textbf{App-derived thresholds.} The FAO-style table is the app's table; some entries are wide absolute extremes (for example very high maximum rainfall), which makes the score non-discriminating for those crops. A direct test with raw Ecocrop parameters is future work.
\item \textbf{Season and fitting.} The state season is label-derived (Section 5.2), and envelopes are fitted on every district that records any area of the crop, not only on growing districts (Table~\ref{tab:sens}). Seasons are fixed windows per crop.
\item \textbf{Spatial dependence.} Spatial blocks inside states leave neighbours across state borders in training; national blocks remove this but also remove same-state information, and block size (five clusters) is arbitrary. Intervals over states reflect only 27--32 clusters. The out-of-time and ICRISAT checks are not independent.
\item \textbf{Within-state test and ties.} Cells overlap and pool scores from differently fitted fold models, and tied zero scores make envelope AUCs coarse.
\item \textbf{Literature.} The novelty statement rests on a limited search; some cited works were read as abstracts only. District matching dropped <<N_DIST_APP-N_DIST>> of <<N_DIST_APP>> districts, which may bias the sample toward districts with stable names.
\end{itemize}

\section{Conflict of interest, intended use and ethics}
The authors built the app whose threshold table and state tables are evaluated here, and no one outside the team has reproduced the results; the analysis was designed after seeing early results, as described in the repository history. The results should not be used to recommend crops to farmers: a crop being grown in a state is not evidence that it suits a particular field, and being rarely grown does not make it unsuitable. No human-subject data were used.

\section{Data and code availability}\label{sec:avail}
Code, result files, the figure scripts, the analysed-district list and the unmatched-name list are in the project repository (folders \texttt{knowledge}, \texttt{papers}). The APY mirror is a GitHub repository whose MIT licence covers its code, not the original statistics; the licence of the original government data has not been verified, so we do not redistribute the raw file and recommend re-downloading the current APY file from the Open Government Data platform with an access date. The ICRISAT dataset \cite{dld21} is reported as CC BY 4.0 by a third-party repository; ICRISAT's own terms have not been verified. NASA POWER data must be cited with the version and access date required by the project \cite{nasapower}. We release derived envelope tables and scripts, not raw third-party files. The FAO-style table is in the repository.

\section{Conclusion}
For Indian district crop-area records, the ability to tell which crops are grown is mostly the ability to know what is commonly grown nearby: a state-level lookup reaches an AUC of <<m('random_base','practice_only')>> and a climate-free presence indicator <<m('random_base','presence_indicator')>>, above trapezoid envelopes learned from observed area and far above FAO-style thresholds, but only when other districts of the same state are known: with whole regions held out, prevalence falls to <<m('spatial_national_blocks','practice_only')>>. The per-state advantage of envelopes depends on state-specific season information, and for one crop within one state every climate method is weak. Studies that score suitability priors by presence should report such baselines and tests.

%%BIBLIOGRAPHY%%
\end{document}

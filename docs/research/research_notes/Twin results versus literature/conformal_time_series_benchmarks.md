# Conformal prediction / adaptive conformal inference for time series, soil moisture and environmental forecasting: benchmarks for the Paper 7 twin (and Paper 3)

Research date: 2026-12-06. Scope: 2019-2026 literature.

Verification labels used on every number:
- **full-text-verified**: I downloaded the PDF (via export.arxiv.org) and read the quoted passage or table.
- **abstract-verified**: the claim is in the abstract, returned by the arXiv, OpenAlex or Crossref API.
- **snippet-level, unverified**: it comes only from a web-search summary and I did not open the source.

Access limits in this session: arxiv.org, proceedings.neurips.cc, Semantic Scholar and ar5iv were blocked by the proxy. export.arxiv.org, Crossref and OpenAlex worked. Publisher pages (MDPI, Copernicus, IEEE) were not opened, so those items are abstract-level at best.

Our numbers, as given in the assignment (not independently checked here):
- Nominal level 90%.
- Static split conformal calibrated on March: coverage 0.36-0.89 on April, depending on method and horizon; farm 2 worst.
- ACI (gamma = 0.02, label-delay aware, half-width capped at the largest calibration score): 0.83-0.87 at 6-24 h, 0.55-0.64 at 72 h on farm 2.
- Interval width is about 3x MAE (5 pp wide when MAE is 1.65 pp).

---

## 1. What coverage and width do the core conformal / ACI papers report under shift, and how large is the typical coverage gap at long horizons or short windows?

### Takeaway
Published adaptive methods, run on real data with short test windows, typically land 1-7 points below nominal. Static split conformal under drift loses much more: published examples are 0.60-0.85 against a 0.90 target. A two-sided adaptive interval at 0.83-0.87 (our 6-24 h result) is therefore in line with published ACI-family numbers. Our 72 h result (0.55-0.64) is far worse than any adaptive-method result I found. The nearest published figures are non-adaptive split conformal under shift (0.60 on one M4 Daily base model) and the delayed-feedback regime in which ACI coverage degrades.

### Cited Findings

**Gibbs & Candes 2021 (ACI)**
- The paper guarantees long-run coverage "irrespective of the true data generating process" and models the shift as a learning problem in a single parameter. [arXiv 2106.00170 abstract](https://export.arxiv.org/abs/2106.00170) — abstract-verified.
- The experiments use gamma = 0.005 on market-volatility forecasting. Results are shown as local coverage frequency plots against a non-adaptive baseline, and I extracted no tabulated numbers. The paper notes ACI is limited when feedback arrives "in a delayed fashion or in large batches" and lists this as an open direction. [PDF text](https://export.arxiv.org/pdf/2106.00170) — full-text-verified.
- Bibliographic check: the arXiv API confirms title and authors. I found no NeurIPS 2021 record in Crossref/OpenAlex through my queries, so the venue rests on common knowledge. The 2022 follow-up (Gibbs & Candes, arXiv 2208.08401) is confirmed via OpenAlex.

**Zaffran, Feron, Goude, Josse, Dieuleveut 2022 (ICML; AgACI)**
- Sets: ACI is argued to be valid for general time-series dependence. The paper analyses how the learning rate gamma affects efficiency and proposes AgACI, a parameter-free aggregation over a grid of gamma values. The real-data case is French day-ahead electricity prices. [arXiv 2202.07282 abstract](https://export.arxiv.org/abs/2202.07282) — abstract-verified. OpenAlex lists ICML 2022.
- In the toy AR example with a 0.99 autocorrelation coefficient, the fraction of points covered was 72.6% for gamma = 0 (a rolling calibration set with no alpha update), 90% for gamma = 0.01 and 92% for gamma = 0.05. [PDF text](https://export.arxiv.org/pdf/2202.07282) — full-text-verified.
- In synthetic experiments, AgACI "always nearly attains validity (coverage is over 89.8% for all phi)". EnbPI "loses coverage while producing shorter intervals when the dependence increases". The online sequential split conformal baseline (OSSCP) "looses validity & coverage as phi and theta increase". [PDF text](https://export.arxiv.org/pdf/2202.07282) — full-text-verified.
- On efficiency: when residuals are exchangeable, ACI with gamma > 0 is provably less efficient than plain split conformal. For standard Gaussian residuals at alpha = 0.01, gamma = 0.03 inflates length by 1.59% and gamma = 0.05 by 3.38%. For strongly autocorrelated residuals the optimal gamma is larger. [PDF text](https://export.arxiv.org/pdf/2202.07282) — full-text-verified.
- ACI can emit infinite intervals. To measure efficiency the authors impute infinite lengths with twice the maximum residual, or Q(1) when the residual range is bounded, or they report the median length instead. [PDF text](https://export.arxiv.org/pdf/2202.07282) — full-text-verified.
- The ACI long-run coverage bound is of order 1/(gamma T) (the text states "2/(gamma T)"). [PDF text](https://export.arxiv.org/pdf/2202.07282) — full-text-verified for the stated form.

**Barber, Candes, Ramdas, Tibshirani 2023 (Annals of Statistics; NexCP)**
- Bibliography verified in Crossref: [10.1214/23-aos2276](https://doi.org/10.1214/23-aos2276). Weighted quantiles give robustness to drift. Real-data experiments are on electricity and election forecasting. [abstract](https://export.arxiv.org/abs/2202.13415) — abstract-verified.
- Simulation (200 trials, 90% target), Table 1: i.i.d. data, coverage 0.900 (CP+LS, width 3.31) vs 0.907 (NexCP+WLS, 3.42). Changepoints: 0.835 (width 5.99) vs 0.884 (NexCP+LS, 6.83) vs 0.906 (NexCP+WLS, 4.13). Drift: 0.838 (3.73) vs 0.888 (4.29) vs 0.907 (3.45). So unweighted conformal under changepoints or drift under-covers by about 6.5 points. [PDF text](https://export.arxiv.org/pdf/2202.13415) — full-text-verified.
- ELEC2 electricity data, Table 2: unweighted CP+LS 0.852 (width 0.565); NexCP+LS 0.890 (0.606); NexCP+WLS 0.893 (0.527). On the same data permuted to be exchangeable, all three reach 0.899-0.908. [PDF text](https://export.arxiv.org/pdf/2202.13415) — full-text-verified.

**Xu & Xie (EnbPI; TPAMI 2023, ICML 2021 original)**
- The OpenAlex record is [10.1109/tpami.2023.3272339](https://doi.org/10.1109/tpami.2023.3272339). EnbPI wraps ensemble predictors, needs no data splitting, and bounds the coverage gap. [abstract](https://export.arxiv.org/abs/2010.09107) — abstract-verified.
- The paper says that with a larger number of steps s of prediction without feedback, "the intervals become wider and the coverage deteriorates". [PDF text](https://export.arxiv.org/pdf/2010.09107) — full-text-verified.
- The SPCI follow-up (arXiv 2212.03463, ICML 2023 per OpenAlex) claims "a significant reduction in interval width ... under the desired empirical coverage". [abstract](https://export.arxiv.org/abs/2212.03463) — abstract-verified.

**Angelopoulos, Candes, Tibshirani 2023 (NeurIPS 36; conformal PID)**
- Crossref confirms [10.52202/075280-1000](https://doi.org/10.52202/075280-1000). The method adds error integration and a "scorecaster" (a forecaster of the conformal score) to ACI-style quantile tracking so it can adapt to "systematic errors due to seasonality, trends, and general distribution shifts". [abstract](https://export.arxiv.org/abs/2307.16895) — abstract-verified.
- COVID death forecasting, 80% nominal: the original ensemble missed 8 of 10 weeks (coverage 20%) during the winter wave, and PID missed 3 (70%). [PDF text](https://export.arxiv.org/pdf/2307.16895) — full-text-verified.
- The experiments include daily temperature in Delhi, electricity demand, stock returns and COVID. I extracted no tabulated temperature numbers. [PDF text](https://export.arxiv.org/pdf/2307.16895) — full-text-verified for the dataset list.
- On ACI: it "can sometimes output infinite or null prediction sets". With high learning rates it "frequently return[s] infinite sets". [PDF text](https://export.arxiv.org/pdf/2307.16895) — full-text-verified.
- A raw integrator measuring errors since the start of the series has a weakness. By the end of a long run, marginal coverage can sit near 1 - alpha "even if the local coverage deviates more wildly". The authors suggest a local, windowed integrator. [PDF text](https://export.arxiv.org/pdf/2307.16895) — full-text-verified.

**Bhatnagar, Wang, Xiong, Bai 2023 (ICML; SAOCP / SF-OGD)**
- OpenAlex confirms ICML 2023. The methods minimise strongly adaptive regret, meaning guarantees over all sub-intervals. [abstract](https://export.arxiv.org/abs/2302.07869) — abstract-verified.
- M4 Hourly and Daily tables (90% target, test series of 120 steps, 24- or 30-step horizons, interval size k = 20). Selected rows [PDF text](https://export.arxiv.org/pdf/2302.07869) — full-text-verified:
  - Hourly, LGBM: split conformal (SCP) 0.844; NExCP 0.875; FACI 0.866; SF-OGD 0.889; SAOCP 0.882.
  - Hourly, Prophet: SCP 0.783; SAOCP 0.872.
  - Daily, LGBM: SCP 0.769; NExCP 0.818; FACI 0.846; SAOCP 0.869.
  - Daily, Prophet: SCP 0.599; NExCP 0.715; FACI 0.767; SF-OGD 0.862; SAOCP 0.867.
  - Daily, ARIMA (the best base model): SCP 0.896 and SAOCP 0.875, so adaptivity gives little when the base model is already good.
- The authors count a method as acceptable only if its global coverage lies in (0.85, 0.95). Several baselines fall below 0.85 (Daily Prophet: SCP 0.599, NExCP 0.715, FACI 0.767).

**Auer, Gauch, Klotz, Hochreiter 2023 (NeurIPS 36; HopCPT)**
- Crossref confirms [10.52202/075280-2444](https://doi.org/10.52202/075280-2444). Datasets include solar, Beijing air quality (PM10, PM2.5), sap flow (SAPFLUXNET) and streamflow (531 CAMELS rivers, daily, 28 years). [abstract](https://export.arxiv.org/abs/2303.12783) and [PDF text](https://export.arxiv.org/pdf/2303.12783) — full-text-verified for the dataset list.
- Streamflow (LSTM), 90% target, coverage deviation (Delta Cov) and mean PI width: HopCPT +0.001 +/- 0.041 with width 1.39, versus other CP baselines in the 1.55-2.08 range. One baseline shows Delta Cov -0.054 (about 0.85 coverage). Column assignment in the extracted table is partly ambiguous, so treat the baseline rows as indicative. [PDF text](https://export.arxiv.org/pdf/2303.12783) — full-text-verified.
- The paper's acceptance rule is Delta Cov >= -0.25 alpha, which is coverage >= 0.875 at alpha = 0.1. By that rule many baselines in the paper are "approximately valid" while sitting 1-3 points under target. [PDF text](https://export.arxiv.org/pdf/2303.12783) — full-text-verified.

**Wang & Hyndman 2024-2026 (AcMCP)**
- arXiv 2410.13115 is a multi-step method with explicit delayed-feedback handling (see Q3 for the full finding).
- Real data (Australian electricity demand and expenditure data, 12 horizons for the second): SPCI gives narrower intervals but undercovers at every horizon; MSCP/MWCP/MACP "undercover for h >= 8" and their coverage declines with horizon; AcMCP and MPI "approximately achieve the target coverage for h <= 5". [PDF text](https://export.arxiv.org/pdf/2410.13115) — full-text-verified. Exact numbers were not extracted.

**El Halabi & Brandt 2026 (delayed ACI, preprint)**
- With a persistent AR(1) residual (phi = 0.99) and small delay-to-memory ratio, ACI coverage "falls to 0.83-0.86" in one region of the (gamma, tau) grid. The abstract states the more general result: delayed-feedback ACI gets a finite-sample coverage bound with explicit dependence on the delay tau. [PDF text](https://export.arxiv.org/pdf/2609.07251) — full-text-verified.

### Inferences
- A coverage of 0.83-0.87 for ACI at 6-24 h is typical of short-window real-data evaluations. That is the same band as SAOCP/FACI on M4 (0.846-0.889) and as the "approximately valid" threshold (0.875) used by HopCPT. It should be reported as "within the published range for adaptive methods, slightly under nominal", not as nominal coverage.
- The long-run bound scales as 1/(gamma T). With gamma = 0.02 and an April window of roughly 720 hourly points (my assumption about the evaluation length), the bound is of order 0.1-0.15 miscoverage. At that gamma and window the guarantee does not rule out 0.83-0.87. Plugging in Zaffran's stated "2/(gamma T)" gives 2/(0.02 x 720) = 0.14. This is my arithmetic, not a published figure.
- Our static split result (0.36-0.89 on April) is more extreme than static baselines in the published tables (0.60-0.85 typical; Daily Prophet SCP 0.599 is the worst I saw). Our shift is a hard seasonal regime change calibrated on a single month, which is a harsher setting than most benchmarks.
- Our 72 h result on farm 2 (0.55-0.64) is worse than every adaptive-method number I found. That is consistent with feedback delay (72 steps if hourly) combined with a binding cap, as discussed in Q5, but the cap and delay explanation is a hypothesis until the fraction of capped steps is logged.

### Gaps
- I could not extract tabulated numbers for the Gibbs & Candes 2021 volatility experiments, or conformal PID's Delhi-temperature table, because the extracted text was garbled.
- I did not find a published long-horizon (72 h, hourly) soil-moisture ACI result to compare directly.
- Stankevičiūtė, Alaa, van der Schaar (NeurIPS 2021, "Conformal time-series forecasting", CF-RNN) was not found in Crossref/OpenAlex through my queries. I know it only from its citation in the CopulaCPTS paper. Treat its bibliographic details as unverified.
- Bellman conformal inference (Yang, Candes, Lei, NeurIPS 2024) appears only in a search snippet. Not verified.

---

## 2. Conformal prediction in soil moisture, hydrology, agriculture, weather, energy: reported coverage and width

### Takeaway
The closest comparator I found is a Sept 2026 single-author preprint on hourly soil moisture (Torano station, Calabria, Italy). It uses a strict chronological split with calibration in a different season from the test period, and finds split conformal at 0.826 and CQR at 0.875 for a 90% target, worst in winter (0.730). That is the same failure as ours. It is a preprint, not peer reviewed. A 2026 Korean paper found conditional miscalibration by precipitation state and used state-conditional ACI. Hydrology and agriculture papers mostly report marginal coverage near nominal under random or spatial splits, which is an easier setting than ours.

### Cited Findings

**Soil moisture**
- Scariolo, "An Uncertainty-Aware Hybrid Mathematical-Machine-Learning Model for Smart Irrigation Decision Support", arXiv 2609.13864, 12 Sep 2026, independent researcher, not peer reviewed. [arXiv](https://export.arxiv.org/abs/2609.13864) — abstract-verified; numbers below from [PDF text](https://export.arxiv.org/pdf/2609.13864) — full-text-verified.
  - Data and split: three years of hourly in-situ data, 17,326 training / 3,713 validation (calibration) / 3,713 test samples, chronological 70/15/15. Calibration partition ends 13 July 2009; test runs 16 Dec 2009 to 30 May 2010, so the calibration season differs from the test season.
  - 24 h horizon, 90% nominal, Table 4: split conformal coverage 0.826, mean width 0.01939 m3/m3 (Winkler 0.05172); CQR coverage 0.875, width 0.01725 (Winkler 0.04050).
  - Conditional audit, Table 5: split conformal wet 0.744, dry 0.906; December-February 0.730, March-May 0.894. CQR wet 0.864 (width 0.02371), dry 0.886 (width 0.01094), December-February 0.832, March-May 0.905.
  - Across horizons (1 h to 168 h) CQR coverage stayed between 0.855 and 0.940. Mean width grew 40.5-fold from 1 h to 1 week. At 72 h CQR was 19% sharper than split conformal. Interval half-width at 24 h was 0.0091 and at 168 h 0.0357 m3/m3, wider than the decision band.
  - Point accuracy at 24 h: RMSE 0.00925 m3/m3, skill +9.4% over persistence (persistence RMSE 0.01021). Skill peaks at +27.4% at 3 h and falls to +1.2% at 168 h.
  - The author attributes the shortfall to seasonal shift and names rolling or adaptive conformal calibration as the next step. It tested no adaptive method.
- Oh, Lim, Choi, Kim (2026), "Precipitation-Conditioned Adaptive Conformal Prediction for Soil Moisture Forecasting", J. Korean Data Analysis Society, [10.37727/jkdas.2026.28.4.1459](https://doi.org/10.37727/jkdas.2026.28.4.1459) (OpenAlex abstract, Korean; my translation) — abstract-verified.
  - Data: soil moisture and weather from Hwasun, Cheorwon and Cheongju; SVR chosen as base model.
  - A single (unconditional) ACI gave opposite results depending on precipitation state. A precipitation-conditioned ACI improved the medium- to short-term interval calibration in the volatile wet state and narrowed intervals in the dry state, and the wet-state under-coverage was also reduced on an external site.
  - The conditional ACI still did not pass the Kupiec test (a likelihood-ratio test of coverage frequency against nominal) on the full data, so it was "not statistically sufficiently calibrated".
  - No numeric coverage or width in the abstract.
- Alasawedah & Ferrario (2025), IGARSS, [10.1109/igarss55030.2025.11242759](https://doi.org/10.1109/igarss55030.2025.11242759) (OpenAlex abstract) — abstract-verified. Alpine soil moisture with an LSTM; CQR beat Monte Carlo dropout and a scalar-uncertainty conformal method, with intervals closer to nominal and narrower. No coverage numbers in the abstract.
- Kakhani et al. (2024), Remote Sensing 16(3):438, [10.3390/rs16030438](https://doi.org/10.3390/rs16030438) — title verified via OpenAlex (soil organic carbon, conformal). A web summary says all tested methods gave reasonable marginal coverage but differed locally (snippet-level, unverified).

**Hydrology**
- Auer, Gauch, Kratzert, Nearing (2024), HESS 28:4099, [10.5194/hess-28-4099-2024](https://doi.org/10.5194/hess-28-4099-2024) (OpenAlex abstract) — abstract-verified. Integrating recent information (updating residuals) improves uncertainty "even with substantial gaps between updates"; local information fails for peak flows; global information helps peak-flow bounds. This is directly relevant to recency and label delay.
- Zhang, Wang, Song, Yu (2025), STACI, arXiv 2503.04981 (NeurIPS 2025 poster per search results): ACI with topology-aware scores for stream networks. [abstract](https://export.arxiv.org/abs/2503.04981) — abstract-verified; the claim of better efficiency/coverage is the authors' own.
- A WSU thesis on streamflow conformal (volatility-scaled, autoregressive and relational variants) reports sharper intervals with maintained coverage but says calibration was harder under temporal drift — snippet-level, unverified.

**Agriculture, environment, energy**
- HSE-GNN-CP (Mahmood, Hasan, Ahmad 2026), Information 17(2):141, [10.3390/info17020141](https://doi.org/10.3390/info17020141) — abstract-verified: CQR gave 80.72% coverage for 80% nominal intervals, against 40.03% for uncalibrated baselines (global crop yield, 15 countries, 1990-2023, R2 0.9594). Whether the split was chronological is not stated in the abstract.
- Beijing air quality (PM10/PM2.5), solar radiation and sap flow results from HopCPT (Auer 2023) appear in Q1 and Table 1 of that paper; sap flow with LSTM: HopCPT Delta Cov +0.004 with width 594 versus roughly 630-990 for the other CP methods — full-text-verified (column assignment partly ambiguous). [PDF text](https://export.arxiv.org/pdf/2303.12783).
- Energy: ELEC2 (Barber 2023), French day-ahead prices (Zaffran 2022), Australian demand (Wang & Hyndman) are in Q1.
- Precision weeding (Melki et al., arXiv 2501.07185) applies conformal sets to image classification, not forecasting. [abstract](https://export.arxiv.org/abs/2501.07185) — abstract-verified.

### Inferences
- The Torano result is the nearest benchmark and tells the same story as ours: single-season calibration under-covers in the shifted season (0.73 in winter vs 0.89-0.91 in spring). Its worst slice (0.730) sits at the upper edge of our static-conformal range (0.36-0.89). Our worst static slices (0.36) are far below anything published in that preprint, which again points to a sharper regime shift and/or short calibration data in our case.
- The Torano CQR result (0.875, widths scaled with state) suggests conditional (state-dependent) widths are a route to better coverage at the same width. Our ACI at 0.83-0.87 matches that.
- Hydrology papers that report near-nominal coverage typically evaluate over many basins and years with calibration data refreshed regularly. The twin's single-month calibration is a harder design.

### Gaps
- No published hourly soil-moisture study with an adaptive method (ACI/PID/SAOCP) and explicit horizons of 72 h or longer.
- No tabulated coverage/width numbers for the Korean ACI and Alpine papers (abstracts only; publisher pages not opened).
- No verified conformal numbers for SMAP, evapotranspiration or crop-water-stress forecasting; the evapotranspiration "81% coverage" thesis was a web snippet only and the nominal level was unclear.

---

## 3. Known limitations (multi-step horizons, label delay, non-exchangeability) and recommended fixes

### Takeaway
Three limitations are well documented: coverage degrades with horizon, adaptive updates under h-step delay lose effectiveness, and static or recency-blind calibration fails under drift. Recommended fixes are horizon-specific calibration, delay-aware adaptive updates, recency weighting, state-conditional calibration, and score forecasting (PID).

### Cited Findings
- Multi-step and delay: Wang & Hyndman say forecast errors at different horizons are serially dependent and "feedback is delayed, since the error of an h-step-ahead forecast becomes available only after h periods". AcMCP "accommodates delayed feedback", guarantees long-run coverage at every horizon, and has a finite-sample shortfall bound that depends on horizon and evaluation sample size. [arXiv 2410.13115 abstract](https://export.arxiv.org/abs/2410.13115) — abstract-verified. Published version of the preprint: not verified.
- On expenditure data AcMCP had narrower mean intervals than MPID (a PID-style comparator) at all 12 horizons, and on electricity demand it was 18.94% narrower at h = 3. [PDF text](https://export.arxiv.org/pdf/2410.13115) — full-text-verified.
- El Halabi & Brandt (2026, preprint) decompose delayed ACI into tau interleaved ACI sequences and introduce a delay-to-memory ratio r = tau/L. Usefulness of the ratio depends on the residual dynamics (strong under AR(1), weaker under GARCH or Markov switching), and the preferred gamma depends on shift type. [abstract](https://export.arxiv.org/abs/2609.07251) — abstract-verified. The paper says Gibbs & Candes (2021) identify delay as an open direction. [PDF text](https://export.arxiv.org/pdf/2609.07251) — full-text-verified.
- Copula conformal for multi-step (Sun & Yu, ICLR 2024, arXiv 2212.03281): existing CP for time series is "limited to single-step prediction"; CopulaCPTS models dependence across steps. The earlier CF-RNN uses a Bonferroni correction that gives very large regions. On one dataset (Covid-19, only 100 calibration points) it produced 1 invalid case in 3 trials. [abstract](https://export.arxiv.org/abs/2212.03281) — abstract-verified; Bonferroni and Covid points from [PDF text](https://export.arxiv.org/pdf/2212.03281) — full-text-verified. That paper's multi-step setting is joint coverage across horizons, which is different from our per-horizon marginal coverage.
- Sousa, Tome, Moreira (2024), Neurocomputing, "A general framework for multi-step ahead adaptive conformal heteroscedastic time series forecasting", [10.1016/j.neucom.2024.128434](https://doi.org/10.1016/j.neucom.2024.128434) — bibliography verified in Crossref; abstract not read.
- Johnstone & Cox 2021, "Conformal uncertainty sets for robust optimization" (PMLR 152:72-90; arXiv 2105.14957) — bibliography verified via OpenAlex. **This paper is about ellipsoidal uncertainty sets for robust optimization, not multi-step time-series forecasting.** The assignment's reference to it as multi-step conformal appears to be a mix-up; do not cite it for that. (The web summary says it uses Mahalanobis distance as a full-conformal score.)
- Exchangeability and shift: Barber et al. weight calibration scores toward recent data and show the unweighted method under-covers by about 6.5 points under changepoints/drift (0.835-0.838 vs 0.90 target). [PDF text](https://export.arxiv.org/pdf/2202.13415) — full-text-verified.
- Local vs marginal coverage: conformal PID warns that the long-run guarantee can hide wild local deviations and suggests windowed integrators. [PDF text](https://export.arxiv.org/pdf/2307.16895) — full-text-verified. Bhatnagar et al. motivate SAOCP by guarantees "in all (sub-)intervals of time". [abstract](https://export.arxiv.org/abs/2302.07869) — abstract-verified.
- Seasonality: PID's scorecaster with a seasonal component "anticipates intraday variations in the scores" and gives tighter intervals, but "large improvements ... should only be expected when the base forecaster is imperfect". [PDF text](https://export.arxiv.org/pdf/2307.16895) — full-text-verified.
- Conditional (state) calibration: Torano CQR and the Korean precipitation-conditional ACI both found that a single constant-width or single-state calibration misses coverage in the wet state (Q2).

### Inferences
- The textbook fix for our 72 h gap is horizon-specific calibration plus a delay-aware update. Our design is already label-delay aware, so the remaining suspects are the cap, gamma and calibration length.
- A seasonal calibration reference (calibrating on the same season of a previous year, or including prior-year data) is not tested in the papers I read. It is a sensible hypothesis, not a published recommendation.
- With a 72 h delay the adaptive loop sees a regime shift three days late. AcMCP and the delayed-ACI bound both say coverage shortfall grows with horizon, so a much lower coverage at 72 h than at 6-24 h is expected qualitatively. I found no published quantification at 72 h hourly.

### Gaps
- I did not read AcMCP's or delayed-ACI's theorem statements closely enough to give constants.
- I did not verify the published venue of Wang & Hyndman or El Halabi & Brandt; both were arXiv-only in my access.

---

## 4. Do published papers consider interval width relative to a persistence / naive baseline?

### Takeaway
Rarely. Most conformal papers compare width among conformal methods (and sometimes against analytic or Bayesian intervals) and report Winkler or interval scores. The only soil-moisture paper I found compares the point forecast to persistence, and compares interval widths only between its own split and CQR methods. A persistence-based interval benchmark is therefore a point where your twin can say something the literature mostly does not.

### Cited Findings
- Scariolo scores point skill against persistence at every horizon (24 h: +9.4%; 168 h: +1.2%) and states that persistence "should be checked ... at the same horizon before being acted upon". Interval quality is compared only between split conformal and CQR, using coverage, mean width and Winkler score. [PDF text](https://export.arxiv.org/pdf/2609.13864) — full-text-verified.
- HopCPT, SAOCP, NexCP, PID and AgACI compare widths and Winkler scores among conformal methods and base predictors (ARIMA, LGBM, Prophet, LSTM). I saw no persistence-interval baseline in the text I read. [HopCPT](https://export.arxiv.org/pdf/2303.12783), [SAOCP](https://export.arxiv.org/pdf/2302.07869), [AgACI](https://export.arxiv.org/pdf/2202.07282) — full-text-verified for the metrics used, absence confirmed only by keyword search for "naive/persistence" in the text I extracted (AcMCP text returned no relevant hits).
- Interval width relative to MAE or RMSE: not reported as a ratio in any paper I read. The width-to-error ratios I can derive are my own arithmetic.

### Inferences
- Width-to-error ratios give a sanity check. For Gaussian residuals a central 90% interval has full width 2 x 1.645 x sigma = 3.29 sigma, and MAE = 0.798 sigma, so the ideal full width is about 4.1 x MAE (about 4.6 x MAE for Laplace residuals). Our width of about 3 x MAE (5 pp against 1.65 pp, so 3.03) is narrower than the Gaussian ideal, which fits with coverage below nominal rather than with excessive conservatism. This is my calculation and assumes residuals are roughly unbiased.
- Torano gives a comparable check: split conformal width 0.01939 against RMSE 0.00925 gives width/RMSE of about 2.1, against 3.29 for the Gaussian ideal. That interval also under-covered (0.826). So both our setup and the closest published one have intervals narrower than the ideal for their error size, and both under-cover. (MAE was not reported there, so I used RMSE.)
- So "intervals are 3x MAE" is not evidence of excessive width. It is closer to evidence that the intervals are too narrow for the shifted regime. The persistence-width comparison would add information: compute the same conformal interval for the persistence forecast and report the ratio and its coverage.

### Gaps
- I found no paper that reports interval width relative to a naive-baseline interval at matched coverage. This does not mean none exists; my search covered conformal papers, not the wider probabilistic-forecasting literature (for example the M4/M5 interval-score benchmarks, which use naive baselines).

---

## 5. Is our setup (cap at the largest calibration residual) common or a deviation?

### Takeaway
Capping adaptive intervals is a recognised practitioner heuristic. It is not part of the original ACI guarantee, and the literature says it removes the validity guarantee. Capping at the largest calibration score is a conservative variant of that heuristic and a plausible cause of the 72 h plateau, but I could not verify that it binds in your data.

### Cited Findings
- Original ACI can produce infinite (or empty) sets when the adaptive alpha_t leaves [0, 1]. Conformal PID states this directly, and in its Appendix D modifies ACI to "clip the sets in a way that disallows them from ever being infinite". They describe this as a heuristic practitioners may use, and it "no longer has a validity guarantee for bounded or unbounded scores". The quantile tracker gave similar coverage with usually smaller sets than clipped ACI. [PDF text](https://export.arxiv.org/pdf/2307.16895) — full-text-verified.
- Zaffran et al. treat infinite intervals as an evaluation problem and impute them with twice the maximum residual, or Q(1) when the response is bounded (as for spot prices bounded by market rules). So their imputation is twice the observed maximum, whereas a cap at the largest calibration score is one times. [PDF text](https://export.arxiv.org/pdf/2202.07282) — full-text-verified.
- Conformal PID notes direct quantile tracking on the original score scale avoids infinite sets without alpha-clipping. [PDF text](https://export.arxiv.org/pdf/2307.16895) — full-text-verified.
- Soil moisture is a bounded quantity (volumetric water content within physical limits), which is the situation in which Zaffran et al. consider Q(1) a natural bound. I did not find a paper that caps at the maximum calibration residual while evaluating under a seasonal shift.

### Inferences
- The cap is a deviation from guarantee-bearing ACI, but a common one. Its cost is that when the post-shift residuals exceed the largest March residual, no amount of alpha adaptation can widen the interval enough. This is a natural explanation for coverage flattening at 0.55-0.64 at 72 h, where errors are largest relative to a March calibration. The test is cheap: log the fraction of April steps where the cap binds at each horizon, and rerun without the cap (or with a cap of twice the maximum, as in Zaffran, or with direct quantile tracking as in PID).
- Alternatively, a physically bounded cap (the widest interval that stays inside the sensor range) is defensible and avoids infinite sets for another reason. That is a separate design choice from capping at the calibration maximum.

### Gaps
- Whether the cap binds in our runs. I have no access to our data in this task.
- No source reports the effect of a max-score cap on coverage in a seasonal shift.

---

## Where our numbers look worse, comparable or better than published ones

| Our result | Published comparison | Verdict |
|---|---|---|
| Static split conformal calibrated on March, coverage 0.36-0.89 on April | Torano split conformal 0.826 overall, 0.730 winter (calibration one season earlier); M4 Daily Prophet SCP 0.599; NexCP paper unweighted 0.835-0.852 | Worst end is worse than anything published I found. Upper end (0.89) comparable. Direction (under-coverage under seasonal shift) matches the literature. |
| ACI at 6-24 h: 0.83-0.87 | SAOCP/FACI on M4 0.846-0.889 (120-step windows); Torano CQR 0.875; HopCPT-style "valid" threshold 0.875; AgACI synthetic >= 0.898 | Comparable. Roughly 3-7 points under nominal, which is the typical range for short real-data windows. Not better than the best adaptive methods (SF-OGD 0.889, AgACI 0.898 in simulation). |
| ACI at 72 h on farm 2: 0.55-0.64 | No adaptive-method result this low found; delayed-ACI preprint shows 0.83-0.86 in a persistent-residual corner; Torano CQR stays 0.855-0.940 to 168 h | Worse than published. Plausible causes: delay of 72 steps, the cap, short calibration. |
| Width about 3 x MAE | Gaussian-ideal 90% width is about 4.1 x MAE; Torano width/RMSE about 2.1 vs 3.29 ideal | Not wide. Narrow relative to the ideal, consistent with under-coverage. |

Honest caveats:
- The comparators differ in data, horizon, test-window length and base model. This is a qualitative placement, not a controlled benchmark.
- Several of the closest comparators are 2026 preprints (Scariolo; El Halabi & Brandt; Wang & Hyndman on arXiv) and one is a Korean-language abstract. Treat them as supporting evidence, not settled literature.
- Test windows of about one month make coverage estimates noisy; a 0.83 vs 0.87 difference may not be significant. A binomial standard error on 720 correlated hourly points is large because residuals are autocorrelated (effective sample size is much smaller).

---

## Bibliographic verification table

| Work | Verification | Identifier |
|---|---|---|
| Gibbs & Candes, Adaptive conformal inference under distribution shift (NeurIPS 2021) | arXiv API: title, authors, abstract; venue not found in Crossref/OpenAlex through my queries | arXiv 2106.00170 |
| Gibbs & Candes, Conformal inference for online prediction with arbitrary distribution shifts | arXiv API, OpenAlex | arXiv 2208.08401 |
| Zaffran et al., Adaptive conformal predictions for time series (ICML 2022) | arXiv API, OpenAlex lists ICML | arXiv 2202.07282 |
| Barber, Candes, Ramdas, Tibshirani, Conformal prediction beyond exchangeability (Ann. Stat. 2023) | Crossref | 10.1214/23-aos2276 |
| Xu & Xie, Conformal prediction for time series (TPAMI 2023; ICML 2021) | OpenAlex | 10.1109/tpami.2023.3272339; arXiv 2010.09107 |
| Xu & Xie, SPCI (ICML 2023) | arXiv API, OpenAlex | arXiv 2212.03463 |
| Angelopoulos, Candes, Tibshirani, Conformal PID control (NeurIPS 36, 2023) | Crossref | 10.52202/075280-1000; arXiv 2307.16895 |
| Bhatnagar, Wang, Xiong, Bai, Improved online CP via strongly adaptive online learning (ICML 2023) | arXiv API, OpenAlex | arXiv 2302.07869 |
| Auer, Gauch, Klotz, Hochreiter, Conformal prediction for time series with modern Hopfield networks (NeurIPS 36) | Crossref | 10.52202/075280-2444; arXiv 2303.12783 |
| Stankeviciute, Alaa, van der Schaar, Conformal time-series forecasting (NeurIPS 2021) | Not found in Crossref/OpenAlex via my queries; known from citation in Sun & Yu | unverified |
| Sun & Yu, CopulaCPTS (ICLR 2024) | arXiv API; search result lists ICLR 2024 poster | arXiv 2212.03281 |
| Johnstone & Cox, Conformal uncertainty sets for robust optimization (COPA 2021, PMLR 152) | OpenAlex, search result | arXiv 2105.14957; **not a multi-step time-series paper** |
| Wang & Hyndman, Online conformal inference for multi-step time series forecasting | arXiv API (v3, Oct 2024) | arXiv 2410.13115 |
| El Halabi & Brandt, ACI under delayed feedback (preprint, Sep 2026) | arXiv API | arXiv 2609.07251 |
| Sousa, Tome, Moreira, multi-step adaptive conformal heteroscedastic forecasting (Neurocomputing 2024) | Crossref | 10.1016/j.neucom.2024.128434 |
| Wisniewski, Lindsay, Lindsay (COPA 2020, PMLR 128); Kath & Ziel (IJF 37(2), 2021) | Seen in the reference list of Zaffran et al.; not separately checked | unverified beyond citation |
| Scariolo, hybrid smart-irrigation model (preprint, Sep 2026) | arXiv API | arXiv 2609.13864 |
| Oh et al., precipitation-conditioned ACI for soil moisture (2026) | OpenAlex | 10.37727/jkdas.2026.28.4.1459 |
| Alasawedah & Ferrario, Alpine soil moisture conformal (IGARSS 2025) | OpenAlex | 10.1109/igarss55030.2025.11242759 |
| Auer et al., data-centric view of hydrological uncertainty (HESS 2024) | OpenAlex | 10.5194/hess-28-4099-2024 |
| Mahmood, Hasan, Ahmad, HSE-GNN-CP (Information 2026) | OpenAlex | 10.3390/info17020141 |
| Zhang, Wang, Song, Yu, STACI stream networks (2025) | arXiv API | arXiv 2503.04981 |

Not found: a Paper 3-comparable published study of conformal intervals on EcoIrrigate or other low-cost IoT soil sensors. Paper 3's drift-aware conformal on nowcasting is best positioned against Barber et al. (recency weights) and the Torano and Korean soil-moisture papers. I did not search for Paper 3's own numbers and cannot compare them here.

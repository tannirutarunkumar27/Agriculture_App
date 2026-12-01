# Compute, infrastructure (Flower, PCSE) and publication-venue inputs for the tabular crop-recommendation research plan

Research date: 2026-12-01. Labels used on every claim:
- **VERIFIED** = I opened the page/API and read it in this session (only PyPI JSON for flwr and pcse, and the github.com/adap/flower and github.com/ajwdewit/pcse repo pages were reachable).
- **search summary only** = taken from a WebSearch result summary; page not opened. Treat as UNVERIFIED until checked.
- Network note: flower.ai, climatechange.ai, pcse.readthedocs.io, learn.microsoft.com, research.google.com, kaggle.com and docs.github.com did not resolve from this session (outside allowed network domains). No official Colab/Kaggle/WSL/journal pages could be opened. The owner (or a session with those hosts allowed) should re-check every "search summary only" item before it goes into a paper or budget.
- Where I found nothing, I wrote "not found". No deadlines, APCs, impact factors or versions were invented.
- The six papers are not described in my brief. From the repo task list I only know Paper 1 = Kaggle audit experiment, Paper 2 = knowledge layer, Paper 3 = conformal. Section 3's per-paper mapping therefore uses ASSUMED paper types (stated there).

---

## 1. Compute: what does the plan really need?

### Takeaway
Everything in the plan except optional large hyper-parameter sweeps of FT-Transformer is CPU-feasible on a laptop; I found no published number that quantifies this precisely, so the sizing below is inference. Free GPU notebooks (Colab, Kaggle) exist but their quotas are variable and I could only confirm them via secondary search summaries.

### Cited Findings
- FT-Transformer and a ResNet-like baseline come from Gorishniy, Rubachev, Khrulkov, Babenko, "Revisiting Deep Learning Models for Tabular Data" (NeurIPS 2021, arXiv 2106.11959). Its conclusion is that the choice between GBDT and deep models "highly depends on data" and there is no universally superior solution. Search snippets contained nothing on training time, GPU requirements or small-data behaviour. — [arXiv 2106.11959](https://arxiv.org/pdf/2106.11959) (search summary only)
- Colab free tier: Google's FAQ reportedly does not publish limits; usage caps, idle timeouts, maximum VM lifetime and GPU type "vary over time"; a T4 is not guaranteed. Secondary sites say about 12 h maximum runtime, about 90 min idle timeout (approximate), 1 concurrent session; Pro cap listed as 24 h. The 12 h/90 min figures could NOT be confirmed on a Google page. — [Colab FAQ](https://research.google.com/colaboratory/faq.html) and [rate-limit aggregator](https://apis.io/rate-limits/google-colab/google-colab-rate-limits/) (search summary only)
- Kaggle notebooks: sources say about 30 h/week GPU quota (can vary week to week; an active interactive session counts even when idle). Sessions up to 12 h for CPU and GPU in older sources; a newer source says commit runs are capped at 9 h for GPU/TPU and 12 h for CPU, so sources conflict (12 h vs 9 h for GPU). Internet access is a per-notebook toggle in Settings (needed for pip/wget); no official statement found on quota effects. — [NVIDIA blog on Kaggle GPUs](https://developer.nvidia.com/blog/how-kaggle-makes-gpus-accessible-to-5-million-data-scientists/), [Kaggle Book excerpt](https://packtpub.com/en-bg/product/the-kaggle-book-9781801817479/chapter/working-and-learning-with-kaggle-notebooks-4/section/getting-the-most-out-of-notebooks-ch04lvl1sec17) (search summary only)
- Flower simulation docs state that on Windows, Ray support is experimental and recommend WSL2 (see section 2). — [Flower run-simulations docs](https://flower.ai/docs/framework/how-to-run-simulations.html) (search summary only)

### Inferences
- (Background knowledge, not sourced) GBDT (XGBoost/LightGBM/CatBoost), conformal wrappers (split/CV+/Mondrian) and sklearn baselines on 10^3 to 10^5 rows x tens of features train in seconds to minutes per fit on a laptop CPU; repeated-seed/CV grids multiply this but remain hours, not days. Conformal calibration adds negligible cost.
- (Background knowledge, not sourced) FT-Transformer on a few thousand to ~1e5 rows with tens of features is trainable on CPU in minutes per run; a free T4 (Colab/Kaggle) makes a 5-seed x CV x tuning grid practical. A GPU is a convenience, not a requirement, for this plan. Recommend: develop on CPU; use Kaggle/Colab only for the FT-Transformer tuning sweep.
- Recommended free-resource order: (1) own laptop CPU for GBDT/conformal; (2) Kaggle notebooks (the repo's Paper 1 already used a Kaggle experiment) for GPU bursts, checking the quota shown on the account page; (3) Colab free as backup; (4) university HPC if owner has an account (not researched; no source). GitHub Codespaces limits: not found.
- Because Colab/Kaggle limits change, record seeds, package versions and wall-clock per run in the repo so results are reproducible regardless of platform.
- Windows-only owner: use WSL2 (below) for Flower/Ray work; GBDT/conformal can run natively.

### Gaps
- No published training-time/GPU numbers for FT-Transformer on small tabular data were found; the paper's experimental appendix was not opened.
- Official Colab FAQ, Kaggle docs and GitHub Codespaces free-quota pages not opened (hosts blocked / no search hit).
- Microsoft WSL install documentation not opened. Standard steps (background knowledge, UNVERIFIED): Windows 10 (recent builds) or 11, admin PowerShell, `wsl --install` (installs WSL2 + Ubuntu by default), reboot, create Linux user, then install Python in WSL (keep the repo inside the Linux filesystem, e.g. ~/, not /mnt/c, for speed); optional `%UserProfile%\.wslconfig` to cap memory/CPUs. Verify against learn.microsoft.com/windows/wsl/install.
- University HPC options: owner's institution unknown.

---

## 2. Flower (flwr) federated learning setup, XGBoost, alternatives

### Takeaway
Current flwr on PyPI is 1.45.0 (VERIFIED) and requires Python >=3.11; its `simulation` extra pins ray==2.56.0 and, importantly, the pin is NOT offered on native Windows for Python 3.13/3.14, which plausibly explains/aggravates the owner's failed native-Windows run. Flower docs say Ray on Windows is experimental and recommend WSL2. Flower ships XGBoost quickstart and comprehensive examples (bagging and cyclic), giving a ready federated-GBDT baseline.

### Cited Findings
- Latest flwr on PyPI: 1.45.0; `requires_python` is `>=3.11,<4.0`. Release date of 1.45.0 not visible in the fetched text. Note the fetched page oddly showed the most recent visible upload as 1.32.1 on 2026-07-01 (release list truncated), so do not quote a release date. — [PyPI flwr JSON](https://pypi.org/pypi/flwr/json) (VERIFIED)
- `simulation` extra: `ray==2.56.0`, applied for Python >=3.11 and <3.13, and for Python >=3.13 and <3.15 EXCLUDING Windows. Install with `pip install "flwr[simulation]"`. Core deps include grpcio>=1.70, protobuf>=5.28, numpy>=1.26. — [PyPI flwr JSON](https://pypi.org/pypi/flwr/json) (VERIFIED, read from the first 100,000 characters of the JSON; remaining 30k characters unread)
- Flower docs: "On Windows, Ray support remains experimental, and while you can run simulations directly from PowerShell, we recommend using WSL2"; source code logs a warning "Ray support on Windows is experimental and may not work as expected. On Windows, Flower Simulations run best in WSL2." `start_simulation` is deprecated since 1.13.0 in favour of `flwr run`; a missing ray raises ImportError pointing to `pip install -U "flwr[simulation]"`; docs also have a FAQ on garbled terminal output on Windows. — [Flower run-simulations docs](https://flower.ai/docs/framework/how-to-run-simulations.html), [flwr.simulation.start_simulation](https://flower.ai/docs/framework/ref-api/flwr.simulation.start_simulation.html) (search summary only)
- The Flower repo README links two XGBoost examples: `examples/xgboost-quickstart` and `examples/xgboost-comprehensive`. — [github.com/adap/flower](https://github.com/adap/flower) (VERIFIED for the existence of the links only; README did not show Python versions, Windows notes or release info)
- The comprehensive example supports two strategies: bagging (every client's trees kept, M clients x R rounds = M*R trees in the global model) and cyclic (model passed client to client; needs more rounds since one client trains per round). It runs on HIGGS and is launched with `flwr run` with a `train-method` setting. — [Flower XGBoost comprehensive docs](https://flower.ai/docs/examples/xgboost-comprehensive.html), [GitHub example](https://github.com/adap/flower/blob/main/examples/xgboost-comprehensive/) (search summary only)
- NVIDIA FLARE (NVFlare) also offers tree-based federated XGBoost in bagging and cyclic modes, plus a CUDA-accelerated homomorphic-encryption variant (arXiv 2504.03909). — [arXiv 2504.03909](https://arxiv.org/pdf/2504.03909) (search summary only)
- FedTree and FLUTE: no results found in my search. — (not found)

### Inferences
- The owner's earlier native-Windows Flower/Ray failure is consistent with documented experimental Windows Ray support, and with the PyPI marker that blocks the simulation extra's Ray pin for Python 3.13/3.14 on Windows. Use Python 3.11 or 3.12, or better WSL2/Linux/Docker (Linux container), where flwr 1.45.0 + ray 2.56.0 pins resolve. Practical recipe (background, UNVERIFIED): in WSL2 Ubuntu, `python3.12 -m venv .venv && source .venv/bin/activate && pip install "flwr[simulation]"`, then `flwr new`/`flwr run .` with `options.num-supernodes` and `options.backend.client-resources` (num-cpus) set in pyproject.toml (check current key names in docs). Docker: official python:3.12 image + same pip install; expose no ports needed for simulation.
- For this plan, a cheap and reproducible federated-GBDT baseline is Flower's XGBoost bagging example adapted to crop-recommendation data partitioned by region/soil type (non-IID); cyclic is a second baseline. A Ray-free alternative for simple FedAvg-style experiments on tabular data is to write a plain-Python simulation (loop over simulated clients) and use Flower only for the paper-facing demonstrator.
- Because the project's tabular data is small, simulation overhead from Ray dominates; keep client counts small (e.g., 5-20 virtual clients).

### Gaps
- Flower docs, release notes and GitHub issues were not opened (flower.ai blocked); the exact Windows failure modes and config key names are unverified.
- Release date of flwr 1.45.0 and release date of ray 2.56.0: not found.
- FedTree, FLUTE capabilities and licences: not researched/not found. NVFlare version and Windows support: not found.

---

## 3. PCSE / WOFOST (sizing only)

### Takeaway
PCSE is a pure-Python, pip-installable package (latest 6.1.0, uploaded 2026-11-19) that runs WOFOST 7.x/8.x with weather (e.g., NASA POWER provider), soil, crop-parameter (YAML) and agromanagement inputs; an ensemble over parameters/weather is straightforward but needs calibrated parameter sets per crop/site, which is the real effort.

### Cited Findings
- Latest PCSE on PyPI: 6.1.0, uploaded 2026-11-19; requires Python >=3.9; deps pydispatcher, PyYAML, openpyxl, requests, pandas>=2.0, traitlets-pcse==5.0.0.dev, dotmap. The PyPI `license` metadata field is null (a file named LICENSE exists). — [PyPI pcse JSON](https://pypi.org/pypi/pcse/json) (VERIFIED)
- PCSE is pure Python depending only on PyPI packages; the repo includes tests for WOFOST 7.2, WOFOST (winter wheat, maize, potato) and WOFOST 8.0 and also contains LINGRA; `pcse.test()` runs 32 tests in about 40 s. — [github.com/ajwdewit/pcse](https://github.com/ajwdewit/pcse) (VERIFIED; licence type not shown on that page)
- Docs: PCSE implements WOFOST, LINGRA and LINTUL3; WOFOST 7.3 includes CO2 response and biomass reallocation; WOFOST 8.1 adds full crop N dynamics; crop parameters moved to YAML in PCSE 5.3 (YAMLCropDataProvider), with parameter files in the GitHub repository ajwdewit/WOFOST_crop_parameters; weather providers include NASA POWER, Excel and CABO files. Source code is described as open under the European Union Public License (EUPL version not confirmed; WOFOST_crop_parameters licence not confirmed). — [PCSE docs](https://pcse.readthedocs.io/en/stable/index.html) (search summary only)

### Inferences
- Four input classes are needed per simulation: weather (daily radiation, temperature, vapour pressure, wind, precipitation; NASA POWER gives global coverage but at coarse resolution), soil (WOFOST soil parameters, e.g., water-balance file), crop parameters (YAML, mostly for cereals/potato/etc., not necessarily all crops in a Kaggle crop-recommendation label set), and agromanagement (sowing/harvest dates). Effort estimate: 1-2 weeks to get a working single-site ensemble for 3-5 crops; more to cover all labelled crops/regions. Many Kaggle crop-recommendation labels (e.g., pulses, fruits) may lack WOFOST parameter sets, so scope the PCSE paper to a crop subset.
- EUPL is a copyleft-style licence; check compatibility before bundling PCSE code in an MIT/Apache repository (use as an installed dependency, do not vendor).

### Gaps
- PCSE docs not opened (host blocked); EUPL version, data-licence of parameter files, and exact input file formats unverified.
- No sizing study of crop-model ensembles for recommendation was found.

---

## 4. Publication venues (all facts "search summary only" unless noted; none of the venue pages were opened)

### Takeaway
Most conference deadlines for the 2026-27 cycle have already passed as of 2026-12-01; the practical near-term open doors are rolling venues (TMLR, journals). Per-venue APCs are inconsistent across third-party sources and must be re-checked on the publisher pages. No impact factors reported (not found / not requested).

### Cited Findings
- **Climate Change AI (CCAI)**: the NeurIPS 2026 "Tackling Climate Change with Machine Learning" workshop had a submission deadline of 2026-08-29 (extended from 08-22), decisions 2026-09-29, workshop 2026-12-11 in Sydney. Deadline passed. Next cycle date/deadline: not found. — [climatechange.ai/events/neurips2026](https://www.climatechange.ai/events/neurips2026), [NeurIPS workshop page](https://neurips.cc/virtual/2026/workshop/137516) (search summary only). Preprint/archival policy: not found.
- **NeurIPS Datasets & Benchmarks**: renamed "Evaluations & Datasets (E&D) Track" for 2026; 2026 abstract deadline 2026-05-04 AoE, full paper 2026-05-06 AoE, notification 2026-09-24, camera-ready 2026-11-06; data and code must be submitted in final form with the paper; OpenReview. 2027 call: not found. — [E&D call for papers](https://neurips.cc/Conferences/2026/CallForEvaluationsDatasets), [dates](https://neurips.cc/Conferences/2026/Dates) (search summary only)
- **TMLR**: rolling submissions on OpenReview, double-blind, mandatory LaTeX template; aims at a final decision about 9 weeks after submission (no guarantee); the short timeline is not enforced for >12 pages of main content. Fees: not mentioned in results (not found); TMLR policy on preprints: not found. — [TMLR FAQ](https://jmlr.org/tmlr/faq.html), [TMLR author guide](https://jmlr.org/tmlr/author-guide.html) (search summary only)
- **Computers and Electronics in Agriculture (CEA)**: hybrid (optional author-paid OA); OA cost listed at USD 3,760 by a Cirad directory last updated 01/01/2021 (stale); LetPub lists average peer review about 12 months (whole process, method unknown). Current APC and first-decision time: not found. — [Cirad listing](https://ou-publier.cirad.fr/en/node/3342), [LetPub](https://www.letpub.com/journal-selector/journal/2014), [Elsevier page](https://shop.elsevier.com/journals/computers-and-electronics-in-agriculture/0168-1699) (search summary only)
- **Smart Agricultural Technology** (Elsevier): fully open access since 2021 (DOAJ); APC USD 1,800 on Elsevier's abstracting/indexing page (date not shown; verify). — [Elsevier A&I page](https://www.elsevier.com/journals/smart-agricultural-technology/2772-3755/abstracting-indexing), [DOAJ](https://doaj.org/toc/2772-3755) (search summary only)
- **Agricultural Systems** (Elsevier): hybrid; OA cost USD 3,820 per Cirad directory (updated May 2024); scope emphasises interactions among components of agricultural systems, decision-making/resource allocation and design/assessment of systems; topics lacking a clear systems framework are generally not considered. Review time: not found. — [Cirad listing](https://ou-publier.cirad.fr/en/node/3256), [Elsevier page](https://shop.elsevier.com/journals/agricultural-systems/0308-521X) (search summary only)
- **Knowledge-Based Systems**: gold OA USD 3,430 and **Expert Systems with Applications**: USD 3,500 (hybrid) per a CASRAI guide (not an Elsevier page; unconfirmed; an older Cirad entry gave USD 3,040 for ESWA, 2021). **Information Fusion**: OA APC USD 4,840 on the Elsevier journal page. Review times, preprint policies: not found. — [CASRAI KBS](https://casrai.org/guides/knowledge-based-systems-journal), [Elsevier Information Fusion](https://www.elsevier.com/journals/institutional/information-fusion/1566-2535), [Cirad ESWA](https://ou-publier.cirad.fr/en/node/4751) (search summary only)
- **IEEE Internet of Things Journal**: hybrid; sources give OA APC either US$2,695 (older) or US$2,800 (2026, CASRAI); traditional route has no APC but mandatory overlength charges of US$175 per page beyond 8 published pages; member discounts (IEEE 5%, Society 20%, not combinable); journal states it does not republish papers; arXiv/preprint policy not found. — [IoTJ guidelines](https://ieee-iotj.org/guidelines-for-authors), [CASRAI](https://casrai.org/guides/ieee-iot-journal) (search summary only)
- **Scientific Data** (Nature Portfolio): DOAJ lists max APC EUR 2,390 / USD 2,690 / GBP 2,150 with a waiver policy; year not stated; 2026 price not confirmed. Review time, preprint policy: not found. — [DOAJ Scientific Data](https://doaj.org/toc/fd960f780f8e4915ad2f172bee3f4d1d) (search summary only)
- **ACM COMPASS**: 2026 edition held 2026-07-27 to 31; paper first-round deadline 2026-03-21 (one page) vs 2026-03-27 (another page) both "extended"; posters second round 2026-05-15. COMPASS 2027 call: not found. — [compass.acm.org](https://compass.acm.org/?p=12327) (search summary only)
- **ACM IUI 2027**: homepage lists papers abstract 2026-08-13 and full 2026-08-20 (AoE; conflicting with the CFP page's notification dates starting 2026-10-29), Doctoral Consortium 2026-10-19, posters/demos 2026-11-10, workshop papers 2026-11-09. All passed; submission via PCS. — [iui.acm.org/2027](https://iui.acm.org/2027/), [CFP](https://iui.acm.org/2027/?p=244208) (search summary only)
- **CHI 2027**: paper deadline was 2026-09-10 AoE (no abstract deadline per official site), resubmission 2026-12-03, final notification 2026-12-17. Passed. — [chi2027.acm.org](https://chi2027.acm.org/) (search summary only)
- Affiliation requirements, preprint policies, review times for all venues above: not found, except TMLR's decision-time target.

### Inferences
- **ASSUMED paper types** (the brief did not list them): P1 = dataset/label-quality audit of Kaggle crop recommendation; P2 = knowledge-layer/decision-support system; P3 = conformal prediction for crop recommendation; P4 = federated GBDT/tabular baselines; P5 = crop-model (PCSE/WOFOST) ensemble hybrid; P6 = human-centred/user-facing or dataset/benchmark paper. Adjust if the real six differ.
- Recommended first target / fallback (scope-fit judgement, not a venue statement; check each CFP):
  - P1 audit/benchmark: TMLR (rolling; open now, reproducibility-friendly) -> fallback Smart Agricultural Technology (OA, lower APC) or NeurIPS 2027 E&D track (call not yet found).
  - P2 knowledge-layer/DSS: Computers and Electronics in Agriculture -> fallback Knowledge-Based Systems or Expert Systems with Applications.
  - P3 conformal prediction: TMLR -> fallback Information Fusion (uncertainty/decision fusion) or Computers and Electronics in Agriculture.
  - P4 federated GBDT: Computers and Electronics in Agriculture or IEEE IoT Journal if an IoT/edge angle exists -> fallback Smart Agricultural Technology.
  - P5 crop-model + ML ensemble: Agricultural Systems (scope demands systems framing and decision-making) -> fallback Computers and Electronics in Agriculture.
  - P6 dataset paper: Scientific Data (if a genuinely new, well-documented dataset exists) -> fallback NeurIPS E&D 2027 / Smart Agricultural Technology. P6 as HCI/user study: ACM COMPASS 2027 (ICTD fit, call not yet found) -> fallback IUI/CHI 2028 cycles (not researched).
  - Climate Change AI workshops as an early, low-cost visibility venue for P3/P4/P5 once the next call opens (date not found); check whether the workshop is archival before reusing the work in a journal.
- APC budget: if no institutional agreement or waiver, TMLR (no fee found but unconfirmed) and traditional-route journals avoid APCs; Smart Agricultural Technology is the cheapest fully-OA option found (USD 1,800, unverified); Information Fusion is the most expensive found (USD 4,840). Check Elsevier agreements through the owner's institution.

### Gaps
- Not found: CCAI next-cycle date; NeurIPS 2027 E&D dates; COMPASS 2027 CFP; IUI 2027 definitive paper deadline; any journal review times other than TMLR's target; affiliation requirements for any venue; arXiv/preprint policies for any journal; current APC confirmation on any publisher page; impact factors (not requested/not found).
- Not found: whether the Climate Change AI workshop is archival.

---

## 5. Reproducibility and archiving (Zenodo, licences, CITATION.cff, model cards)

### Takeaway
Linking GitHub to Zenodo is a three-step process (log in to Zenodo with GitHub, toggle the repo on, publish a GitHub release), producing a versioned DOI plus a concept DOI. Add CITATION.cff and keep it consistent with any .zenodo.json.

### Cited Findings
- Steps: make the repo public (you need an ownership role), sign in to Zenodo with GitHub, enable the repository at zenodo.org/account/settings/github/, then create a GitHub release; Zenodo archives a ZIP of the release and mints the DOI. Optionally generate CITATION.cff (cffinit) in the repo root; GitHub then shows "Cite this repository". Afterwards add the DOI to CITATION.cff identifiers. — [Cornell quick start](https://data.research.cornell.edu/?p=2445), [Leeds guide](https://arc.leeds.ac.uk/knowledge-centre/how-to-make-your-research-software-citable/), [Zenodo support: GitHub integration](https://support.zenodo.org/help/en-gb/24-github-integration) (search summary only)
- Conflict: Zenodo's FAQ says CITATION.cff is parsed on a best-effort basis for metadata but does not change the record's metadata, whereas a commentary source says that if both CITATION.cff and .zenodo.json exist, the integration uses .zenodo.json and ignores CITATION.cff. — [Zenodo FAQ on CITATION.cff](https://support.zenodo.org/help/en-gb/24-github-integration/96-how-does-a-citation-cff-file-affect-metadata-of-my-github-release), [rue-a.github.io](https://rue-a.github.io/github-zenodo-integration/documentation) (search summary only; sources conflict)
- NeurIPS 2026 E&D requires data and code in final form with the submission. — [NeurIPS E&D FAQ](https://neurips.cc/Conferences/2026/EvaluationsDatasetsFAQ) (search summary only)

### Inferences
- (Background knowledge, UNVERIFIED) Typical expectations: code under MIT or Apache-2.0, data under CC BY 4.0 (but respect the licence of the Kaggle source datasets; derived/audited datasets inherit their terms), a CITATION.cff, pinned requirements/lockfile, fixed seeds, a model card and datasheet/data statement (Mitchell et al. model cards; Gebru et al. datasheets), and a README reproduce-all command. Cut a Zenodo release before submission and cite the DOI in the paper; use a separate Zenodo/Figshare deposit for any data too large for GitHub.
- PCSE is EUPL: keep it as a pip dependency and note it in the licence section.

### Gaps
- GitHub and Zenodo official docs not opened (docs.github.com blocked). Venue-specific code/data requirements (TMLR, Elsevier "Data availability" statement, Scientific Data data-availability policy) not found.

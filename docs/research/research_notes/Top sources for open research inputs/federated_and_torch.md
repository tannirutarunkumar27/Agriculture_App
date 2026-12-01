# Federated-learning tooling/benchmarks for agricultural tabular data, and PyTorch retraining on a laptop or free cloud GPU (as of 2026-12-01)

Verification legend. VERIFIED = read from PyPI JSON (pypi.org/pypi/<pkg>/json), the PyTorch RELEASE.md on raw.githubusercontent.com, or a GitHub README/docs page fetched this session. UNVERIFIED = only from search summaries or from background knowledge. Not reachable from this environment: flower.ai (DNS), arxiv.org (DNS), pytorch.org and download.pytorch.org (blocked), and the GitHub REST API/gh (403 for non-attached repos). Because of this, GitHub "last push" dates could not be checked. PyPI upload dates are used as the activity signal instead.

## Q1. Which federated-learning framework should be used, and what is the current Flower version, Python requirement and ray pin?

### Takeaway
Flower 1.45.0 (PyPI 2026-11-25, Python >=3.11) is the top pick. Its `simulation` extra pins `ray==2.56.0` for Python 3.11-3.12 on all platforms, including Windows, and has no ray pin at all for Python 3.13-3.14 on Windows. Simulation therefore only installs on native Windows with Python 3.11/3.12, and the docs still call Windows support experimental and recommend WSL2. Everything else is either stale, TensorFlow-bound, or heavier than a benchmark needs. A plain numpy FedAvg is the zero-dependency fallback.

### Cited Findings
- flwr 1.45.0, uploaded 2026-11-25, `requires_python: <4.0,>=3.11`. — [PyPI flwr JSON](https://pypi.org/pypi/flwr/json)
- flwr 1.45.0 `simulation` extra: `ray==2.56.0; python >=3.11,<3.13` (applies to every platform including win32), and `ray==2.56.0; python >=3.13,<3.15 and sys_platform != "win32"`. So Windows + Python 3.13/3.14 gets no ray pin and no supported simulation. — [PyPI flwr JSON](https://pypi.org/pypi/flwr/json)
- flwr 1.45.0 has a `dp` extra requiring `dp-accounting>=0.6.0,<0.7.0`. The newest dp-accounting is 0.7.0 (2026-11-10), so `pip install flwr[dp]` would force dp-accounting 0.6.x. — [PyPI flwr JSON](https://pypi.org/pypi/flwr/json); [PyPI dp-accounting JSON](https://pypi.org/pypi/dp-accounting/json)
- Latest ray is 2.60.1 (2026-11-23); ray 2.56.0 (2026-06-29) has `cp312-cp312-win_amd64`, manylinux x86_64/aarch64 and macOS arm64 wheels for Python 3.12. The pin is therefore installable on both native Windows and WSL2 with Python 3.12. — [PyPI ray 2.56.0 JSON](https://pypi.org/pypi/ray/2.56.0/json); [PyPI ray JSON](https://pypi.org/pypi/ray/json)
- Flower docs (main branch source, read from GitHub raw): "Ray support on Windows is experimental. Flower fully supports Linux and macOS"; simulations can run from PowerShell but WSL2 is recommended. Simulation default is 2 SuperNodes and 2 CPU cores per backend worker; `num_cpus` should be an integer; resource limits are soft and only control parallelism. — [Flower how-to-run-simulations.rst](https://raw.githubusercontent.com/adap/flower/main/framework/docs/source/how-to-run-simulations.rst)
- Current docs syntax for simulation settings: `flwr federation simulation-config --num-supernodes 100 --client-resources-num-cpus 4 --client-resources-num-gpus 0.25`, or per run `flwr run . --federation-config="num-supernodes=256 client-resources-num-cpus=1"`. This CLI is new relative to older `pyproject.toml` `[tool.flwr.federations.*]` tables, so verify with `flwr --help` after install. — [Flower how-to-run-simulations.rst](https://raw.githubusercontent.com/adap/flower/main/framework/docs/source/how-to-run-simulations.rst)
- A Flower forum user on Windows 11 fixed their problem by creating the venv inside the WSL2 Linux terminal and running `flwr run` there; a Windows user separately reported a Ray `SymInitialize() failed` error with no confirmed fix. — [search summary, UNVERIFIED]; threads: [discuss.ray.io SymInitialize](https://discuss.ray.io/t/raw-syminitialize-failed-error-reported-by-others-as-well/13703), [Ray on WSL](https://discuss.ray.io/t/cannot-create-a-ray-worker-on-wsl/15578)
- flwr-datasets 0.6.1 (2026-09-08), `requires_python >=3.11`, depends on `datasets>=4.0.0,<5`. It provides `NaturalIdPartitioner` and `GroupedNaturalIdPartitioner` (partition by an existing ID column), documented in the partitioner reference. — [PyPI flwr-datasets JSON](https://pypi.org/pypi/flwr-datasets/json); [partitioner docs (search result)](https://flower.ai/docs/datasets/ref-api/flwr_datasets.partitioner.html)
- Flower examples directory includes `quickstart-sklearn`, `quickstart-xgboost`, `xgboost-comprehensive`, `quickstart-catboost`, `fl-tabular`, `quickstart-pandas`, `federated-analytics`, `fl-dp-sa`, `opacus`, `vertical-fl`, `federated-kaplan-meier-fitter`, `quickstart-numpy`, `quickstart-pytorch`. The page lists names only; contents are inferred. — [GitHub flower/examples](https://github.com/adap/flower/tree/main/examples)

### Recipe A: Flower simulation on Windows via WSL2 + Python 3.12 (ranked 1)
Commands; flwr/ray versions come from the PyPI JSON above, WSL steps are standard practice and UNVERIFIED here.
```powershell
# Windows PowerShell (admin), once
wsl --install -d Ubuntu-24.04
```
```bash
# inside Ubuntu (Ubuntu 24.04 ships python3.12; keep the repo under ~/ not /mnt/c for speed)
sudo apt update && sudo apt install -y python3.12-venv python3-pip git build-essential
python3.12 -m venv ~/venvs/fl && source ~/venvs/fl/bin/activate
python -m pip install -U pip
pip install --index-url https://download.pytorch.org/whl/cpu torch      # CPU torch; see Q5
pip install "flwr[simulation]==1.45.0" flwr-datasets scikit-learn pandas xgboost
pip list | grep -i -E "^(flwr|ray|torch) "     # expect ray 2.56.0
flwr new myapp --framework sklearn   # or copy examples/quickstart-sklearn
cd myapp && flwr run .
```
Pitfalls:
- Do not `pip install -U ray` (2.60.1) afterwards; flwr 1.45 pins `ray==2.56.0` and a mismatch breaks the simulation backend. Install `flwr[simulation]` first and let pip resolve ray.
- Python 3.13/3.14 on native Windows has no supported simulation (no ray pin for win32); stay on 3.12 (or 3.11).
- Ray in WSL2 can run out of /dev/shm or RAM; set `.wslconfig` memory and use `client-resources-num-cpus` to cap parallel clients. (General practice, UNVERIFIED.)
- Docs: cap parallelism via `client-resources-*`; if CPUs are fewer than `num_cpus`, the simulation cannot run. — [Flower docs](https://raw.githubusercontent.com/adap/flower/main/framework/docs/source/how-to-run-simulations.rst)
- Native-Windows alternative (experimental per docs): same pip commands in PowerShell with Python 3.12; expect rough edges.

### Ranked framework list ("top notch first")
1. Flower (flwr 1.45.0). Active (release 6 days before "today"), PyTorch/sklearn/XGBoost examples, simulation + Flower Datasets. Verified as above.
2. Custom numpy/scikit-learn FedAvg (logistic regression via weighted averaging of coef_/intercept_, for GBDT bagging of trees). No dependencies, runs natively on Windows. For tabular benchmarks with natural clients it is often the most transparent baseline. Reasoning, not a sourced finding.
3. NVIDIA FLARE 2.9.1 (2026-11-12), `requires_python >=3.10`, classifiers list Python 3.10-3.14 but only "Operating System :: POSIX :: Linux". Windows support for the simulator is therefore not advertised on PyPI; use WSL2. Mature, supports XGBoost federated, privacy filters. — [PyPI nvflare JSON](https://pypi.org/pypi/nvflare/json)
4. Fed-BioMed 6.5.1 (2026-11-26), `requires_python >=3.11,<3.15`. Actively released, health-oriented (researcher/node architecture, sklearn and torch). — [PyPI fedbiomed JSON](https://pypi.org/pypi/fedbiomed/json). Its OS support was not checked.
5. PySyft 0.10.2 (2026-11-21), `>=3.11`. Active but focused on remote data science/datasite workflows, not a benchmark simulator; heavier than needed. — [PyPI syft JSON](https://pypi.org/pypi/syft/json)
6. OpenFL 1.9 (2025-06-10), `<3.13,>=3.10`. Works on 3.12 but no new release for ~18 months; Python 3.13 unsupported. — [PyPI openfl JSON](https://pypi.org/pypi/openfl/json)
7. FedML 0.9.6 (2025-02-24), no `requires_python` metadata; no release for ~21 months. — [PyPI fedml JSON](https://pypi.org/pypi/fedml/json)
8. TensorFlow Federated 0.87.0 (2024-09-17), `<3.12,>=3.9`: cannot be installed on Python 3.12. Avoid. — [PyPI tensorflow-federated JSON](https://pypi.org/pypi/tensorflow-federated/json)
9. FedLab 1.3.0 (2022-10-26): stale. — [PyPI fedlab JSON](https://pypi.org/pypi/fedlab/json)
10. FLUTE (Microsoft msrflute): the PyPI name `flute` (0.2.0, 2018) is an unrelated project; FLUTE is not on PyPI under that name. Status of the GitHub repo is UNVERIFIED. — [PyPI flute JSON](https://pypi.org/pypi/flute/json)

### Inferences
- With Python 3.12 as the user's target, Flower 1.45.0 (ray 2.56.0 cp312 win_amd64 wheel exists) is installable even natively; WSL2 is recommended for reliability, not because wheels are missing.
- Python 3.12 is the sweet spot: flwr >=3.11, torch 2.15 >=3.11, xgboost 3.4.1 >=3.12, numpy 2.5.5 >=3.12, nvflare/openfl fine, TFF excluded.
- A custom numpy FedAvg is a legitimate fallback for a paper whose novelty is the benchmark/data, not the framework; cite Flower only for the optional cross-check.

### Gaps
- Could not read flower.ai docs directly (DNS blocked); Windows notes come from the GitHub raw rst, and the `flwr federation simulation-config` flags are as written in main-branch docs, not tested.
- No verification of NVFlare/Fed-BioMed/FATE/FedTree/FLUTE Windows support or GitHub activity (API 403, hosts blocked). FATE and FedTree were not checked at all.
- The `SymInitialize()` Ray-on-Windows error has no confirmed fix in what was found.

## Q2. Which federated gradient-boosting options exist?

### Takeaway
Flower's `xgboost-comprehensive` example (bagging and cyclic, HIGGS, Flower Datasets partitioners) is the most accessible. Federated XGBoost also exists in NVFlare. SecureBoost/FATE and Federated Forest were not verified here.

### Cited Findings
- Flower `xgboost-comprehensive`: two strategies. Bagging trains one tree per client per round and the server aggregates (M x R trees); cyclic passes the model client to client, one per round and needs more rounds. Dataset HIGGS via Flower Datasets; partitioners uniform, linear, square, exponential; run with `pip install -e .` then `flwr run . --stream`. — [GitHub example](https://github.com/adap/flower/tree/main/examples/xgboost-comprehensive)
- xgboost 3.4.1 (2026-08-15) requires Python >=3.12 and ships `win_amd64` and manylinux wheels; `xgboost-cpu` 3.4.1 also exists. — [PyPI xgboost JSON](https://pypi.org/pypi/xgboost/json)
- Flower also has `quickstart-catboost` and `quickstart-xgboost` examples (names only). — [GitHub examples](https://github.com/adap/flower/tree/main/examples)
- Xtra-Computing/NIID-Bench README lists algorithms FedAvg, FedProx, SCAFFOLD, FedNova (and MOON); its follow-up FedTree (federated GBDT) was not verified here. — [NIID-Bench README](https://github.com/Xtra-Computing/NIID-Bench)
- A 2024 paper "A Federated Learning Benchmark on Tabular Data: Comparing Tree-Based Models and Neural Networks" exists (arXiv 2405.02074); content could not be fetched (arxiv.org blocked). — [search result](https://arxiv.org/pdf/2405.02074) UNVERIFIED

### Inferences
- For a small agricultural table, tree-bagging in Flower (or numpy bagging of sklearn/XGBoost trees) is enough; SecureBoost/FATE adds cryptographic overhead only needed for vertical FL, which is not the natural-client scenario.

### Gaps
- FATE/SecureBoost, FedTree and Federated Forest: current versions, Windows support and maintenance were not checked.
- The content of arXiv 2405.02074 (partitioning, natural or synthetic, findings) was not read.

## Q3. Which differential-privacy accounting and privacy-audit (membership/attribute inference) tools are best?

### Takeaway
Opacus 1.6.0 (DP-SGD for PyTorch, CPU fine) plus Google dp-accounting 0.7.0 are the current picks; diffprivlib covers sklearn-style DP models but has not been released since April 2025. For audits, Privacy Meter is the best-known tool, but the name "privacy-tests-library" could not be found.

### Cited Findings
- Opacus 1.6.0 (2026-05-05), requires `torch>=2.6.0`, numpy, scipy, opt-einsum. — [PyPI opacus JSON](https://pypi.org/pypi/opacus/json)
- dp-accounting 0.7.0 (2026-11-10), `>=3.10`; 0.6.0 also `>=3.10`. — [PyPI dp-accounting JSON](https://pypi.org/pypi/dp-accounting/json)
- diffprivlib 0.6.6 (2025-04-10), `>=3.8`. — [PyPI diffprivlib JSON](https://pypi.org/pypi/diffprivlib/json)
- tensorflow-privacy 0.9.0 (2024-02-14), `>=3.9,<3.12`: not installable on Python 3.12. — [PyPI tensorflow-privacy JSON](https://pypi.org/pypi/tensorflow-privacy/json)
- ML Privacy Meter (GitHub privacytrustlab/ml_privacy_meter): supports membership inference, range membership inference, dataset-usage cardinality inference and DP-lower-bound auditing; install `pip install -r requirements.txt` or `conda env create -f env.yaml`; audit configured via a `.yaml` with `dataset` and `model_name`; README badge shows Python 3.12; no GitHub releases listed; README says it works with "all datasets and model classes" and lists Purchase-100/Texas-100 (not labelled tabular). — [GitHub README](https://github.com/privacytrustlab/ml_privacy_meter)
- PyPI has a distribution `Privacy-Meter` 1.0.1 (`>=3.8.0`), described as "an open-source library to audit data privacy in statistical and machine learning"; whether it is the same code as the GitHub repo was not checked. — [PyPI privacy-meter JSON](https://pypi.org/pypi/privacy-meter/json)
- Adversarial Robustness Toolbox 1.20.1 (2025-07-07) includes membership and attribute inference attacks; `privattacks` 1.4 (2025-07-24, `>=3.9`) targets attribute inference and re-identification on pandas tabular data. — [PyPI ART JSON](https://pypi.org/pypi/adversarial-robustness-toolbox/json); [PyPI privattacks JSON](https://pypi.org/pypi/privattacks/json); [search summary on privattacks scope](https://pypi.org/project/privattacks/) UNVERIFIED
- No package or repo called "privacy-tests-library" was found in search; Synth-MIA (arXiv 2509.18014, tabular synthetic-data MIA) was suggested. — [search result](https://arxiv.org/html/2509.18014v1) UNVERIFIED

### Inferences
- Ranking for this project: Opacus + dp-accounting (if a neural model gets DP-SGD) > diffprivlib (only for sklearn DP baselines) > ART or a hand-written shadow-model/loss-threshold MIA for the audit > Privacy Meter (heavier, config-driven, image/NN oriented).
- If flwr[dp] is used, dp-accounting is pinned to 0.6.x; otherwise 0.7.0 is fine.

### Gaps
- Opacus is not verified against torch 2.15 beyond `torch>=2.6.0`.
- Privacy Meter's real tabular support and PyPI-vs-GitHub relation are unverified. Name "privacy-tests-library" unresolved (possibly a misremembered name).

## Q4. Which existing federated benchmarks exist, and do any use natural clients, especially for agriculture?

### Takeaway
No established federated benchmark with natural farm clients on tabular agricultural data was found. Generic benchmarks are either synthetic splits of centralized data (NIID-Bench), healthcare (FLamby), or image/text (LEAF/FEMNIST). Agricultural FL papers mostly partition Kaggle-style tables synthetically, so a natural-client agricultural benchmark would itself be a contribution.

### Cited Findings
- NIID-Bench: datasets MNIST, CIFAR-10, Fashion-MNIST, SVHN, FEMNIST, adult (a9a), rcv1, covtype; partitions are label skew (quantity/Dirichlet), feature skew (noise, synthetic, FEMNIST writers) and quantity skew; the FEMNIST writer assignment is random and equal, so not a true per-user split; MIT license; no releases. — [NIID-Bench README](https://github.com/Xtra-Computing/NIID-Bench)
- FLamby (owkin): seven datasets Fed-Camelyon16, Fed-LIDC-IDRI, Fed-ISIC2019, Fed-TCGA-BRCA, Fed-Heart-Disease, Fed-IXITiny, Fed-KITS2019. Natural centers (hospitals) are its design principle (centers per dataset not stated on the fetched page); latest release 0.1.0 Jan 2024; MIT; install via `make install`/conda; not on PyPI (`flamby` returned 404). Only Fed-Heart-Disease is likely tabular (UNVERIFIED). — [FLamby GitHub](https://github.com/owkin/FLamby)
- LEAF: FEMNIST in Flower Datasets (`flwrlabs/femnist`) is partitioned by `writer_id` with `NaturalIdPartitioner` (natural clients, image data). PyPI `leaf` 1.0.7 (2020) is an unrelated package. — [HF dataset card via search](https://huggingface.co/datasets/flwrlabs/femnist); [PyPI leaf JSON](https://pypi.org/pypi/leaf/json)
- FedScale: PyPI `fedscale` 1.0 (2024-04-06); no further verification (image/text/speech realistic-client benchmark, to my knowledge, UNVERIFIED). — [PyPI fedscale JSON](https://pypi.org/pypi/fedscale/json)
- Agriculture-specific (all from search summaries, UNVERIFIED, arxiv.org blocked):
  - "The Role of Cross-Silo Federated Learning in Facilitating Data Sharing in the Agri-Food Sector" (arXiv 2104.07468) — [link](https://arxiv.org/pdf/2104.07468)
  - "Model Pruning Enables Localized and Efficient Federated Learning for Yield Forecasting and Data Sharing" (arXiv 2304.09876): soybean yield data, weather/soil/management for 9 US states by county, 1980-2018; its FL partition was not confirmed. — [link](https://arxiv.org/pdf/2304.09876v1.pdf)
  - FedFiTS (arXiv 2509.19120) uses the Crop Recommendation data (22,000 rows per summary) with a synthetic non-IID split to simulate farms/regions, so not natural. — [link](https://arxiv.org/pdf/2509.19120)
  - Hierarchical FL for crop yield with farm clients (arXiv 2510.12727, Oct 2025): dataset/partition not confirmed. — [link](https://www.arxiv.org/pdf/2510.12727)
  - Waikato "agricultural edge hardware testbed" and a WHIN (Indiana, 10 counties) sensor benchmark: not verified. — [link](https://researchcommons.waikato.ac.nz/entities/publication/def86143-7cf2-42d5-a86c-d5efc3e6421f)
  - FecalFed: poultry images, farm-split called for; images not tabular. — search summary only
- Natural-client candidates for tabular crop data, as inferred from the above: US county/state-level yield tables (USDA NASS etc.), national or regional crop-survey tables, per-region weather-station data. Per-farm data is rarely public.

### Inferences
- "Natural" for this project will likely mean state/county/country/region (or soil-survey source) rather than individual farm; the write-up should say so explicitly and not claim per-farm clients.
- Using Flower Datasets `NaturalIdPartitioner` on a region column gives natural clients with no custom code; Dirichlet/label-skew partitions (NIID-Bench style) should be reported as a separate, synthetic comparison.
- Flower, NIID-Bench and FLamby are references for methodology, not data sources for agriculture.

### Gaps
- None of the agricultural papers' datasets/partitions were read; verdicts on "natural" are not confirmed.
- FedScale and LEAF code status, FLamby tabular details and any agri-specific FL benchmark repository remain unchecked.

## Q5. What is the simplest working route to CPU-only PyTorch 2.x on Windows with Python 3.12, and what are the cloud options?

### Takeaway
Simplest route: native Windows Python 3.12 venv, `pip install torch --index-url https://download.pytorch.org/whl/cpu` (a win_amd64 cp312 wheel exists for torch 2.15.0). Use WSL2 only if Flower simulation/ray proves flaky. For GPU, Kaggle (~30 h/week) is the most predictable free option; Colab limits are unpublished; Lightning and Paperspace free terms are in flux.

### Cited Findings
- torch 2.15.0 (PyPI 2026-10-28), `requires_python >=3.11`, wheels `cp312-cp312-win_amd64`, `manylinux_2_28_x86_64/aarch64`, `macosx_14_0_arm64`; the NVIDIA/CUDA dependencies in its metadata apply only on Linux, consistent with the Windows PyPI wheel not pulling CUDA libs (whether the PyPI Windows wheel is CPU-only is UNVERIFIED here). — [PyPI torch JSON](https://pypi.org/pypi/torch/json)
- PyTorch release matrix: 2.15 supports Python >=3.11 (<=3.15), CUDA 13.2; 2.16 is scheduled to branch 30 Nov 2026 and release 22 Dec 2026 (tentative). — [PyTorch RELEASE.md](https://raw.githubusercontent.com/pytorch/pytorch/main/RELEASE.md)
- Official guidance pattern for CPU wheels: `pip install torch ... --index-url https://download.pytorch.org/whl/cpu`; the PyTorch site says Windows supports Python 3.10-3.14 (search snippet). Host blocked here, so not re-verified. — [previous-versions page](https://docs.pytorch.org/get-started/previous-versions/) UNVERIFIED
- Colab: Google publishes no fixed limits for the free tier (idle timeout, max lifetime, GPU model vary); third parties report ~12 h sessions and ~30 GPU-h/week (unverified estimate). — [Colab FAQ](https://research.google.com/colaboratory/faq.html); [aimultiple](https://aimultiple.com/free-cloud-gpu)
- Kaggle: third-party sources agree on ~30 GPU-h/week (reports of 30-41), 12 h per CPU/GPU session, 9 h TPU; active sessions count against quota; reset timing conflicts between sources; one claim that P100 was retired on 2026-09-15 is single-source and unconfirmed. Internet access toggle and GitHub import behaviour not confirmed in results. — [Kaggle forum/NVIDIA blog via search](https://developer.nvidia.com/blog/how-kaggle-makes-gpus-accessible-to-5-million-data-scientists/) UNVERIFIED
- Lightning AI: sources conflict. Older model: 15 free monthly credits (~22 T4 hours); a September 2026 pricing page says a one-time grant of up to 30 credits (5 on signup + 25 with a card), expiring after 12 months, T4 rate raised from $0.19 to $0.55/hr. Free tier studio restarts every 4 h, up to 2 concurrent GPUs. Not confirmed on Lightning's own pages. — [usagepricing](https://www.usagepricing.com/blueprint/activity/lightning-ai-2026-09-21-gpu-rate-card-reprice); [aicreditmart](https://aicreditmart.com/ai-credits-providers/lightning-ai-free-plan-22-gpu-hours-month-guide-2026/) UNVERIFIED
- Paperspace (DigitalOcean): free notebook GPU reported as M4000 8 GB, 6 h auto-shutdown, public notebooks by default, one concurrent notebook; sources conflict on card requirement; reports that the product is being folded into DigitalOcean. Lowest priority. — [aicreditmart](https://aicreditmart.com/?p=10000012); [DO docs](https://docs.digitalocean.com/products/paperspace) UNVERIFIED

### Recipe B: CPU-only torch on Windows, Python 3.12 (native, ranked 1)
PowerShell (the pip index URL pattern is from the official docs; versions from PyPI JSON):
```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1          # if blocked: Set-ExecutionPolicy -Scope Process Bypass
python -m pip install -U pip
pip install torch --index-url https://download.pytorch.org/whl/cpu
# pin for reproducibility, e.g.:  pip install "torch==2.15.0" --index-url https://download.pytorch.org/whl/cpu
pip install numpy pandas scikit-learn xgboost "flwr[simulation]==1.45.0"
python -c "import torch;print(torch.__version__, torch.cuda.is_available())"   # expect 2.15.0+cpu False
```
If the pytorch.org index is unavailable, plain `pip install torch` from PyPI also gives a cp312 win_amd64 wheel (CPU vs CUDA flavour UNVERIFIED). Conda route (`conda create -n fl python=3.12; pip install ...`) offers nothing the venv lacks, and conda-forge/`pytorch` channel status was not checked. WSL2 route: Recipe A.

### Recipe C: run a GitHub repo on Colab / Kaggle (commands from general knowledge, UNVERIFIED here)
```python
# Colab (Runtime > Change runtime type > T4 GPU, or CPU)
!git clone https://github.com/<user>/<repo>.git && cd <repo>
%cd <repo>
!pip install -r requirements.txt
!python -m <package>.train --num-trees 100
```
Colab can open a notebook straight from GitHub via `https://colab.research.google.com/github/<user>/<repo>/blob/main/<nb>.ipynb`. On Kaggle: new notebook > Settings > Accelerator GPU and Internet On (phone-verified accounts), then the same `git clone` and `pip install`. Save outputs under `/kaggle/working` (Kaggle) or Drive (Colab). Colab and Kaggle already include a torch build (check `torch.__version__`; `pip install` only if a repo pins otherwise).

### Checklist: making a legacy repo (hard-coded NUM_TREES, sys.path hacks) reproducible
These are engineering recommendations, not sourced facts.
1. Create `pyproject.toml` with `requires-python = ">=3.12"` and a pinned `requirements.lock` (`pip freeze` from a passing run). Pin torch/numpy/sklearn/xgboost/flwr versions from this note.
2. Make the code an installable package (`pip install -e .`) and delete `sys.path.append`/`sys.path.insert` lines; use package-relative imports.
3. Move hard-coded `NUM_TREES` and other constants into a dataclass/YAML config with CLI override (`--num-trees`), defaulting to the old value so published results are not changed.
4. Seed everything (`random`, `numpy`, `torch.manual_seed`, `torch.use_deterministic_algorithms` where possible, DataLoader `generator` and `worker_init_fn`); log versions and config alongside outputs.
5. Replace absolute/Windows paths with `pathlib` and a `DATA_DIR`/`OUT_DIR` env var or arg; no data in git.
6. Device-agnostic code: `device = "cuda" if torch.cuda.is_available() else "cpu"`; guard `.cuda()` calls; set `torch.set_num_threads`.
7. Add a smoke test (tiny subset, 1 epoch, a few trees) that runs on CPU in under a minute, executed in CI and as the first Colab cell.
8. Checkpoint and resume (`torch.save` with config + RNG state), because Colab/Kaggle/Lightning sessions disconnect (Lightning free studio restarts reportedly every 4 h).
9. Ship a one-click Colab notebook that clones, installs and runs the smoke test, then the full run, and writes results to a mounted folder.

### Inferences
- A laptop CPU is enough for tabular models; GPU is only needed if the hybrid model is large. Kaggle gives the most predictable free GPU quota; Colab is easiest for GitHub import; Lightning/Paperspace should be treated as unreliable until their terms are checked on the official pages.
- Because torch 2.15 and xgboost 3.4.1 need >=3.11/>=3.12, a legacy repo pinned to Python 3.8-3.10 or old torch will need dependency upgrades before running on any of these platforms.

### Gaps
- pytorch.org and download.pytorch.org were unreachable, so the official install selector output, the exact current `+cpu` wheel list and whether PyPI's Windows wheel is CPU-only could not be verified.
- No official Kaggle, Lightning or Colab documentation pages were fetched; all quota figures are third-party and sometimes contradictory. Check the in-app quota displays before relying on them.
- Whether Colab's image currently ships torch 2.15 and which Python version Colab/Kaggle default to was not checked.

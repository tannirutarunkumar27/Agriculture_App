# Tech-debt audit (engineering:tech-debt framework)

*Date 2026-12-01. Scope: `cropdss/`, `tests/`, `configs/`, `results/`, `docs/`, legacy `KG-Hybrid/`.
Priority = (Impact + Risk) × (6 − Effort), each 1–5 (higher priority = bigger number). Counts below come from commands run on
the repo, not estimates.* Status: **Done** (committed + tested) · **Done, untested** (cannot be verified here) · **Deferred** · **Blocked** (needs the owner).

## Findings and scores

| # | Debt | Type | Evidence | I | R | E | Priority | Status |
|---|---|---|---|---|---|---|---|---|
| 1 | Pinned/tested versions missing; `pyproject` unpinned | Dependency | deps had no versions; results depend on sklearn/xgboost internals | 3 | 4 | 1 | **35** | **Done** — `requirements-lock.txt` (exact versions, Python 3.13), lower bounds in `pyproject.toml`, optional groups |
| 2 | No CI | Infra/Test | no `.github/` | 4 | 4 | 2 | **32** | **Done, untested** — `.github/workflows/ci.yml` pushed (ruff + pytest, Python 3.12 against a lock built on 3.13). It has **not run**; if a numerical test differs, regenerate the lock on the CI interpreter |
| 3 | Model factories copy-pasted in 4 modules, `FEATURES` in 3 | Code | 7 `XGBClassifier/RandomForestClassifier(` sites | 3 | 3 | 1 | **30** | **Done** — `cropdss/models.py` (frozen presets) + `constants.py`; all committed results re-run and deep-compared with 0 differences |
| 4 | Legacy `test_*.py` experiment scripts (no assertions, need torch) collectable by pytest | Test | 6 files, 0 asserts | 2 | 3 | 1 | **25** | **Done** — `KG-Hybrid/src/conftest.py` ignores them |
| 5 | Hard-coded `NUM_TREES=4400`, `MAX_LEAVES=27`, silent `np.clip` of leaf indices (legacy) | Code | `robustness_utils.py:30-32,56` | 3 | 4 | 2 | **28** | **Deferred** — needs torch + weights to verify; fix = raise on out-of-range instead of clipping (`docs/03_code_review.md` #4) |
| 6 | Identity/attribution: remote branch still holds Claude-authored history; local line rewritten | Process | 28 commits rewritten locally, tree identical | 3 | 3 | 1 | **24** | **Blocked on owner** (delete/force-push decision). Workaround in use: second local line pushes fast-forward commits |
| 7 | `cp_mda_exact_sets` is a *reconstruction* of a published algorithm; literature claims are search summaries | Documentation | research notes: no page opened | 2 | 4 | 2 | **24** | **Partly done** — reference code read (2026-12-01): my Nested differs (union masking in the reference), Exact is the complete-row special case; faithful classification analogues implemented + unit-tested (`mask_conformal.cp_mda_*_ref_sets`, docs/14 Result 3b). Paper texts still unread |
| 8 | No linter | Code | — | 2 | 2 | 1 | **20** | **Done** — ruff (E,F,W,I,B) configured and clean; found 16 real findings (unused imports from the refactor etc.). Formatting **not** enforced: 14 files would be reformatted (diff churn) |
| 9 | Reproduction steps / results index missing | Docs | README only covered legacy | 2 | 2 | 1 | **20** | **Done** — README section, `results/README.md` |
| 10 | "Re-run and compare" was a manual ad-hoc check | Test | used 3 times by hand | 2 | 3 | 1 | **25** | **Done** — `python -m cropdss.compare_results` + 3 tests; sanity-run on all 6 committed results |
| 11 | Docs sprawl and stale numbers (docs 05/07 progress logs long; some counts outdated) | Docs | 14 numbered docs + research | 2 | 2 | 2 | **16** | **Deferred** — prune once the history question is settled |
| 12 | Legacy `KG-Hybrid` mechanisms (gate no-op, constant knowledge bias, in-sample leaf features, self-distillation) | Architecture | `docs/03_code_review.md` #2–#6 | 3 | 4 | 4 | **14** | **Deferred by design** — ADR-001: baseline only, no claims from it |
| 13 | 24 legacy modules mutate `sys.path` | Code | `grep -rl sys.path KG-Hybrid/src` = 24 | 3 | 2 | 4 | **10** | **Deferred** — package the legacy code properly if/when it is revived |
| 14 | Long functions `exp_knowledge.run`, `exp_missing.run` (~100 lines each) | Code | line counts | 2 | 2 | 3 | **12** | **Deferred** |
| 15 | Synthetic-data helpers duplicated across test files | Test | 6 test files | 2 | 1 | 2 | **12** | **Deferred** — move to shared fixtures |
| 16 | EcoCrop table must be fetched by hand; licence unresolved | Data | `data/external/` gitignored | 2 | 3 | 1 | **25** | **Done (documented)** — fetch helper + README; table deliberately not committed |

## Phased plan
* **Phase 0 (done today):** items 1, 3, 4, 8, 9, 10, 16 and the CI file (2). Verified by: 142+ tests passing, ruff clean, all committed results reproduced identically after the refactor.
* **Phase 1 (next sprint, needs the owner):** resolve #6 (history), #7 (open the two papers and check the CP-MDA reconstruction), confirm CI turns green (#2), fix #5 when torch/weights are available.
* **Phase 2 (alongside feature work):** #11, #14, #15; revisit #12/#13 only if KG-Hybrid is revived as a baseline.

## What was *not* verified
CI has not executed; the lock file was produced on Python 3.13 while CI uses 3.12; `ruff format` was deliberately not applied; legacy code paths that need torch/weights were not run.

# paper/

* `main.tex`, `refs.bib`, `highlights.txt`, `figures/`, `generated/`, `make_assets.py` — the **audit + negative-result paper** (neutral natbib article). Every number, table and figure is generated from `results/*/metrics.json` (`python3 paper/make_assets.py` from the repository root). It reads seven run records (the four original runs plus `kaggle_forensics`, `knowledge_controls`, `second_benchmark`) and refuses dirty-tree records; its assertions stop the build if a claim in the text stops being true.
* `GUIDE.md`: every formula (copied from `main.tex`), figure and table with its purpose and how to read it. Written by `scripts/build_paper_guides.py` and checked by `tests/test_paper_guides.py`, so it cannot go stale.
* `kg_hybrid/` — the revised **KG-Hybrid Springer Nature manuscript** (`main.tex`), one extra BibTeX entry and the change log. Its five figures and `sn-bibliography.bib` are in the authors' Overleaf project and are not in this repository.

`main.tex` compiles with TeX Live 2023 (pdflatex + bibtex) without errors; `kg_hybrid/main.tex` was not compiled (its figures and bibliography are in Overleaf). Fill the author placeholders and verify every reference before submission.

This paper keeps its own neutral `article` format. TMLR (the first-choice venue) requires `tmlr.sty`, and an Elsevier/KeAi submission can reuse the `elsarticle` preamble of `paper3/main.tex`. See `docs/16_status_and_next_steps.md`.

## Novelty (provisional, "to our knowledge")
0. **Framing (revised 2026-12-06):** the paper is presented as a six-step audit protocol (Table 1 in the paper) applied to the Kaggle table, the simulated AgriField panel and a second table, with the knowledge-injection negative result as the protocol's last step.
   Closest prior work is an unreviewed 2026 Zenodo audit of the same table (Das & Das, DOI 10.5281/zenodo.24333947; only its abstract was read, via DataCite). It reports noise sensitivity of the model ranking and a chance-level fertiliser table. We did not run either, and the paper says so. Re-read the full preprint before submission and adjust the comparison.
1. A shuffled-control and oracle-ceiling protocol for testing injected agronomic priors. Independent knowledge does not beat its shuffled control.
2. A label-violation audit of benchmark labels against independent sources.
3. A reproducible forensic battery with null tests showing that the Kaggle table behaves like independent uniform draws per class.
4. A recoverability diagnosis of a simulated benchmark.

That the table is synthetic is not new; the controls and the nulls are the contribution.

## Target journals (snippet-level evidence; verify each Guide for Authors)
On "Amrita journals", see `paper3/README.md`. No Amrita-owned journal fits. Prefer Scopus Q1/Q2 journals that Amrita funds or has agreements with.

| # | Journal | Publisher | Amrita link | OA / APC (snippet) | Template / references | Fit |
|---|---|---|---|---|---|---|
| 1 | TMLR | OpenReview | Scopus status unverified | No fee [unverified] | `tmlr.sty` mandatory | HIGH with a general-protocol framing |
| 2 | Artificial Intelligence in Agriculture | KeAi | Agri-AI, fully OA | USD 1,100 + VAT vs 900 (conflict) | likely `elsarticle` [unverified] | HIGH |
| 3 | PLOS ONE | PLOS | — | not retrieved | PLOS template, Vancouver numeric | HIGH on the negative-result criterion |
| 4 | Smart Agricultural Technology | Elsevier | Amrita authors published here | Fully OA, USD 1,800 | `elsarticle` | MED-HIGH |
| 5 | Ecological Informatics | Elsevier | Q1/Q2 rule (verify) | up to USD 2,200 | `elsarticle` | MED |
| 6 | Scientific Reports | Springer Nature | Amrita has paid APCs here; Springer Nature India agreement listed | up to USD 2,850 | `sn-jnl`; at most 6 keywords; data statement mandatory | MED |
| 7 | Expert Systems with Applications | Elsevier | Q1/Q2 rule (verify) | USD 3,040–3,630 (conflict) | `model5-names` + `apalike` | LOW-MED |
| 8 | IEEE Access | IEEE | IEEE–Amrita OA agreement listed | USD 2,075 | IEEE Access template | LOW-MED |

Recommended order: TMLR (framed as a general evaluation protocol), then AIA, PLOS ONE, SAT, Ecological Informatics, Scientific Reports. If Amrita recognition needs a verified Scopus Q1/Q2 journal, AIA moves first. Computers and Electronics in Agriculture is a poor primary target, because its scope treats ML prototyping on published data as preliminary.

* `authors.tex` and `SUBMIT_FIRST.md` (in each zip): the author block lives only in `authors.tex`; `SUBMIT_FIRST.md` lists every placeholder still in `main.tex` and `refs.bib` (author details, journal, funding, repository URL, dataset access dates, competing-interest statement) and is regenerated at each build.

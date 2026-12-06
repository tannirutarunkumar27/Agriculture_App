# Paper 1: KG-Hybrid (Springer Nature, `sn-jnl`, `sn-mathphys-num`)

This package is **source only**. It was not compiled here, because it needs files that live in your Overleaf project and not in this repository.

## In this package
* `main.tex`: the revised manuscript (see `KG_HYBRID_REVISION_NOTES.md` for what changed and why).
* `extra_refs.bib`: one new entry, `kaggle_crop`, to append to your `sn-bibliography.bib`.
* `KG_HYBRID_REVISION_NOTES.md`: change log, the list of citation keys the manuscript uses, and open items.

## You must add before compiling (Overleaf)
1. The Springer Nature template files: `sn-jnl.cls`, `sn-mathphys-num.bst` (from the journal's template).
2. Your `sn-bibliography.bib`, containing every key listed in the revision notes, plus the entry in `extra_refs.bib`.
3. The five figures referenced by `main.tex`: `kg_hybrid_architecture.png`, `early_exit_inference.png`, `fig3_baseline_metrics_heatmap.png`, `fig4_ablation_dotplot.png`, `fig5_robustness_heatmap.png`.

## Still open
* The `kaggle_crop` entry needs its release year, licence and your access date (not retrievable from the build environment).
* Re-check every key in your bibliography; `docs/42_reference_verification_report.md` and `scripts/verify_refs.py` can do this for any `.bib` file (`python3 scripts/verify_refs.py` lists the bibliographies it covers).

# paper/

* `main.tex`, `refs.bib`, `highlights.txt`, `figures/`, `generated/`, `make_assets.py` — the **audit + negative-result paper** (neutral natbib article). Every number, table and figure is generated from `results/*/metrics.json` (`python3 paper/make_assets.py` from the repository root). It reads seven run records (the four original runs plus `kaggle_forensics`, `knowledge_controls`, `second_benchmark`) and refuses dirty-tree records; its assertions stop the build if a claim in the text stops being true.
* `kg_hybrid/` — the revised **KG-Hybrid Springer Nature manuscript** (`main.tex`), one extra BibTeX entry and the change log. Its five figures and `sn-bibliography.bib` are in the authors' Overleaf project and are not in this repository.

Neither manuscript has been compiled by the assistant (no TeX installation was available). Compile in Overleaf, fill the author placeholders and verify every reference before submission. See `docs/16_status_and_next_steps.md`.

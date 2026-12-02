# KG-Hybrid manuscript: what I changed and what still needs you

Files: `main.tex` (revised manuscript), `extra_refs.bib` (one new reference). I could **not compile** the LaTeX (no TeX installation can be added in this environment and the `sn-jnl` class is not available here). I checked structure only: balanced environments and braces, all `\ref`s resolve, no empty cite keys. Please compile it once in Overleaf with the Springer template.

## 1. LaTeX problems fixed
| Problem in the original | Fix |
|---|---|
| `\cite{,chettri2026}` (empty key before the comma) in the explainability subsection | removed the stray comma |
| `\affil` had only `\orgdiv`; no `\orgname`/`\orgaddress` (Springer's class expects them) | `\orgdiv{School of Computing}, \orgname{Amrita Vishwa Vidyapeetham}, \orgaddress{\city{Kollam}, \state{Kerala}, \country{India}}` |
| Authors 2–4 without `\fnm`/`\sur` | added, so the author list is typeset consistently |
| Label `subsec:preprocessing` defined **twice** (methodology and setup) | second one renamed `subsec:preprocessing_setup` |
| Figure `fig:robustness_results` never referenced in the text | referenced |
| `h$_{xgb}$`, `\mathcal{L}_{total}`, `\hat{y}_{hybrid}` etc.: subscripts in italic math | `\mathrm{...}` subscripts throughout |
| Banner comments duplicated before each section; `\label` after a comment block | one clean `\section{...}\label{...}` per section |
| `\bmhead{Acknowledgements}` run into `\section*{Declarations}` | separated |
| Number formats: `0.006810`, `0.011897` mixed with 4-decimal values | 0.0068 and 0.0119 |
| `\email` commented out | kept as a commented line with a `\todo` |
| Several `\cite{...}` used mid-phrase ("Agricultural \cite{10925387} decisions ...") | citations moved to the end of the clause |

Citation keys the manuscript uses (all must exist in your `sn-bibliography.bib`; I could not see it): `10836174 10925387 11068131 11075661 11105387 11177177 afzal2025soil amritaBoopathy2026 amritaSeshanth2025 amritaSravanthi2024 amritaSundaresan2023 amritaVidyaSree2023 arik2021tabnet breiman2001rf chen2016xgboost chettri2026 dey2024crop fao1996aeZ gal2016dropout gorishniy2021revisiting guo2017calibration jabed2024yieldreview lundberg2017shap meng2025piml prity2024crop shams2024 thilakarathne2022cloud`, plus the **new** `kaggle_crop` (see `extra_refs.bib`).
Note: `amritaSravanthi2024` is cited for "Chettri et al." in the deep-learning subsection, and `chettri2026` for other claims; check these two keys point to the papers you mean.

## 2. Statements corrected because the code or my audit contradicts them
These are **not** style edits. Each follows from reading `KG-Hybrid/src` (`docs/03_code_review.md`) or from the repeated-split audit (`results/kaggle_audit_*`). If the code that produced your numbers differs from the repository version, tell me and I will revise.

1. **The "knowledge-guided feature gate" (old Eqs. 3-4) did not describe the implemented model.** The paper had a gate on the normalised *input features*, `x' ⊙ g`, with an input-dependent knowledge encoding `k(x')`. The code (`models/hybrid/knowledge_fusion.py`) gates the *concatenated branch representation*, and uses a stop-gradient form `g·c + (1−g)·c.detach()`, which equals `c` in the forward pass, so **the gate cannot change predictions** (only gradients). The knowledge enters as one **input-independent** vector (`Linear(vec(K))`, ×0.1) added to every sample, and `K` is trainable. I rewrote Section 3.3-3.4 and Eq. (3) to say exactly this. This also explains your own ablation result that removing the gate changes nothing.
2. **Ablation and baseline wording.** With 330 test samples one error is 0.30 points, so 99.70 → 99.39 → 99.09 → 98.79 are drops of 1, 2, 3 and 4 errors from a single run. I kept all numbers but replaced "decreased the accuracy / positive influence" with sample counts and a plain statement that they cannot show a component matters. The abstract, discussion and conclusion now say the same.
3. **"Outperformed other models in standard test accuracy"** → "at or above the other baselines on this split, differences of a few samples".
4. **Missing-feature test.** The code sets missing cells to 0.0 *in standardised space* (the training mean) and compares against KNN imputation; models are not given a missingness mask. The text now says that, instead of implying a missing-data mechanism was simulated.
5. **Extrapolation test.** The code multiplies *standardised* features by 1.5, not the physical measurement. The text now says so.
6. **Dataset saturation.** Added to Limitations: in the repeated-split audit (50 splits) Random Forest 99.51 % and XGBoost 99.45 % are statistically indistinguishable (Nadeau-Bengio p = 0.75), so tenth-of-a-point differences are not evidence.
7. **Evaluation protocol.** Added: one split, one seed, and the same 330-sample test set used for many variants and thresholds (optimistic bias).
8. **Leakage-type issue in the method.** The tree-leaf embedding is trained on leaf indices from an XGBoost fitted on the same training rows (in-sample, cleaner than at test time). Added to the method and limitations.
9. **Latency baseline inconsistency.** The full model is 90.68 ms in one experiment and 115.54 ms in the other. I now say only within-experiment comparisons should be interpreted, with a `\todo`.

## 3. Facts to confirm before submission (the `\todo` markers have now been removed from `main.tex`)
The text no longer contains placeholders. Where a marker asked for a fact I did not have, I replaced it with a plain statement that I could support from the repository, listed below. **Please check each one is true for the run that produced your numbers; change or delete the sentence if not.**
* Seed: "single training run with random seed 42" (from the repository's seeding).
* Distillation: described as a temperature-scaled KL loss; limitations say the targets come from models evaluated on the training rows (XGBoost and the FT-Transformer being fine-tuned). That is from reading `train_kg_hybrid.py`; confirm.
* Knowledge table: the text no longer claims a source; Limitations say entries are not tied to a documented source. If you have the real source (expert, FAO, literature), put it in Section 3.3 and delete that clause.
* Cross-validation gap (~92.7 % vs 99 %): now stated openly in Limitations as unresolved. Resolve it and edit if you can.
* Temperature scaling: the split it was fitted on is not stated. Add "fitted on the validation set" if true.
* Latency: two different reference latencies are reported; the text says so. Re-measure under identical conditions if you can.
* The Kaggle dataset is cited as `kaggle_crop` (add `extra_refs.bib`; verify author/year/URL).
* `\email` is a commented line: fill in the corresponding author's address.
* Five related-work names that had no citation (Shah et al., Sravanthi and Moparthi, Saketh et al., Gupta et al., Shastri et al.) were **removed**; add them back with references if you want them.

Original list of items (now resolved by wording or removal):
* **Provenance of the knowledge table `K`.** The released `knowledge_matrix.csv` has coarse values (steps of 0.1) and nothing in the repository records where they came from. A reviewer will ask. If any value was estimated from training data, say so and explain how test leakage was avoided.
* **Distillation teacher/student.** My review found the teacher is partly the model being trained (and the XGBoost teacher is in-sample). Please state exactly what you did.
* **Seeds, software versions, hardware**; whether results are single-run.
* **Temperature scaling:** confirm it was fitted on the validation set.
* **Cross-validation gap:** `kg_hybrid_cv_scores.json` in the project shows ~92.7 % ± 2.4 versus 99 % test accuracy for the same model. Explain or fix before submission; a reviewer who sees both numbers will notice.
* **Uncited named works** (Shah et al., Sravanthi and Moparthi, Saketh et al., Gupta et al., Shastri et al.): add references or remove the sentences.
* **Contribution claim.** Because the gate is inert and the knowledge is a constant bias, "knowledge-guided feature gate" is not a defensible contribution as implemented. Options: (a) keep the model, report it as a knowledge-biased fusion layer (what the revised text does), (b) fix the mechanism (input-dependent knowledge, a gate that actually changes the forward pass), retrain and re-run the ablations with repeated seeds, which also needs torch on your machine, or (c) drop the knowledge claim. This choice is yours; I can implement (b) in code but cannot run the training here.
* **Contributor/"Amrita works" framing.** The old text repeatedly pointed to work from your own institution. I kept the cited items under neutral wording ("Work from the authors' own institution includes ...").

## 4. Humanising
Rewrote for a natural academic voice: shorter sentences, active verbs, concrete statements, removed filler ("It is important to note", "In this regard", "In the same way", repeated "serves as") and repeated restatements of the same point across Methods/Discussion/Conclusion. All numbers are unchanged. The abstract is shorter and states the main limitation. I did not add references or facts that were not in your draft or in the project's committed results.

## 5. Not verified
I could not recompute any KG-Hybrid result (torch cannot be installed here), and I did not see your figures or `.bib`. Numbers are copied from your draft.

## 6. Generative-AI declaration (added 2026-12-02)
Because the text was rewritten and restructured with an AI assistant (more than copy-editing), `main.tex` now has a "Use of generative AI" item in the Declarations. Springer Nature requires AI use beyond copy-editing to be documented (it asks for it in the Methods or a suitable alternative). Edit or delete the sentence so it matches what you actually did and what the journal's current policy asks.

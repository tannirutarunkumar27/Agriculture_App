# User-study protocol (DRAFT for the owner and an ethics committee; nothing here has been run)

Purpose: test whether showing (B) a conformal recommendation set and (C) a set plus a verified explanation (Shapley attribution + counterfactual from `cropdss.explain`) leads advisers to better and better-calibrated decisions than (A) a single top-1 recommendation. Supports Paper 5 (and the display half of Paper 3). Everything below is a proposal to be adapted; the institution-specific ethics route and recruitment are unknown to this repository.

## Design
* Within-subject, three display conditions A, B, C, counterbalanced with a Williams square (`userstudy.williams_square(3)`, 6 sequences; `assign_sequences`).
* Participants: extension officers, agronomy students or farmers who make crop choices; the primary analysis should say which group. A pilot of 5-8 people first.
* Trials: 8-10 field scenarios per condition (soil/climate/season readings from held-out Kaggle or Manipur records with known labels), different scenarios per condition, rotated across participants so scenario difficulty is balanced.
* Seeded faults: `seed_faulty_trials(n, fault_rate=0.25)` makes a quarter of the displayed top recommendations deliberately wrong (for B and C the true crop remains in the set at the calibrated rate). Participants are told that the system "is sometimes wrong" without the rate.
* A no-AI baseline block (human alone) on separate scenarios gives `human_alone_accuracy`.

## Measures (pre-specified)
Primary: decision accuracy; reliance gap = P(follow | AI right) - P(follow | AI wrong) (`reliance_metrics`); appropriate-reliance share.
Secondary: over-reliance (follow when wrong), under-reliance (override when right), SUS (`sus_score`), raw NASA-TLX (`tlx_raw`), decision time, confidence ratings, free-text reasons.
Contrasts: B-A and C-B (and C-A as exploratory) via `paired_analysis` / `analyse_outcomes` with Holm correction over the primary outcomes.

## Sample size
Plan on the smallest effect of interest, not a hoped-for effect: for dz = 0.5, 34 pairs give 80 % power (`n_for_power(0.5) = 34`); for dz = 0.4, `n_for_power(0.4)` is larger (about 52). Inflate for dropout. The reliance-gap effect size is unknown; the pilot should estimate its variance before fixing n.

## Analysis plan
Paired t with 95 % CI and Wilcoxon as a robustness check; mixed-effects models (participant and scenario random effects) as the main analysis once the data have the right shape; report effect sizes, not only p-values; share the de-identified data and the analysis script.

## Ethics and data checklist
Institutional ethics-committee approval BEFORE recruiting; written informed consent in the participant's language; voluntary, no payment or coercion tied to work evaluation; no personal data beyond role and years of experience; pseudonymous IDs; storage and retention plan; right to withdraw; debrief explaining that some recommendations were deliberately wrong; no deployment claims to participants. Do not describe the system as validated.

## Toolkit self-checks
`tests/test_userstudy_explain_real.py` verifies SUS/TLX scoring, Williams-square carry-over balance, reliance metrics on constructed cases, paired-analysis recovery of a known effect, and power against the standard table (34 pairs at dz = 0.5).

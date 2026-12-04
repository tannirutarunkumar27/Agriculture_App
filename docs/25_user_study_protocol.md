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

## Sample size (revised after the literature check)
The earlier plan (dz = 0.5, n = 34) is optimistic. Published human-AI studies find that explanations often add little over showing the AI's confidence and can raise acceptance of wrong advice (Bansal et al.; Buçinca et al.; Vasconcelos et al.; Poursabzi-Sangdeh et al.; abstract-level evidence, see `docs/research/reports/Paper novelty and published benchmarks.md`). Plan for **dz = 0.3 (n_for_power(0.3) = 90 pairs) to dz = 0.4 (52 pairs)**, or treat the study as estimation with confidence intervals and pre-register that a null result on explanation versus set-only is informative. Inflate for dropout. The reliance-gap variance is unknown; the pilot estimates it before fixing n.

## Design additions (from the same review)
* Add a **confidence-only arm** (top-1 plus the model's probability) and consider a **cognitive-forcing arm** (the participant commits before seeing the AI), because explanations have not reliably beaten either.
* Use a **human-first-then-AI** sequence so appropriate reliance can be measured (reliance cannot be assessed when human and AI already agree; Schemmer et al. measures).
* Choose scenarios where the AI is not trivially better than the participant (the saturated Kaggle model will dominate humans and the combination tends to underperform the better party); verification must be possible from the displayed evidence.
* Season/crop attributions must use a categorical-aware method before display (docs/24).

## Analysis plan
Paired t with 95 % CI and Wilcoxon as a robustness check; mixed-effects models (participant and scenario random effects) as the main analysis once the data have the right shape; report effect sizes, not only p-values; share the de-identified data and the analysis script.

## Ethics and data checklist
Reference standard used here: ICMR *National Ethical Guidelines for Biomedical and Health Research Involving Human Participants* (2017), supplied by the owner (sections read: Introduction/scope, 4.8 review types and Table 4.3, 5.3-5.11 consent, 9 social and behavioural research). **Applicability caveat:** the guidelines cover biomedical, social and behavioural research *for health*; a crop-advice study is not obviously inside that scope, so which committee and which rules apply is for the institution's ethics committee to decide (4.8.3: the researcher cannot decide the review category). The checklist below follows the guidelines as good practice either way.
* **Review.** Submit the full protocol (Box 4.4: lay summary, justification, recruitment, consent documents in English and local language with back-translation, data plan, publication plan). The *seeded wrong recommendations* are incomplete disclosure/deception: such studies need **full-committee review**, no more than minimal risk, a debrief and result sharing (9.2.9, 5.11, Table 4.2). Tell participants up front that the system can be wrong (authorized deception, Box 9.5); do not state the fault rate.
* **Consent.** Individual written consent even if a community leader or employer agrees (5.10.2, Box 9.4); witnessed by an impartial literate person for illiterate participants, thumb impression if they cannot sign (5.4.3-5.4.4); give a copy of the information sheet and signed form; no unjustifiable assurances or intimidation (5.3.5); consent forms only in the EC-approved version and local language (5.3.1-5.3.2); re-consent if the study changes (5.8); online consent only if approved and the participant is comfortable with it (5.5).
* **Voluntariness and hierarchy.** Extension officers work inside a department; farmers depend on extension services. Recruitment must be voluntary and non-coercive, participation must not affect their work evaluation or services, refusal may be silent or indirect (Box 9.4 item 4; Table 4.3 item 4; 6.9 on hierarchical dependency, not read in full).
* **Language and field practice.** Local-language materials; an interpreter must come from a different village than the participants (Box 9.2 item 3); the field team needs training for unforeseen situations.
* **Privacy.** No personal data beyond role and years of experience; pseudonymous IDs; mask identifiers before sharing raw data; storage and retention plan; share aggregated findings with participants and community leaders in a user-friendly format (9.2.12).
* **Payment.** Reimbursement of travel and lost time only, not so large as to be an inducement (Table 4.3 item 5).
* **Honesty about status.** No deployment claims to participants; do not describe the system as validated; no human data exist yet.

## Toolkit self-checks
`tests/test_userstudy_explain_real.py` verifies SUS/TLX scoring, Williams-square carry-over balance, reliance metrics on constructed cases, paired-analysis recovery of a known effect, and power against the standard table (34 pairs at dz = 0.5).

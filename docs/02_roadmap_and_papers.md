# Roadmap and paper plan

*Derived from `docs/research/reports/Crop recommendation research gaps.md` (Appendix B/C) and the
local audit. The literature in that report is unverified (search summaries only) — see its
Appendix A before citing. Execution detail: `docs/05_sprint_plan.md`.*

## The reframing
You wrote the goal as "recommend which crop a farmer should grow, considering federated learning,
digital twin, uncertainty, explainable AI…". Those are not features to bolt on — each becomes a
**separable, testable claim** once the problem is posed as a *decision under uncertainty*:

> Given a field's context, return a **set** of agronomically feasible crops with a coverage
> guarantee, ranked by risk-adjusted net return, with computed explanations — and evaluate it
> under spatial/temporal shift where models can actually be told apart.

The current KG-Hybrid (99 % on Kaggle) does not demonstrate any of this (`docs/01_audit_research_level.md`).

## Six papers (dependency order)
| # | Paper | Core question | Needs | Venue ideas (fit unverified) |
|---|---|---|---|---|
| 1 | **Benchmark audit + evaluation protocol** | How much does the Kaggle protocol overstate performance? What protocol is credible? | – | CCAI workshop (next cycle) / NeurIPS D&B (stretch); Smart Agri. Technology, Computers & Electronics in Agriculture |
| 2 | **Knowledge under shift** | Do sourced agronomic constraints help where it matters (rare crops, new regions)? | 1 | Comput. & Electronics in Agri.; Knowledge-Based Systems; Expert Systems w/ Applications |
| 3 | **Conformal crop sets + missing data** | Calibrated set-valued recommendations; is MC-dropout a valid safety signal? | 1, 2 | Comput. & Electronics in Agri.; TMLR (critique angle) |
| 4 | **Risk-aware economic ranking** | Does mean–CVaR ranking inside a conformal set reduce net-return regret? | 1, 3 | Agricultural Systems; Eur. J. Agronomy |
| 5 | **Verifiable explanations + farmer study** | Do computed, rule-traced explanations help extension officers/farmers? | 2, 3 | ACM COMPASS/IUI/CHI (human); Expert Systems w/ Applications (technical) |
| 6 | **Federated benchmark, natural clients** | Federated vs local vs central under agro-zone heterogeneity; privacy audit | 1 only (parallel) | NeurIPS D&B / Scientific Data; IEEE IoT-J; Knowledge-Based Systems |

Deliberately *not* in the six: rotation/multi-season MDP (needs Paper 4 + parameter evidence) and a
digital-twin maturity protocol (needs a reference implementation). Use the word "digital twin" only
if a synchronisation loop is built (ADR-006).

## Decisions you must make (blocking)
1. Real-data anchor and label target (yield-/area-derived suitability vs adoption vs agronomist panel).
2. Is KG-Hybrid the headline or a baseline (recommended: baseline).
3. Whether to run human studies (ethics, partners, budget).
4. Whether to keep federated / twin claims (recommended: only with real natural clients / real assimilation).
5. Venue tier and APC budget.

## Honest expectations
Every strong claim about shift, calibration and knowledge benefit is *inferred from adjacent
domains*. The plan is written so that **null or negative results remain publishable** (especially
Papers 1–3), and the first experiments are tests, not confirmations.

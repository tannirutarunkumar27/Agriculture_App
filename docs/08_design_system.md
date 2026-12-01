# Design system (proposal v0)

> **Status: proposal, not validated.** No UI exists yet. Contrast ratios below were
> **computed** (WCAG 2.1 formula); everything about what farmers understand, trust or can operate
> is a **hypothesis that needs user research** with smallholders and extension officers in Manipur
> (see §9). Do not treat the copy patterns or icons as tested.

## 1. Audit (what exists today)
| Area | Finding |
|---|---|
| UI code / components | None. |
| Tokens | None. |
| Visual assets | Only paper figures. The figures typed in from saved results (fig2–fig8; see audit §2.5 correction) were removed in `57d8359` and are recoverable from git history; remaining figures (architecture, confusion matrices) use ad-hoc colours and dark/light variants with no shared tokens. |
| Accessibility | Not assessed — nothing to assess. |
| **Score** | n/a. This is a greenfield definition; start with §2–§5 and the figure rules in §8 (they apply immediately to Paper 1). |

## 2. Principles (for low-literacy, multilingual, low-connectivity use)
1. **Say what to do, then why.** First line = the action ("Good choices: rice, maize"), reasons one tap away.
2. **Never colour alone.** Every state has icon + word + colour; works in grayscale and for colour-blind users.
3. **Uncertainty in words and shapes, not decimals.** Show a *set* ("likely suitable") and when to get a soil test; probabilities only in an "expert details" view.
4. **Numbers always in physical units with the unit visible** (mm, °C, pH) and entered with big steppers/sliders, never free text where avoidable.
5. **Offline-first.** The last result and the zone table stay usable without a connection; sync state is always visible.
6. **Honest about missing data.** Missing input is a first-class state with a path to fix it, not a hidden imputation.
7. **Local language and voice are not afterthoughts.** All strings in catalogues; layouts survive +40 % text growth; every screen has a read-aloud option (to be validated).
8. **Extension officer mode** shows the same content plus rule traces and model/knowledge versions; the farmer view is a subset, not a different truth.

## 3. Tokens

### Colour (Okabe–Ito–based, colour-blind-safe) — contrast **computed**
| Token | Hex | Use | Measured contrast |
|---|---|---|---|
| `--bg` | `#FFFFFF` | page | — |
| `--surface` | `#F6F5F0` | cards | — |
| `--text` | `#1B1B18` | body | **17.3 : 1** on bg |
| `--text-muted` | `#55554E` | secondary | **7.5 : 1** on bg, 6.9 on surface |
| `--primary` | `#1B6B3A` | primary action / brand | **6.5 : 1** on white; white-on-primary 6.5 |
| `--suitable` | `#005A8C` (text) / `#0072B2` (fill, border) | "likely suitable" | 7.4 : 1 text on white; 5.2 for 0072B2 |
| `--caution-fill` | `#E69F00` | "possible / check first" fill **only with `--text` on top** | dark text on it **7.7 : 1**; **orange as text on white is 2.3 : 1 → forbidden** |
| `--caution-bg` | `#FFF3D6` | caution banner | text 15.7 : 1 |
| `--excluded` | `#A64800` (text) / `#D55E00` (non-text) | "not suitable here" | `#A64800` on white **5.9 : 1**; `#D55E00` as text is **3.9 : 1 → fails AA, never use for text** |
| `--info-bg` | `#E6F1F8` | info banner | text 15.0 : 1 |
| `--border` | `#8A8A82` | input borders | **3.5 : 1** (meets 3:1 non-text) |
| `--focus` | `#0072B2` 3 px ring + 2 px offset | keyboard/switch focus | 5.2 : 1 |

Rules: status = colour **+ icon (✓ / ! / ✕) + label**; dark-mode tokens are a separate pass (not computed here).

### Typography
Base 18 px (not 16) for field use in sunlight; scale 14 / 18 / 22 / 28 / 36; line-height 1.5; weights 400/600 only. Use a system font stack with fallbacks that cover Bengali–Assamese (Meitei Mayek script support must be **verified per device** — unconfirmed). Never set text in images.

### Spacing, shape, targets
4-pt scale (4, 8, 12, 16, 24, 32, 48). Radius 12. **Minimum touch target 48 × 48 px** (WCAG 2.1 AAA is 44; larger for gloved/wet hands — hypothesis). 8 px minimum gap between targets.

### Motion
≤ 200 ms, none required for meaning; honour `prefers-reduced-motion`.

## 4. Components

| Component | Purpose | Key props | States |
|---|---|---|---|
| **CropSetCard** | One crop in the recommended set | `crop`, `status ∈ {suitable, check_first, excluded}`, `reason_short`, `rank`, `net_return_range?` | default · expanded (shows RuleTrace) · selected · loading |
| **RuleTrace** | Pass/fail/margin per agronomic rule, computed | `rules[{id, label, status, value, threshold, margin}]`, `source` | collapsed · expanded · "source unavailable" |
| **UncertaintyBanner** | Coverage and set-size message; abstain | `coverage_target`, `set_size`, `abstained`, `reason` | confident (small set) · broad (large set) · abstain (see §6) |
| **MissingDataPrompt** | Missing/implausible input with a fix path | `missing[]`, `out_of_range[]`, `cta` | inline · blocking (can't recommend) |
| **SoilTestCTA** | Prompt to get a soil test when it would sharpen the answer | `would_help_features[]`, `where` | default · dismissed · done |
| **ExplanationPanel** | Computed explanation | `method`, `top_features[]`, `model_hash`, `expert_mode` | farmer view (plain words) · expert view (numbers, hash) |
| **OfflineBanner** | Connectivity/sync | `status ∈ {online, offline, syncing, stale}`, `last_sync` | persistent, non-blocking |
| **NumberStepper** | Unit-aware numeric input | `value`, `unit`, `min`, `max`, `step`, `hint_range` | default · focus · error · missing |

### Documentation sample — CropSetCard
**Use when** presenting each crop of the conformal set. **Do not** show a bare probability.
**A11y:** role `listitem` in a `list` labelled "Recommended crops"; the card is a `button` (expands RuleTrace) with `aria-expanded`; status is announced as text ("Likely suitable"), never by colour only; target ≥ 48 px; Enter/Space toggles; focus ring per tokens.
**Do:** "Rice — Likely suitable. Rain and pH are in range." **Don't:** "Rice 87.3 %".

## 5. States and accessibility checklist (WCAG 2.1 AA)
1.4.3 text contrast ≥ 4.5 (tokens above meet it) · 1.4.11 non-text ≥ 3 · 1.4.1 no colour-only meaning · 2.5.5 target size · 2.1.1 keyboard · 2.4.7 visible focus · 3.3.1/3.3.3 error identification + suggestion (maps to `InputError` messages) · 1.4.4 resize 200 % · 3.1.1/3.1.2 language of page/parts. Screen-reader and TalkBack testing is required before any pilot (not done).

## 6. Copy and microcopy patterns for uncertainty (hypotheses to test)
| Situation | Pattern (EN) | Notes |
|---|---|---|
| Small set, all feasible | "These crops suit your field: **Rice, Maize**." | Verb first. |
| Larger set | "Several crops could work. Getting a soil test would help narrow this down." + SoilTestCTA | Set size is the uncertainty. |
| Abstain | "We can't give a reliable answer for this field yet. Please check with your local agriculture officer or get a soil test." | Never output a single confident crop when abstaining. |
| Out-of-range input | "Your rainfall (900 mm) is outside what our data covers. Treat this advice with care." | Maps to `OUTSIDE TRAINING RANGE`. |
| Missing input | "Add potassium (K) to improve this advice." | Never "sensor fault" unless known. |
| Excluded crop | "Cotton: not suitable here — soil pH 4.8 is below its minimum of 5.5." | Rule trace in plain words; numbers from the rule, not typed. |
| Probability in expert view | "Coverage target 90 %: the right crop is in this set at least 90 % of the time on similar fields." | Only after validating wording; do **not** say "90 % sure of rice". |

Avoid: "confidence 0.87", "AI recommends", "guaranteed", "best crop". Guideline wording must be reviewed by an agronomist and tested for comprehension in each language.

## 7. Patterns
Form: one question per screen on mobile, progress indicator, defaults from zone, "I don't know" always available (→ MissingDataPrompt). Results: set first, ranking second, details third. Feedback: after the season, one-tap "what did you plant? how did it go?" (consent text per `docs/04_system_design.md`).

## 8. Figure style guide (papers) — applies now
1. **Computed-from-metrics only.** Figures and tables are generated from `results/<run>/metrics.json`; no numeric literal in plotting code (enforced by lint, `docs/07_testing_strategy.md`). Caption states run id / git sha.
2. Same palette as §3 (Okabe–Ito order: `#0072B2`, `#D55E00`, `#009E73`, `#E69F00`, `#56B4E9`, `#CC79A7`, `#F0E442`, black), **plus** distinct markers/line styles so figures survive grayscale.
3. Error bars/CIs from repeated seeds on every comparison; never plot a single run as a result.
4. Axis starts at the true value range; for near-saturated accuracy use a zoomed inset **and** report counts (e.g. "1 of 330 samples").
5. Text ≥ 8 pt at final column width; vector (PDF/SVG) output; one light theme only for papers.
6. No decorative architecture figures that imply results; diagrams must match code (names, dims).

## 9. What needs farmer / extension-officer research before building
* Do farmers understand "likely suitable" vs "check first"; which words, in which languages (Meitei, Hindi, English, others)?
* Can they provide N, P, K, pH at all? (Soil-test availability, Soil Health Card use.)
* Voice vs text; literacy and device reality (feature phones, shared phones, data cost).
* Trust: does the rule trace help or confuse? Does an extension officer in the loop change adoption (reported effects in the literature are modest and unverified here).
* Icon sets and colour meanings that are culturally appropriate.
Plan: 8–12 contextual interviews + a moderated comprehension test of §6 copy before implementing components (needs ethics approval; see Paper 5 risks).

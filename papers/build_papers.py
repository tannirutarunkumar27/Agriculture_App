"""Build three paper drafts (Word) and their figures from the saved evaluation files. Run: python3 papers/build_papers.py
Every number in the text and figures is read from knowledge/evaluation_*.json; references come from refs_all.py (verified entries only)."""
import json, re
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt
from refs_all import REFS
import extra_figs as X

ROOT = Path(__file__).resolve().parent
K = ROOT.parent / "knowledge"
J = lambda n: json.load(open(K / n))
alt, rob, ext, met, wst = J("evaluation_alternatives.json"), J("evaluation_robustness.json"), J("evaluation_extended.json"), J("evaluation_method.json"), J("evaluation_within_state.json")
R, S = rob["random_district_folds"], rob["spatially_blocked_folds"]
OOT, ICR = met["2_out_of_time_fit_2001_2008_test_2009_2014"], met["3_replication_ICRISAT"]
AOOT, ALOS, AICR = alt["C_out_of_time_fit_2001_2008_test_2009_2014"], alt["B_leave_one_state_out"], alt["E_replication_on_ICRISAT_district_database"]
YLD = met["4_yield_spearman_among_growing_districts"]["mean"]
KSW = ext["same_state_heldout_districts__matrices_scored_with_state_season"]["auc"]
KSW_N = ext["same_state_heldout_districts__matrices_scored_with_national_season"]["auc"]
f3 = lambda d: f"{d['mean']:.3f}"
ci = lambda d: f"{d['mean']:.3f} ({d['ci95'][0]:.3f} to {d['ci95'][1]:.3f})"
pd_ = lambda d: f"{d['mean']:+.3f} ({d['ci95'][0]:+.3f} to {d['ci95'][1]:+.3f})"
FIG = ROOT / "figures"
FIG.mkdir(exist_ok=True)
plt.rcParams.update({"font.size": 8.5, "font.family": "serif", "axes.spines.top": False, "axes.spines.right": False})
COL = {"FAO": "#9a9a9a", "pooled": "#6baed6", "state": "#08519c", "practice": "#e6550d", "logit": "#31a354", "forest": "#006d2c", "shuffled": "#cccccc"}


def bars(ax, groups, series, title, ylab="AUC"):
    w = 0.8 / len(series)
    for i, (name, col, vals) in enumerate(series):
        xs = [g + i * w - 0.4 + w / 2 for g in range(len(groups))]
        ax.bar(xs, [v["mean"] for v in vals], w * 0.92, color=col, label=name,
               yerr=[[v["mean"] - v["ci95"][0] for v in vals], [v["ci95"][1] - v["mean"] for v in vals]], error_kw={"lw": 0.7, "capsize": 1.5})
    ax.set_xticks(range(len(groups))); ax.set_xticklabels(groups); ax.set_ylabel(ylab); ax.set_title(title, fontsize=9)
    ax.axhline(0.5, color="k", lw=0.5, ls=":")


# ---------------- figures
def fig_a1():
    fig, ax = plt.subplots(1, 2, figsize=(7.2, 2.9), sharey=True)
    ms = [("FAO-style thresholds", COL["FAO"], "FAO"), ("Pooled observed", COL["pooled"], "pooled_observed"), ("State envelope", COL["state"], "state_matrix"),
          ("Crop's share of state land", COL["practice"], "practice_only"), ("Forest, climate only", COL["forest"], "forest_climate")]
    for a, (d, t) in zip(ax, [(R, "Random held-out districts"), (S, "Spatially blocked held-out districts")]):
        bars(a, [""], [(n, c, [d["across_crops_auc"][k]]) for n, c, k in ms], t)
        a.set_ylim(0.4, 1.0)
    ax[0].legend(fontsize=6.5, loc="upper left", ncol=1, frameon=False)
    fig.tight_layout(); fig.savefig(FIG / "A1_across_crops.png", dpi=200); plt.close(fig)


def fig_a2():
    fig, ax = plt.subplots(figsize=(5.2, 2.7))
    ms = [("FAO-style", COL["FAO"], "FAO"), ("Pooled observed", COL["pooled"], "pooled_observed"), ("State envelope", COL["state"], "state_matrix"), ("Logistic", COL["logit"], "logistic_climate"), ("Forest", COL["forest"], "forest_climate")]
    bars(ax, ["Random folds", "Spatial blocks"], [(n, c, [R["within_state_one_crop"]["auc"][k], S["within_state_one_crop"]["auc"][k]]) for n, c, k in ms], "One crop in one state: which districts grow it? (232 cells)")
    ax.set_ylim(0.4, 0.8); ax.legend(fontsize=6.5, ncol=3, frameon=False, loc="upper left")
    fig.tight_layout(); fig.savefig(FIG / "A2_within_state.png", dpi=200); plt.close(fig)


def fig_b1():
    fig, ax = plt.subplots(figsize=(6.4, 3.0))
    prot = [("Random folds", R["across_crops_auc"], "FAO", "pooled_observed", "state_matrix"), ("Spatial blocks", S["across_crops_auc"], "FAO", "pooled_observed", "state_matrix"),
            ("Out of time", AOOT["auc"], "FAO", "pooled_observed", "state_matrix"), ("ICRISAT", AICR["auc"], "FAO", "pooled_observed", "state_matrix")]
    series = [("FAO-style thresholds", COL["FAO"], [p[1][p[2]] for p in prot]), ("Pooled observed envelope", COL["pooled"], [p[1][p[3]] for p in prot]), ("State envelope", COL["state"], [p[1][p[4]] for p in prot])]
    bars(ax, [p[0] for p in prot], series, "Across crops in a district: grown vs not grown")
    ax.set_ylim(0.4, 0.8); ax.axhline(0.56, color="#d94801", lw=0.8, ls="--"); ax.text(3.45, 0.567, "Ecocrop, Danish crops (Møller et al.) 0.56", fontsize=6.3, ha="right", color="#d94801")
    ax.legend(fontsize=6.5, loc="upper left", frameon=False, ncol=3)
    fig.tight_layout(); fig.savefig(FIG / "B1_fao_vs_observed.png", dpi=200); plt.close(fig)


def fig_c1():
    fig, ax = plt.subplots(1, 2, figsize=(7.0, 2.8))
    ks = ["state_K=0", "state_K=2", "state_K=5", "state_K=10", "state_K=20", "state_K=50", "state_K=inf"]
    lab = ["0", "2", "5", "10", "20", "50", "inf"]
    for d, col, nm in [(KSW, COL["state"], "state's own season"), (KSW_N, "#6a51a3", "one national season")]:
        ax[0].errorbar(range(len(ks)), [d[k]["mean"] for k in ks], yerr=[[d[k]["mean"] - d[k]["ci95"][0] for k in ks], [d[k]["ci95"][1] - d[k]["mean"] for k in ks]], marker="o", ms=3, lw=1, color=col, label=nm, capsize=1.5)
    ax[0].set_xticks(range(len(ks))); ax[0].set_xticklabels(lab); ax[0].set_xlabel("shrinkage constant K (K = inf is the pooled envelope)"); ax[0].set_ylabel("AUC"); ax[0].legend(fontsize=6.5, frameon=False); ax[0].set_title("Choice of K", fontsize=9)
    fr = ["0.05", "0.1", "0.25", "0.5", "1.0"]
    A = alt["A_data_efficiency_training_fraction"]
    for nm, k, col in [("FAO-style", "FAO", COL["FAO"]), ("Pooled observed", "pooled_observed", COL["pooled"]), ("State envelope", "state_matrix", COL["state"]), ("Shuffled-state placebo", "shuffled_state", COL["shuffled"]), ("Logistic + state", "logistic_state_aware", COL["logit"])]:
        ax[1].plot([float(f) for f in fr], [A[f]["auc"][k]["mean"] for f in fr], marker="o", ms=3, lw=1, color=col, label=nm)
    ax[1].set_xscale("log"); ax[1].set_xlabel("fraction of training districts used"); ax[1].set_title("Data efficiency", fontsize=9); ax[1].legend(fontsize=6.3, frameon=False)
    fig.tight_layout(); fig.savefig(FIG / "C1_K_and_data.png", dpi=200); plt.close(fig)


def fig_c2():
    fig, ax = plt.subplots(figsize=(5.8, 2.7))
    rows = [("State minus pooled: random folds", R["across_crops_paired"]["state_matrix minus pooled_observed"]),
            ("State minus pooled: spatial blocks", S["across_crops_paired"]["state_matrix minus pooled_observed"]),
            ("State minus pooled: out of time", AOOT["paired"]["state_matrix minus pooled_observed"]),
            ("State minus pooled: ICRISAT", AICR["paired"]["state_matrix minus pooled_observed"]),
            ("State minus shuffled-state placebo (random)", R["across_crops_paired"]["state_matrix minus shuffled_state"]),
            ("Neighbour-state prior minus pooled (unseen state)", ALOS["paired"]["regional_prior_neighbour_states minus pooled_observed_other_states"])]
    for i, (n, d) in enumerate(rows):
        ax.errorbar(d["mean"], len(rows) - i, xerr=[[d["mean"] - d["ci95"][0]], [d["ci95"][1] - d["mean"]]], fmt="o", color="#08519c" if d["mean"] > 0 else "#cb181d", capsize=2, ms=4)
    ax.set_yticks(range(1, len(rows) + 1)); ax.set_yticklabels([r[0] for r in rows][::-1], fontsize=7); ax.axvline(0, color="k", lw=0.6)
    ax.set_xlabel("paired difference in AUC (95% interval)"); fig.tight_layout(); fig.savefig(FIG / "C2_paired.png", dpi=200); plt.close(fig)


fig_a1(); fig_a2(); fig_b1(); fig_c1(); fig_c2()
X.fig_design(); X.fig_ladder(R); X.fig_maps(); X.fig_trapezoid(); X.fig_shrink(); X.fig_flow(); X.fig_yield({"mean": YLD})
USED_RICE = X.fig_envelopes("rice", "rainfall", "mm")
USED_COT = X.fig_envelopes("cotton", "temperature", "\u00b0C", path=X.FIG / "X5b_cotton_temp.png", states=("Gujarat", "Maharashtra", "Punjab", "Tamil Nadu", "Karnataka", "Rajasthan", "Telangana"))
NEPS = sum(len(v) for v in X.SM.values())
def band(crop, var, used):
    lo = [X.SM[k][crop][var][1] for k in used]; hi = [X.SM[k][crop][var][2] for k in used]; nat = X.ENG["envelopes"][crop][var]
    return nat[1], nat[2], min(lo), max(lo), min(hi), max(hi)


# ---------------- document helpers
class Paper:
    def __init__(self, title, abstract, keywords):
        self.doc, self.cites, self.title, self.abstract, self.keywords = Document(), [], title, abstract, keywords
        sec = self.doc.sections[0]
        sec.left_margin = sec.right_margin = Cm(2.2); sec.top_margin = sec.bottom_margin = Cm(2.0)
        st = self.doc.styles["Normal"]; st.font.name = "Times New Roman"; st.font.size = Pt(10.5)
        st.element.rPr.rFonts.set(qn("w:eastAsia"), "Times New Roman")
        self.tn = self.fn = 0
        self.order = []

    def cite(self, text):
        def one(m):
            nums = []
            for k in [x.strip().lstrip("@") for x in re.split(r"[,;]", m.group(1))]:
                if k not in REFS:
                    raise KeyError(k)
                if k not in self.cites:
                    self.cites.append(k)
                nums.append(self.cites.index(k) + 1)
            return "[" + ", ".join(map(str, sorted(set(nums)))) + "]"
        return re.sub(r"\[(@[^\]]+)\]", one, text)

    def para(self, text, bold=False, italic=False, size=None, align=WD_ALIGN_PARAGRAPH.JUSTIFY, after=5, left=0.0, first=None):
        text = re.sub(r"\{fig:(\w+)\}", lambda m: str(self.order.index(m.group(1)) + 1), text)
        p = self.doc.add_paragraph(); p.alignment = align
        p.paragraph_format.space_after, p.paragraph_format.space_before, p.paragraph_format.line_spacing = Pt(after), Pt(0), 1.08
        if left:
            p.paragraph_format.left_indent = Cm(left)
        for i, chunk in enumerate(re.split(r"\*\*|\*(?=\S)", self.cite(text))):
            if chunk:
                r = p.add_run(chunk); r.bold = bold or (i % 2 == 1 and "**" in text); r.italic = italic
                r.font.name = "Times New Roman"
                if size:
                    r.font.size = Pt(size)
        return p

    def h(self, text):
        p = self.para(text, bold=True, size=11.5, align=WD_ALIGN_PARAGRAPH.LEFT, after=3)
        p.paragraph_format.space_before = Pt(8); p.paragraph_format.keep_with_next = True

    def bullets(self, items):
        for it in items:
            p = self.para("•  " + it, left=0.6, after=2); p.paragraph_format.first_line_indent = Cm(-0.4)

    def table(self, caption, header, rows, widths=None, note=None):
        self.tn += 1
        c = self.para(f"Table {self.tn}. {caption}", italic=True, size=9, align=WD_ALIGN_PARAGRAPH.LEFT, after=2); c.paragraph_format.keep_with_next = True
        t = self.doc.add_table(rows=1, cols=len(header)); t.style = "Table Grid"
        for i, x in enumerate(header):
            cell = t.rows[0].cells[i]; cell.text = ""; r = cell.paragraphs[0].add_run(x); r.bold = True; r.font.size = Pt(8.5)
        for row in rows:
            cells = t.add_row().cells
            for i, x in enumerate(row):
                cells[i].text = ""; r = cells[i].paragraphs[0].add_run(str(x)); r.font.size = Pt(8.5)
        for row in t.rows:
            for i, cell in enumerate(row.cells):
                if widths:
                    cell.width = Cm(widths[i])
                for p in cell.paragraphs:
                    p.paragraph_format.space_after = Pt(1)
        if note:
            self.para(note, italic=True, size=8.5, align=WD_ALIGN_PARAGRAPH.LEFT, after=6)
        else:
            self.para("", after=3)

    def figure(self, path, caption, width=15.5):
        self.fn += 1
        assert Path(path).stem == self.order[self.fn - 1], (Path(path).stem, self.order)
        p = self.doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER; p.add_run().add_picture(str(path), width=Cm(width))
        self.para(f"Figure {self.fn}. {caption}", italic=True, size=9, align=WD_ALIGN_PARAGRAPH.CENTER, after=6)

    def save(self, name, authors_line, note):
        head = Document()  # build front matter into this document before the body: insert at start by reordering
        d = self.doc
        body = list(d.element.body)
        front = []
        def mk(text, bold=False, size=10.5, italic=False, align=WD_ALIGN_PARAGRAPH.CENTER, after=4):
            p = d.add_paragraph(); p.alignment = align; p.paragraph_format.space_after = Pt(after)
            r = p.add_run(text); r.bold, r.italic = bold, italic; r.font.size = Pt(size); r.font.name = "Times New Roman"
            front.append(p._element); return p
        mk(self.title, bold=True, size=16, after=6)
        mk(authors_line, size=10.5, after=1)
        mk(note, italic=True, size=9, after=8)
        a = mk("", align=WD_ALIGN_PARAGRAPH.JUSTIFY, after=4); r = a.add_run("Abstract. "); r.bold = True; r.font.size = Pt(10)
        r2 = a.add_run(self.cite(self.abstract)); r2.font.size = Pt(10); r2.font.name = "Times New Roman"
        k = mk("", align=WD_ALIGN_PARAGRAPH.LEFT, after=8); r = k.add_run("Keywords: "); r.bold = True; r.font.size = Pt(9.5); r3 = k.add_run(self.keywords); r3.font.size = Pt(9.5)
        # move front matter to the beginning
        first = d.element.body[0]
        for el in front:
            d.element.body.remove(el)
        for el in reversed(front):
            d.element.body.insert(0, el)
        # references
        self.h("References")
        for i, key in enumerate(self.cites, 1):
            p = d.add_paragraph(); p.paragraph_format.left_indent = Cm(0.9); p.paragraph_format.first_line_indent = Cm(-0.9); p.paragraph_format.space_after = Pt(2)
            r = p.add_run(f"[{i}]  "); r.bold = True; r.font.size = Pt(9)
            for j, chunk in enumerate(re.split(r"\*", REFS[key])):
                rr = p.add_run(chunk); rr.italic = (j % 2 == 1); rr.font.size = Pt(9); rr.font.name = "Times New Roman"
        d.core_properties.author = "G. Sai Sagar; M. Guna Varshith; T. V. Tarun Kumar"; d.core_properties.title = self.title
        out = ROOT / name
        d.save(out)
        print("saved", out.name, "| references:", len(self.cites), "| tables:", self.tn, "| figures:", self.fn)


AUTH = "G. Sai Sagar, M. Guna Varshith, T. V. Tarun Kumar"
NOTE = "Draft for the authors' review. Not peer reviewed. Affiliation and supervisor details to be added by the authors."
DATA_SENT = ("District-level crop area for 2001 to 2014 comes from the Area-Production-Yield (APY) series of the Directorate of Economics and Statistics, as distributed in a public mirror covering 1997 to 2015 (the licence of this mirror is unresolved; see Data and code availability). "
             "We matched 602 of the app's 735 districts (82%; the rest could not be matched by name and were dropped). Climate is the NASA POWER monthly normal for 2001 to 2025 at each district point [@nasapower]. ")


# =============================================================== PAPER A
def paper_a():
    ra, sa = R["across_crops_auc"], S["across_crops_auc"]
    pa = met["1_held_out_districts"]["paired"]["PWSE (practice + state envelope) minus practice_only"]
    P = Paper(
        "Crop Presence Is Mostly Local Practice: A Prevalence- and Placebo-Controlled Test of Crop Suitability Priors in India",
        f"Crop recommenders and suitability models are often judged by how well they predict which crops are grown. We show that, across 602 Indian districts, this question is mostly answered by local prevalence. "
        f"A lookup of each crop's share of its state's cropped land separates crops that are grown in a district from those that are not with an AUC of {f3(ra['practice_only'])}. "
        f"Expert thresholds of the FAO Ecocrop type score {f3(ra['FAO'])}, and temperature and rainfall envelopes learned from observed area score {f3(ra['state_matrix'])}. "
        f"Adding a climate envelope to the prevalence lookup gains only {pd_(pa)} AUC. Spatially blocked validation, an out-of-time split and a replication on a second dataset give the same picture. "
        f"When only climate can answer the question (for one crop in one state, which districts grow it), every method is weak: AUC {f3(R['within_state_one_crop']['auc']['FAO'])} for expert thresholds, "
        f"{f3(R['within_state_one_crop']['auc']['state_matrix'])} for a state envelope, {f3(R['within_state_one_crop']['auc']['forest_climate'])} for a climate-only random forest. "
        f"We recommend that studies scoring suitability priors by presence report a prevalence baseline, a placebo and a within-state test. Our labels measure practice, not agronomic suitability.",
        "crop suitability; evaluation; prevalence baseline; placebo control; spatial cross-validation; India")
    P.order = ["X3_prevalence_maps","X1_study_design","X4_trapezoid","X2_ladder","A1_across_crops","A2_within_state"]
    P.h("1. Introduction")
    P.para("Choosing a crop is the first decision of a season. Crop recommendation systems try to help, and most are judged on one public table with random splits and accuracies of 96% to 99.5%. "
           "A preprint that applied a time-ordered split to such a table reports that random-forest accuracy falls from 99.96% under ten-fold cross-validation to 78.55% [@sam25]. "
           "Another line of work adds expert knowledge as a prior, in the spirit of theory-guided data science [@karpatne17]. A common choice is a table of temperature and rainfall ranges for each crop, such as the FAO Ecocrop thresholds.")
    P.para("How should such a prior be tested? A natural answer is to ask how well it predicts the crops that farmers actually grow in a place. This paper shows that this test is easy to pass for the wrong reason. "
           "In any region a few crops cover most of the land, so a model that knows only which crops are common in the state already ranks crops very well within a district. A test of climate knowledge has to separate those two things.")
    P.para("We make four contributions. (1) We measure how far a one-line prevalence baseline goes: the share of a state's cropped land under each crop. (2) We add a test that prevalence cannot answer: for one crop in one state, which districts grow it. "
           "(3) We compare expert thresholds, envelopes learned from observed area, a shuffled-state placebo, and logistic-regression and random-forest classifiers under random folds, spatially blocked folds, an out-of-time split and a replication on a second dataset. "
           "(4) We state plainly what these labels can and cannot show. We do not claim a new model, and we do not claim that any score measures agronomic suitability.")
    P.h("2. Related work")
    P.para("The closest work we found audits crop recommendation and yield estimation under leakage and shows that a historical-mean lookup almost matches a random forest for yield, and beats it under a temporal split [@yadav26]. "
           "Our baseline follows the same logic for presence prediction, but we also score climate priors and use a placebo. We report this from the abstract; we have not read the full text.")
    P.para("In species distribution modelling, AUC is known to depend on the extent of the study area, because extent changes how many easy absences are included [@lobo08], and it favours models of the realized distribution over models of the potential one [@jv12]. "
           "Precision-recall variants behave differently under rarity and extent [@sofaer19]. Not every source agrees that AUC depends on prevalence: one study calls it independent of prevalence while still noting a pattern in its data [@allouche06], and the TSS discussion concerns a different metric [@leroy18]. "
           "We therefore do not claim that AUC is mathematically prevalence-dependent. Our claim is narrower: the ranking of crops within a district is explained by a category-level prior.")
    P.para("Null and placebo predictors have precedent in this field. Models built on painting-derived pseudo-predictors were often rated as good as models using real climate [@fourcade18]; null models matched climate envelopes for most of 100 European bird species [@beale08]; and spatial interpolation or random predictors beat habitat models in other comparisons [@bahn07]. "
           "Random cross-validation is known to overstate skill when data are spatially structured [@roberts17], sometimes dramatically [@ploton20], and random splits were reported to overstate AUC by up to 0.16 against spatially blocked ones [@koldas25]. Tools exist to build such blocks [@valavi19]. "
           "We apply this logic to crop suitability priors. In a logged search of 27 queries plus targeted lookups (26 December 2026) we found no crop-suitability study that scores climate or FAO-threshold priors against a within-state prevalence lookup in a presence-AUC framework. "
           "The nearest work is the one above. Our search covered OpenAlex and Crossref, not Scopus or Google Scholar.")
    P.h("3. Data")
    P.para(DATA_SENT + "A crop counts as grown in a district when it covers at least 0.5% of the district's cropped area. We use 33 crops that can be matched to the app's crop list; those with at least eight growing districts in the training set get classifiers. "
           "For replication we use 17 crops and 259 districts from the ICRISAT District Level Database [@dld21]. The FAO-style thresholds are the national four-parameter ranges (minimum, optimum low, optimum high, maximum) shipped with the Crop Advisor app, "
           "which were taken from FAO Ecocrop and ICAR sources [@ecocrop]. We did not re-derive these numbers from the Ecocrop database, and we could not open the FAO pages to check them.")
    P.figure(X.FIG / "X3_prevalence_maps.png", "Share (%) of each state's cropped land under rice, wheat and cotton (APY records 2001 to 2014), drawn at district centroids; 717 of the 735 districts fall in states matched to the practice table and are coloured. Crop area is organised by state, and a prevalence baseline exploits exactly this pattern.", width=15.8)
    P.h("4. Methods")
    P.para("Figure {fig:X1_study_design} summarises the design: one label, several priors and baselines, two tests and four validation protocols.")
    P.figure(X.FIG / "X1_study_design.png", "Study design. Priors and baselines are scored for each district and crop; two tests ask different questions; every result is validated with four protocols and paired bootstrap intervals.", width=15.8)
    P.para("**Priors compared.** (i) FAO-style thresholds. (ii) A pooled observed envelope: for each crop, the area-weighted 5th, 25th, 75th and 95th percentiles of season temperature range and annual rainfall over the training districts that grow it. "
           "(iii) A state envelope: the same percentiles within one state, blended with the pooled envelope by the weight n/(n+K), where n is the number of districts in the state that grow the crop and K is 20; states with fewer than five such districts keep the pooled envelope. "
           "(iv) A shuffled-state placebo: the envelope of a randomly chosen other state. Each envelope is turned into a score by the trapezoid rule, taking the worst of the two ends of the season temperature range and the rainfall score.")
    P.para("Each envelope is turned into a score as in Figure {fig:X4_trapezoid}: 1 inside the optimum range, falling linearly to 0 at the minimum and maximum.")
    P.figure(X.FIG / "X4_trapezoid.png", "A four-parameter envelope (minimum, optimum low, optimum high, maximum) as a suitability score between 0 and 1.", width=9.5)
    P.para("**Baselines.** The prevalence baseline scores each crop by its share of the state's cropped land in the training districts. Per-crop logistic regression (quadratic in temperature range and rainfall, with or without a state indicator) and per-crop random forest (120 trees, minimum leaf 3) use the same climate numbers.")
    P.para("**Metrics.** For each held-out district we compute the AUC of the scores across crops, with grown crops as positives. We average over districts and report 95% bootstrap intervals over districts; differences between methods are paired on the same districts. "
           "For the test that prevalence cannot answer we compute, for each state and crop with at least three growing and three non-growing held-out districts (232 cells), the AUC across districts and average over cells. "
           "A district-level yield check uses the Spearman correlation between score and yield among growing districts, for crops with at least 30 such districts.")
    P.para("**Protocols.** (a) Random folds: five folds within each state. (b) Spatial blocks: inside each state, districts are clustered by latitude and longitude (k-means, up to five clusters, fewer in small states), and each cluster is one test fold, so a held-out district has no close neighbours of its own state in training. States with too few districts to cluster fall back to random folds. Neighbours across a state border can still be in training. "
           "(c) Out of time: fit on 2001 to 2008, label with 2009 to 2014. (d) Replication on the ICRISAT data. All envelopes, shares and classifiers are fitted without the test districts.")
    P.h("5. Results")
    P.figure(X.FIG / "X2_ladder.png", "Mean per-district AUC across crops for every method, ordered from low to high (random held-out districts, 95% intervals, chance = 0.5). Methods based on local prevalence or a state indicator occupy the top of the ranking.", width=14)
    P.para(f"**Across crops, prevalence dominates.** Table 1 and Figures {{fig:X2_ladder}} and {{fig:A1_across_crops}} show the main comparison. The prevalence lookup scores {ci(ra['practice_only'])} with random folds and {ci(sa['practice_only'])} with spatial blocks. "
           f"FAO-style thresholds score {f3(ra['FAO'])} and {f3(sa['FAO'])}. The learned state envelope scores {f3(ra['state_matrix'])} and {f3(sa['state_matrix'])}, which is {pd_(R['across_crops_paired']['state_matrix minus FAO'])} above FAO, "
           f"but {pd_(R['across_crops_paired']['practice_only minus state_matrix'])} below the lookup (random folds). A random forest on climate alone scores {f3(ra['forest_climate'])}, and with a state indicator {f3(ra['forest_state'])}.")
    P.table("Mean per-district AUC across crops (grown vs not grown). Intervals for the main columns are in Figure {fig:A1_across_crops} and in the data files.",
            ["Method", "Random folds", "Spatial blocks", "Out of time", "ICRISAT"],
            [["FAO-style thresholds", f3(ra["FAO"]), f3(sa["FAO"]), f3(OOT["auc"]["FAO"]), f3(ICR["auc"]["FAO"])],
             ["Pooled observed envelope", f3(ra["pooled_observed"]), f3(sa["pooled_observed"]), f3(OOT["auc"]["pooled_observed"]), f3(ICR["auc"]["pooled_observed"])],
             ["State envelope", f3(ra["state_matrix"]), f3(sa["state_matrix"]), f3(OOT["auc"]["state_matrix (fit only)"]), f3(ICR["auc"]["state_matrix (fit only)"])],
             ["Shuffled-state placebo", f3(ra["shuffled_state"]), f3(sa["shuffled_state"]), f3(AOOT["auc"]["shuffled_state"]), f3(AICR["auc"]["shuffled_state"])],
             ["Crop's share of state land (prevalence)", f3(ra["practice_only"]), f3(sa["practice_only"]), f3(OOT["auc"]["practice_only"]), f3(ICR["auc"]["practice_only"])],
             ["Prevalence + state envelope", f3(met["1_held_out_districts"]["auc"]["PWSE (practice + state envelope)"]), "not run", f3(OOT["auc"]["PWSE (practice + state envelope)"]), f3(ICR["auc"]["PWSE (practice + state envelope)"])],
             ["Logistic regression, climate only", f3(ra["logistic_climate"]), f3(sa["logistic_climate"]), f3(AOOT["auc"]["logistic_pooled"]), f3(AICR["auc"]["logistic_pooled"])],
             ["Random forest, climate only", f3(ra["forest_climate"]), f3(sa["forest_climate"]), "not run", "not run"],
             ["Random forest + state", f3(ra["forest_state"]), f3(sa["forest_state"]), "not run", "not run"]],
            widths=[6.3, 2.4, 2.4, 2.4, 2.4])
    P.figure(FIG / "A1_across_crops.png", "Across-crop AUC with 95% intervals under random and spatially blocked held-out districts. The dotted line is chance.")
    P.para(f"**Climate adds little to prevalence.** Combining the prevalence lookup and the state-envelope score in a three-parameter logistic model gives {f3(met['1_held_out_districts']['auc']['PWSE (practice + state envelope)'])}, "
           f"against {f3(ra['practice_only'])} for the lookup alone: a gain of {pd_(pa)}. The gain is similar out of time ({f3(OOT['auc']['practice_only'])} to {f3(OOT['auc']['PWSE (practice + state envelope)'])}) and on ICRISAT ({f3(ICR['auc']['practice_only'])} to {f3(ICR['auc']['PWSE (practice + state envelope)'])}). "
           "The three-parameter model is therefore not a method contribution; it is a prevalence table with a small climate correction.")
    w, ws = R["within_state_one_crop"], S["within_state_one_crop"]
    P.para(f"**Within a state, everything is weak.** Table 2 and Figure {{fig:A2_within_state}} show the test that prevalence cannot answer. With random folds, FAO-style thresholds score {ci(w['auc']['FAO'])}, the pooled observed envelope {f3(w['auc']['pooled_observed'])}, "
           f"the state envelope {f3(w['auc']['state_matrix'])}, logistic regression {f3(w['auc']['logistic_climate'])} and the random forest {ci(w['auc']['forest_climate'])}. With spatial blocks the values fall to {f3(ws['auc']['FAO'])}, {f3(ws['auc']['pooled_observed'])}, "
           f"{f3(ws['auc']['state_matrix'])}, {f3(ws['auc']['logistic_climate'])} and {f3(ws['auc']['forest_climate'])}. The state envelope beats the pooled one by {pd_(w['paired']['state_matrix minus pooled_observed'])} (random) and {pd_(ws['paired']['state_matrix minus pooled_observed'])} (spatial). "
           f"The random forest is {pd_(ws['paired']['forest_climate minus state_matrix'])} above the state envelope under spatial blocks. The prevalence baseline is undefined here, because the share is the same for every district of a state. "
           "(In our run it came out below 0.5, which is an artefact of holding a district out: removing a growing district lowers the crop's share in the training data. We do not report it.)")
    P.table("Within a state, for one crop: mean AUC across held-out districts (232 state-crop cells).", ["Method", "Random folds", "Spatial blocks"],
            [["FAO-style thresholds", f3(w["auc"]["FAO"]), f3(ws["auc"]["FAO"])], ["Pooled observed envelope", f3(w["auc"]["pooled_observed"]), f3(ws["auc"]["pooled_observed"])],
             ["State envelope", f3(w["auc"]["state_matrix"]), f3(ws["auc"]["state_matrix"])], ["Logistic regression, climate", f3(w["auc"]["logistic_climate"]), f3(ws["auc"]["logistic_climate"])],
             ["Random forest, climate", f3(w["auc"]["forest_climate"]), f3(ws["auc"]["forest_climate"])]], widths=[7.5, 3.5, 3.5])
    P.figure(FIG / "A2_within_state.png", "Within-state, one-crop AUC with 95% intervals.", width=12.5)
    P.para(f"**Extra data.** On the district subsets that have them, soil medians add {pd_(wst['soil_subset']['paired_vs_climate']['+soil'])} AUC to a climate-only classifier in this within-state test, and an irrigated-area share adds {pd_(wst['irrigation_subset']['paired_vs_climate']['+irrigation'])}. "
           "Both data sets come from repositories that state a CC BY 4.0 licence; we have not verified them at their original sources. "
           f"**Yield.** Among growing districts, the Spearman correlation of score with yield (24 crops) is {YLD['FAO']} for FAO-style thresholds, {YLD['pooled_observed']} for the pooled envelope and {YLD['state_matrix (fit only)']} for the state envelope. These values are small, and yield also reflects irrigation and inputs.")
    P.h("6. Discussion")
    P.para("The main lesson is about evaluation, not about a better model. If a study ranks crops within a place and reports an AUC, a reader cannot tell how much of it comes from climate knowledge and how much from the fact that rice is common in a rice state. "
           "We suggest three habits: report a prevalence baseline built from the training region; report a test that the baseline cannot answer, such as the within-state, one-crop test; and use spatially blocked folds. A shuffled placebo, in the same spirit as the null models used in species distribution modelling, is cheap and informative.")
    P.para("Our results do not say that climate matters little for crops. They say that in district area records, the part of the signal that a climate envelope can explain is small compared with what is already explained by local practice, and that a flexible nonlinear model extracts more of it than a trapezoid does.")
    P.h("7. Limitations")
    P.bullets(["**Grown is not suited.** Area reflects markets, subsidies, irrigation and habit, not only climate. Nothing here is a test of agronomic suitability or of yield potential.",
               "**Two climate features.** Only season temperature range and annual rainfall are used. Soil and irrigation were tested on subsets only.",
               "**Spatial dependence.** Spatial blocks reduce but may not remove optimism; held-out whole states were tested only for pooled and neighbour-state priors.",
               "**Thresholds.** The FAO-style table is the app's table. A direct comparison with raw Ecocrop parameters is still to be done.",
               "**Data.** The crop-area mirror's original licence is not resolved, area units are not stated in the file, and several crops (for example watermelon and pomegranate) are missing from it.",
               "**Literature.** The novelty statement rests on a documented OpenAlex and Crossref search, not on Scopus or Google Scholar."])
    P.h("8. Data and code availability")
    P.para("Code and result files are in the project repository (folder knowledge). We recommend releasing derived envelope tables and scripts, not the raw crop-area or ICRISAT files, until the licences of those sources are confirmed from their primary pages. "
           "Climate values come from NASA POWER and must be cited with the version string and access date from the POWER referencing guide [@nasapower].")
    P.h("9. Conclusion")
    P.para("In Indian district records, which crops are grown is mostly a matter of local practice. A one-line prevalence table is hard to beat, climate adds little on top of it, and the climate signal that remains within a state is weak for expert thresholds and learned envelopes alike. "
           "Studies that score suitability priors by presence should say how much of their score a prevalence table would achieve.")
    P.save("Paper_A_prevalence_controlled_evaluation.docx", AUTH, NOTE)


paper_a()


# =============================================================== PAPER B
def paper_b():
    ra, sa = R["across_crops_auc"], S["across_crops_auc"]
    w, ws = R["within_state_one_crop"], S["within_state_one_crop"]
    P = Paper(
        "Do Expert Crop Thresholds Describe Real Cropping? FAO-Style Thresholds Compared with Observed-Area Envelopes Across Indian Districts",
        f"Four-parameter expert thresholds, as in the FAO Ecocrop database, are widely used as crop suitability priors, although the parameter sets have been described as not validated. We test a national table of such thresholds against crop-area records for 602 Indian districts. "
        f"Across crops within a district, the thresholds separate grown from not-grown crops with an AUC of {f3(ra['FAO'])}, close to chance. Envelopes learned from observed area score {f3(ra['pooled_observed'])} (pooled over India) and {f3(ra['state_matrix'])} (per state). "
        f"The picture is the same under spatially blocked folds ({f3(sa['FAO'])}, {f3(sa['pooled_observed'])}, {f3(sa['state_matrix'])}), out of time ({f3(AOOT['auc']['FAO'])}, {f3(AOOT['auc']['pooled_observed'])}, {f3(AOOT['auc']['state_matrix'])}) and on a second dataset ({f3(AICR['auc']['FAO'])}, {f3(AICR['auc']['pooled_observed'])}, {f3(AICR['auc']['state_matrix'])}). "
        f"Within a state, for one crop, the thresholds are not worse than the learned envelopes ({f3(w['auc']['FAO'])} against {f3(w['auc']['pooled_observed'])} pooled with random folds; {f3(ws['auc']['FAO'])} against {f3(ws['auc']['pooled_observed'])} with spatial blocks). "
        f"The gain from observed data therefore comes mainly from learning which crops are common in which climates, not from a better description of each crop's response. Presence in area records is not agronomic suitability, and our threshold table is a derived one.",
        "FAO Ecocrop; crop suitability; expert thresholds; validation; district crop area; India")
    P.order = ["X4_trapezoid","X3_prevalence_maps","B1_fao_vs_observed","X5_envelopes","X5b_cotton_temp","X8_yield_corr"]
    P.h("1. Introduction")
    P.para("Many crop suitability tools and recommenders start from a table of climate ranges for each crop. The best-known source is the FAO Ecocrop database, which describes each crop by minimum, optimum and maximum values for temperature, rainfall and other variables [@ecocrop]. "
           "The authors of a widely cited calibration of the Ecocrop model wrote that these parameterizations “have not been validated” and are based on literature or expert views [@rv13]. If so, we would like to know how well they describe real cropping, in India, for staple and horticultural crops, at district scale.")
    P.para("We ask two questions. First, across crops in a district, do expert thresholds separate the crops that are grown from those that are not, and how do they compare with envelopes learned from the same area records? "
           "Second, within one state and for one crop, do they tell which districts grow it? The second question matters because the first can be answered mostly by local prevalence, as we show in a companion paper.")
    P.h("2. Background")
    P.para("Ramirez-Villegas and colleagues added calibration and evaluation procedures to Ecocrop and used grain sorghum as a case study [@rv13]. From georeferenced landrace records they built, for each variable and growing-season definition, a histogram of the climate at the presence points, found its mode, and set the absolute limits at the 80% class value and the optimum limits at the 40% class value either side of the mode. "
           "They evaluated against national and sub-national statistics, including Indian districts, but reported only true-positive and false-negative rates, because absences could not be defined. Their design therefore cannot detect over-prediction. The test we run, presence against absence within a district, is what that design could not do.")
    P.para("The closest comparison we found is a study of 41 Danish specialty crops. It compared Ecocrop with Maxent on the same presence and absence holdout points and reports a mean AUC of 0.56 for Ecocrop (range 0.36 to 0.76) against 0.70 for Maxent (0.49 to 0.86) [@moller21]. "
           "Our numbers are close to these, but the tasks differ (Danish land use against Indian district area, specialty crops against staples), so we treat the match as supporting context, not as a replication. "
           "Other work combined expert thresholds with more than 100,000 occurrence records for 40 crops [@jahanshiri20], and studies of crop climate niches define envelopes from where crops are produced [@heikonen25; @kummu21]. We cite these as related work only: we could not read how their envelopes are defined.")
    P.para("In a logged search (OpenAlex and Crossref, December 2026) we found Indian work on Ecocrop and Maxent only for single crops, and none that validated Ecocrop against district crop area with AUC. This is not proof that none exists. Our search did not cover Scopus, Google Scholar or non-English sources.")
    P.h("3. Data and methods")
    P.para(DATA_SENT + "We call a crop grown in a district when it covers at least 0.5% of the district's cropped area; the replication uses 17 crops and 259 districts of the ICRISAT District Level Database [@dld21]. "
           "**Thresholds under test.** We use the national four-parameter table shipped with the Crop Advisor app (minimum, optimum low, optimum high, maximum for season temperature range and annual rainfall). It was taken from FAO Ecocrop and ICAR sources. "
           "We did not re-derive it from the Ecocrop database and could not open the FAO pages to check it, so every statement about “FAO-style thresholds” refers to this table.")
    P.para("An envelope has four numbers per variable and is scored as a trapezoid (Figure {fig:X4_trapezoid}).")
    P.figure(X.FIG / "X4_trapezoid.png", "A four-parameter envelope (minimum, optimum low, optimum high, maximum) as a suitability score between 0 and 1. FAO Ecocrop thresholds and the observed envelopes have this form.", width=9.5)
    P.para("**Observed envelopes.** For each crop we take the area-weighted 5th, 25th, 75th and 95th percentiles of the same two variables over the training districts that grow it (pooled over India), or within a state, blended with the pooled envelope by n/(n+K) with K = 20 and at least five districts. "
           "All envelopes are scored with the same trapezoid rule. **Tests.** Per-district AUC across crops; per state-crop AUC across districts (232 cells with at least three growing and three non-growing held-out districts); Spearman correlation of score with district yield among growing districts. "
           "Protocols: random folds within states, spatially blocked folds (k-means clusters of district centroids within each state), an out-of-time split (fit 2001 to 2008, label 2009 to 2014) and the ICRISAT replication. Intervals are 95% bootstrap intervals over districts, and differences are paired.")
    P.para("Crop area is strongly organised by state (Figure {fig:X3_prevalence_maps}); this is the pattern that a local-prevalence baseline can use and that the cross-crop test partly measures.")
    P.figure(X.FIG / "X3_prevalence_maps.png", "Share (%) of each state's cropped land under rice, wheat and cotton, drawn at district centroids (717 of 735 districts are in matched states).", width=15.8)
    P.h("4. Results")
    P.table("Mean per-district AUC across crops (grown vs not grown). Chance is 0.5.", ["Protocol", "FAO-style thresholds", "Pooled observed", "State envelope", "State minus FAO (paired)"],
            [["Random folds (602 districts)", ci(ra["FAO"]), f3(ra["pooled_observed"]), f3(ra["state_matrix"]), pd_(R["across_crops_paired"]["state_matrix minus FAO"])],
             ["Spatial blocks (602)", ci(sa["FAO"]), f3(sa["pooled_observed"]), f3(sa["state_matrix"]), pd_(S["across_crops_paired"]["state_matrix minus FAO"])],
             [f"Out of time ({AOOT['districts']})", f3(AOOT["auc"]["FAO"]), f3(AOOT["auc"]["pooled_observed"]), f3(AOOT["auc"]["state_matrix"]), pd_(AOOT["paired"]["state_matrix minus FAO"])],
             [f"ICRISAT replication ({AICR['districts']})", f3(AICR["auc"]["FAO"]), f3(AICR["auc"]["pooled_observed"]), f3(AICR["auc"]["state_matrix"]), pd_(AICR["paired"]["state_matrix minus FAO"])]],
            widths=[4.2, 3.4, 2.7, 2.7, 3.7])
    P.figure(FIG / "B1_fao_vs_observed.png", "FAO-style thresholds, pooled observed envelope and state envelope under four protocols (AUC, 95% intervals). The dashed line marks the Ecocrop mean AUC reported for Danish specialty crops [@moller21]; the task is different.", width=14.5)
    P.para(f"**Across crops, expert thresholds are close to chance.** The threshold table scores between {f3(sa['FAO'])} and {f3(AICR['auc']['FAO'])} in all four protocols. In the out-of-time test the pooled observed envelope is {pd_(AOOT['paired']['pooled_observed minus FAO'])} above them, and the state envelope is higher still (Table 1). "
           "The gain is similar out of time and on the second dataset, so it is not an artefact of one file or one period.")
    P.para(f"**Within a state, the thresholds hold their own.** For one crop in one state, FAO-style thresholds score {f3(w['auc']['FAO'])} (random) and {f3(ws['auc']['FAO'])} (spatial); the pooled observed envelope {f3(w['auc']['pooled_observed'])} and {f3(ws['auc']['pooled_observed'])}; the state envelope {f3(w['auc']['state_matrix'])} and {f3(ws['auc']['state_matrix'])}. "
           f"The state envelope is {pd_(w['paired']['state_matrix minus pooled_observed'])} above the pooled one (random folds) but about level with the thresholds under spatial blocks. For comparison, a random forest on the same climate numbers scores {f3(w['auc']['forest_climate'])} and {f3(ws['auc']['forest_climate'])}. "
           "In the cross-crop test, observed envelopes help because they know that some crops are grown in some climates; in the within-crop test, the expert description of each crop is as informative as the learned one.")
    rb = band("rice", "rainfall", USED_RICE); cb = band("cotton", "temperature", USED_COT)
    P.para(f"**What the envelopes look like.** Figure {{fig:X5_envelopes}} compares the national optimum for rice rainfall ({rb[0]:.0f} to {rb[1]:.0f} mm) with the optimum bands learned in {len(USED_RICE)} selected states. Their optimum starts between {rb[2]:.0f} and {rb[3]:.0f} mm and ends between {rb[4]:.0f} and {rb[5]:.0f} mm. "
           f"For cotton temperature (Figure {{fig:X5b_cotton_temp}}) the national optimum is {cb[0]:.1f} to {cb[1]:.1f} \u00b0C, against state optima starting between {cb[2]:.1f} and {cb[3]:.1f} \u00b0C and ending between {cb[4]:.1f} and {cb[5]:.1f} \u00b0C. "
           "The states were chosen by us for illustration, not at random. The learned bands describe where the crop is grown, which can sit well below an ecological optimum when irrigation, soil or markets decide where it is grown.")
    P.figure(X.FIG / "X5_envelopes.png", "Rice rainfall: national table (grey) and state envelopes (blue) for seven selected states. Thick bars are optimum ranges, thin bars are minimum to maximum; n is the number of districts that grow rice in the state.", width=13.5)
    P.figure(X.FIG / "X5b_cotton_temp.png", "Cotton season temperature: national table (grey) and state envelopes (blue) for seven selected states.", width=13.5)
    P.table("Spearman correlation of score with district yield among growing districts (24 crops with at least 30 such districts).", ["Score", "Mean correlation"],
            [["FAO-style thresholds", YLD["FAO"]], ["Pooled observed envelope", YLD["pooled_observed"]], ["State envelope", YLD["state_matrix (fit only)"]], ["Logistic regression, climate only", YLD["logistic_pooled (rival)"]]], widths=[10.5, 3.5],
            note="The correlations are small. Yield reflects irrigation, inputs and management as well as climate.")
    P.figure(X.FIG / "X8_yield_corr.png", "Spearman correlation between score and district yield among growing districts (24 crops with at least 30 such districts).", width=10.5)
    P.h("5. Discussion")
    P.para("For a practitioner, two messages follow. If the task is to decide which crops are plausible in a district, an expert table alone is a weak guide, and a table learned from observed area is better, although local prevalence is better still (see the companion paper). "
           "If the task is to compare districts for one crop, the expert table is about as informative as the learned ones, and both are weak. Replacing expert numbers by percentiles of observed area is therefore not a free improvement: it mostly buys information about which crops are common.")
    P.para("The result also fits the observation that Ecocrop-style thresholds describe the fundamental, ecological niche while presence records describe the realized one, shaped by people. A model that disagrees with presence is not necessarily wrong about biology. We cannot separate the two with these data.")
    P.h("6. Limitations")
    P.bullets(["**The threshold table is derived.** It is the app's table from FAO Ecocrop and ICAR sources, not a fresh extraction. A direct test with raw Ecocrop parameters, and with calibration in the style of Ramirez-Villegas and colleagues, is the obvious next step.",
               "**Presence is not suitability.** Markets, subsidies, irrigation and habit shape area. We do not test yield potential.",
               "**Two variables.** Only season temperature range and annual rainfall are used; other Ecocrop variables (soil, salinity, frost) are not.",
               "**Data.** The crop-area mirror's original licence is not resolved; area units are not stated; some crops are missing from it. ICRISAT covers fewer districts and crops.",
               "**Literature.** Our search was limited to OpenAlex and Crossref; several cited papers were read as abstracts only."])
    P.h("7. Data and code availability")
    P.para("Code, derived envelopes and result files are in the project repository. Raw APY, ICRISAT, Kaggle and Ecocrop files should not be republished until their licences are confirmed from the primary pages. FAO's general terms allow non-commercial reuse with acknowledgement; whether the Ecocrop database has its own terms we could not check [@ecocrop].")
    P.h("8. Conclusion")
    P.para("Expert crop thresholds of the Ecocrop type are close to chance at telling which crops are grown in an Indian district, and observed-area envelopes do clearly better. Within a state and crop, however, the expert description is as informative as the learned one. "
           "Calibration against observed distributions helps, but mostly because it carries information about local practice.")
    P.save("Paper_B_expert_thresholds_vs_observed_envelopes.docx", AUTH, NOTE)


# =============================================================== PAPER C
def paper_c():
    ra, sa = R["across_crops_auc"], S["across_crops_auc"]
    A = alt["A_data_efficiency_training_fraction"]
    P = Paper(
        "State-Specific Crop Climate Envelopes with Credibility-Type Shrinkage: Placebo, Out-of-Time and Replication Tests on Indian Districts",
        f"A national crop-suitability table ignores that crops are grown under different conditions in different states. We estimate per-state temperature and rainfall envelopes (minimum, optimum low, optimum high, maximum) for 33 crops from district crop-area records, "
        f"blend each state's estimate with the pooled national estimate using the weight n/(n+K), and test the result on held-out districts. With K = 20, the state envelopes score an AUC of {f3(ra['state_matrix'])} for separating grown from not-grown crops in a district, "
        f"against {f3(ra['pooled_observed'])} for one pooled envelope, {f3(ra['shuffled_state'])} for a shuffled-state placebo and {f3(ra['FAO'])} for FAO-style thresholds. The advantage over the pooled envelope is {pd_(R['across_crops_paired']['state_matrix minus pooled_observed'])} with random folds and "
        f"{pd_(S['across_crops_paired']['state_matrix minus pooled_observed'])} with spatially blocked folds, {pd_(AOOT['paired']['state_matrix minus pooled_observed'])} out of time and {pd_(AICR['paired']['state_matrix minus pooled_observed'])} on a second dataset. "
        f"A prior built from neighbouring states is worse than the pooled national one for an unseen state ({pd_(ALOS['paired']['regional_prior_neighbour_states minus pooled_observed_other_states'])}). "
        f"A random forest on climate and a state indicator scores {f3(ra['forest_state'])}, far above the envelopes, so the envelopes are valued as readable priors, not as predictors.",
        "crop suitability; hierarchical shrinkage; credibility; placebo control; out-of-time validation; India")
    P.order = ["X7_method_flow","X6_shrinkage_weight","C1_K_and_data","C2_paired","X5_envelopes","X5b_cotton_temp"]
    P.h("1. Introduction")
    P.para("A single national table of temperature and rainfall ranges for each crop is a convenient prior for a crop recommender, but India spans many climates and farming systems. A crop's range in Tamil Nadu differs from its range in Punjab. "
           "A natural idea is to build one table per state from where each crop is actually grown there. This raises three problems that we address: states with few districts give noisy estimates; a state-specific table may fit no better than a random other state's table; and a table fitted to one set of districts may not hold for others, for later years or for another dataset.")
    P.para("We estimate state envelopes by area-weighted percentiles and shrink them toward a pooled national envelope. We test the idea against a pooled envelope, FAO-style thresholds, a shuffled-state placebo, and nonlinear classifiers, with random folds, spatially blocked folds, an out-of-time split, a replication on a second dataset, and a held-out-state test with a neighbour-state prior. "
           "We do not claim a new estimator or a better predictor. We report where the state-specific signal is real, how large it is, and where it fails.")
    P.h("2. Related work")
    P.para("Shrinking noisy local estimates toward a pooled one is classical. Empirical-Bayes and James-Stein estimators shrink toward a common mean [@em73]; the Fay-Herriot model pools small-area estimates and sets the weight from the variance between areas [@fh79], and ways to estimate that variance are compared in the small-area literature [@drs05]. "
           "The weight n/(n+K) is of credibility type, an idea from actuarial science [@buhlmann67]. We use it as a simple, readable form and do not present it as a new estimator. In our setting n counts districts, so an envelope percentile has no known sampling variance, and a bootstrap over districts is the natural substitute for the variance terms of the classical models. "
           "We cite Bühlmann for the idea only; we did not open the paper to confirm the exact formula.")
    P.para("Indian crop recommenders that use region usually treat it as an input feature or a grouping, and are evaluated with random cross-validation. A Maharashtra system uses divisions with a random forest [@mah24], a Karnataka zone-based classifier uses zones as inputs [@imlapc22], and a comparison of nine classifiers reports 99.31% for a random forest on a national table [@prity24]. "
           "None of these builds per-region envelopes shrunk toward pooled and FAO priors. In a documented OpenAlex search of 97 queries (December 2026) we found no work that combines state envelopes, shrinkage, a shuffled-state placebo and held-out-state tests. This is limited evidence: we did not search Scopus or Google Scholar, and we cite the above from abstracts and metadata.")
    P.para("Knowledge-guided learning surveys urge testing whether the knowledge helps [@karpatne17]; we found no agricultural paper that reports a shuffled-prior control, although null-model logic is common in species distribution modelling. The only leave-region-out study we could confirm for India predicts wheat yield, not envelopes, and reports large errors when a state-trained model is tested on other states [@wheat20].")
    P.h("3. Data and method")
    P.para(DATA_SENT + "The replication uses 17 crops and 259 districts from the ICRISAT District Level Database [@dld21]. A crop counts as grown in a district when it covers at least 0.5% of the district's cropped area.")
    P.para("**Envelopes.** For crop c in state s, we collect the districts that grow c and take the area-weighted 5th, 25th, 75th and 95th percentiles of the season temperature (both ends of the range of monthly means over the crop's season) and of annual rainfall. "
           "The pooled envelope uses all training districts. The state estimate is w·(state percentiles) + (1 − w)·(pooled percentiles) with w = n/(n+K), n the number of districts in the state that grow c; the four values are then sorted. If n is below five, the pooled envelope is used, and if the pooled envelope is missing, the FAO-style table. "
           "Soil pH and other rules stay national, because no state-level soil data were available in a usable form. Scores follow the trapezoid rule, taking the worst of the two temperature ends and the rainfall score. We tried weighting area by relative yield; it was slightly worse (a difference of −0.006 AUC) and we dropped it.")
    P.para("Figure {fig:X7_method_flow} shows the construction, and Figure {fig:X6_shrinkage_weight} shows how the weight w grows with the number of districts n.")
    P.figure(X.FIG / "X7_method_flow.png", "Construction of a state envelope: the FAO-style table is the fallback, the pooled observed envelope is the first prior, and the state estimate blends the two by the weight w; the result is scored as a trapezoid.", width=15.5)
    P.figure(X.FIG / "X6_shrinkage_weight.png", f"Left: weight on the state's own estimate, w = n/(n+K), for four values of K; at least five districts are required. Right: number of crops that have a state envelope in the 14 best-covered states ({NEPS} state-crop envelopes in {sum(1 for v in X.SM.values() if v)} states in total).", width=15.5)
    P.para("**Comparisons.** FAO-style thresholds (the app's national table); the pooled envelope; a shuffled-state placebo (another random state's envelope); per-crop logistic regression and random forest on the same climate numbers, with or without a state indicator. "
           "**Tests.** Per-district AUC across crops with 95% bootstrap intervals and paired differences; random folds; spatially blocked folds (k-means clusters of district centroids within each state); out of time (fit 2001 to 2008, label 2009 to 2014); the ICRISAT replication; "
           "a leave-one-state-out test in which a regional prior is built only from the other states of the same region (six coarse regions defined by us) and blended with the pooled envelope of all other states; and a data-efficiency test that trains on 5% to 100% of the training districts.")
    P.h("4. Results")
    P.para(f"**Choice of K.** With the state's own season, the AUC rises from {f3(KSW['state_K=0'])} at K = 0 to {f3(KSW['state_K=20'])} at K = 20 and falls to {f3(KSW['state_K=inf'])} at K = infinity (the pooled envelope), so shrinkage helps in both directions (Figure {{fig:C1_K_and_data}}, left). "
           f"With one national season for every method, the state envelope at K = 10 ({f3(KSW_N['state_K=10'])}) is below the pooled one ({f3(KSW_N['state_K=inf'])}), and only matches it at large K. The advantage therefore depends on using the state's own typical season for each crop, which is itself state knowledge. "
           "The sweep comes from a separate script with its own folds and crop set, so its absolute values (for example 0.673 at K = 20) differ from the main table; only its shape across K should be read. We chose K = 20 from this sweep on the same districts, which is mildly optimistic; K = 10 gives nearly the same result.")
    P.table("Mean per-district AUC across crops, with paired difference of the state envelope from the pooled envelope.", ["Protocol", "FAO-style", "Pooled", "State envelope", "Shuffled-state", "State minus pooled", "State minus shuffled"],
            [["Random folds (602)", f3(ra["FAO"]), f3(ra["pooled_observed"]), f3(ra["state_matrix"]), f3(ra["shuffled_state"]), pd_(R["across_crops_paired"]["state_matrix minus pooled_observed"]), pd_(R["across_crops_paired"]["state_matrix minus shuffled_state"])],
             ["Spatial blocks (602)", f3(sa["FAO"]), f3(sa["pooled_observed"]), f3(sa["state_matrix"]), f3(sa["shuffled_state"]), pd_(S["across_crops_paired"]["state_matrix minus pooled_observed"]), pd_(S["across_crops_paired"]["state_matrix minus shuffled_state"])],
             [f"Out of time ({AOOT['districts']})", f3(AOOT["auc"]["FAO"]), f3(AOOT["auc"]["pooled_observed"]), f3(AOOT["auc"]["state_matrix"]), f3(AOOT["auc"]["shuffled_state"]), pd_(AOOT["paired"]["state_matrix minus pooled_observed"]), pd_(AOOT["paired"]["state_matrix minus shuffled_state"])],
             [f"ICRISAT ({AICR['districts']})", f3(AICR["auc"]["FAO"]), f3(AICR["auc"]["pooled_observed"]), f3(AICR["auc"]["state_matrix"]), f3(AICR["auc"]["shuffled_state"]), pd_(AICR["paired"]["state_matrix minus pooled_observed"]), pd_(AICR["paired"]["state_matrix minus shuffled_state"])]],
            widths=[3.2, 1.8, 1.7, 2.1, 2.2, 3.2, 3.2])
    P.para(f"**State-specific signal is real but modest.** The state envelope beats the shuffled-state placebo by {pd_(R['across_crops_paired']['state_matrix minus shuffled_state'])} (random) and {pd_(S['across_crops_paired']['state_matrix minus shuffled_state'])} (spatial), "
           f"so the state's own data matter. Its advantage over the pooled envelope is smaller, {pd_(R['across_crops_paired']['state_matrix minus pooled_observed'])} with random folds and {pd_(S['across_crops_paired']['state_matrix minus pooled_observed'])} when neighbours are held out together. The ordering FAO-style < placebo < pooled < state holds in all four protocols (Figure {{fig:C2_paired}}).")
    P.figure(FIG / "C1_K_and_data.png", "Left: AUC as a function of the shrinkage constant K, scored with the state's own season or with one national season (K = infinity is the pooled envelope). Right: AUC when only a fraction of the training districts is used.", width=16)
    P.figure(FIG / "C2_paired.png", "Paired differences in AUC with 95% intervals. Blue: state envelope better; red: worse.", width=13)
    rb = band("rice", "rainfall", USED_RICE); cb = band("cotton", "temperature", USED_COT)
    P.para(f"**What the state envelopes look like.** Figure {{fig:X5_envelopes}} shows rice rainfall: the national optimum is {rb[0]:.0f} to {rb[1]:.0f} mm, while the optimum bands of {len(USED_RICE)} selected states start between {rb[2]:.0f} and {rb[3]:.0f} mm and end between {rb[4]:.0f} and {rb[5]:.0f} mm. "
           f"For cotton temperature (Figure {{fig:X5b_cotton_temp}}) the national optimum is {cb[0]:.1f} to {cb[1]:.1f} \u00b0C, against state optima from {cb[2]:.1f} to {cb[5]:.1f} \u00b0C. The states are chosen for illustration. State bands describe where a crop is grown, not where it would do best.")
    P.figure(X.FIG / "X5_envelopes.png", "Rice rainfall: national table (grey) and state envelopes (blue) for seven selected states; thick bars are optimum ranges and thin bars minimum to maximum; n is the number of districts growing rice.", width=13.5)
    P.figure(X.FIG / "X5b_cotton_temp.png", "Cotton season temperature: national table (grey) and state envelopes (blue) for seven selected states.", width=13.5)
    L = ALOS["auc"]
    P.para(f"**A neighbour-state prior does not transfer.** For an unseen state, a regional prior built from the other states of the same region scores {f3(L['regional_prior_neighbour_states'])}, the pooled envelope of all other states {f3(L['pooled_observed_other_states'])} (difference {pd_(ALOS['paired']['regional_prior_neighbour_states minus pooled_observed_other_states'])}) and FAO-style thresholds {f3(L['FAO'])}. "
           "The regional prior beats the expert table but loses to pooled data, which come from more districts. Regions in this test are our own coarse grouping, not official zones.")
    P.para(f"**Envelopes are not more data-efficient than a classifier.** At 5% of the training districts, the state envelope scores {f3(A['0.05']['auc']['state_matrix'])}, the pooled envelope {f3(A['0.05']['auc']['pooled_observed'])} and a logistic regression with a state indicator {f3(A['0.05']['auc']['logistic_state_aware'])}; at 100% the values are {f3(A['1.0']['auc']['state_matrix'])}, {f3(A['1.0']['auc']['pooled_observed'])} and {f3(A['1.0']['auc']['logistic_state_aware'])}. "
           f"Shrinkage was meant to help when data are scarce; at 5% the state envelope is not distinguishable from the pooled one here. A random forest on climate and a state indicator scores {f3(ra['forest_state'])} (random folds) and {f3(sa['forest_state'])} (spatial). Most of this gap is local prevalence, which a state indicator carries and an envelope cannot; "
           f"within a state, for one crop, the gap to a climate-only random forest is smaller ({f3(R['within_state_one_crop']['auc']['forest_climate'])} against {f3(R['within_state_one_crop']['auc']['state_matrix'])} for the state envelope with random folds).")
    P.h("5. Resource")
    P.para(f"The state envelopes ({NEPS} state-crop entries in {sum(1 for v in X.SM.values() if v)} states; the others use the national table) and a table of each crop's share of each state's cropped land are released with the Crop Advisor app as an experimental option. The app labels them as experimental and says that a crop being grown is not the same as it suiting a field; the national table remains the default. "
           "The state matrices are derived tables from sources whose licences we could not fully verify, so a public release should wait for those checks (see below).")
    P.h("6. Discussion")
    P.para("State-specific envelopes are a modest improvement over a single pooled one, and a clearly better prior than an unshuffled wrong state's. Their value is that they are readable and can be edited by an agronomist, which a forest cannot offer. "
           "They are not the best predictor, they depend on the state's own season convention, and they do not transfer to states without data. We would present them as a transparent prior with measured limits.")
    P.h("7. Limitations")
    P.bullets(["**Grown is not suited.** The labels are area records. Nothing here validates agronomic suitability.",
               "**K was chosen on the evaluation folds.** A nested choice would be cleaner.",
               "**Region definition.** The six regions are our own grouping.",
               "**Two climate variables, no soil.** No usable state-level soil data were found; irrigation and soil add little in the tests we could run.",
               "**Data licences.** The crop-area mirror's original licence is not resolved; the ICRISAT licence rests on a secondary repository; some crops are absent from the area file.",
               "**Literature.** Novelty rests on a documented OpenAlex and Crossref search; several citations were read as abstracts only."])
    P.h("8. Data and code availability")
    P.para("Code, derived envelopes and result files are in the project repository. Climate values come from NASA POWER and must be cited with the version string and access date from its referencing guide [@nasapower]. "
           "We recommend publishing the derived tables and scripts but not raw copies of APY, ICRISAT, Kaggle or Ecocrop files until the original licences are read.")
    P.h("9. Conclusion")
    P.para("Per-state crop envelopes with credibility-type shrinkage carry a real but modest state-specific signal that survives held-out neighbours, a time split and a second dataset, and beats a shuffled-state placebo. "
           "They are not a better predictor than a nonlinear classifier, and a regional prior does not help an unseen state. They are best seen as a readable, editable prior with known limits.")
    P.save("Paper_C_state_envelopes_shrinkage_placebo.docx", AUTH, NOTE)


paper_b()
paper_c()

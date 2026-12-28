"""Render the LaTeX papers from templates. Numbers come from the result JSONs (never typed by hand); references from refs_all.py + refs_crossref2.json.
Template syntax: <<python expression>> is replaced by its value; \\cite{key} is kept and the bibliography is emitted in order of first citation.
Run: python3 papers/latex/render.py   (then pdflatex twice in each paper folder; see build_all.sh)"""
import csv, json, re, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
REPO = HERE.parent.parent
K = REPO / "knowledge"
J = lambda p: json.load(open(p, encoding="utf8"))
REV, ROB, ALT, MET, WST = (J(K / "evaluation_revision.json"), J(K / "evaluation_robustness.json"), J(K / "evaluation_alternatives.json"), J(K / "evaluation_method.json"), J(K / "evaluation_within_state.json"))
INFO = J(HERE / "fig_info.json")
R0 = ROB["random_district_folds"]
YLD = MET["4_yield_spearman_among_growing_districts"]
AOOT, AICR, ALOS, AEFF = ALT["C_out_of_time_fit_2001_2008_test_2009_2014"], ALT["E_replication_on_ICRISAT_district_database"], ALT["B_leave_one_state_out"], ALT["A_data_efficiency_training_fraction"]
OOT, ICR = MET["2_out_of_time_fit_2001_2008_test_2009_2014"], MET["3_replication_ICRISAT"]
MAN = list(csv.DictReader(open(K / "data_manifest" / "analysed_districts.csv", encoding="utf8")))
N_DIST_APP, N_DIST = len(MAN), sum(r["in_analysis"] == "1" for r in MAN)
N_STATES = len({r["state"] for r in MAN if r["in_analysis"] == "1"})
N_UNMATCHED = sum(1 for _ in open(K / "data_manifest" / "unmatched_apy_district_names.csv", encoding="utf8")) - 1
NEP, NEP_STATES = INFO["envelope_count"]


def sg(x):
    return f"{x:+.3f}".replace("-", "$-$")


def num(x, nd=3):
    return f"{x:.{nd}f}".replace("-", "$-$")


def m(run, met):
    return num(REV[run]["auc"][met]["district_ci"][0])


def dci(run, met):
    v = REV[run]["auc"][met]["district_ci"]; return f"{num(v[0])} ({num(v[1])} to {num(v[2])})"


def sci(run, met):
    v = REV[run]["auc"][met]["state_ci"]; return f"{num(v[0])} ({num(v[1])} to {num(v[2])})"


def pr(run, pair, kind="state_ci"):
    v = REV[run]["paired"][pair][kind]; return f"{sg(v[0])} ({sg(v[1])} to {sg(v[2])})"


def iv(run, pair, kind="state_ci"):
    v = REV[run]["paired"][pair][kind]; return f"{sg(v[1])} to {sg(v[2])}"


def prm(run, pair, kind="state_ci"):
    return sg(REV[run]["paired"][pair][kind][0])


def rob(prot, met):
    v = ROB[prot]["across_crops_auc"][met]; return num(v["mean"])


def robci(prot, met):
    v = ROB[prot]["across_crops_auc"][met]; return f"{num(v['mean'])} ({num(v['ci95'][0])} to {num(v['ci95'][1])})"


def robp(prot, p):
    v = ROB[prot]["across_crops_paired"][p]; return f"{sg(v['mean'])} ({sg(v['ci95'][0])} to {sg(v['ci95'][1])})"


def rw(prot, met):
    v = ROB[prot]["within_state_one_crop"]["auc"][met]; return num(v["mean"])


def wc(run, met, kind="cell_ci"):
    v = REV[run]["within_state_one_crop"]["auc"][met][kind]; return f"{num(v[0])} ({num(v[1])} to {num(v[2])})"


def wp(run, pair, kind="state_ci"):
    v = REV[run]["within_state_one_crop"]["paired"][pair][kind]; return f"{sg(v[0])} ({sg(v[1])} to {sg(v[2])})"


def old(d):
    return num(d["mean"])


def oldp(d):
    return f"{sg(d['mean'])} ({sg(d['ci95'][0])} to {sg(d['ci95'][1])})"


def band(crop):
    e = INFO["envelope_info"][crop]; nat = e["nat"]; lows = [b[1] for b in e["bands"].values()]; highs = [b[2] for b in e["bands"].values()]
    return nat[1], nat[2], min(lows), max(lows), min(highs), max(highs), len(lows)


def tex_ref(s):
    s = s.replace("\u2010", "-").replace("\u2011", "-").replace("&amp;", "&")
    for a, b in (("\\", r"\textbackslash{}"), ("&", r"\&"), ("%", r"\%"), ("#", r"\#"), ("_", r"\_"), ("$", r"\$"), ("~", r"\textasciitilde{}")):
        s = s.replace(a, b)
    s = re.sub(r"\*(.+?)\*", r"\\emph{\1}", s)
    s = re.sub(r"doi: ?(\S+?)([.,]?)(\s|$)", lambda mm: "doi:~\\url{https://doi.org/" + mm.group(1).replace("\\_", "_").replace("\\&", "&") + "}" + mm.group(2) + mm.group(3), s)
    return s


def build_refs():
    from refs_all import REFS
    R2 = J(HERE.parent / "refs_crossref2.json")
    refs = dict(REFS)

    def fmt(authors, title, venue, vol=None, issue=None, page=None, year=None, doi=None, art=False):
        a = ", ".join(authors[:6]) + (", et al." if len(authors) > 6 else "")
        bits = [f'{a}, "{title},"', f"*{venue}*"]
        if vol: bits.append(f"vol. {vol}")
        if issue: bits.append(f"no. {issue}")
        if page: bits.append(f"{'Art. no.' if art else 'pp.'} {page}")
        bits.append(str(year))
        return ", ".join(bits) + (f", doi: {doi}." if doi else ".")
    ini = lambda n: " ".join(p[0] + "." for p in re.split(r"[\s-]+", n.rsplit(" ", 1)[0].replace("*", "")) if p) + " " + n.rsplit(" ", 1)[1].replace("*", "")
    A = lambda k: [ini(x) for x in R2[k]["authors"]]
    refs["elith06"] = fmt(["J. Elith", "C. H. Graham", "R. P. Anderson", "M. Dud\u00edk", "S. Ferrier", "A. Guisan"], R2["elith06"]["title"], "Ecography", 29, 2, "129-151", 2006, R2["elith06"]["doi"]).replace("A. Guisan,", "A. Guisan, et al.,")
    refs["meyerpebesma21"] = fmt(A("meyerpebesma21"), R2["meyerpebesma21"]["title"], "Methods Ecol. Evol.", 12, 9, "1620-1633", 2021, R2["meyerpebesma21"]["doi"])
    refs["raomolina15"] = 'J. N. K. Rao and I. Molina, *Small Area Estimation*, 2nd ed. Hoboken, NJ, USA: Wiley, 2015, doi: 10.1002/9781118735855.'
    refs["buhlmann69"] = fmt(A("buhlmann69"), "Experience rating and credibility", "ASTIN Bull.", 5, 2, "157-165", 1969, R2["buhlmann69"]["doi"])
    refs["cremonesi10"] = fmt(A("cremonesi10"), R2["cremonesi10"]["title"], "Proc. 4th ACM Conf. Recommender Systems (RecSys)", None, None, "39-46", 2010, R2["cremonesi10"]["doi"])
    refs["tiwari26"] = fmt(A("tiwari26"), R2["tiwari26"]["title"], "Adv. Biol. Sci. Res.", None, None, "681-693", 2026, R2["tiwari26"]["doi"])
    refs["koldas25"] = fmt(A("koldas25"), R2["koldas25"]["title"], "Ecol. Inform.", 92, None, "103521", 2025, R2["koldas25"]["doi"], art=True)
    refs["ploton20"] = fmt(["P. Ploton", "F. Mortier", "M. R\u00e9jou-M\u00e9chain", "N. Barbier", "N. Picard", "V. Rossi"], R2["ploton20"]["title"], "Nat. Commun.", 11, 1, "4540", 2020, R2["ploton20"]["doi"], art=True).replace("V. Rossi,", "V. Rossi, et al.,")
    refs["fourcade18"] = fmt(A("fourcade18"), R2["fourcade18"]["title"], "Glob. Ecol. Biogeogr.", 27, 2, "245-256", 2018, R2["fourcade18"]["doi"])
    refs["beale08"] = fmt(A("beale08"), R2["beale08"]["title"], "Proc. Natl. Acad. Sci. USA", 105, 39, "14908-14912", 2008, R2["beale08"]["doi"])
    refs["meyer18"] = fmt(A("meyer18"), R2["meyer18"]["title"], "Environ. Model. Softw.", 101, None, "1-9", 2018, R2["meyer18"]["doi"])
    refs["wheat20"] = 'S. Sharma, S. Rai, and N. C. Krishnan, "Wheat crop yield prediction using deep LSTM model," arXiv:2011.01498, 2020, doi: 10.48550/arXiv.2011.01498.'
    refs["nasapower"] = 'NASA Langley Research Center, "Prediction of Worldwide Energy Resources (POWER) Project." [Online]. Available: https://power.larc.nasa.gov'
    refs["imlapc22"] = 'C. R, D. Ashoka, and A. P. B. V, "IMLAPC: Interfused machine learning approach for prediction of crops," *Rev. Intell. Artif.*, vol. 36, no. 1, pp. 169-174, 2022, doi: 10.18280/ria.360120. (Author names as given in the publisher metadata.)'
    refs["ecocrop"] = 'FAO, *The Ecocrop database*. Rome, Italy: FAO, 2000.'
    return refs


REFS = build_refs()
NS = {k: v for k, v in globals().items() if not k.startswith("_")}


def render(tpl_path, out_dir):
    src = open(tpl_path, encoding="utf8").read()
    src = re.sub(r"<<(.+?)>>", lambda mm: str(eval(mm.group(1), NS)), src, flags=re.S)
    cites = []
    for grp in re.findall(r"\\cite\{([^}]*)\}", src):
        for k in [x.strip() for x in grp.split(",")]:
            if k not in REFS:
                raise KeyError(k)
            if k not in cites:
                cites.append(k)
    bib = "\\begin{thebibliography}{99}\n" + "\n".join(f"\\bibitem{{{k}}} {tex_ref(REFS[k])}" for k in cites) + "\n\\end{thebibliography}\n"
    src = src.replace("%%BIBLIOGRAPHY%%", bib)
    Path(out_dir).mkdir(parents=True, exist_ok=True)
    name = Path(tpl_path).stem
    (Path(out_dir) / "main.tex").write_text(src, encoding="utf8")
    print("rendered", name, "->", out_dir, "| references:", len(cites))


if __name__ == "__main__":
    for t, d in (("paper1.tpl", "paper1_presence_auc"), ("paper2.tpl", "paper2_state_envelopes")):
        if (HERE / t).exists():
            render(HERE / t, HERE / d)

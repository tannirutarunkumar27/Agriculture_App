"""Figures for the two revised papers (Okabe-Ito colour-blind-safe palette, distinct markers so they also work in greyscale).
All values are read from knowledge/*.json and lovable-app/src/data/*.json.   Run: python3 papers/make_figs.py"""
import csv, json, unicodedata
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch

ROOT = Path(__file__).resolve().parent
REPO = ROOT.parent
K = REPO / "knowledge"
D = REPO / "lovable-app" / "src" / "data"
OUT = ROOT / "latex" / "figures"
OUT.mkdir(parents=True, exist_ok=True)
J = lambda p: json.load(open(p))
REV = J(K / "evaluation_revision.json")
ROB = J(K / "evaluation_robustness.json")
ALT = J(K / "evaluation_alternatives.json")
MET = J(K / "evaluation_method.json")
PL, SM, SP, ENG = J(D / "places.json"), J(D / "state-matrices.json")["states"], J(D / "state-practice.json")["states"], J(D / "engine-data.json")

# Okabe-Ito
BLK, ORG, SKY, GRN, YEL, BLU, VER, PUR, GRY = "#000000", "#E69F00", "#56B4E9", "#009E73", "#F0E442", "#0072B2", "#D55E00", "#CC79A7", "#7f7f7f"
plt.rcParams.update({"font.size": 9, "font.family": "serif", "axes.spines.top": False, "axes.spines.right": False, "axes.titlesize": 9.5, "legend.fontsize": 8, "figure.dpi": 100})
STYLE = {  # key: (label, colour, marker)
    "FAO_s": ("FAO-style thresholds", GRY, "s"), "FAO_n": ("FAO-style thresholds, national season", GRY, "s"),
    "shuffled_strict_s": ("Shuffled-state placebo", "#bbbbbb", "x"), "pooled_s": ("Pooled observed envelope", SKY, "o"), "pooled_n": ("Pooled envelope, national season", SKY, "o"),
    "state_s": ("State envelope", BLU, "D"), "state_n": ("State envelope, national season", BLU, "D"),
    "presence_indicator": ("State records the crop (no climate)", ORG, "^"), "practice_only": ("Crop's share of state land (no climate)", VER, "v"),
    "logistic_climate": ("Logistic regression, climate only", GRN, "P"), "forest_climate": ("Random forest, climate only", PUR, "*"),
    "logistic_state": ("Logistic regression + state", GRN, "P"), "forest_state": ("Random forest + state", PUR, "*"),
}


def key(s):
    s = unicodedata.normalize("NFKD", s).encode("ascii", "ignore").decode().lower().replace("&", "and")
    return " ".join(s.replace("-", " ").split())


SP_K = {key(k): k for k in SP}
SM_K = {key(k): k for k in SM}


def box(ax, x, y, w, h, text, fc="#eef3f9", ec=BLU, fs=7.2, bold=False):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.02,rounding_size=0.06", fc=fc, ec=ec, lw=1.0))
    ax.text(x + w / 2, y + h / 2, text, ha="center", va="center", fontsize=fs, fontweight="bold" if bold else "normal", linespacing=1.15)


def arrow(ax, x1, y1, x2, y2):
    ax.add_patch(FancyArrowPatch((x1, y1), (x2, y2), arrowstyle="-|>", mutation_scale=9, lw=1.0, color=BLK, shrinkA=0, shrinkB=0))


# ---------------------------------------------------------------- Paper 1
def fig_design():
    fig, ax = plt.subplots(figsize=(7.0, 3.4)); ax.set_xlim(0, 12); ax.set_ylim(0, 5.6); ax.axis("off")
    box(ax, 0.1, 3.6, 2.3, 1.3, "District crop area\n2001-2014\n(602 districts)")
    box(ax, 0.1, 1.7, 2.3, 1.3, "NASA POWER\nclimate normals\n(district centroids)", fc="#f4f4f4", ec=GRY)
    box(ax, 3.4, 3.6, 2.5, 1.3, "Label: crop grown\n(area share \u2265 0.5%)", fc="#fff3e0", ec=ORG)
    box(ax, 3.4, 1.7, 2.5, 1.3, "Scores per district\nand crop: thresholds,\nenvelopes, baselines", fc="#eef3f9")
    box(ax, 6.9, 3.6, 2.4, 1.3, "Test 1\nacross crops in\none district", bold=True, fc="#ffffff")
    box(ax, 6.9, 1.7, 2.4, 1.3, "Test 2\none crop in one state:\nwhich districts?", bold=True, fc="#ffffff")
    box(ax, 10.0, 1.7, 1.9, 3.2, "AUC with\nintervals from\nbootstrap over\ndistricts and\nover states", fc="#f4f4f4", ec=GRY)
    for a in [(2.4, 4.25, 3.4, 4.25), (2.4, 2.35, 3.4, 2.35), (2.4, 4.0, 3.4, 2.9), (5.9, 4.25, 6.9, 4.25), (5.9, 2.35, 6.9, 2.35), (5.9, 3.9, 6.9, 3.0), (9.3, 4.25, 10.0, 4.0), (9.3, 2.35, 10.0, 2.7)]:
        arrow(ax, *a)
    box(ax, 0.1, 0.1, 11.8, 1.0, "Protocols for both tests: random held-out districts | spatial blocks |\nfit 2001-2008, label 2009-2014 | second dataset (ICRISAT)", fc="#eaf6f0", ec=GRN, fs=7.2)
    fig.tight_layout(pad=0.3); fig.savefig(OUT / "fig_design.pdf"); plt.close(fig)


def fig_maps():
    analysed = {int(r["district_index"]) for r in csv.DictReader(open(K / "data_manifest" / "analysed_districts.csv", encoding="utf8")) if r["in_analysis"] == "1"}
    ds = PL["districts"]; st = PL["states"]
    fig, axs = plt.subplots(1, 3, figsize=(6.8, 3.0))
    for ax, c in zip(axs, ("rice", "wheat", "cotton")):
        xs, ys, vs, gx, gy = [], [], [], [], []
        for i, d in enumerate(ds):
            k = SP_K.get(key(st[d[1]]))
            if i in analysed and k:
                xs.append(d[3]); ys.append(d[2]); vs.append(SP[k].get(c, 0.0))
            else:
                gx.append(d[3]); gy.append(d[2])
        ax.scatter(gx, gy, s=5, c="#d9d9d9", marker="x", lw=0.5)
        sc = ax.scatter(xs, ys, s=7, c=vs, cmap="viridis_r", vmin=0, vmax=max(vs), lw=0)
        ax.set_title(c.capitalize()); ax.set_xlim(67, 98); ax.set_ylim(6, 37); ax.set_aspect(1.0); ax.axis("off")
        cb = fig.colorbar(sc, ax=ax, fraction=0.05, pad=0.01, orientation="horizontal"); cb.ax.tick_params(labelsize=7); cb.set_label("% of state cropped area", fontsize=7)
    fig.tight_layout(pad=0.4); fig.savefig(OUT / "fig_maps.pdf"); plt.close(fig); return len(analysed)


def _row(run, m, kind="district_ci"):
    return REV[run]["auc"][m][kind]


def fig_ladder():
    rows = []
    for m in ("FAO_s", "FAO_n", "shuffled_strict_s", "pooled_s", "pooled_n", "state_s", "state_n", "presence_indicator", "practice_only"):
        rows.append((m, _row("random_base", m), _row("spatial_base", m)))
    ra, sa = ROB["random_district_folds"]["across_crops_auc"], ROB["spatially_blocked_folds"]["across_crops_auc"]
    for m in ("logistic_climate", "forest_climate", "logistic_state", "forest_state"):
        rows.append((m, [ra[m]["mean"], *ra[m]["ci95"]], [sa[m]["mean"], *sa[m]["ci95"]]))
    rows.sort(key=lambda r: r[1][0])
    fig, ax = plt.subplots(figsize=(6.6, 4.3))
    for i, (m, r, s) in enumerate(rows):
        lab, c, mk = STYLE[m]
        ax.errorbar(r[0], i + 0.14, xerr=[[r[0] - r[1]], [r[2] - r[0]]], fmt=mk, color=c, ms=6.5, capsize=2, lw=1.2, mec=c)
        ax.errorbar(s[0], i - 0.14, xerr=[[s[0] - s[1]], [s[2] - s[0]]], fmt=mk, color=c, ms=6.5, capsize=2, lw=1.0, mfc="white", mec=c)
    ax.set_yticks(range(len(rows))); ax.set_yticklabels([STYLE[r[0]][0] for r in rows], fontsize=8)
    ax.axvline(0.5, color=BLK, lw=0.6, ls=":"); ax.set_xlim(0.48, 1.0); ax.set_xlabel("mean per-district AUC across 25 crops (chance = 0.5)")
    ax.plot([], [], "o", color=BLK, label="random held-out districts"); ax.plot([], [], "o", mfc="white", color=BLK, label="spatially blocked folds"); ax.legend(loc="lower right", frameon=False)
    fig.tight_layout(); fig.savefig(OUT / "fig_ladder.pdf"); plt.close(fig)


def fig_within():
    w = {"random": REV["random_base"]["within_state_one_crop"]["auc"], "spatial": REV["spatial_base"]["within_state_one_crop"]["auc"]}
    wr, ws = ROB["random_district_folds"]["within_state_one_crop"]["auc"], ROB["spatially_blocked_folds"]["within_state_one_crop"]["auc"]
    rows = [("FAO_s", w["random"]["FAO_s"]["cell_ci"], w["spatial"]["FAO_s"]["cell_ci"]), ("pooled_s", w["random"]["pooled_s"]["cell_ci"], w["spatial"]["pooled_s"]["cell_ci"]),
            ("state_s", w["random"]["state_s"]["cell_ci"], w["spatial"]["state_s"]["cell_ci"])]
    for m in ("logistic_climate", "forest_climate"):
        rows.append((m, [wr[m]["mean"], *wr[m]["ci95"]], [ws[m]["mean"], *ws[m]["ci95"]]))
    fig, ax = plt.subplots(figsize=(6.4, 2.7))
    for i, (m, r, s) in enumerate(rows):
        lab, c, mk = STYLE[m]
        ax.errorbar(r[0], i + 0.14, xerr=[[r[0] - r[1]], [r[2] - r[0]]], fmt=mk, color=c, ms=6.5, capsize=2, lw=1.2)
        ax.errorbar(s[0], i - 0.14, xerr=[[s[0] - s[1]], [s[2] - s[0]]], fmt=mk, color=c, ms=6.5, capsize=2, lw=1.0, mfc="white")
    ax.set_yticks(range(len(rows))); ax.set_yticklabels([STYLE[r[0]][0] for r in rows]); ax.axvline(0.5, color=BLK, lw=0.6, ls=":"); ax.set_xlim(0.48, 0.8)
    ax.set_xlabel("mean AUC across held-out districts, 232 state-crop cells (chance = 0.5)")
    ax.plot([], [], "o", color=BLK, label="random folds"); ax.plot([], [], "o", mfc="white", color=BLK, label="spatial blocks"); ax.legend(loc="lower right", frameon=False)
    fig.tight_layout(); fig.savefig(OUT / "fig_within.pdf"); plt.close(fig)


def _top_states(crop, n=7):
    c = [(v[crop]["n"], k) for k, v in SM.items() if crop in v]
    return [k for _, k in sorted(c, reverse=True)[:n]]


def fig_envelopes():
    fig, axs = plt.subplots(1, 2, figsize=(6.9, 3.1))
    info = {}
    for ax, (crop, var, unit) in zip(axs, (("rice", "rainfall", "mm"), ("cotton", "temperature", "\u00b0C"))):
        nat = ENG["envelopes"][crop][var]; used = _top_states(crop); rows = [("National table", nat, GRY, None)] + [(k, SM[k][crop][var], BLU, SM[k][crop]["n"]) for k in used]
        for i, (n, e, c, cnt) in enumerate(rows[::-1]):
            ax.hlines(i, e[0], e[3], color=c, lw=2, alpha=0.4); ax.hlines(i, e[1], e[2], color=c, lw=7)
        ax.set_yticks(range(len(rows))); ax.set_yticklabels([r[0] + (f" ({r[3]})" if r[3] else "") for r in rows[::-1]], fontsize=7.5)
        ax.axvspan(nat[1], nat[2], color=GRY, alpha=0.12); ax.set_xlabel(f"{var} ({unit})"); ax.set_title(f"{crop.capitalize()} {var}")
        info[crop] = {"nat": nat, "states": used, "bands": {k: SM[k][crop][var] for k in used}}
    fig.tight_layout(); fig.savefig(OUT / "fig_envelopes.pdf"); plt.close(fig); return info


# ---------------------------------------------------------------- Paper 2
def fig_flow():
    fig, ax = plt.subplots(figsize=(7.0, 2.4)); ax.set_xlim(0, 12); ax.set_ylim(0, 3.2); ax.axis("off")
    box(ax, 0.1, 1.2, 2.4, 1.5, "FAO-style table\n(fallback only)", fc="#f4f4f4", ec=GRY)
    box(ax, 3.1, 1.2, 2.9, 1.5, "Pooled observed\nenvelope (all India;\narea-weighted\n5/25/75/95th pct.)")
    box(ax, 6.6, 1.2, 2.6, 1.5, "State envelope\nw \u00b7 state + (1 \u2212 w) \u00b7 pooled\nw = n / (n + K)", bold=True)
    box(ax, 9.8, 1.2, 2.1, 1.5, "Trapezoid score\nof season\ntemperature, rainfall", fc="#eaf6f0", ec=GRN)
    for a in [(2.5, 1.95, 3.1, 1.95), (6.0, 1.95, 6.6, 1.95), (9.2, 1.95, 9.8, 1.95)]:
        arrow(ax, *a)
    ax.text(6.0, 0.45, "n = districts in the state that record the crop (at least 5, else pooled envelope used); K = 20", ha="center", fontsize=7.5)
    fig.tight_layout(pad=0.3); fig.savefig(OUT / "fig_flow.pdf"); plt.close(fig)


def fig_weight_cover():
    n = np.arange(5, 81); fig, ax = plt.subplots(1, 2, figsize=(6.8, 2.8))
    for Kc, c, ls in [(5, SKY, "-"), (10, GRN, "--"), (20, BLU, "-"), (50, VER, ":")]:
        ax[0].plot(n, n / (n + Kc), color=c, lw=1.8, ls=ls, label=f"K = {Kc}")
    ax[0].set_xlabel("districts recording the crop in the state (n \u2265 5)"); ax[0].set_ylabel("weight on the state's own estimate"); ax[0].legend(frameon=False); ax[0].set_ylim(0, 1)
    counts = sorted(((k, len(v)) for k, v in SM.items() if v), key=lambda t: t[1], reverse=True)[:12]
    ax[1].barh([c[0] for c in counts][::-1], [c[1] for c in counts][::-1], color=BLU); ax[1].set_xlabel("crops with a state envelope"); ax[1].tick_params(axis="y", labelsize=7.5)
    fig.tight_layout(); fig.savefig(OUT / "fig_weight.pdf"); plt.close(fig)
    return sum(len(v) for v in SM.values()), sum(1 for v in SM.values() if v)


def _forest(ax, rows, xlabel):
    for i, (lab, mean, ci_state, ci_dist, col) in enumerate(rows[::-1]):
        if ci_state:
            ax.hlines(i, ci_state[0], ci_state[1], color=col, lw=3.2, alpha=0.55)
        ax.hlines(i, ci_dist[0], ci_dist[1], color=BLK, lw=1.0); ax.plot(mean, i, "D", color=col, ms=5.5, mec=BLK, mew=0.6)
    ax.set_yticks(range(len(rows))); ax.set_yticklabels([r[0] for r in rows[::-1]], fontsize=7.8); ax.axvline(0, color=BLK, lw=0.7); ax.set_xlabel(xlabel)


def fig_decomp():
    P = lambda run, p: REV[run]["paired"][p]
    ol = MET["2_out_of_time_fit_2001_2008_test_2009_2014"]; ic = MET["3_replication_ICRISAT"]
    aoot, aicr = ALT["C_out_of_time_fit_2001_2008_test_2009_2014"], ALT["E_replication_on_ICRISAT_district_database"]
    rows = []
    for run, nm in (("random_base", "Random folds"), ("spatial_base", "Spatial blocks")):
        for p, tag, col in (("state_s minus pooled_s", "state season", BLU), ("state_n minus pooled_n", "national season", ORG)):
            d = P(run, p); rows.append((f"{nm}, {tag}", d["district_ci"][0], d["state_ci"][1:], d["district_ci"][1:], col))
    for nm, a in (("Out of time (state season)", aoot), ("ICRISAT (state season)", aicr)):
        d = a["paired"]["state_matrix minus pooled_observed"]; rows.append((nm, d["mean"], None, d["ci95"], BLU))
    fig, ax = plt.subplots(figsize=(6.4, 2.9)); _forest(ax, rows, "state minus pooled envelope (difference in mean AUC)")
    ax.plot([], [], "-", color=BLU, lw=3.2, alpha=0.55, label="interval, bootstrap over states"); ax.plot([], [], "-", color=BLK, lw=1, label="interval, bootstrap over districts"); ax.legend(frameon=False, loc="lower right", fontsize=7.5)
    fig.tight_layout(); fig.savefig(OUT / "fig_decomp.pdf"); plt.close(fig)


def fig_controls():
    P = lambda run, p: REV[run]["paired"][p]
    los = ALT["B_leave_one_state_out"]["paired"]["regional_prior_neighbour_states minus pooled_observed_other_states"]
    rows = []
    for p, nm, col in (("state_s minus shuffled_strict_s", "State env. minus shuffled placebo (state season)", BLU), ("state_n minus shuffled_strict_n", "State env. minus shuffled placebo (national season)", ORG),
                       ("presence_indicator minus state_s", "Climate-free presence indicator minus state env.", VER), ("practice_only minus state_s", "Share of state land minus state env.", VER)):
        d = P("random_base", p); rows.append((nm, d["district_ci"][0], d["state_ci"][1:], d["district_ci"][1:], col))
    rows.append(("Neighbour-state prior minus pooled (unseen state)", los["mean"], None, los["ci95"], PUR))
    fig, ax = plt.subplots(figsize=(6.8, 2.9)); _forest(ax, rows, "difference in mean AUC (random folds)")
    fig.tight_layout(); fig.savefig(OUT / "fig_controls.pdf"); plt.close(fig)


def fig_k_data():
    ks = ["0.0", "5.0", "10.0", "20.0", "50.0", "1000000000.0"]; lab = ["0", "5", "10", "20", "50", "\u221e"]
    S = REV["K_sweep_random"]; fig, ax = plt.subplots(1, 2, figsize=(6.9, 2.9))
    ax[0].plot(range(6), [S[k]["state_s"] for k in ks], "-D", color=BLU, ms=4.5, label="state envelope, state season")
    ax[0].plot(range(6), [S[k]["state_n"] for k in ks], "--o", color=ORG, ms=4.5, label="state envelope, national season")
    ax[0].axhline(S["20.0"]["pooled_s"], color=SKY, lw=1, ls=":", label="pooled, state season"); ax[0].axhline(S["20.0"]["pooled_n"], color=GRN, lw=1, ls="-.", label="pooled, national season")
    ax[0].set_xticks(range(6)); ax[0].set_xticklabels(lab); ax[0].set_xlabel("shrinkage constant K (\u221e = pooled envelope)"); ax[0].set_ylabel("mean per-district AUC"); ax[0].legend(frameon=False, fontsize=6.8, loc="lower center")
    A = ALT["A_data_efficiency_training_fraction"]; fr = ["0.05", "0.1", "0.25", "0.5", "1.0"]
    for nm, k, c, mk in (("FAO-style", "FAO", GRY, "s"), ("Pooled", "pooled_observed", SKY, "o"), ("State envelope", "state_matrix", BLU, "D"), ("Logistic + state", "logistic_state_aware", GRN, "P")):
        ax[1].plot([float(f) for f in fr], [A[f]["auc"][k]["mean"] for f in fr], marker=mk, ms=4.5, color=c, lw=1.2, label=nm)
    ax[1].set_xscale("log"); ax[1].set_xticks([0.05, 0.1, 0.25, 0.5, 1.0]); ax[1].set_xticklabels(["5%", "10%", "25%", "50%", "100%"]); ax[1].set_xlabel("share of training districts used"); ax[1].legend(frameon=False, fontsize=7)
    fig.tight_layout(); fig.savefig(OUT / "fig_k_data.pdf"); plt.close(fig)


if __name__ == "__main__":
    fig_design(); n = fig_maps(); fig_ladder(); fig_within(); info = fig_envelopes(); fig_flow(); cov = fig_weight_cover(); fig_decomp(); fig_controls(); fig_k_data()
    json.dump({"analysed_districts_in_matched_states": n, "envelope_info": info, "envelope_count": cov}, open(ROOT / "latex" / "fig_info.json", "w"), indent=1)
    print("figures done; analysed:", n, "envelopes/states:", cov)

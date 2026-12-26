"""Extra explanatory figures, all drawn from repository data (no stock images). Imported by build_papers.py."""
import json, unicodedata
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch

ROOT = Path(__file__).resolve().parent
REPO = ROOT.parent
FIG = ROOT / "figures"
FIG.mkdir(exist_ok=True)
D = REPO / "lovable-app" / "src" / "data"
PL = json.load(open(D / "places.json"))
SM = json.load(open(D / "state-matrices.json"))["states"]
SP = json.load(open(D / "state-practice.json"))["states"]
ENG = json.load(open(D / "engine-data.json"))
INK, BLUE, LB, GREY, ORG, GRN = "#1f2933", "#08519c", "#6baed6", "#9a9a9a", "#e6550d", "#31a354"
plt.rcParams.update({"font.size": 8.5, "font.family": "serif", "axes.spines.top": False, "axes.spines.right": False})


def key(s):
    s = unicodedata.normalize("NFKD", s).encode("ascii", "ignore").decode().lower().replace("&", "and")
    return " ".join(s.replace("-", " ").split())


SP_K = {key(k): k for k in SP}
SM_K = {key(k): k for k in SM}


def box(ax, x, y, w, h, text, fc="#eef3f9", ec=BLUE, fs=8, bold=False):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.02,rounding_size=0.05", fc=fc, ec=ec, lw=1.0))
    ax.text(x + w / 2, y + h / 2, text, ha="center", va="center", fontsize=fs, color=INK, fontweight="bold" if bold else "normal", wrap=True)


def arrow(ax, x1, y1, x2, y2):
    ax.add_patch(FancyArrowPatch((x1, y1), (x2, y2), arrowstyle="-|>", mutation_scale=9, lw=1.0, color=INK))


def fig_design(path=FIG / "X1_study_design.png"):
    fig, ax = plt.subplots(figsize=(7.2, 2.7)); ax.set_xlim(0, 10); ax.set_ylim(-0.25, 3.4); ax.axis("off")
    box(ax, 0.1, 1.2, 1.9, 1.0, "District crop area\n2001-2014\n(602 districts)")
    box(ax, 0.1, 0.0, 1.9, 0.9, "NASA POWER\nclimate normals", fc="#f4f4f4", ec=GREY)
    box(ax, 2.5, 2.2, 2.2, 0.9, "Label: crop grown\n(area share \u2265 0.5%)", fc="#fff3e6", ec=ORG)
    box(ax, 2.5, 0.9, 2.2, 1.1, "Priors scored per\ndistrict and crop:\nFAO-style \u00b7 pooled \u00b7\nstate \u00b7 placebo", fc="#eef3f9")
    box(ax, 2.5, 0.0, 2.2, 0.7, "Baselines: prevalence,\nlogistic, random forest", fc="#eaf6ee", ec=GRN, fs=7.5)
    box(ax, 5.3, 1.9, 2.1, 1.2, "Test 1\nAcross crops in a\ndistrict (AUC)", fc="#fff", bold=True)
    box(ax, 5.3, 0.3, 2.1, 1.2, "Test 2\nOne crop in a state:\nwhich districts? (AUC)", fc="#fff", bold=True)
    box(ax, 7.9, 1.9, 2.0, 1.2, "Folds: random,\nspatial blocks,\nout of time, ICRISAT", fc="#f4f4f4", ec=GREY)
    box(ax, 7.9, 0.3, 2.0, 1.2, "Paired bootstrap\nintervals over\ndistricts", fc="#f4f4f4", ec=GREY)
    for a in [(2.0, 1.7, 2.5, 2.6), (2.0, 1.5, 2.5, 1.5), (2.0, 0.45, 2.5, 1.2), (4.7, 2.6, 5.3, 2.5), (4.7, 1.4, 5.3, 1.0), (7.4, 2.5, 7.9, 2.5), (7.4, 0.9, 7.9, 0.9)]:
        arrow(ax, *a)
    ax.set_title("Study design: two tests, four validation protocols", fontsize=9.5)
    fig.tight_layout(); fig.savefig(path, dpi=200); plt.close(fig)


def fig_ladder(R, path=FIG / "X2_ladder.png"):
    a = R["across_crops_auc"]
    rows = [("FAO-style thresholds", a["FAO"], GREY), ("Shuffled-state placebo", a["shuffled_state"], "#cccccc"), ("Pooled observed envelope", a["pooled_observed"], LB), ("State envelope", a["state_matrix"], BLUE),
            ("Logistic, climate only", a["logistic_climate"], GRN), ("Random forest, climate only", a["forest_climate"], "#006d2c"), ("Crop's share of state land", a["practice_only"], ORG), ("Random forest + state", a["forest_state"], "#7f2704")]
    rows.sort(key=lambda r: r[1][ "mean"] if isinstance(r[1], dict) else r[1])
    fig, ax = plt.subplots(figsize=(6.4, 3.1))
    for i, (n, v, c) in enumerate(rows):
        m, lo, hi = v["mean"], v["ci95"][0], v["ci95"][1]
        ax.hlines(i, 0.5, m, color=c, lw=2.2); ax.errorbar(m, i, xerr=[[m - lo], [hi - m]], fmt="o", color=c, ms=6, capsize=2)
        ax.text(m + 0.012, i + 0.28, f"{m:.3f}", fontsize=7.5, color=INK)
    ax.set_yticks(range(len(rows))); ax.set_yticklabels([r[0] for r in rows]); ax.axvline(0.5, color="k", lw=0.6, ls=":"); ax.set_xlim(0.45, 1.0)
    ax.annotate("local prevalence alone\nis already near the top", xy=(a["practice_only"]["mean"], [r[0] for r in rows].index("Crop's share of state land")), xytext=(0.62, 6.1), fontsize=7.5, arrowprops=dict(arrowstyle="->", lw=0.7))
    ax.set_xlabel("mean per-district AUC across crops (random held-out districts; chance = 0.5)"); fig.tight_layout(); fig.savefig(path, dpi=200); plt.close(fig)


def fig_maps(path=FIG / "X3_prevalence_maps.png", crops=("rice", "wheat", "cotton")):
    st = PL["states"]; ds = PL["districts"]
    lat = np.array([d[2] for d in ds]); lon = np.array([d[3] for d in ds])
    fig, axs = plt.subplots(1, len(crops), figsize=(7.2, 2.9)); hit = 0
    for ax, c in zip(axs, crops):
        v = []
        for d in ds:
            k = SP_K.get(key(st[d[1]])); v.append(SP[k].get(c, 0.0) if k else np.nan); hit += k is not None
        v = np.array(v); ok = ~np.isnan(v)
        ax.scatter(lon[~ok], lat[~ok], s=5, c="#dddddd", lw=0)
        sc = ax.scatter(lon[ok], lat[ok], s=7, c=v[ok], cmap="YlGnBu", vmin=0, vmax=max(40, np.nanpercentile(v, 95)), lw=0)
        ax.set_title(c.capitalize(), fontsize=9); ax.set_xlim(67, 98); ax.set_ylim(6, 37); ax.set_aspect(1.0); ax.axis("off")
        cb = fig.colorbar(sc, ax=ax, fraction=0.045, pad=0.01); cb.ax.tick_params(labelsize=6.5)
    fig.suptitle("Share (%) of the state's cropped land under each crop, drawn at district centroids", fontsize=8.8, y=0.98)
    fig.tight_layout(); fig.savefig(path, dpi=200); plt.close(fig)
    return hit


def fig_trapezoid(path=FIG / "X4_trapezoid.png"):
    fig, ax = plt.subplots(figsize=(4.9, 2.5)); xs = [0, 1, 2.2, 3.4, 4.6, 5.6]; ys = [0, 0, 1, 1, 0, 0]
    ax.plot(xs, ys, color=BLUE, lw=2); ax.fill_between(xs, ys, color=LB, alpha=0.35)
    for x, l in [(1, "minimum"), (2.2, "optimum low"), (3.4, "optimum high"), (4.6, "maximum")]:
        ax.plot([x, x], [0, 1.0 if l.startswith("opt") else 0], color=GREY, lw=0.6, ls=":"); ax.text(x, -0.14, l, ha="center", fontsize=7.5)
    ax.text(2.8, 0.45, "score = 1\n(inside optimum)", ha="center", fontsize=7.5); ax.text(1.55, 0.3, "ramps\nup", fontsize=7, ha="center", rotation=0); ax.text(4.0, 0.3, "ramps\ndown", fontsize=7, ha="center")
    ax.set_ylim(-0.3, 1.2); ax.set_xlim(0, 5.6); ax.set_yticks([0, 1]); ax.set_xticks([]); ax.set_ylabel("suitability score")
    ax.set_xlabel("temperature or rainfall", labelpad=14); ax.set_title("A four-parameter envelope as a score", fontsize=9)
    fig.tight_layout(); fig.savefig(path, dpi=200); plt.close(fig)


def fig_envelopes(crop="rice", var="rainfall", unit="mm", states=("Punjab", "West Bengal", "Tamil Nadu", "Odisha", "Karnataka", "Uttar Pradesh", "Assam"), path=FIG / "X5_envelopes.png", title=None):
    nat = ENG["envelopes"][crop][var]; rows = [("National table (app)", nat, GREY)]; used = []
    for s in states:
        k = SM_K.get(key(s))
        if k and crop in SM[k]:
            rows.append((f"{k}  (n={SM[k][crop]['n']})", SM[k][crop][var], BLUE)); used.append(k)
    fig, ax = plt.subplots(figsize=(6.2, 0.45 * len(rows) + 1.1))
    for i, (n, e, c) in enumerate(rows[::-1]):
        ax.hlines(i, e[0], e[3], color=c, lw=3, alpha=0.35); ax.hlines(i, e[1], e[2], color=c, lw=8)
    ax.set_yticks(range(len(rows))); ax.set_yticklabels([r[0] for r in rows[::-1]], fontsize=7.8)
    ax.axvspan(nat[1], nat[2], color=GREY, alpha=0.1)
    ax.set_xlabel(f"{var} ({unit})")
    ax.set_title(title or f"{crop.capitalize()} {var}: national table vs state envelopes", fontsize=9)
    fig.tight_layout(); fig.savefig(path, dpi=200); plt.close(fig); return used


def fig_shrink(path=FIG / "X6_shrinkage_weight.png"):
    n = np.arange(0, 81); fig, ax = plt.subplots(1, 2, figsize=(7.0, 2.7))
    for K, c in [(5, "#9ecae1"), (10, LB), (20, BLUE), (50, "#08306b")]:
        ax[0].plot(n, n / (n + K), color=c, lw=1.6, label=f"K = {K}")
    ax[0].axvline(5, color=GREY, ls=":", lw=0.8); ax[0].text(5.5, 0.04, "\u2265 5 districts\nrequired", fontsize=7, color=INK)
    ax[0].set_xlabel("districts in the state that grow the crop (n)"); ax[0].set_ylabel("weight on the state's own estimate"); ax[0].legend(fontsize=7, frameon=False); ax[0].set_title("w = n / (n + K)", fontsize=9)
    counts = sorted(((k, len(v)) for k, v in SM.items() if v), key=lambda t: t[1], reverse=True)[:14]
    ax[1].barh([c[0] for c in counts][::-1], [c[1] for c in counts][::-1], color=BLUE); ax[1].set_xlabel("crops with a state envelope"); ax[1].tick_params(axis="y", labelsize=7); ax[1].set_title("Coverage (top 14 states)", fontsize=9)
    fig.tight_layout(); fig.savefig(path, dpi=200); plt.close(fig)


def fig_flow(path=FIG / "X7_method_flow.png"):
    fig, ax = plt.subplots(figsize=(7.0, 2.2)); ax.set_xlim(0, 10); ax.set_ylim(0, 2.4); ax.axis("off")
    box(ax, 0.1, 0.9, 2.0, 1.0, "FAO-style table\n(fallback)", fc="#f4f4f4", ec=GREY)
    box(ax, 2.6, 0.9, 2.2, 1.0, "Pooled observed\nenvelope (all India,\narea-weighted 5/25/75/95%)")
    box(ax, 5.3, 0.9, 2.2, 1.0, "State envelope\nwith w = n/(n+K)\n(n \u2265 5, K = 20)", bold=True)
    box(ax, 8.0, 0.9, 1.9, 1.0, "Score: trapezoid\nof season temp.\nand rainfall", fc="#eaf6ee", ec=GRN)
    for a in [(2.1, 1.4, 2.6, 1.4), (4.8, 1.4, 5.3, 1.4), (7.5, 1.4, 8.0, 1.4)]:
        arrow(ax, *a)
    ax.text(5.0, 0.35, "state estimate = w \u00b7 (state percentiles) + (1 \u2212 w) \u00b7 (pooled percentiles); fewer than 5 districts: pooled only", ha="center", fontsize=7.8, color=INK)
    fig.tight_layout(); fig.savefig(path, dpi=200); plt.close(fig)


def fig_yield(YLD, path=FIG / "X8_yield_corr.png"):
    m = YLD["mean"]; items = [("FAO-style", m["FAO"], GREY), ("Pooled observed", m["pooled_observed"], LB), ("State envelope", m["state_matrix (fit only)"], BLUE), ("Logistic, climate", m["logistic_pooled (rival)"], GRN)]
    fig, ax = plt.subplots(figsize=(4.8, 2.4))
    ax.bar([i[0] for i in items], [i[1] for i in items], color=[i[2] for i in items]); ax.axhline(0, color="k", lw=0.6)
    for x, i in enumerate(items):
        ax.text(x, i[1] + (0.004 if i[1] >= 0 else -0.012), f"{i[1]:.3f}", ha="center", fontsize=7.5)
    ax.set_ylabel("Spearman \u03c1 with district yield"); ax.set_title("Score vs yield among growing districts (24 crops)", fontsize=9)
    ax.tick_params(axis="x", labelsize=7.5); fig.tight_layout(); fig.savefig(path, dpi=200); plt.close(fig)

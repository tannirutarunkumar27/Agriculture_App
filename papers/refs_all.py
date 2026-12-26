"""Verified reference strings. Crossref-fetched entries (refs_crossref.json) are cleaned; proposal references use the corrected entries from reports/State crop papers literature check.md."""
import json, re
_c = json.load(open(__file__.replace("refs_all.py", "refs_crossref.json")))["entries"]
def clean(s):
    s = re.sub(r"\s+", " ", s).replace(',",', ',"').replace('," *', '," *').replace(",\", *", "\" *")
    s = s.replace(".,\"", ",\"").replace(",\" *", ",\" *")
    s = re.sub(r"\.?,\"\s*,", ',"', s)
    return s.strip()
REFS = {k: clean(v["ieee"]) for k, v in _c.items()}
# fixes where Crossref online year differs from print, or markup leaked into the title
REFS["lobo08"] = 'J. M. Lobo, A. Jiménez-Valverde, and R. Real, "AUC: A misleading measure of the performance of predictive distribution models," *Glob. Ecol. Biogeogr.*, vol. 17, no. 2, pp. 145-151, 2008, doi: 10.1111/j.1466-8238.2007.00358.x.'
REFS["jv12"] = 'A. Jiménez-Valverde, "Insights into the area under the receiver operating characteristic curve (AUC) as a discrimination measure in species distribution modelling," *Glob. Ecol. Biogeogr.*, vol. 21, no. 4, pp. 498-507, 2012, doi: 10.1111/j.1466-8238.2011.00683.x.'
REFS["allouche06"] = 'O. Allouche, A. Tsoar, and R. Kadmon, "Assessing the accuracy of species distribution models: Prevalence, kappa and the true skill statistic (TSS)," *J. Appl. Ecol.*, vol. 43, no. 6, pp. 1223-1232, 2006, doi: 10.1111/j.1365-2664.2006.01214.x.'
REFS["leroy18"] = 'B. Leroy et al., "Without quality presence-absence data, discrimination metrics such as TSS can be misleading measures of model performance," *J. Biogeogr.*, vol. 45, no. 9, pp. 1994-2002, 2018, doi: 10.1111/jbi.13402.'
REFS["valavi19"] = 'R. Valavi, J. Elith, J. J. Lahoz-Monfort, and G. Guillera-Arroita, "blockCV: An R package for generating spatially or environmentally separated folds for k-fold cross-validation of species distribution models," *Methods Ecol. Evol.*, vol. 10, no. 2, pp. 225-232, 2019, doi: 10.1111/2041-210X.13107.'
REFS["roberts17"] = 'D. R. Roberts et al., "Cross-validation strategies for data with temporal, spatial, hierarchical, or phylogenetic structure," *Ecography*, vol. 40, no. 8, pp. 913-929, 2017, doi: 10.1111/ecog.02881.'
REFS["dld21"] = 'N. Swamikannu et al., "District Level Data (DLD) and Dashboard for Agriculture and Allied-sectors in India," V1, ICRISAT Dataverse, 2021, doi: 10.21421/D2/XFB1BZ.'
REFS["shc26"] = 'K. Gupta and V. Sisaudia, "india-shc-quality-assessment," v1.0.0, Zenodo, 2026, doi: 10.5281/zenodo.24269013.'
for k in ("yadav26", "fh79", "em73", "drs05", "buhlmann67", "prity24", "mah24", "imlapc22", "moller21", "rv13", "jahanshiri20", "heikonen25", "kummu21", "sloat20", "fourcade18", "beale08", "bahn07", "ploton20", "koldas25", "sofaer19"):
    REFS[k] = clean(REFS[k])
# corrected proposal references (verified)
REFS.update({
 "sam25": 'S. Sam and S. M. D\'Abreo, "Crop recommendation with machine learning: Leveraging environmental and economic factors for optimal crop selection," arXiv:2505.21201, 2025, doi: 10.48550/arXiv.2505.21201.',
 "karpatne17": 'A. Karpatne et al., "Theory-guided data science: A new paradigm for scientific discovery from data," *IEEE Trans. Knowl. Data Eng.*, vol. 29, no. 10, pp. 2318-2331, Oct. 2017, doi: 10.1109/TKDE.2017.2720168.',
 "zaffran23": 'M. Zaffran, A. Dieuleveut, J. Josse, and Y. Romano, "Conformal prediction with missing values," in *Proc. 40th Int. Conf. Mach. Learn.*, PMLR 202, 2023, pp. 40578-40604, arXiv:2306.02732.',
 "athey26": 'S. Athey, S. Cole, S. Nath, and J. Zhu, "Targeting, personalization, and engagement in an agricultural advisory service," NBER Working Paper 34951, Mar. 2026, doi: 10.3386/w34951.',
 "wheat20": 'arXiv:2011.01498 (wheat yield study across seven Indian states; add title and authors from the arXiv page before submission).',
 "nasapower": 'NASA Langley Research Center, "POWER Project: Prediction of Worldwide Energy Resources," data accessed Dec. 2026 [Online]. Available: https://power.larc.nasa.gov (use the exact Reference and Data Reference lines and version string from the POWER referencing guide).',
 "ecocrop": 'FAO, "The Ecocrop database," FAO, Rome, 2000 (add URL, version and access date after opening the Ecocrop page).',
})

// In-browser port of cropdss/advisor.py (engine "advisor-0.3"), so new advice works with no server and no network.
// It must give the same tiers, scores, reasons and order as the Python engine; tests/test_engine_js_parity.py checks that on golden vectors.
// Data: a JSON object { crops, features, envelopes: {crop: {feature: [vmin, opt_lo, opt_hi, vmax]}}, soil_rules, seasons, family, legumes, factors }.
// The envelope numbers come from FAO EcoCrop (redistribution licence unresolved), so the data file is generated at build time and not committed.

export const ENGINE_VERSION = "advisor-0.3";
export const TIERS = ["good", "marginal", "unfit"];
const GOOD_MARGIN = 0.5;
export const SOIL_CLASSES = { texture: ["light", "medium", "heavy"], drainage: ["poor", "good", "excessive"], salinity: ["low", "medium", "high"] };
const SOIL_MARGIN = { optimal: 1.0, tolerated: 0.25, outside: 0.0 };
export const NUTRIENT_LIMITS = { n: [280.0, 560.0], p: [10.0, 25.0], k: [108.0, 280.0] };   // UNVERIFIED placeholders, status only (see advisor.py)
const NUTRIENT_MAX = { n: 2000.0, p: 500.0, k: 3000.0 };
export const LIMITS = { temperature: [-10.0, 50.0], ph: [3.0, 11.0], rainfall: [0.0, 12000.0] };   // physical limits: reject, never clip (same as the API)
const FEATURE_FACTOR = { temperature: "temperature", ph: "soil pH", rainfall: "rainfall" };

export const factorId = (name) => name.toLowerCase().replace(/[^a-z0-9]+/g, "_").replace(/^_+|_+$/g, "");
export const nutrientClass = (name, v) => { const [lo, hi] = NUTRIENT_LIMITS[name]; return v < lo ? "low" : v <= hi ? "medium" : "high"; };

export function trapezoid(v, vmin, optLo, optHi, vmax) {
  if (!(v >= vmin && v <= vmax)) return 0.0;
  if (v >= optLo && v <= optHi) return 1.0;
  if (v < optLo) return optLo > vmin ? (v - vmin) / (optLo - vmin) : 1.0;
  return vmax > optHi ? (vmax - v) / (vmax - optHi) : 1.0;
}

function intervalMargins(lo, hi, e) {
  const [vmin, optLo, optHi, vmax] = e;
  const a = trapezoid(lo, vmin, optLo, optHi, vmax), b = trapezoid(hi, vmin, optLo, optHi, vmax);
  let worst = Math.min(a, b), best = Math.max(a, b);
  if (lo <= optHi && hi >= optLo) best = 1.0;
  return [worst, best];
}

const asInterval = (v) => {
  if (typeof v === "number") return [v, v];
  const lo = Number(v.lo ?? v[0]), hi = Number(v.hi ?? v[1]);
  if (lo > hi) throw new Error("interval lower bound above upper bound");
  return [lo, hi];
};

const reason = (code, extra = {}) => ({ code, feature: null, given: null, optimum: null, tolerance: null, value: null, classes: null, ...extra });

export class Advisor {
  constructor(data, { minFeatures = 2, manyFit = 10 } = {}) {
    this.d = data;
    this.crops = data.crops;
    this.features = data.features;
    this.seasons = data.seasons || {};
    this.family = data.family || {};
    this.legumes = new Set(data.legumes || []);
    this.soil = data.soil_rules || {};
    this.factors = data.factors;
    this.minFeatures = minFeatures; this.manyFit = manyFit;
  }

  /** Same request shape as POST /api/v1/advice; throws Error with a message on invalid input (the UI never sends one). */
  advise(req) {
    for (const [f, [lo, hi]] of Object.entries(LIMITS)) {
      if (req[f] == null) continue;
      const [a, b] = asInterval(req[f]);
      if (!Number.isFinite(a) || !Number.isFinite(b) || a < lo || b > hi) throw new Error(`${f} outside the allowed range ${lo}..${hi}`);
    }
    const irrigation = req.irrigation ?? null, season = req.season ?? null, prev = req.previous_crop ?? null;
    if (irrigation !== null && !["irrigated", "rainfed"].includes(irrigation)) throw new Error("irrigation must be 'irrigated', 'rainfed' or null");
    if (prev !== null && !this.crops.includes(prev)) throw new Error("unknown previous_crop");
    const nut = {};
    for (const k of ["n", "p", "k"]) {
      const v = req[`${k}_kg_ha`];
      if (v == null) continue;
      if (typeof v !== "number" || !Number.isFinite(v) || v < 0 || v > NUTRIENT_MAX[k]) throw new Error(`nutrient ${k} out of range`);
      nut[k] = { value: v, class: nutrientClass(k, v) };
    }
    let soilGiven = {};
    for (const f of Object.keys(SOIL_CLASSES)) {
      const v = req[f];
      if (v == null) continue;
      if (!SOIL_CLASSES[f].includes(v)) throw new Error(`soil ${f} must be one of ${SOIL_CLASSES[f]}`);
      soilGiven[f] = v;
    }
    if (Object.keys(soilGiven).length && !Object.keys(this.soil).length) soilGiven = {};
    const given = {};
    for (const f of this.features) if (req[f] != null) given[f] = asInterval(req[f]);
    const usedNames = new Set(Object.keys(given).map((f) => FEATURE_FACTOR[f]));
    if (season !== null && Object.keys(this.seasons).length) usedNames.add("season / sowing window");
    if (prev !== null && Object.keys(this.family).length) usedNames.add("previous crop / rotation");
    if (irrigation !== null) usedNames.add("irrigation / water availability");
    if (Object.keys(soilGiven).length) usedNames.add("soil texture / organic carbon / salinity");
    if (Object.keys(nut).length === 3) usedNames.add("soil N, P, K");
    const used = this.factors.filter((k) => usedNames.has(k)).map(factorId);
    const missing = this.factors.filter((k) => !usedNames.has(k)).map(factorId);
    const base = { validated: false, engine_version: ENGINE_VERSION, factors_used: used, factors_missing: missing, nutrients: nut };
    if (Object.keys(given).length + Object.keys(soilGiven).length < this.minFeatures)
      return { ...base, abstained: true, abstain_reason: "insufficient_info", advice: [], notices: ["not_validated"] };
    const advice = this.crops.map((c) => this.one(c, given, season, irrigation, prev, soilGiven));
    const order = { good: 0, marginal: 1, unfit: 2 };
    advice.sort((x, y) => order[x.tier] - order[y.tier] || (-(x.score ?? -1)) - (-(y.score ?? -1)) || (x.crop < y.crop ? -1 : x.crop > y.crop ? 1 : 0));
    const notices = ["not_validated"];
    if (advice.filter((a) => a.tier === "good").length > this.manyFit) notices.push("many_fit");
    if (!advice.some((a) => a.tier === "good")) notices.push("none_fit");
    return { ...base, abstained: false, abstain_reason: null, advice, notices };
  }

  one(crop, given, season, irrigation, prev, soilGiven) {
    const reasons = [], notes = [], worsts = [];
    let unfit = false;
    for (const [feat, [lo, hi]] of Object.entries(given)) {
      const e = (this.d.envelopes[crop] || {})[feat];
      if (!e) continue;
      const [worst, best] = intervalMargins(lo, hi, e);
      const ctx = { feature: feat, given: [lo, hi], optimum: [e[1], e[2]], tolerance: [e[0], e[3]] };
      const below = (lo + hi) / 2 < e[1];
      if (feat === "rainfall" && irrigation === "irrigated" && below) {
        if (worst < GOOD_MARGIN) notes.push(reason("rainfall_low_irrigated_ok", ctx));
        continue;
      }
      worsts.push(worst);
      if (best <= 0.0) { reasons.push(reason(`${feat}_${below ? "low" : "high"}`, ctx)); unfit = true; }
      else if (worst < GOOD_MARGIN) reasons.push(reason(`${feat}_${below ? "low" : "high"}`, ctx));
    }
    for (const [feat, val] of Object.entries(soilGiven)) {
      const rule = (this.soil[crop] || {})[feat];
      if (!rule) continue;
      if (rule.optimal.includes(val)) worsts.push(SOIL_MARGIN.optimal);
      else if (rule.tolerated.includes(val)) { worsts.push(SOIL_MARGIN.tolerated); reasons.push(reason(`${feat}_marginal`, { feature: feat, value: val, classes: [...rule.optimal] })); }
      else { worsts.push(SOIL_MARGIN.outside); reasons.push(reason(`${feat}_off`, { feature: feat, value: val, classes: [...rule.optimal] })); unfit = true; }
    }
    let tier = unfit ? "unfit" : reasons.length ? "marginal" : "good";
    if (season !== null && this.seasons[crop] && !this.seasons[crop].includes(season)) { reasons.push(reason("season_off")); if (tier === "good") tier = "marginal"; }
    if (prev !== null && Object.keys(this.family).length) {
      if (this.legumes.has(prev) && !this.legumes.has(crop)) notes.push(reason("after_legume"));
      else if (this.family[crop] != null && this.family[crop] === this.family[prev]) notes.push(reason("same_family"));
    }
    return { crop, tier, score: worsts.length ? Math.min(...worsts) : null, reasons, notes };
  }
}

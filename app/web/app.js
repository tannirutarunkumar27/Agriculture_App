import { I18n, LANGS } from "./i18n.js";
import { speak, stopSpeaking, voiceAvailable, voicesReady } from "./speech.js";
import { getLang, setLang, saveLast, loadLast } from "./offline.js";
import { Advisor } from "./engine.js";

const i18n = new I18n();
const root = document.getElementById("app");
const banner = document.getElementById("banner");
let CLASSES = null;
let LOCAL = null;          // in-browser engine (engine.js + engine-data.json): advice without a server or network; null if the data file is absent
const state = { screen: "lang", step: 0, ans: {}, result: null, offlineResult: false };
let SPEECH = () => "";       // what the speaker button in the header reads on the current screen (same place on every screen)

const CROP_ICON = {
  rice: "🌾", maize: "🌽", chickpea: "🫘", kidneybeans: "🫘", pigeonpeas: "🫛", mothbeans: "🫛", mungbean: "🫛", blackgram: "🫘", lentil: "🫘", pomegranate: "\uE0C4", banana: "🍌", mango: "🥭",
  grapes: "🍇", watermelon: "🍉", muskmelon: "🍈", apple: "🍎", orange: "🍊", papaya: "🍈", coconut: "🥥", cotton: "☁️", jute: "🌿", coffee: "\uE0C6", wheat: "🌾", sugarcane: "🎋",
  groundnut: "🥜", soybean: "🫛", sorghum: "🌾", pearlmillet: "🌾", fingermillet: "🌾", sunflower: "🌻", potato: "🥔", sesame: "⚪", castor: "🌿", eggplant: "🍆", okra: "🌿", onion: "🧅",
};
const STEPS = [
  { id: "season", q: "q_season", opts: [["kharif", "🌧️", "season_kharif"], ["rabi", "❄️", "season_rabi"], ["zaid", "☀️", "season_zaid"]] },
  { id: "irrigation", q: "q_irrigation", opts: [["irrigated", "💧", "irr_irrigated"], ["rainfed", "🌦️", "irr_rainfed"]] },
  { id: "ph", q: "q_ph", swatch: { acidic: "#e08a2e", neutral: "#4caf50", alkaline: "#5b6bd6" }, opts: [["acidic", "", "ph_acidic"], ["neutral", "", "ph_neutral"], ["alkaline", "", "ph_alkaline"]], card: true },
  { id: "rainfall", q: "q_rain", opts: [["low", "💧", "rain_low"], ["medium", "🌦️", "rain_medium"], ["high", "🌧️", "rain_high"], ["vhigh", "🌊", "rain_vhigh"]] },
  { id: "temperature", q: "q_temp", opts: [["cool", "🧥", "temp_cool"], ["warm", "🌤️", "temp_warm"], ["hot", "🔥", "temp_hot"]] },
  { id: "texture", q: "q_texture", opts: [["light", "🏖️", "texture_light"], ["medium", "🟤", "texture_medium"], ["heavy", "🧱", "texture_heavy"]] },
  { id: "drainage", q: "q_drain", opts: [["poor", "🌊", "drain_poor"], ["good", "💧", "drain_good"], ["excessive", "🏜️", "drain_excessive"]] },
  { id: "salinity", q: "q_salt", opts: [["low", "✅", "salt_low"], ["medium", "🧂", "salt_medium"], ["high", "⚠️", "salt_high"]] },
  { id: "npk", q: "q_npk", opts: [], numeric: [["n", "npk_n", 2000], ["p", "npk_p", 500], ["k", "npk_k", 3000]] },
  { id: "previous", q: "q_prev", crops: true },
];

// ------------------------------------------------------------------ tiny DOM helper (text is always set with textContent)
function h(tag, attrs = {}, ...kids) {
  const el = document.createElement(tag);
  for (const [k, v] of Object.entries(attrs || {})) {
    if (v === false || v == null) continue;
    if (k === "class") el.className = v;
    else if (k.startsWith("on")) el.addEventListener(k.slice(2), v);
    else if (k === "style") el.setAttribute("style", v);
    else el.setAttribute(k, v === true ? "" : v);
  }
  for (const kid of kids.flat()) if (kid != null && kid !== false) el.append(kid.nodeType ? kid : document.createTextNode(String(kid)));
  return el;
}
const t = (k, p) => i18n.t(k, p);
// Icons are OpenMoji SVGs (CC BY-SA 4.0) copied by scripts/vendor_ui_assets.py, named by code point, so every phone shows the same picture.
const hex = (e) => [...e].filter((c) => c !== "\uFE0F").map((c) => c.codePointAt(0).toString(16).toUpperCase()).join("-");
const ico = (e, cls = "ico") => h("img", { class: cls, src: `icons/om/${hex(e)}.svg`, alt: "", "aria-hidden": "true", width: 48, height: 48, decoding: "async" });
const LANG_GLYPH = { en: "Aa", hi: "हि", te: "తె", ta: "த", kn: "ಕ", ml: "മ", bn: "বা", mr: "म", gu: "ગુ", pa: "ਪੰ", or: "ଓ", as: "অ" };
const fmt = (n) => (Number.isInteger(n) ? String(n) : (Math.round(n * 10) / 10).toString());

function show(...nodes) {
  stopSpeaking();
  root.replaceChildren(...nodes);
  document.querySelectorAll(".bar").forEach((b) => b.remove());
  root.focus({ preventScroll: true });
  window.scrollTo(0, 0);
}
function bar(...btns) { document.body.append(h("div", { class: "bar" }, ...btns)); }
function setBanner(msg) { banner.hidden = !msg; banner.textContent = msg || ""; }


function header() {
  const cur = LANGS.find(([c]) => c === i18n.code)?.[1] || "English";
  return h("header", { class: "head" },
    h("button", { class: "chip", type: "button", onclick: () => { state.screen = "lang"; render(); } }, h("span", { class: "glyph", lang: i18n.code }, LANG_GLYPH[i18n.code] || "Aa"), cur),
    h("button", { class: "chip speak", type: "button", "aria-label": t("listen"), onclick: () => {
      if (!speak(SPEECH(), i18n.bcp47)) setBanner(t("voice_missing")), setTimeout(() => setBanner(navigator.onLine ? "" : t("offline_banner")), 4000);
    } }, ico("🔊", "ico sm"), t("listen")),
    i18n.isDraft ? h("p", { class: "draft" }, t("draft_badge")) : null);
}
const privacyLine = () => h("p", { class: "aside" }, ico("🔒", "ico xs"), t(LOCAL ? "privacy_local" : "privacy_server"));

// ------------------------------------------------------------------ screens
function renderLang() {
  show(h("div", { class: "masthead" }, h("div", { class: "hero", role: "img", "aria-label": "Fields seen from above" }), h("div", { class: "brand" }, ico("🌾", "ico lg"), h("h1", {}, "Crop Advisor")), h("p", {}, "Choose your language"), h("p", { lang: "hi" }, "अपनी भाषा चुनें")),
    h("div", { class: "langs" }, LANGS.map(([code, name]) => h("button", { class: "lang", type: "button", lang: code, onclick: async () => {
      await i18n.use(code); setLang(code); state.screen = "step"; state.step = 0; render();
    } }, h("span", { class: "glyph", "aria-hidden": "true" }, LANG_GLYPH[code]), h("span", { class: "name" }, name)))),
    h("p", { class: "credits" }, "Icons: OpenMoji (CC BY-SA 4.0). Lettering: Baloo by Ek Type (SIL OFL)."));
}

function stepNode(s) {
  const total = STEPS.length;
  const kids = [header(),
    h("ol", { class: "pips", role: "progressbar", "aria-valuemin": 1, "aria-valuemax": total, "aria-valuenow": state.step + 1, "aria-label": t("step_of", { n: state.step + 1, total }) },
      STEPS.map((_, i) => h("li", { class: i < state.step ? "done" : i === state.step ? "now" : "" }))),
    h("p", { class: "stepno" }, t("step_of", { n: state.step + 1, total })), h("h1", { class: "q" }, t(s.q))];
  if (state.step === 0) kids.push(h("p", { class: "lede" }, t("tagline")));
  const sel = state.ans[s.id];
  const pick = (v) => { state.ans[s.id] = state.ans[s.id] === v ? undefined : v; if (s.id === "ph") delete state.ans.phCard; render(); };
  if (s.crops) {
    const ids = Object.keys(i18n.en.crops);
    kids.push(h("div", { class: "grid tiles" }, [h("button", { class: "opt tile", type: "button", "aria-pressed": sel == null ? "true" : "false", onclick: () => { state.ans.previous = undefined; render(); } }, ico("❔"), h("span", { class: "lbl" }, t("prev_none"))),
      ...ids.map((id) => h("button", { class: "opt tile", type: "button", "aria-pressed": sel === id ? "true" : "false", onclick: () => pick(id) }, ico(CROP_ICON[id] || "🌱"), h("span", { class: "lbl" }, i18n.crop(id))))]));
  } else if (s.opts.length) {
    kids.push(h("div", { class: "grid one" }, s.opts.map(([v, icon, key]) => h("button", { class: "opt", type: "button", "aria-pressed": sel === v ? "true" : "false", onclick: () => pick(v) },
      s.swatch ? h("span", { class: "sw", style: `background:${s.swatch[v]}` }) : ico(icon), h("span", { class: "lbl" }, t(key)), h("span", { class: "tick", "aria-hidden": "true" })))));
  }
  if (s.numeric) {
    state.ans.nutr = state.ans.nutr || {};
    for (const [k, key, max] of s.numeric) {
      kids.push(h("label", { class: "field" }, h("span", {}, t(key)), h("input", { type: "number", inputmode: "decimal", min: 0, max, step: "any", value: state.ans.nutr[k] ?? "", "aria-label": t(key),
        oninput: (e) => {
          const x = parseFloat(e.target.value); state.ans.nutr[k] = Number.isFinite(x) && x >= 0 && x <= max ? x : undefined;
          const b = document.querySelector(".bar .primary"); if (b) b.textContent = Object.values(state.ans.nutr).some((v) => v !== undefined) ? t("next") : t("skip");
        } })));
    }
  }
  if (s.card) {
    const [lo, hi] = CLASSES.ph_card_range;
    kids.push(h("label", { class: "field" }, ico("🧾", "ico sm"), h("span", {}, t("ph_card")), h("input", { type: "number", inputmode: "decimal", min: lo, max: hi, step: "0.1", value: state.ans.phCard ?? "", "aria-label": t("ph_card"),
      oninput: (e) => {
        const x = parseFloat(e.target.value); state.ans.phCard = Number.isFinite(x) && x >= lo && x <= hi ? x : undefined;
        if (state.ans.phCard !== undefined) state.ans.ph = undefined;
        const b = document.querySelector(".bar .primary"); if (b) b.textContent = state.ans.phCard !== undefined || state.ans.ph ? t("next") : t("skip");
      } })));
  }
  SPEECH = () => [t(s.q), ...(s.opts || []).map((o) => t(o[2]))].join(". ");
  if (state.step === 0) {
    kids.push(privacyLine());
    if (!window.matchMedia("(display-mode: standalone)").matches) kids.push(h("p", { class: "aside" }, ico("📲", "ico xs"), t("install_hint")));
  }
  return kids;
}

function renderStep() {
  const s = STEPS[state.step];
  show(...stepNode(s));
  const answered = state.ans[s.id] !== undefined || (s.id === "ph" && state.ans.phCard !== undefined) || (s.id === "npk" && Object.values(state.ans.nutr || {}).some((v) => v !== undefined));
  const last = state.step === STEPS.length - 1;
  bar(state.step > 0 ? h("button", { class: "btn", type: "button", onclick: () => { state.step--; render(); } }, t("back")) : null,
    h("button", { class: "btn primary", type: "button", onclick: () => { if (last) submit(); else { state.step++; render(); } } }, last ? t("show_crops") : answered ? t("next") : t("skip")));
}

function buildRequest() {
  const a = state.ans, req = {};
  const iv = (k, v) => { const [lo, hi] = CLASSES[k][v]; return { lo, hi }; };
  if (a.temperature) req.temperature = iv("temperature", a.temperature);
  if (a.phCard !== undefined) req.ph = a.phCard; else if (a.ph) req.ph = iv("ph", a.ph);
  if (a.rainfall) req.rainfall = iv("rainfall", a.rainfall);
  if (a.season) req.season = a.season;
  if (a.irrigation) req.irrigation = a.irrigation;
  if (a.previous) req.previous_crop = a.previous;
  for (const k of ["texture", "drainage", "salinity"]) if (a[k]) req[k] = a[k];
  for (const k of ["n", "p", "k"]) if (a.nutr && a.nutr[k] !== undefined) req[`${k}_kg_ha`] = a.nutr[k];
  return req;
}

async function adviseRemote(request) {
  const r = await fetch("api/v1/advice", { method: "POST", headers: { "content-type": "application/json" }, body: JSON.stringify(request) });
  if (!r.ok) throw new Error("http " + r.status);
  return r.json();
}

async function submit() {
  show(h("p", { class: "loading" }, ico("⏳", "ico sm"), t("loading")));
  const request = buildRequest();
  try {
    const result = LOCAL ? LOCAL.advise(request) : await adviseRemote(request);    // the phone computes the advice itself when it has the crop table
    saveLast({ request, result, lang: i18n.code, at: Date.now() });
    state.result = result; state.offlineResult = false; setBanner(""); state.screen = "result"; render();
  } catch (e) {
    const last = loadLast();
    if (last) { state.result = last.result; state.offlineResult = true; setBanner(t("offline_banner")); state.screen = "result"; render(); }
    else { setBanner(""); show(h("div", { class: "notice" }, ico("⚠️", "ico sm"), h("p", {}, t(navigator.onLine ? "error_generic" : "needs_internet")))); bar(h("button", { class: "btn primary", type: "button", onclick: () => { state.screen = "step"; render(); } }, t("back"))); }
  }
}

function reasonText(r, kind) {
  const key = `${kind}_${r.code}`;
  const o = r.optimum || [0, 0];
  const best = (r.classes || []).map((c) => t(`cls_${c}`)).join(" / ");
  return t(key, { lo: fmt(o[0]), hi: fmt(o[1]), best });
}

const TIER_MARK = { good: "✅", marginal: "⚠️", unfit: "❌" };

function answersSummary() {
  const a = state.ans, items = [];
  for (const s of STEPS) {
    if (s.crops) { if (a.previous) items.push([CROP_ICON[a.previous] || "🌱", `${t(s.q)} ${i18n.crop(a.previous)}`]); continue; }
    if (s.id === "ph" && a.phCard !== undefined) { items.push(["🧪", `pH ${fmt(a.phCard)}`]); continue; }
    if (s.numeric) { for (const [k, key] of s.numeric) if (a.nutr && a.nutr[k] !== undefined) items.push(["🧾", `${t(key)}: ${fmt(a.nutr[k])}`]); continue; }
    const o = (s.opts || []).find(([v]) => v === a[s.id]);
    if (o) items.push([o[1] || "🧪", t(o[2])]);
  }
  if (!items.length) return null;
  return h("details", { class: "fold" }, h("summary", {}, t("your_answers"), h("span", { class: "count" }, items.length)), h("ul", { class: "answers" }, items.map(([e, txt]) => h("li", {}, ico(e, "ico sm"), txt))));
}

function cropCard(a) {
  const body = [...a.reasons.map((r) => reasonText(r, "reason")), ...a.notes.map((n) => reasonText(n, "note"))];
  const name = h("span", { class: "crop" }, ico(CROP_ICON[a.crop] || "🌱"), h("b", {}, i18n.crop(a.crop)));
  return h("li", { class: `card t-${a.tier}` }, body.length ? h("details", {}, h("summary", {}, name, h("span", { class: "why" }, t("why"))), h("ul", { class: "reasons" }, body.map((x) => h("li", {}, x)))) : name);
}

function resultSpeech(res) {
  if (res.abstained) return `${t("abstain_title")}. ${t("abstain_body")}`;
  const good = res.advice.filter((a) => a.tier === "good").map((a) => i18n.crop(a.crop));
  const marg = res.advice.filter((a) => a.tier === "marginal").map((a) => i18n.crop(a.crop));
  return [t("results_title"), good.length ? `${t("tier_good")}: ${good.join(", ")}` : null, marg.length ? `${t("tier_marginal")}: ${marg.slice(0, 8).join(", ")}` : null, t("notice_not_validated")].filter(Boolean).join(". ");
}

function renderResult() {
  const res = state.result;
  const kids = [header(), h("h1", { class: "q" }, t("results_title"))];
  if (res.abstained) {
    kids.push(h("div", { class: "notice" }, ico("❔", "ico sm"), h("div", {}, h("b", {}, t("abstain_title")), h("p", {}, t("abstain_body")))));
  } else {
    for (const n of res.notices) if (n !== "not_validated") kids.push(h("div", { class: "notice" }, ico("⚠️", "ico sm"), h("p", {}, t(`notice_${n}`))));
    const nut = Object.entries(res.nutrients || {});
    if (nut.length) kids.push(h("section", { class: "notice" }, ico("🧪", "ico sm"), h("div", {}, h("b", {}, t("nutrient_title")), h("ul", {}, nut.map(([k, v]) => h("li", {}, `${t(`npk_${k}`)}: ${t(`nutrient_${v.class}`)} (${v.value})`))), h("p", { class: "aside" }, t("nutrient_note")))));
    for (const tier of ["good", "marginal", "unfit"]) {
      const list = res.advice.filter((a) => a.tier === tier);
      const title = [ico(TIER_MARK[tier], "ico mk"), h("span", {}, t(`tier_${tier}`)), h("span", { class: "count" }, list.length)];
      if (tier === "unfit") { kids.push(h("section", { class: "tier t-unfit" }, h("details", {}, h("summary", { class: "band" }, ...title), h("ul", { class: "crops" }, list.map(cropCard))))); continue; }
      kids.push(h("section", { class: `tier t-${tier}` }, h("h2", { class: "band" }, ...title), list.length ? h("ul", { class: "crops" }, list.map(cropCard)) : h("p", { class: "empty" }, t("no_crops_in_tier"))));
    }
  }
  kids.push(h("div", { class: "stamp" }, ico("⚠️", "ico sm"), h("p", {}, t("notice_not_validated"))));
  kids.push(h("details", { class: "fold" }, h("summary", {}, t("used_title"), h("span", { class: "count" }, res.factors_used.length)), h("ul", {}, res.factors_used.map((f) => h("li", {}, i18n.factor(f))))));
  kids.push(h("details", { class: "fold" }, h("summary", {}, t("missing_title"), h("span", { class: "count" }, res.factors_missing.length)), h("ul", {}, res.factors_missing.map((f) => h("li", {}, i18n.factor(f))))));
  kids.push(answersSummary());
  kids.push(privacyLine());
  SPEECH = () => resultSpeech(res);
  show(...kids);
  bar(h("button", { class: "btn primary", type: "button", onclick: () => { state.ans = {}; state.step = 0; state.screen = "step"; setBanner(""); render(); } }, t("new_field")));
}

function render() {
  if (state.screen === "lang") return renderLang();
  if (state.screen === "result" && state.result) return renderResult();
  return renderStep();
}

// ------------------------------------------------------------------ boot
async function boot() {
  CLASSES = await (await fetch("classes.json")).json();
  try { const r = await fetch("engine-data.json"); if (r.ok) LOCAL = new Advisor(await r.json()); } catch { LOCAL = null; }
  await voicesReady();
  const saved = getLang();
  if (saved) { await i18n.use(saved); state.screen = "step"; } else { await i18n.use("en"); }
  window.addEventListener("online", () => setBanner(""));
  window.addEventListener("offline", () => setBanner(t("offline_banner")));
  if (!navigator.onLine) setBanner(t("offline_banner"));
  try { if (navigator.storage && navigator.storage.persist) navigator.storage.persist().catch(() => {}); } catch { /* ask once, silently: keeps the last advice from being evicted */ }
  render();
  if ("serviceWorker" in navigator) navigator.serviceWorker.register("sw.js").catch(() => {});
}
boot().catch(() => { root.textContent = "Could not start the app. Please reload."; });

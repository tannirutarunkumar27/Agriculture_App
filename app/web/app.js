import { I18n, LANGS } from "./i18n.js";
import { speak, stopSpeaking, voicesReady } from "./speech.js";
import { getLang, setLang, saveLast, loadLast } from "./offline.js";
import { Advisor } from "./engine.js";
import * as place from "./place.js";
import * as store from "./fields.js";

const i18n = new I18n();
const root = document.getElementById("app");
const banner = document.getElementById("banner");
let CLASSES = null;
let LOCAL = null;          // in-browser engine (engine.js + engine-data.json): advice without a server or network; null if the data file is absent
// screen: lang | home | account | step | result. flow: "field" (describe a field once) or "advice" (season + previous crop, then crops).
const state = { screen: "lang", flow: "field", step: 0, ans: {}, adv: {}, field: null, fields: [], result: null, offlineResult: false,
  server: false, acctMode: "signin", msg: "", clim: null, climKey: null, stateIdx: null, districts: [], placesCache: null,
  used: null, busy: false, autoDefaults: new Set(), tierFilter: "all", cropQuery: "", sortAlpha: false, theme: null, bannerTimer: null };
let SPEECH = () => "";       // what the speaker button in the header reads on the current screen (same place on every screen)

const CROP_ICON = {
  rice: "🌾", maize: "🌽", chickpea: "🫘", kidneybeans: "🫘", pigeonpeas: "🫛", mothbeans: "🫛", mungbean: "🫛", blackgram: "🫘", lentil: "🫘", pomegranate: "", banana: "🍌", mango: "🥭",
  grapes: "🍇", watermelon: "🍉", muskmelon: "🍈", apple: "🍎", orange: "🍊", papaya: "🍈", coconut: "🥥", cotton: "☁️", jute: "🌿", coffee: "", wheat: "🌾", sugarcane: "🎋",
  groundnut: "🥜", soybean: "🫛", sorghum: "🌾", pearlmillet: "🌾", fingermillet: "🌾", sunflower: "🌻", potato: "🥔", sesame: "⚪", castor: "🌿", eggplant: "🍆", okra: "🌿", onion: "🧅",
};
const LAND_ICON = { wet: "🌾", dry: "🏜️", garden: "🥕", hill: "⛰️" };
const OPT = {
  irrigation: [["irrigated", "💧", "irr_irrigated"], ["rainfed", "🌦️", "irr_rainfed"]],
  texture: [["light", "🏖️", "texture_light"], ["medium", "🟤", "texture_medium"], ["heavy", "🧱", "texture_heavy"]],
  drainage: [["poor", "🌊", "drain_poor"], ["good", "💧", "drain_good"], ["excessive", "🏜️", "drain_excessive"]],
  salinity: [["low", "✅", "salt_low"], ["medium", "🧂", "salt_medium"], ["high", "⚠️", "salt_high"]],
  season: [["kharif", "🌧️", "season_kharif"], ["rabi", "❄️", "season_rabi"], ["zaid", "☀️", "season_zaid"]],
};
// Describing a field: asked once, kept. Temperature and rainfall are not asked: they come from the field's location (place.js).
const FIELD_STEPS = [
  { id: "land", q: "q_land", custom: () => landStep() },
  { id: "where", q: "q_where", custom: () => whereStep() },
  { id: "irrigation", q: "q_irrigation", opts: OPT.irrigation },
  { id: "ph", q: "q_ph", swatch: { acidic: "#e08a2e", neutral: "#4caf50", alkaline: "#5b6bd6" }, opts: [["acidic", "", "ph_acidic"], ["neutral", "", "ph_neutral"], ["alkaline", "", "ph_alkaline"]], card: true },
  { id: "texture", q: "q_texture", opts: OPT.texture },
  { id: "drainage", q: "q_drain", opts: OPT.drainage },
  { id: "salinity", q: "q_salt", opts: OPT.salinity },
  { id: "npk", q: "q_npk", opts: [], numeric: [["n", "npk_n", 2000], ["p", "npk_p", 500], ["k", "npk_k", 3000]] },
];
// Asking for advice on a saved field: only what changes each time.
const ADVICE_STEPS = [{ id: "season", q: "q_season", opts: OPT.season }, { id: "previous", q: "q_prev", crops: true }];
const steps = () => (state.flow === "field" ? FIELD_STEPS : ADVICE_STEPS);
const A = () => (state.flow === "field" ? state.ans : state.adv);

// ------------------------------------------------------------------ tiny DOM helper (text is always set with textContent)
function h(tag, attrs = {}, ...kids) {
  const el = document.createElement(tag);
  for (const [k, v] of Object.entries(attrs || {})) {
    if (v === false || v == null) continue;
    if (k === "class") el.className = v;
    else if (k.startsWith("on")) el.addEventListener(k.slice(2), v);
    else if (k === "style") el.setAttribute("style", v);
    else if (k === "value") el.value = v;
    else el.setAttribute(k, v === true ? "" : v);
  }
  for (const kid of kids.flat()) if (kid != null && kid !== false) el.append(kid.nodeType ? kid : document.createTextNode(String(kid)));
  return el;
}
const t = (k, p) => i18n.t(k, p);
// Icons are OpenMoji SVGs (CC BY-SA 4.0) copied by scripts/vendor_ui_assets.py, named by code point, so every phone shows the same picture.
const hex = (e) => [...e].filter((c) => c !== "️").map((c) => c.codePointAt(0).toString(16).toUpperCase()).join("-");
const ico = (e, cls = "ico") => h("img", { class: cls, src: `icons/om/${hex(e)}.svg`, alt: "", "aria-hidden": "true", width: 48, height: 48, decoding: "async" });
const LANG_GLYPH = { en: "Aa", hi: "हि", te: "తె", ta: "த", kn: "ಕ", ml: "മ", bn: "বা", mr: "म", gu: "ગુ", pa: "ਪੰ", or: "ଓ", as: "অ" };
const fmt = (n) => (Number.isInteger(n) ? String(n) : (Math.round(n * 10) / 10).toString());
const num = (v, lo, hi) => { const x = parseFloat(v); return Number.isFinite(x) && x >= lo && x <= hi ? x : undefined; };
function svgIcon(pathD, label = "") {
  const ns = "http://www.w3.org/2000/svg";
  const s = document.createElementNS(ns, "svg");
  s.setAttribute("viewBox", "0 0 24 24"); s.setAttribute("class", "ui-svg"); s.setAttribute("aria-hidden", "true");
  if (label) s.setAttribute("aria-label", label);
  const p = document.createElementNS(ns, "path");
  p.setAttribute("d", pathD); p.setAttribute("fill", "none"); p.setAttribute("stroke", "currentColor");
  p.setAttribute("stroke-width", "2.1"); p.setAttribute("stroke-linecap", "round"); p.setAttribute("stroke-linejoin", "round");
  s.append(p);
  return s;
}
function isDark() {
  if (state.theme) return state.theme === "dark";
  return window.matchMedia && window.matchMedia("(prefers-color-scheme: dark)").matches;
}
function toggleTheme() {
  state.theme = isDark() ? "light" : "dark";
  document.documentElement.dataset.theme = state.theme;
  render();
}
function numField(label, value, { min, max, step = "any", inputmode = "decimal", icon = null, onValid }) {
  const errEl = h("p", { class: "field-err", hidden: true }, `${min} – ${max}`);
  const inp = h("input", {
    type: "number", inputmode, min, max, step, value: value ?? "", "aria-label": label,
    oninput: (e) => {
      const raw = e.target.value.trim();
      if (!raw) { inp.removeAttribute("aria-invalid"); errEl.hidden = true; onValid(undefined); return; }
      const parsed = num(raw, min, max);
      if (parsed === undefined) { inp.setAttribute("aria-invalid", "true"); errEl.hidden = false; onValid(undefined); }
      else { inp.removeAttribute("aria-invalid"); errEl.hidden = true; onValid(parsed); }
    },
  });
  return h("label", { class: "field" }, icon, h("span", {}, label), inp, errEl);
}

function show(...nodes) {
  stopSpeaking();
  root.replaceChildren(...nodes.filter((n) => n != null && n !== false));
  document.querySelectorAll(".bar").forEach((b) => b.remove());
  root.focus({ preventScroll: true });
  window.scrollTo(0, 0);
}
function bar(...btns) { document.body.append(h("div", { class: "bar" }, ...btns)); }
function setBanner(msg) { banner.hidden = !msg; banner.textContent = msg || ""; }
const go = (screen, extra = {}) => { Object.assign(state, { screen, msg: "" }, extra); render(); };
// A destructive button needs a second tap; the first tap changes its words to say so.
function twoTap(label, again, act, cls = "btn") {
  let armed = false;
  const b = h("button", { class: cls, type: "button", onclick: async () => { if (!armed) { armed = true; b.textContent = again; b.classList.add("armed"); return; } await act(); } }, label);
  return b;
}

function header(home = true) {
  const cur = LANGS.find(([c]) => c === i18n.code)?.[1] || "English";
  const themeIcon = isDark()
    ? svgIcon("M12 3v2m0 14v2m9-9h-2M5 12H3m15.36-6.36-1.42 1.42M7.05 16.95l-1.41 1.41m12.72 0-1.42-1.41M7.05 7.05 5.64 5.64M12 8a4 4 0 1 0 0 8 4 4 0 0 0 0-8z")
    : svgIcon("M21 12.79A9 9 0 1 1 11.21 3a7 7 0 0 0 9.79 9.79z");
  return h("header", { class: "head" },
    h("button", { class: "chip", type: "button", onclick: () => go("lang") }, h("span", { class: "glyph", lang: i18n.code }, LANG_GLYPH[i18n.code] || "Aa"), cur),
    h("div", { class: "head-right" },
      h("button", { class: "chip icon", type: "button", "aria-label": isDark() ? "Light theme" : "Dark theme", title: isDark() ? "Light theme" : "Dark theme", onclick: toggleTheme }, themeIcon),
      home ? h("button", { class: "chip icon", type: "button", "aria-label": t("home"), title: t("home"), onclick: () => go("home") }, ico("🏠", "ico sm")) : null,
      h("button", { class: "chip speak", type: "button", "aria-label": t("listen"), onclick: () => {
        if (!speak(SPEECH(), i18n.bcp47)) {
          setBanner(t("voice_missing"));
          if (state.bannerTimer) clearTimeout(state.bannerTimer);
          state.bannerTimer = setTimeout(() => setBanner(navigator.onLine ? "" : t("offline_banner")), 4000);
        }
      } }, ico("🔊", "ico sm"), t("listen"))),
    i18n.isDraft ? h("p", { class: "draft" }, t("draft_badge")) : null);
}
const privacyLine = () => h("p", { class: "aside" }, ico("🔒", "ico xs"), t(LOCAL ? "privacy_local" : "privacy_server"));
const message = () => (state.msg ? h("p", { class: "notice", role: "status" }, ico("ℹ️", "ico sm"), state.msg) : null);

// ------------------------------------------------------------------ field record <-> answers on screen
function toAns(f = {}) {
  return { id: f.id, name: f.name, land: f.land_type, area: f.area_acres, district: f.district, lat: f.lat, lon: f.lon, irrigation: f.irrigation, ph: f.ph_class, phCard: f.ph,
    texture: f.texture, drainage: f.drainage, salinity: f.salinity, nutr: { n: f.n_kg_ha, p: f.p_kg_ha, k: f.k_kg_ha }, rain_mm: f.rain_mm, previous: f.previous_crop };
}
function toField(a) {
  const n = a.nutr || {};
  return { id: a.id, name: (a.name || "").trim() || t("field_default_name"), land_type: a.land, area_acres: a.area, district: a.district, lat: a.lat, lon: a.lon, irrigation: a.irrigation,
    ph_class: a.ph, ph: a.phCard, texture: a.texture, drainage: a.drainage, salinity: a.salinity, n_kg_ha: n.n, p_kg_ha: n.p, k_kg_ha: n.k, rain_mm: a.rain_mm, previous_crop: a.previous };
}
const districtName = (key) => (key ? key.split("|")[1] : "");

// ------------------------------------------------------------------ screens
function renderLang() {
  SPEECH = () => "Choose your language";
  show(h("div", { class: "masthead" }, h("div", { class: "hero", role: "img", "aria-label": "Fields seen from above" }), h("div", { class: "brand" }, ico("🌾", "ico lg"), h("h1", {}, "Crop Advisor")), h("p", {}, "Choose your language"), h("p", { lang: "hi" }, "अपनी भाषा चुनें")),
    h("div", { class: "langs" }, LANGS.map(([code, name]) => h("button", { class: "lang", type: "button", lang: code, "aria-pressed": i18n.code === code ? "true" : "false", onclick: async () => {
      await i18n.use(code); setLang(code); go("home");
    } }, h("span", { class: "glyph", "aria-hidden": "true" }, LANG_GLYPH[code]), h("span", { class: "name" }, name)))),
    h("p", { class: "credits" }, "Icons: OpenMoji (CC BY-SA 4.0). Lettering: Baloo by Ek Type (SIL OFL). Climate: NASA POWER (CC BY 4.0). Districts: geoBoundaries (ODbL)."));
}

function renderHome() {
  const acct = store.account();
  const kids = [header(false), h("div", { class: "hero strip", role: "img", "aria-label": "Fields seen from above" }), h("div", { class: "homehead" }, h("h1", { class: "q" }, t("home_title")), h("p", { class: "lede" }, t("tagline")))];
  kids.push(message());
  if (state.fields.length) {
    kids.push(h("ul", { class: "plots" }, state.fields.map((f) => {
      const tags = [f.irrigation && t(`irr_${f.irrigation}`), f.ph != null ? `pH ${fmt(f.ph)}` : (f.ph_class && t(`ph_${f.ph_class}`).split(" (")[0]), f.texture && t(`texture_${f.texture}`).split(" (")[0]].filter(Boolean);
      return h("li", { class: `plot land-${f.land_type || "none"}` },
        h("div", { class: "plot-id" }, ico(LAND_ICON[f.land_type] || "🌱"), h("div", {}, h("b", {}, f.name),
          h("p", {}, [f.land_type ? t(`land_${f.land_type}`) : null, districtName(f.district), f.area_acres ? t("acres", { n: fmt(f.area_acres) }) : null].filter(Boolean).join(", ")),
          tags.length ? h("div", { class: "plot-tags" }, tags.map((tg) => h("span", { class: "plot-tag" }, tg))) : null)),
        h("div", { class: "plot-act" },
          h("button", { class: "btn primary sm", type: "button", onclick: () => startAdvice(f) }, t("see_crops")),
          h("button", { class: "btn sm", type: "button", onclick: () => editField(f) }, ico("✏️", "ico xs"), t("edit"))));
    })));
  } else {
    kids.push(h("div", { class: "empty-home" },
      h("div", { class: "empty-home-row" }, ico("🧑‍🌾", "ico lg"), h("p", {}, t("home_empty"))),
      h("button", { class: "btn sm", type: "button", onclick: async () => {
        const pl = state.placesCache || await place.places().catch(() => null);
        const sampleDist = pl ? (() => {
          const row = pl.districts.find((r) => r[0] === "Thanjavur") || pl.districts[0];
          return row ? `${pl.states[row[1]]}|${row[0]}` : undefined;
        })() : undefined;
        const sample = { name: t("field_default_name"), land_type: "wet", area_acres: 2.5, district: sampleDist,
          irrigation: "irrigated", ph_class: "neutral", texture: "medium", drainage: "good", salinity: "low", n_kg_ha: 240, p_kg_ha: 22, k_kg_ha: 180 };
        const rec = await store.saveField(sample);
        state.fields = [rec, ...state.fields];
        go("home", { msg: t(store.account() ? "saved_on_server" : "saved_on_phone") });
      } }, ico("🌱", "ico xs"), t("see_crops"))));
  }
  const lastSaved = loadLast();
  if (lastSaved?.result) {
    kids.push(h("button", { class: "btn wide", type: "button", onclick: () => {
      state.result = lastSaved.result; state.used = lastSaved.used || null; state.offlineResult = true; go("result");
    } }, svgIcon("M12 8v4l3 3m6-3a9 9 0 1 1-18 0 9 9 0 0 1 18 0z"), t("results_title")));
  }
  kids.push(h("div", { class: "acct" }, ico(acct ? "👤" : "📱", "ico sm"), h("p", {}, acct ? t("signed_in_as", { name: acct.name || "" }) : t("on_phone_only")),
    state.server || acct ? h("button", { class: "btn sm", type: "button", onclick: () => go("account", { acctMode: "signin" }) }, acct ? t("account") : t("sign_in")) : null));
  kids.push(privacyLine());
  if (!window.matchMedia("(display-mode: standalone)").matches) kids.push(h("p", { class: "aside" }, ico("📲", "ico xs"), t("install_hint")));
  SPEECH = () => [t("home_title"), ...state.fields.map((f) => f.name), state.fields.length ? "" : t("home_empty")].join(". ");
  show(...kids);
  bar(h("button", { class: "btn primary", type: "button", onclick: () => editField(null) }, t("add_field")));
}

function errText(e) {
  return t(e?.status === 401 ? "err_pin" : e?.status === 429 ? "err_locked" : e?.status === 409 ? "err_exists" : e?.status === 422 ? "err_input" : "err_network");
}
function renderAccount() {
  const acct = store.account();
  const kids = [header(), h("h1", { class: "q" }, acct ? t("account") : t(state.acctMode === "register" ? "create_account" : "sign_in")), message()];
  if (acct) {
    kids.push(h("p", { class: "lede" }, t("signed_in_as", { name: acct.name || "" })),
      h("button", { class: "btn wide", type: "button", onclick: async () => { await store.signOut(); state.fields = []; go("home"); } }, t("sign_out")),
      twoTap(t("delete_account"), t("tap_again"), async () => {
        try { await store.deleteAccount(); state.fields = []; go("home", { msg: t("account_deleted") }); } catch (e) { go("account", { msg: errText(e) }); }
      }, "btn wide danger"));
    SPEECH = () => t("account");
    show(...kids);
    bar(h("button", { class: "btn", type: "button", onclick: () => go("home") }, t("back")));
    return;
  }
  const reg = state.acctMode === "register";
  const f = { phone: "", pin: "", name: "", consent: false };
  kids.push(h("p", { class: "lede" }, t("signin_why")),
    h("label", { class: "field stack" }, h("span", {}, t("phone")), h("input", { type: "tel", inputmode: "numeric", autocomplete: "tel-national", maxlength: 16, oninput: (e) => { f.phone = e.target.value; } })),
    h("label", { class: "field stack" }, h("span", {}, t("pin")), h("input", { type: "password", inputmode: "numeric", autocomplete: reg ? "new-password" : "current-password", maxlength: 6, pattern: "[0-9]*", oninput: (e) => { f.pin = e.target.value; } })));
  if (reg) {
    kids.push(h("label", { class: "field stack" }, h("span", {}, t("your_name")), h("input", { type: "text", maxlength: 40, autocomplete: "name", oninput: (e) => { f.name = e.target.value; } })),
      h("label", { class: "consent" }, h("input", { type: "checkbox", onchange: (e) => { f.consent = e.target.checked; } }), h("span", {}, t("consent"))));
  }
  kids.push(h("button", { class: "linkish", type: "button", onclick: () => go("account", { acctMode: reg ? "signin" : "register" }) }, t(reg ? "have_account" : "no_account")),
    h("p", { class: "aside" }, ico("🔒", "ico xs"), t("account_privacy")));
  SPEECH = () => [t(reg ? "create_account" : "sign_in"), t("signin_why")].join(". ");
  show(...kids);
  bar(h("button", { class: "btn", type: "button", onclick: () => go("home") }, t("phone_only")),
    h("button", { class: "btn primary", type: "button", onclick: async () => {
      if (!/^\d{4,6}$/.test(f.pin)) return go("account", { msg: t("err_input") });
      if (reg && !f.consent) return go("account", { msg: t("need_consent") });
      try { state.fields = await store.signIn(f.phone, f.pin, reg, f.name); go("home", { msg: t("signed_in_as", { name: store.account()?.name || "" }) }); }
      catch (e) { go("account", { msg: errText(e) }); }
    } }, t(reg ? "create_account" : "sign_in")));
}

// --- the two custom field steps
function landStep() {
  const a = state.ans;
  return [
    h("label", { class: "field stack" }, h("span", {}, t("field_name")), h("input", { type: "text", maxlength: 40, value: a.name || "", placeholder: t("field_name_hint"), oninput: (e) => { a.name = e.target.value; } })),
    h("div", { class: "grid two" }, store.LAND_TYPES.map((v) => h("button", { class: "opt tile", type: "button", "aria-pressed": a.land === v ? "true" : "false", onclick: () => {
      for (const k of state.autoDefaults) { delete a[k]; }
      state.autoDefaults.clear();
      a.land = a.land === v ? undefined : v;
      if (a.land) {
        for (const [k, d] of Object.entries(store.LAND_DEFAULTS[v])) {
          if (a[k] === undefined) { a[k] = d; state.autoDefaults.add(k); }
        }
      }
      render();
    } }, ico(LAND_ICON[v]), h("span", { class: "lbl" }, t(`land_${v}`))))),
    numField(t("area"), a.area, { min: 0.01, max: 1000, onValid: (v) => { a.area = v; } }),
  ];
}

async function loadClimate(a) {
  if (!a.district) { state.clim = null; state.climKey = null; return; }
  const key = `${a.district}@${a.lat ?? ""},${a.lon ?? ""}`;
  if (state.climKey === key) return;
  state.climKey = key;
  const d = await place.byKey(a.district);
  if (!d) { state.clim = null; return; }
  state.clim = d;
  state.stateIdx = (await place.places()).states.indexOf(d.state);
  state.districts = await place.districtsOf(state.stateIdx);
  if (a.lat != null && navigator.onLine) {
    try { state.clim = { ...d, ...(await place.power(a.lat, a.lon)), source: "live" }; } catch { /* keep the district normals */ }
  }
}

function climateCard(c, sc, season) {
  const src = c.source === "live" ? t("clim_source_live") : t("clim_source_district", { place: `${c.district}, ${c.state}` });
  return h("section", { class: "clim", "aria-live": "polite" },
    h("h2", {}, ico("🛰️", "ico sm"), t(season ? "clim_title_season" : "clim_title"), season ? h("span", { class: "seas" }, t(`season_${season}`).split(" (")[0]) : null),
    h("ul", {},
      h("li", {}, ico("🌡️", "ico sm"), t("clim_temp", { lo: fmt(sc.tLo), hi: fmt(sc.tHi) })),
      h("li", {}, ico("🌧️", "ico sm"), t("clim_rain", { mm: sc.annualRain })),
      h("li", {}, ico("💧", "ico sm"), t("clim_humid", { pct: sc.humidity }))),
    h("p", { class: "src" }, src));
}

function whereStep() {
  const a = state.ans;
  const kids = [h("button", { class: "btn wide gps", type: "button", disabled: state.busy, onclick: async () => {
    state.busy = true; state.msg = ""; render();
    try {
      const p = await place.locate();
      const d = await place.nearest(p.lat, p.lon);
      Object.assign(a, { district: d.key, lat: p.lat, lon: p.lon }); state.climKey = null;
      await loadClimate(a);
    } catch { state.msg = t("gps_failed"); }
    state.busy = false; render();
  } }, ico("📍", "ico sm"), state.busy ? t("loading") : t("use_gps")), h("p", { class: "aside" }, t("gps_note"))];
  kids.push(message());
  const stateSel = h("select", { "aria-label": t("pick_state"), onchange: async (e) => {
    state.stateIdx = Number(e.target.value); state.districts = await place.districtsOf(state.stateIdx); render();
  } }, h("option", { value: "" }, t("pick_state")));
  const fillStates = (pl) => {
    state.placesCache = pl;
    pl.states.map((s, i) => [s, i]).sort((x, y) => x[0].localeCompare(y[0])).forEach(([s, i]) => stateSel.append(h("option", { value: String(i) }, s)));
    if (state.stateIdx != null) stateSel.value = String(state.stateIdx);
  };
  if (state.placesCache) fillStates(state.placesCache);
  else place.places().then(fillStates);
  const distSel = h("select", { "aria-label": t("pick_district"), disabled: !state.districts.length, onchange: async (e) => {
    const d = await place.byIndex(Number(e.target.value));
    Object.assign(a, { district: d.key, lat: undefined, lon: undefined }); state.climKey = null; await loadClimate(a); render();
  } }, h("option", { value: "" }, t("pick_district")), state.districts.map(([i, n]) => h("option", { value: String(i) }, n)));
  if (a.district && state.clim) { const i = state.districts.find(([, n]) => n === state.clim.district); if (i) distSel.value = String(i[0]); }
  kids.push(h("div", { class: "picks" }, h("label", { class: "field stack" }, h("span", {}, t("pick_state")), stateSel), h("label", { class: "field stack" }, h("span", {}, t("pick_district")), distSel)));
  if (state.clim) {
    kids.push(climateCard(state.clim, place.seasonClimate(state.clim, null), null));
    kids.push(numField(t("rain_override"), a.rain_mm, { min: 0, max: 12000, inputmode: "numeric", onValid: (v) => { a.rain_mm = v; } }),
      h("p", { class: "aside" }, t("clim_hills")));
  }
  return kids;
}

function stepNode(s) {
  const list = steps(), total = list.length, ans = A();
  const kids = [header(),
    h("ol", { class: "pips", role: "progressbar", "aria-valuemin": 1, "aria-valuemax": total, "aria-valuenow": state.step + 1, "aria-label": t("step_of", { n: state.step + 1, total }) },
      list.map((_, i) => h("li", { class: i < state.step ? "done" : i === state.step ? "now" : "" },
        i < state.step ? h("button", { type: "button", "aria-label": t("step_of", { n: i + 1, total }), onclick: () => { state.step = i; render(); } }) : null))),
    h("p", { class: "stepno" }, state.flow === "advice" ? `${state.field.name}. ${t("step_of", { n: state.step + 1, total })}` : t("step_of", { n: state.step + 1, total })), h("h1", { class: "q" }, t(s.q))];
  const sel = ans[s.id];
  const pick = (v) => { state.autoDefaults.delete(s.id); ans[s.id] = ans[s.id] === v ? undefined : v; if (s.id === "ph") delete ans.phCard; render(); };
  if (s.custom) kids.push(...s.custom());
  else if (s.crops) {
    const ids = Object.keys(i18n.en.crops);
    kids.push(h("div", { class: "grid tiles" }, [h("button", { class: "opt tile", type: "button", "aria-pressed": sel == null ? "true" : "false", onclick: () => { ans.previous = undefined; render(); } }, ico("❔"), h("span", { class: "lbl" }, t("prev_none"))),
      ...ids.map((id) => h("button", { class: "opt tile", type: "button", "aria-pressed": sel === id ? "true" : "false", onclick: () => pick(id) }, ico(CROP_ICON[id] || "🌱"), h("span", { class: "lbl" }, i18n.crop(id))))]));
  } else if (s.opts.length) {
    kids.push(h("div", { class: "grid one" }, s.opts.map(([v, icon, key]) => h("button", { class: "opt", type: "button", "aria-pressed": sel === v ? "true" : "false", onclick: () => pick(v) },
      s.swatch ? h("span", { class: "sw", style: `background:${s.swatch[v]}` }) : ico(icon), h("span", { class: "lbl" }, t(key)), h("span", { class: "tick", "aria-hidden": "true" })))));
  }
  if (s.numeric) {
    ans.nutr = ans.nutr || {};
    for (const [k, key, max] of s.numeric) {
      kids.push(numField(t(key), ans.nutr[k], { min: 0, max, onValid: (v) => { ans.nutr[k] = v; } }));
    }
  }
  if (s.card) {
    const [lo, hi] = CLASSES.ph_card_range;
    const pct = ans.phCard != null ? Math.max(0, Math.min(100, ((ans.phCard - lo) / (hi - lo)) * 100)) : null;
    kids.push(numField(t("ph_card"), ans.phCard, { min: lo, max: hi, step: "0.1", icon: ico("🧾", "ico sm"), onValid: (v) => {
      ans.phCard = v; if (v !== undefined) ans.ph = undefined;
      const pin = root.querySelector(".ph-pin");
      if (pin) {
        if (v == null) pin.hidden = true;
        else { pin.hidden = false; pin.style.left = `${Math.max(0, Math.min(100, ((v - lo) / (hi - lo)) * 100))}%`; }
      }
    } }));
    kids.push(h("div", { class: "ph-scale", "aria-hidden": "true" },
      h("div", { class: "ph-bar" }, h("span", { class: "ph-pin", hidden: pct == null, style: pct != null ? `left:${pct}%` : "" })),
      h("div", { class: "ph-labels" }, h("span", {}, `${lo} ${t("ph_acidic").split(" ")[0]}`), h("span", {}, "7.0"), h("span", {}, `${hi} ${t("ph_alkaline").split(" ")[0]}`))));
  }
  if (state.flow === "field" && state.step === 0 && ans.id) {
    kids.push(twoTap(t("remove_field"), t("tap_again"), async () => {
      try { await store.removeField(ans.id); state.fields = state.fields.filter((x) => x.id !== ans.id); go("home"); } catch (e) { state.msg = errText(e); render(); }
    }, "btn wide danger"));
  }
  SPEECH = () => [t(s.q), ...(s.opts || []).map((o) => t(o[2])), ...(s.id === "land" ? store.LAND_TYPES.map((v) => t(`land_${v}`)) : [])].join(". ");
  return kids;
}

function renderStep() {
  const list = steps(), s = list[state.step];
  show(...stepNode(s));
  const last = state.step === list.length - 1;
  const back = () => { state.msg = ""; if (state.step > 0) { state.step--; render(); } else go("home"); };
  const next = async () => {
    state.msg = "";
    if (!last) { state.step++; return render(); }
    if (state.flow === "advice") return submit();
    try {
      const rec = await store.saveField(toField(state.ans));
      state.fields = [rec, ...state.fields.filter((x) => x.id !== rec.id)];
      go("home", { msg: t(store.account() ? "saved_on_server" : "saved_on_phone") });
    } catch (e) { state.msg = errText(e); render(); }
  };
  bar(h("button", { class: "btn", type: "button", onclick: back }, t("back")),
    h("button", { class: "btn primary", type: "button", onclick: next }, last ? t(state.flow === "advice" ? "show_crops" : "save_field") : t("next")));
}

function editField(f) {
  state.ans = toAns(f || {}); state.autoDefaults.clear(); state.climKey = null; state.clim = null; state.stateIdx = null; state.districts = [];
  state.flow = "field"; state.step = 0; go("step");
  loadClimate(state.ans).then(() => { if (state.screen === "step" && state.flow === "field") render(); }).catch(() => {});
}
function startAdvice(f) {
  state.field = f; state.adv = { previous: f.previous_crop }; state.flow = "advice"; state.step = 0; go("step");
}

// ------------------------------------------------------------------ advice
async function climateFor(f) {
  if (!f.district) return null;
  const d = await place.byKey(f.district).catch(() => null);
  if (!d) return null;
  if (f.lat != null && navigator.onLine) { try { return { ...d, ...(await place.power(f.lat, f.lon)), source: "live" }; } catch { /* district normals */ } }
  return d;
}

function buildRequest(f, adv, sc) {
  const req = {};
  const iv = (k, v) => { const [lo, hi] = CLASSES[k][v]; return { lo, hi }; };
  if (sc) {
    req.temperature = { lo: sc.tLo, hi: sc.tHi };
    const r = f.rain_mm ?? sc.annualRain; req.rainfall = { lo: r, hi: r };
  }
  if (f.ph != null) req.ph = f.ph; else if (f.ph_class) req.ph = iv("ph", f.ph_class);
  if (adv.season) req.season = adv.season;
  if (f.irrigation) req.irrigation = f.irrigation;
  if (adv.previous) req.previous_crop = adv.previous;
  for (const k of ["texture", "drainage", "salinity"]) if (f[k]) req[k] = f[k];
  for (const k of ["n", "p", "k"]) if (f[`${k}_kg_ha`] != null) req[`${k}_kg_ha`] = f[`${k}_kg_ha`];
  return req;
}

async function adviseRemote(request) {
  const r = await fetch("api/v1/advice", { method: "POST", headers: { "content-type": "application/json" }, body: JSON.stringify(request) });
  if (!r.ok) throw new Error("http " + r.status);
  return r.json();
}

async function submit() {
  show(h("p", { class: "loading" }, ico("⏳", "ico sm"), t("loading")));
  const f = state.field;
  const clim = await climateFor(f);
  const sc = clim ? place.seasonClimate(clim, state.adv.season) : null;
  const request = buildRequest(f, state.adv, sc);
  try {
    const result = LOCAL ? LOCAL.advise(request) : await adviseRemote(request);    // the phone computes the advice itself when it has the crop table
    state.used = { clim, sc, season: state.adv.season, field: f };
    saveLast({ request, result, used: state.used, lang: i18n.code, at: Date.now() });
    state.result = result; state.offlineResult = false; state.tierFilter = "all"; state.cropQuery = ""; setBanner(""); state.screen = "result"; render();
    if ((state.adv.previous || undefined) !== (f.previous_crop || undefined)) {               // remember the previous crop for next time
      store.saveField({ ...f, previous_crop: state.adv.previous }).then((rec) => { state.fields = state.fields.map((x) => (x.id === rec.id ? rec : x)); state.field = rec; }).catch(() => {});
    }
  } catch (e) {
    const last = loadLast();
    if (last) { state.result = last.result; state.used = last.used || null; state.offlineResult = true; setBanner(t("offline_banner")); state.screen = "result"; render(); }
    else { setBanner(""); show(h("div", { class: "notice" }, ico("⚠️", "ico sm"), h("p", {}, t(navigator.onLine ? "error_generic" : "needs_internet")))); bar(h("button", { class: "btn primary", type: "button", onclick: () => go("step") }, t("back"))); }
  }
}

function reasonText(r, kind) {
  const key = `${kind}_${r.code}`;
  const o = r.optimum || [0, 0];
  const best = (r.classes || []).map((c) => t(`cls_${c}`)).join(" / ");
  return t(key, { lo: fmt(o[0]), hi: fmt(o[1]), best });
}

const TIER_MARK = { good: "✅", marginal: "⚠️", unfit: "❌" };

function answersSummary(f) {
  if (!f) return null;
  const items = [];
  if (f.land_type) items.push([LAND_ICON[f.land_type], t(`land_${f.land_type}`)]);
  if (f.district) items.push(["📍", districtName(f.district)]);
  for (const id of ["irrigation", "texture", "drainage", "salinity"]) { const o = OPT[id].find(([v]) => v === f[id]); if (o) items.push([o[1], t(o[2])]); }
  if (f.ph != null) items.push(["🧪", `pH ${fmt(f.ph)}`]); else if (f.ph_class) items.push(["🧪", t(`ph_${f.ph_class}`)]);
  for (const k of ["n", "p", "k"]) if (f[`${k}_kg_ha`] != null) items.push(["🧾", `${t(`npk_${k}`)}: ${fmt(f[`${k}_kg_ha`])}`]);
  if (f.rain_mm != null) items.push(["🌧️", `${t("rain_override")}: ${fmt(f.rain_mm)}`]);
  if (state.adv.previous) items.push([CROP_ICON[state.adv.previous] || "🌱", `${t("q_prev")} ${i18n.crop(state.adv.previous)}`]);
  if (!items.length) return null;
  return h("details", { class: "fold" }, h("summary", {}, t("your_answers"), h("span", { class: "count" }, items.length)), h("ul", { class: "answers" }, items.map(([e, txt]) => h("li", {}, ico(e, "ico sm"), txt))));
}

function cropCard(a) {
  const body = [...a.reasons.map((r) => reasonText(r, "reason")), ...a.notes.map((n) => reasonText(n, "note"))];
  const pct = typeof a.score === "number" ? Math.max(0, Math.min(100, Math.round(a.score * 100))) : null;
  const meta = h("div", { class: "crop-meta" },
    h("div", { class: "crop-top" }, h("b", {}, i18n.crop(a.crop)), pct != null ? h("span", { class: "fit-pill" }, `${pct}%`) : null),
    pct != null ? h("div", { class: "fit-track", "aria-hidden": "true" }, h("div", { class: "fit-fill", style: `width:${pct}%` })) : null);
  const name = h("span", { class: "crop" }, ico(CROP_ICON[a.crop] || "🌱"), meta);
  return h("li", { class: `card t-${a.tier}` }, body.length ? h("details", {}, h("summary", {}, name, h("span", { class: "why" }, t("why"))), h("ul", { class: "reasons" }, body.map((x) => h("li", {}, x)))) : name);
}

function resultSpeech(res) {
  if (res.abstained) return `${t("abstain_title")}. ${t("abstain_body")}`;
  const good = res.advice.filter((a) => a.tier === "good").map((a) => i18n.crop(a.crop));
  const marg = res.advice.filter((a) => a.tier === "marginal").map((a) => i18n.crop(a.crop));
  return [t("results_title"), good.length ? `${t("tier_good")}: ${good.join(", ")}` : null, marg.length ? `${t("tier_marginal")}: ${marg.slice(0, 8).join(", ")}` : null, t("notice_not_validated")].filter(Boolean).join(". ");
}

function renderResult() {
  const res = state.result, used = state.used;
  const kids = [header(), h("h1", { class: "q" }, used?.field ? `${t("results_title")}: ${used.field.name}` : t("results_title"))];
  if (used?.clim && used.sc) kids.push(climateCard(used.clim, used.sc, used.season));
  else if (used) kids.push(h("div", { class: "notice" }, ico("📍", "ico sm"), h("p", {}, t("no_place"))));
  if (res.abstained) {
    kids.push(h("div", { class: "notice" }, ico("❔", "ico sm"), h("div", {}, h("b", {}, t("abstain_title")), h("p", {}, t("abstain_body")))));
  } else {
    for (const n of res.notices) if (n !== "not_validated") kids.push(h("div", { class: "notice" }, ico("⚠️", "ico sm"), h("p", {}, t(`notice_${n}`))));
    const nut = Object.entries(res.nutrients || {});
    if (nut.length) kids.push(h("section", { class: "notice" }, ico("🧪", "ico sm"), h("div", {}, h("b", {}, t("nutrient_title")),
      h("div", { class: "npk-pills" }, nut.map(([k, v]) => h("span", { class: `npk-pill cls-${v.class}` }, `${t(`npk_${k}`)}: ${t(`nutrient_${v.class}`)} (${v.value})`))),
      h("p", { class: "aside" }, t("nutrient_note")))));
    const counts = { good: 0, marginal: 0, unfit: 0 };
    for (const a of res.advice) if (counts[a.tier] != null) counts[a.tier]++;
    kids.push(h("div", { class: "kpi-strip" }, ["good", "marginal", "unfit"].map((tr) =>
      h("button", { class: `kpi k-${tr}`, type: "button", "aria-pressed": state.tierFilter === tr ? "true" : "false", onclick: () => {
        state.tierFilter = state.tierFilter === tr ? "all" : tr; render();
      } }, h("strong", {}, counts[tr]), h("span", {}, t(`tier_${tr}`))))));
    const qNorm = state.cropQuery.trim().toLowerCase();
    kids.push(h("div", { class: "filter-row" },
      h("input", { type: "search", value: state.cropQuery, placeholder: `${t("results_title")}...`, "aria-label": t("results_title"), oninput: (e) => {
        state.cropQuery = e.target.value; render();
        const srch = root.querySelector('input[type="search"]');
        if (srch) { srch.focus(); srch.setSelectionRange(srch.value.length, srch.value.length); }
      } }),
      h("button", { class: "sort-btn", type: "button", "aria-pressed": state.sortAlpha ? "true" : "false", onclick: () => { state.sortAlpha = !state.sortAlpha; render(); } },
        svgIcon("M3 6h13M3 12h9M3 18h5m11-4v6m0 0-3-3m3 3 3-3"), state.sortAlpha ? "A-Z" : "%"),
      h("button", { class: "sort-btn", type: "button", "aria-label": "Share", onclick: async () => {
        const summary = resultSpeech(res);
        if (navigator.share) { try { await navigator.share({ title: t("results_title"), text: summary }); return; } catch {} }
        if (navigator.clipboard) { await navigator.clipboard.writeText(summary).catch(() => {}); setBanner("Copied"); setTimeout(() => setBanner(navigator.onLine ? "" : t("offline_banner")), 2500); }
      } }, svgIcon("M4 12v7a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2v-7M16 6l-4-4-4 4M12 2v13"))));
    const tiers = h("div", { class: "tiers" });
    for (const tier of ["good", "marginal", "unfit"]) {
      if (state.tierFilter !== "all" && state.tierFilter !== tier) continue;
      let list = res.advice.filter((a) => a.tier === tier && (!qNorm || i18n.crop(a.crop).toLowerCase().includes(qNorm) || a.crop.includes(qNorm)));
      if (state.sortAlpha) list = [...list].sort((x, y) => i18n.crop(x.crop).localeCompare(i18n.crop(y.crop)));
      const title = [ico(TIER_MARK[tier], "ico mk"), h("span", {}, t(`tier_${tier}`)), h("span", { class: "count" }, list.length)];
      if (tier === "unfit") { tiers.append(h("section", { class: "tier t-unfit" }, h("details", { open: state.tierFilter === "unfit" || Boolean(qNorm) }, h("summary", { class: "band" }, ...title), h("ul", { class: "crops" }, list.map(cropCard))))); continue; }
      const sec = h("section", { class: `tier t-${tier}` });
      const toggleBtn = list.length ? h("button", { class: "band-toggle", type: "button", onclick: () => {
        const dets = [...sec.querySelectorAll(".crops details")];
        const anyClosed = dets.some((d) => !d.open);
        dets.forEach((d) => { d.open = anyClosed; });
        toggleBtn.textContent = anyClosed ? "-" : "+";
      } }, "+") : null;
      sec.append(h("h2", { class: "band" }, ...title, toggleBtn), list.length ? h("ul", { class: "crops" }, list.map(cropCard)) : h("p", { class: "empty" }, t("no_crops_in_tier")));
      tiers.append(sec);
    }
    kids.push(tiers);
  }
  kids.push(h("div", { class: "stamp" }, ico("⚠️", "ico sm"), h("p", {}, t("notice_not_validated"))));
  kids.push(h("details", { class: "fold" }, h("summary", {}, t("used_title"), h("span", { class: "count" }, res.factors_used.length)), h("ul", {}, res.factors_used.map((f) => h("li", {}, i18n.factor(f))))));
  kids.push(h("details", { class: "fold" }, h("summary", {}, t("missing_title"), h("span", { class: "count" }, res.factors_missing.length)), h("ul", {}, res.factors_missing.map((f) => h("li", {}, i18n.factor(f))))));
  kids.push(answersSummary(used?.field));
  kids.push(privacyLine());
  SPEECH = () => resultSpeech(res);
  show(...kids);
  reveal(root.querySelector(".tiers"));
  bar(h("button", { class: "btn", type: "button", onclick: () => { setBanner(""); go("home"); } }, t("home")),
    used?.field ? h("button", { class: "btn primary", type: "button", onclick: () => { setBanner(""); startAdvice(used.field); } }, t("other_season")) : null);
}

// One orchestrated moment: the result panels are dealt onto the table, top tier first, crops following one by one.
// Web Animations API, no library; skipped entirely when the phone asks for reduced motion.
function reveal(box) {
  if (!box || !box.animate || window.matchMedia("(prefers-reduced-motion: reduce)").matches) return;
  let i = 0;
  for (const panel of box.children) {
    panel.animate([{ opacity: 0, transform: "translateY(14px) rotate(-.6deg)" }, { opacity: 1, transform: "none" }], { duration: 320, delay: i * 140, easing: "cubic-bezier(.2,.8,.2,1)", fill: "backwards" });
    let j = 0;
    for (const row of panel.querySelectorAll(":scope > .crops > li")) {
      if (j > 8) break;
      row.animate([{ opacity: 0, transform: "translateX(-10px)" }, { opacity: 1, transform: "none" }], { duration: 240, delay: i * 140 + 180 + j++ * 45, easing: "ease-out", fill: "backwards" });
    }
    i++;
  }
}

function render() {
  if (state.screen === "lang") return renderLang();
  if (state.screen === "home") return renderHome();
  if (state.screen === "account") return renderAccount();
  if (state.screen === "result" && state.result) return renderResult();
  if (state.screen === "step" && (state.flow === "field" || state.field)) return renderStep();
  return renderHome();
}

// ------------------------------------------------------------------ boot
async function boot() {
  CLASSES = await (await fetch("classes.json")).json();
  try { const r = await fetch("engine-data.json"); if (r.ok) LOCAL = new Advisor(await r.json()); } catch { LOCAL = null; }
  await voicesReady();
  const saved = getLang();
  if (saved) { await i18n.use(saved); state.screen = "home"; } else { await i18n.use("en"); }
  state.fields = store.localFields();
  window.addEventListener("online", () => setBanner(""));
  window.addEventListener("offline", () => setBanner(t("offline_banner")));
  if (!navigator.onLine) setBanner(t("offline_banner"));
  try { if (navigator.storage && navigator.storage.persist) navigator.storage.persist().catch(() => {}); } catch { /* ask once, silently: keeps the fields and last advice from being evicted */ }
  render();
  if ("serviceWorker" in navigator) navigator.serviceWorker.register("sw.js").catch(() => {});
  state.server = await store.serverAccounts();
  if (store.account()) { try { state.fields = await store.listFields(); } catch { state.fields = store.localFields(); } }
  if (state.screen === "home") render();
}
boot().catch(() => { root.textContent = "Could not start the app. Please reload."; });

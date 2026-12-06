// Language loading and lookup. One JSON file per language (locales/<code>.json); English is the fallback for a missing key.
export const LANGS = [
  ["en", "English"], ["hi", "हिन्दी"], ["te", "తెలుగు"], ["ta", "தமிழ்"], ["kn", "ಕನ್ನಡ"], ["ml", "മലയാളം"],
  ["bn", "বাংলা"], ["mr", "मराठी"], ["gu", "ગુજરાતી"], ["pa", "ਪੰਜਾਬੀ"], ["or", "ଓଡ଼ିଆ"], ["as", "অসমীয়া"],
];
const cache = {};

async function fetchLocale(code) {
  if (cache[code]) return cache[code];
  const r = await fetch(`locales/${code}.json`);
  if (!r.ok) throw new Error("locale " + code);
  return (cache[code] = await r.json());
}

export class I18n {
  constructor() { this.code = "en"; this.dict = null; this.en = null; }
  async use(code) {
    if (!LANGS.some(([c]) => c === code)) code = "en";
    this.en = await fetchLocale("en");
    this.dict = code === "en" ? this.en : await fetchLocale(code).catch(() => this.en);
    this.code = this.dict === this.en ? "en" : code;
    document.documentElement.lang = this.code;
    return this;
  }
  get bcp47() { return this.dict?._bcp47 || "en-IN"; }
  get isDraft() { return String(this.dict?._status || "").startsWith("machine-draft"); }
  t(key, params = {}, section = "ui") {
    const s = this.dict?.[section]?.[key] ?? this.en?.[section]?.[key] ?? key;
    return s.replace(/\{(\w+)\}/g, (_, k) => (k in params ? params[k] : `{${k}}`));
  }
  crop(id) { return this.t(id, {}, "crops"); }
  factor(id) { return this.t(id, {}, "factors"); }
}

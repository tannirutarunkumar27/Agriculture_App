import localesData from "./locales-all.json";

export type LanguageCode = "en" | "hi" | "te" | "ta" | "kn" | "ml" | "bn" | "mr" | "gu" | "pa" | "or" | "as";
export type TranslationSection = "ui" | "crops" | "factors";
export type TranslationParams = Record<string, string | number>;
export type TFunction = (key: string, params?: TranslationParams, section?: TranslationSection) => string;

interface Locale {
  _status: string;
  _name: string;
  _bcp47: string;
  ui: Record<string, string>;
  crops: Record<string, string>;
  factors: Record<string, string>;
}

const locales = localesData as unknown as Record<LanguageCode, Locale>;

export const LANGUAGES: { code: LanguageCode; glyph: string; name: string }[] = [
  { code: "en", glyph: "Aa", name: "English" },
  { code: "hi", glyph: "हि", name: "हिन्दी" },
  { code: "te", glyph: "తె", name: "తెలుగు" },
  { code: "ta", glyph: "த", name: "தமிழ்" },
  { code: "kn", glyph: "ಕ", name: "ಕನ್ನಡ" },
  { code: "ml", glyph: "മ", name: "മലയാളം" },
  { code: "bn", glyph: "বা", name: "বাংলা" },
  { code: "mr", glyph: "म", name: "मराठी" },
  { code: "gu", glyph: "ગુ", name: "ગુજરાતી" },
  { code: "pa", glyph: "ਪੰ", name: "ਪੰਜਾਬੀ" },
  { code: "or", glyph: "ଓ", name: "ଓଡ଼ିଆ" },
  { code: "as", glyph: "অ", name: "অসমীয়া" },
];

export function isLanguageCode(value: string | null): value is LanguageCode {
  return value !== null && LANGUAGES.some((language) => language.code === value);
}

export function makeTranslator(language: LanguageCode): TFunction {
  return (key, params = {}, section = "ui") => {
    const selected = locales[language][section][key];
    const template = selected ?? locales.en[section][key] ?? key;
    return Object.entries(params).reduce(
      (text, [name, value]) => text.split(`{${name}}`).join(String(value)),
      template,
    );
  };
}

export function localeMeta(language: LanguageCode) {
  return locales[language];
}

export function languageIsDraft(language: LanguageCode) {
  return locales[language]._status.startsWith("machine-draft");
}

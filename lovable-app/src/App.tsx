import { useCallback, useEffect, useMemo, useRef, useState } from "react";
import { Check, ChevronDown, Download, Home as HomeIcon, MapPin, Share2, Volume2 } from "lucide-react";
import engineData from "./data/engine-data.json";
import { advisorFor, hasStateKnowledge, stateNameOf, stateShare, type KnowledgeMode } from "./lib/state-knowledge";
import fieldsArt from "./assets/fields.svg";
import { Advisor, type AdviceResult, type CropAdvice, type EngineData, type Reason, type Season } from "./lib/engine";
import { PLACES, buildRequest, fetchNasaClimate, fieldClimate, nearestDistrict, plainStateName, seasonClimate } from "./lib/climate";
import { CLASSES, type PhClass } from "./lib/classes";
import { CROP_EMOJI, LAND_EMOJI } from "./lib/crop-icons";
import { EMPTY_FIELD, loadFields, loadLanguage, saveFields, saveLanguage, type Field, type LandType } from "./lib/fields";
import { LANGUAGES, isLanguageCode, languageIsDraft, localeMeta, makeTranslator, type LanguageCode } from "./i18n";

const CROPS = (engineData as unknown as EngineData).crops;
const SEASONS: Season[] = ["kharif", "rabi", "zaid"];
const LAND_EDGE: Record<LandType, string> = { wet: "#2f7d8c", dry: "#b07a1e", garden: "#2e7a33", hill: "#6b5b8c" };
const STEPS = 8;

type Screen = "lang" | "home" | "field" | "advice" | "result";
interface Nav {
  screen: Screen;
  step: number;
  draft: Field;
  fieldId: string | null;
  season: Season | null;
  prev: string | null;
}
const HOME_NAV: Nav = { screen: "home", step: 0, draft: EMPTY_FIELD, fieldId: null, season: null, prev: null };
const newId = () => `f${Date.now().toString(36)}${Math.random().toString(36).slice(2, 6)}`;
const shortSeason = (label: string) => label.split(" (")[0];

export function App() {
  const stored = loadLanguage();
  const [lang, setLang] = useState<LanguageCode>(isLanguageCode(stored) ? stored : "en");
  const [fields, setFields] = useState<Field[]>(loadFields);
  const [nav, setNav] = useState<Nav>(isLanguageCode(stored) ? HOME_NAV : { ...HOME_NAV, screen: "lang" });
  const [returnTo, setReturnTo] = useState<Nav | null>(null);
  const [banner, setBanner] = useState<string | null>(null);
  const [confirmRemove, setConfirmRemove] = useState(false);
  const [installEvent, setInstallEvent] = useState<Event & { prompt?: () => Promise<void> } | null>(null);
  const [installed, setInstalled] = useState(false);
  const climateRef = useRef<HTMLDivElement>(null);
  const t = useMemo(() => makeTranslator(lang), [lang]);

  useEffect(() => {
    document.documentElement.lang = lang;
  }, [lang]);

  // History: one entry per screen change; popstate restores the snapshot.
  useEffect(() => {
    history.replaceState(nav, "");
    const onPop = (e: PopStateEvent) => {
      if (e.state && typeof e.state === "object" && "screen" in e.state) setNav(e.state as Nav);
      else setNav(HOME_NAV);
    };
    window.addEventListener("popstate", onPop);
    const onInstall = (e: Event) => {
      e.preventDefault();
      setInstallEvent(e);
    };
    window.addEventListener("beforeinstallprompt", onInstall);
    window.addEventListener("appinstalled", () => setInstalled(true));
    if (window.matchMedia("(display-mode: standalone)").matches) setInstalled(true);
    return () => {
      window.removeEventListener("popstate", onPop);
      window.removeEventListener("beforeinstallprompt", onInstall);
    };
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, []);

  const go = useCallback((next: Nav, replace = false) => {
    setNav(next);
    setConfirmRemove(false);
    if (replace) history.replaceState(next, "");
    else history.pushState(next, "");
    window.scrollTo({ top: 0 });
  }, []);

  const flash = useCallback((message: string, ms = 4000) => {
    setBanner(message);
    window.setTimeout(() => setBanner((b) => (b === message ? null : b)), ms);
  }, []);

  const chooseLanguage = (code: LanguageCode) => {
    setLang(code);
    saveLanguage(code);
    if (returnTo) {
      const back = returnTo;
      setReturnTo(null);
      go(back, true);
    } else go(HOME_NAV);
  };

  const openLanguage = () => {
    setReturnTo(nav);
    go({ ...nav, screen: "lang" });
  };

  const persist = (next: Field[]) => {
    setFields(next);
    saveFields(next);
  };

  const saveDraft = (draft: Field) => {
    const name = draft.name.trim() || t("field_default_name");
    const field = { ...draft, name, id: draft.id || newId() };
    const exists = fields.some((f) => f.id === field.id);
    persist(exists ? fields.map((f) => (f.id === field.id ? field : f)) : [...fields, field]);
    go(HOME_NAV);
    flash(t("saved_on_phone"));
  };

  const listen = () => {
    const text = document.querySelector("main")?.textContent ?? "";
    const synth = window.speechSynthesis;
    if (!synth || !text.trim()) return flash(t("voice_missing"));
    const bcp = localeMeta(lang)._bcp47;
    const voices = synth.getVoices();
    if (voices.length && !voices.some((v) => v.lang.toLowerCase().startsWith(bcp.slice(0, 2).toLowerCase()))) return flash(t("voice_missing"));
    synth.cancel();
    const u = new SpeechSynthesisUtterance(text);
    u.lang = bcp;
    synth.speak(u);
  };

  const install = async () => {
    const ev = installEvent as unknown as { prompt: () => Promise<void> } | null;
    if (ev) await ev.prompt();
    setInstallEvent(null);
  };

  const ctx: Ctx = { t, lang, go, nav, flash, saveDraft, fields, persist, confirmRemove, setConfirmRemove, climateRef };
  const showHeader = nav.screen !== "lang";
  const draftBadge = languageIsDraft(lang) && nav.screen !== "lang";

  return (
    <div className="min-h-screen pb-32 text-ink">
      {showHeader && (
        <header className="sticky top-0 z-20 border-b-2 border-rule bg-surface/95 backdrop-blur">
          <div className="mx-auto flex max-w-[34rem] items-center gap-2 px-3 py-2 md:max-w-[56rem]">
            <button className="tap flex items-center gap-2 rounded-full border-2 border-rule bg-surface px-2 pr-3" onClick={openLanguage} aria-label={t("choose_language")}>
              <span className="grid h-9 w-9 place-items-center rounded-full bg-ink text-lg font-extrabold text-surface">{LANGUAGES.find((l) => l.code === lang)?.glyph}</span>
              <span className="font-bold">{LANGUAGES.find((l) => l.code === lang)?.name}</span>
            </button>
            <span className="flex-1" />
            <button className="tap grid w-12 place-items-center rounded-full border-2 border-rule" onClick={() => go(HOME_NAV)} aria-label={t("home")}>
              <HomeIcon size={22} />
            </button>
            <button className="tap flex items-center gap-1 rounded-full border-2 border-rule px-3 font-bold" onClick={listen}>
              <Volume2 size={20} /> {t("listen")}
            </button>
          </div>
        </header>
      )}
      {banner && (
        <div role="status" className="mx-auto mt-3 max-w-[34rem] rounded-row border-2 border-rule bg-warnbg px-4 py-2 font-bold text-amber md:max-w-[56rem]">
          {banner}
        </div>
      )}
      {draftBadge && (
        <div className="mx-auto mt-2 max-w-[34rem] px-3 md:max-w-[56rem]">
          <span className="inline-block rounded-full border-2 border-rule bg-warnbg px-3 py-0.5 text-sm font-bold text-amber">{t("draft_badge")}</span>
        </div>
      )}
      <main className="mx-auto max-w-[34rem] px-3 md:max-w-[56rem]">
        {nav.screen === "lang" && <LanguageScreen ctx={ctx} onPick={chooseLanguage} />}
        {nav.screen === "home" && <HomeScreen ctx={ctx} installable={!!installEvent && !installed} onInstall={install} installed={installed} />}
        {nav.screen === "field" && <FieldWizard ctx={ctx} />}
        {nav.screen === "advice" && <AdviceFlow ctx={ctx} />}
        {nav.screen === "result" && <ResultScreen ctx={ctx} />}
      </main>
    </div>
  );
}

interface Ctx {
  t: ReturnType<typeof makeTranslator>;
  lang: LanguageCode;
  go: (n: Nav, replace?: boolean) => void;
  nav: Nav;
  flash: (m: string, ms?: number) => void;
  saveDraft: (f: Field) => void;
  fields: Field[];
  persist: (f: Field[]) => void;
  confirmRemove: boolean;
  setConfirmRemove: (v: boolean) => void;
  climateRef: React.RefObject<HTMLDivElement>;
}

/* ---------- shared UI ---------- */
function BottomBar({ children }: { children: React.ReactNode }) {
  return (
    <div className="fixed inset-x-0 bottom-0 z-20 border-t-2 border-rule bg-surface" style={{ boxShadow: "var(--bar-shadow)" }}>
      <div className="mx-auto flex max-w-[34rem] items-center gap-3 px-3 py-3 md:max-w-[56rem]">{children}</div>
    </div>
  );
}
function Primary({ children, onClick, disabled }: { children: React.ReactNode; onClick: () => void; disabled?: boolean }) {
  return (
    <button disabled={disabled} onClick={onClick} className="bar-primary h-14 flex-1 rounded-full bg-haldi px-6 text-lg font-extrabold text-onhaldi disabled:opacity-50">
      {children}
    </button>
  );
}
function Ghost({ children, onClick }: { children: React.ReactNode; onClick: () => void }) {
  return (
    <button onClick={onClick} className="tap h-14 rounded-full border-2 border-rule bg-surface px-5 font-bold">
      {children}
    </button>
  );
}
function Option({ selected, onClick, icon, label, swatch }: { selected: boolean; onClick: () => void; icon?: string; label: string; swatch?: string }) {
  return (
    <button
      onClick={onClick}
      aria-pressed={selected}
      className={`tap flex w-full items-center gap-3 rounded-row border-2 px-4 py-3 text-left text-lg font-bold ${selected ? "border-ink bg-haldi text-onhaldi" : "border-rule bg-surface"}`}
    >
      {swatch && <span className="h-7 w-7 rounded-full border-2 border-ink" style={{ background: swatch }} />}
      {icon && <span className="text-[40px] leading-none">{icon}</span>}
      <span className="flex-1">{label}</span>
      {selected && <span className="grid h-7 w-7 place-items-center rounded-full bg-ink text-surface"><Check size={16} strokeWidth={4} /></span>}
    </button>
  );
}
const Heading = ({ children }: { children: React.ReactNode }) => {
  const long = typeof children === "string" && children.length > 60;
  return <h1 className={`mt-6 mb-4 leading-tight ${long ? "text-2xl" : "text-[2rem]"}`}>{children}</h1>;
};

/* ---------- language ---------- */
function LanguageScreen({ ctx, onPick }: { ctx: Ctx; onPick: (c: LanguageCode) => void }) {
  return (
    <div>
      <img src={fieldsArt} alt="" className="-mx-3 h-40 w-[calc(100%+1.5rem)] hero-img max-w-none object-cover md:mx-0 md:w-full" />
      <p className="eyebrow mt-5">Kharif &middot; Rabi &middot; Zaid</p>
      <div className="mt-3 flex items-center gap-3">
        <img src="icon-192.png" alt="" className="h-11 w-11 rounded" />
        <span className="font-display text-[clamp(2.4rem,10vw,4.2rem)] leading-none" style={{ fontFamily: "var(--display)" }}>Crop <em className="text-haldi">Advisor</em></span>
      </div>
      <h1 className="mt-5 mb-4 text-xl text-ink2">Choose your language / अपनी भाषा चुनें</h1>
      <div className="grid grid-cols-3 gap-3 md:grid-cols-4">
        {LANGUAGES.map((l) => (
          <button
            key={l.code}
            onClick={() => onPick(l.code)}
            className={`tap flex flex-col items-center gap-1 rounded-card border-2 px-2 py-4 ${ctx.lang === l.code ? "border-ink bg-haldi text-onhaldi" : "border-rule bg-surface"}`}
          >
            <span className="text-4xl font-extrabold leading-none">{l.glyph}</span>
            <span className="text-base font-bold">{l.name}</span>
          </button>
        ))}
      </div>
      <p className="mt-8 text-sm text-ink2">Lettering: Baloo by Ek Type (SIL OFL). Climate: NASA POWER (CC BY 4.0). Districts: geoBoundaries (ODbL).</p>
    </div>
  );
}

/* ---------- home ---------- */
function HomeScreen({ ctx, installable, onInstall, installed }: { ctx: Ctx; installable: boolean; onInstall: () => void; installed: boolean }) {
  const { t, fields, go } = ctx;
  return (
    <div>
      <img src={fieldsArt} alt="" className="-mx-3 mb-3 h-28 w-[calc(100%+1.5rem)] hero-img max-w-none object-cover md:mx-0 md:w-full" />
      <h1 className="text-[clamp(1.9rem,7vw,2.8rem)] leading-[1.1]">{t("home_title")}</h1>
      <p className="mb-4 text-ink2">{t("tagline")}</p>
      {fields.length === 0 ? (
        <div className="rounded-card border-2 border-rule bg-surface p-6 text-center">
          <div className="text-6xl">🧑‍🌾</div>
          <p className="mt-2 text-lg font-bold">{t("home_empty")}</p>
        </div>
      ) : (
        <div className="grid gap-3 md:grid-cols-2">
          {fields.map((f) => (
            <div key={f.id} className="rounded-card border-2 border-rule bg-surface p-4" style={{ borderLeft: `8px solid ${f.land ? LAND_EDGE[f.land] : "var(--rule)"}` }}>
              <div className="flex items-center gap-3">
                <span className="text-[40px] leading-none">{f.land ? LAND_EMOJI[f.land] : "🌱"}</span>
                <div>
                  <div className="text-xl font-extrabold">{f.name}</div>
                  <div className="text-ink2">
                    {[f.land ? t(`land_${f.land}`) : null, f.districtIndex !== null ? PLACES.districts[f.districtIndex][0] : null, f.area ? `${f.area} ${t("acres")}` : null].filter(Boolean).join(" · ")}
                  </div>
                </div>
              </div>
              <div className="mt-3 flex gap-2">
                <button className="tap h-12 flex-1 rounded-full bg-haldi font-extrabold text-onhaldi" onClick={() => go({ ...HOME_NAV, screen: "advice", step: 0, fieldId: f.id })}>{t("see_crops")}</button>
                <button className="tap h-12 rounded-full border-2 border-rule px-5 font-bold" onClick={() => go({ ...HOME_NAV, screen: "field", step: 0, draft: f, fieldId: f.id })}>{t("edit")}</button>
              </div>
            </div>
          ))}
        </div>
      )}
      <p className="mt-5 text-sm text-ink2">{t("privacy_local")}</p>
      {!installed && <p className="mt-2 text-sm text-ink2">{t("install_hint")}</p>}
      {installable && (
        <button className="tap mt-3 flex items-center gap-2 rounded-full border-2 border-rule px-4 font-bold" onClick={onInstall}>
          <Download size={18} /> {t("install_app")}
        </button>
      )}
      <BottomBar>
        <Primary onClick={() => go({ ...HOME_NAV, screen: "field", step: 0, draft: { ...EMPTY_FIELD }, fieldId: null })}>{t("add_field")}</Primary>
      </BottomBar>
    </div>
  );
}

/* ---------- field wizard ---------- */
function FieldWizard({ ctx }: { ctx: Ctx }) {
  const { t, nav, go, saveDraft, fields, persist, confirmRemove, setConfirmRemove, climateRef } = ctx;
  const f = nav.draft;
  const step = nav.step;
  const set = (patch: Partial<Field>, replace = true) => go({ ...nav, draft: { ...f, ...patch } }, replace);
  const last = step === STEPS - 1;
  const [gpsBusy, setGpsBusy] = useState(false);

  const canNext = step !== 1 || f.districtIndex !== null || f.climate !== null;
  const next = () => (last ? saveDraft(f) : go({ ...nav, step: step + 1 }));
  const back = () => (step === 0 ? history.back() : history.back());

  const pickLand = (land: LandType) => {
    const defaults: Partial<Field> = {};
    if (land === "wet") Object.assign(defaults, { drainage: "poor", texture: "heavy" });
    if (land === "dry") defaults.irrigation = "rainfed";
    if (land === "garden") defaults.irrigation = "irrigated";
    if (land === "hill") defaults.drainage = "good";
    set({ land, ...defaults });
  };

  const useGps = () => {
    if (!navigator.geolocation) return ctx.flash(t("gps_failed"));
    setGpsBusy(true);
    navigator.geolocation.getCurrentPosition(
      async (pos) => {
        const lat = Math.round(pos.coords.latitude * 10) / 10;
        const lon = Math.round(pos.coords.longitude * 10) / 10;
        const n = nearestDistrict(lat, lon);
        const live = navigator.onLine ? await fetchNasaClimate(lat, lon) : null;
        setGpsBusy(false);
        if (!n) return ctx.flash(t("gps_failed"));
        set({ lat, lon, stateIndex: n.district[1], districtIndex: n.index, climate: live, climateSource: live ? "live" : "district" });
        window.setTimeout(() => climateRef.current?.scrollIntoView({ behavior: "smooth", block: "center" }), 100);
      },
      () => {
        setGpsBusy(false);
        ctx.flash(t("gps_failed"));
      },
      { timeout: 10000 },
    );
  };

  const onEnter = (e: React.KeyboardEvent) => {
    if (e.key === "Enter" && (e.target as HTMLElement).tagName === "INPUT") {
      e.preventDefault();
      document.querySelector<HTMLButtonElement>(".bar-primary")?.click();
    }
  };

  const questions = ["q_land", "q_where", "q_irrigation", "q_ph", "q_texture", "q_drain", "q_salt", "q_npk"];
  const num = (v: string) => (v === "" ? null : Number(v));
  const opts = <T extends string>(key: keyof Field, prefix: string, values: T[]) =>
    values.map((v) => <Option key={v} selected={f[key] === v} label={t(`${prefix}_${v}`)} onClick={() => set({ [key]: f[key] === v ? null : v } as Partial<Field>)} />);
  const climate = fieldClimate(f);
  const place = f.districtIndex !== null ? PLACES.districts[f.districtIndex][0] : "";
  const sc = climate ? seasonClimate(climate, "kharif") : null;

  return (
    <div onKeyDown={onEnter}>
      <div className="mt-4 flex items-center gap-1" aria-hidden>
        {Array.from({ length: STEPS }).map((_, i) => (
          <span key={i} className={`h-[2px] flex-1 ${i < step ? "bg-ink/60" : i === step ? "bg-haldi" : "bg-rule"}`} />
        ))}
      </div>
      <p className="mono mt-2 text-ink2">{t("step_of", { n: step + 1, total: STEPS })}</p>
      <Heading>{t(questions[step])}</Heading>

      {step === 0 && (
        <div className="space-y-4">
          <label className="block">
            <span className="font-bold">{t("field_name")}</span>
            <input className="tap mt-1 w-full rounded-row border-2 border-rule bg-surface px-4 text-lg" value={f.name} placeholder={t("field_name_hint")} onChange={(e) => set({ name: e.target.value })} />
          </label>
          <div className="grid gap-3 md:grid-cols-2">
            {(["wet", "dry", "garden", "hill"] as LandType[]).map((l) => (
              <Option key={l} selected={f.land === l} icon={LAND_EMOJI[l]} label={t(`land_${l}`)} onClick={() => pickLand(l)} />
            ))}
          </div>
          <label className="block">
            <span className="font-bold">{t("area")} ({t("acres")})</span>
            <input type="number" inputMode="decimal" min={0} className="tap mt-1 w-full rounded-row border-2 border-rule bg-surface px-4 text-lg" value={f.area ?? ""} onChange={(e) => set({ area: num(e.target.value) })} />
          </label>
          {fields.some((x) => x.id === f.id) && (
            <button className="tap text-laterite underline" onClick={() => (confirmRemove ? (persist(fields.filter((x) => x.id !== f.id)), go(HOME_NAV)) : setConfirmRemove(true))}>
              {confirmRemove ? t("tap_again") : t("remove_field")}
            </button>
          )}
        </div>
      )}

      {step === 1 && (
        <div className="space-y-4">
          <button className="tap flex w-full items-center justify-center gap-2 rounded-full border-2 border-ink bg-surface px-4 py-3 text-lg font-extrabold" onClick={useGps} disabled={gpsBusy}>
            <MapPin size={20} /> {gpsBusy ? t("loading") : t("use_gps")}
          </button>
          <p className="text-sm text-ink2">{t("gps_note")}</p>
          <div className="grid gap-3 md:grid-cols-2">
            <select aria-label={t("pick_state")} className="tap w-full min-w-0 rounded-row border-2 border-rule bg-surface px-3 text-lg" value={f.stateIndex ?? ""} onChange={(e) => set({ stateIndex: e.target.value === "" ? null : Number(e.target.value), districtIndex: null, climate: null, climateSource: "district" })}>
              <option value="">{t("pick_state")}</option>
              {PLACES.states.map((s, i) => (
                <option key={s} value={i}>{plainStateName(s)}</option>
              ))}
            </select>
            <select
              aria-label={t("pick_district")}
              className="tap w-full min-w-0 rounded-row border-2 border-rule bg-surface px-3 text-lg"
              disabled={f.stateIndex === null}
              value={f.districtIndex ?? ""}
              onChange={(e) => {
                set({ districtIndex: e.target.value === "" ? null : Number(e.target.value), climate: null, climateSource: "district" });
                window.setTimeout(() => climateRef.current?.scrollIntoView({ behavior: "smooth", block: "center" }), 100);
              }}
            >
              <option value="">{t("pick_district")}</option>
              {PLACES.districts.map((d, i) => (d[1] === f.stateIndex ? <option key={i} value={i}>{d[0]}</option> : null))}
            </select>
          </div>
          {climate && sc && (
            <div ref={climateRef} className="rounded-card border-2 border-rule bg-surface p-4">
              <h2 className="text-xl">{t("clim_title")}</h2>
              <ul className="mt-2 space-y-1">
                <li>{t("clim_temp", { lo: Math.min(...climate.tempMonthly).toFixed(1), hi: Math.max(...climate.tempMonthly).toFixed(1) })}</li>
                <li>{t("clim_rain", { mm: sc.annualRain })}</li>
                <li>{t("clim_humid", { pct: sc.humidity })}</li>
              </ul>
              <p className="mt-2 text-sm text-ink2">{t(f.climateSource === "live" ? "clim_source_live" : "clim_source_district", { place })}</p>
              <p className="mt-1 text-sm text-ink2">{t("clim_hills")}</p>
            </div>
          )}
          <label className="block">
            <span className="font-bold">{t("rain_override")}</span>
            <input type="number" inputMode="numeric" min={0} max={12000} className="tap mt-1 w-full rounded-row border-2 border-rule bg-surface px-4 text-lg" value={f.rainOverride ?? ""} onChange={(e) => set({ rainOverride: e.target.value === "" ? null : Math.max(0, Math.min(12000, Number(e.target.value))) })} />
          </label>
        </div>
      )}

      {step === 2 && <div className="grid gap-3">{opts("irrigation", "irr", ["irrigated", "rainfed"])}</div>}

      {step === 3 && (
        <div className="space-y-3">
          {(["acidic", "neutral", "alkaline"] as PhClass[]).map((c) => (
            <Option key={c} selected={f.phClass === c && f.phCard === null} swatch={{ acidic: "#d9822b", neutral: "#6a9a4f", alkaline: "#3f6fb0" }[c]} label={t(`ph_${c}`)} onClick={() => set({ phClass: f.phClass === c ? null : c, phCard: null })} />
          ))}
          <label className="block">
            <span className="font-bold">{t("ph_card")}</span>
            <input type="number" inputMode="decimal" step="0.1" min={CLASSES.ph_card_range[0]} max={CLASSES.ph_card_range[1]} className="tap mt-1 w-full rounded-row border-2 border-rule bg-surface px-4 text-lg" value={f.phCard ?? ""} onChange={(e) => set({ phCard: e.target.value === "" ? null : Number(e.target.value) })} />
          </label>
        </div>
      )}

      {step === 4 && <div className="grid gap-3">{opts("texture", "texture", ["light", "medium", "heavy"])}</div>}
      {step === 5 && <div className="grid gap-3">{opts("drainage", "drain", ["poor", "good", "excessive"])}</div>}
      {step === 6 && <div className="grid gap-3">{opts("salinity", "salt", ["low", "medium", "high"])}</div>}

      {step === 7 && (
        <div className="grid gap-3 md:grid-cols-3">
          {(["n", "p", "k"] as const).map((k) => (
            <label key={k} className="block">
              <span className="font-bold">{t(`npk_${k}`)}</span>
              <input type="number" inputMode="decimal" min={0} className="tap mt-1 w-full rounded-row border-2 border-rule bg-surface px-4 text-lg" value={f[k] ?? ""} onChange={(e) => set({ [k]: num(e.target.value) } as Partial<Field>)} />
            </label>
          ))}
        </div>
      )}

      {step >= 2 && !last && (
        <button className="tap mt-5 text-ink2 underline" onClick={() => saveDraft(f)}>{t("save_field")}</button>
      )}

      <BottomBar>
        <Ghost onClick={back}>{t("back")}</Ghost>
        <Primary onClick={next} disabled={!canNext}>{last ? t("save_field") : t("next")}</Primary>
      </BottomBar>
    </div>
  );
}

/* ---------- advice flow ---------- */
function AdviceFlow({ ctx }: { ctx: Ctx }) {
  const { t, nav, go } = ctx;
  const field = ctx.fields.find((f) => f.id === nav.fieldId);
  if (!field) return null;
  const step = nav.step;
  return (
    <div>
      <p className="mono mt-4 text-ink2">{t("step_of", { n: step + 1, total: 2 })}</p>
      <Heading>{step === 0 ? t("q_season") : t("q_prev")}</Heading>
      {step === 0 ? (
        <div className="grid gap-3">
          {SEASONS.map((s) => (
            <Option key={s} selected={nav.season === s} label={t(`season_${s}`)} onClick={() => go({ ...nav, season: s, step: 1 })} />
          ))}
        </div>
      ) : (
        <div className="grid grid-cols-2 gap-3 md:grid-cols-4">
          <Option selected={nav.prev === null} label={t("prev_none")} onClick={() => go({ ...nav, prev: null }, true)} />
          {CROPS.map((c) => (
            <Option key={c} selected={nav.prev === c} icon={CROP_EMOJI[c]} label={t(c, {}, "crops")} onClick={() => go({ ...nav, prev: c }, true)} />
          ))}
        </div>
      )}
      <BottomBar>
        <Ghost onClick={() => history.back()}>{t("back")}</Ghost>
        {step === 1 && <Primary onClick={() => go({ ...nav, screen: "result", step: 0 })}>{t("show_crops")}</Primary>}
      </BottomBar>
    </div>
  );
}

/* ---------- result ---------- */
function reasonText(t: Ctx["t"], r: Reason, kind: "reason" | "note") {
  const o = r.optimum ?? [0, 0];
  const best = (r.classes ?? []).map((c) => t(`cls_${c}`)).join(" / ");
  const fmt = (n: number) => String(Math.round(n * 10) / 10);
  return t(`${kind}_${r.code}`, { lo: fmt(o[0]), hi: fmt(o[1]), best });
}

function CropRow({ a, t, hero, local }: { a: CropAdvice; t: Ctx["t"]; hero?: boolean; local?: string | null }) {
  const [open, setOpen] = useState(false);
  const has = a.reasons.length > 0 || a.notes.length > 0;
  return (
    <li className="rounded-row border-2 border-rule bg-surface p-3">
      <div className="flex items-center gap-3">
        <span className={hero ? "text-[56px] leading-none" : "text-[40px] leading-none"}>{CROP_EMOJI[a.crop] ?? "🌱"}</span>
        <span className={`flex-1 ${hero ? "text-[28px]" : "text-xl"}`}><span className="font-extrabold">{t(a.crop, {}, "crops")}</span>{local && <span className="block text-sm text-ink2">{local}</span>}</span>
        {!hero && has && (
          <button className="tap flex items-center gap-1 rounded-full border-2 border-rule px-3 text-sm font-bold" aria-expanded={open} onClick={() => setOpen(!open)}>
            {t("why")} <ChevronDown size={16} className={open ? "rotate-180" : ""} />
          </button>
        )}
      </div>
      {(hero || open) && has && (
        <ul className="mt-2 list-disc space-y-1 pl-6 text-ink2">
          {a.reasons.map((r, i) => <li key={`r${i}`}>{reasonText(t, r, "reason")}</li>)}
          {a.notes.map((r, i) => <li key={`n${i}`}>{reasonText(t, r, "note")}</li>)}
        </ul>
      )}
    </li>
  );
}

function Fold({ title, children }: { title: string; children: React.ReactNode }) {
  return (
    <details className="rounded-card border-2 border-rule bg-surface p-4">
      <summary className="cursor-pointer text-lg font-extrabold">{title}</summary>
      <div className="mt-2">{children}</div>
    </details>
  );
}

export function runAdvice(field: Field, season: Season, prev: string | null, mode: KnowledgeMode = "national"): AdviceResult {
  return advisorFor(field, mode).advise(buildRequest(field, season, prev));
}

function ResultScreen({ ctx }: { ctx: Ctx }) {
  const { t, nav, go, flash } = ctx;
  const field = ctx.fields.find((f) => f.id === nav.fieldId);
  const [showUnfit, setShowUnfit] = useState(false);
  const season = nav.season ?? "kharif";
  const [mode, setMode] = useState<KnowledgeMode>("national");
  const stateName = field ? stateNameOf(field) : null;
  const canState = hasStateKnowledge(stateName);
  const result = useMemo(() => (field ? runAdvice(field, season, nav.prev, canState ? mode : "national") : null), [field, season, nav.prev, mode, canState]);
  if (!field || !result) return null;
  const climate = fieldClimate(field);
  const sc = climate ? seasonClimate(climate, season) : null;
  const localNote = (crop: string): string | null => {
    if (!(canState && mode === "state")) return null;
    const share = stateShare(stateName, crop);
    if (share === null) return null;
    return share < 0.5 ? t("kn_rare", { state: stateName ?? "" }) : t("kn_share", { pct: share < 10 ? share.toFixed(1) : Math.round(share), state: stateName ?? "" });
  };
  const tiers = (tier: string) => result.advice.filter((a) => a.tier === tier);
  const good = tiers("good");
  const marginal = tiers("marginal");
  const unfit = tiers("unfit");
  const names = (list: CropAdvice[]) => list.map((a) => t(a.crop, {}, "crops")).join(", ");

  const share = async () => {
    const text = [`${t("results_title")} – ${field.name}`, good.length ? `${t("tier_good")}: ${names(good)}` : "", marginal.length ? `${t("tier_marginal")}: ${names(marginal)}` : "", t("notice_not_validated")].filter(Boolean).join("\n");
    try {
      if (navigator.share) await navigator.share({ title: t("app_title"), text });
      else {
        await navigator.clipboard.writeText(text);
        flash(t("copied"));
      }
    } catch (e) {
      if ((e as Error).name === "AbortError") return;
      try {
        await navigator.clipboard.writeText(text);
        flash(t("copied"));
      } catch {
        flash(t("error_generic"));
      }
    }
  };

  const answers = [
    field.land && t(`land_${field.land}`),
    field.irrigation && t(`irr_${field.irrigation}`),
    field.phCard !== null ? `pH ${field.phCard}` : field.phClass && t(`ph_${field.phClass}`),
    field.texture && t(`texture_${field.texture}`),
    field.drainage && t(`drain_${field.drainage}`),
    field.salinity && t(`salt_${field.salinity}`),
  ].filter(Boolean) as string[];

  return (
    <div>
      <h1 className="mt-6 text-[clamp(1.9rem,7vw,2.8rem)] leading-[1.1]">{t("results_title")} <span className="text-ink2">· {field.name}</span></h1>
      <div className="mt-3 flex flex-wrap gap-2" role="group" aria-label={t("other_season")}>
        {SEASONS.map((s) => (
          <button key={s} onClick={() => go({ ...nav, season: s }, true)} aria-pressed={season === s} className={`tap flex items-center gap-1 rounded-full border-2 px-4 font-extrabold ${season === s ? "border-ink bg-haldi text-onhaldi" : "border-rule bg-surface"}`}>
            {season === s && <Check size={16} strokeWidth={4} />} {shortSeason(t(`season_${s}`))}
          </button>
        ))}
      </div>
      {canState && (
        <div className="mt-4">
          <p className="mono text-ink2">{t("kn_title")}</p>
          <div className="mt-2 flex flex-wrap gap-2" role="group" aria-label={t("kn_title")}>
            {(["national", "state"] as KnowledgeMode[]).map((m) => (
              <button key={m} onClick={() => setMode(m)} aria-pressed={mode === m} className={`tap flex items-center gap-1 rounded-full border-2 px-4 font-extrabold ${mode === m ? "border-ink bg-haldi text-onhaldi" : "border-rule bg-surface"}`}>
                {mode === m && <Check size={16} strokeWidth={4} />} {m === "national" ? t("kn_national") : t("kn_state", { state: stateName ?? "" })}
              </button>
            ))}
          </div>
          {mode === "state" && <p className="mt-2 text-sm text-ink2">{t("kn_note", { state: stateName ?? "" })}</p>}
        </div>
      )}

      {result.abstained ? (
        <div className="mt-5 rounded-card border-2 border-rule bg-warnbg p-5">
          <h2 className="text-2xl">{t("abstain_title")}</h2>
          <p className="mt-1">{t("abstain_body")}</p>
          {!climate && <p className="mt-2 font-bold text-amber">{t("no_place")}</p>}
        </div>
      ) : (
        <div className="mt-5 grid gap-4 md:grid-cols-2">
          <section className="reveal rounded-card border-2 border-rule bg-goodbg p-4">
            <h2 className="text-xl text-paddy">✅ {t("tier_good")}</h2>
            {good.length ? <ul className="mt-2 space-y-2">{good.map((a) => <CropRow key={a.crop} a={a} t={t} hero local={localNote(a.crop)} />)}</ul> : <p className="mt-2 text-ink2">{t("no_crops_in_tier")}</p>}
          </section>
          <section className="reveal rounded-card border-2 border-rule bg-warnbg p-4">
            <h2 className="text-xl text-amber">⚠️ {t("tier_marginal")}</h2>
            {marginal.length ? <ul className="mt-2 space-y-2">{marginal.map((a) => <CropRow key={a.crop} a={a} t={t} local={localNote(a.crop)} />)}</ul> : <p className="mt-2 text-ink2">{t("no_crops_in_tier")}</p>}
          </section>
          <section className="reveal rounded-card border-2 border-rule bg-badbg p-4 md:col-span-2">
            <button className="flex w-full items-center justify-between text-left" aria-expanded={showUnfit} onClick={() => setShowUnfit(!showUnfit)}>
              <h2 className="text-xl text-laterite">❌ {t("tier_unfit")} ({unfit.length})</h2>
              <ChevronDown className={showUnfit ? "rotate-180" : ""} />
            </button>
            {showUnfit && <ul className="mt-2 grid gap-2 md:grid-cols-2">{unfit.map((a) => <CropRow key={a.crop} a={a} t={t} local={localNote(a.crop)} />)}</ul>}
          </section>
        </div>
      )}

      {result.notices.filter((n) => n !== "not_validated").map((n) => (
        <p key={n} className="mt-3 font-bold text-amber">{t(`notice_${n}`)}</p>
      ))}
      <div className="mt-5 rounded-card border-2 border-dashed border-laterite p-4 font-bold text-laterite" role="note">
        {t("notice_not_validated")}
      </div>

      {sc && (
        <div className="mt-4 rounded-card border-2 border-rule bg-surface p-4">
          <h2 className="text-xl">{t("clim_title_season")}</h2>
          <ul className="mt-1 space-y-1">
            <li>{t("clim_temp", { lo: sc.tLo, hi: sc.tHi })}</li>
            <li>{t("clim_rain", { mm: field.rainOverride ?? sc.annualRain })}</li>
            <li>{t("clim_humid", { pct: sc.humidity })}</li>
          </ul>
        </div>
      )}
      {!climate && <p className="mt-3 text-amber">{t("no_place")}</p>}

      <div className="mt-4 grid gap-3">
        <Fold title={t("used_title")}>
          <ul className="list-disc pl-6">{result.factors_used.map((f) => <li key={f}>{t(f, {}, "factors")}</li>)}</ul>
        </Fold>
        <Fold title={t("missing_title")}>
          <ul className="list-disc pl-6 text-ink2">{result.factors_missing.map((f) => <li key={f}>{t(f, {}, "factors")}</li>)}</ul>
        </Fold>
        <Fold title={t("your_answers")}>
          <p>{answers.length ? answers.join(" · ") : "–"}</p>
        </Fold>
      </div>

      <BottomBar>
        <Ghost onClick={() => go(HOME_NAV)}>{t("home_title")}</Ghost>
        <button className="bar-primary tap flex h-14 flex-1 items-center justify-center gap-2 rounded-full bg-haldi px-6 text-lg font-extrabold text-onhaldi" onClick={share}>
          <Share2 size={20} /> {t("share")}
        </button>
      </BottomBar>
    </div>
  );
}

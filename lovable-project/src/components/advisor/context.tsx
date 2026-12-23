import { createContext, useContext, useEffect, useState, type ReactNode } from 'react';
import { useLocation, useNavigate } from '@tanstack/react-router';
import { EMPTY_FIELD, loadFields, saveFields, loadLanguage, saveLanguage, type Field } from '@/lib/fields';
import { isLanguageCode, makeTranslator, type LanguageCode } from '@/i18n';
import type { Season } from '@/lib/engine';
import { registerOfflineApp } from '@/lib/offline-app';

export type View = 'home' | 'language' | 'field' | 'advice' | 'results';
export interface Snapshot { view: View; step: number; draft: Field; season: Season; prev: string | null; returnView?: View; }
declare module '@tanstack/react-router' { interface HistoryState { advisor?: Snapshot; } }
const initial: Snapshot = { view: 'home', step: 1, draft: EMPTY_FIELD, season: 'kharif', prev: null };
function useAdvisorState() {
  const navigate = useNavigate();
  const location = useLocation();
  const [ready, setReady] = useState(false);
  const [language, setLanguage] = useState<LanguageCode>('en');
  const [hasLanguage, setHasLanguage] = useState(false);
  const [fields, setFields] = useState<Field[]>([]);
  const [snap, setSnap] = useState<Snapshot>(initial);
  const [banner, setBanner] = useState('');
  const [installed, setInstalled] = useState(false);
  const t = makeTranslator(language);
  useEffect(() => {
    const stored = loadLanguage();
    if (isLanguageCode(stored)) { setLanguage(stored); setHasLanguage(true); }
    setFields(loadFields());
    if (window.history.state?.advisor) setSnap(window.history.state.advisor);
    setInstalled(window.matchMedia('(display-mode: standalone)').matches || Boolean((navigator as Navigator & { standalone?: boolean }).standalone));
    setReady(true);
    void registerOfflineApp();
    const pop = (event: PopStateEvent) => { if (event.state?.advisor) setSnap(event.state.advisor); };
    window.addEventListener('popstate', pop);
    return () => window.removeEventListener('popstate', pop);
  }, []);
  useEffect(() => { document.documentElement.lang = language; }, [language]);
  useEffect(() => { if (location.state.advisor) setSnap(location.state.advisor); }, [location.state.key]);
  useEffect(() => { if (!banner) return; const timer = window.setTimeout(() => setBanner(''), 4000); return () => window.clearTimeout(timer); }, [banner]);
  function update(patch: Partial<Snapshot>) {
    const next = { ...snap, ...patch }; setSnap(next);
    window.history.replaceState({ ...window.history.state, advisor: next }, '');
  }
  function go(view: View, patch: Partial<Snapshot> = {}, replace = false) {
    const next = { ...snap, ...patch, view }; setSnap(next);
    const options = { state: { advisor: next }, replace };
    if (view === 'field') void navigate({ to: '/field/$step', params: { step: String(next.step) }, ...options });
    else if (view === 'advice') void navigate({ to: '/advice/$step', params: { step: String(next.step) }, ...options });
    else if (view === 'language') void navigate({ to: '/language', ...options });
    else if (view === 'results') void navigate({ to: '/results', ...options });
    else void navigate({ to: '/', ...options });
  }
  function chooseLanguage(code: LanguageCode) {
    try { saveLanguage(code); setLanguage(code); setHasLanguage(true);
      if (snap.returnView && snap.returnView !== 'language') window.history.back(); else go('home', {}, true);
    } catch { setBanner(t('error_generic')); }
  }
  function edit(draft?: Field) { go('field', { step: 1, draft: draft ? { ...draft } : { ...EMPTY_FIELD, id: crypto.randomUUID() } }); }
  function save() {
    const draft = { ...snap.draft, name: snap.draft.name.trim() || t('field_default_name') };
    const next = fields.some(f => f.id === draft.id) ? fields.map(f => f.id === draft.id ? draft : f) : [...fields, draft];
    try { saveFields(next); setFields(next); go('home', { draft }); setBanner(t('saved_on_phone')); } catch { setBanner(t('error_generic')); }
  }
  function remove() {
    const next = fields.filter(f => f.id !== snap.draft.id);
    try { saveFields(next); setFields(next); go('home'); } catch { setBanner(t('error_generic')); }
  }
  function back() { if (window.history.state?.advisor) window.history.back(); else go('home'); }
  return { ready, language, hasLanguage, fields, snap, t, update, go, chooseLanguage, edit, save, remove, back, banner, setBanner, installed };
}
const AdvisorContext = createContext<ReturnType<typeof useAdvisorState> | null>(null);
export function AdvisorProvider({ children }: { children: ReactNode }) { const value = useAdvisorState(); return <AdvisorContext.Provider value={value}>{children}</AdvisorContext.Provider>; }
export function useAdvisor() { const value = useContext(AdvisorContext); if (!value) throw new Error('AdvisorProvider missing'); return value; }

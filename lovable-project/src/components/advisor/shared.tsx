import { useEffect, useRef, type ReactNode } from 'react';
import { Home, Volume2, ArrowLeft, ArrowRight, Check, Sprout, Thermometer, Droplets, Wind } from 'lucide-react';
import { useLocation } from '@tanstack/react-router';
import { LANGUAGES, languageIsDraft, localeMeta } from '@/i18n';
import { fieldClimate, seasonClimate, PLACES } from '@/lib/climate';
import type { Field } from '@/lib/fields';
import type { Season } from '@/lib/engine';
import artwork from '@/assets/fields.svg.asset.json';
import { useAdvisor } from './context';
export function Hero({ compact = false }: { compact?: boolean }) { return <div className={`field-hero ${compact ? 'compact' : ''}`}><img src={artwork.url} alt="" width={1200} height={400} fetchPriority="high" /><div className="brand"><span className="brand-icon"><Sprout size={25}/></span><span>Crop Advisor</span></div></div>; }
export function Shell({ children }: { children: ReactNode }) {
  const a = useAdvisor(); const path = useLocation().pathname; const main = useRef<HTMLElement>(null);
  useEffect(() => { window.speechSynthesis?.cancel(); main.current?.focus({ preventScroll: true }); }, [path]);
  function listen() {
    const speech = window.speechSynthesis;
    const voice = speech?.getVoices().find(v => v.lang.toLowerCase() === localeMeta(a.language)._bcp47.toLowerCase()) ?? speech?.getVoices().find(v => v.lang.split('-')[0] === a.language);
    if (!speech || !voice) { a.setBanner(a.t('voice_missing')); return; }
    speech.cancel(); const utterance = new SpeechSynthesisUtterance(main.current?.innerText ?? ''); utterance.lang = localeMeta(a.language)._bcp47; utterance.voice = voice; speech.speak(utterance);
  }
  const lang = LANGUAGES.find(l => l.code === a.language);
  return <div className="advisor-shell" data-language={a.language}>
    {path !== '/language' && <header className="app-header"><div className="header-inner"><button className="language-chip" onClick={() => a.go('language', { returnView: a.snap.view })} aria-label={a.t('choose_language')}><span className="glyph-circle">{lang?.glyph}</span><span>{lang?.name}</span></button><div className="header-actions"><button className="icon-button" aria-label={a.t('home')} onClick={() => a.go('home')}><Home size={22}/></button><button className="secondary listen" onClick={listen}><Volume2 size={21}/><span>{a.t('listen')}</span></button></div></div></header>}
    {a.banner && <div className="status-banner" role="status">{a.banner}</div>}
    <main className="page" ref={main} tabIndex={-1}>{children}</main>
  </div>;
}
export function DraftBadge() { const { language, t } = useAdvisor(); return languageIsDraft(language) ? <div className="draft-badge">{t('draft_badge')}</div> : null; }
export function Heading({ children, subtitle }: { children: string; subtitle?: string }) { return <div className="heading"><DraftBadge/><h1 className={children.length > 60 ? 'long-heading' : ''}>{children}</h1>{subtitle && <p>{subtitle}</p>}</div>; }
export function BottomBar({ primary, onPrimary, disabled = false, back = true, onBack, backLabel }: { primary: string; onPrimary: () => void; disabled?: boolean; back?: boolean; onBack?: () => void; backLabel?: string }) { const a = useAdvisor(); return <footer className="bottom-bar"><div className={`bar-inner ${!back ? 'single' : ''}`}>{back && <button className="secondary" onClick={onBack ?? a.back}><ArrowLeft size={20}/>{backLabel ?? a.t('back')}</button>}<button className="primary" disabled={disabled} onClick={onPrimary}>{primary}<ArrowRight size={20}/></button></div></footer>; }
export function Option({ label, selected, onClick, icon, swatch }: { label: string; selected: boolean; onClick: () => void; icon?: ReactNode; swatch?: string }) { return <button type="button" className={`option ${selected ? 'selected' : ''}`} aria-pressed={selected} onClick={onClick}>{icon && <span className="option-emoji" aria-hidden>{icon}</span>}{swatch && <span className={`ph-swatch ${swatch}`} aria-hidden/>}<span>{label}</span><span className="option-tick" aria-hidden>{selected && <Check size={17}/>}</span></button>; }
export function ClimateCard({ field, season }: { field: Field; season?: Season }) {
  const { t } = useAdvisor(); const climate = fieldClimate(field); if (!climate) return null;
  const c = seasonClimate(climate, season ?? 'kharif');
  const lo = season ? c.tLo : Math.min(...climate.tempMonthly); const hi = season ? c.tHi : Math.max(...climate.tempMonthly);
  return <section className="card climate-card" data-testid="climate-card"><h2>{t(season ? 'clim_title_season' : 'clim_title')}</h2><div className="climate-values"><p><Thermometer size={20}/>{t('clim_temp', { lo, hi })}</p><p><Droplets size={20}/>{t('clim_rain', { mm: field.rainOverride ?? c.annualRain })}</p><p><Wind size={20}/>{t('clim_humid', { pct: season ? c.humidity : Math.round(climate.rhMonthly.reduce((s,v) => s+v,0)/12) })}</p></div><p className="muted small">{t(field.climateSource === 'live' ? 'clim_source_live' : 'clim_source_district', { place: field.districtIndex === null ? '' : PLACES.districts[field.districtIndex]?.[0] ?? '' })}</p>{field.land === 'hill' && <p>{t('clim_hills')}</p>}</section>;
}

import { createFileRoute } from '@tanstack/react-router';
import { useEffect } from 'react';
import { Plus, ArrowRight, Pencil } from 'lucide-react';
import { useAdvisor } from '@/components/advisor/context';
import { BottomBar, Heading, Hero } from '@/components/advisor/shared';
import { LAND_EMOJI } from '@/lib/crop-icons';
import { PLACES } from '@/lib/climate';
export const Route = createFileRoute('/')({ head: () => ({ meta: [{ title: 'Crop Advisor — My fields' }, { name: 'description', content: 'Local-only crop guidance for Indian farmers in twelve languages.' }, { property: 'og:title', content: 'Crop Advisor' }, { property: 'og:description', content: 'See which crops suit your field. Guidance only, not validated advice.' }, { property: 'og:type', content: 'website' }, { name: 'twitter:card', content: 'summary_large_image' }] }), component: HomeScreen });
function HomeScreen() {
 const a = useAdvisor();
 useEffect(() => { if (a.ready && !a.hasLanguage) a.go('language', {}, true); }, [a.ready, a.hasLanguage]);
 if (!a.ready) return <p className="loading">{a.t('loading')}</p>;
 return <><Hero compact/><Heading subtitle={a.t('tagline')}>{a.t('home_title')}</Heading>
 {a.fields.length ? <div className="fields-grid">{a.fields.map(f => <article key={f.id} className={`card field-card land-${f.land ?? 'dry'}`}><div className="field-card-heading"><span className="land-emoji" aria-hidden>{f.land ? LAND_EMOJI[f.land] : '🌱'}</span><div><h2>{f.name}</h2><p className="muted">{[f.land ? a.t(`land_${f.land}`).split(' (')[0] : '', f.districtIndex !== null ? PLACES.districts[f.districtIndex]?.[0] : '', f.area !== null ? a.t('acres',{n:f.area}) : ''].filter(Boolean).join(' · ')}</p></div></div><div className="field-card-actions"><button className="primary" onClick={() => a.go('advice', {draft:f,step:1,season:'kharif',prev:null})}>{a.t('see_crops')}<ArrowRight size={20}/></button><button className="secondary" onClick={() => a.edit(f)}><Pencil size={18}/>{a.t('edit')}</button></div></article>)}</div> : <section className="card empty-state"><div className="farmer" aria-hidden>👨🏽‍🌾</div><p>{a.t('home_empty')}</p><span className="empty-sprout" aria-hidden><Plus size={20}/></span></section>}
 <div className="privacy"><p>🔒 {a.t('privacy_local')}</p>{!a.installed && <p>{a.t('install_hint')}</p>}</div><BottomBar back={false} primary={a.t('add_field')} onPrimary={() => a.edit()}/></>;
}

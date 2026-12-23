import { createFileRoute } from '@tanstack/react-router';
import { useEffect, useRef, useState, type FormEvent } from 'react';
import { LocateFixed, Trash2 } from 'lucide-react';
import { useAdvisor } from '@/components/advisor/context';
import { BottomBar, Heading, Option, ClimateCard } from '@/components/advisor/shared';
import { Select, SelectTrigger, SelectValue, SelectContent, SelectItem } from '@/components/ui/select';
import { PLACES, plainStateName, districtClimate, nearestDistrict, fetchNasaClimate } from '@/lib/climate';
import { LAND_EMOJI } from '@/lib/crop-icons';
import type { Field, LandType } from '@/lib/fields';
export const Route = createFileRoute('/field/$step')({ head: () => ({ meta: [{ title:'Crop Advisor — Your field' },{name:'description',content:'Add your field and soil conditions, saved only on this phone.'},{property:'og:title',content:'Crop Advisor — Your field'},{property:'og:description',content:'Local-only crop guidance.'},{property:'og:type',content:'website'},{name:'twitter:card',content:'summary_large_image'}] }), component: FieldScreen });
const questions = ['q_land','q_where','q_irrigation','q_ph','q_texture','q_drain','q_salt','q_npk'];
function FieldScreen() {
 const a = useAdvisor(); const {step: raw} = Route.useParams(); const step = Math.max(1,Math.min(8,Number(raw) || 1)); const f = a.snap.draft;
 const form = useRef<HTMLFormElement>(null); const climate = useRef<HTMLDivElement>(null); const latest = useRef(f); latest.current = f;
 const [confirm, setConfirm] = useState(false); const [gpsBusy, setGpsBusy] = useState(false); const gpsToken = useRef(0);
 useEffect(() => { setConfirm(false); }, [step]);
 useEffect(() => { if (f.districtIndex !== null && step === 2) climate.current?.scrollIntoView({ behavior: window.matchMedia('(prefers-reduced-motion: reduce)').matches ? 'instant' : 'smooth', block:'nearest' }); }, [f.districtIndex,step]);
 useEffect(() => () => { gpsToken.current++; }, []);
 function patch(p: Partial<Field>) { a.update({draft:{...f,...p}}); }
 function land(value: LandType) { const defaults: Partial<Field> = value === 'wet' ? { texture:'heavy',drainage:'poor' } : value === 'dry' ? {irrigation:'rainfed'} : value === 'garden' ? {irrigation:'irrigated'} : {drainage:'good'}; patch({land:value,...defaults}); }
 function place(index: number) { gpsToken.current++; setGpsBusy(false); const district = PLACES.districts[index]; if (district) patch({districtIndex:index,stateIndex:district[1],lat:null,lon:null,climate:districtClimate(index),climateSource:'district'}); }
 async function gps() {
   if (!navigator.geolocation) { a.setBanner(a.t('gps_failed')); return; }
   setGpsBusy(true); const token = ++gpsToken.current;
   navigator.geolocation.getCurrentPosition(async pos => {
     if (token !== gpsToken.current) return;
     const lat = Math.round(pos.coords.latitude*10)/10, lon = Math.round(pos.coords.longitude*10)/10;
     const found = nearestDistrict(lat,lon) as { index:number; district: import('@/lib/climate').DistrictTuple } | null;
     if (!found) { setGpsBusy(false); a.setBanner(a.t('gps_failed')); return; }
     const draft = {...latest.current, lat,lon,stateIndex:found.district[1],districtIndex:found.index,climate:districtClimate(found.index),climateSource:'district' as const};
     a.update({draft}); latest.current = draft; setGpsBusy(false);
     if (navigator.onLine) { const live = await fetchNasaClimate(lat,lon); if (live && token === gpsToken.current) a.update({draft:{...latest.current,climate:live,climateSource:'live'}}); }
   }, () => { if (token === gpsToken.current) {setGpsBusy(false);a.setBanner(a.t('gps_failed'));} }, {timeout:12000,maximumAge:300000});
 }
 function submit(e?: FormEvent) { e?.preventDefault(); if (!form.current?.reportValidity() || (step === 1 && !f.land) || (step === 2 && f.districtIndex === null)) return; if(step === 8) a.save(); else a.go('field',{step:step+1}); }
 function numberInput(key: 'area'|'rainOverride'|'phCard'|'n'|'p'|'k', label: string, max?: number, min = 0) { return <label className="input-label">{label}<input type="number" inputMode="decimal" step="any" min={min} {...(max === undefined ? {} : {max})} value={f[key] ?? ''} onChange={e => patch({[key]:e.target.value === '' ? null : Number(e.target.value)})}/></label>; }
 function options(key: 'irrigation'|'phClass'|'texture'|'drainage'|'salinity', prefix:string, values:string[]) { return <div className="option-stack">{values.map(value => <Option key={value} label={a.t(`${prefix}_${value}`)} selected={f[key] === value} onClick={() => patch({[key]:f[key] === value ? null : value})} {...(key === 'phClass' ? {swatch:value} : {})}/>)}</div>; }
 return <><div className="wizard-progress"><div className="pips" aria-hidden>{questions.map((_,i) => <span key={i} className={i < step ? 'active' : ''}/>)}</div><p>{a.t('step_of',{n:step,total:8})}</p></div><Heading>{a.t(questions[step-1] ?? 'q_land')}</Heading>
 <form ref={form} onSubmit={submit}>
 {step === 1 && <>{<label className="input-label">{a.t('field_name')}<input value={f.name} placeholder={a.t('field_name_hint')} onChange={e => patch({name:e.target.value})}/></label>}<div className="land-grid">{(['wet','dry','garden','hill'] as const).map(value => <Option key={value} label={a.t(`land_${value}`)} icon={LAND_EMOJI[value]} selected={f.land === value} onClick={() => land(value)}/>)}</div>{numberInput('area',a.t('area'))}{a.fields.some(field => field.id === f.id) && <button type="button" className="remove-button" onClick={() => confirm ? a.remove() : setConfirm(true)}><Trash2 size={18}/>{a.t(confirm ? 'tap_again' : 'remove_field')}</button>}</>}
 {step === 2 && <><button type="button" className="secondary location-button" onClick={gps} disabled={gpsBusy}><LocateFixed size={22}/>{a.t(gpsBusy ? 'loading' : 'use_gps')}</button><p className="muted small">{a.t('gps_note')}</p><div className="place-selects"><label className="input-label" id="state-label">{a.t('pick_state')}<Select value={f.stateIndex === null ? '' : String(f.stateIndex)} onValueChange={value => {gpsToken.current++;setGpsBusy(false);patch({stateIndex:Number(value),districtIndex:null,climate:null,lat:null,lon:null,climateSource:'district'});}}><SelectTrigger className="advisor-select" aria-labelledby="state-label"><SelectValue placeholder={a.t('pick_state')}/></SelectTrigger><SelectContent>{PLACES.states.map((state,index) => <SelectItem key={index} value={String(index)} className="advisor-select-item">{plainStateName(state)}</SelectItem>)}</SelectContent></Select></label><label className="input-label" id="district-label">{a.t('pick_district')}<Select disabled={f.stateIndex === null} value={f.districtIndex === null ? '' : String(f.districtIndex)} onValueChange={value => place(Number(value))}><SelectTrigger className="advisor-select" aria-labelledby="district-label"><SelectValue placeholder={a.t('pick_district')}/></SelectTrigger><SelectContent>{PLACES.districts.map((d,i) => d[1] === f.stateIndex ? <SelectItem className="advisor-select-item" key={i} value={String(i)}>{d[0]}</SelectItem> : null)}</SelectContent></Select></label></div><div ref={climate}><ClimateCard field={f}/></div>{numberInput('rainOverride',a.t('rain_override'),12000)}</>}
 {step === 3 && options('irrigation','irr',['irrigated','rainfed'])}
 {step === 4 && <>{options('phClass','ph',['acidic','neutral','alkaline'])}{numberInput('phCard',a.t('ph_card'),11,3)}</>}
 {step === 5 && options('texture','texture',['light','medium','heavy'])}
 {step === 6 && options('drainage','drain',['poor','good','excessive'])}
 {step === 7 && options('salinity','salt',['low','medium','high'])}
 {step === 8 && <div className="npk-grid">{numberInput('n',a.t('npk_n'),2000)}{numberInput('p',a.t('npk_p'),500)}{numberInput('k',a.t('npk_k'),3000)}</div>}
 {step >= 3 && <button type="button" className="quiet-save" onClick={() => { if (form.current?.reportValidity()) a.save(); }}>{a.t('save_field')}</button>}
 <button className="sr-only" tabIndex={-1} type="submit">{a.t(step === 8 ? 'save_field' : 'next')}</button>
 </form><BottomBar primary={a.t(step === 8 ? 'save_field' : 'next')} onPrimary={() => submit()} disabled={(step === 1 && !f.land) || (step === 2 && f.districtIndex === null)}/></>;
}

// Where the field is, and the climate there, so the farmer is not asked about temperature or rainfall.
// Two sources: places.json (735 districts with NASA POWER monthly normals, bundled, works offline) and, when the farmer allows it,
// a live NASA POWER call for the exact spot (rounded to 0.1 degree, about 11 km, before it leaves the phone).
const POWER = "https://power.larc.nasa.gov/api/temporal/climatology/point";
// Months of each season (0 = January), as the season buttons describe them.
export const SEASON_MONTHS = { kharif: [5, 6, 7, 8, 9], rabi: [9, 10, 11, 0, 1, 2], zaid: [2, 3, 4, 5] };
const DAYS = [31, 28.25, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31];

let PLACES = null;
export async function places() {
  if (!PLACES) { const r = await fetch("places.json"); if (!r.ok) throw new Error("places"); PLACES = await r.json(); }
  return PLACES;
}
export const round1 = (x) => Math.round(x * 10) / 10;

// A district row as a climate record: monthly mean temperature (degC), rain (mm/day) and relative humidity (%).
function fromRow(P, row) {
  const [district, si, lat, lon, temp, rain, rh] = row;
  return { district, state: P.states[si], key: `${P.states[si]}|${district}`, lat, lon, temp, rain, rh, source: "district" };
}
export async function districtsOf(stateIndex) {
  const P = await places();
  return P.districts.map((r, i) => [r, i]).filter(([r]) => r[1] === stateIndex).sort((a, b) => a[0][0].localeCompare(b[0][0])).map(([r, i]) => [i, r[0]]);
}
export async function byIndex(i) { const P = await places(); return fromRow(P, P.districts[i]); }
export async function byKey(key) {
  const P = await places();
  const i = P.districts.findIndex((r) => `${P.states[r[1]]}|${r[0]}` === key);
  return i < 0 ? null : fromRow(P, P.districts[i]);
}
export async function nearest(lat, lon) {
  const P = await places();
  const k = Math.cos((lat * Math.PI) / 180);
  let best = null, bd = Infinity;
  for (const r of P.districts) { const d = (r[2] - lat) ** 2 + ((r[3] - lon) * k) ** 2; if (d < bd) { bd = d; best = r; } }
  return fromRow(P, best);
}

// Ask the phone for its position (the browser shows its own permission prompt), keep only 0.1 degree.
export function locate(timeout = 15000) {
  return new Promise((ok, fail) => {
    if (!("geolocation" in navigator)) return fail(new Error("no_gps"));
    navigator.geolocation.getCurrentPosition((p) => ok({ lat: round1(p.coords.latitude), lon: round1(p.coords.longitude) }), fail,
      { enableHighAccuracy: false, timeout, maximumAge: 3600e3 });
  });
}

// Live climate normals for one point from NASA POWER (CC BY 4.0). Falls back to the caller's district record on any failure.
export async function power(lat, lon, timeoutMs = 12000) {
  const u = `${POWER}?parameters=T2M,PRECTOTCORR,RH2M&community=AG&longitude=${round1(lon)}&latitude=${round1(lat)}&format=JSON`;
  const ctl = new AbortController(); const tm = setTimeout(() => ctl.abort(), timeoutMs);
  try {
    const r = await fetch(u, { signal: ctl.signal, credentials: "omit", referrerPolicy: "no-referrer" });
    if (!r.ok) throw new Error("power " + r.status);
    const p = (await r.json()).properties.parameter;
    const M = ["JAN", "FEB", "MAR", "APR", "MAY", "JUN", "JUL", "AUG", "SEP", "OCT", "NOV", "DEC"];
    const col = (k) => M.map((m) => Number(p[k][m]));
    const out = { temp: col("T2M"), rain: col("PRECTOTCORR"), rh: col("RH2M") };
    if (![...out.temp, ...out.rain, ...out.rh].every((x) => Number.isFinite(x) && x > -90)) throw new Error("power fill value");
    return out;
  } finally { clearTimeout(tm); }
}

// What the advisor needs from the climate record for one season.
export function seasonClimate(c, season) {
  const months = SEASON_MONTHS[season] || [...Array(12).keys()];
  const tm = months.map((m) => c.temp[m]);
  const annualRain = c.rain.reduce((s, v, m) => s + v * DAYS[m], 0);
  const seasonRain = months.reduce((s, m) => s + c.rain[m] * DAYS[m], 0);
  const rh = months.reduce((s, m) => s + c.rh[m], 0) / months.length;
  return { tLo: round1(Math.min(...tm)), tHi: round1(Math.max(...tm)), annualRain: Math.round(annualRain), seasonRain: Math.round(seasonRain), humidity: Math.round(rh) };
}

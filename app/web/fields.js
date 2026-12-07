// The farmer's fields. Kept on this phone (through offline.js) and, if the farmer signs in, also on the server (app/server/accounts.py).
// Signed in: the server is the copy that counts; the phone keeps a copy so the list still opens without network.
import { getJSON, setJSON, K_FIELDS, K_ACCOUNT } from "./offline.js";

export const LAND_TYPES = ["wet", "dry", "garden", "hill"];
// What each land type usually means, used only to pre-select answers the farmer can change (author assumptions, for agronomic review).
export const LAND_DEFAULTS = { wet: { drainage: "poor", texture: "heavy" }, dry: { irrigation: "rainfed" }, garden: { irrigation: "irrigated" }, hill: { drainage: "good" } };
const FIELD_KEYS = ["name", "land_type", "area_acres", "district", "lat", "lon", "irrigation", "texture", "drainage", "salinity", "ph_class", "ph", "n_kg_ha", "p_kg_ha", "k_kg_ha", "rain_mm", "previous_crop"];

export const account = () => getJSON(K_ACCOUNT);
export const localFields = () => getJSON(K_FIELDS) || [];
const keep = (list) => setJSON(K_FIELDS, list);
export const newId = () => Date.now().toString(36) + Math.random().toString(36).slice(2, 7);
const clean = (f) => Object.fromEntries(FIELD_KEYS.filter((k) => f[k] !== undefined && f[k] !== null && f[k] !== "").map((k) => [k, f[k]]));

async function api(path, { method = "GET", body, token } = {}) {
  const headers = { "content-type": "application/json" };
  if (token) headers.authorization = `Bearer ${token}`;
  const r = await fetch(`api/v1/${path}`, { method, headers, body: body ? JSON.stringify(body) : undefined, credentials: "omit" });
  if (r.status === 401 && token) { setJSON(K_ACCOUNT, null); throw Object.assign(new Error("signed_out"), { code: "signed_out" }); }
  if (!r.ok) throw Object.assign(new Error("http " + r.status), { status: r.status });
  return r.status === 204 ? null : r.json();
}

// Does this host run the account server? (A static host or the claude.ai page does not.)
export async function serverAccounts() {
  try { const r = await fetch("api/v1/health", { credentials: "omit" }); return r.ok && (await r.json()).accounts === true; } catch { return false; }
}

export async function signIn(phone, pin, register = false, name = "") {
  const body = register ? { phone, pin, name, consent: true } : { phone, pin };
  const { token, name: who } = await api(register ? "auth/register" : "auth/login", { method: "POST", body });
  setJSON(K_ACCOUNT, { token, name: who || "" });
  for (const f of localFields()) await api(`fields/${f.id}`, { method: "PUT", body: clean(f), token }).catch(() => {});   // bring this phone's fields along
  return listFields();
}
export async function signOut() {
  const a = account();
  if (a) await api("auth/logout", { method: "POST", token: a.token }).catch(() => {});
  setJSON(K_ACCOUNT, null); keep([]);                                       // a shared phone keeps nothing of the farmer's after sign-out
}
export async function deleteAccount() {
  const a = account();
  if (a) await api("me", { method: "DELETE", token: a.token });
  setJSON(K_ACCOUNT, null); keep([]);
}

export async function listFields() {
  const a = account();
  if (!a) return localFields();
  try { const { fields } = await api("fields", { token: a.token }); keep(fields); return fields; } catch (e) { if (e.code === "signed_out") throw e; return localFields(); }
}
export async function saveField(f) {
  const rec = { id: f.id || newId(), ...clean(f) };
  const a = account();
  if (a) await api(`fields/${rec.id}`, { method: "PUT", body: clean(rec), token: a.token });
  keep([rec, ...localFields().filter((x) => x.id !== rec.id)]);
  return rec;
}
export async function removeField(id) {
  const a = account();
  if (a) await api(`fields/${id}`, { method: "DELETE", token: a.token });
  keep(localFields().filter((x) => x.id !== id));
}

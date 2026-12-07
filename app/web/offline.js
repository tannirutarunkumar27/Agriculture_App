// Per-device storage. Every access is wrapped: storage may be blocked or full. These four keys are all the app ever stores:
// the language, the last advice (so it opens offline), the farmer's fields, and the sign-in token (only if the farmer signs in).
const K_LANG = "cropadvisor.lang", K_LAST = "cropadvisor.last";
export const K_FIELDS = "cropadvisor.fields", K_ACCOUNT = "cropadvisor.account";

export function getJSON(k) { try { const s = localStorage.getItem(k); return s ? JSON.parse(s) : null; } catch { return null; } }
export function setJSON(k, v) { try { if (v == null) localStorage.removeItem(k); else localStorage.setItem(k, JSON.stringify(v)); } catch { /* ignore */ } }
export function getLang() { try { return localStorage.getItem(K_LANG); } catch { return null; } }
export function setLang(code) { try { localStorage.setItem(K_LANG, code); } catch { /* ignore */ } }
export function saveLast(entry) { setJSON(K_LAST, entry); }
export function loadLast() { return getJSON(K_LAST); }

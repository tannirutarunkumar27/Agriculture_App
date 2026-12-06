// Per-device storage of the language and the last advice. Every access is wrapped: storage may be blocked or full.
const K_LANG = "cropadvisor.lang", K_LAST = "cropadvisor.last";

export function getLang() { try { return localStorage.getItem(K_LANG); } catch { return null; } }
export function setLang(code) { try { localStorage.setItem(K_LANG, code); } catch { /* ignore */ } }
export function saveLast(entry) { try { localStorage.setItem(K_LAST, JSON.stringify(entry)); } catch { /* ignore */ } }
export function loadLast() { try { const s = localStorage.getItem(K_LAST); return s ? JSON.parse(s) : null; } catch { return null; } }

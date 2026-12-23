// Service worker: caches the app shell, the picture icons, the language files and (if present) the crop table, so the app opens AND gives new advice offline. API calls are never cached.
const VERSION = "v5";
const SHELL = ["./", "index.html", "style.css", "fonts.css", "art/fields.svg", "icons/om/list.json", "app.js", "engine.js", "i18n.js", "speech.js", "offline.js", "place.js", "fields.js", "places.json", "classes.json", "manifest.webmanifest", "icons/icon.svg", "icons/icon-192.png", "icons/icon-512.png"];
const LANGS = ["en", "hi", "te", "ta", "kn", "ml", "bn", "mr", "gu", "pa", "or", "as"];

self.addEventListener("install", (e) => {
  e.waitUntil((async () => {
    const c = await caches.open(VERSION);
    await c.addAll([...SHELL, ...LANGS.map((l) => `locales/${l}.json`)]);
    const icons = await (await fetch("icons/om/list.json")).json();
    await c.addAll(icons.map((f) => `icons/om/${f}`));
    await c.add("engine-data.json").catch(() => {});        // optional: present only in the static build
    await self.skipWaiting();
  })());
});
self.addEventListener("activate", (e) => {
  e.waitUntil(caches.keys().then((ks) => Promise.all(ks.filter((k) => k !== VERSION).map((k) => caches.delete(k)))).then(() => self.clients.claim()));
});
self.addEventListener("fetch", (e) => {
  const url = new URL(e.request.url);
  if (e.request.method !== "GET" || url.origin !== location.origin || url.pathname.startsWith("/api/")) return;   // API: straight to the network
  e.respondWith(
    caches.match(e.request).then((hit) => {
      const net = fetch(e.request).then((r) => { if (r.ok) caches.open(VERSION).then((c) => c.put(e.request, r.clone())); return r; }).catch(() => hit);
      return hit || net;                                                                                   // cache first, refreshed in the background
    })
  );
});

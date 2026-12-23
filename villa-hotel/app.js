"use strict";
/* Casa Marea: sample content. Every name, rate and activity below is a placeholder. */
const $ = (s, r = document) => r.querySelector(s);
const $$ = (s, r = document) => [...r.querySelectorAll(s)];
const clamp = (x, a, b) => Math.min(b, Math.max(a, x));
const lerp = (a, b, t) => a + (b - a) * t;
const smooth = (a, b, x) => { const t = clamp((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t); };
const REDUCED = matchMedia("(prefers-reduced-motion: reduce)").matches;
const CUR = "$";
const money = n => CUR + n.toLocaleString("en-US");
const esc = s => String(s).replace(/[&<>"]/g, c => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c]));

/* ---------------- data ---------------- */
const ROOMS = [
  { id: "garden", name: "Garden Room", tag: "Courtyard level", sleeps: 2, bed: "King bed", view: "Olive garden", rate: 240, pal: 0,
    blurb: "Cool stone floors, a shaded patio and the sound of the courtyard fountain. The quietest way in." },
  { id: "suite", name: "Sea-view Suite", tag: "First floor", sleeps: 3, bed: "King bed and daybed", view: "The bay", rate: 360, pal: 1,
    blurb: "A long window seat, a private terrace and the bay laid out like a map. Breakfast arrives at the door." },
  { id: "terrace", name: "Terrace Villa", tag: "Own entrance", sleeps: 4, bed: "Two bedrooms", view: "Terrace and pool", rate: 540, pal: 2,
    blurb: "Two bedrooms around a shared terrace with its own plunge pool. Made for friends who like to be near, not on top of each other." },
  { id: "cliff", name: "Cliff Villa", tag: "Top of the estate", sleeps: 6, bed: "Three bedrooms", view: "Open sea", rate: 780, pal: 3,
    blurb: "The whole headland end of the estate: three bedrooms, an outdoor kitchen and a terrace that faces the sunset." }
];
const PAL = [
  { sky: ["#f0c9a6", "#fbe9cc"], sea: ["#8fb9bd", "#4f8a90"], sun: "#fff4d6", sx: 210, sy: 150 },
  { sky: ["#9fcbd8", "#f6ecd6"], sea: ["#5ea4b2", "#2d7482"], sun: "#fff8e0", sx: 120, sy: 120 },
  { sky: ["#f0a867", "#f8d089"], sea: ["#d99a6c", "#a86f5e"], sun: "#ffe7a8", sx: 200, sy: 190 },
  { sky: ["#5a4a78", "#e08672"], sea: ["#5b4a73", "#33294f"], sun: "#ffd7b5", sx: 170, sy: 215 }
];
function roomArt(i, uid) {
  const p = PAL[i % 4], g = "ra" + uid, s = "rs" + uid, c = "rc" + uid;
  const tree = i % 2 ? `<path d="M40 330c0-50 6-100 14-130 8 30 14 80 14 130z" fill="#4a5b42"/><ellipse cx="54" cy="200" rx="30" ry="16" fill="#4a5b42"/>` : `<path d="M250 330c0-40 4-80 10-110 6 30 10 70 10 110z" fill="#4a5b42"/><ellipse cx="260" cy="220" rx="24" ry="14" fill="#4a5b42"/>`;
  return `<svg viewBox="0 0 300 330" preserveAspectRatio="xMidYMid slice" role="img" aria-label="Illustration of the ${ROOMS[i].name} view at a different hour of the day">
<defs><linearGradient id="${g}" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="${p.sky[0]}"/><stop offset="1" stop-color="${p.sky[1]}"/></linearGradient>
<linearGradient id="${s}" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="${p.sea[0]}"/><stop offset="1" stop-color="${p.sea[1]}"/></linearGradient>
<clipPath id="${c}"><path d="M60 330V150a90 90 0 0 1 180 0v180z"/></clipPath></defs>
<rect width="300" height="330" fill="#e7d9c0"/>
<g clip-path="url(#${c})"><rect width="300" height="330" fill="url(#${g})"/><circle cx="${p.sx}" cy="${p.sy}" r="26" fill="${p.sun}"/>
<rect y="220" width="300" height="110" fill="url(#${s})"/><path d="M60 215q45-12 90 0t90-4v20H60z" fill="#c9b18f" opacity=".6"/>
<g stroke="#fff" stroke-opacity=".5" stroke-width="2" stroke-linecap="round"><path d="M80 250h40M150 262h56M100 285h36M190 292h40"/></g>${tree}
<rect y="305" width="300" height="25" fill="#e9d6b6"/></g>
<path d="M60 330V150a90 90 0 0 1 180 0v180" fill="none" stroke="#2a2018" stroke-opacity=".3" stroke-width="2"/></svg>`;
}

const MAP = [
  { id: "reception", name: "Reception courtyard", cat: "stay", x: 52, y: 40, desc: "Where the keys, the maps and the first glass of something cold are handed over." },
  { id: "garden", name: "Garden Rooms", cat: "stay", x: 22, y: 30, room: "garden", desc: "A cluster of low rooms around an olive garden, away from the sea wind." },
  { id: "suite", name: "Sea-view Suites", cat: "stay", x: 78, y: 28, room: "suite", desc: "First-floor suites with long terraces facing the bay." },
  { id: "terrace", name: "Terrace Villas", cat: "stay", x: 68, y: 47, room: "terrace", desc: "Two-bedroom villas set around the plunge pools, a short walk from the beach steps." },
  { id: "cliff", name: "Cliff Villa", cat: "stay", x: 90, y: 14, room: "cliff", desc: "The headland house, at the far end of the estate path." },
  { id: "pool", name: "Infinity pool", cat: "out", x: 77, y: 60, desc: "A long pool that seems to run into the sea. Quiet after six." },
  { id: "kitchen", name: "Terrace Kitchen", cat: "eat", x: 38, y: 54, desc: "Breakfast, lunch and the long dinner table. Menus follow what the boats and the garden bring." },
  { id: "bar", name: "Cliff Terrace bar", cat: "eat", x: 62, y: 70, desc: "The sunset spot. Open from golden hour until the last conversation ends." },
  { id: "spa", name: "Spa and hammam", cat: "well", x: 18, y: 54, desc: "A small hammam, two treatment rooms and a cold plunge in the shade." },
  { id: "grove", name: "Olive grove", cat: "out", x: 36, y: 14, desc: "A slow loop walk with benches. Good for early mornings." },
  { id: "steps", name: "Beach steps", cat: "out", x: 46, y: 82, desc: "A stone stair down to a small cove. Towels are kept in the hut at the bottom." }
];
const CATS = [["all", "All"], ["stay", "Stay"], ["eat", "Eat and drink"], ["well", "Wellness"], ["out", "Outdoors"]];

const SLOTS = [["morning", "Morning"], ["afternoon", "Afternoon"], ["evening", "Evening"]];
const ACTS = {
  morning: ["Sunrise swim at the beach steps", "Slow breakfast on the terrace", "Yoga on the lawn", "Olive grove walk"],
  afternoon: ["Boat to the quiet cove", "Pottery with a local studio", "Spa and hammam", "Long lunch by the pool"],
  evening: ["Sunset drinks on the cliff terrace", "Long dinner at the Terrace Kitchen", "Stargazing on the roof", "Candlelit supper on the beach"]
};

/* ---------------- nav + reveal ---------------- */
const nav = $("#nav");
addEventListener("scroll", () => nav.classList.toggle("solid", scrollY > 30), { passive: true });
nav.classList.toggle("solid", scrollY > 30);
(function () {
  const els = $$(".rv");
  if (REDUCED || !("IntersectionObserver" in window)) { els.forEach(e => e.classList.add("on")); return; }
  const io = new IntersectionObserver(es => es.forEach(e => { if (e.isIntersecting) { e.target.classList.add("on"); io.unobserve(e.target); } }), { rootMargin: "0px 0px -8% 0px", threshold: .08 });
  els.forEach(e => io.observe(e));
})();

/* ---------------- day to night ---------------- */
const KEYS = [
  { p: 0, st: "#e6b7a0", sb: "#fbe1c3", ct: "#a9bfbd", cb: "#7fa3a6", hl: "#c9a98f", wl: "#f6e7d0", rf: "#b5623c", tr: "#55624f" },
  { p: .15, st: "#a4cbd6", sb: "#f7ead3", ct: "#7fb3bd", cb: "#4f8d96", hl: "#c8b08f", wl: "#fbf1de", rf: "#b5623c", tr: "#4f5f47" },
  { p: .35, st: "#6db0cf", sb: "#dff0ea", ct: "#4ea0b4", cb: "#2d7d8c", hl: "#bfae8c", wl: "#fffaf0", rf: "#b05a36", tr: "#4a5b42" },
  { p: .58, st: "#e9a468", sb: "#f8d18a", ct: "#d99a6c", cb: "#a86f5e", hl: "#b88a63", wl: "#f8dcb0", rf: "#a4522e", tr: "#4a4c36" },
  { p: .78, st: "#4b4070", sb: "#d97d6d", ct: "#6a5578", cb: "#3b3358", hl: "#5c4a5a", wl: "#c9a99a", rf: "#6e3a35", tr: "#2c2a3a" },
  { p: .95, st: "#070c1c", sb: "#1a2347", ct: "#101a33", cb: "#0a1226", hl: "#161b2b", wl: "#3a3f55", rf: "#2a2230", tr: "#0a0e18" }
];
const hex = h => [1, 3, 5].map(i => parseInt(h.slice(i, i + 2), 16));
const toHex = a => "#" + a.map(v => Math.round(v).toString(16).padStart(2, "0")).join("");
function mixKeys(p) {
  let i = 0; while (i < KEYS.length - 2 && p > KEYS[i + 1].p) i++;
  const a = KEYS[i], b = KEYS[i + 1], t = clamp((p - a.p) / (b.p - a.p), 0, 1), out = {};
  for (const k of ["st", "sb", "ct", "cb", "hl", "wl", "rf", "tr"]) { const x = hex(a[k]), y = hex(b[k]); out[k] = toHex(x.map((v, j) => lerp(v, y[j], t))); }
  return out;
}
const CHAPTERS = [
  { to: .2, t: "06:12", label: "First light", h: "The sea is the colour of milk", p: "Coffee is on the terrace before anyone has to ask for it." },
  { to: .45, t: "11:30", label: "High sun", h: "Shutters half closed", p: "Linen on the line, the pool the only thing moving, and nobody in any hurry." },
  { to: .7, t: "17:45", label: "Golden hour", h: "The walls turn to honey", p: "This is when everyone drifts up to the cliff terrace without quite agreeing to." },
  { to: .88, t: "20:10", label: "Dusk", h: "Lanterns, then the long table", p: "Somebody always tells the story about the storm. It gets bigger each year." },
  { to: 1.01, t: "23:40", label: "Night", h: "The windows glow", p: "The stars arrive, the sea keeps the count, and the shutters stay open." }
];
(function story() {
  const sec = $("#story"), stage = $("#stage"), cards = $("#cards"), ticks = $("#ticks"), clock = $("#clockT"), hint = $("#hint");
  const sun = $("#sun"), glow = $("#sunglow"), moon = $("#moon"), moonG = $("#moonG"), stars = $("#stars");
  let s = ""; for (let i = 0; i < 70; i++) { const x = Math.random() * 1200, y = Math.random() * 380, r = Math.random() * 1.7 + .5; s += `<circle cx="${x.toFixed(0)}" cy="${y.toFixed(0)}" r="${r.toFixed(1)}" opacity="${(Math.random() * .6 + .4).toFixed(2)}"/>`; }
  stars.innerHTML = s; stars.setAttribute("opacity", 0);
  CHAPTERS.forEach((c, i) => { cards.insertAdjacentHTML("beforeend", `<article class="card" data-i="${i}"><p class="t">${c.t} &middot; ${c.label}</p><h3>${c.h}</h3><p>${c.p}</p></article>`); ticks.insertAdjacentHTML("beforeend", "<i></i>"); });
  const cardEls = $$(".card", cards), tickEls = $$("i", ticks);
  let cur = -1, raf = 0;
  function apply(p) {
    const k = mixKeys(p);
    for (const [key, v] of Object.entries(k)) stage.style.setProperty("--" + key, v);
    const night = smooth(.62, .92, p);
    stage.style.setProperty("--glow", smooth(.7, .9, p).toFixed(3));
    stage.style.setProperty("--spark", (1 - night * .75).toFixed(3));
    const dark = p > .74;
    stage.style.setProperty("--card-bg", dark ? "rgba(9,13,30,.86)" : "rgba(251,246,236,.9)");
    stage.style.setProperty("--card-ink", dark ? "#f3ead8" : "#2a2018");
    const t = clamp(p / .84, 0, 1), sx = lerp(100, 1100, t), sy = 540 - Math.sin(Math.PI * t) * 400;
    sun.setAttribute("cx", sx.toFixed(1)); sun.setAttribute("cy", sy.toFixed(1)); glow.setAttribute("cx", sx.toFixed(1)); glow.setAttribute("cy", sy.toFixed(1));
    const sv = 1 - smooth(.74, .84, p); sun.setAttribute("opacity", sv.toFixed(2)); glow.setAttribute("opacity", (sv * .8).toFixed(2));
    const t2 = clamp((p - .6) / .4, 0, 1);
    moonG.setAttribute("transform", `translate(${lerp(180, 980, t2).toFixed(1)} ${(520 - Math.sin(Math.PI * t2 * .85) * 360).toFixed(1)})`);
    moonG.setAttribute("opacity", smooth(.66, .86, p).toFixed(2));
    stars.setAttribute("opacity", smooth(.76, .95, p).toFixed(2));
    const idx = CHAPTERS.findIndex(c => p < c.to);
    if (idx !== cur) { cur = idx; cardEls.forEach((c, i) => c.classList.toggle("on", i === idx)); tickEls.forEach((c, i) => c.classList.toggle("on", i === idx)); }
    const A = [[0, 5 * 60 + 40], [.1, 6 * 60 + 12], [.325, 11 * 60 + 30], [.575, 17 * 60 + 45], [.79, 20 * 60 + 10], [.94, 23 * 60 + 40], [1, 23 * 60 + 59]];
    let j = 0; while (j < A.length - 2 && p > A[j + 1][0]) j++;
    const mins = lerp(A[j][1], A[j + 1][1], clamp((p - A[j][0]) / (A[j + 1][0] - A[j][0]), 0, 1));
    clock.textContent = String(Math.floor(mins / 60) % 24).padStart(2, "0") + ":" + String(Math.floor(mins % 60)).padStart(2, "0");
    hint.classList.toggle("off", p > .03);
  }
  function update() {
    raf = 0;
    const r = sec.getBoundingClientRect(), total = sec.offsetHeight - innerHeight;
    apply(clamp(-r.top / Math.max(total, 1), 0, 1));
  }
  addEventListener("scroll", () => { if (!raf) raf = requestAnimationFrame(update); }, { passive: true });
  addEventListener("resize", update);
  update();
})();

/* ---------------- rooms ---------------- */
function roomCard(r, i) {
  return `<article class="room rv ${i % 2 ? "d1" : ""}" id="room-${r.id}">
<div class="art">${roomArt(i, "g" + i)}</div>
<div class="body"><p class="mono" style="color:var(--clay)">${esc(r.tag)}</p><h3>${esc(r.name)}</h3><p>${esc(r.blurb)}</p>
<p class="meta"><span>Sleeps ${r.sleeps}</span><span>${esc(r.bed)}</span><span>${esc(r.view)}</span></p>
<div class="foot2"><div class="price">${money(r.rate)} <small>per night</small></div><button class="btn small" type="button" data-book="${r.id}">Book this room</button></div></div></article>`;
}
$("#roomGrid").innerHTML = ROOMS.map(roomCard).join("");
$$("#roomGrid .rv").forEach(e => { if (REDUCED) e.classList.add("on"); else observeLate(e); });
function observeLate(el) {
  const io = new IntersectionObserver(es => es.forEach(e => { if (e.isIntersecting) { e.target.classList.add("on"); io.unobserve(e.target); } }), { rootMargin: "0px 0px -8% 0px", threshold: .08 });
  io.observe(el);
}

/* ---------------- map ---------------- */
(function map() {
  const pins = $("#pins"), panel = $("#mapPanel"), fil = $("#mapFilters");
  let cat = "all", sel = null;
  fil.innerHTML = CATS.map(([k, l]) => `<button type="button" class="fbtn" data-c="${k}" aria-pressed="${k === "all"}">${l}</button>`).join("");
  pins.innerHTML = MAP.map((m, i) => `<button type="button" class="pin ${m.cat}" data-id="${m.id}" style="left:${m.x}%;top:${m.y}%" aria-pressed="false" aria-label="${esc(m.name)}">${i + 1}<span class="lbl">${esc(m.name)}</span></button>`).join("");
  function show(id) {
    sel = id; const m = MAP.find(x => x.id === id);
    $$(".pin").forEach(p => p.setAttribute("aria-pressed", String(p.dataset.id === id)));
    if (!m) { panel.innerHTML = `<p class="tag">Estate map</p><h3>Choose a place</h3><p>Tap a numbered point to see what is there. Rooms link straight to booking.</p>`; return; }
    const room = m.room ? ROOMS.find(r => r.id === m.room) : null;
    const lab = { stay: "Stay", eat: "Eat and drink", well: "Wellness", out: "Outdoors" }[m.cat];
    panel.innerHTML = `<p class="tag">${lab} &middot; ${MAP.indexOf(m) + 1} of ${MAP.length}</p><h3>${esc(m.name)}</h3><p>${esc(m.desc)}</p>` +
      (room ? `<p style="margin-top:12px;color:var(--muted)">${esc(room.name)}: sleeps ${room.sleeps}, from ${money(room.rate)} a night (sample rate).</p><div class="acts"><button class="btn small" type="button" data-book="${room.id}">Book this room</button><a class="btn small ghost" href="#room-${room.id}">See the room</a></div>` : "");
  }
  function filter() { $$(".pin").forEach(p => { const m = MAP.find(x => x.id === p.dataset.id); p.classList.toggle("dim", cat !== "all" && m.cat !== cat); }); $$(".fbtn").forEach(b => b.setAttribute("aria-pressed", String(b.dataset.c === cat))); }
  fil.addEventListener("click", e => { const b = e.target.closest(".fbtn"); if (b) { cat = b.dataset.c; filter(); } });
  pins.addEventListener("click", e => { const b = e.target.closest(".pin"); if (b) show(b.dataset.id); });
  show("kitchen");
})();

/* ---------------- booking ---------------- */
const B = { step: 0, in: "", out: "", guests: 2, room: null, name: "", email: "", note: "", ref: "" };
const dayMs = 864e5;
const parse = s => { const [y, m, d] = s.split("-").map(Number); return Date.UTC(y, m - 1, d); };
const iso = ms => new Date(ms).toISOString().slice(0, 10);
const fmtDate = ms => new Date(ms).toLocaleDateString("en-GB", { weekday: "short", day: "numeric", month: "short", year: "numeric", timeZone: "UTC" });
const nights = () => (B.in && B.out) ? Math.round((parse(B.out) - parse(B.in)) / dayMs) : 0;
const todayMs = () => { const n = new Date(); return Date.UTC(n.getFullYear(), n.getMonth(), n.getDate()); };
B.in = iso(todayMs() + 21 * dayMs); B.out = iso(todayMs() + 24 * dayMs);
const STEPS = ["Dates and guests", "Choose a room", "Your details", "Confirmed"];

function renderSteps() { $("#steps").innerHTML = STEPS.map((s, i) => `<li class="${i === B.step ? "on" : i < B.step ? "done" : ""}" ${i === B.step ? 'aria-current="step"' : ""}>${i + 1}. ${s}</li>`).join(""); }
function renderSummary() {
  const n = nights(), r = ROOMS.find(x => x.id === B.room), sub = r && n ? r.rate * n : 0;
  $("#summary").innerHTML = `<h3>Your stay</h3><dl>
<dt>Check-in</dt><dd>${B.in ? fmtDate(parse(B.in)) : "-"}</dd><dt>Check-out</dt><dd>${B.out ? fmtDate(parse(B.out)) : "-"}</dd>
<dt>Nights</dt><dd>${n || "-"}</dd><dt>Guests</dt><dd>${B.guests}</dd><dt>Room</dt><dd>${r ? esc(r.name) : "Not chosen"}</dd>
${r ? `<dt>Rate</dt><dd>${money(r.rate)} x ${n}</dd>` : ""}</dl>
<div class="sum"><span>Subtotal</span><span>${r && n ? money(sub) : "-"}</span></div>
<p class="fine">Sample rates. Taxes and fees are not included and are not calculated in this demonstration.</p>`;
}
function renderBooking() {
  renderSteps(); renderSummary();
  const bk = $("#bk"), n = nights();
  if (B.step === 0) {
    const min = iso(todayMs());
    bk.innerHTML = `<form id="f0" novalidate><div class="row2">
<div class="field"><label for="ci">Check-in</label><input id="ci" type="date" min="${min}" value="${B.in}" required></div>
<div class="field"><label for="co">Check-out</label><input id="co" type="date" min="${min}" value="${B.out}" required></div></div>
<div class="field"><label for="gs">Guests</label><select id="gs">${[1, 2, 3, 4, 5, 6].map(g => `<option ${g === B.guests ? "selected" : ""}>${g}</option>`).join("")}</select></div>
<p class="err" id="e0" role="alert"></p><div class="nav-btns"><button class="btn" type="submit">Choose a room</button></div></form>`;
    $("#f0").addEventListener("submit", e => {
      e.preventDefault(); B.in = $("#ci").value; B.out = $("#co").value; B.guests = +$("#gs").value;
      const err = $("#e0");
      if (!B.in || !B.out) return err.textContent = "Please choose both dates.";
      if (parse(B.in) < todayMs()) return err.textContent = "Check-in cannot be in the past.";
      if (parse(B.out) <= parse(B.in)) return err.textContent = "Check-out must be after check-in.";
      const r = ROOMS.find(x => x.id === B.room); if (r && r.sleeps < B.guests) B.room = null;
      B.step = 1; renderBooking(); focusBk();
    });
    $("#ci").addEventListener("change", () => { const a = $("#ci").value, o = $("#co"); if (a && (!o.value || parse(o.value) <= parse(a))) o.value = iso(parse(a) + dayMs); B.in = a; B.out = o.value; renderSummary(); });
    $("#co").addEventListener("change", () => { B.out = $("#co").value; renderSummary(); });
    $("#gs").addEventListener("change", () => { B.guests = +$("#gs").value; renderSummary(); });
  } else if (B.step === 1) {
    bk.innerHTML = `<p class="hint" style="margin-bottom:14px">${n} night${n > 1 ? "s" : ""}, ${B.guests} guest${B.guests > 1 ? "s" : ""}. Rooms that cannot sleep your party are greyed out.</p>
<div class="choice" role="radiogroup" aria-label="Rooms">${ROOMS.map((r, i) => { const ok = r.sleeps >= B.guests; return `<button type="button" class="rc" role="radio" aria-checked="${B.room === r.id}" data-r="${r.id}" ${ok ? "" : "disabled"}>
<span class="th">${roomArt(i, "b" + i)}</span><span><b>${esc(r.name)}</b><small>Sleeps ${r.sleeps} &middot; ${esc(r.view)}${ok ? "" : " &middot; too small for your party"}</small></span><span class="tot">${money(r.rate * n)}<small>${money(r.rate)} x ${n}</small></span></button>`; }).join("")}</div>
<p class="err" id="e1" role="alert"></p><div class="nav-btns"><button class="btn ghost" type="button" id="b0">Back</button><button class="btn" type="button" id="n1">Continue</button></div>`;
    $$(".rc", bk).forEach(b => b.addEventListener("click", () => { B.room = b.dataset.r; $$(".rc", bk).forEach(x => x.setAttribute("aria-checked", String(x === b))); renderSummary(); $("#e1").textContent = ""; }));
    $("#b0").onclick = () => { B.step = 0; renderBooking(); focusBk(); };
    $("#n1").onclick = () => { if (!B.room) return $("#e1").textContent = "Please choose a room to continue."; B.step = 2; renderBooking(); focusBk(); };
  } else if (B.step === 2) {
    bk.innerHTML = `<form id="f2" novalidate><div class="row2"><div class="field"><label for="nm">Name</label><input id="nm" autocomplete="off" value="${esc(B.name)}" required></div>
<div class="field"><label for="em">Email</label><input id="em" type="email" autocomplete="off" value="${esc(B.email)}" required></div></div>
<div class="field"><label for="nt">Anything we should know? (optional)</label><textarea id="nt" maxlength="300">${esc(B.note)}</textarea></div>
<p class="hint">Demonstration only. What you type here stays on this page and is not sent or saved anywhere.</p>
<p class="err" id="e2" role="alert"></p><div class="nav-btns"><button class="btn ghost" type="button" id="b1">Back</button><button class="btn" type="submit">Confirm stay</button></div></form>`;
    $("#b1").onclick = () => { B.name = $("#nm").value; B.email = $("#em").value; B.note = $("#nt").value; B.step = 1; renderBooking(); focusBk(); };
    $("#f2").addEventListener("submit", e => {
      e.preventDefault(); B.name = $("#nm").value.trim(); B.email = $("#em").value.trim(); B.note = $("#nt").value;
      if (!B.name) return $("#e2").textContent = "Please enter your name.";
      if (!/^[^@\s]+@[^@\s]+\.[^@\s]+$/.test(B.email)) return $("#e2").textContent = "Please enter a valid email address.";
      B.ref = "CM-" + Math.random().toString(36).slice(2, 8).toUpperCase(); B.step = 3; renderBooking(); focusBk(); syncItinerary();
    });
  } else {
    const r = ROOMS.find(x => x.id === B.room);
    bk.innerHTML = `<div class="done-box"><p class="mono" style="color:var(--clay)">Demonstration booking</p><h3 style="margin:8px 0">Thank you, ${esc(B.name)}</h3>
<p>${esc(r.name)}, ${fmtDate(parse(B.in))} to ${fmtDate(parse(B.out))} (${n} night${n > 1 ? "s" : ""}).</p><p style="margin:14px 0 4px;color:var(--muted)">Reference</p><p class="ref">${B.ref}</p>
<p class="hint" style="margin-top:14px">Nothing was sent, saved or charged: this is a demonstration. Next, plan your days below.</p>
<div class="nav-btns"><a class="btn" href="#itinerary">Plan your days</a><button class="btn ghost" type="button" id="again">Start again</button></div></div>`;
    $("#again").onclick = () => { Object.assign(B, { step: 0, room: null, name: "", email: "", note: "", ref: "" }); renderBooking(); focusBk(); };
  }
}
function focusBk() { const t = $("#bk"); t.setAttribute("tabindex", "-1"); t.focus({ preventScroll: true }); $("#book .booking").scrollIntoView({ behavior: REDUCED ? "auto" : "smooth", block: "nearest" }); }
document.addEventListener("click", e => {
  const b = e.target.closest("[data-book]"); if (!b) return;
  const r = ROOMS.find(x => x.id === b.dataset.book); B.room = r.id; if (r.sleeps < B.guests) B.guests = r.sleeps;
  B.step = 0; renderBooking(); $("#book").scrollIntoView({ behavior: REDUCED ? "auto" : "smooth" });
});
renderBooking();

/* ---------------- itinerary ---------------- */
const I = { days: 3, sel: {}, notes: {}, title: "" };
const key = (d, s) => d + "-" + s;
function dayLabel(d) { return B.in ? fmtDate(parse(B.in) + d * dayMs) : ""; }
function syncItinerary() { const n = nights(); if (n >= 1 && B.step === 3) { I.days = clamp(n + 1, 1, 7); } renderItin(); }
function renderItin() {
  $("#dCount").textContent = I.days;
  $("#itFrom").textContent = B.step === 3 ? `Dates taken from your confirmed stay: ${fmtDate(parse(B.in))} onwards.` : "Choose dates in the booking flow above to add real dates, or plan without them.";
  let h = "";
  for (let d = 0; d < I.days; d++) {
    h += `<section class="day" aria-labelledby="dh${d}"><h3 id="dh${d}">Day ${d + 1}${B.step === 3 ? `<small>${dayLabel(d)}</small>` : ""}</h3><div class="slots">`;
    for (const [sk, sl] of SLOTS) {
      h += `<div class="slot" role="group" aria-label="${sl}, day ${d + 1}"><b>${sl}</b><div class="opts">` +
        ACTS[sk].map(a => `<button type="button" class="opt" aria-pressed="${(I.sel[key(d, sk)] || []).includes(a)}" data-d="${d}" data-s="${sk}" data-a="${esc(a)}">${esc(a)}</button>`).join("") + `</div></div>`;
    }
    h += `</div><input class="note" type="text" maxlength="120" placeholder="Your own note for day ${d + 1} (optional)" aria-label="Note for day ${d + 1}" data-n="${d}" value="${esc(I.notes[d] || "")}"></section>`;
  }
  $("#days").innerHTML = h;
  const total = Object.values(I.sel).reduce((a, v) => a + v.length, 0);
  $("#itCount").textContent = total ? `${total} activit${total > 1 ? "ies" : "y"} chosen.` : "Nothing chosen yet.";
}
$("#days").addEventListener("click", e => {
  const b = e.target.closest(".opt"); if (!b) return;
  const k = key(b.dataset.d, b.dataset.s), a = b.dataset.a, arr = I.sel[k] || (I.sel[k] = []), i = arr.indexOf(a);
  if (i >= 0) arr.splice(i, 1); else arr.push(a);
  b.setAttribute("aria-pressed", String(i < 0)); updCount();
});
function updCount() { const total = Object.values(I.sel).reduce((a, v) => a + v.length, 0); $("#itCount").textContent = total ? `${total} activit${total > 1 ? "ies" : "y"} chosen.` : "Nothing chosen yet."; }
$("#days").addEventListener("input", e => { if (e.target.dataset.n !== undefined) I.notes[e.target.dataset.n] = e.target.value; });
$("#itName").addEventListener("input", e => I.title = e.target.value);
$("#dMinus").onclick = () => { I.days = clamp(I.days - 1, 1, 7); renderItin(); };
$("#dPlus").onclick = () => { I.days = clamp(I.days + 1, 1, 7); renderItin(); };
$("#clr").onclick = () => { I.sel = {}; I.notes = {}; renderItin(); };

function model() {
  const days = [];
  for (let d = 0; d < I.days; d++) {
    days.push({ label: `Day ${d + 1}` + (B.step === 3 ? " - " + dayLabel(d) : ""), slots: SLOTS.map(([k, l]) => ({ name: l, items: I.sel[key(d, k)] || [] })), note: (I.notes[d] || "").trim() });
  }
  return { title: (I.title.trim() || "Your stay") + " at Casa Marea", days };
}
function renderPrintable() {
  const m = model();
  $("#printable").innerHTML = `<h1>${esc(m.title)}</h1><p>Your itinerary, day by day.</p>` + m.days.map(d => `<h2>${esc(d.label)}</h2>` + d.slots.map(s => `<h3>${s.name}</h3>${s.items.length ? "<ul>" + s.items.map(i => `<li>${esc(i)}</li>`).join("") + "</ul>" : "<p>Free time.</p>"}`).join("") + (d.note ? `<p><em>Note: ${esc(d.note)}</em></p>` : "")).join("") + `<p class="fine">Sample itinerary from a demonstration site. Casa Marea is a made-up name and the activities are placeholders.</p>`;
}
$("#prn").onclick = () => { renderPrintable(); window.print(); };

/* Minimal PDF writer: A4, built-in Times and Helvetica, text and rules only. */
function pdfStr(s) { return String(s).replace(/[\u2018\u2019]/g, "'").replace(/[\u201c\u201d]/g, '"').replace(/[\u2013\u2014]/g, "-").replace(/\u00b7/g, "-").replace(/[^\x20-\x7e]/g, "?").replace(/\\/g, "\\\\").replace(/\(/g, "\\(").replace(/\)/g, "\\)"); }
function wrap(text, size, width, factor) { const max = Math.floor(width / (size * factor)), words = String(text).split(/\s+/), lines = []; let cur = ""; for (const w of words) { if ((cur + " " + w).trim().length > max) { if (cur) lines.push(cur); cur = w; } else cur = (cur + " " + w).trim(); } if (cur) lines.push(cur); return lines; }
function buildPDF(m) {
  const W = 595, H = 842, L = 64, R = W - 64, pages = []; let ops = [], y = H - 78;
  const F = { serif: "F1", serifI: "F2", sans: "F3", sansB: "F4" };
  const txt = (f, size, x, yy, s, rgb) => ops.push(`BT ${rgb || "0.16 0.125 0.094"} rg /${F[f]} ${size} Tf ${x} ${yy.toFixed(1)} Td (${pdfStr(s)}) Tj ET`);
  const rule = (yy, w, rgb) => ops.push(`${rgb || "0.85 0.79 0.67"} rg ${L} ${yy.toFixed(1)} ${w} 0.8 re f`);
  const newPage = () => { pages.push(ops.join("\n")); ops = []; y = H - 70; };
  const need = h => { if (y - h < 70) newPage(); };
  ops.push("0.62 0.29 0.16 rg 0 " + (H - 14) + " " + W + " 14 re f");
  wrap(m.title, 30, R - L, .47).forEach(l => { txt("serif", 30, L, y, l); y -= 34; });
  txt("serifI", 13, L, y, "Your itinerary, day by day"); y -= 14; rule(y, R - L, "0.62 0.29 0.16"); y -= 30;
  for (const d of m.days) {
    need(90); txt("serif", 20, L, y, d.label); y -= 8; rule(y, R - L); y -= 20;
    for (const s of d.slots) {
      need(40 + 16 * s.items.length); txt("sansB", 8.5, L, y, s.name.toUpperCase(), "0.62 0.29 0.16"); y -= 15;
      if (!s.items.length) { txt("sans", 11, L + 12, y, "Free time", "0.4 0.35 0.29"); y -= 17; }
      for (const it of s.items) { wrap(it, 11, R - L - 24, .5).forEach((ln, i) => { need(16); if (!i) ops.push(`0.62 0.29 0.16 rg ${L + 2} ${(y + 3).toFixed(1)} 3 3 re f`); txt("sans", 11, L + 14, y, ln); y -= 15; }); }
      y -= 6;
    }
    if (d.note) { wrap("Note: " + d.note, 10.5, R - L, .47).forEach(ln => { need(16); txt("serifI", 11, L, y, ln); y -= 15; }); }
    y -= 14;
  }
  need(40); txt("sans", 8, L, 48, "Sample itinerary from a demonstration site. Casa Marea is a made-up name and the activities are placeholders.", "0.4 0.35 0.29");
  pages.push(ops.join("\n"));
  const objs = []; const add = s => { objs.push(s); return objs.length; };
  add("<< /Type /Catalog /Pages 2 0 R >>"); add(""); // pages filled later
  add("<< /Type /Font /Subtype /Type1 /BaseFont /Times-Roman /Encoding /WinAnsiEncoding >>");
  add("<< /Type /Font /Subtype /Type1 /BaseFont /Times-Italic /Encoding /WinAnsiEncoding >>");
  add("<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica /Encoding /WinAnsiEncoding >>");
  add("<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica-Bold /Encoding /WinAnsiEncoding >>");
  const kids = [];
  for (const c of pages) {
    const cid = add(`<< /Length ${c.length} >>\nstream\n${c}\nendstream`);
    const pid = add(`<< /Type /Page /Parent 2 0 R /MediaBox [0 0 ${W} ${H}] /Resources << /Font << /F1 3 0 R /F2 4 0 R /F3 5 0 R /F4 6 0 R >> >> /Contents ${cid} 0 R >>`);
    kids.push(pid + " 0 R");
  }
  objs[1] = `<< /Type /Pages /Kids [${kids.join(" ")}] /Count ${kids.length} >>`;
  let out = "%PDF-1.4\n", offs = [];
  objs.forEach((o, i) => { offs.push(out.length); out += `${i + 1} 0 obj\n${o}\nendobj\n`; });
  const x = out.length; out += `xref\n0 ${objs.length + 1}\n0000000000 65535 f \n` + offs.map(o => String(o).padStart(10, "0") + " 00000 n \n").join("") + `trailer\n<< /Size ${objs.length + 1} /Root 1 0 R >>\nstartxref\n${x}\n%%EOF`;
  return new Blob([out], { type: "application/pdf" });
}
$("#dlPdf").onclick = () => {
  const blob = buildPDF(model()), a = document.createElement("a");
  a.href = URL.createObjectURL(blob); a.download = "casa-marea-itinerary.pdf"; document.body.appendChild(a); a.click(); a.remove();
  setTimeout(() => URL.revokeObjectURL(a.href), 4000);
};
renderItin();

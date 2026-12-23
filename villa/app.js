"use strict";
/* Saltgrove Villas: sample site. No network, no tracking. Booking and itinerary live only in this browser (localStorage). */
const $ = (s, r = document) => r.querySelector(s);
const $$ = (s, r = document) => [...r.querySelectorAll(s)];
const clamp = (x, a, b) => Math.min(b, Math.max(a, x));
const lerp = (a, b, t) => a + (b - a) * t;
const sstep = (a, b, x) => { const t = clamp((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t); };
const esc = s => String(s).replace(/[&<>"']/g, c => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));
const REDUCED = matchMedia("(prefers-reduced-motion: reduce)").matches;
const INR = n => "₹" + Math.round(n).toLocaleString("en-IN");
const store = { get(k, d) { try { return JSON.parse(localStorage.getItem("saltgrove." + k)) ?? d; } catch { return d; } }, set(k, v) { try { localStorage.setItem("saltgrove." + k, JSON.stringify(v)); } catch { /* private mode */ } } };

/* ---------- gentle reveals ---------- */
(function () {
  const els = $$(".rv");
  if (!("IntersectionObserver" in window) || REDUCED) { els.forEach(e => e.classList.add("on")); return; }
  const io = new IntersectionObserver(es => es.forEach(e => { if (e.isIntersecting) { e.target.classList.add("on"); io.unobserve(e.target); } }), { rootMargin: "0px 0px -8% 0px", threshold: .08 });
  els.forEach(e => io.observe(e));
  window.__observeNew = el => io.observe(el);
})();

/* ---------- day to night ---------- */
(function () {
  const story = $("#story"), stage = $("#stage"); if (!story) return;
  const el = id => document.getElementById(id);
  // stars
  let seed = 7; const rnd = () => (seed = (seed * 16807) % 2147483647) / 2147483647;
  el("stars").innerHTML = Array.from({ length: 70 }, () => `<circle cx="${(rnd() * 1200).toFixed(0)}" cy="${(rnd() * 380).toFixed(0)}" r="${(rnd() * 1.6 + .5).toFixed(1)}" fill="#fff6e0" opacity="${(rnd() * .6 + .4).toFixed(2)}"/>`).join("");
  const hex = h => [1, 3, 5].map(i => parseInt(h.slice(i, i + 2), 16));
  const mix = (a, b, t) => "rgb(" + hex(a).map((v, i) => Math.round(lerp(v, hex(b)[i], t))).join(",") + ")";
  // keyframes at p = 0, .34, .67, 1 : [skyTop, skyBottom, seaA, seaB, hillFar, hillNear]
  const K = [
    { p: 0, c: ["#e6b39d", "#fbe2c2", "#b9a3a3", "#7e8fa0", "#a8a98f", "#7a8560"] },
    { p: .28, c: ["#8fc3d6", "#f4efe0", "#6fa3b5", "#3d6f86", "#9aa88a", "#6f7f5a"] },
    { p: .55, c: ["#e08a52", "#f9d79a", "#d9a06f", "#8a6a6a", "#a39a76", "#6a6f48"] },
    { p: .82, c: ["#0d1626", "#38364f", "#1c2a3f", "#0f1a2b", "#2a3345", "#1c2332"] }
  ];
  const colors = p => {
    let i = 0; while (i < K.length - 2 && p > K[i + 1].p) i++;
    const a = K[i], b = K[i + 1], t = clamp((p - a.p) / (b.p - a.p), 0, 1);
    return a.c.map((c, j) => mix(c, b.c[j], t));
  };
  const chapters = $$(".chapter"), ticks = $$(".ticks i");
  let last = -1;
  function frame() {
    const r = story.getBoundingClientRect(), span = story.offsetHeight - stage.offsetHeight;
    const p = clamp(-r.top / span, 0, 1);
    const [top, bot, sa, sb, hf, hn] = colors(p);
    stage.style.background = `linear-gradient(to bottom, ${top}, ${bot} 62%)`;
    el("seaA").setAttribute("stop-color", sa); el("seaB").setAttribute("stop-color", sb);
    el("hillFar").setAttribute("fill", hf); el("hillNear").setAttribute("fill", hn);
    const t = clamp(p / .8, 0, 1);
    const sx = 90 + t * 1020, sy = 445 - Math.sin(Math.PI * t) * 340;
    el("sunG").setAttribute("transform", `translate(${sx} ${sy})`);
    el("sunG").setAttribute("opacity", 1 - sstep(.72, .86, p));
    el("halo").setAttribute("opacity", .5 + .5 * Math.sin(Math.PI * t) * 0 + (p > .55 && p < .8 ? .4 : 0));
    const m = clamp((p - .6) / .4, 0, 1);
    el("moonG").setAttribute("transform", `translate(${lerp(880, 330, m)} ${300 - Math.sin(Math.PI * m) * 120})`);
    el("moonG").setAttribute("opacity", sstep(.66, .84, p));
    el("stars").setAttribute("opacity", sstep(.62, .88, p));
    el("glints").setAttribute("opacity", .5 * (1 - sstep(.7, .9, p)));
    const glow = sstep(.6, .85, p);
    ["win1", "win2", "win3"].forEach(id => el(id).setAttribute("opacity", glow));
    const idx = Math.min(3, Math.floor(p * 4 + .0001) === 4 ? 3 : Math.floor(p * 4));
    if (idx !== last) {
      last = idx;
      chapters.forEach((c, i) => c.classList.toggle("on", i === idx));
      ticks.forEach((c, i) => c.classList.toggle("on", i === idx));
      stage.classList.toggle("night", idx === 3);
    }
  }
  let raf = 0; const req = () => { if (!raf) raf = requestAnimationFrame(() => { raf = 0; frame(); }); };
  addEventListener("scroll", req, { passive: true }); addEventListener("resize", req); frame();
})();

/* ---------- rooms ---------- */
const ROOMS = [
  { id: "garden", name: "Garden Room", rate: 8500, max: 2, size: "32 m²", feat: ["King bed, rain shower", "Opens onto the kitchen garden", "Breakfast from the farm"], art: ["#dfe8c5", "#9fb27a", "leaf"] },
  { id: "terrace", name: "Terrace Suite", rate: 14200, max: 3, size: "48 m²", feat: ["Private terrace over the paddy", "Sitting room, daybed", "Breakfast from the farm"], art: ["#f6dcb6", "#c9a468", "steps"] },
  { id: "sea", name: "Sea-view Villa", rate: 22000, max: 4, size: "72 m²", feat: ["Two bedrooms, sea-facing deck", "Short walk to the beach", "Breakfast and a sunset drink"], art: ["#cfe3e8", "#6fa3b5", "sea"] },
  { id: "pool", name: "Pool Villa", rate: 31500, max: 5, size: "110 m²", feat: ["Three bedrooms, private pool", "Own kitchen and a host", "All meals from the farm kitchen"], art: ["#f4d8c2", "#c9783f", "pool"] }
];
function roomArt([a, b, kind]) {
  const shapes = {
    leaf: `<path d="M200 190c-50-30-60-80-40-120 50 10 80 50 40 120Z" fill="${b}"/><path d="M200 190c30-30 70-40 100-20-10 40-50 50-100 20Z" fill="#74875a"/>`,
    steps: `<path d="M0 190h120v-30h90v-30h90v-30h100v120H0Z" fill="${b}"/><path d="M0 190h400v50H0Z" fill="#8a6a3f" opacity=".5"/>`,
    sea: `<rect y="130" width="400" height="110" fill="${b}"/><circle cx="290" cy="100" r="28" fill="#fff3cf"/><path d="M60 170h120M120 195h140" stroke="#fff" stroke-width="3" opacity=".6"/>`,
    pool: `<rect x="70" y="140" width="260" height="70" rx="6" fill="#8fd0dc"/><rect x="70" y="140" width="260" height="70" rx="6" fill="none" stroke="#fff" stroke-width="4"/><path d="M100 170q30-14 60 0t60 0t60 0" stroke="#fff" stroke-width="3" fill="none" opacity=".7"/>`
  };
  return `<svg viewBox="0 0 400 240" role="img" aria-hidden="true"><rect width="400" height="240" fill="${a}"/>${shapes[kind]}</svg>`;
}
const roomGrid = $("#roomGrid");
roomGrid.innerHTML = ROOMS.map(r => `<article class="room rv">${roomArt(r.art)}<div class="body"><h3>${r.name}</h3><div class="rate">${INR(r.rate)} <small>per night, sample rate</small></div><span class="mono">${r.size} · sleeps ${r.max}</span><ul>${r.feat.map(f => `<li>${f}</li>`).join("")}</ul><button class="btn ghost" type="button" data-room="${r.id}">Choose this room</button></div></article>`).join("");
$$(".room.rv", roomGrid).forEach(e => window.__observeNew ? window.__observeNew(e) : e.classList.add("on"));
if (REDUCED || !window.__observeNew) $$(".room", roomGrid).forEach(e => e.classList.add("on"));

/* ---------- estate map ---------- */
const PLACES = [
  { id: "arrival", n: "Arrival & reception", x: 470, y: 345, t: "Where the lane ends", d: "Tea and a cold towel on arrival. Luggage goes ahead by cart while you walk down through the grove." },
  { id: "villas", n: "The villas", x: 735, y: 385, t: "Eight villas, no two alike", d: "Low, whitewashed, with deep verandas. Each is set apart so you hear the sea, not your neighbours." },
  { id: "pool", n: "Pool terrace", x: 615, y: 430, t: "A long pool in the shade", d: "Open from sunrise. Towels, fresh lime water and a quiet corner for reading." },
  { id: "paddy", n: "Paddy terraces", x: 300, y: 175, t: "Terraces that change with the seasons", d: "Green in the monsoon, gold before harvest. A farm host walks guests along the bunds in the morning." },
  { id: "grove", n: "Coconut grove", x: 800, y: 150, t: "Shade, and fresh coconut water", d: "Hammocks between the palms. Coconuts are cut to order." },
  { id: "kitchen", n: "Farm kitchen & garden", x: 140, y: 335, t: "Cooking from the garden", d: "Daily menu follows what is ripe. Guests can join the morning harvest and a cooking class." },
  { id: "beach", n: "Beach & jetty", x: 540, y: 565, t: "A private stretch of sand", d: "Ten minutes on foot from the villas. A small jetty for evening boat rides when the tide allows." }
];
const pins = $("#pins");
pins.innerHTML = PLACES.map(p => `<g class="pin" tabindex="0" role="button" aria-label="${esc(p.n)}" aria-pressed="false" data-id="${p.id}"><circle class="h" cx="${p.x}" cy="${p.y}" r="28"/><circle class="d" cx="${p.x}" cy="${p.y}" r="11"/><text x="${p.x + 20}" y="${p.y + 8}">${esc(p.n)}</text></g>`).join("");
const plist = $("#plist");
plist.innerHTML = PLACES.map(p => `<li><button type="button" data-id="${p.id}" aria-pressed="false">${esc(p.n)}</button></li>`).join("");
function showPlace(id) {
  const p = PLACES.find(x => x.id === id) || PLACES[3];
  $("#mapPanel").innerHTML = `<span class="mono">${esc(p.n)}</span><h3>${esc(p.t)}</h3><p>${esc(p.d)}</p>`;
  $$(".pin").forEach(g => { const on = g.dataset.id === p.id; g.classList.toggle("on", on); g.setAttribute("aria-pressed", on); });
  $$("#plist button").forEach(b => b.setAttribute("aria-pressed", b.dataset.id === p.id));
}
pins.addEventListener("click", e => { const g = e.target.closest(".pin"); if (g) showPlace(g.dataset.id); });
pins.addEventListener("keydown", e => { if ((e.key === "Enter" || e.key === " ") && e.target.closest(".pin")) { e.preventDefault(); showPlace(e.target.closest(".pin").dataset.id); } });
plist.addEventListener("click", e => { const b = e.target.closest("button"); if (b) showPlace(b.dataset.id); });
showPlace("paddy");

/* ---------- booking ---------- */
const today = new Date(); today.setHours(0, 0, 0, 0);
const ymd = d => `${d.getFullYear()}-${String(d.getMonth() + 1).padStart(2, "0")}-${String(d.getDate()).padStart(2, "0")}`;
const parse = s => { const [y, m, d] = s.split("-").map(Number); return new Date(y, m - 1, d); };
const fmt = s => parse(s).toLocaleDateString("en-GB", { weekday: "short", day: "numeric", month: "short", year: "numeric" });
const nightsOf = b => b.checkin && b.checkout ? Math.round((parse(b.checkout) - parse(b.checkin)) / 864e5) : 0;
let B = Object.assign({ step: 1, checkin: "", checkout: "", guests: 2, room: "", name: "", email: "", note: "", ref: "" }, store.get("booking", {}));
if (B.step === 4) B.step = 1;
const bbody = $("#bbody"), bsum = $("#bsum"), bsteps = $("#bsteps");
const saveB = () => store.set("booking", B);
function renderSummary() {
  const room = ROOMS.find(r => r.id === B.room), n = nightsOf(B);
  const rows = [["Check in", B.checkin ? fmt(B.checkin) : "–"], ["Check out", B.checkout ? fmt(B.checkout) : "–"], ["Nights", n || "–"], ["Guests", B.guests], ["Room", room ? room.name : "–"]];
  bsum.innerHTML = `<h3>Your stay</h3><dl>${rows.map(([k, v]) => `<dt>${k}</dt><dd>${esc(v)}</dd>`).join("")}</dl>` + (room && n ? `<div class="total"><span>${n} × ${INR(room.rate)}</span><span>${INR(room.rate * n)}</span></div><p class="fine">Sample rate. Taxes and fees are not included in this demo.</p>` : `<p class="fine">Choose dates and a room to see the total.</p>`);
}
function renderSteps() { $$("li", bsteps).forEach((li, i) => { li.classList.toggle("on", i === B.step - 1); li.classList.toggle("done", i < B.step - 1); if (i === B.step - 1) li.setAttribute("aria-current", "step"); else li.removeAttribute("aria-current"); }); }
function stepView() {
  renderSteps(); renderSummary();
  if (B.step === 1) {
    bbody.innerHTML = `<form class="f" id="f1" novalidate><h3 tabindex="-1" id="bh">When are you coming?</h3>
      <div class="row2"><label>Check in<input type="date" id="ci" min="${ymd(today)}" value="${B.checkin}" required></label><label>Check out<input type="date" id="co" min="${ymd(today)}" value="${B.checkout}" required></label></div>
      <label>Guests<select id="gu">${[1, 2, 3, 4, 5].map(n => `<option value="${n}" ${n == B.guests ? "selected" : ""}>${n} guest${n > 1 ? "s" : ""}</option>`).join("")}</select></label>
      <p class="err" id="e1" role="alert"></p><div class="acts"><button class="btn" type="submit">Choose a room</button></div></form>`;
    $("#f1").onsubmit = e => {
      e.preventDefault();
      const ci = $("#ci").value, co = $("#co").value; let msg = "";
      if (!ci || !co) msg = "Please choose both dates.";
      else if (parse(ci) < today) msg = "Check-in cannot be in the past.";
      else if (parse(co) <= parse(ci)) msg = "Check-out must be after check-in.";
      else if ((parse(co) - parse(ci)) / 864e5 > 14) msg = "Stays are limited to 14 nights in this demo.";
      $("#e1").textContent = msg; if (msg) return;
      B.checkin = ci; B.checkout = co; B.guests = +$("#gu").value; if (ROOMS.find(r => r.id === B.room)?.max < B.guests) B.room = "";
      B.step = 2; saveB(); stepView(); syncItineraryDays(); focusH();
    };
    $("#ci").onchange = () => { const v = $("#ci").value; if (v) { $("#co").min = ymd(new Date(parse(v).getTime() + 864e5)); } };
  } else if (B.step === 2) {
    const n = nightsOf(B);
    bbody.innerHTML = `<form class="f" id="f2" novalidate><h3 tabindex="-1" id="bh">Choose your room</h3><div class="opts" role="radiogroup" aria-label="Rooms">${ROOMS.map(r => { const ok = r.max >= B.guests; return `<label class="opt ${ok ? "" : "na"}"><input type="radio" name="room" value="${r.id}" ${B.room === r.id ? "checked" : ""} ${ok ? "" : "disabled"}><span><b>${r.name}</b><small>${r.size} · sleeps ${r.max}${ok ? "" : " · too small for your group"}</small></span><span class="tot">${INR(r.rate * n)}<small>${INR(r.rate)} / night</small></span></label>`; }).join("")}</div>
      <p class="err" id="e2" role="alert"></p><div class="acts"><button class="btn ghost" type="button" id="b2">Back</button><button class="btn" type="submit">Your details</button></div></form>`;
    $("#b2").onclick = () => { B.step = 1; saveB(); stepView(); focusH(); };
    $$("#f2 input").forEach(i => i.onchange = () => { B.room = i.value; saveB(); renderSummary(); });
    $("#f2").onsubmit = e => { e.preventDefault(); const c = $("#f2 input:checked"); if (!c) { $("#e2").textContent = "Please choose a room."; return; } B.room = c.value; B.step = 3; saveB(); stepView(); focusH(); };
  } else if (B.step === 3) {
    bbody.innerHTML = `<form class="f" id="f3" novalidate><h3 tabindex="-1" id="bh">Who is travelling?</h3>
      <label>Full name<input id="nm" autocomplete="name" value="${esc(B.name)}" required></label>
      <label>Email<input id="em" type="email" autocomplete="email" value="${esc(B.email)}" required></label>
      <label>Anything we should know? (optional)<input id="nt" value="${esc(B.note)}" maxlength="200"></label>
      <p class="fine">This is a demonstration: your details stay in this browser and are not sent anywhere.</p>
      <p class="err" id="e3" role="alert"></p><div class="acts"><button class="btn ghost" type="button" id="b3">Back</button><button class="btn" type="submit">Confirm request</button></div></form>`;
    $("#b3").onclick = () => { B.name = $("#nm").value; B.email = $("#em").value; B.step = 2; saveB(); stepView(); focusH(); };
    $("#f3").onsubmit = e => {
      e.preventDefault(); const nm = $("#nm").value.trim(), em = $("#em").value.trim(); let msg = "";
      if (nm.length < 2) msg = "Please enter your name."; else if (!/^[^@\s]+@[^@\s]+\.[^@\s]+$/.test(em)) msg = "Please enter a valid email address.";
      $("#e3").textContent = msg; if (msg) return;
      B.name = nm; B.email = em; B.note = $("#nt").value.trim(); B.ref = "SGV-" + Math.random().toString(36).slice(2, 6).toUpperCase();
      B.step = 4; saveB(); stepView(); syncItineraryDays(); focusH();
    };
  } else {
    const room = ROOMS.find(r => r.id === B.room), n = nightsOf(B);
    bbody.innerHTML = `<div class="done-box"><h3 tabindex="-1" id="bh">Request noted, ${esc(B.name.split(" ")[0])}</h3><p>Reference <b>${esc(B.ref)}</b>: ${esc(room.name)}, ${n} night${n > 1 ? "s" : ""}, ${fmt(B.checkin)} to ${fmt(B.checkout)}.</p><p class="fine">Demonstration only: no request was sent and nothing was charged. Next, build your itinerary below.</p><div class="acts"><a class="btn" href="#itinerary">Build my itinerary</a><button class="btn ghost" type="button" id="again">Start again</button></div></div>`;
    $("#again").onclick = () => { B = { step: 1, checkin: "", checkout: "", guests: 2, room: "", name: "", email: "", note: "", ref: "" }; saveB(); stepView(); focusH(); };
  }
}
function focusH() { const h = $("#bh"); if (h) h.focus({ preventScroll: false }); }
roomGrid.addEventListener("click", e => { const b = e.target.closest("[data-room]"); if (!b) return; const r = ROOMS.find(x => x.id === b.dataset.room); if (B.step === 4) B.step = 1; B.room = r.id; if (r.max < B.guests) B.guests = r.max; saveB(); stepView(); $("#book").scrollIntoView({ behavior: REDUCED ? "auto" : "smooth" }); });
stepView();

/* ---------- itinerary ---------- */
const ACTS = [
  { id: "sunrise", t: "Sunrise beach walk", s: "Morning", time: "06:00", d: "Barefoot along the empty shoreline, with tea waiting at the end." },
  { id: "paddy", t: "Paddy terrace walk", s: "Morning", time: "07:30", d: "Walk the bunds with the farm host and learn what is growing this season." },
  { id: "cook", t: "Farm kitchen cooking class", s: "Morning", time: "10:00", d: "Harvest, chop and cook lunch from the garden." },
  { id: "yoga", t: "Yoga on the terrace", s: "Morning", time: "06:30", d: "An easy hour, open to all levels." },
  { id: "grove", t: "Coconut grove tasting", s: "Afternoon", time: "15:00", d: "Fresh coconut water, jaggery and a story about the palms." },
  { id: "market", t: "Village market visit", s: "Afternoon", time: "14:00", d: "A guided walk through the nearest weekly market." },
  { id: "spa", t: "Herbal spa hour", s: "Afternoon", time: "16:00", d: "Treatments using oils and herbs from the estate." },
  { id: "boat", t: "Evening boat ride", s: "Evening", time: "17:30", d: "From the jetty, when the tide allows." },
  { id: "sunset", t: "Sunset drinks on the deck", s: "Evening", time: "18:15", d: "A tray of fruit, snacks and something cold." },
  { id: "dinner", t: "Lantern dinner", s: "Evening", time: "20:00", d: "Dinner under the palms from the day's harvest." },
  { id: "stars", t: "Stargazing", s: "Evening", time: "21:30", d: "Blankets, hot milk and a guide to the night sky." }
];
const SL = { Morning: 0, Afternoon: 1, Evening: 2 };
let P = Object.assign({ days: 3, items: {}, name: "", manual: false }, store.get("plan", {}));
let curDay = 1;
const iDays = $("#iDays"), iName = $("#iName");
iDays.innerHTML = [1, 2, 3, 4, 5, 6, 7].map(n => `<option value="${n}">${n} day${n > 1 ? "s" : ""}</option>`).join("");
const savePlan = () => store.set("plan", P);
function syncItineraryDays() { const n = nightsOf(B); if (n > 0 && !P.manual) { P.days = clamp(n + 1, 1, 7); savePlan(); } renderIt(); }
function renderTabs() {
  $("#dtabs").innerHTML = Array.from({ length: P.days }, (_, i) => `<button type="button" role="tab" id="tab${i + 1}" aria-selected="${curDay === i + 1}" data-d="${i + 1}">Day ${i + 1}</button>`).join("");
  $("#catTitle").textContent = "Add to Day " + curDay;
}
function renderCat() {
  const have = new Set(P.items[curDay] || []);
  $("#cat").innerHTML = ["Morning", "Afternoon", "Evening"].map(s => `<h4>${s}</h4>` + ACTS.filter(a => a.s === s).sort((a, b) => a.time.localeCompare(b.time)).map(a => `<div class="act"><div><b>${a.t}</b><span>${a.time} · ${a.d}</span></div><button class="add" type="button" data-a="${a.id}" ${have.has(a.id) ? "disabled" : ""} aria-label="Add ${esc(a.t)} to Day ${curDay}">${have.has(a.id) ? "Added" : "Add"}</button></div>`).join("")).join("");
}
function renderPlan() {
  $("#plan").innerHTML = Array.from({ length: P.days }, (_, i) => {
    const d = i + 1, list = P.items[d] || [];
    const date = B.checkin ? " · " + parse(B.checkin).toLocaleDateString("en-GB", { weekday: "short", day: "numeric", month: "short" }).replace(/^/, "") : "";
    let dateTxt = ""; if (B.checkin) { const dt = new Date(parse(B.checkin).getTime() + i * 864e5); dateTxt = " · " + dt.toLocaleDateString("en-GB", { weekday: "short", day: "numeric", month: "short" }); }
    return `<div class="dayc"><h3>Day ${d}<span class="mono">${dateTxt}</span></h3>${list.length ? `<ol>${list.map((id, k) => { const a = ACTS.find(x => x.id === id); return `<li><span class="sl">${a.time}</span><span><b>${a.t}</b></span><span class="mini"><button type="button" data-mv="-1" data-d="${d}" data-k="${k}" aria-label="Move ${esc(a.t)} up" ${k === 0 ? "disabled" : ""}>↑</button><button type="button" data-mv="1" data-d="${d}" data-k="${k}" aria-label="Move ${esc(a.t)} down" ${k === list.length - 1 ? "disabled" : ""}>↓</button><button type="button" data-rm="1" data-d="${d}" data-k="${k}" aria-label="Remove ${esc(a.t)}">✕</button></span></li>`; }).join("")}</ol>` : `<p class="empty">Nothing planned yet. Add something from the list.</p>`}</div>`;
  }).join("");
}
function renderIt() { if (curDay > P.days) curDay = P.days; iDays.value = P.days; iName.value = P.name || B.name || ""; renderTabs(); renderCat(); renderPlan(); }
iDays.onchange = () => { P.days = +iDays.value; P.manual = true; Object.keys(P.items).forEach(k => { if (+k > P.days) delete P.items[k]; }); savePlan(); renderIt(); };
iName.oninput = () => { P.name = iName.value; savePlan(); };
$("#dtabs").addEventListener("click", e => { const b = e.target.closest("[data-d]"); if (b) { curDay = +b.dataset.d; renderTabs(); renderCat(); $("#tab" + curDay).focus(); } });
$("#dtabs").addEventListener("keydown", e => { if (e.key === "ArrowRight" || e.key === "ArrowLeft") { curDay = clamp(curDay + (e.key === "ArrowRight" ? 1 : -1), 1, P.days); renderTabs(); renderCat(); $("#tab" + curDay).focus(); } });
$("#cat").addEventListener("click", e => { const b = e.target.closest("[data-a]"); if (!b) return; (P.items[curDay] = P.items[curDay] || []).push(b.dataset.a); savePlan(); renderCat(); renderPlan(); });
$("#plan").addEventListener("click", e => {
  const b = e.target.closest("button"); if (!b) return; const d = +b.dataset.d, k = +b.dataset.k, list = P.items[d] || [];
  if (b.dataset.rm) list.splice(k, 1); else if (b.dataset.mv) { const j = k + +b.dataset.mv; if (j >= 0 && j < list.length) [list[k], list[j]] = [list[j], list[k]]; } else return;
  P.items[d] = list; savePlan(); renderPlan(); renderCat();
  const nb = $(`#plan [data-d="${d}"][data-k="${b.dataset.mv ? k + +b.dataset.mv : k}"][${b.dataset.mv ? "data-mv" : "data-rm"}="${b.dataset.mv || 1}"]`) || $("#plan button"); if (nb) nb.focus();
});
$("#clrBtn").onclick = () => { P.items = {}; savePlan(); renderIt(); };

function buildPrint() {
  const room = ROOMS.find(r => r.id === B.room), n = nightsOf(B);
  const meta = [P.name || B.name ? "Prepared for " + esc(P.name || B.name) : "", B.checkin && B.checkout ? `${fmt(B.checkin)} to ${fmt(B.checkout)}` : "", room ? esc(room.name) : ""].filter(Boolean).join(" · ");
  const days = Array.from({ length: P.days }, (_, i) => {
    const list = P.items[i + 1] || []; let dt = ""; if (B.checkin) dt = " · " + new Date(parse(B.checkin).getTime() + i * 864e5).toLocaleDateString("en-GB", { weekday: "long", day: "numeric", month: "long" });
    return `<h2>Day ${i + 1}${dt}</h2>` + (list.length ? `<table>${list.map(id => { const a = ACTS.find(x => x.id === id); return `<tr><td class="t">${a.time}</td><td><b>${esc(a.t)}</b><br>${esc(a.d)}</td></tr>`; }).join("")}</table>` : `<p><em>Free day: nothing planned.</em></p>`);
  }).join("");
  $("#printDoc").innerHTML = `<h1>Your Saltgrove <em>itinerary</em></h1><p class="meta">${meta || "Sample itinerary"}</p>${days}<p class="foot">Saltgrove Villas is a sample website: all names, times and descriptions are placeholders. ${n ? "" : ""}Activities are subject to weather and tide.</p>`;
}
$("#pdfBtn").onclick = () => { buildPrint(); window.print(); };
addEventListener("beforeprint", buildPrint);
renderIt();

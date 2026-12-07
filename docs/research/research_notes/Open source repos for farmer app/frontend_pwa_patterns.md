# Frontend libraries, repositories and design patterns for a low-literacy, low-end-phone, offline-first, multilingual farmer PWA (India)

Research date: 2026-12-07.

**How the numbers were verified (read first)**
- The GitHub API (`gh api repos/...`) was blocked in this session (HTTP 403, "GitHub access to this repository is not enabled"). cdn.jsdelivr.net, unpkg.com, esm.sh, developer.mozilla.org, developer.chrome.com, web.dev, caniuse.com and w3.org were also blocked by the network proxy. So **GitHub `pushed_at`, `archived` and star counts are NOT verified** for any repo below.
- What *was* reachable: the npm registry (`registry.npmjs.org`), `raw.githubusercontent.com` (READMEs, licence files, MDN source in `mdn/content`, MDN `browser-compat-data`, W3C WCAG source, Lighthouse docs), and OpenAlex.
- **Maintenance status** is therefore approximated by the **npm publish date of the latest version** (from `registry.npmjs.org/<pkg>`). Licence = the SPDX id in the latest version's `package.json` on npm, cross-checked against the repo LICENSE/README on raw.githubusercontent.com where noted.
- **Sizes** were measured by me: I downloaded each package's npm tarball and ran `wc -c` (raw) and `gzip -9 | wc -c` (gz) on the exact file you would vendor or load. Served sizes over brotli would be a little smaller. Where a file name is given, it is the file inside the npm package, which jsDelivr serves at `https://cdn.jsdelivr.net/npm/<pkg>@<ver>/<path>`. Because jsDelivr was blocked here, **the CDN URLs were not fetched live**; they follow jsDelivr's standard npm path layout.
- Repo URLs come from the `repository` field in npm metadata. Mark "(unverified)" means I could not confirm the claim from a primary source in this session.

## 1. Offline/PWA: Workbox without a bundler, idb-keyval, Background Sync, storage persistence, install prompts, iOS limits

### Takeaway
Workbox can be used with no build step through `workbox-sw` (`importScripts`), with modules loaded from Google's CDN or from vendored local copies via `modulePathPrefix`. The core modules come to about 11 KB gzipped, but the hand-written SW you already have may be just as good. Use idb-keyval (Apache-2.0, ~1.6 KB gz) for "last advice" storage, call `navigator.storage.persist()` (silently auto-granted or denied in Chrome), and treat Background Sync and `beforeinstallprompt` as Chromium-only progressive enhancements. On iOS, install goes through the Share menu (16.4+), and Safari can wipe script-written storage after 7 days without interaction.

### Cited Findings
**Workbox**
- Repo https://github.com/GoogleChrome/workbox. npm `workbox-sw` 7.4.1, **MIT**, published 2026-05-04, so the project was maintained as of mid-2026 — [npm registry](https://registry.npmjs.org/workbox-sw)
- The README has a "Maintenance update": Workbox was "originally developed by members of Chrome's developer relations team… From now on, Chrome's Aurora team will be the new owners of Workbox." Licence MIT — [Workbox README (v7 branch)](https://raw.githubusercontent.com/GoogleChrome/workbox/v7/README.md)
- `workbox-sw` 7.4.1 hard-codes a default CDN base of `https://storage.googleapis.com/workbox-cdn/releases/7.4.1`. Its source also contains the `modulePathPrefix` option, which lets the loader pull modules from a local folder instead. Found by grepping `build/workbox-sw.js` in the npm tarball — [npm tarball workbox-sw@7.4.1](https://registry.npmjs.org/workbox-sw/7.4.1)
- Measured sizes (gzip -9 of `build/*.prod.js` from the npm tarballs, v7.4.1). Source: [npm registry](https://registry.npmjs.org/workbox-core):

| File | raw B | gz B |
|---|---|---|
| workbox-sw.js (loader) | 1,345 | 758 |
| workbox-core.prod.js | 3,126 | 1,481 |
| workbox-routing.prod.js | 3,476 | 1,495 |
| workbox-strategies.prod.js | 6,934 | 2,348 |
| workbox-precaching.prod.js | 7,009 | 2,606 |
| workbox-expiration.prod.js | 6,405 | 2,548 |
| workbox-background-sync.prod.js | 8,207 | 3,071 |

- Serwist (https://github.com/serwist/serwist) is a Workbox fork whose project page frames it as created because Workbox development had "stagnated". This is the fork's own claim — [WebSearch result: github.com/serwist/serwist](https://www.github.com/serwist/serwist)

**idb-keyval / idb**
- idb-keyval: https://github.com/jakearchibald/idb-keyval, v6.3.0, **Apache-2.0**, published 2026-07-08. `dist/index.js` is ESM, 6,943 B raw / **1,599 B gz** — [npm registry](https://registry.npmjs.org/idb-keyval)
- idb (promise wrapper around full IndexedDB, for when you need indexes or cursors): https://github.com/jakearchibald/idb, v8.0.4, **ISC**, published 2026-10-06. `build/index.js` is 11,581 B raw / 3,354 B gz — [npm registry](https://registry.npmjs.org/idb)

**Storage quota and persistence (MDN, from mdn/content source)**
- Data is "best-effort" by default. Persistent data "is only evicted… if the user chooses to". Opt in with `navigator.storage.persist()` — [MDN: Storage quotas and eviction criteria](https://raw.githubusercontent.com/mdn/content/main/files/en-us/web/api/storage_api/storage_quotas_and_eviction_criteria/index.md)
- "Safari and most Chromium-based browsers… automatically approve or deny the request based on the user's history of interaction with the site and do not show any prompts." Firefox shows a permission popup — [same MDN page](https://raw.githubusercontent.com/mdn/content/main/files/en-us/web/api/storage_api/storage_quotas_and_eviction_criteria/index.md)
- Chromium: an origin "can store up to 60% of the total disk size in both persistent and best-effort modes" — [same](https://raw.githubusercontent.com/mdn/content/main/files/en-us/web/api/storage_api/storage_quotas_and_eviction_criteria/index.md)
- When an origin is evicted, "all of its data, not parts of it, is deleted at the same time" (IndexedDB and Cache together) — [same](https://raw.githubusercontent.com/mdn/content/main/files/en-us/web/api/storage_api/storage_quotas_and_eviction_criteria/index.md)
- Safari: "If an origin has no user interaction… in the last seven days of browser use, its data created from script will be deleted" (with tracking prevention on) — [same](https://raw.githubusercontent.com/mdn/content/main/files/en-us/web/api/storage_api/storage_quotas_and_eviction_criteria/index.md)
- `StorageManager.persist()` is supported in Chrome 55+ (Android mirrors desktop), Firefox 57+ and Safari 15.2+ — [MDN browser-compat-data StorageManager.json](https://raw.githubusercontent.com/mdn/browser-compat-data/main/api/StorageManager.json)

**Background Sync**
- `SyncManager` is supported in Chrome 49+ and Chrome Android (mirror). It is **not** supported in Firefox, Safari / iOS Safari, or Android WebView — [MDN BCD SyncManager.json](https://raw.githubusercontent.com/mdn/browser-compat-data/main/api/SyncManager.json)

**Install prompts**
- `BeforeInstallPromptEvent` is supported in Chrome 44+ / Chrome Android and Samsung Internet 5.0+. It is not supported in Firefox or Safari. BCD flags it as **experimental, not standards-track** — [MDN BCD BeforeInstallPromptEvent.json](https://raw.githubusercontent.com/mdn/browser-compat-data/main/api/BeforeInstallPromptEvent.json)
- Chromium installability requires a manifest with `name`/`short_name`, **192px and 512px icons**, `start_url`, `display`/`display_override`, and `prefer_related_applications` false or absent — [MDN: Making PWAs installable](https://raw.githubusercontent.com/mdn/content/main/files/en-us/web/progressive_web_apps/guides/making_pwas_installable/index.md)
- iOS: "On iOS 16.4 and later, PWAs can be installed from the Share menu in Safari, Chrome, Edge, Firefox, and Orion". On 16.3 and earlier, only Safari can install. Firefox desktop does not support manifest install — [same MDN page](https://raw.githubusercontent.com/mdn/content/main/files/en-us/web/progressive_web_apps/guides/making_pwas_installable/index.md)
- PWABuilder can package a PWA for Google Play, Microsoft Store, Meta Quest and the iOS App Store — [same MDN page](https://raw.githubusercontent.com/mdn/content/main/files/en-us/web/progressive_web_apps/guides/making_pwas_installable/index.md)
- `@khmyznikov/pwa-install` (https://github.com/khmyznikov/pwa-install) is a ready-made install-prompt web component. v0.7.0, **MIT**, published 2026-09-14. `dist/pwa-install.bundle.js` is 163,390 B raw / **44,660 B gz** — [npm registry](https://registry.npmjs.org/@khmyznikov/pwa-install)

### Inferences
- **Adopt-without-build recipe (Workbox):** in `sw.js`, call `importScripts('/vendor/workbox/workbox-sw.js'); workbox.setConfig({modulePathPrefix: '/vendor/workbox/', debug: false});`, then use `workbox.routing.registerRoute(...)` with `workbox.strategies.StaleWhileRevalidate` / `NetworkFirst`. Vendor the `*.prod.js` files listed above from the npm tarballs, so you do not depend on storage.googleapis.com reaching a 2G phone. Precaching needs a revisioned manifest list, which you would maintain by hand (or with a tiny script) because there is no build step.
- **Whether to adopt Workbox at all:** Workbox mainly adds a tested expiration plugin (`workbox-expiration`, ~2.5 KB gz) and a background-sync queue (~3 KB gz). If the hand-written SW already does cache-first shell, network-first with fallback for advice, and versioned cache cleanup, the main gains are cache-size limits and the retry queue. I would keep it vanilla and borrow patterns, or vendor only `core + routing + strategies + expiration` (~8 KB gz).
- **Background Sync** cannot be relied on: it is not available in Safari, Firefox or Android WebView. Always keep an in-app "outbox" in IndexedDB (idb-keyval) that is flushed on `online` events and on app open. Register `sync` as an extra trigger only when `'sync' in registration`.
- Call `navigator.storage.persist()` after a meaningful engagement, such as the first saved advice. Chrome decides silently, so log `navigator.storage.persisted()` to analytics to learn the grant rate. Because eviction is whole-origin, keep the "last advice" small and also render it into the cached HTML shell as a fallback.
- **Install prompt:** a 44.7 KB gz component is about 20 to 40 times larger than a hand-rolled `beforeinstallprompt` handler (inference from typical size). For a 2G budget, hand-roll an icon-only "add to home" button for Chromium/Samsung Internet and a pictorial Share-menu hint for iOS.

### Gaps
- GitHub activity (`pushed_at`, archived flag) for Workbox, idb-keyval and pwa-install could not be verified because the GitHub API was blocked.
- I could not confirm from a primary source whether home-screen-installed web apps on iOS are exempt from Safari's 7-day script-storage eviction. The MDN section fetched does not state an exemption. Check the WebKit blog before relying on this.
- iOS Web Push and badging limits were not researched (out of scope given the Android-first audience).

## 2. Icon sets for crops, weather and soil: licences and crop coverage

### Takeaway
No single permissive set covers all six target crops. Emoji sets (Noto Emoji is the most permissive: OFL font / Apache-2.0 SVGs) give you rice 🌾, maize 🌽, beans/pulses 🫘 and peanuts 🥜. Tabler, Lucide, Material Symbols and MDI give wheat, tractor, pest, sprinkler and weather. Only **game-icons.net (CC BY 3.0)** has named **cotton** and **sugarcane** icons, so plan on commissioning or adapting a few crop pictograms (cotton, sugarcane, mustard, millets, jute).

### Cited Findings
**Licences, versions, maintenance (npm latest publish date)**

| Set | Repo | Licence (graphics) | Latest npm / date | Notes |
|---|---|---|---|---|
| OpenMoji | https://github.com/hfg-gmuend/openmoji | **CC BY-SA 4.0** (graphics); code LGPL-3.0 | openmoji 17.0.0, 2026-04-23 | [README](https://raw.githubusercontent.com/hfg-gmuend/openmoji/master/README.md), [npm](https://registry.npmjs.org/openmoji) |
| Twemoji (original) | https://github.com/twitter/twemoji | Graphics **CC BY 4.0**, code MIT | twemoji 14.0.2, 2022-03-31 (stale) | [npm](https://registry.npmjs.org/twemoji) |
| Twemoji (community fork) | https://github.com/jdecked/twemoji | Graphics CC-BY 4.0, code MIT | `@twemoji/svg` 15.0.0, 2023-12-10 (repo field points to boywithkeyboard/twemoji_svg) | [README](https://raw.githubusercontent.com/jdecked/twemoji/main/README.md), [LICENSE-GRAPHICS](https://raw.githubusercontent.com/jdecked/twemoji/main/LICENSE-GRAPHICS), [npm](https://registry.npmjs.org/@twemoji/svg) |
| Noto Emoji | https://github.com/googlefonts/noto-emoji | Font **OFL 1.1**; "Tools and most image resources are under the Apache license, version 2.0" | `@iconify-json/noto` 1.2.10, 2026-10-28 | [README](https://raw.githubusercontent.com/googlefonts/noto-emoji/main/README.md) |
| Material Symbols | https://github.com/google/material-design-icons (npm mirror https://github.com/marella/material-symbols) | **Apache-2.0** | `@material-symbols/svg-400` 0.50.0, 2026-12-04 | [npm](https://registry.npmjs.org/@material-symbols/svg-400) |
| Phosphor | https://github.com/phosphor-icons/core | **MIT** | `@phosphor-icons/core` 2.1.1, 2024-03-29; `@phosphor-icons/web` 2.1.2, 2025-03-31 | [npm](https://registry.npmjs.org/@phosphor-icons/core) |
| Lucide | https://github.com/lucide-icons/lucide | **ISC** | `lucide-static` 1.88.0, 2026-12-05 (very active) | [npm](https://registry.npmjs.org/lucide-static) |
| Tabler | https://github.com/tabler/tabler-icons | **MIT** | `@tabler/icons` 3.55.0, 2026-12-01; 5,525 outline icons | [npm](https://registry.npmjs.org/@tabler/icons) |
| Material Design Icons (Pictogrammers) | https://github.com/Templarian/MaterialDesign | **Apache-2.0** | `@iconify-json/mdi` 1.2.3 | [npm](https://registry.npmjs.org/@iconify-json/mdi/latest) (iconify `info.json`) |
| Healthicons | https://github.com/resolvetosavelives/healthicons | **MIT** | `@iconify-json/healthicons` 1.2.19, 2026-11-28 | [npm](https://registry.npmjs.org/@iconify-json/healthicons) |
| game-icons.net | https://github.com/game-icons/icons | **CC BY 3.0** ("or CC0 if mentioned"); per-author credit | `@iconify-json/game-icons` 1.2.4, 2026-04-24 | [license.txt](https://raw.githubusercontent.com/game-icons/icons/master/license.txt) |
| Fluent Emoji (flat) | (Microsoft) | **MIT** (per iconify package) | `@iconify-json/fluent-emoji-flat` 1.2.6, 2026-08-27 | [npm](https://registry.npmjs.org/@iconify-json/fluent-emoji-flat) |

- OpenMoji asks for attribution such as "All emojis designed by OpenMoji… License: CC BY-SA 4.0", for example in the About section or footer of mobile apps — [OpenMoji README](https://raw.githubusercontent.com/hfg-gmuend/openmoji/master/README.md)
- Twemoji's README: "The graphics are licensed under the CC-BY 4.0", and it links CC attribution best practice — [jdecked/twemoji README](https://raw.githubusercontent.com/jdecked/twemoji/main/README.md)

**Crop / agri / weather coverage.** I searched icon file names in the npm packages (Tabler outline, lucide-static, @material-symbols/svg-400 outlined, @phosphor-icons/core regular, and the @iconify-json Noto/OpenMoji/Twemoji/Fluent/MDI/Healthicons/game-icons `icons.json`). Sources: the npm tarballs linked in the table above.

| Concept | Emoji sets (Noto / OpenMoji / Twemoji / Fluent) | Tabler | Lucide | Material Symbols | Phosphor | MDI | game-icons (CC BY 3.0) | Healthicons |
|---|---|---|---|---|---|---|---|---|
| Rice | `sheaf-of-rice` 🌾 (all four), `cooked-rice` | – | – | `rice_bowl` (food) | – | `rice` | `bowl-of-rice` | – |
| Wheat | 🌾 (ambiguous) | `wheat`, `grain` | `wheat` | `wheat`, `grain` | `grains` | `wheat`, `grain` | `wheat`, `grain-bundle` | – |
| Maize | `ear-of-corn` 🌽 (all four) | – | – | – | – | `corn` | `corn`, `triple-corn` | – |
| Cotton | none | none | none | none | none | none (only `medical-cotton-swab`) | **`cotton-flower`** | – |
| Sugarcane | none | none | none | none | none | none | **`sugar-cane`** | – |
| Pulses | `beans` 🫘, `peanuts` 🥜 (all four) | – | `bean` | `avocado_bean` | – | `peanut`, `seed` | `peanut` | – |
| Seedling/plant | `seedling`, `potted-plant` | `seedling`, `plant`, `plant-2` | `sprout`, `plant-pot` | `potted_plant` | `plant`, `potted-plant` | `seedling`, `sprout`, `plant` | `seedling`, `sprout`, `plant-seed` | – |
| Tractor/farm | `tractor`, `farmer` | `tractor` | `tractor` | `agriculture` | `tractor`, `farm`, `barn` | `tractor`, `farm`, `barn`, `agriculture` | `farm-tractor`, `farmer`, `barn` | `agriculture`, `agriculture-worker`, `plantation-worker` |
| Pest/spray | `bug` | `bug`, `spray` | `bug`, `spray-can` | `pest_control`, `bug_report` | `bug`, `spray-bottle` | `insect`, `ladybug`, `spray` | `ladybug`, `spray` | `spraying`, `insecticide-resistance` |
| Fertiliser/soil | – | `shovel`, `shovel-pitchforks` | `shovel`, `mound-shovel` | `compost`, `fertile` | `shovel` | `compost`, `shovel` | `fertilizer-bag`, `plant-roots` | – |
| Irrigation | – | `droplet*` | – | `sprinkler`, `humidity_*` | – | `irrigation`, `sprinkler*` | `plant-watering` | – |
| Weather | (emoji: cloud-with-rain etc.) | `cloud-rain`, `cloud-storm`, `cloud-fog`, `cloud-snow` | (not searched) | `rainy`, `rainy_heavy`, `rainy_light`, `partly_cloudy_day`, `foggy`, `flood`, `heat`, `humidity_high/low` | `hurricane` | `weather-*` | – | – |

- Measured single-icon sizes: Tabler `wheat.svg` 1,017 B, Lucide `wheat.svg` 973 B, Material `agriculture.svg` 1,214 B, Phosphor `plant.svg` 943 B. Colour emoji SVG bodies from OpenMoji: sheaf-of-rice 4,629 B, ear-of-corn 1,904 B, beans 2,942 B, tractor 2,180 B, cloud-with-rain 3,201 B. game-icons: cotton-flower 1,569 B, sugar-cane 3,075 B, wheat 2,890 B, corn 5,448 B, fertilizer-bag 1,579 B — measured from the npm packages above.

### Inferences
- **Best fit for low-literacy recognition:** use colourful, semi-realistic emoji-style art for crops (Medhi et al. recommend "semiabstracted graphics", see section 4) and monoline icons only for UI chrome (back, play audio, home). Noto Emoji (Apache-2.0 SVGs) is the most permissive colour set and has no share-alike. Fluent Emoji flat (MIT per the iconify package) is a second permissive colour option. Twemoji graphics (CC BY 4.0) only need attribution.
- **OpenMoji CC BY-SA 4.0 implications:** share-alike attaches to *adapted material*. Shipping unmodified OpenMoji SVGs alongside your code is generally treated as using the work (attribution required), but any icon you **modify** (recolour, combine into a "cotton boll" composite) must itself be released CC BY-SA 4.0. Your app code is not affected. This is my legal reading of how CC SA licences generally work, not legal advice; the CC FAQ was not reachable to quote.
- game-icons (CC BY 3.0) is the only found source for cotton and sugarcane. Its style is black silhouette ("game" aesthetic) and each icon needs per-author credit (Lorc, Delapouite and others). It would be best used as a reference for commissioning a small custom set (cotton, sugarcane, mustard, groundnut, millet, jute, chilli), released CC0 or CC BY by the project.
- **Adopt without build:** copy only the needed SVG files into `/icons/` (no icon fonts, which force a large font download), inline them as `<svg><use href="/icons/sprite.svg#wheat"/></svg>` from one hand-made sprite, and precache the sprite. About 40 icons at ~1–3 KB each is roughly 60–100 KB raw and much less gzipped (SVG compresses well). The iconify `icons.json` files are convenient for extracting bodies with a one-off script.
- Avoid using 🌾 for both rice and wheat. Farmers distinguish these crops, so one of them needs a distinct pictogram (Tabler/Lucide/MDI `wheat` vs emoji 🌾 sheaf of rice), ideally paired with a photo.

### Gaps
- I found no maintained agriculture-specific icon set with an open licence that covers Indian crops (cotton, sugarcane, mustard, millets, jute). FAO, ICAR and CGIAR pictogram sets were not found or checked.
- Lucide weather names were not exhaustively listed (the search matched agri terms only).
- Recognition testing of these specific icons with Indian farmers was not found in the literature.

## 3. Fonts: Noto Sans for Indic scripts, subsetting, Android system fallback, sizes

### Takeaway
Fontsource packages (OFL-1.1, updated 2026-12-06) already ship **per-script woff2 subsets**: about 11 KB (Gurmukhi) to about 50 KB (Devanagari) per weight. Load only the active locale's script, one weight, with `font-display: swap`, and put system fonts first in the stack.

### Cited Findings
- Fontsource Noto Sans packages are **OFL-1.1**, repo https://github.com/fontsource/font-files, versions 5.3.x published 2026-12-06 — [npm @fontsource/noto-sans-oriya](https://registry.npmjs.org/@fontsource/noto-sans-oriya)
- Measured woff2 sizes (400 normal, script-specific subset file in each package's `files/`). Sources: npm tarballs for [@fontsource/noto-sans-oriya](https://registry.npmjs.org/@fontsource/noto-sans-oriya), [bengali](https://registry.npmjs.org/@fontsource/noto-sans-bengali), [gurmukhi](https://registry.npmjs.org/@fontsource/noto-sans-gurmukhi), [devanagari](https://registry.npmjs.org/@fontsource/noto-sans-devanagari), [telugu](https://registry.npmjs.org/@fontsource/noto-sans-telugu), [kannada](https://registry.npmjs.org/@fontsource/noto-sans-kannada), [malayalam](https://registry.npmjs.org/@fontsource/noto-sans-malayalam)

| Script (languages) | File | Bytes |
|---|---|---|
| Devanagari (Hindi, Marathi) | noto-sans-devanagari-devanagari-400-normal.woff2 | 49,840 |
| Bengali (Bengali, **Assamese**) | noto-sans-bengali-bengali-400-normal.woff2 | 44,352 |
| Oriya (**Odia**) | noto-sans-oriya-oriya-400-normal.woff2 | 39,296 |
| Telugu | noto-sans-telugu-telugu-400-normal.woff2 | 35,760 |
| Kannada | noto-sans-kannada-kannada-400-normal.woff2 | 27,992 |
| Malayalam | noto-sans-malayalam-malayalam-400-normal.woff2 | 24,144 |
| Gurmukhi (**Punjabi**) | noto-sans-gurmukhi-gurmukhi-400-normal.woff2 | 11,400 |
| Latin subset (each package) | *-latin-400-normal.woff2 | ~10,100–10,800 |

- Noto Emoji font is OFL 1.1 — [noto-emoji LICENSE](https://raw.githubusercontent.com/googlefonts/noto-emoji/main/LICENSE)

### Inferences
- **Adopt without build:** vendor one woff2 per script and declare `@font-face { font-family: 'AppIndic'; src: url(/fonts/noto-sans-oriya-oriya-400-normal.woff2) format('woff2'); font-display: swap; unicode-range: U+0B00-0B7F, U+200C-200D, U+25CC; }` (one block per script). With `unicode-range`, the browser downloads a script file only when glyphs from it appear, so locale-lazy font loading is automatic. Use one regular weight plus synthetic bold (or no bold at all) to avoid doubling bytes.
- Put `system-ui, sans-serif` **before** the web font for scripts the phone already renders well. Android has long bundled Noto fonts for major Indic scripts (unverified in this session). On entry-level phones, Odia and Assamese rendering is the most likely to be poor, so consider force-loading only those.
- Precache the active locale's font in the SW at locale-selection time, not at install, to keep first load small.
- Further subsetting with fonttools `pyftsubset` to just the app's strings could shrink these files, but Indic shaping needs GSUB/GPOS tables kept and conjuncts that only appear in dynamic content. Only do this with a test that renders every locale string, and keep the full script subset as fallback.

### Gaps
- Tamil and Gujarati sizes were not measured (version lookup failed); expect a similar 20–50 KB range (unverified).
- I could not verify which Indic fonts ship on specific low-end Android builds (Android Go, OEM skins) from a primary source.
- I found no Google Fonts CSS API sizes (fonts.google.com was blocked).

## 4. Accessibility and low literacy: icon-first UIs, voice-first patterns, touch targets, WCAG 2.2, uncertainty

### Takeaway
The ICTD/HCI evidence supports what the app already does (text-free, semi-abstract graphics, voice feedback, consistent help), but warns that graphics alone do not rescue the least-educated users. Speech and live help remain important, and simple numeric/menu navigation can beat speech input. Use 44×44 CSS px (WCAG 2.5.5 AAA) or larger targets, not the 24 px AA minimum. Show uncertainty as frequency-style icon arrays ("7 of 10 years…") rather than percentages.

### Cited Findings
- Medhi, Sagar & Toyama (2007), "Text-Free User Interfaces for Illiterate and Semiliterate Users", ITID 4(1). Based on ethnographic design in three Bangalore slums. Results "emphasize the need for semiabstracted graphics and voice feedback" and find a "consistent help feature" important. Text-free designs were "strongly preferred" over text-based ones — [doi:10.1162/itid.2007.4.1.37](https://doi.org/10.1162/itid.2007.4.1.37) (abstract via [OpenAlex](https://api.openalex.org/works?filter=doi:10.1162/itid.2007.4.1.37))
- Medhi et al. (2011), "Designing mobile interfaces for novice and low-literacy users", ACM TOCHI (349 citations per OpenAlex). Studied 90 low-literacy subjects in India, Kenya, the Philippines and South Africa, plus 70+ subjects in India. "Textual interfaces are unusable by first-time low-literacy users". For mobile banking, "task completion is highest with a graphical interface, but those who understand the spoken dialog system can use it more quickly". A live operator was "up to ten times more accurate" than text interfaces for health data — [doi:10.1145/1959022.1959024](https://doi.org/10.1145/1959022.1959024)
- Cuendet, Medhi, Bali et al. (2013), "VideoKheti", CHI. A speech + graphics + touch system for low-literate farmers in rural India, field study with 20 farmers. "Farmers could use VideoKheti, but their success still greatly depended on their education level… the multimodal interface did not overcome many obstacles for low-literate users" — [doi:10.1145/2470654.2481392](https://doi.org/10.1145/2470654.2481392)
- Patel et al. (2010), "Avaaj Otalo", CHI. A voice forum for 51 small farmers in Gujarat over a 7-month pilot. The Q&A forum was the most popular feature. "Simple menu-based navigation was readily learned, with users preferring numeric input over speech" — [doi:10.1145/1753326.1753434](https://doi.org/10.1145/1753326.1753434)
- Islam et al. (2023), systematic review of 45 articles (from 527) on UIs for illiterate and semi-literate users. It derived 16 design considerations grouped into five perspectives: uses of text, interaction pattern, pictography, audio-video, and information architecture — [doi:10.1177/21582440231172741](https://doi.org/10.1177/21582440231172741)
- Other relevant works found (not read in full): Ilyas et al. 2021 "Localized Text-Free User Interfaces", IEEE Access [doi:10.1109/access.2021.3139525](https://doi.org/10.1109/access.2021.3139525); Doke & Joshi 2015 "Mobile Phone Usage by Low Literate Users", IndiaHCI [doi:10.1145/2835966.2835968](https://doi.org/10.1145/2835966.2835968); Coggins et al. 2021 on smallholders' use of digital extension tools, Global Food Security (188 citations) [doi:10.1016/j.gfs.2021.100577](https://doi.org/10.1016/j.gfs.2021.100577)
- WCAG 2.2 SC 2.5.8 Target Size (Minimum, AA) requires **24×24 CSS px** (or spacing equivalent). The Working Group chose this smaller size because it covers all pointers, and points to 2.5.5 Target Size (Enhanced) at **44×44 CSS px** for important controls — [W3C Understanding 2.5.8 (source)](https://raw.githubusercontent.com/w3c/wcag/main/understanding/22/target-size-minimum.html)
- Uncertainty communication: Gigerenzer et al. (2005), "'A 30% Chance of Rain Tomorrow': How Does the Public Understand Probabilistic Weather Forecasts?", Risk Analysis — [doi:10.1111/j.1539-6924.2005.00608.x](https://doi.org/10.1111/j.1539-6924.2005.00608.x). Galesic, García-Retamero & Gigerenzer (2009), "Using icon arrays to communicate medical risks: Overcoming low numeracy", Health Psychology — [doi:10.1037/a0014474](https://doi.org/10.1037/a0014474). Joslyn & Savelli (2010), "Communicating forecast uncertainty: public perception of weather forecast uncertainty" — [doi:10.1002/met.190](https://doi.org/10.1002/met.190). (Titles and metadata from OpenAlex; full texts not read.)

### Inferences
- **Patterns to adopt:**
  1. Every screen auto-plays (or plays on one tap of a large speaker icon) a short spoken prompt in the chosen language. A persistent "help/repeat" icon sits in the same position on every screen (Medhi 2007's consistent help).
  2. Answer choices are large picture cards (≥ 48 px tall, preferably full-width tiles) with the label read aloud on tap and a second tap to confirm. This avoids accidental selection without needing to read.
  3. Results screen: one hero recommendation (crop picture + one short sentence read aloud), at most 2–3 alternatives, and no tables.
  4. Show confidence as an icon array or filled-dots scale (e.g. 3 of 5 filled seedlings, or "in 7 of 10 seasons like this one") rather than a percentage. Say it aloud the same way. Add a "why?" icon that plays the top 2 reasons.
  5. Offer a "call/ask an expert" path. Medhi 2011 found a live operator far more accurate than text, and Avaaj Otalo users valued sanctioned experts.
- Do not make speech **input** the primary path. Avaaj Otalo farmers preferred numeric/menu input over speech, and VideoKheti found speech did not overcome obstacles. Keep tap-first, with voice output.
- Validate with field tests across education levels (VideoKheti's main finding). A design that works for semi-literate users may still fail for non-literate ones.

### Gaps
- I did not find agriculture-specific studies on how Indian farmers interpret probabilistic crop or yield recommendations. The Gigerenzer and Galesic works are weather and medical evidence transferred by analogy.
- No Indian-language evaluation of icon recognition for crop or pest pictograms was found.

## 5. Voice: speechSynthesis on Android Chrome, fallbacks, recognition limits

### Takeaway
`speechSynthesis` works in Chrome Android but **not in Android WebView**. Chrome Android's `getVoices()` returns a list of languages/regions that does not reflect which voices are actually installed. Google TTS support for **Odia, Assamese and Punjabi** is contested across sources. So ship **pre-recorded (or pre-generated) audio clips** for the fixed prompt vocabulary of each locale, and use speechSynthesis only as a fallback for dynamic text.

### Cited Findings
- `SpeechSynthesis` support: Chrome 33+, Chrome Android (mirror), Firefox 49 / Firefox Android 62, Safari 7 / iOS, Samsung Internet 3.0. **Android WebView: not supported** — [MDN BCD SpeechSynthesis.json](https://raw.githubusercontent.com/mdn/browser-compat-data/main/api/SpeechSynthesis.json)
- Readium's cross-browser testing: "Chrome on Android doesn't return the list of voices available to the users, instead it returns an unfiltered list of languages/regions", localised to the system locale, so "even languages and regions which require a voice pack to be installed will show up". Voices beyond the system language must be downloaded "fairly deep in system settings". Android voices "suffer from issues with latency and/or availability… it might take up to a minute for the first utterance". Android/Chrome use `en_us`-style underscore tags. Firefox Android returns three-letter codes like `eng-US-f000`. Edge on Android "returns an empty list of voices". Chrome desktop Google voices need online access and have a 14-second utterance bug — [readium/speech WebSpeech.md](https://raw.githubusercontent.com/readium/speech/HEAD/docs/WebSpeech.md)
- Conflicting evidence on Indic coverage of Google's Android TTS engine. The Wikipedia article on "Speech Recognition & Synthesis" lists Assamese, Odia and Punjabi (India) — [Wikipedia](https://en.wikipedia.org/wiki/Speech_Recognition_%26_Synthesis). The Hear2Read Indic TTS Play listing says Google Android TTS "does not support Assamese, Odia and Sanskrit" (date unclear) — [Google Play: Hear2Read](https://play.google.com/store/apps/details?id=org.hear2read.indic&hl=en). Organic Maps' FAQ routes Assamese/Odia/Punjabi to eSpeak — [Organic Maps FAQ](https://organicmaps.app/faq/voice/text-to-speech-tts-and-voice-directions-on-android/). (These came from search-result summaries; the pages were not fetched directly.)
- **Open TTS to pre-generate audio:** AI4Bharat Indic-TTS (https://github.com/AI4Bharat/Indic-TTS) open-sources FastPitch + HiFi-GAN models for 13 languages: "Assamese, Bengali, Bodo, Gujarati, Hindi, Kannada, Malayalam, Manipuri, Marathi, Odia, Rajasthani, Tamil and Telugu". Code licence is MIT (Copyright 2023 AI4Bhārat). Checkpoints are on the GitHub release `v1-checkpoints-release` — [Indic-TTS README](https://raw.githubusercontent.com/AI4Bharat/Indic-TTS/master/README.md), [LICENSE](https://raw.githubusercontent.com/AI4Bharat/Indic-TTS/master/LICENSE.txt). **Punjabi is not in that list.**
- AI4Bharat Indic Parler-TTS on Hugging Face is another candidate — [HF model card](https://huggingface.co/ai4bharat/indic-parler-tts) (not read; licence unverified).
- Piper voices (https://github.com/rhasspy/piper; successor repo OHF-Voice/piper1-gpl) include hi_IN, ml_IN, ne_NP and, in the newer list, te_IN, ta_IN and bn_BD. **No Odia, Assamese or Punjabi** — [piper VOICES.md](https://raw.githubusercontent.com/rhasspy/piper/master/VOICES.md), [piper1-gpl VOICES.md](https://raw.githubusercontent.com/OHF-Voice/piper1-gpl/main/docs/VOICES.md)
- sherpa-onnx (https://github.com/k2-fsa/sherpa-onnx) supports TTS and "also supports WebAssembly" — [README](https://raw.githubusercontent.com/k2-fsa/sherpa-onnx/master/README.md) (licence and Indic model coverage not verified)
- Google Cloud TTS lists Punjabi (pa-IN) voices; search did not show Assamese or Odia there — [Google Cloud TTS voices](https://docs.cloud.google.com/text-to-speech/docs/list-voices-and-types) (search summary)
- **Speech recognition:** BCD lists unprefixed `SpeechRecognition` in Chrome 139+ (Chrome Android mirrors desktop) and Safari 14.1+ — [MDN BCD SpeechRecognition.json](https://raw.githubusercontent.com/mdn/browser-compat-data/main/api/SpeechRecognition.json). MDN: "Depending on the browser, your audio might be sent to a server-based recognition service, in which case recognition won't work offline". On-device mode uses `processLocally = true` and needs a per-language pack checked or installed via `SpeechRecognition.available()` / `install()`. A missing pack fails with `service-not-allowed` — [MDN: Using the Web Speech API](https://raw.githubusercontent.com/mdn/content/main/files/en-us/web/api/web_speech_api/using_the_web_speech_api/index.md)

### Inferences
- **Recommended voice architecture:**
  1. For each locale, pre-generate short Opus/AAC clips (~8–16 kbps mono, a few KB each) for every fixed prompt and every crop name using Indic-TTS (13 languages) or native-speaker recordings (needed at least for Punjabi, and for the quality check of all). Store them as `/audio/<lang>/<key>.opus` and lazy-cache per locale.
  2. For dynamic advice text, try `speechSynthesis` with a voice whose `lang` normalised (`_`→`-`, lowercase) starts with the locale code. If none, or if `onstart` does not fire within ~3 s, fall back to concatenated clips (crop name + template sentence).
  3. Never block the UI on TTS.
- Android WebView lacks speechSynthesis. If the app is opened inside an in-app browser built on WebView, or wrapped with a WebView (not a Trusted Web Activity), read-aloud silently fails. Pre-recorded audio avoids this.
- Do not rely on Web Speech **recognition** offline or for Odia/Assamese/Punjabi. Keep it optional and behind feature detection. This also matches the HCI evidence in section 4 that farmers preferred tap/numeric input.

### Gaps
- I could not obtain an official, current Google list of Android TTS languages, or test `getVoices()` on a real low-end Android phone. Device testing (with Google TTS default settings and an Odia/Assamese/Punjabi system locale) is required.
- The Indic-TTS **model checkpoint** licence (as opposed to the code's MIT) was not confirmed. Check the release page before redistributing generated audio commercially.
- Browser-recognition language coverage for Indic languages was not found.

## 6. Small UI libraries usable without a build: Preact+htm, Lit, petite-vue, Alpine.js, or stay vanilla

### Takeaway
All four can run from a vendored ES module with no build. Preact + htm is about 5–7 KB gz, Lit about 5.6 KB gz, petite-vue about 7.3 KB gz (but unmaintained since 2022), and Alpine about 20 KB gz. For a one-question-per-screen flow already written in vanilla ES modules, staying vanilla (optionally adding htm-style tagged templates or Preact later) is defensible. If you add one, Preact+htm is the smallest actively maintained option.

### Cited Findings
| Library | Repo | Licence | Latest / published | File (in npm pkg) | raw B | gz B |
|---|---|---|---|---|---|---|
| Preact | https://github.com/preactjs/preact | MIT | 11.3.0, 2026-12-05 (11.0.0 released 2026-09-30; 10.x line last 10.29.8) | dist/preact.mjs | 12,064 | 4,989 |
| Preact hooks | same | MIT | 11.3.0 | hooks/dist/hooks.mjs | 3,540 | 1,557 |
| htm | https://github.com/developit/htm | Apache-2.0 | 3.1.1, 2022-04-26 | dist/htm.module.js | 1,207 | 660 |
| htm + Preact standalone | same | Apache-2.0 (+MIT Preact) | 3.1.1 | preact/standalone.module.js | 13,194 | 5,325 |
| Lit | https://github.com/lit/lit | BSD-3-Clause | 3.3.3, 2026-05-14 | lit-html + lit-element + reactive-element core files combined | – | ~5,560 |
| petite-vue | https://github.com/vuejs/petite-vue | MIT | 0.4.1, 2022-01-18 (registry last modified 2022-05-12) | dist/petite-vue.es.js | 17,033 | 7,335 |
| Alpine.js | https://github.com/alpinejs/alpine | MIT | 3.17.6, 2026-12-01 | dist/module.esm.min.js | 55,953 | 19,937 |

Sources: [npm preact](https://registry.npmjs.org/preact), [npm htm](https://registry.npmjs.org/htm), [npm lit](https://registry.npmjs.org/lit), [npm petite-vue](https://registry.npmjs.org/petite-vue), [npm alpinejs](https://registry.npmjs.org/alpinejs). Sizes measured from the tarballs.
- The Preact README calls it a "Fast 4kB alternative to React" and documents HTM ("standard JavaScript Tagged Templates") as the no-JSX syntax — [Preact README](https://raw.githubusercontent.com/preactjs/preact/main/README.md)
- The petite-vue README says "Only ~6kb" and "around half the size of Alpine". Some features are dropped for size (e.g. Map/Set reactivity) — [petite-vue README](https://raw.githubusercontent.com/vuejs/petite-vue/main/README.md)
- Lit publishes pre-bundled single-file builds in https://github.com/lit/dist ("This repo hosts bundled versions of Lit… https://lit.dev/docs/getting-started/#use-bundles") — [lit/dist README](https://raw.githubusercontent.com/lit/dist/main/README.md)

### Inferences
- **No-build adoption:**
  - Preact: vendor `preact.mjs`, `hooks.mjs` and `htm.module.js`, then add an import map (`{"imports":{"preact":"/vendor/preact.mjs","preact/hooks":"/vendor/hooks.mjs","htm":"/vendor/htm.module.js"}}`), because `hooks.mjs` imports the bare specifier `preact`. Alternatively use the single `htm/preact/standalone.module.js`. That file was published in 2022, so it likely bundles Preact 10, not 11 (inference; verify before use).
  - Lit: its npm modules use bare specifiers (`lit-html`, `@lit/reactive-element`), so either use an import map or a single-file bundle from lit/dist. The exact bundle file name was not verified here.
  - Alpine/petite-vue: a single file, no import map needed.
- **Recommendation:** petite-vue is effectively unmaintained (no release since January 2022), so avoid it. Alpine's 20 KB gz is about 4× Preact and evaluates expressions from HTML attributes, which needs `unsafe-eval` unless you use its CSP build (inference from general Alpine knowledge; unverified here). For a small screen-flow app, vanilla plus a tiny `html` tagged-template helper is the leanest. Moving to Preact+htm (~6.5 KB gz) is worth it only if state handling becomes complex.
- All are MIT, BSD-3 or Apache-2.0, so they are compatible with a permissive app licence and need only notices.

### Gaps
- GitHub activity for these repos could not be verified (API blocked). The npm publish dates above are the maintenance proxy.
- Runtime performance (parse and execute time on a Moto-G-class device) of each library was not measured.

## 7. Performance budgets for low-end Android and lazy-loading locale files

### Takeaway
Lighthouse's default mobile profile (simulated "Slow 4G": 150 ms RTT, 1.6 Mbps, 4× CPU slowdown) is **much faster than patchy 2G/3G**. Run custom, harsher throttling too, and keep the critical path (HTML + CSS + JS for the first question + one locale + one font) to a few tens of KB compressed.

### Cited Findings
- Lighthouse mobile default: "Simulated Slow 4G (150 ms TCP RTT, 1,638.4 Kbps throughput)", **4x** CPU slowdown. DevTools throttling mode: 562.5 ms HTTP RTT, 1,474.56 Kbps down / 675 Kbps up — [Lighthouse docs/throttling.md](https://raw.githubusercontent.com/GoogleChrome/lighthouse/main/docs/throttling.md)
- This preset represents "roughly the bottom 25% of 4G connections and top 25% of 3G connections" (formerly labelled "Fast 3G"). It equals WebPageTest "Mobile 3G - Fast". Lighthouse "emulate[s] the ~85th percentile mobile connection speed" — [same](https://raw.githubusercontent.com/GoogleChrome/lighthouse/main/docs/throttling.md)
- Custom throughput, latency or CPU multiplier needs the Lighthouse CLI. Packet-level throttling example: `throttle --up 768 --down 1638 --rtt 150` — [same](https://raw.githubusercontent.com/GoogleChrome/lighthouse/main/docs/throttling.md)
- Lighthouse npm 13.7.0, Apache-2.0, published 2026-12-02 — [npm lighthouse](https://registry.npmjs.org/lighthouse). web-vitals 6.2.3, Apache-2.0, 2026-10-05; `dist/web-vitals.js` is 8,967 B raw / 3,339 B gz — [npm web-vitals](https://registry.npmjs.org/web-vitals)

### Inferences
- **Suggested budget (my proposal, not from a cited standard):** first-visit critical path ≤ 50 KB compressed in total (HTML ~5 KB, CSS ~5 KB, app JS ~15–20 KB, one locale JSON ~3–5 KB, one Indic font subset 11–50 KB loaded with `swap`), and ≤ 10 requests. Repeat visits should be served entirely from the SW cache. At a 2G-like ~50 kbps, 50 KB takes about 8 s, so the first screen must render with system fonts and inline SVG before the web font arrives.
- Run three profiles in CI: (a) Lighthouse default mobile; (b) a CLI run with `--throttling.rttMs=300 --throttling.throughputKbps=400 --throttling.cpuSlowdownMultiplier=6` as a "3G/low-end" proxy (parameter values are my choice); (c) a Playwright offline run (`context.setOffline(true)`) after first load.
- **Lazy-load locales:** keep `locales/<lang>.json` separate, load with dynamic `fetch` (or `import()` of a JS module) after language choice, and have the SW cache just that locale plus its audio clip pack and font. The language-picker screen itself should use only pictures plus each language's name in its own script. That means 12 short words, which could be pre-rendered as SVG text or images to avoid loading 7 fonts on the first screen.
- Add `web-vitals` (3.3 KB gz) only behind a sampling flag, since every KB counts on 2G.

### Gaps
- I could not reach web.dev or Chrome docs for official RAIL/performance-budget guidance or Moto G Power reference numbers.
- No Indian network-speed distribution data (2G/3G share in rural areas) was gathered in this section.

## 8. Testing: Playwright mobile emulation and axe-core

### Takeaway
Use `@playwright/test` (Apache-2.0, 1.65.2) with Android device descriptors, CPU and network throttling via CDP, and offline mode, plus `@axe-core/playwright` (MPL-2.0) for automated WCAG checks. The MPL-2.0 file-level copyleft has no effect on your code when axe is used unmodified as a dev/test dependency.

### Cited Findings
- `@playwright/test` 1.65.2, **Apache-2.0**, published 2026-12-01, repo https://github.com/microsoft/playwright — [npm](https://registry.npmjs.org/@playwright/test)
- `axe-core` 4.14.1, **MPL-2.0**, published 2026-11-16, repo https://github.com/dequelabs/axe-core. `axe.min.js` is 653,780 B raw / 182,207 B gz (test-only, never ship to users) — [npm](https://registry.npmjs.org/axe-core)
- `@axe-core/playwright` 4.14.1, **MPL-2.0**, published 2026-11-24, repo https://github.com/dequelabs/axe-core-npm — [npm](https://registry.npmjs.org/@axe-core/playwright)
- WCAG 2.2 target-size thresholds to assert: 24×24 CSS px (AA) and 44×44 CSS px (AAA enhanced) — [W3C Understanding 2.5.8](https://raw.githubusercontent.com/w3c/wcag/main/understanding/22/target-size-minimum.html)

### Inferences
- **Test plan:**
  - For each of the 12 locales, run axe with tags `wcag2a, wcag2aa, wcag21aa, wcag22aa`.
  - Add a custom assertion that every interactive element's bounding box is ≥ 48×48 px, stricter than WCAG to suit farmers' hands and outdoor use.
  - Assert that every screen has an audio-prompt control and that `lang` attributes match the locale. Lang attributes matter for screen readers and for selecting the correct TTS voice.
  - Run a visual screenshot per locale to catch tofu (missing glyph boxes) for Odia, Assamese and Punjabi.
  - Run an offline test: load once, go offline, reload, and assert the shell and the last advice render.
  - Throttle CPU with `cdpSession.send('Emulation.setCPUThrottlingRate', {rate: 4})` in Chromium. Playwright's `emulate` cannot simulate real low-end GPU or memory pressure, so add at least one real cheap Android device (e.g. via a device lab or a local phone with `chrome://inspect`).
- MPL-2.0 applies per file. You only need to share modifications to axe's own files, and axe is not shipped in the production bundle (my reading of MPL-2.0; not legal advice).

### Gaps
- I could not confirm which Android device descriptors (e.g. "Moto G4", "Galaxy S5", "Pixel 5") exist in Playwright 1.65.2's `deviceDescriptorsSource.json`; my extraction script failed to locate the file in the tarball.
- axe-core does not test reading-level, icon comprehension or audio quality. Those need field usability tests (section 4).

# Claude skills for the farmer app, and free HTTPS hosting

Researched 7 December 2026. Prices and limits change often; each finding carries the date checked and how it was checked.

**How things were checked.** The GitHub REST API (`gh api repos/...`) returned HTTP 403 ("GitHub access to this repository is not enabled for this session") for every repository. Repositories were checked instead by shallow `git clone` of public repos into the scratchpad. The licence comes from the LICENSE file and package metadata, and "last commit" is the newest commit on the default branch. **Star counts and the GitHub `archived` flag could not be read**, so none are given. WebFetch and curl were blocked for docs.github.com, developers.cloudflare.com, vercel.com, netlify.com, render.com, fly.io, huggingface.co, pyodide.org, pythonanywhere.com and cdn.jsdelivr.net. Where a provider's docs live in a public GitHub repo (github/docs, cloudflare/cloudflare-docs, huggingface/hub-docs), the docs source was cloned on 2026-12-07. cloud.google.com was fetched directly. Everything else comes from web-search snippets, and the citation says so.

## Part A: Claude and agent skill repos for building and testing the app

### Takeaway
- The most useful items are all official or vendor-maintained and Apache-2.0 or MIT:
  - Anthropic's `frontend-design` and `webapp-testing` skills (anthropics/skills, Apache-2.0).
  - The `frontend-design` and `playwright` plugins in anthropics/claude-plugins-official.
  - Addy Osmani's Lighthouse-style `web-quality-skills` (MIT).
  - The i18next localisation skill (MIT).
  - Microsoft's Playwright MCP and Google's Chrome DevTools MCP (both Apache-2.0).
- For agriculture there are no official skills, only small community MCP servers (MIT). They are useful as reference code or as data tools while developing, not as parts of a farmer-facing app.

### Cited Findings

**Official Anthropic repositories (checked 2026-12-07 by git clone)**
- **anthropics/skills** (https://github.com/anthropics/skills)
  - Last commit 2026-12-04 ("Update claude-api skill…"). There is no root LICENSE file; each skill folder has its own `LICENSE.txt`.
  - Skill folders under `skills/`: academy-guide, algorithmic-art, brand-guidelines, canvas-design, claude-api, discernment-nudge, doc-coauthoring, docx, frontend-design, internal-comms, mcp-builder, pdf, pptx, skill-creator, slack-gif-creator, theme-factory, web-artifacts-builder, webapp-testing, xlsx. It also has `spec/` (the Agent Skills spec) and `template/`. — [anthropics/skills](https://github.com/anthropics/skills)
  - Every skill's LICENSE.txt begins "Apache License Version 2.0", including docx/pdf/pptx/xlsx. `doc-coauthoring` has no licence file. — [anthropics/skills/skills](https://github.com/anthropics/skills/tree/main/skills)
  - The README now says the document skills "are also open source (Apache 2.0)". It also calls the skills "provided for demonstration and educational purposes only". — [README](https://github.com/anthropics/skills/blob/main/README.md)
  - Install with `/plugin marketplace add anthropics/skills`, then `/plugin install example-skills@anthropic-agent-skills` (or `document-skills@…`). — [README](https://github.com/anthropics/skills/blob/main/README.md)
- **Skills relevant to the app** (from the SKILL.md frontmatter):
  - `frontend-design`: "Guidance for distinctive, intentional visual design when building new UI or reshaping an existing one… aesthetic direction, typography…" — [SKILL.md](https://github.com/anthropics/skills/tree/main/skills/frontend-design)
  - `webapp-testing`: "Toolkit for interacting with and testing local web applications using Playwright… verifying frontend functionality, debugging UI behavior, capturing browser screenshots, and viewing browser logs". It ships `scripts/` and `examples/`. — [SKILL.md](https://github.com/anthropics/skills/tree/main/skills/webapp-testing)
  - `web-artifacts-builder`: builds claude.ai HTML artifacts with React, Tailwind and shadcn/ui. — [SKILL.md](https://github.com/anthropics/skills/tree/main/skills/web-artifacts-builder)
  - `theme-factory`: 10 preset colour and font themes. — [SKILL.md](https://github.com/anthropics/skills/tree/main/skills/theme-factory)
  - `mcp-builder`: guide for building MCP servers in Python (FastMCP) or TypeScript. — [SKILL.md](https://github.com/anthropics/skills/tree/main/skills/mcp-builder)
  - The skill the brief called "artifacts-builder" is named `web-artifacts-builder` in the official repo. A copy named `artifacts-builder` exists in ComposioHQ/awesome-claude-skills. — [ComposioHQ list](https://github.com/ComposioHQ/awesome-claude-skills)
- **anthropics/claude-plugins-official** (https://github.com/anthropics/claude-plugins-official)
  - Apache-2.0 root LICENSE, last commit 2026-12-06.
  - `plugins/` includes frontend-design, code-review, feature-dev, security-guidance, pr-review-toolkit, typescript-lsp, pyright-lsp, skill-creator, mcp-server-dev, playground and others.
  - `external_plugins/` includes `playwright` ("Browser automation and end-to-end testing MCP server by Microsoft"), context7, github, firebase and others. — [claude-plugins-official](https://github.com/anthropics/claude-plugins-official)
  - The frontend-design plugin README: "Generates distinctive, production-grade frontend interfaces that avoid generic AI aesthetics." — [plugin README](https://github.com/anthropics/claude-plugins-official/tree/main/plugins/frontend-design)
- **anthropics/claude-code** (https://github.com/anthropics/claude-code)
  - Last commit 2026-12-06. Its LICENSE.md reads "© Anthropic PBC. All rights reserved. Use is subject to Anthropic's Commercial Terms of Service". It is not open source.
  - Its `plugins/README.md` says: "Anthropic's plugins are developed in claude-plugins-official. The `claude-code-plugins` marketplace in this repository still lists them". — [claude-code/plugins](https://github.com/anthropics/claude-code/tree/main/plugins)

**Web quality, accessibility and localisation skills, and browser MCPs (checked 2026-12-07 by git clone)**
- **addyosmani/web-quality-skills** (https://github.com/addyosmani/web-quality-skills)
  - MIT, last commit 2026-08-24.
  - Skills: accessibility, best-practices, core-web-vitals, performance, seo, web-quality-audit. — [repo](https://github.com/addyosmani/web-quality-skills)
  - VoltAgent's list describes them as "Lighthouse-style web quality skills from Addy Osmani (Google Chrome team) covering performance, Core Web Vitals, accessibility, SEO". — [VoltAgent/awesome-agent-skills](https://github.com/VoltAgent/awesome-agent-skills)
- **i18next/i18next-cli** (https://github.com/i18next/i18next-cli)
  - MIT, last commit 2026-12-07.
  - Contains `skills/i18next-localization`, described in awesome-claude-code as an agent skill "that takes an app from hardcoded strings to a localiz[ed]…" app. — [hesreallyhim/awesome-claude-code](https://github.com/hesreallyhim/awesome-claude-code)
- **microsoft/playwright-mcp**: Apache-2.0, last commit 2026-12-01. — [repo](https://github.com/microsoft/playwright-mcp)
- **ChromeDevTools/chrome-devtools-mcp**: Apache-2.0, last commit 2026-12-07. Its README describes recording performance traces. — [repo](https://github.com/ChromeDevTools/chrome-devtools-mcp)
- Other listed (not cloned) items:
  - `alonw0/web-asset-generator`: favicons and PWA app icons. — [awesome-claude-code](https://github.com/hesreallyhim/awesome-claude-code)
  - `degordonstech/pwa2play`: packages a PWA into a Play Store bundle with Bubblewrap. — [awesome-claude-code](https://github.com/hesreallyhim/awesome-claude-code)
  - `squirrelscan/skills`: SEO, performance, security and accessibility audit. — [VoltAgent list](https://github.com/VoltAgent/awesome-agent-skills)
  - `dembrandt/dembrandt-skills`: UX and accessibility. — [VoltAgent list](https://github.com/VoltAgent/awesome-agent-skills)

**Community "awesome" lists (checked 2026-12-07 by git clone)**
- **hesreallyhim/awesome-claude-code**: last commit 2026-12-07. Licence: **CC BY-NC-ND 4.0** (no derivatives, non-commercial). — [repo](https://github.com/hesreallyhim/awesome-claude-code)
- **VoltAgent/awesome-agent-skills**: MIT, last commit 2026-11-29. — [repo](https://github.com/VoltAgent/awesome-agent-skills)
- **ComposioHQ/awesome-claude-skills**: last commit 2026-07-24. No root LICENSE file was found. Contains about 184 linked entries plus skill copies (artifacts-builder, canvas-design, mcp-builder, theme-factory…). — [repo](https://github.com/ComposioHQ/awesome-claude-skills)
- **travisvn/awesome-claude-skills**: last commit 2026-04-28. Only 3 files and no LICENSE file. — [repo](https://github.com/travisvn/awesome-claude-skills)
- A search of all four list READMEs for agriculture, farm, crop, weather and meteo found **no agriculture skill**. The only weather hit was `microsoft/azure-maps-search-dotnet` ("Geocoding, routing, and weather services"). — [VoltAgent list](https://github.com/VoltAgent/awesome-agent-skills)

**Agriculture and weather MCP servers (checked 2026-12-07 by git clone)**
- **cmer81/open-meteo-mcp**: MIT, last commit 2026-12-06.
  - Covers forecasts, history back to 1940, air quality, marine, floods and climate projections.
  - Installs with `claude mcp add open-meteo -- npx -y -p open-meteo-mcp-server open-meteo-mcp-server`. — [repo](https://github.com/cmer81/open-meteo-mcp); install details from search snippet of [npm](https://npmjs.com/package/open-meteo-mcp-server)
- **isdaniel/mcp_weather_server** (Python): Apache-2.0, last commit 2026-09-09. — [repo](https://github.com/isdaniel/mcp_weather_server)
- **gbrigandi/mcp-server-openmeteo** (Rust): MIT in Cargo.toml, last commit 2025-06-27. It looks unmaintained. — [repo](https://github.com/gbrigandi/mcp-server-openmeteo)
- **AiAgentKarl/agriculture-mcp-server**: MIT, last commit 2026-04-03. Its 8 tools:
  - `soil_conditions`: soil temperature 0–54 cm, moisture, ET forecast.
  - `crop_weather_forecast`: temperature, rain, wind, radiation and water balance.
  - `climate_history` and `climate_averages`: NASA POWER data since 1981.
  - World Bank country agriculture profiles and comparisons.
  - Open Food Facts lookups.
  - Installs with `pip install agriculture-mcp-server`. — [repo](https://github.com/AiAgentKarl/agriculture-mcp-server)
- **gabrielmahia/kilimo-mcp**: MIT, last commit 2026-11-10. Kenya-specific crop calendar, fertilizer guide, pest alerts and KALRO varieties. — [repo](https://github.com/gabrielmahia/kilimo-mcp)
- **Plantos-Sensor/mcp-server**: MIT, last commit 2025-10-24. Wraps the commercial Plantos API (US SSURGO soil, NOAA weather, commodity prices). — [repo](https://github.com/Plantos-Sensor/mcp-server)
- **DasClown/CropProphEU**: MIT, last commit 2026-09-01. EU crop intelligence. — [repo](https://github.com/DasClown/CropProphEU)
- Other agriculture MCPs appear only in listings and were not checked: a Rust `mcp-agriculture` crate ("35 tools") and the commercial Leaf Agriculture MCP. A search summary warned that one mcp.so listing (LeafEngines) contains a hard-coded GitHub token in its config snippet. — [docs.rs mcp-agriculture](https://docs.rs/mcp-agriculture); [dev.to overview](https://dev.to/grove_chatforest/agriculture-farming-mcp-servers-leaf-john-deere-farmerchat-weather-satellite-imagery-hkb); [mcp.so LeafEngines](https://mcp.so/servers/leafengines-claude-mcp?tab=config)

### Inferences
- **Recommended for building and testing the app:**
  - `frontend-design` for UI.
  - `webapp-testing` or the Playwright MCP for scripted browser checks of the PWA, including offline mode, locale switching and screenshots at phone width.
  - Addy Osmani's `accessibility`, `performance` and `core-web-vitals` skills for audits on low-end phones.
  - The `i18next-localization` skill only as a reference: the app already has its own 12-locale JSON system, and adopting i18next would add a dependency.
  - Chrome DevTools MCP for CPU and network throttling traces that mimic budget Android phones.
- Several of these are already installed in this Claude Code environment: `frontend-design:frontend-design`, `design:accessibility-review`, `engineering:testing-strategy`, `engineering:code-review`. Nothing new has to be installed to use them.
- Agriculture MCP servers are for development only. They let Claude query Open-Meteo, NASA POWER or soil data while authoring or validating the knowledge base. They should not be a runtime dependency of a farmer app, because they are stdio tools for LLM clients. AiAgentKarl's soil and ET tools and cmer81's Open-Meteo server overlap with data the app may call directly from Open-Meteo.
- Licence cautions:
  - awesome-claude-code is CC BY-NC-ND, so do not copy its text into project docs.
  - ComposioHQ and travisvn have no visible licence, so copying their content is not clearly permitted. Linking to them is fine.
  - The anthropics/skills disclaimer ("demonstration and educational purposes only") means the skills are guidance, not a guaranteed toolchain.

### Gaps
- Star counts and the GitHub `archived` flag are missing for every repo, because the GitHub API was blocked (HTTP 403 from the session's GitHub gate). "Maintenance" is judged only by the last commit date.
- No India-specific agriculture skill or MCP server was found, for example one for ICAR, IMD or Agmarknet. Absence from the four lists and one web search is not proof that none exists.
- The skills' behaviour was not run or tested here. Their descriptions come from the SKILL.md frontmatter and READMEs.

## Part B: Free HTTPS hosting so a farmer can open a link on a phone

### Takeaway
- **Static PWA:** GitHub Pages works free from a **public** repo. A private repo needs Pro, Team or Enterprise.
  - Pages gives HTTPS and soft limits of 1 GB and 100 GB/month.
  - It forbids use as hosting for commercial transactions or SaaS.
  - Cloudflare Pages is the strongest free alternative: unlimited free static requests and bandwidth, 500 builds/month, 20,000 files, 25 MiB per file.
  - Vercel Hobby is non-commercial only.
  - Netlify Free now runs on 300 credits/month, and **projects pause** when the credits run out.
- **Python API:** In December 2026 no option is both free and always-on.
  - Render Free sleeps after 15 minutes and takes up to about 1 minute to wake.
  - Google Cloud Run's free tier (2 million requests/month) scales to zero, so it also has cold starts.
  - Railway gives only $1/month after a $5 trial.
  - Fly.io announced a $5/month Free plan on 2026-11-23, which needs a card.
  - Hugging Face now **requires a paid plan to create Docker Spaces**.
  - Deta Cloud is gone.
- **Recommendation:** The advisor engine is pure Python (numpy, dataclasses, about 700 lines across 3 modules). Porting it to JavaScript and dropping the API for the farmer link is lighter and more robust than Pyodide, which needs at least about 7 MB compressed for the core runtime plus numpy.

### Cited Findings

**GitHub Pages (docs source cloned from github/docs, last commit 2026-12-07)**
- **Availability:** "GitHub Pages is available in public repositories with GitHub Free and GitHub Free for organizations, and in public and private repositories with GitHub Pro, GitHub Team, GitHub Enterprise Cloud, and GitHub Enterprise Server." — [github/docs gated-features/pages](https://github.com/github/docs/blob/main/data/reusables/gated-features/pages.md) (rendered at docs.github.com)
- **Usage limits:**
  - Published sites may be no larger than 1 GB, with a recommended source repo size of 1 GB.
  - Deployments time out after 10 minutes.
  - Soft bandwidth limit of 100 GB per month.
  - Soft limit of 10 builds per hour, which does not apply to custom Actions workflows.
  - Rate limits may return HTTP 429. — [GitHub Pages limits](https://docs.github.com/en/pages/getting-started-with-github-pages/github-pages-limits) (read from the docs repo source)
- **Commercial use:** Pages "is not intended for or allowed to be used as a free web-hosting service to run your online business, e-commerce site, or any other website that is primarily directed at either facilitating commercial transactions or providing commercial software as a service (SaaS)". Also, Pages "shouldn't be used for sensitive transactions like sending passwords or credit card numbers". — [GitHub Pages limits](https://docs.github.com/en/pages/getting-started-with-github-pages/github-pages-limits)
- **HTTPS:** "All GitHub Pages sites, including sites that are correctly configured with a custom domain, support HTTPS and HTTPS enforcement." — [Securing your GitHub Pages site with HTTPS](https://docs.github.com/en/pages/getting-started-with-github-pages/securing-your-github-pages-site-with-https)

**Cloudflare Pages and Workers (docs source cloned from cloudflare/cloudflare-docs, last commit 2026-12-07)**
- **Free plan limits:** 1 concurrent build and 500 builds per month (builds time out at 20 minutes), 100 custom domains per project, 20,000 files per site, 25 MiB maximum per file, 100 projects per account, and deployments kept for 30 days or the most recent 100. — [Pages limits](https://developers.cloudflare.com/pages/platform/limits/)
- **Static requests:** "On both free and paid plans, requests to static assets are free and unlimited. A request is considered static when it does not invoke Functions." — [Pages Functions pricing](https://developers.cloudflare.com/pages/functions/pricing/)
- **Workers Free plan:** 100,000 requests per day (Error 1027 beyond that) and 10 ms CPU time per request. — [Workers limits](https://developers.cloudflare.com/workers/platform/limits/)
- **TLS:** Pages manages TLS and certificates for custom hostnames. — [Custom domains](https://developers.cloudflare.com/pages/configuration/custom-domains/)

**Vercel and Netlify (web-search snippets only; both sites blocked)**
- **Vercel Hobby:** "Hobby teams are restricted to non-commercial personal use only. All commercial usage of the platform requires either a Pro or Enterprise plan." — [Vercel fair use guidelines](https://vercel.com/docs/limits/fair-use-guidelines) (snippet); also in [Vercel Terms](https://vercel.com/terms) (snippet)
- **Netlify Free:**
  - 300 credits per month and 1 concurrent build.
  - When credits run out, "projects pause until the next billing cycle".
  - Auto-recharge is only on paid plans. — [Netlify Pro vs Free](https://www.netlify.com/pricing/pro-vs-free/) (snippet); [Netlify credit-based pricing changelog](https://www.netlify.com/changelog/netlify-pricing-update-introducing-credit-based-plans/) (snippet)
  - Forum threads report Free teams blocked as "out of credits" while showing credits available. These are user reports. — [Netlify answers forum](https://answers.netlify.com/t/production-deploys-disabled-run-out-of-credits-despite-29-7-30-credits-available/164794)

**Python API hosts**
- **Render Free (search snippets):**
  - Spins down after 15 minutes with no inbound traffic; spinning up "takes up to a minute".
  - 750 free instance hours per workspace per month; services are suspended when they run out.
  - The filesystem is lost on redeploy, restart or spin-down. — [Render: Deploy for Free](https://render.com/docs/free) (snippet)
- **Google Cloud Run (fetched 2026-12-07):**
  - Request-based billing free tier: "First 180,000 vCPU-seconds… First 360,000 GiB-seconds… 2 million requests free per month".
  - Instance-based billing free tier: 240,000 vCPU-seconds and 450,000 GiB-seconds.
  - The free tier "is aggregated across projects by billing account".
  - Mumbai (asia-south1) and Delhi (asia-south2) are listed regions.
  - 1 GiB of free North-America egress. — [Cloud Run pricing](https://cloud.google.com/run/pricing)
- **Hugging Face Spaces (docs source cloned from huggingface/hub-docs, last commit 2026-12-07):**
  - "Static Spaces are free for everyone. Gradio and Docker Spaces run on compute and require a paid plan to create: PRO for personal accounts, Team or Enterprise for organizations."
  - CPU Basic (2 vCPU, 16 GB) has no hourly cost. Free hardware "will 'go to sleep'… if unused".
  - Public Spaces can use a custom domain. — [Spaces overview](https://huggingface.co/docs/hub/spaces-overview)
- **Fly.io (search snippets):**
  - Changelog "Introducing the Free plan", dated 2026-11-23: $5 of usage each month covering Machines, Postgres, volumes and bandwidth. — [Fly changelog](https://fly.io/changelog/introducing-the-free-plan.md) (snippet)
  - A Fly email says it targets personal orgs and requires a card. — [sequenzy email archive](https://www.sequenzy.com/api/email-examples/xeh9je3i9z0007hg0uxso1hk/html) (snippet)
  - Before that, new orgs got only a trial (2 machine-hours or 7 days). — [temps.sh Fly pricing 2026](https://temps.sh/blog/fly-io-pricing-2026) (snippet)
- **Railway (search snippets):**
  - Free plan: $1 of usage per month, no card, services sleep when idle.
  - Trial: 30 days with a one-time $5.
  - Custom domains and always-on services need Hobby ($5/month). — [Railway Free plan docs](https://docs.railway.com/pricing/free-plan) (snippet)
- **PythonAnywhere (search snippets):**
  - Free accounts can reach the internet only through a proxy allowlist.
  - ASGI (FastAPI under uvicorn) hosting is a beta, API-driven feature whose pricing "has not been worked out". — [Allowlist additions](https://help.pythonanywhere.com/pages/RequestingAllowlistAdditions/) (snippet); [ASGI API (beta)](https://help.pythonanywhere.com/pages/ASGIAPI) (snippet)
- **Deta:** Deta Cloud was merged into Deta Space. New Projects and Micros could not be created, and support ended May 1, 2023. Calls now fail with "Operation no longer supported, see go.deta.dev/migrate". — [deta/cloud-docs discussion #683](https://github.com/deta/cloud-docs/discussions/683); [deta/space-docs discussion #39](https://github.com/deta/space-docs/discussions/39)

**Pyodide in the browser compared with a JavaScript port**
- Measured 2026-12-07 from the npm tarball:
  - Current Pyodide is 314.0.8 (published 2026-12-02), running Python 3.14.2 with numpy 2.4.6 available.
  - Core files: `pyodide.asm.wasm` is 9.6 MB raw (3.54 MB gzipped), `python_stdlib.zip` is 2.55 MB (2.50 MB gzipped, already compressed), and `pyodide.asm.mjs` is 1.25 MB raw.
  - The npm tarball is 6.49 MB. The numpy wheel comes on top and could not be measured (CDN blocked). — [npm pyodide](https://www.npmjs.com/package/pyodide)
- Older figures from the Pyodide roadmap: a 6.4 MB first download and 4–5 s to initialise on desktop. — [Pyodide roadmap](https://pyodide-ryanking13.readthedocs.io/en/latest/project/roadmap.html) (snippet)
- Load time is spent downloading, compiling .py files, and compiling the wasm (quoted at 10–60 MB/s). — [Pyodide EuroPython 2023 talk](https://rth.github.io/talks/2023-pyodide-EuroPython.pdf) (snippet)
- No mobile benchmark was found.
- The app's engine, checked in the repo: `cropdss/advisor.py` (226 lines), `knowledge.py` (286) and `recommend.py` (169) import only the standard library plus `numpy`. — local repo `/home/user/Agriculture_App/cropdss/`

**Pitfalls**
- **Service-worker scope:**
  - By default the scope is the directory the worker script is in. A scope broader than the script's location fails unless the server sends a `Service-Worker-Allowed` header. — [MDN register()](https://developer.mozilla.org/docs/Web/API/ServiceWorkerContainer/register); [W3C webapps thread](https://lists.w3.org/Archives/Public/public-webapps-github/2015Jan/0017.html)
  - On a project site (`user.github.io/repo/`), register `/repo/sw.js` with scope `/repo/`, never `/`. — [community gist](https://gist.github.com/kosamari/7c5d1e8449b2fbc97d372675f16b566e)
  - GitHub Pages cannot set custom headers, so `Service-Worker-Allowed` is unavailable there. This is general knowledge, not checked against the docs in this session.
- **The app's own setup** (local repo `app/web/`):
  - `app.js` registers `"sw.js"` with a relative path.
  - `manifest.webmanifest` uses `"start_url": "./"` and `"scope": "./"`.
  - `sw.js` precaches relative URLs and skips cross-origin requests and `/api/` paths.
  - On a subpath, the relative `sw.js` resolves to `/repo/sw.js`, so the default scope is `/repo/`. This is consistent with MDN's default-scope rule.
- **CORS:**
  - The FastAPI server adds `CORSMiddleware` only when `APP_ORIGINS` is set. It then allows `POST` and `GET` with the `content-type` header. — local `app/server/main.py`
  - The allowed origin must be the exact scheme and host, with no path, for example `https://user.github.io` and not `https://user.github.io/repo/`. That is how the browser forms the `Origin` header (general web-platform behaviour, not checked against a source here).
- **India DPDP Act 2023:**
  - "Personal data" (s.2(t)) "means any data about an individual who is identifiable by or in relation to such data". — [India Code: DPDP Act 2023 PDF](https://www.indiacode.nic.in/bitstream/123456789/22037/2/a2023-22.pdf) (snippet); [dpdpa.com s.2](https://dpdpa.com/dpdpa2023/chapter-1/section2.html)
  - The DPDP Rules 2025 were notified on 13/14 November 2025, with phased commencement over about 12–18 months. Phase I covers Rules 1, 2 and 17–21. The later phase covers notice, consent, breach intimation and related duties. — [PIB document](https://static.pib.gov.in/WriteReadData/specificdocs/documents/2025/nov/doc20251117695301.pdf); [Delhi IT annexure](https://it.delhi.gov.in/sites/default/files/IT/generic_multiple_files/annexure-i.pdf); [Tribune](https://www.tribuneindia.com/news/business/govt-notifies-digital-personal-data-protection-rules-rollout-in-phases-specified-obligations-for-data-fiduciaries)

### Inferences
- **Best free setup for a farmer-facing link** (as of 2026-12-07; high confidence for GitHub Pages and Cloudflare, medium for the rest):
  1. Serve the PWA from GitHub Pages using a public repo, or from Cloudflare Pages, which also works with private repos and has unlimited static traffic.
  2. Run the deterministic advisor client-side. Either port the about 700 lines of numpy and dataclass logic to plain JavaScript, or ship precomputed JSON tables, so the link works offline and needs no server.
  3. Keep the FastAPI server optional, for research and power users. The first request after idle will wait about 1 minute on Render or a few seconds on Cloud Run.
- **Pyodide** would add at least about 7 MB compressed (wasm 3.5 MB, stdlib 2.5 MB, JS loader, plus numpy) and several seconds of start-up even on desktops. On a low-end Android over 3G/4G this is likely 10–30+ s on first visit. That is an estimate with no mobile benchmark behind it. The same download would also bloat the service-worker cache.
  - A JS port also lets the existing tests act as a cross-check: generate golden input/output fixtures from Python and assert the JS gives the same output.
- **GitHub Pages commercial clause:** a free, non-transactional advisory site is not "facilitating commercial transactions or SaaS". If the app ever charges money or sells inputs, move to Cloudflare Pages, whose docs as read here state no such restriction. Vercel Hobby is excluded for any commercial use.
- **Netlify Free** is risky for a public link because the site pauses once credits run out.
- **Hugging Face Spaces** is no longer a free FastAPI host for new Docker Spaces. A *static* Space could host the PWA, but GitHub or Cloudflare Pages are simpler.
- **Cloud Run** needs a billing account, so a card on file. This is general knowledge, not checked from the page text. It is the most generous free compute and has Indian regions, which lower latency.
- **DPDP:** if the app collects no data about an identifiable person, DPDP obligations largely do not arise. But "identifiable by or in relation to such data" is broad. The following could link data to a farmer:
  - IP addresses in server logs, which the API host and GitHub or Cloudflare all keep.
  - Precise GPS coordinates sent to the API or to Open-Meteo.
  - Voice input sent to a cloud speech service.
  - Any analytics.

  Practical safeguards:
  - Compute locally.
  - Round coordinates or ask for a district instead.
  - Avoid server-side logging of request bodies.
  - Add no analytics.
  - Show a short privacy note that nothing is stored.

  Legal advice should be sought before adding accounts, phone numbers or photos.

### Gaps
- **Not verified directly; snippets only:** Vercel Hobby numeric limits; Netlify credit costs per GB and per request, and whether Free allows commercial use; Render's current free terms; Railway docs; Fly.io Free plan details beyond the changelog snippet; PythonAnywhere free CPU and web-app limits. The provider pages were blocked by the session proxy: vercel.com, netlify.com, render.com, fly.io, docs.railway.com, pythonanywhere.com.
- **Not verified directly:**
  - Whether Deta Space itself still runs in December 2026. Only the 2023 Deta Cloud shutdown is sourced.
  - The size of the numpy wasm wheel for Pyodide 314 (cdn.jsdelivr.net blocked).
- **No mobile Pyodide benchmark** was found. All load-time figures are desktop-era.
- **Cloudflare Pages commercial-use terms** were not read, only the limits. Neither were its service-worker header behaviour, though Cloudflare Pages supports a `_headers` file of up to 100 rules, which could set `Service-Worker-Allowed`.
- **The exact DPDP Act wording** was not checked against the official India Code PDF (blocked); it comes from search snippets. Which DPDP Rules phase dates apply to small non-commercial apps was not analysed. This is not legal advice.

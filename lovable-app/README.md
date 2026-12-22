# Crop Advisor (Lovable build)

React + TypeScript + Tailwind + Vite version of Crop Advisor, built from the Lovable project
"Crop Advisor" (engine port, climate, i18n, field storage) and completed here (screens, PWA).

- `npm install && npm run dev` to run, `npm run build` for the production bundle.
- `npm test` checks the engine: Chennai, wet land, Kharif gives Rice only; Zaid gives none; no place abstains.
- Offline and installable (vite-plugin-pwa). Fields stay in localStorage; no server.
- Guidance only, not validated advice. The notice is always shown on results.

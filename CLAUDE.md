# FloodRisk Philly

Static PWA for Philadelphia renters (GitHub Pages from `main`): Census geocoder, FEMA flood zone, National Weather Service alerts, and a disability-aware prep plan, in English and Spanish. Plain HTML, CSS, and JS; Leaflet from unpkg (with SRI) is the only library.

## Commands
- `npm test`: syntax checks plus zone logic (`node --test tests/zones.test.js`). Run after every change.
- `python3 tests/e2e.py`: browser tests with the geocoder, FEMA, and NWS mocked. Needs `pip install playwright && python -m playwright install chromium`, plus `npm install --no-save --no-package-lock leaflet@1.9.4` for the map test.
- Preview: `python3 -m http.server 8000`, then open http://localhost:8000.

## Gotchas
- `sw.js` caches the app shell. When you change `index.html`, `app.js`, `zones.js`, `styles.css`, or the icons, bump `CACHE_NAME` in `sw.js`, or returning visitors keep the old version.
- The Content-Security-Policy meta tag in `index.html` lists every outside host (unpkg, OpenStreetMap tiles, Census geocoder, FEMA, NWS, GoatCounter). Adding or changing an API host means updating it, or the browser silently blocks the request.
- Never write a Leaflet `integrity` code from memory. Compute it from the real file: `openssl dgst -sha256 -binary node_modules/leaflet/dist/leaflet.css | base64`. A wrong code makes the browser block the file, and the page looks fine until someone opens the map.

## Rules
- A searched address goes in the page URL (`?address=`) only so results can be shared. Never put it in a log, console message, analytics, or a request to any host except the Census geocoder. GoatCounter must keep counting `location.pathname` only. Emergency contacts stay in `localStorage` on the user's device.
- Keep current alerts and long-term mapped hazard clearly separate. When zones disagree, show the higher risk (see `zones.js` tests).
- Every user-facing string needs English and Spanish.
- Use identity-first language: "Disabled renters", "personas discapacitadas". Never "people with disabilities".
- WCAG 2.1 AA. Update `ACCESSIBILITY.md` "Known issues" when you find or fix a barrier.
- Small, targeted edits; don't regenerate whole files. Update "Data last verified" when you re-check sources.

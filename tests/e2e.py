"""Browser tests for FloodRisk Philly with every outside service mocked.

Run:  pip install playwright && python -m playwright install chromium
      python3 tests/e2e.py
Serves the site locally, intercepts the Census geocoder, FEMA and National
Weather Service requests, and checks what a renter would actually see.

The map test also needs:  npm install --no-save --no-package-lock leaflet@1.9.4
It serves that copy in place of unpkg, so the browser still checks the integrity (SRI)
codes in index.html against the real files. A wrong code blocks the file and the map breaks.
"""
import asyncio, base64, functools, http.server, json, sys, threading
from pathlib import Path
from playwright.async_api import async_playwright

ROOT = Path(__file__).resolve().parent.parent
PORT = 8771
GEOCODE = {"result": {"addressMatches": [{"matchedAddress": "2601 PENROSE AVE, PHILADELPHIA, PA, 19145",
                                          "coordinates": {"x": -75.2101, "y": 39.9012},
                                          "addressComponents": {"zip": "19145"}}]}}
NO_MATCH = {"result": {"addressMatches": []}}
NWS = {"features": []}
LEAFLET = ROOT / "node_modules" / "leaflet" / "dist"
LEAFLET_URL = "https://unpkg.com/leaflet@1.9.4/dist/"
TYPES = {".css": "text/css", ".js": "application/javascript", ".png": "image/png"}
PIXEL = base64.b64decode("iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR42mNk+M9QDwADhgGAWjR9awAAAABJRU5ErkJggg==")


def fema(*zones):
    return {"features": [{"attributes": {"FLD_ZONE": z, "ZONE_SUBTY": s, "SFHA_TF": t}} for z, s, t in zones]}


def serve():
    class Quiet(http.server.SimpleHTTPRequestHandler):
        def log_message(self, *args):
            pass
    handler = functools.partial(Quiet, directory=str(ROOT))
    srv = http.server.ThreadingHTTPServer(("127.0.0.1", PORT), handler)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    return srv


async def run_case(browser, name, geocode, fema_reply, expect, forbid=(), lang=None):
    ctx = await browser.new_context(service_workers="block")
    page = await ctx.new_page()
    errors = []
    page.on("pageerror", lambda e: errors.append(str(e)))

    async def route(r):
        u = r.request.url
        if "geocoding.geo.census.gov" in u:
            await r.fulfill(json=geocode)
        elif "hazards.fema.gov" in u:
            if fema_reply == "down":
                await r.fulfill(status=503, body="unavailable")
            else:
                await r.fulfill(json=fema_reply)
        elif "api.weather.gov" in u:
            await r.fulfill(json=NWS)
        elif u.startswith(f"http://127.0.0.1:{PORT}"):
            await r.continue_()
        else:
            await r.abort()  # map tiles, Leaflet CDN, analytics
    await page.route("**/*", route)
    await page.goto(f"http://127.0.0.1:{PORT}/index.html")
    if lang:
        await page.click("#language-toggle")
    await page.fill("#address", "2601 Penrose Ave")
    await page.click("#search-button")
    await page.wait_for_timeout(700)
    text = await page.inner_text("body")
    ok = all(e in text for e in expect) and not any(f in text for f in forbid) and not errors
    print(f"{'PASS' if ok else 'FAIL'}  {name}")
    if not ok:
        print("   missing:", [e for e in expect if e not in text], "forbidden present:", [f for f in forbid if f in text], "errors:", errors)
    saved = await page.evaluate("Object.keys(localStorage).filter(k => (localStorage.getItem(k) || '').includes('zone'))")
    await ctx.close()
    return ok, saved


async def map_case(browser):
    """The map must be styled and marked, with no browser errors (for example, a blocked stylesheet)."""
    name = "map: styles applied, marker shown, no browser errors"
    if not LEAFLET.is_dir():
        print(f"FAIL  {name}\n   Leaflet is missing. Run: npm install --no-save --no-package-lock leaflet@1.9.4")
        return False
    ctx = await browser.new_context(service_workers="block")
    page = await ctx.new_page()
    errors = []
    page.on("pageerror", lambda e: errors.append(str(e)))
    page.on("console", lambda m: errors.append(m.text) if m.type == "error" else None)

    async def route(r):
        u = r.request.url
        if u.startswith(LEAFLET_URL):
            f = LEAFLET / u[len(LEAFLET_URL):]
            await r.fulfill(body=f.read_bytes(), content_type=TYPES[f.suffix], headers={"Access-Control-Allow-Origin": "*"})
        elif "geocoding.geo.census.gov" in u:
            await r.fulfill(json=GEOCODE)
        elif "hazards.fema.gov" in u:
            await r.fulfill(json=fema(("AE", "", "T")))
        elif "api.weather.gov" in u:
            await r.fulfill(json=NWS)
        elif "tile.openstreetmap.org" in u:
            await r.fulfill(body=PIXEL, content_type="image/png")
        elif u.startswith(f"http://127.0.0.1:{PORT}"):
            await r.continue_()
        else:  # analytics
            await r.fulfill(body="", content_type="application/javascript", headers={"Access-Control-Allow-Origin": "*"})
    await page.route("**/*", route)
    await page.goto(f"http://127.0.0.1:{PORT}/index.html")
    await page.fill("#address", "2601 Penrose Ave")
    await page.click("#search-button")
    await page.wait_for_timeout(1000)
    got = await page.evaluate("""() => {
      const map = document.querySelector('.leaflet-container'), pane = document.querySelector('.leaflet-pane');
      return map && pane && {overflow: getComputedStyle(map).overflow, pane: getComputedStyle(pane).position,
        markers: map.querySelectorAll('.leaflet-marker-icon').length};
    }""")
    await ctx.close()
    ok = got == {"overflow": "hidden", "pane": "absolute", "markers": 1} and not errors
    print(f"{'PASS' if ok else 'FAIL'}  {name}")
    if not ok:
        print("   saw:", got, "errors:", errors)
    return ok


async def main():
    srv = serve()
    results = []
    async with async_playwright() as p:
        b = await p.chromium.launch()
        results.append((await run_case(b, "boundary: X and AE polygons -> high risk", GEOCODE,
                                        fema(("X", "AREA OF MINIMAL FLOOD HAZARD", "F"), ("AE", "", "T")),
                                        ["High mapped flood risk"], ["Lower mapped river or coastal risk"]))[0])
        results.append((await run_case(b, "unrecognized SFHA code A99 -> high risk", GEOCODE, fema(("A99", "", "T")),
                                        ["High mapped flood risk"], ["No FEMA flood zone returned"]))[0])
        ok, saved = await run_case(b, "FEMA down -> 'not available', never 'lower risk'", GEOCODE, "down",
                                   ["Flood zone not available right now", "Don't assume lower risk"],
                                   ["No FEMA flood zone returned", "Lower mapped"])
        if saved:
            print("FAIL  FEMA-down result was saved to this device:", saved); ok = False
        else:
            print("PASS  FEMA-down result not saved to this device")
        results.append(ok)
        results.append((await run_case(b, "minimal-hazard zone X -> lower risk", GEOCODE, fema(("X", "AREA OF MINIMAL FLOOD HAZARD", "F")),
                                        ["Lower mapped river or coastal risk", "U.S. Census geocoder"], ["95%"]))[0])
        results.append((await run_case(b, "no geocoder match -> clear message", NO_MATCH, fema(),
                                        ["couldn't find that address"]))[0])
        results.append((await run_case(b, "Spanish: FEMA down", GEOCODE, "down",
                                        ["Zona de inundación no disponible ahora"], ["Menor riesgo"], lang="es"))[0])
        results.append(await map_case(b))
        await b.close()
    srv.shutdown()
    print(f"\n{sum(results)}/{len(results)} passed")
    sys.exit(0 if all(results) else 1)


if __name__ == "__main__":
    asyncio.run(main())

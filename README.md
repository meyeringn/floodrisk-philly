# FloodRisk Philly

[![Tests](https://github.com/meyeringn/floodrisk-philly/actions/workflows/tests.yml/badge.svg)](https://github.com/meyeringn/floodrisk-philly/actions/workflows/tests.yml) [![Accessibility check](https://github.com/meyeringn/floodrisk-philly/actions/workflows/accessibility.yml/badge.svg)](https://github.com/meyeringn/floodrisk-philly/actions/workflows/accessibility.yml) [![OpenSSF Scorecard](https://api.scorecard.dev/projects/github.com/meyeringn/floodrisk-philly/badge)](https://scorecard.dev/viewer/?uri=github.com/meyeringn/floodrisk-philly) [![License](https://img.shields.io/github/license/meyeringn/floodrisk-philly)](LICENSE) [![Latest release](https://img.shields.io/github/v/release/meyeringn/floodrisk-philly?label=release)](https://github.com/meyeringn/floodrisk-philly/releases/latest)

[![Share card for FloodRisk Philly, reading: Is my address in a flood zone, and what should a renter do about it?](og-image.png)](https://meyeringn.github.io/floodrisk-philly/)

FloodRisk Philly is a free, open-source civic-tech tool for Philadelphia renters. It combines FEMA flood-zone information, current National Weather Service alert context, and a disability-aware preparedness plan.

**Live tool:** https://meyeringn.github.io/floodrisk-philly/

**Data last verified:** November 2026

Built for renters first, and for Disabled renters especially: the plan asks about elevators and stairs, powered medical equipment, and medication, and the landlord questions include what the accessible evacuation plan is if the elevator loses power.

## Version 9

- Philadelphia address matching and confidence
- FEMA National Flood Hazard Layer point query
- Plain-language flood-zone explanations
- Current National Weather Service flood and severe-weather alert context
- Clear separation between current alerts and long-term mapped hazard
- Personalized preparation priority and “do first” actions
- Tailored landlord questions
- Emergency-contact fields stored locally
- Printable one-page preparedness report that can be saved as a PDF
- Disability-aware checklist
- Shareable results, interactive map, English and Spanish
- Installable Progressive Web App and offline saved-result fallback
- No account or project server; anonymous page-view counts with GoatCounter (no cookies, and never your address)

## Report behavior

“Generate one-page report” opens a print-ready report. In the system print dialog, choose **Save as PDF** to create the PDF. The report includes the address, FEMA zone, current alerts loaded at generation time, priority actions, landlord questions, contacts, and checklist.

## Important limitation

FloodRisk Philly is an educational planning aid. It is not an emergency warning, engineering assessment, insurance determination, legal opinion, or guarantee that a property will or will not flood. Follow official emergency instructions.

## Privacy

Searches are sent directly to Philadelphia’s public geocoder, FEMA, and the National Weather Service. Saved results, planning answers, contacts, and checklist progress remain in the user’s browser and can be erased with the visible privacy control.

## Files

- `index.html`
- `styles.css`
- `app.js`
- `manifest.webmanifest`
- `sw.js`
- `favicon.svg`
- `icon-192.png`
- `icon-512.png`
- `README.md`

## License

MIT

## Safety rules for flood zones

- **Boundaries:** when an address touches more than one FEMA flood zone, the tool reports the most hazardous one.
- **Unrecognized codes:** a FEMA zone code the tool doesn't recognize is never shown as lower risk. Special Flood Hazard Area codes such as `A99` or `AR` count as high risk, and anything else counts as "not determined."
- **FEMA outages:** if FEMA's service doesn't answer, the tool says the flood zone is **not available** and doesn't save that result. It never falls back to "no flood zone."

This logic lives in `zones.js`.

## Testing

```bash
npm test               # syntax checks + zone logic (node --test)
python3 tests/e2e.py   # browser tests; needs: pip install playwright && python -m playwright install chromium
```

The browser tests serve the site locally and mock the Census geocoder, FEMA and the National Weather Service, so they never depend on those services being up. Both run on every push and pull request (`.github/workflows/tests.yml`).


# Changelog

Notable changes to this project. The format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/), and each version matches a tag on [GitHub Releases](https://github.com/meyeringn/floodrisk-philly/releases).

## [Unreleased]

- Fix the map. The security (SRI) code for the map stylesheet was wrong, so browsers blocked it and the map displayed as scattered pieces. A browser test now opens the map on every change.
- Pin every GitHub Action to an exact commit, add an OpenSSF Scorecard check, a standard row of README badges, and this changelog.

## [v1.0.0] - 2026-12-11

A plain-language flood risk lookup tool for Philadelphia residents

Live: https://meyeringn.github.io/floodrisk-philly/

Changes merged through pull requests:

- Never show lower flood risk by mistake (boundaries, unknown codes, FEMA outages) + tests (#1, 2026-11-30)
- README: live link and who it is built for (#3, 2026-12-07)
- README: lead with the share card (#4, 2026-12-08)
- Add accessibility check on every pull request (WCAG 2.2 AA) (#5, 2026-12-10)
- Update GitHub Actions versions (Dependabot) (#2, 2026-12-10)

Earlier work was committed straight to main; the commit history has every change. Known accessibility issues are tracked in ACCESSIBILITY.md.

[Unreleased]: https://github.com/meyeringn/floodrisk-philly/compare/v1.0.0...HEAD
[v1.0.0]: https://github.com/meyeringn/floodrisk-philly/releases/tag/v1.0.0

# GCC expert review

Playable SHA-256 `4335F903CEC785EF1CBDFD284F97FB2014834DAD2745248259E45473BC2250CE`. `PLAY_v117.html`, the QA candidate and the 91-module build match byte for byte.

The incoming `CE0222FB…` HTML had changes outside the modular build. Its draft and player report changes were reconciled into the source owners, with name, role, rating and Pick in the draft and a facts-only report. Profile and Legacy text contrast, the draft rating background and dropdown keyboard dismissal were corrected on this review branch. The previously reported `0879D56C…` binary was unavailable. Its reported results are historical claims and are excluded from the verification below.

Build with `python tools/build_v117_modules.py --output /tmp/PLAY_v117.html`. Check the output against `PLAY_v117.html`. The old scratch builder remains a historical recipe.

## Exact playable verification

- Full career, seed 101, Mumbai Indians. 19 seasons, 266 regular-season matches, 4 Super Overs, 58 serializer reload checkpoints, 17,037 assertions and zero errors.
- Cricket authenticity, seed 8301. All 11 metrics passed across 300 simulated matches. The player database audit found zero discrepancies across 412 players.
- Chromium. 155 rendered layout checks across 31 saved screen and dialog states at five widths. The contrast, keyboard and empty-state suite passed. Live keyboard focus exit was checked separately.
- Native Chromium save checks. Draft reload, IndexedDB recovery after resetting localStorage, same-origin upgrade from the preceding Scout Review build, two-tab stale-save rejection, mobile Legacy reload and all 19 archived seasons.
- Firefox and WebKit. Mobile draft, scouting, Pick and reload smoke passed. [GitHub Actions run](https://github.com/cpuhater1234/global-champions-cricket/actions/runs/46158469456)

## Open review

Independent human playtesting, assistive-technology validation and full-career interaction coverage in Firefox and WebKit remain open. Check whether first-time players discover that the name opens Scout and whether specialist sorting needs to display the selected metric alongside the order. The age-band career-stage labels are general descriptors.

Release promotion remains separate from this review.

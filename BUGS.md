# GCC v1.0 ship list

v1.0 is complete. Every P0 is checked. P1 stays queued and is not part of this ship.

## P0

- [x] Continue Career subtitle: fixed pale text on a cyan fill in the saved-career state. Normal and hover pass at 1440, 390 and 320 px. [Chromium evidence](https://github.com/cpuhater1234/global-champions-cricket/actions/runs/45027036117).
- [x] Check page overflow and clipped buttons across 30 captured states at 1440, 390 and 320 px. Includes club selection, draft, XI, toss choice, live score and scorecard. Check long club and player names, `0/0` and `287/2`, scorecard header collision and keyboard focus inside the tested dialogs. [Chromium evidence](https://github.com/cpuhater1234/global-champions-cricket/actions/runs/45027866019).
- [x] Verify text and control contrast in the remaining screens, live keyboard navigation through primary actions, and empty-state layouts. The captured markup audit covers geometry and modal focus. Paper sheets keep ink on the advance line, and secondary buttons on paper are ink with cream type. Normal contrast, Tab/Enter through Bat, Start, Pause, Resume, Speed, Skip and Name the side, and empty player-record and development states pass at 1440, 390 and 320 px. [Chromium evidence](https://github.com/cpuhater1234/global-champions-cricket/actions/runs/45032361081).
- [x] Rebuild the published candidate byte for byte and verify it shares the Git blob used by `PLAY_v117.html`. Run 19 seasons and 266 regular-season matches on that build, with 17,036 checks including scorecard reconciliation and save reload. Browser Continue Career recovery is covered by the Chromium check above.

## P1

- Rolling arcade headline bar on Home.
- Minor spacing refinements in player Outlook and Selection essentials.

## Reproduce the layout audit

From the repository root with Node 24, Python Playwright and Chromium installed:

```sh
GCC8_TEST_LAYOUT=1 GCC8_TEST_LAST_YEAR=2009 GCC8_TEST_REPORT_DIR=qa/p0-layout \
  GCC8_TEST_BUILD=PLAY_v117.html node qa/structural-risk/career-run.mjs
python qa/v117_release_layout.py
```

The audit applies extreme values to disposable markup. It uses a fresh browser profile and leaves career saves alone.

Contrast, keyboard and empty states, from the same root:

```sh
GCC8_TEST_LAYOUT=1 GCC8_TEST_LAST_YEAR=2008 GCC8_TEST_REPORT_DIR=qa/results/v117-readability \
  GCC8_TEST_BUILD=PLAY_v117.html node qa/structural-risk/career-run.mjs
GCC_LAYOUT_BUILD=PLAY_v117.html \
  GCC_LAYOUT_FIXTURES=qa/results/v117-readability/v8_markup_snapshot.json \
  python qa/v117_release_readability.py
```

# GCC v1.0 ship list

Work on P0 findings and release verification first. P1 polish and new gameplay wait until every P0 is checked off. Ship v1.0 only when the P0 list is clear and the release checks pass.

## P0

- [x] Continue Career subtitle: fixed pale text on a cyan fill in the saved-career state. Normal and hover pass at 1440, 390 and 320 px. [Chromium evidence](https://github.com/cpuhater1234/global-champions-cricket/actions/runs/45027036117).
- [x] Check page overflow and clipped buttons across 30 captured states at 1440, 390 and 320 px. Includes club selection, draft, XI, toss choice, live score and scorecard. Check long club and player names, `0/0` and `287/2`, scorecard header collision and keyboard focus inside the tested dialogs. [Chromium evidence](https://github.com/cpuhater1234/global-champions-cricket/actions/runs/45027866019).
- [ ] Verify text and control contrast in the remaining screens, live keyboard navigation through primary actions, and empty-state layouts. The captured markup audit covers geometry and modal focus.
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

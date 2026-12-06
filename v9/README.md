# GCC v9 React Trade Refinement

Playable: GCC_v9_React_Trade_Refinement.html (separate download). SHA-256: `f415cc7992d3a399644f9512928fde3e506f951b742632f797a3acf9cbea3af3`.

React trade builder uses responsive two-sided package cards, shared skill meters (keeping for recognised wicketkeepers), a squad-size/departure/trade budget summary and signed XI ability comparisons. Review groups each asset separately; no-asset side explicit. Existing controls, rules, validation and confirmation are retained. Release confirmation was regression-tested, not redesigned.

Current evidence: `trade-visual-test.log`, `trade-dialog-test.log`, `trade-geometry.json`, `trade-visuals/`. Controlled fixtures in the real modal at 320, 390, 768, 1024, 1440px: 15 passes, no measured overflow, builder controls 44px; verified keeper-specific rating, signed changes and selection reset. Screenshots use synthetic fixture values; they are not actual trade offers. No full live trade or release dispatch, 19-season run, native save or cross-browser certification repeated. No GitHub changes. Existing tests are retained for future regression, but older evidence is not certification of this revision.

Rebuild:
```bash
NODE_PATH=$(npm root -g) node compile_offline.cjs
python build.py GCC_v9_React_Trade_Refinement.html
python check_trade_visuals.py GCC_v9_React_Trade_Refinement.html f415cc7992d3a399644f9512928fde3e506f951b742632f797a3acf9cbea3af3
python check_decision_dialogs.py GCC_v9_React_Trade_Refinement.html f415cc7992d3a399644f9512928fde3e506f951b742632f797a3acf9cbea3af3
```

Byte-identical rebuild passed. Source changes are confined to React presentation, trade read adapter and existing decision stylesheet. No additional stylesheet or engine changes.

## Previous checkpoints (historical)

# GCC v9 React Season Performance

Playable: `GCC_v9_React_Season_Performance.html` (separate download). SHA-256: `49d78387a352b9926035d734a0ec776dced2f0eeb1430315ac38d82b33e75ce9`.

The shared SeasonAnalysis component now contains Batting (runs per over, wickets lost / match), Bowling (economy, wickets taken / match), and Performance (competition net run rate, win percentage). Actual innings rates use the existing scorebook averages; NRR and wins use the league table. No match engine, player data, save codec or dispatcher changes. The React presentation and read adapter are the only changed script blocks; one existing CSS block changed. The React runtime is pinned and unchanged. No additional stylesheets.

## Rebuild and test current checkpoint

```bash
node compile_offline.cjs
python build.py GCC_v9_React_Season_Performance.html
python check_season_analysis.py GCC_v9_React_Season_Performance.html 49d78387a352b9926035d734a0ec776dced2f0eeb1430315ac38d82b33e75ce9
```

Requires Node with TypeScript available on its module path, Python, Playwright and Chromium (`/usr/bin/chromium` for the focused check). Compilation and byte-identical reconstruction passed. Current focused test passed 15 screen/width combinations, a live opening match with independently recalculated statistics, and an isolated all-out innings fixture demonstrating the NRR distinction. Campaign and review were rendered with controlled data, not a full career. Evidence: `season-performance-test.log`, `season-analysis-geometry.json`, `analysis-visuals/`. Other logs and screenshots are historical. Native save, full-career and cross-browser tests have not been rerun on this exact revision. No GitHub changes.

## Historical checkpoints (not certification of this build)

# GCC v9 React Control Refinement

Open GCC_v9_React_Control_Refinement.html for offline play. This checkpoint consolidates the recent responsive presentation rules. See MIGRATION.md for retained static helpers and asset markup.

Canonical SHA-256: ed55da0137afea68877a7696faf31cd3db75a22d3bc91ce347f0ca5425ea9f7d

## Rebuild and verify

```bash
node compile_offline.cjs
python build.py GCC_v9_React_Control_Refinement.html
python check_ownership.py GCC_v9_React_Control_Refinement.html ed55da0137afea68877a7696faf31cd3db75a22d3bc91ce347f0ca5425ea9f7d
python check_supporting_dialogs.py GCC_v9_React_Control_Refinement.html ed55da0137afea68877a7696faf31cd3db75a22d3bc91ce347f0ca5425ea9f7d
GCC_CHROMIUM=/usr/bin/chromium python check_react_hud.py GCC_v9_React_Control_Refinement.html ed55da0137afea68877a7696faf31cd3db75a22d3bc91ce347f0ca5425ea9f7d
python check_v117_browser_cert.py GCC_v9_React_Control_Refinement.html --sha256 ed55da0137afea68877a7696faf31cd3db75a22d3bc91ce347f0ca5425ea9f7d --seed 101 --require-annual-draft --executable /usr/bin/chromium
python check_native_save.py GCC_v9_React_Control_Refinement.html --sha256 ed55da0137afea68877a7696faf31cd3db75a22d3bc91ce347f0ca5425ea9f7d --executable /usr/bin/chromium
```

Current checkpoint: the exact final hash passed 10 focused Chromium responsive measurements across the draft and XI at five widths with no flags. Search, role filtering, sorting, all 15 draft selections and XI selection passed. Previous panel and ratings evidence is historical, not certification of this final hash. Native persistence and full-career cross-browser certification remain open.

## Full career certification

Run the browser journey with `--full-career --native-storage` in addition to the arguments above. The first season follows the interactive release journey. From 2009 the test uses the production simulation entry point for regular rounds and drives postseason and annual drafts through the game dispatcher. It checks live React controls and visits Legacy after archiving 2026. Native reloads occur after the 2012, 2019 and 2026 checkpoints.

The native save check also runs a stale-tab write and a deliberately corrupted save in disposable browser storage. This playable changes only the CSS relative to Shared Ratings; the React bundle and game logic are unchanged.

## Responsive layout audit

Add `--layout-report chromium-responsive.json` to the full-career command to collect a report at 320, 390, 768, 1024 and 1440 pixels. The pass measures the document and active surface, horizontal control bounds and visible heading overflow at selected live states. It excludes CSS-clipped accessibility text from heading measurements and leaves intentionally scrollable regions to the focused flow tests. The report lists exact screen states and flags. This geometry pass complements screenshot review and browser-specific certification.

For another browser engine, pass `--browser firefox` or `--browser webkit` and select a matching installed executable when needed. The native save test supports the same browser flag. Browser dependencies are external to the offline playable.

## Alignment fixes

Start New Career centres the introduction copy in its panel. The draft centres player names in desktop rows, retains the compact stacked mobile layout and gives the ratings note equal spacing above and below.

## Shared presentation checks

The offseason player development card has a consistent internal inset. The live over feed uses a common inset for its heading and cards. Club badges on coloured surfaces use their existing contrast-checked club ink. The five season tabs stay visible at narrow widths. The layout report records possible tight panel headings for review alongside its overflow checks.

## Shared rating system

The owning surface rules now provide a compact label/track/value grid above 340px of available panel width and a stacked layout below that width. Rating disclosure controls share a 44px minimum height, and expanded ratings align with the main list without nested borders or horizontal insets. The original rating values, scale and colours are preserved.

Focused live-panel screenshot and geometry checks:

```bash
python check_rating_visuals.py GCC_v9_React_Control_Refinement.html --sha256 ed55da0137afea68877a7696faf31cd3db75a22d3bc91ce347f0ca5425ea9f7d --screenshots visuals
```

The rating test is retained for regression; its prior evidence is not bundled as current certification. GitHub was not updated.

## Shared panel refinement

The owning decision and broadcast rules provide a common heading inset and remove redundant panel heading rules, reduce heading size variation, align Matchday header and body, and simplify XI list separators. React panels use a solid turf background instead of the inherited navy gradient. Table column separators and club colours remain unchanged.

Run `python check_panel_visuals.py GCC_v9_React_Control_Refinement.html --sha256 ed55da0137afea68877a7696faf31cd3db75a22d3bc91ce347f0ca5425ea9f7d --screenshots visuals`. Historical Panel Refinement evidence (prior hash): `panel-responsive.json`, `panel-geometry.json`, `panel-test.log`, and screenshots in `visuals/`. Element screenshots can include sticky HUD overlay from capture scrolling; the non-persistent test warning is expected.

## Control refinement

The draft filter owner no longer resets the shared select background image. Both dropdowns retain the shared chevron and text padding, with controls stacked below 361px. Desktop XI rows use a 64px minimum instead of 88px; roster controls retain at least 44px in each dimension. The selection action labels use the shared 14px rule. All non-CSS bytes are identical to the previous Panel Refinement playable. No new stylesheets or dependencies.

Current evidence: `control-test.log`, `control-geometry.json`, `control-responsive.json`, and `control-visuals/`. The focused test uses isolated browser storage (the non-persistence warning is expected); it is not a native-save test. Run:

```bash
python check_control_visuals.py GCC_v9_React_Control_Refinement.html --sha256 ed55da0137afea68877a7696faf31cd3db75a22d3bc91ce347f0ca5425ea9f7d --screenshots control-visuals
```

GitHub unchanged.

## Season analysis refinement

Exact candidate SHA-256: `c0b51ccd0ede8ea2bd0916e578eba2e9bca891100fe76d094184fe928c286e39`.
The shared SeasonAnalysis owner replaces the nested paper panel and horizontal dividers with three equal turf cards at available widths of 672px or more, compact comparison rows below that, and stacked metric cards below 400px. All numeric values, labels, React code and non-CSS bytes are unchanged. No extra style block.

Run `python check_season_analysis.py GCC_v9_React_Season_Analysis.html c0b51ccd0ede8ea2bd0916e578eba2e9bca891100fe76d094184fe928c286e39`. Fifteen focused layout checks passed at 320, 390, 768, 1024 and 1440px across a live Matchday after completing the opening match, seeded completed-campaign and seeded season-review fixtures. The live comparison was checked against engine values. Evidence: `season-analysis-geometry.json`, `season-analysis-live-test.log`, `analysis-visuals/`. Earlier evidence in this archive is historical, not certification for this hash. Full-career, cross-browser and native-save checks not repeated; GitHub unchanged.

## Player development checkpoint (1 December 2026)

- Shared React development panel: counts of overall increases, unchanged ratings and decreases; notable changes; remaining players shown once, expandable skill detail and explicit legacy-history fallback.
- Scoped styles in existing 089-surface-style.css build owner; no new stylesheet. Existing legacy selectors preserved for legacy renderers.
- `check_development_visuals.py`: controlled offseason and team-analysis dialog fixtures at 320, 390, 768, 1024, 1440px (10 passes); checks exact values, no duplication, disclosure behavior, color, and overflow. `check_management.py`: live draft, management commitment action, engine-produced development fixture and consequence panel passed. No live full-season transition, full-career/cross-browser/native-save re-certification in this checkpoint.
- Build SHA-256: c197a044034a78498e030e3b06850f5aaa6d02cc9132b210baf960a76aaae786. Rebuild byte-identical; exact previous HTML equality outside the three development functions and scoped CSS block. GitHub unchanged.

## Trade focus (1 December 2026)

Exact playable SHA-256: `a7528a8a428aa9ab490741640af3f8dd8293797be3db6bfb3f6254fbf09eb16c`.
The trade builder and review display assets, current overall ability, age and role. Scouting remains available on demand in the builder. Projected XI changes, inline skill bars, form/fitness duplication and the three-card impact dashboard were removed. The read adapter no longer calculates projected squad profiles for the trade preview. Factual squad size, departure usage, validation issues and last-keeper warnings remain. No changes to CPU valuation, career progression, randomisation, match simulation, rules or saves.

Tests: `check_trade_visuals.py` (15 responsive controlled fixtures at 320–1440px; checks removed predictions, ratings, warnings and 44px controls) and `check_decision_dialogs.py` (dialog ownership, outcome fixtures, partner change and selection reset). Run each with the exact HTML path and SHA-256 above. Rebuild using `python build.py OUTPUT.html`; the rebuild matches exactly. `trade-adapter-diff.txt` records the adapter changes. Only three of 45 script/style blocks differ; all other markup is identical. Full live trade execution, full-career, native-save and cross-browser certification have not been repeated. GitHub unchanged.

Design principle: expose meaningful current and historical information, not future outcomes or optimal decisions. Preserve alternate career trajectories, hidden uncertainty and player judgment. Avoid redundant statistics; keep detail optional when it has genuine value.

## Career History checkpoint (1 December 2026)

Continues the exact Trade Focus build. New React archive cards distinguish championships and compact the season ledger; all eight historical league records remain accessible, with four headline records and optional secondary records, legends and honours. Legacy uses a combined league win-loss record and retains the existing earned rating. The legacy hero palette and the shared metric-label geometry have been corrected. No simulation, data, save or career development algorithm changes. The source uses the pinned offline runtime and the existing surface stylesheet.

Validation: `check_history_visuals.py` passed 15 controlled screen-width fixtures (320, 390, 768, 1024, 1440 px) including overflow, button heights and number alignment; `check_archive.py` passed five archive/review/older-match regression groups. Screenshots use seeded fixtures, not a live completed career. Exact byte reconstruction passed. Full 19-season, real historical career, native save and cross-browser runs are not repeated for this checkpoint. GitHub unchanged.

Build: `NODE_PATH=$(npm root -g) node compile_offline.cjs` (TypeScript 5.8.3); `python build.py GCC_v9_React_Career_History.html`. See history.sha256 and history-*.log.


## v9 Guide refinement (1 December 2026)
- Baseline: Career History source archive's `history.sha256` (544c43dd72978f9684e08680dd0167d3619e8443c06c513bb85a1b46002b5875). The separately mounted standalone history HTML is older and differs in two CSS blocks. Preserve the archive's newer legacy palette, archive heading and metric alignment.
- Changed only the original decision-interface CSS owner: guide/profile surfaces, text, icon and number contrast, footer spacing and selected guide navigation. Keep scorebook treatment and all content/actions unchanged.
- `check_guide_visuals.py` verifies live menu navigation and all five utility dialogs at 320/390/768/1024/1440px, Escape, focus restoration, and a rule disclosure when available. 25/25 geometry checks passed. See `guide-after/geometry.json` and screenshots. Before screenshots are comparison evidence, not current build.
- Exact candidate is reproducible; all non-CSS bytes are identical to the archive baseline, and 24 stylesheet blocks remain. A bounded full-career regression reached the draft; it did not complete. Native saves and cross-browser certification are open. No GitHub writes.
- `premium.sha256` pins the exact new playable; existing history evidence refers to the previous checkpoint.

## Consolidated acceptance checkpoint
See ACCEPTANCE.md for exact-build evidence and unresolved certification gates. No playable changes.

## Match Result Focus (1 December 2026)
- Current playable SHA-256: `462f9b4f9d2984bf078f9d0dceec38ab0f402c553076f5e1649269874a6e0e3b`.
- Match result phase analysis is now an optional native disclosure. Score, worm, awards and continuation remain immediately visible. No engine, adapter, save or CSS changes. Existing disclosure component reused.
- `check_result_focus.py` passed ten controlled Chromium screen-width checks (320/390/768/1024/1440 px, collapsed and expanded). No measured overflow or page errors. Exact reconstruction passed. Full live result, cross-browser, native-save and full-career tests remain open.
- Rebuild: `python build.py GCC_v9_React_Match_Result_Focus.html`; test: `python check_result_focus.py GCC_v9_React_Match_Result_Focus.html 462f9b4f9d2984bf078f9d0dceec38ab0f402c553076f5e1649269874a6e0e3b`.
- GitHub branch `work/v9-react` created from `build/v117-final-consolidated`; source import remains pending. The branch is not yet an authoritative v9 playable.

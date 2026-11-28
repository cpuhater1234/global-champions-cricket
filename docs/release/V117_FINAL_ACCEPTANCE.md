# GCC v117 consolidated final-review checkpoint

**Current pin:** `21BEA12A715B324FD788BA7BDA6C929792F5F9C0C228E467424DB71BA835F246` (6,594,790 bytes).
**Authoritative review source branch:** `build/v117-final-consolidated`.

Build with Python 3 only, no third-party dependencies or staged replacements:

```bash
python tools/build_v117_modules.py --output qa/results/review/PLAY_GCC.html
```

The 91 ordered segments include the already losslessly converted fonts and all accepted visual changes. Every segment and the complete join are SHA-256 pinned. `PLAY_v117.html` is the single canonical playable on this branch; the historical QA filename is a byte-identical compatibility alias (one Git blob). The prior acceptance branch and original release refs are unchanged rollback history. Do not use the staged builders or historical scratch rebuild on this branch.

| Gate | Result |
|---|---|
| Original acceptance regression (paired 19-season careers, 34,074 checks total) | PASS |
| 330 legacy scans | PASS, zero flags |
| Native save recovery and responsive UI | PASS |
| Direct source + independent stored review + source-only build | PASS, byte-identical |
| Subjective visual and gameplay approval | OPEN |
| Release publication | OPEN |

Evidence: [original acceptance run](https://github.com/cpuhater1234/global-champions-cricket/actions/runs/46099846129), [legacy control audit](https://github.com/cpuhater1234/global-champions-cricket/actions/runs/46099846199), [independent review delivery](https://github.com/cpuhater1234/global-champions-cricket/actions/runs/46100864458), [consolidation evidence](V117_CONSOLIDATION_EVIDENCE.json). The original test jobs failed only on artifact upload quota, not on test assertions. No publication or protected release ref change is implied.

## Consolidated continuation

The verified source migration completed at commit [b2f29a8](https://github.com/cpuhater1234/global-champions-cricket/commit/b2f29a8a78d81dec20e96583ec0b2dd8a0a306d8) (workflow [46101635088](https://github.com/cpuhater1234/global-champions-cricket/actions/runs/46101635088)). It changed exactly nine owning source modules; normal and isolated standard-Python assembly match the independent review byte-for-byte. The protected v116 and v117 refs were confirmed unchanged.

[Canonical playable download](https://github.com/cpuhater1234/global-champions-cricket/raw/b2f29a8a78d81dec20e96583ec0b2dd8a0a306d8/PLAY_v117.html). The permanent direct-source integrity workflow checks both build modes and tracked aliases with no artifact upload. It does not replace the prior behavioural regression or subjective player approval. No release promotion until explicit acceptance on this fingerprint.

## Historical acceptance record

The entries below are chronological evidence and may describe older candidate fingerprints or gates that have since closed. The checkpoint above governs current work.


## Exact candidate and scope

- Acceptance branch: `qa/v117-final-acceptance`, based on certified modular commit `72bddee4ed7f65b6c63dcfcd9be0cb63e9ab16e5`.
- Latest consolidated-review game: `3919c73d83f34248272d60f0d97c36649446fca8`, baseline SHA-256 FB7A838D48CC6EB67FE21B33EF1660AFB045A172458C95ECA8764C1333EF66EC, 6,657,502 bytes.
- Acceptance candidate: 6,591,396 bytes, SHA-256 FF9546933A5D2151DA2CB999D7D0F17C537A3EB2C1DF69FE13396E4457E2A82E. Only the five embedded font encodings differ from baseline.
- Build: `python -m pip install fonttools==4.63.0 brotli==1.2.0`, then `python tools/build_v117_modules.py --mode certified --output qa/results/final-acceptance/PLAY_GCC.html`.
- The tracked legacy HTML stays pinned. The generated acceptance artifact is not a published release. Frozen v116, v117, main and published v1.0 stay unchanged.

## Acceptance register

| Gate | Status | Evidence / required action |
| --- | --- | --- |
| Source integrity, independent source-only build | PASS | [46019057322](https://github.com/cpuhater1234/global-champions-cricket/actions/runs/46019057322) |
| Reproducibility and font identity | PASS | [46019731661](https://github.com/cpuhater1234/global-champions-cricket/actions/runs/46019731661) |
| Full career, scorebooks, markup, cross-save, responsive regression | PASS on pinned candidate | [46020121348](https://github.com/cpuhater1234/global-champions-cricket/actions/runs/46020121348) |
| Full screen overflow, contrast, keyboard, empty states | PASS on repaired candidate | [46096060216](https://github.com/cpuhater1234/global-champions-cricket/actions/runs/46096060216), screen-acceptance job: 90 screen-width geometry checks, live keyboard and empty states, zero readability failures. |
| Native same-origin upgrade, stale-tab save, IndexedDB, Continue | PASS | [46095698431](https://github.com/cpuhater1234/global-champions-cricket/actions/runs/46095698431), native-upgrade job: exact candidate SHA, rounds 1 and 2, career identity, stale-save rejection, IndexedDB and post-Continue consistency, no page errors. |
| Approved feature reconciliation | OPEN | Review checklist below; distinguish direct evidence from historical intent |
| Human visual/gameplay sign-off | OPEN | Pinned visual-review gallery workflow and manual player review; record club, season, round, viewport, exact issue |
| CSS experiments | REJECTED for this release | Runs 46091828004, 46091831197, 46091834715 failed exact Home screenshot parity despite matching computed styles; no tolerances or masking. Retain history; negligible byte savings do not justify further pursuit. |
| Final source/published artifact synchronization and freeze | OPEN | Only after acceptance; no automated push to release refs |

## Feature reconciliation scope

Use current executable behaviour and screenshots, not merely old commit descriptions. The baseline contains rolling Home format, signing-wire changes, aligned club guide headers, sealed draft order and scrolling roster changes according to the 27 November continuation; these are still subject to direct review.

| Area | Required checks |
| --- | --- |
| Home / club selection | Rolling format bar; equal start/continue actions; eight clubs; aligned Home ground / Build your side; readable ground guide |
| Signing / draft | Five-day feed; readable initial text; scrollbar containment; skip/speed controls; sealed order; card details, roster spacing and role grouping; no unwanted duplicate needs strip |
| Squad / XI | Analysis of three weakest readings with rest disclosed; manual XI, batting-order controls, useful role information, compact rows; inspect dialogs |
| Match preview | Clear strategy/tactics wording, dropdown/control quality, venue conditions, one selection sentence; toss choice before balls, no coin |
| Match / result | Ball ledger truth, legal deliveries, scorecard reconciliation, completed innings (CC where intended), actual all-out or rain-adjusted overs, worm/awards, finals path, next XI |
| Dynasty | Annual draft, trade limits and pick ownership, retirements/releases, injury cover, historical players, all 19 seasons and career archives |
| Persistence | Continue, pending toss, match result, annual transition, earlier saves, stale tabs, durable storage |
| All surfaces | Desktop and mobile overflow, contrast, focus, spacing, alignment, dropdowns, colour hierarchy; no visual regressions or competing CSS |

Do not revive previously rejected presentation elements merely because they appeared in early instructions. Where historical directions conflict with a later approved design, document and review the actual current behaviour. The checklist is not a claim that the items pass.

## Stop rule

Do not pursue additional minification or compression for its own sake. Reject any candidate that cannot prove preservation or whose benefit does not justify its risk. Resolve reproducible P0 defects, record any accepted P1 limitations, and obtain a final player verdict on one pinned artifact. Archive experimental work without deleting history. Do not call this release accepted until open gates are explicitly closed or waived with rationale.

### Phase 2 diagnostic correction

The exact candidate remains unchanged. The first run's contrast scan included deliberately clipped screen-reader-only `.gccuiAccessibleTitle` text and replayed fixtures with the prior live screen's dataset. The updated audit reconstructs the fixture view, excludes only verified clipped accessible headings, and records all visible-text failures with selector/context and foreground/background values. Real contrast failures remain blockers. Native upgrade still requires a complete successful run. All CSS optimisation experiments are closed as excluded, not certified; no release refs changed.

## Phase 3 feature reconciliation evidence

Current pinned source, not a historical build:

- `063-career-views.js`: rolling format track, Start new career/Continue career, five-day signing window, draft speed controls, XI analysis entry, regular match and Grand Final worm and awards. Home action sizing and visual treatment still require rendered review.
- `055-player-roles.js`: current `gccTeamAnalysis` renders three weakest readings and a disclosure for the remainder. This is the later design; do not restore superseded role-fit/cohesion labels.
- `067-career-dispatch.js`: current Match tactics panel uses three phase selectors; Bat/Field choices and pending toss persisted before match calculation. Native upgrade now passed with the current tactics controls.
- `059-match-results.js`: shared innings display adds `cc` to a completed allocation, displays actual balls as overs, distinguishes all-out and successful chase, accounts for revised chase target and reduced allocation. Added exact-candidate executable contract tests; results pending.
- Full career regression includes 120 foundation picks, fifteen players per club, manual XI and keeper integrity, scorebook reconciliation, finals and 19 archived seasons. These tests are not a substitute for a visual review or proof of every historical trade edge case.

The corrected contrast run is still pending at this checkpoint. Human review and final synchronization remain open.

## Phase 4: bounded contrast repair

[Feature contracts 46095890977](https://github.com/cpuhater1234/global-champions-cricket/actions/runs/46095890977) passed all ten innings presentation cases on the font-only pin. Native upgrade passed. The corrected readability run 46095698431 reported 32 genuine-looking visible failures: finals management, non-title season review, archive summary and development heading/intro. A provisional, narrowly scoped colour patch in `qa/v117_final_contrast.css` is assembled at the existing surface owner in module 089 by `tools/stage_v117_final_contrast.py`; the original pinned source and playable are untouched. The builder requires exact original source and font fingerprint and checks that all bytes outside that one style module remain identical to the font-only build. Separate CI repeats screen acceptance, native upgrade and full paired careers on the provisional candidate. The existing font-only pin remains the rollback; no new candidate is certified until all checks pass. Preserve the title-won treatment and dark modal cards. Human visual acceptance remains open.

## Phase 5: repaired candidate pinned for review

The contrast candidate generated by commit 69cd352 is exactly **6,592,517 bytes**, SHA-256 `D488974B564F5667E7B66916F283C00868F9F15A8635EB7D80F336F4CDF90161`. It is 1,121 bytes larger than the font-only build, 64,985 bytes smaller than the original. In run [46096060216](https://github.com/cpuhater1234/global-champions-cricket/actions/runs/46096060216), native-upgrade and screen-acceptance both passed independently; the downloaded screen artifact independently matches this fingerprint and readability.json has failureCount 0. Paired complete careers remain pending. Use `python tools/stage_v117_final_contrast.py qa/results/review/PLAY_GCC.html` for this provisional review build, never confuse it with the original font-only certified rollback. The new gallery workflow verifies the exact contrast pin, renders all captured screen states at 320, 390 and 1440 px, and packages screenshots with an offline gallery index. Captured markup is a fixture-based visual review, not a live interactive playthrough. Manual player sign-off remains outstanding. No release refs changed.

## Phase 6: final visual evidence and requested-feature contracts

[Gallery run 46096362055](https://github.com/cpuhater1234/global-champions-cricket/actions/runs/46096362055) passed and produced 90 fixture renders across 30 states and three widths. Generation is not subjective sign-off. Local artifact inspection was unavailable, so personal screenshot inspection remains OPEN. The updated responsive contract harness checks seven fixture surfaces at 320, 390, 768, 1024 and 1440 px, restores fixture view/prompt metadata, checks club guide header alignment or safe stacking, signing-wire contrast and draft roster structure, and replaces stale captaincy selectors with current tactics controls. Candidate bytes unchanged. Complete career parity pending at this checkpoint.

## Phase 7: completed regression and final screenshot finding

Run [46096060216](https://github.com/cpuhater1234/global-champions-cricket/actions/runs/46096060216) passed all three jobs on D488974B: two full 19-season careers, each 17,037 checks and 266 regular-season matches, errors empty; exact scorebooks, observations and markup matched. Native and visual gates passed. The first requested visual contracts run [46096984533](https://github.com/cpuhater1234/global-champions-cricket/actions/runs/46096984533) stopped at case-sensitive inner_text of the CSS-uppercase Match tactics heading; use source text_content, preserving the exact wording assertion. Local gallery inspection is now available: all 30 desktop fixture thumbnails and the first 24 mobile fixture thumbnails were inspected. Full-resolution finals crop revealed a pale disclosure button with pale text and low-contrast orange eyebrow, despite automated scan passing. The revised staged patch adds three scoped colour rules and a direct disclosure contrast contract. No gameplay changes. New provisional expected fingerprint 9566DCE0BF3B76FF0FD6CE47F0FFBAAD49F218BDDC2F34241F2E84177E4BC28B, 6,592,916 bytes (local exact-byte insertion into previous verified HTML); repeat existing career, screen, native and gallery gates. D488974B remains a technically verified checkpoint, not final visual sign-off. Remaining mobile fixtures and interactive review are outstanding. Local Chromium file navigation is blocked; use GitHub runner screenshots. Do not promote until tests and visual review are complete.

## User playtest feedback — Home ticker and utility menu

The user explicitly requested a continuous left-to-right LED-style subtitle and reiterated that the top-right menu needs attention. Added a separately staged presentation-only candidate using `tools/stage_v117_home_menu.py` with exact anchored edits in the three owning modules. The existing review pin remains intact. Ticker uses two identical tracks, linear infinite motion, amber monospace styling, explicit pause and static reduced-motion fallback. Menu retains original native details and dispatch actions, with a solid high-contrast trigger, icon, bounded anchored panel and separated rows. No external assets or new engine logic. Browser acceptance tests actual menu opening, Escape, keyboard activation, menu action, outside dismissal, ticker direction/loop geometry, pause and reduced motion at five widths; captures screenshots. Full career regression compares against the previous contrast candidate and allows only the exact requested Home markup replacement. New candidate provisional until verified. User has not signed off on its subjective design.

## User clarification: menu contents, not merely trigger

The user clarified that the guide dialogs themselves, especially the old dropdown/accordion button, fall below the visual standard. Consolidated guide-specific CSS from 003, 019 and 021 into a single guide component owner in 021, retaining unrelated selectors in mixed rules. The three guide disclosures no longer use legacy g8disclosure markup; they use a native details/summary component with solid green surfaces, aligned chevron, open state and keyboard support. Explicitly exclude it from the generic blue-gradient summary rule in 071. Guide navigation uses a dedicated button class rather than the old shared ghost button. Existing guide text, dispatch actions, close flow and rules are preserved. No engine change. Added real menu-open tests of all three guides, expanded rule sections, contrast, geometry, keyboard, navigation and close at five widths with screenshots. Existing ticker/menu work retained, previously passed screen and native gates; latest combined candidate provisional. The original source remains pinned; edits are exact anchored replacements, not append-only overrides.

## Bounded game-wide legacy-control inventory

User approved investigating legacy UI, especially the banned dropdown style. Static source identifies shared gradient summary styling (071) and numerous generic disclosure calls across cricket reads, player roles, list management, career views and mounted controls. Static matches are not defects unless computed on a reachable interface. Latest guide run 46099320844: five-width ticker/menu and general readability passed, native upgrade passed; guide text failed at 320px (1.496:1) due to generic muted paragraph rule in 019. Exclude only guide paragraphs from that generic rule and keep exact guide component colors. Retest. Added separate read-only inventory of visible enabled summaries, selects, buttons across the captured career states at five widths, both default and expanded, plus actual live menu guides. Report gradients, clipping, short controls, overflow, flat contrast and transform; group by computed signature and capture flagged state screenshots. Do not mechanically change every flagged selector. Gradient disclosure is priority; semantic danger/club colors may be intentional. Review evidence and repair only confirmed issues through their existing owners. No new product functionality or changes to engine. Local artifact runtime unavailable.

## Bounded legacy-control repair, rendered evidence

[Inventory 46099576998](https://github.com/cpuhater1234/global-champions-cricket/actions/runs/46099576998) completed 330 scans (30 captured states, five widths, default/expanded plus live guides). 20 gradient-disclosure occurrences: Skill changes this year and Career averages & scoring; 92 short-disclosure occurrences: additional skill changes; 50 flat-contrast occurrences: offseason review-player buttons and more-squad-decisions disclosure. These are repeated occurrences, not distinct bugs. No other flag categories were reported. The actual menu-guide suite and five-width ticker/menu suite passed on the previous pin 1AE5D966, as did native upgrade and general screen/readability gates (46099576996); career comparison remained in progress at time of entry.

Replaced generic gradient summary owner in 071 with flat dark-green accessible disclosure treatment; explicitly leave dedicated guide/preview controls untouched, including their detail containers. The same rule also excludes the dedicated menu trigger from old generic HUD summary styling. Increased annual development skill-rest control minimum from 36 to 44px. Expanded the *existing* final dressing-room contrast rule to include dynasty, rather than adding another competing rule. This exact staged-owner change is validated against the pinned contrast recipe, while preserving the previous contrast build as immutable rollback. No JS/gameplay changes. Repeat current acceptance and inventory; the latter now requires zero occurrences in the three confirmed categories. Treat any fresh failures as blockers; do not waive them. Subjective screenshot review remains open because the local file runtime is unavailable.

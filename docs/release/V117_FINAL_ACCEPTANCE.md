# GCC v117 final acceptance — 28 November 2026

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
| Full screen overflow, contrast, keyboard, empty states | OPEN | New acceptance workflow against exact candidate; record failures, do not suppress |
| Native same-origin upgrade, stale-tab save, IndexedDB, Continue | OPEN | New acceptance workflow; use baseline as earlier game and font build as target |
| Approved feature reconciliation | OPEN | Review checklist below; distinguish direct evidence from historical intent |
| Human visual/gameplay sign-off | OPEN | Fresh browser profile; record club, season, round, viewport, exact issue |
| CSS experiments | EXCLUDED pending decision | See runs 46091828004, 46091831197, 46091834715; not release blockers if formally rejected |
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

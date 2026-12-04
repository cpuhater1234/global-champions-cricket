# GCC v9 integrated recovery checkpoint

Status: source integration only; NOT a certified playable or release.

Parents:
- Visual: e3751c6a96b5b0cfcff439c439dc186df3d1f04a
- Weather: 69a2c31d1b1795ae6632b6a7792829b15c68a9f6
- Common baseline: 32588afba4390ce75c462044088d66258241aa6e

Complete recursive Git tree comparison (not truncated): 11 visual changes, 83 weather changes, zero overlapping paths. Retain all weather changes and ten visual source/configuration/bundle changes. Deliberately omit v9/GCC_v9.html: it is a generated visual-only artifact and is still retrievable from the visual parent. Existing playable.sha256 and certification.json are historical evidence, not evidence for this combined source. No release or primary branch promotion.

Static compatibility check: each of the six rain_react_build.py literal bundle anchors and ten rain-season-react-patches.json anchors occurs exactly once in the visual compiled bundle. This verifies anchor presence only, not executed build or browser behavior.

Known blockers:
- package.json declares TypeScript 5.8.3 but package-lock.json does not include the new dependency. Regenerate or reconcile lock using trusted registry metadata and verify npm ci.
- 089-surface-style.css contains 307 !important declarations; the final visual commit adds repeated ID selectors. Migrate to definitive owners with computed-style regression evidence; do not globally strip rules.
- Recompile offline bundle with pinned TypeScript and verify parity with committed bundle; build normal and experimental weather variants twice, check hashes and run exact-build certification.
- Experimental rain retains release isolation and Standard D/L resource status; do not promote it as official DLS.
- Native WebKit save stress and real device/screen reader review remain open.
- Direct clone in current container failed DNS resolution; no executable build or browser test was run here. GitHub Actions previously blocked by billing limits.

Integration decision: preserve original branch tips and stage the combined tree on a new branch; no modifications to main, v117 or either parent branch.

## Build integrity checkpoint

TypeScript 5.8.3 lockfile synchronized with https://registry.npmjs.org/typescript/5.8.3; all 30 existing lock entries unchanged. npm ci is unverified because npm registry DNS is unavailable in the container.

CSS lexical baseline: 24 stylesheet owners including draft.css, 4284 important markers, 1043 repeated-ID markers. The counts are raw lexical indicators, not unique conflicting selectors or computed-style evidence. The per-owner gate is now called by build.py before building; increases or manifest drift fail. Five local fixture tests passed for marker counting, baseline acceptance, important escalation, repeated-ID escalation and manifest drift. No CSS declarations were changed, and integrated browser/build verification remains outstanding. Reduce individual ceilings only alongside verified ownership remediation; never raise them to bypass this gate.

## Dialog cascade ownership checkpoint

Removed seven earlier shadowed important declarations from 071-floodlit-visual.css; the later 089-surface-style.css dialog and button rules retain their existing winning declarations. Floodlit ceiling reduced from 666 to 659; global lexical total 4,277. Targeted Chromium extracted-rule fixture passed 48 settled computed-style comparisons across four viewport widths, two motion modes, two color configurations and three interaction states. This is not full-game visual parity. See research/dialog-cascade-ownership-evidence.json. Full integration build remains blocked by unavailable GitHub/npm DNS in the local container. No primary branch promotion.

## Tier 1 shell QA candidate

Designate existing 089-surface-style.css as shell-specific owner. Remove explicit shell selector branches from the nine affected sheets, retaining shared non-shell branches and exclusions. No new stylesheet or runtime dependency. Add HUD accessible button names and remove the shared g8button class from career navigation to avoid generic control cascades; legacy g8navitem, selected, action and aria-current hooks remain. Existing renderer and HUD clearance observer unchanged. Routine save fixture preserves height; warnings expand visibly. Isolated Chromium fixtures at eight widths passed geometry and target-size checks; actual integrated game remains unbuilt because local GitHub DNS is unavailable. The committed compiled bundle received only two corresponding anchor edits and must be recompiled and checked. Do not promote this QA branch until exact-game checks pass. See research/tier1-shell-candidate.json.

## Tier 1 HUD edge-case refinement

Active career route changes now reveal the selected tab using horizontal rail scrolling only. The layout effect depends on the selected key, not save updates. Recovery messages have their own class and remain visible instead of being clipped as fast autosaves. Chromium isolated fixtures passed 32 route and 32 save-state checks over eight widths, including clearance and published height. Firefox and WebKit executables are missing; DNS still prevents full checkout. Stage fonts are declared in source, not certified in a real render. Extended exact-game HUD regression awaits build. See research/tier1-hud-edge-evidence.json. Do not promote.

## Tier 2 isolated source candidate

See TIER2_PRIMITIVES.md for scope, remaining legacy interference and mandatory compilation/review gate.

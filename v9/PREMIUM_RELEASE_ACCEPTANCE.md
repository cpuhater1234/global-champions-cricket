# GCC v9 premium release acceptance

The aim is a demonstrably excellent commercial cricket management game. Numerical review scores are provisional editorial judgments, not claims of independent human approval. No area receives 10/10 because another area's automated tests pass.

## Release gates

| Discipline | Acceptance evidence |
| --- | --- |
| Architecture and reliability | Exact reproducible source/build, four full-career runs, save recovery, no open critical/high defects, maintained rollback release |
| Visual systems | Every primary screen and dialog reviewed at 320, 390, 600, 768, 1024 and 1440 pixels; actual screenshots and descendant geometry; no clipped content, blank controls, alignment or contrast failures |
| Art direction | Distinct recruitment, broadcast, competition and legacy visual identities; consistent type, club colour, spacing and interaction tokens; independent design review |
| Interaction and accessibility | Real pointer and keyboard journeys; discoverable actions; accessible names; WCAG 2.2 AA contrast and focus checks; at least 44px product-standard touch targets |
| Cricket and simulation | Seeded population study with predefined outcome measures, benchmark distributions, role/age development, competitive parity and explicit uncertainty; no balancing changes until results reviewed |
| Gameplay | Evidence that selection, tactical decisions and roster construction have meaningful consequences; challenge and pacing reviewed across early, middle and late careers |
| Usability | Independent representative human testing across experienced cricket/management players, casual fans and newcomers; task completion, error rates, time-to-task and comprehension |
| Release | Physical Safari iPhone/Mac smoke tests, native downloaded-file save/restore, reproducible package, signed-off regression and human review |

## First defect

The mobile XI replacement control was blank: the stylesheet hid the visible Swap label without an alternative glyph. Preserve the label and allocate sufficient width. Regression: eleven actual replacement controls at ten viewport sizes, visible text bounding boxes, no overflow, minimum target size and real dialog activation/cancellation.

## Open defects and research

- Chromium matchday right-edge artifact in prior screenshots. Fresh single-panel local matchday did not reproduce it. Reproduce with actual squad decisions present and repeat resizes; check descendant/panel bounds and visual evidence, not merely document scroll width.
- Review emergency wicketkeeping messaging and trade eligibility against actual game rules.
- Distinguish screen-specific visual identities without weakening readability or introducing a competing stylesheet layer.
- Population simulation, human playtesting and physical Safari remain outstanding.

## Matchday and keeper clarity checkpoint

Two-panel matchday containment passed ten repeated viewport transitions in Chromium, Firefox and WebKit. The reviewed Chromium 320px and 390px screenshots showed no right-edge artifact; broader screenshot review remains open. Selection rules distinguish a squad without a recognised keeper (emergency replacement permitted) from an XI that omits an available specialist (blocked). The matchday copy now states that distinction; no engine mechanics or trade rules have changed. The keeper regression exercises both actual draft and selection paths. A full squad trade still must retain a recognised keeper; a live trade-rule regression remains outstanding.

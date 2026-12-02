# GCC v9 premium release acceptance

The aim is a demonstrably excellent commercial cricket management game. Numerical review scores are provisional editorial judgments, not claims of independent human approval. No area receives 10/10 because another area's automated tests pass.

Every feature must also meet the standing [product experience contract](PRODUCT_EXPERIENCE_CONTRACT.md): cricket correctness, decision quality, language, visual hierarchy and complete player journeys are evaluated together.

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

## Certified keeper and selection study

The keeper clarity playable at 28c56020567e666c93259abe970ed20b6e22c046 passed all five jobs in Actions run 46809465710 and was promoted to work/v9-react. The fresh 16-pair selection study passed in Actions run 46810595471: 32 seasons, 1,792 league matches, identical pre-intervention squads and seeds in every pair; 6.625 versus 8.3125 mean wins; user/CPU score gap 17.724 versus 3.282 runs per innings. Ten improved, two unchanged, four declined. This supports consequential team selection but does not establish simulation realism. The study tested the preceding certified playable; no engine code changed in the keeper clarity correction.

## Trade warning checkpoint

Actual drafted squads and trade controls exercised in a deliberately isolated year-2009 fixture on local Chromium. Trading Matt Prior (sole specialist) for Lasith Malinga is blocked; replacing him with Tatenda Taibu passes package-shape checks. The previous duplicate warning in the builder and review is suppressed only if the engine's reason already mentions the recognised wicketkeeper. The new candidate shows one actionable warning and preserves the disabled confirmation. The test does not execute a trade or prove the AI will accept an offer. A full live 2009 season journey and browser certification remain outstanding.

## Tactical clarity checkpoint

The 64-match study (Actions 46820697047) passed all matched starting-state checks. Match-ups, Control, Attack and powerplay-only Attack won 12, 13, 12 and 12 of 16 matches respectively; user scoring rates were 8.56, 8.35, 9.15 and 8.60. Attack also increased opposition scoring rates. Wicket-taking advantage remains unproven. The revised preview preserves native selectors and engine values, explains both batting and bowling, and provides per-phase selected descriptions and border accents. Local Chromium mixed-policy selections at 320,390,768,1440px passed and the match result recorded the selected plan. This candidate derives from the trade-warning QA build; independent reproducible build and cross-browser certification still required. Older tactics-presentation branch is preserved.

## Weather foundation
See WEATHER_AUTHENTICITY.md. Rain not live: integration, resource data, climate calibration and competition policy remain release gates. The terminology change preserves numerical behavior; continue evidence-led visual and cricket-language review.

## Dialog focus checkpoint
See DIALOG_FOCUS_CHECKPOINT.md. The activating control is captured in the shared dialog controller and Escape uses the existing close command synchronously. Previous build failed the deliberately unfocused activation regression; corrected local Chromium passes 24 cycles. Native WebKit matrix and the separate premium-controls failure remain open. Do not weaken career assertions or promote based on synthetic reproduction alone.

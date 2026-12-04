# Tier 2 source candidate

Base 2bae20c025a721753e7a99b13db94f43c8888331; isolated from Tier 1. Five primitives: ScreenHeader, Panel, SectionHeader, ActionBar and existing DecisionRail. Reference screens only; legacy ScreenHeading/PanelHeading callers remain. No dependencies or simulation/save/weather changes.

- Draft: heading, pool, companion and controls use primitives; retain existing draft decision summary.
- XI: shared header, selection decision rail (state/evidence/consequence/actions), two roster panels and section headers.
- Matchday: new stage heading, existing matchup heading demoted to h2, fixture and lower panels, action group placed after evidence. Existing dispatcher attributes retained.
- Retired seven exclusive decision-rail rules in 021 and fenced generic 021/089 panel/header rules. New rules in existing 089 only. Broad and higher-specificity legacy rules still need computed-style audit; single ownership is not complete.
- No increase in lexical important/repeated-ID counts. Existing exact legacy colour assertion in check_draft_layout.py remains unchanged; review intentional design change after actual render.
- Static literal action/data-v9 hook comparison completed, not a DOM or runtime proof.
- Build requires --compile-react on this branch because the generated bundle is intentionally unchanged and stale. Run python3 v9/build.py /tmp/GCC_v9.html --compile-react with TypeScript 5.8.3 and then exact-build checks. Local git ls-remote failed DNS. No browser or compiler verification of full candidate in this turn.
- Do not promote before rendered review, complete build and tests.

Follow-up: excluded migrated Panel from floodlit global frame rule and removed DecisionRail from premium skin group. Shared declaration counts unchanged because other components still use those declarations. Full cascade review remains open.

Fixture follow-up: 12 isolated Chromium cases passed across draft, XI and matchday at 320, 390, 768, 1280px. Local primitive CSS matched committed text fingerprint. Fixture-only markup/layout, no actual React or engine execution. All 15 registered component sources inspected for unique primitive definitions (five, no duplicates). Existing shared DecisionRail callers outside reference screens are also affected visually. See research/tier2-primitives-fixture-evidence.json. No release promotion.

## Decision label and review refinement

XI now passes all four values (including the actual ActionBar) through the existing DecisionRail definition, so labels share the same semantic dt/dd path. Fenced explicit selection-status selectors in 021 and 071; preserved compatibility class, dispatcher attributes, disabled logic and rating component. No new important or repeated-ID markers. Six direct DecisionRail call sites audited; Finals has separate management consequences, abandoned result bypasses winner rail. Existing Matchday badge and authored colour/ink pairing preserved for actual contrast audit. Previous fixture images intentionally captured after Tab, not a resting state. Full build and cascade verification remain outstanding. See research/tier2-review-audit.json.

Review fixture follow-up: 12/12 cases passed with identical four labels, no resting outlines, keyboard-visible focus, geometry and 44px controls. Resting screenshots taken before Tab. These are representative static fixtures, not game certification.

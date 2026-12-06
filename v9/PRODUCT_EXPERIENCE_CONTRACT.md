# GCC product experience contract

This is a standing requirement for every GCC feature, not a separate polish phase. The goal is a premium cricket management game that is enjoyable, credible and immediately comprehensible across an entire career. React is the maintained presentation architecture, not a guarantee of design quality.

## One feature, one complete player journey
Before a mechanic is considered complete, identify:
1. What decision does it give the player, or what meaningful cricket event does it represent?
2. Where is the player told about it before the decision, during the event, and afterward?
3. Which engine facts are authoritative, and what is hidden or uncertain?
4. Which views, dialogs, statistics, saved records and historical screens are affected?
5. What distinguishes the experience visually, without introducing noise?
6. What evidence demonstrates correctness, responsiveness, accessibility and comprehension?

A working engine without the affected player experience is an engineering checkpoint, not a completed feature. Conversely a convincing visual must never pretend a mechanic exists or show a result not supported by the engine.

## Visual direction
- Build recognisable screen identities: recruitment/scouting, team selection and tactics, broadcast/matchday, competition/standings, offseason and club legacy. Share the system of spacing, type, borders, focus, club identity and controls, not identical green panels.
- Use deliberate solid colour blocks, strong frames, restrained gradients, rich club accents and substantial readable typography. Avoid floating labels, low-contrast microtext, excessive rounded cards, generic SaaS dashboards, arbitrary colour and decorative icons with no purpose.
- Lead with one clear focal point appropriate to the screen. At match time, score, overs, innings state and equation dominate; in recruitment, player, role and ratings dominate; in selection, XI and decisions dominate.
- Show hierarchy and consequences through alignment, grouping, weight and cricket-specific visual forms (scoreboard, field, scorebook, fixture, ladder, broadcast strip), not repeated badges or text explaining what a heading already says.
- Maintain one React component and a clearly identified stylesheet owner for each visual responsibility. Avoid competing overrides, duplicated DOM, ad hoc global rules, and inaccessible custom controls. Native controls are acceptable where they offer superior usability; they still need intentional styling.
- Use motion for real state transitions and important match events only; respect reduced-motion and never impair reading, focus, or navigation. Do not introduce animations merely to look modern.
- Review the real screen at 320, 390, 600, 768, 1024 and 1440px, including unusually long names, empty/partial states, error states, keyboard, touch and viewport changes. Check rendered screenshots, not just geometry; include dark surfaces and contrast. Keep previously accepted journeys intact.

## Cricket language
Use conventional cricket terms where they convey a precise meaning (XI, innings, overs, wickets, required rate, no result, reserve day, revised target, par score). Explain unfamiliar competition-specific rules at the point of use, briefly and once. Never substitute vague adjectives such as "settled" for multiple unrelated states. Avoid generic motivational copy, inflated descriptions, invented cricket jargon and placeholder labels. Use Australian cricket spelling and natural phrasing consistently. A technical term may be correct for code but unsuitable for the player.

## Weather as a complete experience
| Phase | What the player needs to understand | Presentation and action |
| --- | --- | --- |
| Match preparation | Local forecast, roof protection, meaningful weather risk and likely effect on play. Forecasts are uncertain; pitch and weather remain distinct. | Compact forecast in the match preview, with conditions explained alongside the toss and selection options. Avoid false precision or claiming predicted rain is guaranteed. |
| Before toss | Delay, available playing time, revised allocation or no result. | Match status and next meaningful action; don't show named XI appearances before the toss. |
| Live rain interruption | Score and overs when play stopped, whether play is suspended, delay or reduction. | Dedicated broadcast state using the existing scoreboard; actual score stays visible. "Rain stops play at 84/3 (9.2 overs)." |
| Resumption | New allocation, revised chase target (only when verified), balls remaining and required rate. | Prominent target/equation update and explicit rain notice. Preserve existing score and scorecard; do not use decimal arithmetic for overs. |
| Reserve day | Which day, carried score/overs, remaining time or allocation, continuation versus fresh toss. | Clear match-day heading and resume action; no suggestion that a completed match is being replayed. |
| Abandonment or tie | Whether there was a result, competition points or finals progression, and why. | Explicit "No result", "Match tied" or verified rain-adjusted result. No fictional score, victory margin or player award. |
| Ladder, stats, archives | Correct W/L/T/NR, points, NRR, actual player records and distinct finals progression. | Coherent result labels in all views. Keep cricket results separate from the tournament fallback. |

Show only real states supported by the engine. No fake radar, invented forecasts or DLS values. The existing tactical and scorebook architecture must remain the source of truth for normal play. When adding weather components, derive their props from typed or validated match state; do not infer adjudication from label strings.

## Anticipate the complete visual vocabulary before implementing a mechanic
For each new domain, identify the full set of meaningful states and controls before writing the first component. Map what the user needs to recognise, compare, understand and act on, including unusual and incomplete states. Design shared semantic icons with labels, unit conventions, component variants and real fixture coverage so later additions do not become visually inconsistent patches. Weather requires sun, cloud, active rain, temperature (degrees Celsius), moisture/relative humidity (percentage only when modelled), wind (direction and km/h), dew risk, forecast uncertainty and roof protection. Differentiate conditions, forecast risk and actual stoppage; never present categorical humidity or temperature as a measured value. Keep weather and pitch separate. When data is unavailable, omit the metric instead of inventing it. Use responsive and accessible icons as part of a purposeful visual hierarchy, not decoration. Review other game areas with the same anticipation of edge cases, user decisions and end-to-end consequences.

## Feature acceptance evidence
For each implementation checkpoint record:
- Engine/rule evidence and a verified fixture for each relevant state.
- Affected component and stylesheet owners; real before/after screenshots at representative widths, plus geometry and contrast checks.
- Demonstrated interaction from decision to outcome, with visible state transitions, keyboard/touch support and save/reload where relevant.
- Plain-language copy review: is the meaning obvious to a first-time player? Can a cricket fan recognise the correct rule?
- Regression evidence for unaffected paths; distinguish local tests, independent CI, full careers and human testing.
- Open limitations and explicit scope decisions. Do not score a discipline 10/10 merely because an automated suite passes.

## Priority balance
Work in small, end-to-end vertical slices wherever practical. When a foundational mechanic needs isolated research, keep the corresponding design journey and UI acceptance tests in the same workstream; do not postpone all player-facing quality to the end. Preserve the certified primary playable and explicitly identify prototypes. Keep evaluating other cricket authenticity gaps and gameplay enjoyment throughout development. Independent human testing remains a release requirement.

## Professional broadcast icon standard
Use a single shared SVG family with a common optical size, stroke weight, alignment, accessible text equivalents and restrained semantic accents. Use a sun only when appropriate to the condition, a cloud/rain glyph for its actual condition, thermometer and droplet for real temperature/moisture context, roof for protected play; wind and numerical metrics require actual model data. Icons should clarify rather than compete with club identity and score. Never leave an active rain glyph on-screen to imply rain is still falling after play resumes. A revised target and allocation persist on the scoreboard until the innings ends, regardless of whether a weather notice remains visible. Give important broadcast notices sufficient reading time at each playback speed. Compare actual phone and desktop renders; generic emoji and mismatched visual weights are unacceptable. The existing shared icon family has been retained in this slice, not replaced by another visual layer.

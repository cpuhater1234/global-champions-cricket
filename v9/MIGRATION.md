# GCC v9 React migration register

The pinned v117 rules, data, dispatcher and save machinery supply data and actions to v9. The offline playable packages React DOM and the static React renderer. Run the source build and verification commands in README.md.
All registered main gameplay routes now render through the persistent stage. Embedded compatibility markup is listed below.

| Area | Persistent React stage | Remaining compatibility boundary |
| --- | --- | --- |
| HUD and dialogs | Global HUD and dialog shell use persistent roots. Profile, all four menu guides, match scorebooks, XI swap, match preview, toss, release, trade builder/review/outcome, draft draw review and final-cut dialogs have React bodies | Player report identity, skill ratings, phases, career records and squad analysis use native React. Management tab, commitment actions, relationship context and development now use native React; Club confirmation, restart/save choice, rating detail and injury-cover selection now use React components; preview disclosures and draft-draw rule note are also native. Generic string-dialog fallback removed; dispatcher rejects unsupported bodies before changing modal state. |
| Foundation | Title, intro, league invitations, club selection, Signing Week and draw | Existing icon and media fragments |
| Draft | Foundation and annual draft, player pool, filtering and draft companion | Best XI projection, mobile squad, recent picks and squad analysis are native. Draft guide, pick allocation and prior-season scouting brief now native React |
| XI | Header, bench, batting order and selection controls | Selection essentials, team management, development, venue summary, swap dialog and XI ratings analysis are native; roster status is native React; decorative icon fragments remain |
| Regular season | Matchday, Fixtures, Ladder, My players, League leaders and League Complete | Campaign overview, fixture detail, ground conditions, season format and Season Analysis now use persistent React. Icon and stadium media fragments remain. |
| Match | Pre-match, ball-by-ball playback, match preview, toss and older-match highlights | Older innings spotlight and live selection story now native React |
| Results | Result stage, scorecard, match worm, awards and next-match summary | Management consequences are native; icon markup remains |
| Finals | Stage, header, bracket, scorecards, match worm, awards, phase analysis and scorebook links | Management consequences and squad decisions are native; stadium media uses existing renderer |
| Season review | Summary, finals recap with React Grand Final scorecard, Season Analysis and next-season controls | Phase planning, year-on-year progress, leading contributors and season averages dialog are native React |
| Offseason | Trade period, player management, annual draw, annual draft, final squad confirmation | Steps, filters, departure allowances, rules, scouting briefs, player movements, arrival cards, squad analysis, development and squad decision summary are native; trade form, player cards, impact estimates, release, trade review/outcome, draw confirmation and final-cut dialog are native |
| History and Legacy | Archive and end-of-career screen | League record book, club legends, honours and season record dialog are native React; stadium media remains |

The full migration is open until the remaining gameplay and supporting surfaces have React ownership. A static React subtree inserted as HTML is tracked as a compatibility boundary. The lower-level cricket engine and save codec do not need to move to React.

Chromium completed the 2008–2026 career and reached live React Legacy with 19 archived seasons. The native-storage run resumed after the 2012, 2019 and 2026 checkpoints. A separate test exercised a blocked stale-tab write and recovery from a deliberately corrupt browser copy using the IndexedDB checkpoint. The responsive audit measures layout across five widths in Chromium, Firefox and WebKit. The results and remaining visual review scope are documented in RESPONSIVE_AUDIT.md.

Ownership cleanup: removed generic string-dialog fallback, functional roster status HTML, management consequence and offseason issue string branches, and Grand Final ground note HTML. Twelve JSX HTML-injection sites remain for icon, badge and media assets; the static renderer API and older helpers are retained pending reachability audit. Full migration certification remains open. The engine and save codec are deliberately unchanged.

For GitHub consolidation, keep one v9 development branch carrying source and tests. Preserve v117 and v116 protected refs and avoid committing repeated playable binaries.


## Renderer audit checkpoint

Removed 26 static renderer exports with no shipped call sites or verification callers. Existing dynamic roots and retained compatibility helpers still use the pinned React runtime. Static renderer fixtures were preserved. The remaining HTML injection sites are unchanged and need a reachability and data-source audit before final certification.

## Introduction and draft alignment

The introduction copy is centred at phone and desktop widths. The desktop draft name is centred against the rating and Pick control. The draft ratings note uses balanced vertical padding, and its existing filter alignment is verified at five widths.

## Game-wide presentation pass

Scoped CSS restores internal spacing to the live over history and offseason player development panels, preserves club mark ink on coloured surfaces, and keeps all five season destinations visible on narrow phones. Browser checks cover these fixes and log potentially crowded headings for review. The game bundle and rules remain pinned.

## Shared heading and campaign presentation

Draft, result, finals, fixtures, season tables and League Complete share a React screen heading. Draft and Matchday share panel heading spacing and metadata alignment. The campaign ribbon colour and padding live in the owning broadcast rule. The stage registry validates an unknown route or missing props before React mounts. The engine, career dispatcher and storage scripts were byte-compared against the previous playable.
League Complete uses readable dark title ink on the lighter transition card. The browser journey checks its effective foreground/background contrast ratio.

## Saved-career prompts

Start again and Choose your career share centered warning copy and actions. The native-storage check opens the real restart dialog after saving and reloading, tests the text alignment at four widths, and confirms Keep career preserves the save.

## Matchday action layout

Narrow Matchday layouts pair Review XI and Match preview in equal columns, with Watch match spanning the full row. The live browser journey checks those positions at 320, 390 and 600 pixels.

## Match preview actions

Play match and Change XI share button alignment and keep their labels on one line. At narrow widths the action icons make way for the labels. The live browser check verifies both actions at 320, 390, 768 and 1440 pixels.

## Live playback controls

On phones, the playback, speed and result controls share a single aligned row. The live browser journey checks their position, full labels and minimum heights at 320, 390 and 600 pixels.

## Scorecard innings headers

The club name has a flexible column, while the total and overs share a single line. The live browser journey verifies the two columns at 320, 390, 768 and 1440 pixels.

Scorecard shortcuts keep Batting and Bowling equal in width. Side-by-side innings cards align their controls when a club name wraps, and the browser journey verifies keyboard focus still lands on the selected table.

Scorecards give Extras and Did not bat separate space. On narrow screens the player list wraps below the extras total. The scorecard omits Did not bat when all players batted.

Scorecard figures use tabular digits. At 360 pixels and below the bowling table reserves fixed widths for figures and leaves the remaining space to bowler names. The live scorecard tests check numeric cell fit at phone, tablet and desktop widths.

## Lower-divider layout

The draft table keeps the outer frame and sticky header. Alternating backgrounds separate player rows, and shared column geometry aligns name, role, rating and Pick. Player and team ratings use spacing between meters. Build changes target the original style rules in the pinned input so competing v9 row colour overrides can be removed.

## Season performance refinement

Native SeasonAnalysis uses three semantically grouped metric cards. Actual scorebook averages and competition ladder NRR remain distinct. Only presentation and read adapter changed; no simulation, storage or dispatch changes. Focused Chromium test and byte-exact rebuild passed; full-career and cross-browser verification remain open.

Player development (1 December 2026): shared React presentation now uses unique player rows, signed changes, summary counts and individual native disclosures. Engine adapter and rules unchanged. Targeted Chromium fixture and live management checks passed; full release certification still open.

## Trade refinement
React TradeBuilder, TradePlayerCard, TradeAssets and TradeImpact now own package geometry and shared skill meter display; read adapter supplies keeping when relevant. All trade dispatch actions and engine constraints remain unchanged. Existing release dialog verified without redesign.

## Trade focus
TradeRestrictions supersedes TradeImpact. TradePlayerCard and TradeAssets expose current identity, age, role and overall ability only; scouting remains on demand. No projected squad calculations in the trade adapter. No change to negotiation engine, progression or random outcomes. Exact candidate verified with focused fixtures only.

### Career History refinement

Native React archive and Legacy now share semantic career metrics, a compact season-card grid and progressive historical disclosures. Only the career presentation adapter, archive/Legacy components, original Legacy palette rule and existing surface CSS changed. Existing season actions, archived statistics and career rating calculation remain intact. No new stylesheet or dependency. Verification evidence in `history-visual-test.log`, `history-archive-test.log`, `history-geometry.json` and `history-visuals/`.


## v9 Guide refinement (1 December 2026)
- Baseline: Career History source archive's `history.sha256` (544c43dd72978f9684e08680dd0167d3619e8443c06c513bb85a1b46002b5875). The separately mounted standalone history HTML is older and differs in two CSS blocks. Preserve the archive's newer legacy palette, archive heading and metric alignment.
- Changed only the original decision-interface CSS owner: guide/profile surfaces, text, icon and number contrast, footer spacing and selected guide navigation. Keep scorebook treatment and all content/actions unchanged.
- `check_guide_visuals.py` verifies live menu navigation and all five utility dialogs at 320/390/768/1024/1440px, Escape, focus restoration, and a rule disclosure when available. 25/25 geometry checks passed. See `guide-after/geometry.json` and screenshots. Before screenshots are comparison evidence, not current build.
- Exact candidate is reproducible; all non-CSS bytes are identical to the archive baseline, and 24 stylesheet blocks remain. A bounded full-career regression reached the draft; it did not complete. Native saves and cross-browser certification are open. No GitHub writes.
- `premium.sha256` pins the exact new playable; existing history evidence refers to the previous checkpoint.

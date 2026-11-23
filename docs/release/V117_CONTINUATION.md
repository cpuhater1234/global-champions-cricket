# GCC v117 continuation handoff

Read this before `NEXT_SESSION.md` or the historical evidence in [V117_HANDOFF.md](V117_HANDOFF.md). Those files still describe `v117-rc1` (`c0daf73`). The branch has moved.

## Play this

| | |
| --- | --- |
| Branch | `v117`, continuation build |
| File | [qa/candidates/v116-authenticity-candidate.html](https://github.com/cpuhater1234/global-champions-cricket/blob/v117/qa/candidates/v116-authenticity-candidate.html) |
| Raw | https://raw.githubusercontent.com/cpuhater1234/global-champions-cricket/v117/qa/candidates/v116-authenticity-candidate.html |
| SHA-256 | `4E20B8B61262BCEB4420AA73C7D90A248651AF47C48D2F1ABD8353C74E8B3F95` |
| Builder | `qa/scratch_build_final.mjs` |
| Frozen input | `GCC_v116_release (1).html` |

`PLAY_v117.html` and the candidate now contain the same verified build. Paper sheets no longer inherit the dark-ui muted paragraph or the glass secondary button: those two rules were edited, not overridden. A 19-season run on this SHA finished with 17,036 checks, 266 regular-season matches and `"errors": []`. Chromium checked contrast, live keyboard through the primary actions, and empty player-record and development states at 320, 390 and 1,440 px. [Readability evidence](https://github.com/cpuhater1234/global-champions-cricket/actions/runs/45032361081). The builder reproduces the pinned HTML and retains the live selection sentence. [Verification](https://github.com/cpuhater1234/global-champions-cricket/actions/runs/45021960556) covered a career through 2010, a pending toss reload and post-match career recovery in Chromium.

v116 stays the stable release. This candidate is not a promotion.

## What not to undo

The ball ledger is the result. Do not put the thin-margin chase rewrite back. A score written after the balls makes the scorecard and the save disagree.

Engine constants in the builder: baseline `6.10`, tenth-wicket gate `0.13`, variance `0.38`, chase dampen `0.55`, chase-hazard pressure multiplier `0.00`.

Leave these alone:

- Hub layout and the XI picker.
- Club cards: short ground on the card, full name in the guide.
- Toss choice before any ball. Winning the toss shows the pitch, then Bat or Field. The opponent chooses from the ground. `pendingToss` survives a reload.
- One open question after a match, then **Name the side**.
- The result line that names the contested player and what he scored (`X.matchDeed`).
- Analysis showing the three soft spots, with the rest behind a disclosure.
- `function draftNeeds(){}`. Do not put the WK / OPEN / PACE / SPIN strip back.
- No coin. No foil headlines, no glowing sixes, no ghost club watermark.
- List rows: name, role, one number. No batting/bowling bars on the row. `min-height: 0` on `.g8player`.
- Empty development years render nothing. Empty player records render nothing.

A new visual rule that needs three IDs and `!important` to beat an old one does not ship. Fix the screen, or add one rule at the end of `#gcc-surface`.

## What changed after rc1

Player-facing, on the candidate only:

- Winning the toss is a choice. The sentence names the pitch.
- The result says what the contested player made, then asks the next XI question.
- Side report, captaincy, live phase and chase lines are cricket, not "the next gain", "latest delivery", or "matchup-proof".
- Captaincy calls: **Match-ups**, **Hold the rate**, **Hunt wickets**. The values behind them are unchanged.
- Analysis is the three weakest readings. **Projected XI ready**, **Cohesion**, **Role fit**, **Career outlook** and **Not applicable** are gone from the screens that had them.
- Age lines: still learning, best years, late in his career.
- A listed player no longer carries batting and bowling bars. The card is only as tall as the row.
- One surface sheet: flat pitch, paper sheets with ink type, felt-green primary actions. It does not restyle the XI.

A 160-match sample on this engine, after a club was confirmed and `setupBalancedLeague` ran: first innings 162, chase wins 52%, all out 15%, 5.7 wickets, run rate 8.3. Fours were a little frequent and sixes a little rare. That is not a reason to retune. The rc1 3,600-match table in [V117_HANDOFF.md](V117_HANDOFF.md) belongs to the older HTML.

## Build

```bash
mkdir -p qa/results
node qa/scratch_build_final.mjs
```

The script starts from the frozen release and fails if an anchor is missing. Copy and wording patches are applied at the end, then the candidate and `qa/candidates/CANDIDATE_SHA256.txt` are rewritten. Edit the script and the candidate together. An HTML-only edit is reverted by the next build.

After a rebuild, the new SHA must be written into this file before anyone treats it as current.

## Check before calling it done

Syntax, every inline script:

```bash
node --check qa/scratch_build_final.mjs
```

Gameplay, on the candidate path, not on `PLAY_v117.html`:

```bash
node qa/v116_gameplay_authenticity.mjs qa/candidates/v116-authenticity-candidate.html --seed=8301 --matches=300
```

Career save and reload, from the interface branch's runner if it is still present:

```bash
GCC8_TEST_BUILD=qa/candidates/v116-authenticity-candidate.html GCC8_TEST_LAST_YEAR=2010 node qa/structural-risk/career-run.mjs
```

It must finish with `"errors": []`. This passed on the current SHA.

In a browser, on the raw candidate: start a career, win a toss and choose Bat or Field before any ball, play a match, confirm the result names the contested player, press **Name the side**, reload, and continue. Continue Career must not say the save could not be restored.

## Release triage

See [BUGS.md](../../BUGS.md) for the v1.0 ship list. The saved-career button contrast fix passed normal and hover checks at 320, 390 and 1,440 px in [Chromium](https://github.com/cpuhater1234/global-champions-cricket/actions/runs/45027036117).

## Draft and XI review

The current playable removes the draft turn’s gradient, angled edge and pulsing dot. The builder output differs from `48c1a4c` only within CSS. [Chromium verification](https://github.com/cpuhater1234/global-champions-cricket/actions/runs/45023710944) checked the draft, player Overview and Attributes tabs, and XI at 320, 390 and 1,150 px.

## Full career verification

The integrated playable at `48c1a4c` (SHA-256 beginning `5367b462`) passed 17,036 checks with Mumbai Indians, seed 101, covering 2008–2026, 266 regular-season matches, 12 finals appearances and 58 saved checkpoints with zero runner errors. The final save reopened into the legacy view. A separate check opened all 19 Season Books and returned to the legacy view. These were offline engine and UI dispatch checks. The [independent GitHub Actions run](https://github.com/cpuhater1234/global-champions-cricket/actions/runs/45022464284) also passed the full career and verified that the builder output matches the published playable byte for byte. The earlier [Chromium run](https://github.com/cpuhater1234/global-champions-cricket/actions/runs/45021960556) covers native save recovery and match layout.

Five 300-match samples on the same HTML used league setup seeds 8301 and 8311–8314 with match RNG seed 221251. All-outs averaged 14.50% (435 in 3,000 innings), chase wins 50.60%, and first innings 162.36 runs. The setup-level all-out range was 13.67–15.67%. Setup 8301 was the only sample above 15%.

## Still open

1. The playable v117 file now matches the candidate. Stable release promotion remains a separate decision. The compact toss, preview, Matchday and aligned live scoreboard are now in this build. Chromium verified the layouts at 320, 390 and 1,150 px. The saved selection sentence and result line passed against a completed-career checkpoint.
2. Do not change wicket calibration. Five 300-match samples averaged 14.50% all-outs. The same fixed XIs ranged from 12.83% to 15.75% across match seeds, so one sample above 15% is ordinary variation. A late-innings 0.90 trial lowered the aggregate and still left individual seeds above 15%. The engine stays as it is.
3. The restored 2010 season scorecards were checked for low totals, short chases and the Super Over. Broader hands-on gameplay review remains open.
4. The live match is a score, an over and a ball. There is already a worm on the result, drawn from the balls. Do not add a second win-probability series unless it is computed from that same ledger.
5. The hub and the XI picker stay the visual standard. The shared paper-sheet rule now uses the night panel, so the club cards, draft-order cards, finals, archive, review, squad analysis, Matchday, Match Preview and the signing wire are no longer lilac. Every captured career screen and dialog was scanned for an opaque light panel; none remained, and sheet text stayed readable. Checked at 1,440 and 390 px. Do not add `gcc-deslop-pass-6`.
6. Outlook on the player card and Selection essentials on the XI were reviewed after the paper-sheet retirement. Both already use the night surface. The outlook line sits beside the ability bars with no overlap, and the selection notes are a normal disclosure. No spacing rule was added. The XI rows were not changed.

## First hour for the next person

Use the pinned playable for hands-on review. Record the club, year, round and screen for each issue so it can be reproduced.

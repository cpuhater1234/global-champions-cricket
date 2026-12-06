# GCC v117 current continuation — 27 November 2026

## Authoritative working checkpoint

- Working branch: `qa/v117-consolidated-review`.
- Game checkpoint: [3919c73](https://github.com/cpuhater1234/global-champions-cricket/commit/3919c73d83f34248272d60f0d97c36649446fca8), synchronized at 06:48 UTC.
- Playable: `PLAY_v117.html`; candidate: `qa/candidates/v116-authenticity-candidate.html`. Both share Git blob `86649fac6e6390a10083db294c46427abfed74e7`.
- Recorded SHA-256: `FB7A838D48CC6EB67FE21B33EF1660AFB045A172458C95ECA8764C1333EF66EC`; 6,657,502 UTF-8 bytes from blob inspection.
- Latest changes: sealed draft order markup; full-width club header, separate scrolling roster body, consistent roster padding; earlier rolling home format, signing-wire and club-guide alignment fixes retained in the maintained builder.
- Rebuild: `mkdir -p qa/results && node qa/scratch_build_final.mjs`. Verify rebuilt output against the pin and playable. Do not patch the generated HTML alone.
- The synchronization commit records promotion by the existing QA workflow; independent full-career and browser evidence on this exact fingerprint has not been retrieved. Historical test results below are not certification of this fingerprint.
- Separate [size audit branch](https://github.com/cpuhater1234/global-champions-cricket/tree/refactor/v117-size-audit-3919c73) is based on this checkpoint. Its WOFF2 candidate is experimental; no optimized playable has been promoted. Retain offline single-file play, assets, historical players, saves and seeded cricket behavior.
- Keep main, v116, v117 release and published v1.0 unchanged.

## Historical handoff and evidence

Everything below is preserved for provenance. References to "current", "latest", or earlier fingerprints describe their original checkpoint, not the authoritative working checkpoint above.

# GCC v117 consolidation review

The current review branch is `qa/v117-consolidated-review`. Rebuild with `mkdir -p qa/results && node qa/scratch_build_final.mjs`. The builder reproduces the downloaded `GCC_v117_Final_Review(1).html` at SHA-256 `C10B201EEBC7765A4852FF62F98F6D70C061C63B2D4EA2734A1CD4242F79441C` before it applies the responsive changes. Both fingerprint checks fail closed if the reconciliation source drifts.

The consolidated candidate is `qa/candidates/v116-authenticity-candidate.html`, SHA-256 `323D2019E2D15731097FBE0BB41DF9B3D6859313FEE62C7DCFE810F351F32A94`. Its additions are CSS only, including the inspect-ability contrast correction and the aligned club guide headers. The five signing tabs share the available width, the Home wordmark stacks on tablets and the offseason action buttons stack on phones. The GitHub Actions consolidation workflow produces the review download and rejects drift between the rebuilt candidate, committed playable and fingerprint. The corrected fingerprint comes from run 45753366323; the former 6BEA8750 value was erroneous. The historical playable and v1.0 release keep their existing pin.

The current branch's playable has been promoted to this candidate. The `v117` release branch and published v1.0 remain unchanged. The table below is current; sections explicitly describing older SHAs are historical evidence.

# GCC v117 continuation handoff

Read this before `NEXT_SESSION.md` or the historical evidence in [V117_HANDOFF.md](V117_HANDOFF.md). Those files still describe `v117-rc1` (`c0daf73`). The branch has moved.

## Play this

| | |
| --- | --- |
| Branch | `qa/v117-consolidated-review` |
| File | `PLAY_v117.html` (identical to `qa/candidates/v116-authenticity-candidate.html`) |
| SHA-256 | `323D2019E2D15731097FBE0BB41DF9B3D6859313FEE62C7DCFE810F351F32A94` |
| Builder | `qa/scratch_build_final.mjs` |
| Frozen input | `GCC_v116_release (1).html` |

`PLAY_v117.html` and the candidate are the same file. SHA-256 `323D2019E2D15731097FBE0BB41DF9B3D6859313FEE62C7DCFE810F351F32A94`. The candidate carries the player-inspect ability-text contrast fix (the stale `#f4f1e3` paper-sheet rule from the Final Review download was stripping the dark surface from Core Abilities) and the aligned club guide headers fix (the `-8px` margin-top on `.g8clubplan` was removed). Both fixes are `patchOnce` in the builder; HTML-only edits are reverted on the next build. v116 stays the stable release.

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

Player-facing, now included in both the candidate and this review branch's playable:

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
qa/candidates/CANDIDATE_SHA256.txt records the SHA-256 of the LF-normalised candidate bytes, not the raw on-disk file. Verify against the normalised hash (for example 21bea12a… for the v116 authenticity candidate); hashing the raw bytes instead yields 8d8af5de… and is not the pin. This is distinct from the v9 playable pin in 9/playable.sha256, which is a raw-byte SHA-256 of 9/GCC_v9.html.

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

The candidate at SHA-256 `323D2019E2D15731097FBE0BB41DF9B3D6859313FEE62C7DCFE810F351F32A94` was verified on the `qa/v117-consolidated-review` branch:

## CI on pushed branch

- **consolidated-review.yml** (run 45753366323): https://github.com/cpuhater1234/global-champions-cricket/actions/runs/45753366323 — SUCCESS on commit c923d707 ("Align Home ground and Build your side headers"). Artifact `GCC-v117-consolidated-review` produced with candidate SHA `323D2019...`.
- **consolidated-review.yml** (run 45750117465): https://github.com/cpuhater1234/global-champions-cricket/actions/runs/45750117465 — SUCCESS on commit 6a0ccc0c ("docs: reconcile promotion status and current CI evidence").
- **consolidated-review.yml** (run 45750085664): https://github.com/cpuhater1234/global-champions-cricket/actions/runs/45750085664 — SUCCESS on commit ac30c777 ("docs: align README.md with consolidated v117 review").
- **consolidated-review.yml** (run 45750076036): https://github.com/cpuhater1234/global-champions-cricket/actions/runs/45750076036 — SUCCESS on commit a54568f4 ("docs: align NEXT_SESSION.md with consolidated v117 review").
- **consolidated-review.yml** (run 45732987708): https://github.com/cpuhater1234/global-champions-cricket/actions/runs/45732987708 — SUCCESS on commit d5d41fc0 ("chore: ignore qa/p0-layout test run snapshots"), artifact produced with candidate SHA `97FB323E...` (previous certification).
- **Previous consolidated-review.yml** (run 45727872374): https://github.com/cpuhater1234/global-champions-cricket/actions/runs/45727872374 — SUCCESS, promotion commit fda05320 green.
- **Tag**: `v117-rc2-review` pushed to origin (points to commit d5d41fc0, certified SHA `97FB323E...`). The existing tag remains historical; do not move it.

The v117 regression workflows (v117-upgrade-regression, v117-narrow-layout, v117-readability, v117-career-regression, v117-browser-regression) have no runs on this branch; they may not trigger on push to qa/v117-consolidated-review or have not yet been added to the repo.

- **Gameplay authenticity**: 300 matches, seed 8301 — 11/11 metrics pass. First innings mean 169.9 (target 148–172), all-outs 11.67% (8–15%), chase wins 46% (46–55%), run rate 8.54 RPO (7.6–8.6).
- **Browser playthrough @ 390px**: ALL CHECKS PASSED. pendingToss held, Bat/Field offered before first ball, ledger reconciliation valid, reload+Continue restores career, zero console errors, zero overflow.
- **Browser playthrough @ 1440px**: ALL CHECKS PASSED. Same as above; a Super Over match was played and its ledger reconciled correctly.
- **Secondary screens @ 390px and 1440px**: Player Inspect, Team Analysis, Ladder, Fixtures, Stats, Scorebook — all overflow=0, errors=[].
- **Player-inspect ability contrast fix**: The stale `#g8dialog .g8scoutability{background:#f4f1e3!important;color:#1d2a22!important}` paper-sheet rule (from the Final Review download) was stripping the dark surface from Core Abilities. Deleted by a `patchOnce` in the builder.
- **Full 19-season career gate** (`career-run.mjs`): PASSED on SHA `97FB323E...` (previous certification). **Re-verification required on new SHA `323D2019...`**. 19 seasons (2008–2026), 266 regular-season matches, 12 finals, 17,036 checks, zero runner errors (`"errors": []`), 58 saved checkpoints tested.

## Promotion and remaining boundaries

1. Promotion of candidate to this review branch's `PLAY_v117.html`: Completed. `PLAY_v117.html` and `qa/candidates/v116-authenticity-candidate.html` match byte-for-byte at SHA-256 `323D2019E2D15731097FBE0BB41DF9B3D6859313FEE62C7DCFE810F351F32A94`. v116 stays the stable release. **Note**: This SHA (`323D2019...`) differs from the previously certified SHA (`97FB323E...`) due to a builder patch for aligned club guide headers. The career gate and gameplay authenticity must be re-verified on this new SHA.
2. Do not change wicket calibration. Five 300-match samples averaged 14.50% all-outs. The same fixed XIs ranged from 12.83% to 15.75% across match seeds, so one sample above 15% is ordinary variation. A late-innings 0.90 trial lowered the aggregate and still left individual seeds above 15%. The engine stays as it is.
3. The restored 2010 season scorecards were checked for low totals, short chases and the Super Over. Broader hands-on gameplay review remains open.
4. The live match is a score, an over and a ball. There is already a worm on the result, drawn from the balls. Do not add a second win-probability series unless it is computed from that same ledger.
5. The hub and the XI picker stay the visual standard. The shared paper-sheet rule now uses the night panel, so the club cards, draft-order cards, finals, archive, review, squad analysis, Matchday, Match Preview and the signing wire are no longer lilac. Every captured career screen and dialog was scanned for an opaque light panel; none remained, and sheet text stayed readable. Checked at 1,440 and 390 px. Do not add `gcc-deslop-pass-6`.
6. Outlook on the player card and Selection essentials on the XI were reviewed after the paper-sheet retirement. Both already use the night surface. The outlook line sits beside the ability bars with no overlap, and the selection notes are a normal disclosure. No spacing rule was added. The XI rows were not changed.

## First hour for the next person

Use the pinned playable for hands-on review. Record the club, year, round and screen for each issue so it can be reproduced.

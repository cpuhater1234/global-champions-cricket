# Consolidated review branch override

On `build/v117-final-consolidated`, [the final acceptance register](docs/release/V117_FINAL_ACCEPTANCE.md) and direct module builder are authoritative. Do not use staged recipes, legacy scratch rebuilds, or the historical working-branch instructions below. Existing cricket, engine, save and design guardrails still apply. Any demonstrated release blocker must be addressed in its owning module, with a new explicit fingerprint and acceptance checks. Never change generated HTML independently or promote the protected release refs without approval.

# Global Champions Cricket

## Final acceptance branch override

On `qa/v117-final-acceptance`, read [the final acceptance register](docs/release/V117_FINAL_ACCEPTANCE.md) first. Its exact candidate, source/build commands and acceptance boundaries supersede the historical working-branch and builder instructions below. The gameplay and design guardrails remain applicable. Do not edit pinned source, tracked historical HTML, or release refs to make tests pass.

Perfect the career a player already has. Do not invent a second game.

Read [docs/release/V117_CONTINUATION.md](docs/release/V117_CONTINUATION.md) before editing. The current review branch is `qa/v117-consolidated-review`. `PLAY_v117.html` and `qa/candidates/v116-authenticity-candidate.html` match byte for byte; verify against `qa/candidates/CANDIDATE_SHA256.txt` after every rebuild. The `v117` release branch and published v1.0 remain rollback points. v116 stays frozen.

## The game

One path: club, draft, XI, toss, balls, result, next XI.

- Winning the toss is a choice, made before any ball. The pitch is one sentence. The buttons are Bat and Field.
- Every ball is really played. The scorecard is the result. Never rewrite a total after the innings.
- Every match ends as one question, then Name the side. If a place was contested, the result names that player and what he scored.
- A list is a name, a role and one number. A card is only for a decision. The rest opens on inspect.
- One open loop. Do not show the same fact twice.

## Leave it alone

- The hub and the XI picker.
- Club cards: short ground on the card, the full name in the guide.
- `pendingToss`, the ball ledger, and the save.
- Engine: baseline 6.10, tenth-wicket gate 0.13, variance 0.38, chase dampen 0.55, chase-hazard pressure multiplier 0.00.
- The empty draft-needs function. Do not bring the WK / OPEN / PACE / SPIN strip back.
- No coin, no foil type, no glowing ratings, no ghost watermark, no empty-state essay.

## How to change something

Work in career order. Delete a line before adding a rule. A screen is finished when it has one job and one sentence.

Write cricket. If a commentator would not say it, it does not ship. Banned on screen: "the next gain", "matchup-proof", "Role fit", "Cohesion", "Projected XI ready", "Not applicable", "Career outlook".

CSS fights are how this game breaks. One rule, at the end of `#gcc-surface`. If it needs three IDs and `!important` to win, it does not ship. Do not add another deslop pass.

Edit `qa/scratch_build_final.mjs` and the candidate together. The builder starts from `GCC_v116_release (1).html` and fails if an anchor is missing. An HTML-only edit is reverted by the next build.

```bash
mkdir -p qa/results && node qa/scratch_build_final.mjs
node --check qa/scratch_build_final.mjs
```

After a rebuild, write the new SHA into `CANDIDATE_SHA256.txt` and the continuation handoff.

## When it is done

A change is done when a match can be played and a reload still continues the career. Do not copy the candidate onto `PLAY_v117.html` until `qa/structural-risk/career-run.mjs` finishes with `"errors": []` on that SHA.

Do not retune the engine for taste. A fresh audit has to leave all-outs at 8–15%, chase wins at 46–55%, and a first innings at 148–172. If a season of scorecards reads as silly cricket, fix the ball model. Do not fix it in the type.

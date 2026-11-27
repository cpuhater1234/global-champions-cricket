# Next session

Start at [docs/release/V117_CONTINUATION.md](docs/release/V117_CONTINUATION.md).

Use branch `qa/v117-consolidated-review`. Game checkpoint `3919c73`, 27 November 2026 at 06:48 UTC. Play `PLAY_v117.html`; it shares the candidate blob and recorded SHA-256 `FB7A838D48CC6EB67FE21B33EF1660AFB045A172458C95ECA8764C1333EF66EC`.

Rebuild with `mkdir -p qa/results && node qa/scratch_build_final.mjs`. Edit the maintained builder for any game change, then verify the candidate fingerprint and playable parity. Latest fixes include the sealed draft order and scrollable draft roster with its fixed full-width header. Do not lose the earlier signing-wire, rolling home format or aligned club-guide headers.

The continuation distinguishes historical QA runs from evidence on the current fingerprint. Do not claim the current full career passed merely because an earlier fingerprint did.

The experimental size branch is `refactor/v117-size-audit-3919c73`. It preserves the exact working playable and tests a separate WOFF2 candidate. Do not promote a smaller build until its own complete career, scorebook parity, font and browser checks pass.

Keep main, v116, the v117 release branch and published v1.0 unchanged.

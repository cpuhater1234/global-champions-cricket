# Next session

Start at [docs/release/V117_CONTINUATION.md](docs/release/V117_CONTINUATION.md).

Use branch `qa/v117-consolidated-review`. Play `PLAY_v117.html`; it matches `qa/candidates/v116-authenticity-candidate.html` at SHA-256 `323D2019E2D15731097FBE0BB41DF9B3D6859313FEE62C7DCFE810F351F32A94`.

The external work through `e08140b` includes the inspect-ability contrast fix, candidate promotion, browser playthrough and secondary-screen runners. Rebuild with `mkdir -p qa/results && node qa/scratch_build_final.mjs`. Edit the builder for any game change, then verify the candidate fingerprint and playable parity.

Latest verified CI: [45733686762](https://github.com/cpuhater1234/global-champions-cricket/actions/runs/45733686762), covering the reproducible build, two-season VM regression and responsive Chromium checks at 320, 390, 768, 1024 and 1440 px. The continuation records the separate full-career and native-browser evidence; broader hands-on gameplay review remains open.

Keep main, v116, the v117 release branch and published v1.0 unchanged. Older branch names and fingerprints in historical notes are not current working instructions.

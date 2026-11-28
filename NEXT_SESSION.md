# GCC final review

The authoritative source on `build/v117-final-consolidated` is the 91-segment direct build. Follow [the current register](docs/release/V117_FINAL_ACCEPTANCE.md); build with `python tools/build_v117_modules.py --output qa/results/review/PLAY_GCC.html`. The tracked canonical playable is `PLAY_v117.html` and matches the source exactly. Earlier staged builders are historical, not a continuation path. Do not edit a generated playable directly, do not resume speculative optimisation. Explicit human acceptance and release freeze remain outstanding.

Canonical download: https://github.com/cpuhater1234/global-champions-cricket/raw/b2f29a8a78d81dec20e96583ec0b2dd8a0a306d8/PLAY_v117.html. The direct integrity workflow verifies source-only and tracked-reference assembly without storing artifacts. Final player sign-off is the only remaining gameplay acceptance gate; storage pruning is independent housekeeping.

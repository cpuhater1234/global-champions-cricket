# GCC v9 React development checkpoint

**Status: source import pending.** This dedicated branch was created from `build/v117-final-consolidated` on 1 December 2026. Existing v117 files are not the current v9 build. Do not release or advertise this branch as v9 until the complete source is imported and verified.

## Current external checkpoint

- Playable: `GCC_v9_React_Match_Result_Focus.html`
- SHA-256: `462f9b4f9d2984bf078f9d0dceec38ab0f402c553076f5e1649269874a6e0e3b`
- Matching source: `GCC_v9_React_Match_Result_Focus_Source.zip`
- Source ZIP SHA-256: `2781e0bfa28e8e7f19d17119025719a913974df4e87a6830ca6c6813d0db22f7`

The source archive includes the pinned v117 input, offline React bundle, JSX, stylesheet, build script and regression tests. Import into a dedicated `v9/` source directory, preserve the pinned inputs, and rebuild with `python build.py GCC_v9_React_Match_Result_Focus.html` from that directory. Confirm the playable SHA-256 before promotion. This branch must not be merged into protected releases until verification is complete.

## Current evidence and gates

The match-result screen now makes detailed phase analysis optional; score, match worm and awards remain visible. Ten controlled Chromium layout checks passed at 320–1440px with disclosure open and closed; the exact playable rebuilds byte for byte. This is not full live-match, 19-season, native-save or cross-browser certification. All remain open for the current hash.

Design doctrine: depth behind the scenes; simplicity on screen; uncertainty in outcomes. Preserve career randomisation, engine rules and save compatibility. Consolidate CSS ownership rather than accumulating overrides. GitHub should become the authoritative source after the import is verified.

Direct Git transport from the current execution environment is unavailable; this commit records the checkpoint, not the imported code.

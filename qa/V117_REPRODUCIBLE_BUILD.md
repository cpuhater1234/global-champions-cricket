# Reproducible certified font-only build

Run from repository root:

    python -m pip install fonttools==4.63.0 brotli==1.2.0
    python tools/build_v117_optimized.py --output qa/results/GCC_v117_Optimised.html

The command reconstructs the maintained builder's output in a temporary workspace, verifies all three baseline pins/bytes, applies the lossless font conversion, and requires the exact previously certified output SHA. Existing output and tracked files are never overwritten. A changed game source fails closed until recertified. This is an explicit production-candidate build path, not a change to the default legacy builder or promotion to the review branch. The new CI tests two independent builds, exact output, overwrite rejection and unchanged tracked files. The full font regression remains available manually and on substantive source changes; CSS-only infrastructure changes need not repeat it. The CSS native route handler now takes exactly one Playwright callback argument, fixing the Request/body collision observed in draft run 46017258001. CSS remains provisional.

## Certified checkpoint

Run [46017727054](https://github.com/cpuhater1234/global-champions-cricket/actions/runs/46017727054) succeeded at b77e2b8. Both independent rebuilds produced 6,591,396 bytes, SHA-256 FF9546933A5D2151DA2CB999D7D0F17C537A3EB2C1DF69FE13396E4457E2A82E, with overwrite rejection and clean tracked files. Stable checkpoint branch: build/v117-certified-font (b77e2b8c5672cd9484577267ef51161715d4d6c4). The tracked legacy playable on this branch remains the baseline; use the certified build command or completed workflow artifact for the optimised HTML. Do not confuse this checkpoint with promotion of the review playable. CSS candidates remain isolated. Draft run 46017663476 demonstrated exact style/geometry/roster parity and candidate-to-baseline screenshot parity at the first 320px state; its independent baseline screenshot differed within the GCC crest (1,093 pixels, bounding box x22–58/y13–51). No other pixels differed. Further verification must cover all states and widths; no screenshot tolerance or masked region is approved.

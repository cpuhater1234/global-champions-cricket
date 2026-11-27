# Reproducible certified font-only build

## Integration branch: modular source is the primary reproducible build input

Run from repository root on `refactor/v117-optimisation-integration`:

    python -m pip install fonttools==4.63.0 brotli==1.2.0
    python tools/build_v117_modules.py --mode certified --output qa/results/GCC_v117_Optimised.html

[Modular certification 46018566975](https://github.com/cpuhater1234/global-champions-cricket/actions/runs/46018566975) and [standalone source-only certification 46019057322](https://github.com/cpuhater1234/global-champions-cricket/actions/runs/46019057322) passed. The routine reproducibility workflow now builds twice from the pinned modules without running the historical patch chain. The migrated workflow passed in [run 46019731661](https://github.com/cpuhater1234/global-champions-cricket/actions/runs/46019731661) at 51e9a89. The optional manual verify_legacy input retains independent comparison against the historical path. Neither route overwrites an output or modifies tracked game files. A changed source fails closed until recertified. See [V117_MODULAR_SOURCE.md](V117_MODULAR_SOURCE.md).

## Historical reproducibility checkpoint

Run [46017727054](https://github.com/cpuhater1234/global-champions-cricket/actions/runs/46017727054) succeeded at b77e2b8. Both independent rebuilds produced 6,591,396 bytes, SHA-256 FF9546933A5D2151DA2CB999D7D0F17C537A3EB2C1DF69FE13396E4457E2A82E, with overwrite rejection and clean tracked files. Stable checkpoint branch: build/v117-certified-font (b77e2b8c5672cd9484577267ef51161715d4d6c4). The tracked legacy playable on this branch remains the baseline; use the certified build command or completed workflow artifact for the optimised HTML. Do not confuse this checkpoint with promotion of the review playable. CSS candidates remain isolated. Draft run 46017663476 demonstrated exact style/geometry/roster parity and candidate-to-baseline screenshot parity at the first 320px state; its independent baseline screenshot differed within the GCC crest (1,093 pixels, bounding box x22–58/y13–51). No other pixels differed. Further verification must cover all states and widths; no screenshot tolerance or masked region is approved.

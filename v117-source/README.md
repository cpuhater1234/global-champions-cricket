# GCC v117 version-controlled source workspace

The 91 ordered files are the exact existing inline script, style and shell boundaries of the pinned review playable. 23 styles, 22 scripts and 46 shell fragments. Names are descriptive navigation labels, not a claim of isolated ownership or ES module semantics; the browser's original execution and cascade order is preserved. Embedded media and player data are kept intact. No production gameplay or styles were changed. The old patch-chain builder and release files remain untouched.

Build directly from the committed source segments (no historical patch-chain execution):

    python tools/build_v117_modules.py --output qa/results/PLAY_from_modules.html

Build the already-certified smaller font version:

    python -m pip install fonttools==4.63.0 brotli==1.2.0
    python tools/build_v117_modules.py --mode certified --output qa/results/GCC_v117_Optimised.html

Stage a narrow, explicitly named style or script replacement without modifying the pinned baseline:

    python tools/build_v117_modules.py --mode candidate --replace 087-standard-style.css=/path/to/edited.css --output qa/results/PLAY_candidate.html

The staged candidate is NOT certified. Shell editing and automatic release promotion are deliberately unsupported in this migration pilot. Replacing a source module in a future baseline requires full verification and an updated manifest and fingerprints, not bypassing the checks.

The CI verifies every persisted segment against an independently parsed extraction, reconstructs the original and certified optimised playable, proves a staged change stays isolated, rejects forbidden edits/overwrites and checks tracked files are unchanged. This is a source workspace migration on the integration branch, not a release promotion. The CSS cleanup trials are still experimental. Do not retire the historical builder until migration evidence is complete.

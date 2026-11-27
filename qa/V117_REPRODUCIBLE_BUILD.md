# Reproducible certified font-only build

Run from repository root:

    python -m pip install fonttools==4.63.0 brotli==1.2.0
    python tools/build_v117_optimized.py --output qa/results/GCC_v117_Optimised.html

The command reconstructs the maintained builder's output in a temporary workspace, verifies all three baseline pins/bytes, applies the lossless font conversion, and requires the exact previously certified output SHA. Existing output and tracked files are never overwritten. A changed game source fails closed until recertified. This is an explicit production-candidate build path, not a change to the default legacy builder or promotion to the review branch. The new CI tests two independent builds, exact output, overwrite rejection and unchanged tracked files. The full font regression remains available manually and on substantive source changes; CSS-only infrastructure changes need not repeat it. The CSS native route handler now takes exactly one Playwright callback argument, fixing the Request/body collision observed in draft run 46017258001. CSS remains provisional.

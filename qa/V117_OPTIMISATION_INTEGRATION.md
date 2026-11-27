# Consolidated optimisation integration

Base: module pilot c0c3c06, byte-identical current playable FB7A838D48CC6EB67FE21B33EF1660AFB045A172458C95ECA8764C1333EF66EC. No playable or release changes. This branch imports the verified font tooling and retains the module and ownership tools. Experimental CSS changes are excluded until individually certified.

Font run 45962159109 passed career simulation, scorebook and observations, but failed exact markup comparison. The downloaded artifact 15182178003 shows only the home stage differs, including the random stadium (LEI vs DC). The analysis run 45963310423 failed at the same byte and line; its artifact did not include the markup, so exact cause is not independently confirmed there. No markup is stripped or normalized. The VM host now supports opt-in deterministic Math.random with a separate per-context PRNG. Actual game code and its home stadium randomness remain unchanged. The workflow first checks two independently executed 2008 baseline careers against each other, then applies the original full-career exact comparisons, bidirectional save check and native font/layout checks. The gate fails if any comparison differs.

Draft run 45964332294 reaches the current draft but reports a style/geometry hash mismatch with identical pixels at 320px. It remains unapproved; a baseline control and property-level diagnostic are required before further pruning. Do not infer identical appearance across other widths or states. General CSS candidate likewise remains experimental. Do not combine unverified candidates.

The current authoritative build remains the existing builder until actual source migration and release certification. Retain all original branch evidence.

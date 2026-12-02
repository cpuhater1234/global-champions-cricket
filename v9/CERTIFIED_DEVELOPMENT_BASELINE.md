# Certified development baseline

The exact keeper-clarity playable at 28c56020567e666c93259abe970ed20b6e22c046 passed all five jobs in Actions run 46809465710: canonical reproducible build, Chromium and Firefox careers, two WebKit careers, native save recovery and all targeted regression suites. SHA-256: fdd356e90abaa790985ba11eadb0b5d7ae48c5025da6d68c34741c9b65de923d. Promoted to work/v9-react with a fast-forward ref update. This document describes the last certified baseline, not the later unverified candidate.

The exact playable from 6ca960ec3612726689bb01295a5d2ac2e7817ef7 passed all four 19-season careers, native save recovery, archive/offseason checks, live completed-career presentation and populated 19-season archive checks in Actions run 46798552040. SHA-256: 03df72152557dc1996196812281ee230c4d6dad731f7ee6fa4d4e35edc386925.

This promotion preserves the certified playable bytes and extends the primary regression workflow. The previous primary commit 449668bb3341c4ad7f2597c34030c64f2cd8cb24 passed run 46798607713. Frozen releases remain untouched.

This is a certified development baseline, not release approval. Independent human playtesting, physical Safari devices, statistical simulation calibration and final visual review remain open. The older Playwright 1.51.0 WebKit draft crash is a known compatibility limitation; the certification matrix pins Playwright 1.57.0.

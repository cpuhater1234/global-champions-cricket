# GCC v117 modular source migration

## Verified checkpoint

- Integration branch: `refactor/v117-optimisation-integration`.
- [e123f7b](https://github.com/cpuhater1234/global-champions-cricket/commit/e123f7bfdeb11b4dde3f96dfc9ea685fc92224b2): 91 persisted source segments (23 styles, 22 scripts, 46 HTML parts).
- [Run 46018566975](https://github.com/cpuhater1234/global-champions-cricket/actions/runs/46018566975): independently extracted modules matched byte for byte; baseline matched tracked playable; font-only build matched certified fingerprint; staged replacement and negative controls passed.
- Baseline: 6,657,502 bytes; SHA-256 FB7A838D48CC6EB67FE21B33EF1660AFB045A172458C95ECA8764C1333EF66EC.
- Certified font-only candidate: 6,591,396 bytes; SHA-256 FF9546933A5D2151DA2CB999D7D0F17C537A3EB2C1DF69FE13396E4457E2A82E. Saving: 66,106 bytes.
- [Legacy reproducibility run 46017727054](https://github.com/cpuhater1234/global-champions-cricket/actions/runs/46017727054) independently reproduced that same candidate twice. Both routes converge on the same bytes.

## Preferred pinned build commands on this branch

```sh
python -m pip install fonttools==4.63.0 brotli==1.2.0
python tools/build_v117_modules.py --output qa/results/modular/PLAY_baseline.html
python tools/build_v117_modules.py --mode certified --output qa/results/modular/GCC_v117_Optimised.html
```

Use fresh output paths. Normal mode requires both tracked reference HTML files and the pinned source SHA. No legacy patch-chain execution is needed.

## Source-only isolation

The explicit `--source-only` mode is restricted to baseline and certified builds in an isolated workspace containing the source directory, builder, and (for font optimisation) the font helper. Both tracked reference HTML files must be absent; the complete pinned baseline and certified output hashes remain mandatory. A new CI step builds both outputs in isolation, compares them to normal builds, rejects bypass in a full checkout and checks same-length corruption rejection. The additional test passed in [run 46019057322](https://github.com/cpuhater1234/global-champions-cricket/actions/runs/46019057322) at commit 85c2663. The routine reproducible-build workflow has been migrated to build twice from the pinned modules; the optional historical comparison remains available through manual dispatch. The migrated reproducibility workflow passed in [run 46019731661](https://github.com/cpuhater1234/global-champions-cricket/actions/runs/46019731661) at commit 51e9a89. The complete font regression also passed in [run 46017328377](https://github.com/cpuhater1234/global-champions-cricket/actions/runs/46017328377) at 7a36766, on the same pinned font output. The full regression workflow has now been migrated to generate both test inputs from modules, retaining independent font-reference comparison, full career and save checks, browser layout checks, and a clean tracked-tree assertion. Its own new run remains pending.

## Source edits and promotion boundaries

Use `--mode candidate --replace MODULE=PATH` with the normal full checkout. It does not certify or promote edits. Do not edit the pinned manifest or tracked playable to make a failed gate pass. CSS native/career/render parity remains an independent gate; the targeted draft native stage has passed in run 46018076349 but the full workflow had not completed when this checkpoint was recorded. Keep the legacy builder as rollback and reference. Do not promote to consolidated review, v117, v116, main or v1.0 until applicable integrated checks are green and the source-authority transition is recorded.

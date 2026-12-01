# v9 stylesheet ownership

All 23 CSS owners in the pinned segment manifest are directly maintained in this directory. The builder substitutes them at their original manifest positions; it does not append a new stylesheet or change cascade order.

The resolved files are extracted from the exact v9 candidate and checked against fixed SHA-256 fingerprints. Six historical owners were transformed by the existing build process before extraction; their resolved bytes are now the maintained source. The build applies those six after compatibility transformations so the old transformations cannot silently alter the maintained output.

`083-perfection-style.css` contains the resolved base owner. The separate `v9/draft.css` fragment is appended to it during the build and remains independently editable. This preserves the original CSS boundary while avoiding a manually copied merged block.

## Rules

- Preserve the original segment order from `manifest.json`.
- Edit the owning file, not a new global override block.
- Keep responsive rules beside the component they govern where possible.
- Do not consolidate selectors merely because their text repeats; first prove that their cascade, media and state conditions are equivalent.
- Treat the large foundation and embedded-font files as specialised owners. Do not minify, rewrite or regenerate their embedded data as part of cosmetic work.
- Rebuild with `python build.py GCC_v9.html`, then verify `sha256sum --check playable.sha256`.
- Keep simulation, career randomisation, save codec and player data outside presentation refactors.

This migration is an ownership improvement, not a claim that all redundant selectors or legacy declarations have been removed. The next CSS pass is a measured selector/reachability audit followed by small, screenshot-backed consolidation.

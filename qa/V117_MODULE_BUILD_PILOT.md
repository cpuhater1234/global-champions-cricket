# Independent v117 module build pilot

The repository's existing `src/` workspace is for historical v7.9.3, not the current v117. Do not replace it or build the current game from it. The current authoritative builder remains `qa/scratch_build_final.mjs`; the review baseline is 141ba6b / SHA-256 FB7A838D48CC6EB67FE21B33EF1660AFB045A172458C95ECA8764C1333EF66EC.

The cascade extractor on dda7b70 creates ordered shell, style and script segments with a hashed manifest. This pilot adds an independent, dependency-free reconstruction command and a narrowly scoped edit path. Neither modifies the original manifest, the game, the old source workspace, the existing builder or the other in-flight certification workflows.

Run from repository root:

```sh
npm install --prefix qa/results/cascade-deps --no-package-lock --no-save parse5@7.3.0 postcss@8.5.6
node qa/v117_cascade_source.mjs
python tools/v117_module_build.py qa/results/cascade/source PLAY_v117.html --self-test
python tools/v117_module_build.py qa/results/cascade/source PLAY_v117.html --output qa/results/cascade/PLAY_module_roundtrip.html
cmp PLAY_v117.html qa/results/cascade/PLAY_module_roundtrip.html
```

To trial a CSS component, copy the relevant extracted stylesheet to a separate staging file, edit that copy and pass `--replace MODULE=FILE` (repeat for explicitly approved style modules) with a new output filename. The builder refuses script/shell replacements, dirty original modules, modified pins, malformed segment order, closing style tags and overwrites. Each staged edit has an exact before/after fingerprint. The resulting HTML is still a single offline playable; it is explicitly NOT CERTIFIED.

This is not source-authority migration. It makes that migration testable. First collect cascade and font results; then select a component based on the ownership report, stage a minimal CSS change, verify full career/save/browser parity and reconcile the existing builder with that exact candidate. Only after the build/release gate can be switched without losing approved changes should the extracted modules be adopted as authoritative. Preserve the existing releases and do not add another visual override layer.

# GCC v9 React development source of truth

**Current status (1 December 2026): source imported and reproducible; release certification open.**

The editable game lives in [v9/](v9/) on `work/v9-react`. The v117 files inherited by this branch are historical, not the current game. `main`, `v116` and `v117` remain untouched. Do not promote a release until the current build passes its release gates.

## Rebuild and verify

The authoritative playable fingerprint is [v9/playable.sha256](v9/playable.sha256). From the repository root:

```bash
python v9/build.py GCC_v9.html
sha256sum --check v9/playable.sha256
```

The builder uses the pinned v117 source ZIP, editable React components, shared CSS and compiled offline React bundle. For JSX edits, install the pinned JavaScript dependencies from `v9/package-lock.json` and run `node compile_offline.cjs` inside `v9/` before rebuilding. Keep generated bundle and source consistent. Update the fingerprint atomically with playable-affecting source changes. The standalone HTML remains the offline game; users do not need React installed.

## Current candidate

- Playable SHA-256: `caaede05927a3371c031db926b49b90a44569ea9d3ce1e7913cd17472e2fb7ae`.
- Presentation change: [a1c20e8](https://github.com/cpuhater1234/global-champions-cricket/commit/a1c20e8113f1ec33ce5b7f9b6acf0b5236e3ef71), narrow scorebook Extras and Did not bat layout.
- Test-only change: [e2d6e13](https://github.com/cpuhater1234/global-champions-cricket/commit/e2d6e13bd39a6b0b60678a49a9462a1c1f1c77c1), native disclosure visibility synchronization.

### Certification evidence

- [46575060474](https://github.com/cpuhater1234/global-champions-cricket/actions/runs/46575060474): previous imported build, Chromium and Firefox full career and native save passed; WebKit save passed but scorebook layout failed at 320px.
- [46576209050](https://github.com/cpuhater1234/global-champions-cricket/actions/runs/46576209050): current playable rebuilt and fingerprint verified by all browsers. Chromium full-career and save steps passed, although its job was subsequently cancelled by a superseding run. Firefox full-career step was cancelled; save passed. WebKit save passed; full journey stopped at an earlier guide-disclosure visibility assertion, before reaching scorebook.
- [46576519231](https://github.com/cpuhater1234/global-champions-cricket/actions/runs/46576519231): current test suite, queued at this checkpoint. Consult its actual results before declaring certification.

No complete cross-browser certification exists yet for the current playable. The historical entries in `v9/README.md`, `v9/MIGRATION.md` and `v9/ACCEPTANCE.md` describe their own earlier checkpoints; they are not the current build's acceptance status. Use the pinned fingerprint and workflow evidence above for current status.

## Design and development rules

Depth behind the scenes; simplicity on screen; uncertainty in outcomes. Protect simulation, career randomisation, save compatibility, historical data and the sporting visual identity. Show actual achievements and essential decision information, not predictive trade outcomes or excess analytics. Consolidate existing CSS ownership and shared React components rather than accumulating overrides. Require measurable improvements, responsive inspection and regression evidence for changes.

GitHub Actions automatically rebuilds and tests changes under `v9/`. Keep game changes small and separately reviewable; avoid superseding an active certification run without a material reason. The release gates are an exact reproducible build, full 19-season journeys, native save recovery, responsive and visual acceptance, and no unresolved cross-browser defects.

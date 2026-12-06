# Ordered React presentation source

This is a byte-preserving first-stage refactor of the former `draft.jsx`. The 15 source fragments are assembled in the order in `manifest.json`, then compiled in the existing shared scope with the pinned offline React runtime. These are component ownership groups, not independently imported ES modules. Do not reorder them or introduce imports or exports without a deliberate compiler migration.

From `v9/`, install TypeScript 5.8.3 in the Node module search path (for example, `npm install --no-save --package-lock=false typescript@5.8.3`). Then:

```bash
node compile_offline.cjs
python build.py GCC_v9.html
sha256sum --check playable.sha256
```

Alternatively use `python build.py GCC_v9.html --compile-react`. The default Python build continues to consume the checked-in compiled bundle; this preserves the offline build without npm. TypeScript 5.8.3 and the runtime fingerprint are enforced for compilation. All playable-affecting changes must regenerate the compiled bundle and update the playable fingerprint in the same commit.

## Verified prototype

The original ordered JSX reconstructed byte for byte (SHA-256 `256fcf98415e863558d9b398273604e80103feb2cc0238bbb05b94c57ed54873`). Local TypeScript compilation reproduced the existing bundle (SHA-256 `febeefab147321cea6acdbd7b54ee8f6e5718ad695437c095c10801d2f231f49`), and both build modes reproduced the exact playable (SHA-256 `caaede05927a3371c031db926b49b90a44569ea9d3ce1e7913cd17472e2fb7ae`). No game logic, CSS, React runtime, or visual changes. The release branch remains the source of truth until this refactor is explicitly integrated and verified; cross-browser certification is tracked separately.

# GCC v9 weather development handoff

Updated 2026-12-03. This file is a resumable development record, not a release certification.

## Source of truth

- Experimental branch: `work/v9-weather-next`
- Primary development branch: `work/v9-react`
- Weather source checkpoint: `8169c59218f55d82c81099e45282d1e6524a4f60`
- Primary base at recovery: `32588afba4390ce75c462044088d66258241aa6e`
- At recovery the experimental branch was 61 commits ahead, zero behind.
- Preserve the v117 baseline. Do not promote pilots or merge the weather branch until the acceptance gates are met.

## Most recent native round regression

Committed runner: `v9/research/check-resolved-native-round-routing.cjs`
Runner blob: `ff199091faae94ba09ea493606ab49a5669e1341`
Build blob: `a744f1a33480131d6cee07611895fa0546ef222d`
Transaction blob: `52ac503b097739d706209c56827fee0d223e4e38`

Previous conversation reported 1,284/1,284 assertions, 16 league seasons, 224 rounds, 896 fixtures (728 ordinary, 108 rain-adjusted, 60 washouts), 12/12 failed-round rollbacks and 12/12 successful retries. These are carried-forward reported results, not independently reproduced in the recovery session. The runner and source blob identifiers were verified through GitHub. No raw execution output was available here.

Scope: original playNextRound function, build replacement, outcome ladder, four user/CPU pilot configurations and controlled match/weather dependencies. This is not real delivery-engine, browser, save-codec or 19-season certification.

## Next executable checkpoint

From the repository root at the pinned source revision:

```sh
node v9/research/check-resolved-native-round-routing.cjs
```

Save its actual JSON output with source commit and runtime versions before labeling it reproduced. Then build two independent copies per configuration, compare SHA-256 within each configuration, and use distinct output files:

```sh
python3 v9/build.py /tmp/gcc-normal.html
python3 v9/build.py /tmp/gcc-shadow.html --rain-shadow
python3 v9/build.py /tmp/gcc-user.html --rain-shadow --rain-user-pilot
python3 v9/build.py /tmp/gcc-cpu.html --rain-shadow --rain-cpu-pilot
python3 v9/build.py /tmp/gcc-both.html --rain-shadow --rain-user-pilot --rain-cpu-pilot
```

Inspect build prerequisites and existing certification scripts before running; the commands reflect the verified build flags, not executed builds.

## Release gates (open)

1. Reproduce native routing report at the pinned source and preserve raw output.
2. Verify exact normal build parity with primary branch where expected, shadow non-interference, isolated pilot modes and distinct save namespaces.
3. Run actual browser fixtures covering pre-toss washout, ordinary and shortened play, mid-match interruptions, applicable target recalculation, tie/no-result, match records, ladder and NRR, playback and native save/reload.
4. Exercise rollback/retry with actual engine mutations and fault injection across all fixture positions; the existing controlled regression injects a third-fixture failure and disables washouts in the failing attempt.
5. Complete 19-season careers with real engine across Chromium, Firefox and WebKit, including an independent additional seed. Check all annual/offseason transitions and legacy saves.
6. Review desktop/mobile presentation, cricket terminology, accessible controls, no fabricated scorebook, correct result/points/NRR handling, and verify no regressions. Do not describe Standard D/L as official DLS.
7. Record reproducible playable fingerprints, exact test evidence and remaining defects; only then consider promotion with the primary branch protected.

GitHub Actions was previously reported blocked by billing/spending limits; local verification is the fallback. This recovery environment has connector read access but no direct GitHub network access or checked-out source archive, so no new native/browser execution or playable was produced.

## Continuing in a fresh conversation

Open this file on the experimental branch; fetch the current head and any newer evidence, then execute the first unfinished gate. Commit actual evidence and update this handoff at each meaningful checkpoint. Avoid claiming work completed on the basis of a prior chat summary alone.

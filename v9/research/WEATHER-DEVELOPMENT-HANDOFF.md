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

Previous conversation reported 1,284/1,284 assertions, 16 league seasons, 224 rounds, 896 fixtures (728 ordinary, 108 rain-adjusted, 60 washouts), 12/12 failed-round rollbacks and 12/12 successful retries. These results were subsequently independently reproduced exactly using the committed runner and CRC-verified archive engine extracted through the GitHub connector. The Node filesystem/Python ZIP-loading wrapper alone was replaced with an equivalent in-memory loader; the verify function and all input code were unchanged. See `resolved-native-round-routing-source-evidence.json` for exact input blobs and reports.

The runner was then expanded and committed at `7d6b9efcde1f37f005984a6adbd178cc32129103`: 1,560 assertions, 48/48 rollbacks, 48/48 successful retries across all four fixture positions, all enabled pilot combinations and four seeds. An initial failing expansion exposed missing user-pilot failure injection in the test harness; corrected the harness and reran successfully. No gameplay source was altered.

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

## Compiled build checkpoint

Source: `84bc4528777e08e81dee008df2f77442359428ce`. Primary comparison: `32588afba4390ce75c462044088d66258241aa6e`. Reconstructed the build inputs from a prior workspace and GitHub, checking the archive, offline React bundle, stylesheet/runtime owners and recovered build dependencies against repository Git blob IDs. Used Python 3.12.16 and Node 24.22.3. Ran the committed Node regression directly from disk: 1,560 checks, 16 seasons, 224 rounds, 896 fixtures (728 ordinary, 108 rain-adjusted, 60 washouts), 48 rollbacks and 48 retries.

Two separate Python invocations per configuration produced byte-identical HTML. The primary normal build and weather normal build also compared byte-for-byte. Each output contains 22 script blocks, all parsed successfully by Node's vm.Script.

| Configuration | SHA-256 |
| --- | --- |
| normal | `b265070ef33f734ea8a5ae6c7dded4df289b165f50d6249e8bbcc1528022b693` |
| shadow | `cb6c54848f85aaa0a3bb605f304a2eef2edb547d3ced60561856b9301eb443d8` |
| user | `f147f161a685cc92df36e51f1fef7fda7ecb19baca0d6bc43a90e366fc15411c` |
| cpu | `91ec8fdf18ae1818a329a988a2a1d493c0c22942ec0f61c771eb97b0ed3364c1` |
| both | `66f94ea00639041fad47e28a59b66fc3b1d7723ab96e0ab825fea5710e3cf704` |

Static storage key inspection: normal and shadow use standard keys. User, CPU and combined pilots all share the `-rain-pilot` namespace, isolated from standard keys. Use separate browser contexts or profiles for each pilot configuration while testing to avoid carryover. Native save and reload are still unverified on these builds.

Browser execution is still open. The local Chromium launcher points to a missing executable, and Playwright's Chromium download returned HTTP 403. Resume with an available Playwright browser installation and the build commands above. First compare normal and shadow from the same seed, then exercise actual weather commits and save/reload in both pilot paths before the full career runs.

## Browser weather checkpoint

The browser runtime blocker was resolved using Debian Chromium headless shell and Playwright Firefox and WebKit. WebKit also needed GTK 4, Graphene, Cairo script interpreter and LZO extracted from Debian packages into a local library directory. See `weather-browser-evidence.json` for the exact playable hashes, browser versions, per-season archives and rollback reports.

- Chromium completed a targeted 14-round season in all five modes (world seed 101, weather seed 168). Normal and shadow recorded identical per-round user results and ladder states. Shadow surfaced two previews without committing either. User-only and CPU-only each committed one fixture through their own route, and combined mode committed one through each route.
- Chromium, Firefox and WebKit each recovered the round-five no-result during its mid-match playback and again after the result screen, using browser-native storage in isolated contexts.
- Combined mode finished 19 seasons and reached Legacy on Chromium, Firefox and WebKit. Chromium also finished with a second world and weather seed. All 76 season records reconciled to 14 fixtures each.
- The Chromium native round handler rolled back after the fourth fixture policy call threw, with earlier real-engine mutations observed. Retrying committed exactly one round. The same test passed with an earlier pre-toss washout.

Next: targeted completed and curtailed chases with independent Standard D/L target, points and NRR reconciliation. Expand actual-engine fault injection across the remaining fixture positions. Finish the desktop/mobile cricket and accessibility review before promotion.

## Adjudication and browser regression checkpoint

- Independently recalculated resources, target, par, margin, points and net run rate from the combined pilot's browser records using `verify-browser-weather-adjudication.py` and the pinned Standard Edition resource candidate. Chromium, Firefox and WebKit produced byte-identical captures of the same 24 fixtures. Each browser had nine completed chases, six rain-stopped chases with results, nine no-results, and one tie among the 15 decided fixtures. All 144 captured ladder updates reconciled. The existing independent Node fixture suite also passed 2,567 cases. These checks use the pinned resource candidate and do not certify official DLS.
- Real-engine rollback and retry passed at all four fixture positions in Chromium. The fourth-position test with an earlier pre-toss washout also passed.
- Chromium resumed a standard round-one save in shadow mode, preserved it after opening combined mode at the same origin, and resumed it again in normal mode. The combined pilot could not see that standard save. Historical saves from older builds still need a compatibility pass.
- Rain playback and no-result screens had no horizontal overflow at 320, 390, 768 and 1,440 px in Chromium, Firefox and WebKit (24 checks). The full visual, cricket terminology and accessibility review remains open.
- See `weather-adjudication-browser-evidence.json` for fixture results, capture fingerprints and test reports.

## Weather presentation and historical saves checkpoint

Broadcast presentation was revised at `0c188e0b7fb4e2e933353dda90af1a1fcaef87a8`. Ordinary frames identify the batting side, actual weather frames carry the interruption label, and the playback heading is the single polite live region. All-out scores use cricket notation. The Node presentation test now renders the production innings card from the offline bundle.

- The reviewed combined build reproduced byte-for-byte at SHA-256 `97ed7fe504b5687cda13992ac0e594ac2b0083f1008f38754ef33eb59d00935e`. Normal mode matched the previous normal build exactly. The reviewed build completed a full Chromium career, and 1,560 native checks, 14 broadcast assertions and 12 presentation assertions passed.
- Real rain playback, interruption, result and scorebook rendered without horizontal overflow at 320, 390, 768 and 1,440 px across Chromium, Firefox and WebKit (48 checks). Keyboard checks covered pause, speed, opening and closing the scorebook, and restored focus. The mobile interruption and mobile/desktop result were also visually reviewed.
- Round-one saves created by two archived v9 playables resumed through normal and shadow modes in the three browsers, with complete captured result and ladder state preserved. At the same origin, combined mode could not see the standard save. These are six early-career compatibility checks. Historical late-career and v7.2 migration remain outside this verification.
- See `weather-presentation-review-evidence.json` for the captured measurements, save fingerprints and career output.

Next: check an archived late-career save with season history and validate v7.2 migration from a genuine fixture if available. Extend the visual and accessibility audit to decisive revised-target results, weather history and league navigation, including screen-reader operation. The reviewed pilot remains experimental.

## Decisive rain results and late-career saves

The revised target or par now appears before the scorecards. Each club header uses its configured text colour and league points sit inside the padded innings panel. The combined build reproduced at SHA-256 `5ffb8d41952b936666413bf37d482ed60c558b72ec3a6f09cabf357a7d422ccc`. All 13 presentation assertions passed and the Node harness exits normally.

- Chromium, Firefox and WebKit agreed on the 2014 decisive result. Brisbane Heat won by two wickets, the revised target was 87 and the scorebook retained 103 and 97 as the actual innings totals. No horizontal overflow at 320, 390, 768 or 1,440 px. Both club headers measured above 5:1 and the scorebook and archive dialogs supported keyboard opening, Escape and focus restoration.
- Chromium also passed the 2019 rain tie. The result displays par 109, retains the actual scores of 200 and 109, and uses “Match tied”.
- An archived v9 game was played to the start of 2026, then resumed in current shadow and normal mode in all three browsers. The test compared 18 season records, archived years, squads, XI and ladder. WebKit initially failed to complete the archived build's autosave on two runs. A subsequent run passed, as did separate WebKit reloads of the current standard and combined builds in 2026. The intermittent archived-build failure is not diagnosed.
- The v7.2.16 checkpoint is present on GitHub, but its declared playable path returned 404. Migration from a genuine v7.2 save remains unverified. Hands-on screen-reader checks and final promotion remain open.

See `weather-late-save-and-result-evidence.json` for the recorded measurements and outcomes.

## Genuine v7.2 migration and accessibility trees

Recovered the authentic v7.2.0 launcher architecture playable from `work/v7.3-game-experience`. The local bytes matched Git blob `9bb6efa236b4418319549589b7e451a6fce83fbd`. This is the original game build, with no edits to its save format or state writer.

- Chromium, Firefox and WebKit each created two genuine v7.2.0 saves in native storage. One save was taken after club selection and the other after completing the draft and playing round one. Current normal v9 opened them via Continue, wrote a current-key save and reopened it successfully. The club, league order, rosters, round and result were checked where applicable.
- The three browser accessibility trees expose the decisive result heading, revised target ahead of the scores, the named scorecard dialog, all four batting and bowling tables with accurate team labels, and column headers in the club archive. Opening and dismissing the dialogs by keyboard still restored focus. Screen-reader speech output has not been tested.
- Evidence: `weather-legacy-and-accessibility-tree-evidence.json`. The v7.2.16 artifact remains unavailable, and the intermittent archived-build WebKit autosave failure remains undiagnosed. Current-build WebKit late-career save and reload previously passed.

## Release gates

1. COMPLETE: reproduce native routing report at pinned source and record output; expanded all-position controlled failure regression passed. See evidence JSON.
2. PARTIAL: build reproducibility, exact normal parity and static pilot-versus-standard save key isolation verified. Browser shadow non-interference, pilot routing isolation and durable save behaviour remain open.
3. PARTIAL: cross-browser committed rain playback and native reload passed for a mid-match no-result. Expand targeted browser fixtures covering pre-toss washout, ordinary and shortened play, mid-match interruptions, applicable target recalculation, tie/no-result, match records, ladder and NRR, playback and native save/reload.
4. COMPLETE for the combined Chromium pilot: real-engine rollback/retry passed at all four fixture positions, plus a fourth-position failure after a washout.
5. Full combined-mode career runs passed across Chromium, Firefox and WebKit, including an independent Chromium seed. Legacy save compatibility remains open.
6. Review desktop/mobile presentation, cricket terminology, accessible controls, no fabricated scorebook, correct result/points/NRR handling, and verify no regressions. Do not describe Standard D/L as official DLS.
7. Record reproducible playable fingerprints, exact test evidence and remaining defects; only then consider promotion with the primary branch protected.

GitHub Actions was previously reported blocked by billing/spending limits; local verification is the fallback. Direct Git clone failed DNS resolution in this execution environment. The archive was recovered through GitHub connector and native routing logic was executed in-memory in V8; no compiled playable or browser execution was produced. Next gate is build parity and actual compiled browser certification.

## Continuing in a fresh conversation

Open this file on the experimental branch; fetch the current head and any newer evidence, then execute the first unfinished gate. Commit actual evidence and update this handoff at each meaningful checkpoint. Avoid claiming work completed on the basis of a prior chat summary alone.

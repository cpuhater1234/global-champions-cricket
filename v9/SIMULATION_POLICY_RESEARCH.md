# Simulation policy sensitivity: preliminary paired investigation

Baseline: playable SHA-256 49afe02b26248200b7f3a2189707b9b98b814140013564303b719837ef3ba4ea.

## Opening-season cohort, interim 12/16

GitHub Actions run 46809928282, completed shards 0, 1 and 3. All three repeat files are byte-identical to their matching seed files. The fourth shard is still outstanding; exclude it until observed. 672 league matches, 336 detailed user-match innings. The user-involved innings average 169.4018 runs; CPU-only innings average 154.5327, derived by subtracting detailed user-match runs from league aggregate totals. The league average is 158.25. Ten of twelve season-level gaps are positive. First-innings mean in user matches 175.66, range 71–283. Chase wins 103/168 (including tie-break winners). Mean wickets lost 5.56; detailed actual runs per over 9.04. These are descriptive statistics, not a calibrated T20 target.

## Selection-policy intervention

Use the exact same certified playable, seed, club-selection index and initial draft policy; call the game's own selectRecommendedXI before lodging the XI. Preserve the first-fit injury repair procedure in both policies. The four local Chromium runs completed and matched the starting club and post-draft engine seed in the original GitHub dataset. Cases were selected after inspecting the interim cohort, so this is an exploratory, nonrandom pilot and not a confirmatory test.

| Seed | Index | Club | First available wins | Recommended wins | First available gap | Recommended gap |
|---:|---:|---|---:|---:|---:|---:|
| 101 | 0 | MI | 1 | 6 | 28.38 | -6.40 |
| 505 | 4 | SRH | 10 | 11 | 23.79 | 7.15 |
| 808 | 7 | PBKS | 10 | 10 | -29.81 | -8.10 |
| 909 | 0 | KKR | 8 | 9 | 37.76 | 2.13 |
| Mean | | | 7.25 | 9.00 | 15.03 | -1.30 |

Gap = mean runs per innings in user-involved matches minus mean runs per innings in CPU-only matches, within each season. Opponent innings in user games averaged 174.64 under first available versus 152.68 under recommended selection. User innings averaged 169.09 versus 163.98. Different lineups change match paths, subsequent RNG consumption, and season evolution; equal starting seeds do not guarantee common random numbers after treatment. Draft identity and starting engine seed match, but a matched random-number match-level experiment is still necessary to isolate engine asymmetry. No balance change is justified at this stage.

## Code inspection

Both CPU and user fixtures call simulateMatch -> simulateInningsPair -> innings -> GCC8_DELIVERY.play. However, the player-controlled XI and batting order are explicit choices; CPU selection uses cached XI or bestXI. The user profile derives from selectedBattingOrder and CPU order sorts preferred slot then batting. Captaincy adjustments are explicitly user-specific, including the default matchup plan. A selection-policy comparison alone cannot establish the fairness of these structural differences.

## Next confirmatory study

Predefine the entire seed cohort, compare first-available and recommended selection in all seeds, report season-paired differences and uncertainty, then run controlled matched-XI/order/ground/seed fixtures with user-versus-CPU roles swapped. Separate innings order, batting and bowling tactics, roster policy, and simulation asymmetry. Instrument league-wide scorebook telemetry if needed. Do not treat a vanishing aggregate difference as proof of realism.

## Fresh-seed paired cohort (prespecified before execution)

Sixteen new career-start seeds 2001 + 101*i, i=0..15; club-selection index i mod 8. None are in the original 101-multiple cohort. Two opening seasons per seed, first-available XI versus the game's recommended initial XI. Same initial drafted league rosters, pre-intervention XI, club and internal seed must match exactly or analysis fails. Primary outcome: difference in user-club league wins. Secondary outcomes: user/CPU-only innings score gap, user/opponent scoring and wickets. Report all pairs, changes in both directions, and descriptive stratified paired bootstrap intervals; no exclusion of unfavorable cases. No balance threshold or realism claim is assigned. This assesses a specific selection intervention rather than the causal effect of user/CPU role itself. Both groups retain first-fit injury repair. The preselected index schedule balances selection positions, not necessarily club identities. The research branch preserves the certified playable fingerprint.

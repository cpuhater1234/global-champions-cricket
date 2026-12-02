# GCC v9 simulation research

## Scope and reproducibility

This branch contains test instrumentation only. It does not change the simulation, selection, career progression or the certified playable. Opening-season research controls the actual clock-derived career seed at world creation, restores the clock immediately, verifies the weather seed, and retains the advancing internal PRNG state. A local repeated seed-101 run returned a byte-identical JSON dataset. The original attempt at controlling Math.random alone was not reproducible because resetState uses Date.now. Existing functional endurance certification still demonstrates completed runs, but its nominal seed labels are not evidence of exact statistical replay.

## Initial pilot

Certified playable SHA-256: 49afe02b26248200b7f3a2189707b9b98b814140013564303b719837ef3ba4ea

Four separate opening seasons, seeds 101, 202, 303, 404, club indices 0, 1, 2, 3 respectively. The local Chromium pilot completed 224 league matches, 448 league innings and 56 detailed user-club matches. The repeated seed is excluded from these counts. Each season passed match-count, standings and runs-for/runs-against reconciliation. League aggregate score 160.42; NRR-adjusted runs per over 8.33. User-match first-innings mean 184.02, median 185.5, range 110–283. Chase wins 34/56; all user-match innings mean wickets lost 5.13.

These are descriptive pilot estimates. The league aggregate mixes first innings, completed chases and shortened chases. Detailed results are available only for the user-club matches; CPU-versus-CPU aggregate scores cannot supply league-wide wicket or score distributions. The first-available player policy is not optimal or representative of human play. Results are not evidence that the game is realistically balanced.

## Research gate

The first GitHub cohort repeats the pilot seeds and adds twelve preselected seeds, using all eight club indices. It captures league aggregate and detailed user-match innings plus player-season statistics. It verifies a repeat seed within each shard. Expand to distinct age cohorts and complete 19-season careers; collect player ratings, development, injuries, retirement, club parity and distribution of titles. Add controlled paired tactical and selection experiments and historically appropriate independent T20 benchmarks. Pre-register analysis and tolerances, report uncertainty by career rather than assuming matches independent, and withhold balance changes until the evidence supports them. No human approval or realism score is implied.

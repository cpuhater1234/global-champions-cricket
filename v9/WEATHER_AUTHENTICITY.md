# Weather and cricket authenticity programme

This branch adds isolated rules and terminology improvements. It does not enable rain in careers or change weather coefficients.

Sources:
- ICC methodology and edition distinction: https://www.icc-cricket.com/about/cricket/rules-and-regulations/duckworth-lewis-stern
- Published Standard Edition: https://images.icc-cricket.com/image/upload/prd/orlbya4cqyhqaceje3b2.pdf
- 2002 standard table (only selected factual reference points in tests): https://images.icc-cricket.com/image/upload/prd/g9vlypi15msmrfnhucyx.pdf
- Playing conditions: https://www.icc-cricket.com/about/cricket/rules-and-regulations/playing-conditions
- NRR: https://www.icc-cricket.com/news/official-explanation-of-which-teams-progress-in-the-event-of-more-than-two-sides-being-level-on-points
- Bowling quotas: https://www.icc-cricket.com/news/mens-t20i-match-clause-13-innings

Professional DLS and published Standard Edition are distinct. The research module requires a verified resource lookup, refuses missing data and does not claim professional DLS. A complete lawful ball-by-ball resource provider and independent reference cases are release blockers. GCC is a fictional league; decide era-specific rules, finals minimum overs, reserve days and tied-match fallbacks. The five-over and configurable finals thresholds are research defaults.

Implemented: resource-loss ledger, standard target arithmetic, par adjudication, minimum-over and early-completion exceptions, league points, adjusted NRR, maximum bowler overs. 25 local checks pass. Above par before the minimum is not a completed chase. Reduced-overs bowling allocation, restrictions and Power Surge remain open.

Terminology: Normal conditions, Under the roof, explicit chemistry, specific weak-phase descriptions, No current concerns. Internal codes unchanged. Live catalogue 36 clubs, not the original 20. Local Chromium verified 10,944 club/year/round weather outcomes with unchanged modifiers and identical seeded first-round delivery sequence and RNG. Preview tested at 320/390/768/1440. CI candidate pending.

## Integration gates
1. Research season/venue-specific climate for all 36 clubs. Climatology is not washout probability. Explicit scheduling, temperature, humidity/dew, wind, rain, drainage, start times, roof and match-event calibration.
2. Deterministic forecasts, rain start/stop and interruption histories; no dry-match RNG changes. Save/reload stability.
3. Refactor actual deliveries at legal-ball boundaries. Replan bowling allocation, fielding restrictions, Power Surge and target. Never simulate full match then discard deliveries.
4. Explicit result status, nullable winner; audit all consumers: CPU/user, ladder, NRR, form, milestones, injuries and promises, stats, finals, archives, save import/export. No-result cannot become loss; no fabricated scorebook. Super Over excluded from regulation NRR.
5. Visually distinct forecast, covers on/off, delay, revised allocation and target/par, scorecard and result. Clean cricket language, mobile/desktop review; no decorative dashboard clutter.
6. Preset dry, roof, delayed start, first-innings rain, shortened chase, early/late abandonment, ties, repeated interruptions, reserve day and Super Over fixtures. Full career/browser/save certification and population calibration.

## Wider cricket audit
Already present: Super Overs, no-balls, wides, free hits, run-outs, Power Surge, player fitness and selection. Audit strike rotation and dismissal legality, repeat ties and weather contingencies, dew/day-night, pitch evolution, captain-led bowling plans, reduced quotas, injuries/retired hurt/concussion replacements and scorekeeping. Decide competition-specific and historical rules deliberately. Power Surge is already a deliberate fictional league rule. Consider DRS/substitutions only when they add meaningful decisions; do not implement novelty for its own sake. First-time players must understand labels, and visual reviews must cover the entire match experience. This backlog is not a claim each item is missing.

## Shortened-innings delivery checkpoint

The prior weather-terminology candidate (060c9176f9a275e82a7a4e5c184d6172ae311ee5) passed all five jobs in Actions 46823360054 and has been promoted to work/v9-react.

Research-only opt-in context.inningsOvers (5–20) is implemented in the actual delivery engine. Shortened innings stop causally at their allocated ball limit, all-out or chase completion. Revised bowling quotas enforce the limited number of additional overs, not just a rounded-up cap for every bowler. Powerplay/Power Surge allocations follow the 2024/25 BBL reduced-overs table: https://resources.cricket-australia.pulselive.com/cricket-australia/document/2024/11/21/31e47da0-e8a1-49cf-aec4-18462885881c/2024-25-BBL-Playing-Conditions-FINAL.pdf (clause 28.7.4). This is a proposed fictional GCC rule consistent with the existing 4+2 format, not a claim that it applied in 2008. Bowling quotas reference ICC clause 13.9. For shorter innings the death phase is the final rounded quarter, a research modelling choice not an official playing condition. Rate and hazard inputs still derive from the existing 20-over estimator; statistical calibration is outstanding.

Local Node fixtures: 2,700 shortened innings across all 15 allocations, 60 seeds and three chase/first-innings cases; 1,054 reached the full shortened allocation. 180 full-length replays exactly matched all result data and final RNG. Tests reconcile legal balls, runs, wickets, batting and bowling totals, bowler quotas, extra-over counts, nonconsecutive bowlers, and restriction phase membership. These are controlled synthetic XI fixtures exercising the real compiled engine, not full real-player careers.

Career calls still use 20 overs. Save validation still intentionally rejects shortened match records until the result schema is integrated. This does not support a reduction after an innings has begun, revised D/L targets from a complete resource provider, result/NRR accounting, weather generation, reserve days, or the associated interface. Those remain separate release gates. No claim of live rain functionality.

## Mid-innings rain event checkpoint

Research-only context.rainEvents accepts a strictly increasing array of legal-ball boundaries, each with an elapsed duration and resume or stop action. No new RNG draws are consumed. A delay before the first ball is possible; a terminal event before the first ball does not mark openers as having batted or allocate a bowler. At a mid-over delay the same bowler and batter state continue with the same quota, free-hit state, strike and ball number. A stopped innings contains only deliveries actually generated, with the recorded score and interruption index, and no false ordinary innings-end notice. Events after a naturally completed innings are ignored. The new notices use plain cricket terms. See ICC clause 17.7.2 on completing an interrupted over: https://www.icc-cricket.com/news/mens-t20i-match-clause-17-the-over

Actual compiled delivery-engine local Node tests: 720 exact dry replays, 720 completed resumed innings (including multiple interruptions), 4,072 terminal stoppages, of which 2,140 mid-over and 720 before the first ball. 248 unreached events ignored, 11 malformed schedules rejected. Every completed resumed inning matches the original simulation and RNG after excluding the new rain metadata/notices. Every stopped inning matches the exact prefix of the original delivery sequence, reconciles scorecard totals and records the correct ball boundary. Synthetic XI fixtures, five allocations, 48 seeds, three first-innings/chase scenarios. Candidate SHA-256 e594485316d15885b7603bb7cfc06c03488c7a2ed1c4035fdc48bad8fbc5dc40.

This is not a live washout result, DLS or a shortened resumption. Rain events currently resume without lost overs or terminate; they cannot revise the allocation or target. A legal-ball boundary does not model delays after an illegal delivery independently. The fixture clock is scripted, not geographic weather. Match-result accounting, save schema, proper revised bowling/fielding restrictions following interruption, complete verified resources, official target adjudication and presentation remain open. No normal career invokes rainEvents. No gameplay balancing changes. The parent shortened-innings canonical job passed, its browser careers are still outstanding.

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

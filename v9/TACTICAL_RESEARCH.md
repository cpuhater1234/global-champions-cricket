# Tactical research gate

Baseline: certified keeper-clarity playable at 28c56020567e666c93259abe970ed20b6e22c046, SHA-256 fdd356e90abaa790985ba11eadb0b5d7ae48c5025da6d68c34741c9b65de923d. No engine, rating or presentation code changed.

## Source review

All three phase selectors map to a plan with batting and bowling effects. The user preview labels do not explain this. The innings estimator combines phase-specific wicket modifiers into an innings-wide expected-wickets value; the delivery engine derives per-ball wicket hazard from that value. The bowling planner and estimate use six new-ball overs, whereas actual deliveries use four opening powerplay overs and an automatic two-over Power Surge. The delivery engine assigns later surge balls to the powerplay score ledger, but uses the calendar-phase scoring baseline and its own surge bowler selection. These are important distinctions to evaluate, not automatic proof of a balance bug.

## Local exploratory pilot

Seed 2501, club-selection index 0, RCB versus LAN, RCB batting first, identical drafted squads, recommended XI, batting order and pre-match seed across all four probes. Chromium completed the actual first round in each test with no runtime errors. Match-up: RCB 129/9, LAN 130/3. Control: RCB 124/9, LAN 127/2. Attack: RCB 132/9, LAN 135/0. Powerplay-only attack: RCB 129/9, LAN 133/0. LAN won all four. The first-innings expected totals were 110, 100, 116 and 112 respectively. This establishes that tactical inputs reach the engine, not that any plan is strategically dominant.

## Prespecified fresh cohort

16 new seeds (7101 + 101*i, i=0..15), all eight club-selection indices twice. Fix the user's toss decision to bat in the first eight cases and field in the second eight. Each case runs four policies: match-ups in all phases, control in all phases, attack in all phases, attack in the powerplay only with match-ups elsewhere. Require identical initial teams, XI, order, fixture and internal seed within each matched case. Record actual innings and calendar-phase deliveries as well as the estimator and bowling plan; reconcile scoring and legal-ball totals. Primary descriptive outcome is user win frequency; secondary outcomes include runs, rates, wickets, estimate deltas and paired uncertainty. All outcomes retained. This is an isolated opening-match research cohort, not full-career or human usability evidence. The instrumented field-first path and GitHub analysis are not yet verified at the time of this commit.

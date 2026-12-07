// Starts at the 2009 XI after the interactive release journey.
(year) => {
  const X = GCC8, G = X.G, s = G.state;
  const stage = document.querySelector('#g8stage');
  const view = () => stage.dataset.view;
  const go = (action, ...args) => {
    if (!X.dispatch(action, args)) throw Error(action + ': ' + document.querySelector('#g8feedback').textContent);
  };
  const check = (ok, message) => {
    if (!ok) throw Error(year + ': ' + message + ' (view ' + view() + ', round ' + s.round + ')');
  };
  function checkOwnership() {
    check(stage.dataset.v9Owner === 'react', 'persistent React stage');
    check([...stage.querySelectorAll('[data-action], [data-input]')].every(node =>
      Object.keys(node).some(key => key.startsWith('__reactFiber$'))), 'stage controls owned by React');
  }
  function selectXI() {
    if (!X.read.xiProblem()) return;
    const fit = player => s.dynasty.injuries[player.id]?.status !== 'OUT';
    const needsSpecialist = X.roster().some(X.R.isKeeper);
    let eligible = X.roster().filter(fit);
    if ((needsSpecialist && !eligible.some(X.R.isKeeper)) || eligible.length < 11) {
      for (const player of X.roster().filter(player => !fit(player))) {
        const replacement = X.read.replacements(player.id).map(G.byId).find(candidate =>
          candidate && (!X.R.isKeeper(player) || X.R.isKeeper(candidate)));
        if (replacement) X.D.signReplacement(player.id, replacement.id);
      }
      eligible = X.roster().filter(fit);
    }
    const keeper = eligible.find(X.R.isKeeper);
    check(eligible.length >= 11 && (!needsSpecialist || keeper), 'eligible XI available');
    // The match engine assigns an emergency keeper when the roster has no specialist.
    const ordered = keeper ? [keeper, ...eligible.filter(player => player !== keeper)] : eligible;
    const ids = ordered.slice(0, 11).map(player => player.id);
    for (const id of s.xi.slice()) if (!ids.includes(id)) G.toggleXI(id);
    for (const id of ids) if (!s.xi.includes(id)) G.toggleXI(id);
    check(!X.read.xiProblem(), 'valid XI');
  }
  function playFinal() {
    go('simulateFinals');
    if (document.querySelector('#g8dialog[open] [data-action=tossBat]')) go('tossBat');
    if (view() === 'matchReveal') go('matchSkip');
    check(view() === 'finals', 'returned to finals after playback');
  }
  check(s.year === year && view() === 'team', 'start at next XI');
  checkOwnership();
  selectXI();
  go('lodge');
  for (let round = 1; round <= 14; round++) {
    selectXI();
    G.playNextRound(false, false);
    check(s.round === round && s.results.length === round, 'regular-season result');
  }
  X.render(false);
  check(view() === 'season' && stage.querySelector('[data-v9-league-complete]'), 'React League Complete');
  checkOwnership();
  selectXI();
  go('postSeason');
  if (view() === 'finals') {
    playFinal();
    go('advanceFinals');
    selectXI();
    playFinal();
    go('review');
  }
  check(view() === 'review' && stage.querySelector('[data-v9-season-review=react]'), 'React season review');
  check(s.dynasty.archivedYears[year], 'season archived');
  checkOwnership();
  if (year === 2026) {
    go('finishCareer');
    check(view() === 'legacy' && stage.querySelector('[data-v9-legacy=react]'), 'live React Legacy');
    check(s.dynasty.history.length === 19, 'nineteen archived seasons');
    return;
  }
  go('offseason');
  if (X.roster().length === 15) {
    go('keepSquad');
  } else {
    go('annualDraw');
    go('revealAll');
    go('annualDraft');
    for (let count = 0; view() === 'dynasty' && s.dynasty.offseason?.phase === 'draft' && count < 15; count++) {
      go('skipPick');
      if (view() !== 'dynasty' || s.dynasty.offseason?.phase !== 'draft') break;
      const free = X.read.freeAgents().map(G.byId).filter(Boolean);
      const pick = X.roster().filter(X.R.isKeeper).length < 2 ? free.find(X.R.isKeeper) || free[0] : free[0];
      check(pick, 'draft candidate');
      go('draftPlayer', pick.id);
    }
    if (s.dynasty.offseason?.phase === 'cuts') go('lodgeList');
    if (s.dynasty.offseason?.phase === 'ready') go('annualTeam');
  }
  check(view() === 'team' && X.roster().length === 15, 'next season roster and XI');
}

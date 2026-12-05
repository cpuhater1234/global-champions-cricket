const leagueFormat = ['8 CLUBS','15-PLAYER DRAFT','19 SEASONS'];

function TitleScreen({saved, resumeNote, colour, ink, stadium, icon}) {
  return <section className="g8hero" data-v9-title="react">
    <div className="g8welcomepanel">
      <span className="g8gccsignature" aria-hidden="true">GCC</span>
      <span className="g8panelart" aria-hidden="true" dangerouslySetInnerHTML={{__html:icon}}/>
      <span className="g8eyebrow">Build a T20 dynasty · 2008–2026</span>
      <h1 className="gccBrandTitle">
        <button type="button" id="gccTitleCrestStart" className="gccBrandStart gccShellControl" aria-haspopup={saved ? 'dialog' : undefined} aria-expanded={saved ? false : undefined} data-action="play" data-args="[]"
          aria-label="Start a Global Champions Cricket career">
          <svg className="gccBrandHero" viewBox="0 0 1222 1287" role="img" aria-label="Global Champions Cricket"><use href="#gcc-brand-crest"/></svg>
        </button>
        <span className="gccBrandWordmark"><span>Global Champions</span> <span className="gccBrandCricket">Cricket</span></span>
      </h1>
      <p>Take charge of one of eight clubs in a breakaway T20 league. Draft your squad, pick your XI and follow matches ball by ball. Trade, develop players and rebuild through nineteen seasons.</p>
      <p className="g8leagueformat">
        <span className="gccFormatRead">8 clubs, 15-player draft, 19 seasons</span>
        <span className="g8formatviewport" aria-hidden="true"><span className="g8formattrack">
          {[0,1].map(run => <span className="gccFormatRun" key={run}>
            {leagueFormat.map(label => <React.Fragment key={label}>
              <span>{label}</span><span className="gccFormatDot"/>
            </React.Fragment>)}
          </span>)}
        </span></span>
      </p>
      <div className="g8actions g8welcomeactions">
        {saved && <button type="button" className="gccShellControl gccShellAction gccShellControlPrimary g8continueclub" data-action="continue"
          style={{'--resumeclub':colour,'--resumetext':ink,'--gcc-accent':'var(--resumeclub)',
            '--gcc-accent-ink':'var(--resumetext)','--club-ink':'var(--resumetext)'}}>
          <span className="g8continuelabel">Continue career</span><span className="g8resumemeta">{resumeNote}</span>
        </button>}
        <button type="button" id="gccTitleStartCareer" className={`gccShellControl gccShellAction ${saved ? 'gccShellControlSecondary' : 'gccShellControlPrimary'}`} aria-haspopup={saved ? 'dialog' : undefined} aria-expanded={saved ? false : undefined} data-action="play" data-args="[]">
          <span className="g8continuelabel">Start new career</span>
          <span className="g8resumemeta">Choose your club · 2008</span>
        </button>
      </div>
    </div>
    <div className="g8heroart">
      <div className="g8arenaheader"><span className="g8arenatitle"><span>THE GLOBAL ARENA</span></span><span>T20 CRICKET</span></div>
      <ClubMark markup={stadium}/><p>FIFTEEN IN THE SQUAD. ELEVEN ON THE FIELD. ONE CHAMPION.</p>
    </div>
  </section>;
}

function CareerIntro({icon}) {
  const steps = [
    ['League signings','Five days decide which players enter the draft.'],
    ['Draft your squad','Take turns with seven rival clubs. Choose fifteen players.'],
    ['Name your XI','Pick eleven, set the batting order and take the field.'],
  ];
  return <section className="g8story g8careerintro" data-v9-intro="react">
    <div className="g8introbrief">
      <div className="g8introcopy"><span className="g8eyebrow">THE BREAKAWAY · 2008</span>
        <h1>A new league. Your club.</h1>
        <p>Saudi investors launch a global T20 breakaway. Eight clubs leave their domestic competitions. Take charge of one and build a dynasty.</p>
      </div>
      <div className="g8introart" aria-hidden="true" dangerouslySetInnerHTML={{__html:icon}}/>
    </div>
    <ol className="g8careersteps">{steps.map(([title, detail],index) =>
      <li key={title}><b>{index+1}</b><div><h2>{title}</h2><p>{detail}</p></div></li>)}</ol>
    <div className="g8careerlaunch"><div className="g8actions">
      <MatchAction action="world" label="Reveal the eight clubs" primary/>
      <MatchAction action="home" label="Back"/>
    </div></div>
  </section>;
}

function SelectionDesk({kicker, count, rating, returnLabel, problem, openQuestion, swapping, teamAnalysisOpen}) {
  return (
    <div className="gccuiSelectionHeader gccV9SelectionDesk" data-v9-selection="react">
      <ScreenHeader kicker={kicker} title="Name your XI" note={openQuestion} selection/>
      <DecisionRail className="gccuiSelectionStatus gccPrimitiveSelectionRail"
        label="XI selection progress and confirmation" tone={problem?'warn':count===11&&!swapping?'positive':'neutral'}
        state={<div className="gccPrimitiveSelectionMetric"><strong>{count}/11</strong><span>Selected</span></div>}
        evidence={<div className="gccPrimitiveSelectionMetric">{rating ? <Rating {...rating}/> : <strong>–</strong>}<span>XI rating</span></div>}
        consequence={<span className="gccPrimitiveSelectionConsequence" role="status">{problem || (swapping ? 'Choose the player to replace.' : count===11 ? 'Review your XI before confirming.' : 'Select eleven players before confirming.')}</span>}
        nextAction={<ActionBar className="gccuiSelectionActions">
          <button type="button" className="gccXIControl gccuiAnalysis" data-action="teamAnalysis" data-args="[]"
            aria-label="Team analysis for selected XI" aria-haspopup="dialog" aria-expanded={Boolean(teamAnalysisOpen)} disabled={swapping}><span>View analysis</span></button>
          <button type="button" className="gccXIControl gccuiLodge" data-action="lodge" data-args="[]"
            disabled={Boolean(problem) || swapping}><span>{returnLabel}</span></button>
        </ActionBar>}/>
    </div>
  );
}

// The existing game owns events, focus reconciliation and saves during this pilot.

function HudButton({label, action, args = [], className = 'gccMenuItem', icon, current, children}) {
  return <button type="button" className={`gccShellControl ${className}`} data-action={action}
    data-args={JSON.stringify(args)} aria-current={current ? 'page' : undefined} aria-label={label}>
    {icon && <span aria-hidden="true" dangerouslySetInnerHTML={{__html:icon}}/>}
    {children || <span>{label}</span>}
  </button>;
}

function HudClubBadge({club}) {
  return <span className="g8badge" style={{'--club':club.colour,'--clubtext':club.ink}}>{club.abbr}</span>;
}

function HudSaveStatus({status}) {
  const visible = status.pending || !!status.warning || !!status.recovery;
  return <div id="g8saveStatus" className="g8savestatus" hidden={!visible}>
    {status.pending ? <div className={`g8savepending ${status.slow ? 'g8saveslow' : ''}`} role="status">
      {status.slow ? 'Saving is taking longer. Keep the game open.' : 'Saving progress…'}
    </div> : status.warning ? <div className="g8savewarning" role="status">
      <strong>Progress not saved</strong><span>{status.warning}</span>
    </div> : status.recovery ? <div className="g8savepending g8saverecovery" role="status">{status.recovery}</div> : null}
  </div>;
}

function revealActiveCareerTab(nav) {
  const active = nav?.querySelector('[aria-current="page"]');
  if (!active) return;
  const bounds = nav.getBoundingClientRect();
  const item = active.getBoundingClientRect();
  const left = bounds.left + nav.clientLeft;
  const right = left + nav.clientWidth;
  if (item.left < left) nav.scrollLeft += item.left - left;
  else if (item.right > right) nav.scrollLeft += item.right - right;
}

function GameHud({club, seasonLabel, menuItems, careerItems, saveStatus}) {
  const navRef = React.useRef(null);
  const selectedKey = careerItems.find(item => item.selected)?.key;
  React.useLayoutEffect(() => { revealActiveCareerTab(navRef.current); }, [selectedKey]);
  return <>
    <div className="g8hudclub">
      <HudButton action="home" args={[]} className="g8brand" label="Global Champions Cricket home">
        <svg className="gccBrandMini" viewBox="0 0 1222 1287" aria-hidden="true"><use href="#gcc-brand-crest"/></svg>
      </HudButton>
      {club && <><HudClubBadge club={club}/><div><strong>{club.name}</strong><small>{seasonLabel}</small></div></>}
    </div>
    <p className="g8headerslogan">BUILD YOUR XI. <span>LEAVE A LEGACY.</span></p>
    <nav aria-label="Game menu"><details className="gccUtilityMenu">
      <summary className="gccShellControl">Menu</summary>
      <div>{menuItems.map(item => <HudButton key={item.action} {...item}/>)}</div>
    </details></nav>
    {careerItems.length > 0 && <nav ref={navRef} className="g8careernav" aria-label="Season navigation">
      {careerItems.map(item => <HudButton key={item.key} label={item.label} action="careerSection"
        args={[item.key]} className={`g8navitem ${item.selected ? 'selected' : ''}`}
        icon={item.icon} current={item.selected}/>) }
    </nav>}
    <HudSaveStatus status={saveStatus}/>
  </>;
}




function ManagementDecision({id, name, text, detail}) {
  return <div className="g8decisionline">
    <div><strong>{name}</strong><span>{text}</span>
      {detail && detail !== text && <small className="gccuiDecisionDetail">{detail}</small>}
    </div>
    <button className="g8button g8ghost g8small" type="button" data-action="manageInspect"
      data-args={JSON.stringify([id])} aria-label={`Review ${name} management`}>
      <span>Review player</span>
    </button>
  </div>;
}

function ManagementBrief({decisions, conditions}) {
  const visible = decisions.slice(0,3);
  const additional = decisions.slice(3);
  if (!visible.length && !conditions) return null;
  return <section className="g8dressingroom" aria-label="Selection decisions" data-v9-management="react">
    <header><span className="g8eyebrow">IN THE DRESSING ROOM</span>
      <h2>{visible.length ? 'Squad decisions' : 'Read the contest'}</h2></header>
    {visible.map(row => <ManagementDecision key={row.id} {...row}/>)}
    {additional.length > 0 && <details className="g8disclosure">
      <summary>{additional.length} more squad decision{additional.length === 1 ? '' : 's'}</summary>
      <div className="g8disclosurebody">{additional.map(row => <ManagementDecision key={row.id} {...row}/>)}</div>
    </details>}
    {conditions && <p className="g8conditionbrief">{conditions}</p>}
  </section>;
}

function SeasonReview({year, title, champion, club, won, finish, record, progress, finals,
  grandFinal, contributors, analysis, planning}) {
  const last = year === 2026;
  return <>
    <div className="g8heading" data-v9-season-review="react">
      <div><span className="g8eyebrow">{year} · Season review</span><h1>{title}</h1></div>
      <div className="g8actions">
        <MatchAction label={last ? 'Finish your tenure' : `Build your ${year + 1} squad`}
          action={last ? 'finishCareer' : 'offseason'} primary/>
      </div>
    </div>
    <section className={`g8reviewsummary${won ? ' g8titlewon' : ''}`}>
      <ClubMark markup={club.badge}/><div><h2>{club.name}</h2>
        <p>{won ? 'The title is yours.' : `${champion} are champions.`}</p></div>
      <div className="g8metrics">
        <div><strong>{finish}</strong><span>League finish</span></div>
        <div><strong>{record}</strong><span>Season record</span></div>
      </div>
      {progress && <div className="gccuiReviewProgress"><SeasonProgress data={progress}/></div>}
    </section>
    {grandFinal && <details className="g8disclosure"><summary>How the title was decided</summary>
      <div className="g8disclosurebody"><div className="g8finalsrecap">
        {finals.map(({winner, margin}, index) => <p key={index}>
          <b>Semi-final {index+1}</b> {winner} won {margin}{' '}
          <button type="button" className="g8button g8ghost g8small" data-action="finalScorecard"
            data-args={JSON.stringify(['semis',index])}><span>Open scorebook</span></button>
        </p>)}
        <ResultScoreCard {...grandFinal}/>
        <LineupAction action="finalScorecard" args={['gf',0]}>Grand Final scorebook</LineupAction>
      </div></div>
    </details>}
    <section className="g8sheet g8seasonstars"><span className="g8eyebrow">Your leading players</span>
      <SeasonContributors {...contributors}/><MatchAction label="Full player stats" action="averages"/>
    </section>
    <details className="g8disclosure">
      <summary>{last ? 'Reflect on your final season' : 'What to take into next season'}</summary>
      <div className="g8disclosurebody"><SeasonAnalysis {...analysis}/>{planning && <SeasonPlan {...planning}/>}</div>
    </details>
    <div className="g8reviewfoot"><span>{last ? 'Your nineteen-season career is complete.' :
      'Next: your squad carries over, with retirements and development. A fresh draft order is drawn regardless of your finish.'}</span>
      <MatchAction label="Club archive" action="archive"/>
    </div>
  </>;
}

function OffseasonSteps({active, steps}) {
  return <ol className="g8offseasonsteps" aria-label="Preparing the next season" data-v9-offseason-steps="react">
    {steps.map(([name, detail], index) => <li key={name}
      className={index === active ? 'active' : index < active ? 'done' : undefined}
      aria-current={index === active ? 'step' : undefined}>
      <b>{index < active ? '✓' : index + 1}</b><div><strong>{name}</strong><span>{detail}</span></div>
    </li>)}
  </ol>;
}

function OffseasonOverview({club, year, vacancies, staying, retired, need, issues}) {
  const nextLabel = vacancies ? 'Continue to draft draw' : 'Keep squad · review XI';
  return <section className="g8annualhero" data-v9-offseason="react">
    <div className="gccuiOffseasonSummary">
      <span className="g8eyebrow">{club} · {year}</span>
      <h2>{vacancies ? `${vacancies} ${vacancies === 1 ? 'place' : 'places'} to fill in the draft` : 'All fifteen players retained'}</h2>
      <div className="g8annualbrief"><div className="g8metrics">
        {[[staying,'Staying'],[retired.length,'Retired'],[vacancies,'Draft vacancies']].map(([value,label]) =>
          <div key={label}><strong>{value}</strong><span>{label}</span></div>)}
      </div></div>
      <p>{need}</p>
      {retired.length > 0 && <div className="g8retirementbrief"><b>Retired:</b> {retired.join(', ')}</div>}
    </div>
    <DecisionRail
      state={`${vacancies} ${vacancies === 1 ? 'vacancy' : 'vacancies'} · ${staying} staying`}
      evidence={need}
      consequence={vacancies ? 'Vacancies are filled in the draft; trading and releasing are optional.' : 'Keeping this squad closes trading and releases for this preseason.'}
      nextAction={nextLabel}
      tone={issues && issues.alert ? 'warn' : 'neutral'}
    />
    <div className="gccuiOffseasonIssues">{issues&&<details className={`g8disclosure gccuiSquadDecisions${issues.alert?' has-alert':''}`}><summary>{issues.label}</summary><div className="g8disclosurebody"><ManagementBrief {...issues.brief}/></div></details>}</div>
    <div className="gccuiOffseasonActions">
      <div className="g8actions">
        <MatchAction label={nextLabel} action={vacancies ? 'reviewList' : 'keepSquad'} primary/>
        <LineupAction action="offseasonPane" args={['players']}>Manage players</LineupAction>
      </div>
      <span className="g8fine">{vacancies ? 'Trading and releasing are optional.' :
        'Keeping this squad closes trading and releases for this preseason.'}</span>
    </div>
  </section>;
}

function ManagedPlayers({players}) {
  return <div className="g8managementlist" data-v9-managed-players="react">
    {players.map(({id,name,role,roleLabel,overall,status,releaseDisabled,tradeIcon}) =>
      <article key={id} className={`g8managerow g8role-${role}`} data-key={`manage-${id}`}>
        <button type="button" className="g8namescout g8managescout" data-action="inspect"
          data-args={JSON.stringify([id])} aria-label={`Scout ${name}`}>
          <span className="g8nameandrating"><b>{name}</b>
            <span className="g8rowrating" aria-label={`Current ability ${overall}`}>{overall}</span></span>
          <small>{roleLabel}</small><RosterStatus tags={status}/>
          <span className="g8managescoutcue">Scout player ›</span>
        </button>
        <div className="g8manageactions">
          <button type="button" className="g8button g8small" data-action="trade"
            data-args={JSON.stringify([false,id])} aria-label={`Trade ${name}`}>
            <ClubMark markup={tradeIcon}/><span>Trade</span>
          </button>
          <button type="button" className="g8button g8small g8danger" data-action="release"
            data-args={JSON.stringify([id])} aria-label={`Review release of ${name}`} disabled={releaseDisabled}>
            <span>Review release</span>
          </button>
        </div>
      </article>)}
  </div>;
}


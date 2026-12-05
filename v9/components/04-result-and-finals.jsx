function ScreenHeading({kicker, title, icon, note}) {
  return <header className="gccuiHeading gccV9ScreenHeading">
    {icon && <div className="gccuiHeadingIcon"><ClubMark markup={icon}/></div>}
    <div className="gccV9HeadingCopy">
      <span className="gccuiKicker">{kicker}</span>
      <h1>{title}</h1>
      {note && <p>{note}</p>}
    </div>
  </header>;
}

function PanelHeading({title, icon, meta}) {
  return <header className="gccuiPanelHead gccV9PanelHeading">
    <h2>{icon && <ClubMark markup={icon}/>}<span>{title}</span></h2>
    {meta && <span>{meta}</span>}
  </header>;
}

function ResultAction({action, label, primary = false, args = []}) {
  return <button type="button" className={`gccResultControl${primary ? ' gccResultPrimary' : ''}`}
    data-action={action} data-args={JSON.stringify(args)}><span>{label}</span></button>;
}

function ResultTop({year, nextAction, nextLabel, noScorebook}) {
  return <div className="gccuiResultTop" data-v9-result="react">
    <ScreenHeading kicker={year} title="Match result"/>
    <div className="gccuiResultActions">
      {!noScorebook&&<ResultAction action="resultScorecard" label="Scorebook"/>}
      <ResultAction action={nextAction} label={nextLabel} primary/>
    </div>
  </div>;
}

function NextMatch({kicker, headline, deed, advice}) {
  return <section className="g8nextstep" aria-label="Continue your campaign">
    <div><span className="g8eyebrow">{kicker}</span><h2>{headline}</h2>
      {deed && <p className="gccuiDeed">{deed}</p>}
      {advice && <p className="gccuiOpenQuestion">{advice}</p>}
    </div>
  </section>;
}

function KnockoutSide({club}) {
  return <div className="gccuiKnockoutSide" style={{'--side':club.colour,'--side-ink':club.ink}}>
    <ClubMark markup={club.badge}/><div><small>{club.label}</small><h2>{club.name}</h2></div>
  </div>;
}

function KnockoutFixture({home, away}) {
  return <div className="gccuiKnockoutFixture" data-v9-knockout="react">
    <KnockoutSide club={home}/><span className="gccuiVersus">v</span><KnockoutSide club={away}/>
  </div>;
}

function AbandonedMatchCard({context, sides}) {
  return <section className="gccui gccuiScorecard gccAbandonedCard" data-v9-result-score="react" data-v9-abandoned="react">
    <div className="gccuiScoreContext"><strong><WeatherIcon kind="rain"/>No result</strong><span>{context}</span></div>
    <h2 className="gccuiResultHeadline">Match abandoned</h2>
    <p className="gccAbandonedReason">Rain prevented play. No toss was held.</p>
    <div className="gccuiScoreTeams">{sides.map(({name, colour, ink, badge}, index)=><React.Fragment key={name}>
      {index===1&&<span className="gccuiVersus">v</span>}
      <article className="gccuiScoreSide"><header style={{'--side':colour,'--side-ink':ink}}><ClubMark markup={badge}/><h3>{name}</h3></header>
        <div className="gccAbandonedPoints"><strong>+1</strong><span>League point</span></div>
      </article>
    </React.Fragment>)}</div>
    <p className="gccAbandonedFoot">No play was possible. Net run rate and player statistics are unchanged.</p>
  </section>;
}
function ResultScoreCard({outcome, status, glyph, context, winner, margin, sides, tieBreak, decision, noResult, tied}) {
  if(noResult)return <AbandonedMatchCard context={context} sides={sides}/>;
  return <section className={`gccui gccuiScorecard${outcome ? ' ' + outcome : ''}`} data-v9-result-score="react">
    <div className="gccuiScoreContext">
      <strong><span className="gccV9RoleIcon" dangerouslySetInnerHTML={{__html:glyph}}/>{status}</strong>
      <span>{context}</span>
    </div>
    <h2 className="gccuiResultHeadline">{tied ? 'Match tied' : <><span>{winner} won</span> <span className="gccuiResultMargin">{margin}</span></>}</h2>
    <DecisionRail
      state={tied ? status : `${status} · ${winner} won ${margin}`}
      evidence={context}
      consequence={decision && decision.events && decision.events.length ? `${decision.events.length} management consequence${decision.events.length === 1 ? '' : 's'} recorded.` : 'No new management consequences recorded.'}
      nextAction="Review scorecard or continue to the next match"
      tone={decision && decision.urgent ? 'warn' : 'neutral'}
    />
    {decision && <ManagementConsequences data={decision}/>}
    <div className="gccuiScoreTeams">{sides.map(({name, colour, ink, badge, score, overs, note}, index) =>
      <React.Fragment key={name}>
        {index === 1 && <span className="gccuiVersus">v</span>}
        <article className="gccuiScoreSide">
          <header style={{'--side':colour,'--side-ink':ink}}><ClubMark markup={badge}/><h3>{name}</h3></header>
          <div className="gccInningsRead"><strong>{score}</strong><span>{overs} · {note}</span></div>
        </article>
      </React.Fragment>
    )}</div>
    {tieBreak && <SuperOvers {...tieBreak}/>}
  </section>;
}

function FinalsHeader({year, name, consequences, actions}) {
  return <div className="gccuiCampaignTop" data-v9-finals-header="react">
    <ScreenHeading kicker={year + " · Finals"} title={name}/>
    {consequences && <section className="gccuiFinalDecision" aria-label="Knockout management consequences"
      >{<ManagementConsequences data={consequences} finals/>} </section>}
    <div className="gccuiFinalActions">{actions.map(({label, action, args, primary}) =>
      <ResultAction key={action} label={label} action={action} args={args} primary={primary}/>)}</div>
  </div>;
}

function FinalsBracket({stage, fixtures, scores, stadium, ground}) {
  if (stage === 'gf-ready') return <section className="g8matcharena" data-v9-finals-bracket="react">
    <ClubMark markup={stadium}/>
    <div><span className="g8eyebrow">The Grand Final</span>
      <KnockoutFixture {...fixtures[0]}/>{ground&&<div className="g8groundnote" data-v9-final-ground="react"><span className="g8eyebrow">{ground.name}</span><h3>{ground.trait}</h3><p>{ground.weather}</p></div>}
      <p>One match to settle the championship.</p>
    </div>
  </section>;

  return <div className="g8finals" data-v9-finals-bracket="react">
    {stage === 'ready' ? fixtures.map(({home, away, venue}, index) =>
      <section className="g8sheet" key={home.name}>
        <span className="g8eyebrow">Semi-final {index + 1} · {venue}</span>
        <KnockoutFixture home={home} away={away}/>
        <p>Winner advances to the Grand Final.</p>
      </section>) : scores.map((score, index) => <ResultScoreCard key={index} {...score}/>)}
  </div>;
}

function FinalsFooter({note, played}) {
  return <>
    <div className="g8decisionbar"><p>{note}</p><div className="g8actions"/></div>
    {played > 0 && <div className="g8actions" data-v9-finals-books="react">
      {Array.from({length:played}, (_, index) =>
        <ResultAction key={index} action="finalScorecard" args={['semis', index]} label={`Semi-final ${index + 1} scorebook`}/>)}
    </div>}
  </>;
}

function MatchAwards({awards}) {
  return <section className="gcc-awards" aria-label="Match awards" data-v9-awards="react">
    {awards.map(({label, icon, name, figures}, index) =>
      <article className={`gcc-award gcc-award-${index}`} key={label}>
        <span className="g8eyebrow"><ClubMark markup={icon}/>{label}</span>
        <h2>{name || 'Not available'}</h2>
        <strong>{figures.map(({value, detail}, i) => <React.Fragment key={i}>
          {i > 0 && ' · '}{value} <small>{detail}</small>
        </React.Fragment>)}</strong>
      </article>)}
  </section>;
}

function MatchWorm({series, maxRun, maxBall}) {
  if (!series) return <section className="gcc-worm" data-v9-worm="legacy">
    <h2>Match worm</h2><p>Delivery detail is unavailable for this older match.</p>
  </section>;
  const x = balls => 80 + balls / maxBall * 648;
  const y = runs => 218 - runs / maxRun * 190;
  const names = series.map(({name}) => name).join(' and ');
  return <section className="gcc-worm" data-v9-worm="react">
    <header><h2>Match worm</h2><div className="gcc-wormlegend">
      {series.map(({name, colour}, i) => <span key={name}>
        <i style={{borderColor:colour,borderTopStyle:i ? 'dashed' : 'solid'}}/>{name}
      </span>)}
    </div></header>
    <svg viewBox="0 0 760 260" role="img" aria-label={`Cumulative runs for ${names}. Wicket markers shown on each line.`}>
      {Array.from({length:maxRun / 50 + 1}, (_, i) => <React.Fragment key={i}>
        <line x1="80" x2="728" y1={y(i*50)} y2={y(i*50)} stroke="#46505a"/>
        <text x="68" y={y(i*50)+4} textAnchor="end">{i*50}</text>
      </React.Fragment>)}
      {Array.from({length:maxBall / 30 + 1}, (_, i) =>
        <text key={i} x={x(i*30)} y="242" textAnchor="middle">{i*5}</text>)}
      {series.map(({name, colour, points}, i) => {
        const path = points.map(({balls,runs}) => `${x(balls)},${y(runs)}`).join(' ');
        const dash = i ? '11 6' : undefined;
        return <React.Fragment key={name}>
          <polyline points={path} fill="none" stroke="#fff" strokeWidth="6" strokeDasharray={dash}/>
          <polyline className="gcc-wormline" points={path} fill="none" stroke={colour} strokeWidth="3" strokeDasharray={dash}/>
          {points.filter(p => p.wicket).map(({balls,runs,overs}, index) =>
            <circle key={index} cx={x(balls)} cy={y(runs)} r="4" fill={colour} stroke="white">
              <title>{name} wicket at {runs}, {overs} overs</title>
            </circle>)}
        </React.Fragment>;
      })}
    </svg>
    <p className="gccuiWormAxis">Overs</p>
  </section>;
}


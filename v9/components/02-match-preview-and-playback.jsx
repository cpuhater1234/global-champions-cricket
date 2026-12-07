function VenueSummary({next, name, description, icon}) {
  return <section className="g8selectionground" data-v9-venue="react"
    aria-label={next ? 'Next match venue' : 'Home ground'}>
    <span aria-hidden="true" dangerouslySetInnerHTML={{__html:icon}}/>
    <div><span className="g8eyebrow">{next ? 'Next ground' : 'Home ground'}</span>
      <strong>{name}</strong><p>{description}</p></div>
  </section>;
}

function WeatherIcon({kind}) {
  return <svg className="gccWeatherIcon" data-weather-icon={kind} viewBox="0 0 32 32" aria-hidden="true" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
    {kind==='sun' ? <><circle cx="16" cy="16" r="6"/><path d="M16 3v4m0 18v4M3 16h4m18 0h4M7 7l3 3m12 12 3 3M7 25l3-3m12-12 3-3"/></> : kind==='cloud' ? <path d="M8 24a6 6 0 0 1-1-12 8 8 0 0 1 15-2 7 7 0 1 1 2 14H8Z"/> : kind==='rain' ? <><path d="M7 18a5 5 0 0 1 0-10 7 7 0 0 1 13-2 6 6 0 1 1 4 12H7Z"/><path d="m10 22-2 5m9-5-2 7m9-7-2 5"/></> : kind==='temperature' ? <><path d="M13 19V7a3 3 0 0 1 6 0v12a6 6 0 1 1-6 0Z"/><path d="M16 11v11m5-12h4m-4 5h3"/><circle cx="16" cy="24" r="2" fill="currentColor"/></> : kind==='humidity' ? <><path d="M16 3C13 9 7 14 7 20a9 9 0 0 0 18 0c0-6-6-11-9-17Z"/><path d="M12 21c0 2 1 4 4 4"/></> : kind==='roof' ? <><path d="m3 12 13-8 13 8M6 14v14h20V14M11 18h10m-10 5h10"/></> : <><circle cx="11" cy="10" r="5"/><path d="M11 2v2M3 10h2m0-6 2 2m10-2-2 2M8 25a5 5 0 0 1 0-10 7 7 0 0 1 13-2 6 6 0 1 1 3 12H8Z"/></>}
  </svg>;
}

function WeatherCondition({weather, fallback, caption=false}) {
  const label=weather?.label||fallback;
  if(!label)return null;
  const kind=weather?.roofProtected?'roof':weather?.code==='HOT_DRY'?'sun':weather?.code==='OVERCAST'?'cloud':weather?.code==='COOL_DAMP'?'humidity':'normal';
  return <div className="gccWeatherCondition" data-weather-kind={kind}>
    <span className="gccWeatherSymbol"><WeatherIcon kind={kind}/>{['HOT_DRY','COOL_DAMP'].includes(weather?.code)&&!weather?.roofProtected&&<WeatherIcon kind="temperature"/>}</span>
    <div>{caption&&<span className="gccWeatherCaption">Weather</span>}<strong>{label}</strong></div>
  </div>;
}

function PitchBrief({description, signals, weather}) {
  return <div className="gccPitchBrief" data-v9-pitch="react">
    <div><h3>How the ground plays</h3><p>{description}</p></div>
    <dl className="gccPitchSignals">
      {signals.map(({label, value}) => <div key={label}><dt>{label}</dt><dd>{value}</dd></div>)}
    </dl>
    {weather && <footer><WeatherCondition weather={weather}/><p>{weather.read}</p></footer>}
  </div>;
}

const matchPhases = [
  ['powerplay', 'Powerplay', '1–4'],
  ['middle', 'Middle', '5–15'],
  ['death', 'Death', '16–20'],
];

function PreviewDisclosure({title, children}) {
  return <details className="gccPreviewSection"><summary>{title}</summary><div className="g8disclosurebody">{children}</div></details>;
}

function PreviewClub({club}) {
  return <section className="g8previewside" style={{'--preview-club':club.colour,'--preview-ink':club.ink}}>
    <ClubMark markup={club.badge}/>
    <h3>{club.name}</h3><span>{club.label}</span>
  </section>;
}

function ReducedMatchConditions({conditions, compact=false}) {
  if(!conditions)return null;
  return <section className={`gccReducedConditions${compact?' is-compact':''}`} data-v9-short-conditions={conditions.overs} aria-label="Reduced match playing conditions">
    <header><WeatherIcon kind="rain"/><div><span>Rain before play</span><h3>{conditions.overs} overs per side</h3></div></header>
    {!compact&&<dl><div><dt>Opening powerplay</dt><dd>{conditions.opening} overs</dd></div><div><dt>Power Surge</dt><dd>{conditions.surge?`${conditions.surge} ${conditions.surge===1?'over':'overs'}`:'None'}</dd></div><div><dt>Bowling limit</dt><dd>{conditions.bowling}</dd></div></dl>}
  </section>;
}

function MatchPreview({year, round, home, away, ground, trait, weather, lineup, pitch, comparison, playIcon, editIcon, conditions}) {
  const [plans, setPlans] = React.useState({ powerplay: 'matchup', middle: 'matchup', death: 'matchup' });
    const tacticalHints = { matchup: 'Balance scoring and wicket pressure.', control: 'Limit risk and contain runs.', attack: 'Push for runs and wickets; accept risk.' };
  return <>
    <div className="g8preflight" data-v9-preview="react">
      <span className="g8previewround">{year} · Round {round}</span>
      <div className="g8previewteams">
        <PreviewClub club={home}/><span className="g8previewversus">v</span><PreviewClub club={away}/>
      </div>
      <section className="g8previewvenue"><h3>{ground}</h3><p>{trait}</p>{weather && <WeatherCondition weather={pitch?.weather} fallback={weather} caption={true}/>}</section>
      <ReducedMatchConditions conditions={conditions}/>
      <section className="gccMatchTactics" aria-labelledby="gccMatchTacticsHeading">
        <header><h3 id="gccMatchTacticsHeading">Match tactics</h3><p className="gccTacticsIntro">Set your batting and bowling approach for each phase.</p></header>
        <div className="gccTacticsGrid">{(conditions?.phases || matchPhases).map(([key, label, overs]) =>
          <label key={key} data-approach={plans[key]}><span className="gccTacticsPhase"><b>{label}</b><small>Overs {overs}</small></span>
            <select id={`gccCaptaincy-${key}`} data-captaincy-plan={key} value={plans[key]} aria-label={`${label} tactics`} aria-describedby={`gccTacticsHint-${key}`} onChange={event=>setPlans(previous=>({...previous,[key]:event.target.value}))}>
              <option value="matchup">Match-ups</option><option value="control">Control</option>
              <option value="attack">Attack</option>
            </select><span className="gccTacticsHint" id={`gccTacticsHint-${key}`}>{tacticalHints[plans[key]]}</span>
          </label>)}
        </div>
      </section>
      <div className="g8actions g8preflightactions">
        <button className="g8button g8primary" type="button" data-action="playMatch" data-args={JSON.stringify([round])}>
          <span className="gccV9RoleIcon" dangerouslySetInnerHTML={{__html:playIcon}}/><span>Play match</span>
        </button>
        <LineupAction action="editXI" args={[]} icon={editIcon}>Change XI</LineupAction>
      </div>
    </div>
    <PreviewDisclosure title="Your starting XI">
      <ol className="g8roster g8previewxi">{lineup.map(({id, name, role}, index) =>
        <li key={id}><span>{index+1}</span><div><b>{name}</b><small>{role}</small></div></li>)}</ol>
    </PreviewDisclosure>
    <PreviewDisclosure title="Ground & conditions">{pitch&&<PitchBrief {...pitch}/>}</PreviewDisclosure>
    <PreviewDisclosure title="Compare the two XIs">{comparison&&<Matchup {...comparison}/>}</PreviewDisclosure>
  </>;
}

function ClubMark({markup}) {
  return <span className="gccV9PreviewBadge" dangerouslySetInnerHTML={{__html:markup}}/>;
}

function Matchup({rows}) {
  return <section className="g8matchread" data-v9-matchup="react">
    <span className="g8eyebrow">The cricket matchup</span>
    {rows.map(({label, edge, verdict, bars}) => <article className="g8duel" key={label}>
      <div><b>{label}</b><strong className={`g8edge g8edge-${edge}`}>{verdict}</strong></div>
      <div className="g8duelbars">{bars.map(({abbr, colour, ink, rating, tone, strength}) =>
        <div key={abbr} className="g8previewrating" data-club={abbr} data-rating={rating}
          style={{'--rating-color':tone}}>
          <span className="g8previewclub" style={{'--team-color':colour,'--team-ink':ink}}>{abbr}</span>
          <span className="g8strengthtrack" aria-hidden="true"><span style={{'--strength':`${strength}%`}}/></span>
          <b>{rating}</b>
        </div>)}</div>
    </article>)}
    <p className="g8fine">Ratings reflect the selected XI and player fitness. Pitch conditions affect the matchup.</p>
  </section>;
}

function LiveScoreboard({phase, sides, context, reduced}) {
  return <header className="gccui gccuiLiveScoreboard" data-v9-scoreboard="react">
    <h1 className="gccuiLivePhase">{phase}</h1>
    <div className="gccuiLiveSides">{sides.map(({site, name, active, waiting, score, detail, colour, ink, badge}) =>
      <section key={site} className={`gccuiLiveSide${active ? ' is-batting' : ''}`}
        style={{'--side':colour,'--side-ink':legibleInk(colour, ink)}} aria-label={`${site} · ${name}`}>
        <header><ClubMark markup={badge}/><div><span>{site} · {active ? 'Batting' : 'Bowling'}</span><h2>{name}</h2></div></header>
        <div><strong className={waiting ? 'gccuiWaitingScore' : undefined}>{score}</strong> <span>{detail}</span></div>
      </section>)}</div>
    {reduced ? <div className="gccRainScoreRail" data-v9-reduced-score="react">
      <dl><div><dt>Overs allocated</dt><dd>{reduced.allocation}</dd></div>{reduced.target!==null&&<div><dt>{reduced.revised?'Revised target':'Target'}</dt><dd>{reduced.target}</dd></div>}</dl>
      <p className="gccuiLiveEquation">{context}</p>
    </div> : <p className="gccuiLiveEquation">{context}</p>}
  </header>;
}

function MatchAction({action, label, primary = false}) {
  return <button type="button" className={`g8button ${primary ? 'g8primary' : 'g8ghost'}`}
    data-action={action} data-args="[]"><span>{label}</span></button>;
}

function TossChoice({pitch, conditions}) {
  return <div data-v9-toss="react">
    <ReducedMatchConditions conditions={conditions} compact={true}/>
    <p className="gccuiOpenQuestion">{pitch}</p>
    <div className="g8actions">
      <MatchAction label="Bat" action="tossBat" primary/>
      <MatchAction label="Field" action="tossField"/>
    </div>
  </div>;
}

function PreMatch({round, toss, headline, venue, selection, conditions}) {
  return <div className="gccui gccuiPreMatch" data-v9-prematch="react">
    <section className="gccuiPanel gccuiPreMatchPanel" aria-label={toss ? 'Toss result' : 'Batting order'}>
      <p className="gccuiTossRound">{round}</p>
      <h1>{headline}</h1>
      <p className="gccuiTossVenue">{venue}</p>
      <ReducedMatchConditions conditions={conditions} compact={true}/>
      {selection && <p className="gccuiOpenQuestion" role="status">{selection}</p>}
      <footer className="gccuiPreMatchActions">
        <MatchAction label="Start match" action="startPlayback" primary/>
        <MatchAction label="Show result" action="matchSkip"/>
      </footer>
    </section>
  </div>;
}

function PlaybackControls({running, speed}) {
  return <div className="g8playbackcontrols" role="group" aria-label="Playback" data-v9-playback="react">
    <div className="g8actions">
      <MatchAction label={running ? 'Pause' : 'Resume'} action="matchRun" primary/>
      <MatchAction label={`Speed ${speed}×`} action="matchSpeed"/>
      <MatchAction label="Skip to result" action="matchSkip"/>
    </div>
  </div>;
}

function RainMoment({kind, minutes, allocation, target}) {
  const heading=kind==='delay'?'Rain stops play':kind==='stop'?'No further play':'Play resumes';
  return <div className="gccRainMoment" data-v9-rain={kind}>
    <header><WeatherIcon kind="rain"/><div><span>Weather interruption</span><h2>{heading}</h2></div></header>
    <p>{kind==='delay'?'Play is suspended.':kind==='stop'?'The innings has been stopped.':`Delay: ${minutes} ${minutes===1?'minute':'minutes'}.`}</p>
    {(kind==='resume'||kind==='reduce')&&<dl><div><dt>{kind==='reduce'?'Revised allocation':'Overs allocated'}</dt><dd>{allocation} overs</dd></div>{target!==null&&<div><dt>Revised target</dt><dd>{target}</dd></div>}</dl>}
  </div>;
}

function LiveDelivery({announcement, deliveryKey, tone, tag, ball, commentary, over, events, rain}) {
  return <section className="gcc-delivery" data-v9-delivery="react">
    <div className="gcc-sr" data-key="live-score-status" role="status" aria-atomic="true">
      <span className="g8liveread">{announcement}</span>
    </div>
    {rain ? <RainMoment {...rain}/> : <div className={`gcc-moment gcc-${tone}`} data-key={deliveryKey}>
      {tag && <strong className={`gcc-event${tag.length > 2 ? ' gcc-word' : ''}`}
        aria-hidden="true">{tag}</strong>}
      <div><span className="g8eyebrow">{ball}</span><h2>{commentary}</h2></div>
    </div>}
    <div className="gcc-currentover">
      <h3>This over{over != null && ` · ${over}`}</h3>
      <div>{events.length
        ? events.map(({label, style}, index) => <React.Fragment key={index}>
          {index > 0 && ' '}<span className={style}>{label}</span>
        </React.Fragment>)
        : <p>Waiting for the first ball.</p>}</div>
    </div>
  </section>;
}

function AtTheCrease({closed, batters, bowler, wickets, runs, overs, venue}) {
  return <section className="gcc-crease" data-v9-crease="react">
    <h2>{closed ? 'At innings close' : 'In the middle'}</h2>
    <table>
      <thead><tr><th>Batter</th><th>R</th><th>B</th><th>SR</th></tr></thead>
      <tbody>{batters.map(({id, name, striker, runs, balls}) => <tr key={id}>
        <th scope="row">{name}{striker && ' *'}</th>
        <td><b>{runs}</b></td><td>{balls}</td><td>{balls ? (runs * 100 / balls).toFixed(0) : '–'}</td>
      </tr>)}</tbody>
    </table>
    <div className="gcc-bowler"><span className="g8eyebrow">BOWLING</span>
      <h3>{bowler}</h3><strong>{wickets}/{runs} <small>({overs})</small></strong>
    </div>
    <p className="g8fine">{venue}</p>
  </section>;
}

function OverRow({over, runs, wickets, total, lost, legal, events}) {
  return <article className="g8overrow" data-over={over}>
    <header><h3>Over {over}</h3><span>{runs} {runs === 1 ? 'run' : 'runs'}
      {wickets > 0 && ` · ${wickets} ${wickets === 1 ? 'wicket' : 'wickets'}`}</span>
      <strong>{total}/{lost}</strong></header>
    <div className="g8overdeliveries" aria-label={`Deliveries in over ${over}`}>
      {events.map(({label, description, style}, index) =>
        <span key={index} className={style} aria-label={description}>{label}</span>)}
    </div>
    <footer>{legal === 6 ? 'Over complete' : `${legal} of 6 legal balls`}</footer>
  </article>;
}

function OverHistory({rows}) {
  return <section className="g8overfeed" aria-label="Innings over-by-over feed" data-v9-over-history="react">
    <h2>Over by over <small>Latest first</small></h2>
    {rows.length ? rows.slice(-4).reverse().map(row => <OverRow key={row.over} {...row}/>)
      : <p>The first over is about to begin.</p>}
    {rows.length > 4 && <details className="g8earlierovers">
      <summary>Earlier overs · {rows.length - 4}</summary>
      {rows.slice(0,-4).reverse().map(row => <OverRow key={row.over} {...row}/>)}
    </details>}
  </section>;
}


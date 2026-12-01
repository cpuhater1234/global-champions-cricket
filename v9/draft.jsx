import React from 'react';
import {createRoot} from 'react-dom/client';
import {flushSync} from 'react-dom';
import {renderToStaticMarkup} from 'react-dom/server.browser';

function Rating({value, band, tone}) {
  return value === null ? <strong>—</strong> :
    <strong className="gccRatingValue" data-tier={band} style={{'--rating-color': tone}}>{value}</strong>;
}

function PlayerRow({player, canPick}) {
  const {id, name, age, role, roleLabel, roleIcon, rating, metric} = player;
  const args = JSON.stringify([id]);
  return (
    <article className={`gccuiPlayer g8role-${role}`} data-key={`player-${id}`}>
      <button className="gccuiPlayerScout" type="button" data-action="inspect" data-args={args}
        aria-label={`Scout ${name}`} aria-description={`${metric}: ${rating.value ?? 'not applicable'}`}>
        <span className="gccuiPlayerOverall" title={metric}><Rating {...rating}/></span>
        <span className="gccuiPlayerIdentity">
          <b><span className="gccuiPlayerName">{name}</span><small className="gccuiPlayerAge">Age {age}</small></b>
          <span className="gccuiPlayerRole">
            <span className="gccV9RoleIcon" aria-hidden="true" dangerouslySetInnerHTML={{__html: roleIcon}}/>
            {roleLabel}
          </span>
        </span>
      </button>
      <footer><button type="button" className="g8button g8primary" data-action="draftPlayer"
        data-args={args} disabled={!canPick} aria-label={`Pick ${name}`}><span>Pick</span></button></footer>
    </article>
  );
}

function PlayerPool({players, canPick, metric, notApplicable}) {
  return (
    <>
      <p id="gccDraftRatingsNote" className="gccuiDraftHint">
        Ratings: <strong>{metric}</strong>{notApplicable && ' · — means not applicable'}. Select a player’s name to scout.
      </p>
      <div className="gccuiPlayers gccDraftScroll" role="region" aria-label="Draft player list"
        aria-describedby="gccDraftRatingsNote" tabIndex={players.length ? 0 : undefined}
        data-v9-draft="react">
        {players.length ? <>
          <div className="gccDraftColumns" aria-hidden="true">
            <div className="gccDraftColumnLabels"><span>Player</span><span>Role</span><span>Rating</span></div>
          </div>
          {players.map(player => <PlayerRow key={player.id} player={player} canPick={canPick}/>)}
        </> : <p className="gccuiEmpty">No players match. Change the search or role filter.</p>}
      </div>
    </>
  );
}

function ScoutIdentity({role, roleLabel, metadata, rating, title}) {
  return (
    <section className={`g8scoutsummary gccuiDossierIdentity g8role-${role}`} data-v9-scout="react">
      <div className="g8nameandrating">
        <div className="gccuiIdentityText">
          {title && <h2 id="g8dialogTitle">{title}</h2>}<h3>{roleLabel}</h3>
          <p className="g8scoutmeta">{metadata.map((item, index) => <span key={index}>{item}</span>)}</p>
        </div>
        <span className="gccuiDossierRating"><small>Overall</small><Rating {...rating}/></span>
      </div>
    </section>
  );
}

function LineupAction({action, args, label, children, disabled, icon}) {
  return <button type="button" className="g8button g8ghost" data-action={action}
    data-args={JSON.stringify(args)} aria-label={label} disabled={disabled}>
    {icon && <span className="gccV9RoleIcon" aria-hidden="true" dangerouslySetInnerHTML={{__html: icon}}/>}
    {children && <span>{children}</span>}
  </button>;
}

function RosterStatus({tags}) {
  if (!Array.isArray(tags) || !tags.length) return null;
  return <span className="g8squadpulse" data-v9-roster-status="react">{tags.map(({text,tone},i)=><span key={i} className={tone?`g8pulse${tone}`:undefined}>{text}</span>)}</span>;
}

function LineupRow({id, name, role, roleLabel, status, rating, icon, position, total,
  full, swapping, canSwap, unavailable, outOfRole, upIcon, downIcon}) {
  const selected = position !== undefined;
  const Tag = selected ? 'li' : 'article';
  const scoutAction = selected && swapping ? 'swapOut' : 'inspect';
  const scoutLabel = selected ? `${swapping ? 'Replace' : 'Edit'} ${name}` : `Scout ${name}`;
  return <Tag className={`${selected ? 'gccuiOrderRow' : 'gccuiBenchRow'} g8role-${role}`} data-key={`xi-player-${id}`}>
    {selected ? <span className="gccuiOrderNumber">{position + 1}</span> :
      <span className="gccuiRoleIcon" dangerouslySetInnerHTML={{__html: icon}}/>}
    <button type="button" id={`g8${selected ? 'xi' : 'select'}-${id}`} className="gccuiRosterName"
      data-action={scoutAction} data-args={JSON.stringify([id])} aria-label={scoutLabel}>
      <b>{name}</b><small>{roleLabel}{outOfRole && ' · Out of role'}</small>
      <RosterStatus tags={status}/>
    </button>
    <strong className="gccRatingValue gccuiOverall" data-tier={rating.band}
      style={{'--rating-color':rating.tone}}>{rating.value}<small>OVR</small></strong>
    {selected ? <div className="gccuiRosterActions">
      {!swapping && <>
        <div className="gccuiArrows">
          <LineupAction action="move" args={[id,-1]} label={`Move ${name} up the batting order`}
            disabled={position === 0} icon={upIcon}/>
          <LineupAction action="move" args={[id,1]} label={`Move ${name} down the batting order`}
            disabled={position === total - 1} icon={downIcon}/>
        </div>
        {full && <LineupAction action="swapSelected" args={[id]} label={`Replace ${name} in the XI`}
          disabled={!canSwap}>Swap</LineupAction>}
      </>}
    </div> : <LineupAction action={full ? 'swapIn' : 'select'} args={[id]}
      label={`${full ? 'Swap into XI: ' : 'Select '}${name}`} disabled={unavailable || swapping}>
      {full ? 'Swap' : 'Select'}
    </LineupAction>}
  </Tag>;
}

function OrderTools({swapping}) {
  return <div className="gccuiOrderTools" data-v9-xi-tools="react">
    <details className="g8disclosure"><summary>Order &amp; selection tools</summary>
      <div className="g8disclosurebody gccV9OrderActions">
        <LineupAction action="naturalOrder" args={[]} disabled={swapping}>Natural order</LineupAction>
        <button type="button" className="g8button g8danger" data-action="clearXI"
          data-args="[]" disabled={swapping}><span>Clear XI</span></button>
      </div>
    </details>
  </div>;
}

function SwapChoices({context, metric, outgoing, options}) {
  return <>
    <p className="g8swapcontext">{context}</p>
    <div className="g8swapchoices" data-v9-xi-swap="react">
      {options.map(({id, name, detail, score, tone, unavailable}) =>
        <button key={id} type="button" className="g8button g8swapchoice"
          data-action="swapSelectedWith" data-args={JSON.stringify([outgoing,id])} disabled={unavailable}>
          <span><b>{name}</b><small>{detail}</small></span>
          <strong aria-label={`${metric}: ${score ?? 'not a bowling option'}`}
            style={{'--rating-color':tone}}>{score ?? '—'}</strong>
        </button>
      )}
    </div>
    <div className="g8actions"><LineupAction action="close" args={[]}>Keep my XI</LineupAction></div>
  </>;
}

function AbilityMeter({label, value, tone}) {
  return <div className="gccAbilityMeter" style={{'--rating-color': tone}}>
    <span>{label}</span>
    <div className="gccAbilityTrack" role="img" aria-label={`${label} ${value} out of 99`}>
      <i style={{'--ability': `${value * 100 / 99}%`}}/>
    </div>
    <b>{value}</b>
  </div>;
}

function SkillMeters({ratings}) {
  return <div className="gccSkillMeters">{ratings.map(rating =>
    <AbilityMeter key={rating.label} {...rating}/>)}</div>;
}

function TeamAnalysis({heading, detail, eyebrow, overall, tone, cover, sectionTitle, primary, additional}) {
  return <section className="gccTeamAnalysis" data-v9-analysis="react">
    {heading ? <><h3>{heading}</h3><p>{detail}</p></> : <>
      <div className="gccAnalysisHeader">
        <span className="g8eyebrow">{eyebrow}</span>
        <div className="gccAnalysisOverall" style={{'--rating-color':tone}}>
          <strong>{overall}</strong><span>Overall</span>
        </div>
        <b className="gccAnalysisCover">{cover}</b>
      </div>
      <section className="gccAnalysisSection"><h3>{sectionTitle}</h3><SkillMeters ratings={primary}/></section>
      {additional.length > 0 && <details className="gccGuideDisclosure">
        <summary>More squad ratings</summary>
        <div className="gccGuideDisclosureBody"><SkillMeters ratings={additional}/></div>
      </details>}
    </>}
  </section>;
}

function VenueSummary({next, name, description, icon}) {
  return <section className="g8selectionground" data-v9-venue="react"
    aria-label={next ? 'Next match venue' : 'Home ground'}>
    <span aria-hidden="true" dangerouslySetInnerHTML={{__html:icon}}/>
    <div><span className="g8eyebrow">{next ? 'Next ground' : 'Home ground'}</span>
      <strong>{name}</strong><p>{description}</p></div>
  </section>;
}

function PitchBrief({description, signals, weather}) {
  return <div className="gccPitchBrief" data-v9-pitch="react">
    <div><h3>How the ground plays</h3><p>{description}</p></div>
    <dl className="gccPitchSignals">
      {signals.map(({label, value}) => <div key={label}><dt>{label}</dt><dd>{value}</dd></div>)}
    </dl>
    {weather && <footer><h3>{weather.label}</h3><p>{weather.read}</p></footer>}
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

function MatchPreview({year, round, home, away, ground, trait, weather, lineup, pitch, comparison, playIcon, editIcon}) {
  return <>
    <div className="g8preflight" data-v9-preview="react">
      <span className="g8previewround">{year} · Round {round}</span>
      <div className="g8previewteams">
        <PreviewClub club={home}/><span className="g8previewversus">v</span><PreviewClub club={away}/>
      </div>
      <section className="g8previewvenue"><h3>{ground}</h3><p>{trait}</p>{weather && <span>{weather}</span>}</section>
      <section className="gccMatchTactics" aria-labelledby="gccMatchTacticsHeading">
        <header><h3 id="gccMatchTacticsHeading">Match tactics</h3></header>
        <div className="gccTacticsGrid">{matchPhases.map(([key, label, overs]) =>
          <label key={key}><span className="gccTacticsPhase"><b>{label}</b><small>Overs {overs}</small></span>
            <select id={`gccCaptaincy-${key}`} data-captaincy-plan={key}>
              <option value="matchup">Match-ups</option><option value="control">Hold the rate</option>
              <option value="attack">Hunt wickets</option>
            </select>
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

function LiveScoreboard({phase, sides, context}) {
  return <header className="gccui gccuiLiveScoreboard" data-v9-scoreboard="react">
    <h1 className="gccuiLivePhase">{phase}</h1>
    <div className="gccuiLiveSides">{sides.map(({site, name, active, waiting, score, detail, colour, ink, badge}) =>
      <section key={site} className={`gccuiLiveSide${active ? ' is-batting' : ''}`}
        style={{'--side':colour,'--side-ink':ink}} aria-label={`${site} · ${name}`}>
        <header><ClubMark markup={badge}/><div><span>{site} · {active ? 'Batting' : 'Bowling'}</span><h2>{name}</h2></div></header>
        <div><strong className={waiting ? 'gccuiWaitingScore' : undefined}>{score}</strong> <span>{detail}</span></div>
      </section>)}</div>
    <p className="gccuiLiveEquation">{context}</p>
  </header>;
}

function MatchAction({action, label, primary = false}) {
  return <button type="button" className={`g8button ${primary ? 'g8primary' : 'g8ghost'}`}
    data-action={action} data-args="[]"><span>{label}</span></button>;
}

function TossChoice({pitch}) {
  return <div data-v9-toss="react">
    <p className="gccuiOpenQuestion">{pitch}</p>
    <div className="g8actions">
      <MatchAction label="Bat" action="tossBat" primary/>
      <MatchAction label="Field" action="tossField"/>
    </div>
  </div>;
}

function PreMatch({round, toss, headline, venue, selection}) {
  return <div className="gccui gccuiPreMatch" data-v9-prematch="react">
    <section className="gccuiPanel gccuiPreMatchPanel" aria-label={toss ? 'Toss result' : 'Batting order'}>
      <p className="gccuiTossRound">{round}</p>
      <h1>{headline}</h1>
      <p className="gccuiTossVenue">{venue}</p>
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

function LiveDelivery({announcement, deliveryKey, tone, tag, ball, commentary, over, events}) {
  return <section className="gcc-delivery" data-v9-delivery="react">
    <div className="gcc-sr" data-key="live-score-status" role="status" aria-atomic="true">
      <span className="g8liveread">{announcement}</span>
    </div>
    <div className={`gcc-moment gcc-${tone}`} data-key={deliveryKey}>
      {tag && <strong className={`gcc-event${tag.length > 2 ? ' gcc-word' : ''}`}
        aria-hidden="true">{tag}</strong>}
      <div><span className="g8eyebrow">{ball}</span><h2>{commentary}</h2></div>
    </div>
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

function ScoreTable({kind, index, label, columns, children}) {
  return <div className="g8tablewrap"><table className={`g8table gcc-${kind.toLowerCase()}`} aria-label={label}>
    <caption id={`gcc-book-${index}-${kind.toLowerCase()}`} tabIndex={-1}>{kind}</caption>
    <thead><tr>{columns.map(col => <th key={col} scope="col">{col}</th>)}</tr></thead>
    <tbody>{children}</tbody>
  </table></div>;
}

function InningsCard({innings, index}) {
  const {club, ink, display, batting, bowling, opposition, extras, dnb, fall} = innings;
  return <section className="gcc-scoreinnings" style={{'--innings-club':club.c,'--innings-ink':ink}}>
    <header><h2>{club.name}</h2><strong>{display.score} <small>({display.overs})</small></strong></header>
    <ScoreTable kind="Batting" index={index} label={`${club.name} batting`} columns={['Batter','R','B','4','6','SR']}>
      {batting.map((b, row) => <React.Fragment key={row}>
        <tr><th scope="row">{b.player.name}<small className="gccDismissalInline">{b.dismissal}</small></th>
          <td><b>{b.runs}</b></td><td>{b.balls}</td><td>{b.fours}</td><td>{b.sixes}</td>
          <td>{b.balls ? (b.runs * 100 / b.balls).toFixed(1) : '–'}</td></tr>
        <tr className="gccDismissalRow" aria-hidden="true"><td colSpan={6}>{b.dismissal}</td></tr>
      </React.Fragment>)}
    </ScoreTable>
    <p className="gcc-extras">
      <span className="gcc-extras-total">Extras <b>{extras}</b></span>
      {dnb.length > 0 && <span className="gcc-extras-dnb">Did not bat: {dnb.join(', ')}</span>}
    </p>
    <div className="gcc-fow"><h3>Fall of wickets</h3><p>
      {fall === null ? 'Delivery detail unavailable for this older match.' : fall.length
        ? fall.map(({wicket, runs, overs}, row) => <React.Fragment key={row}>
          {row > 0 && ' '}<span>{wicket}–{runs} <small>({overs})</small></span>
        </React.Fragment>) : 'No wickets fell.'}
    </p></div>
    <ScoreTable kind="Bowling" index={index} label={`${opposition} bowling against ${club.name}`}
      columns={['Bowler','O','R','W','Econ']}>
      {bowling.map((b, row) => <tr key={row}><th scope="row">{b.player.name}</th><td>{b.overs}</td>
        <td>{b.runs}</td><td><b>{b.wickets}</b></td><td>{b.balls ? (b.runs * 6 / b.balls).toFixed(2) : '–'}</td></tr>)}
    </ScoreTable>
  </section>;
}

function Scorebook({innings}) {
  return <>
    <nav className="gccScorebookJump" aria-label="Scorecard sections" data-v9-scorebook="react">
      {innings.map(({club}, index) => <div key={club.abbr}>
        <strong>{club.name}</strong>
        {['Batting','Bowling'].map(kind => <button key={kind} type="button" className="g8button g8ghost g8small"
          data-action="scorebookJump" data-args={JSON.stringify([index,kind.toLowerCase()])}
          aria-label={`${club.name} innings: ${kind.toLowerCase()}`}><span>{kind}</span></button>)}
      </div>)}
    </nav>
    {innings.map((card,index) => <InningsCard key={index} innings={card} index={index}/>)}
  </>;
}

function ResultSummary({tied, detail, lost, taken, showNote}) {
  return <section className="g8matchsummary" data-v9-result-summary="react">
    <h2>{tied ? 'Decided in the Super Over' : 'Where the innings differed'}</h2>
    <p>{detail}</p><span>{lost} wickets lost · {taken} taken</span>
    {showNote && <small>Largest rate gap among phases with six or more balls per side.</small>}
  </section>;
}

function PhaseTeam({team}) {
  return <span className="g8phasenametag" style={{'--team-color':team.colour,'--team-ink':team.ink}}>
    {team.abbr}
  </span>;
}

function ResultAnalysis({phases, own, opponent, standout, weather}) {
  return <section className="g8sheet g8resultread" data-v9-result-analysis="react">
    <span className="g8eyebrow">How the innings compared</span>
    <div className="g8phasecards">{phases.map(({label, yours, theirs, balls, opponentBalls, note}, index) => {
      const scale = Math.max(1, yours, theirs);
      return <article className="g8phasecontest" key={index}>
        <span className="g8eyebrow">{label}</span>
        <div className="g8phasescore"><PhaseTeam team={own}/><b>{balls ? yours : '–'}</b>
          <span>v</span><b>{opponentBalls ? theirs : '–'}</b><PhaseTeam team={opponent}/></div>
        <div className="g8phasebars" aria-hidden="true">
          <i style={{'--phase':`${yours * 100 / scale}%`,'--phase-club':own.colour}}/>
          <i style={{'--phase':`${theirs * 100 / scale}%`,'--phase-club':opponent.colour}}/>
        </div>
        <p>{note}</p>
        <details className="g8phasefine"><summary>Balls and scoring rate</summary>
          <span className="g8phasecontext">{balls} v {opponentBalls} balls · {balls ? (yours * 6 / balls).toFixed(2) : '–'} v {opponentBalls ? (theirs * 6 / opponentBalls).toFixed(2) : '–'} runs/over</span>
        </details>
      </article>;
    })}</div>
    <p className="g8fine">Your innings is shown first. Scoring rates describe what happened; wickets, targets and conditions also shape the result.</p>
    {standout && <p><b>{standout.player.name}</b> · {standout.line}</p>}
    {weather && <p>{weather.label} · {weather.read}</p>}
  </section>;
}

function SuperOvers({rounds, legacy}) {
  if (!rounds) return legacy ? <p className="g8fine" data-v9-super-over="legacy">This older match used the previous tied-match resolution.</p> : null;
  return <section className="g8superover" data-v9-super-over="react">
    <span className="g8eyebrow">{rounds.length > 1 ? 'Super Overs' : 'Super Over'}</span>
    {rounds.map(({innings}, index) => <div className="g8tieblock" key={index}>
      <h3>Tie-break {index + 1}</h3>
      {innings.map(i => <React.Fragment key={i.club.abbr || i.club.name}>
        <div className="g8statrow"><b>{i.club.name}</b><span>{i.total}/{i.wickets} · {i.balls} balls</span></div>
        <p className="g8fine">Bowled by {i.bowler.name} · {i.deliveries.map(d => d.wicket ? 'W' : d.runs).join(' · ')}</p>
      </React.Fragment>)}
    </div>)}
    <p className="g8fine">Six legal balls or two wickets. A successful chase ends early; tied overs are replayed. Tie-break figures are separate from season statistics.</p>
  </section>;
}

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

function ResultTop({year, nextAction, nextLabel}) {
  return <div className="gccuiResultTop" data-v9-result="react">
    <ScreenHeading kicker={year} title="Match result"/>
    <div className="gccuiResultActions">
      <MatchAction action="resultScorecard" label="Scorebook"/>
      <MatchAction action={nextAction} label={nextLabel} primary/>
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

function ResultScoreCard({outcome, status, glyph, context, winner, margin, sides, tieBreak, decision}) {
  return <section className={`gccui gccuiScorecard${outcome ? ' ' + outcome : ''}`} data-v9-result-score="react">
    <div className="gccuiScoreContext">
      <strong><span className="gccV9RoleIcon" dangerouslySetInnerHTML={{__html:glyph}}/>{status}</strong>
      <span>{context}</span>
    </div>
    <h2 className="gccuiResultHeadline"><span>{winner} won</span> <span className="gccuiResultMargin">{margin}</span></h2>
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
      >{<ManagementConsequences data={consequences}/>} </section>}
    <div className="gccuiFinalActions">{actions.map(({label, action, args, primary}) =>
      <button key={action} type="button" className={`g8button ${primary ? 'g8primary' : 'g8ghost'}`}
        data-action={action} data-args={JSON.stringify(args)}><span>{label}</span></button>)}</div>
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
        <button key={index} type="button" className="g8button g8ghost" data-action="finalScorecard"
          data-args={JSON.stringify(['semis',index])}><span>Semi-final {index + 1} scorebook</span></button>)}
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

function ReleaseReview({id,name,before,after,vacancies,nextVacancies,warning,remaining}) {
  return <div data-v9-release="react">
    <p>Keeping this player needs no action. Releasing them returns them to the draft pool.</p>
    <div className="g8consequences">
      <div><span>Your squad</span><strong>{before} → {after}</strong></div>
      <div><span>Places to draft</span><strong>{vacancies} → {nextVacancies}</strong></div>
    </div>
    <p className="g8decisionwarning">{warning}</p>
    <p>{remaining} optional {remaining === 1 ? 'release' : 'releases'} would remain. Another club could draft this player. A confirmed release cannot be undone here.</p>
    <div className="g8actions">
      <MatchAction label="Keep player" action="close" primary/>
      <button type="button" className="g8button g8danger" data-action="confirmRelease"
        data-args={JSON.stringify([id])}><span>Release {name}</span></button>
    </div>
  </div>;
}

function TradeAssets({label, players, picks}) {
  return <section><span className="g8eyebrow">{label}</span>
    <div className="gccTradeAssetList">
      {players.map(({id,name,role,age,overall}) => <article key={id}><header><h3>{name}</h3>{overall!=null&&<strong className="g8rowrating" aria-label={`Current ability ${overall}`}>{overall}</strong>}</header><p>{role}{age!=null?` · Age ${age}`:''}</p></article>)}
      {picks.map(round => <article key={round}><b>Round {round} draft pick</b></article>)}
      {!players.length && !picks.length && <p>No assets</p>}
    </div>
  </section>;
}

function TradeReview({give, take, impact, mid, blocked}) {
  return <div data-v9-trade-review="react">
    <div className="g8exchangereview">
      <TradeAssets label="You give" {...give}/><span aria-hidden="true">⇄</span>
      <TradeAssets label="You receive" {...take}/>
    </div>
    <TradeRestrictions {...impact}/>
    <p className="g8dialogcontext">If accepted, {mid ?
      'review your XI before the next match.' : 'the listed assets change clubs immediately.'}</p>
    <div className="g8actions">
      <button className="g8button g8primary" type="button" data-action="confirmTrade"
        data-args="[]" disabled={blocked}><span>Confirm and send offer</span></button>
      <MatchAction label="Edit trade" action="editTrade"/>
    </div>
  </div>;
}

function TradeField({input, label, selected, options, card}) {
  return <div className="gccTradeField"><label>{label}<select aria-describedby="gccuiTradeStatus" data-input={input}
    key={`${input}:${selected ?? ''}`} defaultValue={selected ?? ''}>
    {options.map(({value,text}) => <option key={value} value={value}>{text}</option>)}
  </select></label>{card && <TradePlayerCard {...card}/>}</div>;
}

function TradeBuilder({context,rules,partner,status,sides,impact,blocked}) {
  return <div data-v9-trade-builder="react">
    <p className="g8dialogcontext">{context}</p>
    <details className="g8disclosure"><summary>Trade rules</summary>
      <div className="g8disclosurebody"><p className="g8fine">{rules}</p></div>
    </details>
    <div className="gccTradePartner"><TradeField {...partner}/></div>
    <p id="gccuiTradeStatus" className="gccuiScreenReader" role="status">{status}</p>
    <div className="gccTradePackage">
      {sides.map(({kind,label,icon,fields,note}) => <section key={kind} className={`gccTradeSide gccTradeSide-${kind}`}>
        <h3><ClubMark markup={icon}/>{label}</h3>
        {fields.map(field => <TradeField key={field.input} {...field}/>)}
        {note && <p className="g8fine">{note}</p>}
      </section>)}
    </div>
    <TradeRestrictions {...impact}/>
    <div className="g8actions">
      <button className="g8button g8primary" type="button" data-action="propose" data-args="[]" disabled={blocked}>
        <span>Review trade</span></button>
      <MatchAction label="Keep my squad" action="close"/>
    </div>
  </div>;
}

function TradeOutcome({message, accepted, incoming, outgoing, picksGiven, picksReceived, partner,
  tradesRemaining, departuresRemaining}) {
  return <div data-v9-trade-outcome={accepted ? 'accepted' : 'declined'}>
    <div id="g8tradeReply" className="g8notice" role="status">{message}</div>
    {accepted ? <>
      <div className="g8consequences">
        <div><span>Joins your squad</span><strong>{incoming.join(', ') || 'Draft picks'}</strong></div>
        <div><span>Leaves your squad</span><strong>{outgoing.join(', ') || 'Draft picks'}</strong></div>
      </div>
      {picksGiven.length > 0 && <p>Your {picksGiven.join(' and ')} {picksGiven.length === 1 ?
        'pick now belongs' : 'picks now belong'} to {partner}.</p>}
      {picksReceived.length > 0 && <p>You receive their {picksReceived.map(round => 'Round ' + round.slice(1)).join(' and ')} {picksReceived.length === 1 ? 'pick' : 'picks'}.</p>}
      <p>{tradesRemaining} trade{tradesRemaining === 1 ? '' : 's'} and {departuresRemaining} voluntary departure{departuresRemaining === 1 ? '' : 's'} left this season.</p>
      <div className="g8actions"><MatchAction label="Back to my squad" action="close" primary/></div>
    </> : <>
      <p>No players or picks moved. You can change the package or keep your side.</p>
      <div className="g8actions">
        <MatchAction label="Try another offer" action="editTrade" primary/>
        <MatchAction label="Keep my squad" action="close"/>
      </div>
    </>}
  </div>;
}

function DraftDrawReview({staying, retired, released, vacancies, rule}) {
  return <div data-v9-draw-review="react">
    <p><b>{staying} players stay with your club.</b> {retired} retired{released > 0 &&
      ` and ${released} ${released === 1 ? 'was' : 'were'} released`}.</p>
    <p>{vacancies ? `You have ${vacancies} vacant ${vacancies === 1 ? 'place' : 'places'} to fill in the draft.` :
      'Your list is full. Watch the other clubs draft, then choose your opening XI.'}</p>
    {rule&&<RuleNote {...rule}/>}
    <p>Your remaining players stay. Optional releases close now; trades remain open until you enter the draft.</p>
    <div className="g8actions">
      <MatchAction label="Confirm list · reveal order" action="annualDraw" primary/>
      <MatchAction label="Back to my squad" action="close"/>
    </div>
  </div>;
}

function DrawCard({position, club}) {
  const key = `order-${position - 1}`;
  if (!club) return <article data-key={key} className="g8club g8ordercard g8orderhidden">
    <div className="g8ordercover"><span>Drawing</span><b>{position}</b><small>Awaiting draw</small></div>
  </article>;
  return <article data-key={key} className={`g8club g8ordercard${club.mine ? ' g8ordermine' : ''}`}
    style={{'--accent':club.colour,'--order-ink':club.ink}}>
    <div className="g8orderrank"><span>Pick</span><b>{position}</b></div>
    <ClubMark markup={club.badge}/>
    <div className="g8orderidentity"><h3>{club.name}</h3>
      {club.mine && <b className="g8orderstatus">YOUR CLUB</b>}</div>
  </article>;
}

function DraftOrder({cards, trade}) {
  return <>
    <div className="g8clubgrid g8revealgrid g8ordergrid" data-v9-draw="react"
      >{cards.map((club,index) => <DrawCard key={index} position={index+1} club={club}/>)}</div>
    {trade && <div className="g8actions">
      <LineupAction action="trade" args={[false]}>Trade after the draw</LineupAction>
    </div>}
  </>;
}

function FinalSquad({players, ready}) {
  const cutting = !ready && players.length > 15;
  return <section className="g8sheet" data-v9-final-squad="react">
    <h2>{players.length}/15 players</h2>
    <ol className="g8roster">{players.map(({id,name,overall,role}) => <li key={id}>
      <div><b>{name} <span className="g8rowrating" aria-label={`Current player rating ${overall}`}>{overall}</span></b>
        <small>{role}</small></div>
      <button type="button" className="g8button g8small" data-action={cutting ? 'finalCut' : 'inspect'}
        data-args={JSON.stringify([id])} aria-label={cutting ? `Release ${name}` : `Scout ${name}`}>
        <span>{cutting ? 'Release' : 'Scout'}</span>
      </button>
    </li>)}</ol>
    <div className="g8actions">
      <button type="button" className="g8button g8primary" data-action={ready ? 'annualTeam' : 'lodgeList'}
        data-args="[]" disabled={!ready && players.length !== 15}>
        <span>{ready ? 'Name the opening XI' : 'Lodge the final fifteen'}</span>
      </button>
    </div>
  </section>;
}

function FinalCut({id,count}) {
  return <div data-v9-final-cut="react">
    <p>This older squad has {count} players. The limit is fifteen.</p>
    <div className="g8consequences">
      <div><span>Your squad</span><strong>{count} → {count-1}</strong></div>
      <div><span>Still above fifteen</span><strong>{count-15} → {Math.max(0,count-16)}</strong></div>
    </div>
    <p>The player returns to the draft pool. This corrects an oversized squad and does not open a new draft place.</p>
    <div className="g8actions">
      <MatchAction label="Keep player" action="close" primary/>
      <button type="button" className="g8button g8danger" data-action="confirmFinalCut"
        data-args={JSON.stringify([id])}><span>Confirm release</span></button>
    </div>
  </div>;
}

function CareerMetrics({items}) {
  return <dl className="gccHistoryMetrics">{items.map(([label,value]) =>
    <div key={label}><dt>{label}</dt><dd>{value}</dd></div>)}</dl>;
}

const headlineRecords = new Set(['Career runs','Career wickets','Highest score','Best bowling']);
function HistoryRecordCards({records}) {
  return <div className="gccHistoryRecordGrid">{records.map(r=><article className="gccHistoryRecord" key={r.label}>
    <span>{r.label}</span><strong>{r.name === 'No record yet' ? '–' : r.value}</strong><b>{r.name}</b>
  </article>)}</div>;
}
function HistoryDisclosure({label, children}) {
  return <details className="g8disclosure gccHistoryDisclosure"><summary>{label}</summary>
    <div className="g8disclosurebody">{children}</div></details>;
}
function HistoryRecords({records=[], legends=[], honours=[]}) {
  const core=records.filter(r=>headlineRecords.has(r.label));
  const other=records.filter(r=>!headlineRecords.has(r.label));
  return <div className="gccHistoryRecords" data-v9-history-records="react">
    <section aria-label="League records"><h2>League records</h2>
      <HistoryRecordCards records={core}/>
      {other.length>0 && <HistoryDisclosure label="More league records"><HistoryRecordCards records={other}/></HistoryDisclosure>}
      {!records.length && <p className="gccHistoryEmpty">No league records yet.</p>}
    </section>
    <HistoryDisclosure label="Club legends"><ul className="gccHistoryList">
      {legends.map((r,i)=><li key={i}><b>{r.name}</b><span>{r.detail}</span></li>)}
      {!legends.length && <li className="gccHistoryEmpty">No club legends yet.</li>}
    </ul></HistoryDisclosure>
    <HistoryDisclosure label="League honours"><ul className="gccHistoryList">
      {honours.map((r,i)=><li key={i}><b>{r.name}</b><span>{r.detail}</span></li>)}
      {!honours.length && <li className="gccHistoryEmpty">No league honours yet.</li>}
    </ul></HistoryDisclosure>
  </div>;
}
function ArchiveSeason({year,summary,stats}) {
  return <div data-v9-archive-season="react" style={{display:'contents'}}><p className="gccuiArchiveSeasonSummary">{summary}</p><div className="g8tablewrap gccuiArchiveTable"><table className="g8table"><caption>{year} · Club player records</caption><thead><tr>{[['Player','Player'],['M','Matches'],['Runs','Runs'],['Wkts','Wickets']].map(([label,name])=><th key={name} scope="col" aria-label={name}>{label}</th>)}</tr></thead><tbody>{stats.length?stats.map(t=><tr key={t.id}><th scope="row">{t.name}</th><td>{t.matches}</td><td>{t.runs}</td><td>{t.wickets}</td></tr>):<tr><td colSpan={4}>No player records were saved for this season.</td></tr>}</tbody></table></div></div>;
}
function SeasonProgress({data}) {return data?<p className="g8seasonprogress" data-v9-season-progress="react"><strong>{data.heading}</strong> {data.detail}</p>:null;}
function SeasonContributors({bat=[],bowl=[]}) {
  return <div className="g8contributors" data-v9-season-contributors="react">{[['WITH THE BAT',bat,'No batting record yet.'],['WITH THE BALL',bowl,'No bowling record yet.']].map(([label,rows,empty])=><section key={label}><span className="g8eyebrow">{label}</span>{rows.length?rows.map((r,i)=><div className="g8statrow" key={i}><span>{r.name}</span><b>{r.detail}</b></div>):<p>{empty}</p>}</section>)}</div>;
}
function InningsSpotlight({bat,bowl}) {return <div className="g8spotlights" data-v9-innings-spotlight="react">{bat&&<article className="g8spotlight g8batspot"><span className="g8eyebrow">LED THE INNINGS</span><h3>{bat.name}</h3><strong>{bat.score}<small>{bat.small}</small></strong><p>{bat.detail}</p></article>}{bowl&&<article className="g8spotlight g8bowlspot"><span className="g8eyebrow">{bowl.label}</span><h3>{bowl.name}</h3><strong>{bowl.score}<small>{bowl.small}</small></strong><p>{bowl.detail}</p></article>}</div>;}
function ClubHistory({club, seasons, metrics, records}) {
  return <div className="gccHistory" data-v9-history="react">
    <header className="gccHistoryHeader">
      <div><span className="g8eyebrow">Club archive</span><h1>Club history</h1></div>
      <div className="g8actions"><MatchAction action="archiveBack" label="Return to career"/></div>
    </header>
    <section className="gccHistorySummary" aria-label="Career record">
      <h2>{club}</h2><p>{seasons.length} completed {seasons.length === 1 ? 'season' : 'seasons'}</p>
      <CareerMetrics items={metrics}/>
    </section>
    <HistoryDisclosure label="League records & club legends"><HistoryRecords {...records}/></HistoryDisclosure>
    <section className="gccHistorySeasons" aria-label="Season history">
      <h2>Season history</h2>
      {seasons.length ? <div className="gccHistorySeasonGrid">{seasons.map(({year,title,record,champion}) =>
        <article className={`gccHistorySeason${title==='Champions'?' is-champion':''}`} key={year}>
          <header><strong>{year}</strong><h3>{title}</h3></header>
          <p>{record}</p>
          {champion && <p className="gccHistoryChampion">{champion} champions</p>}
          <button className="g8button g8ghost" type="button" data-action="archiveSeason" data-args={JSON.stringify([year])}
            aria-label={`Open ${year} season`}><span>Open season</span></button>
        </article>)}</div> : <p className="gccHistoryEmpty">The archive opens when your first season is complete.</p>}
    </section>
  </div>;
}

function Legacy({club,metrics, losses, rating, stadium}) {
  return <section className="g8hero gccHistoryLegacy" data-v9-legacy="react">
    <div className="gccHistoryLegacyBody"><span className="g8eyebrow">2008–2026 · Career complete</span>
      <h1>The club<br/>remembers.</h1>
      <p>Nineteen seasons. Every selection, every title, every player who wore your colours is part of this club now.</p>
      <section className="gccHistorySummary" aria-label="Final career record">
        {club && <h2>{club}</h2>}<CareerMetrics items={metrics}/>
        <div className="gccLegacyRating"><span>Legacy rating</span><strong>{rating}<small> / 1000</small></strong></div>
      </section>
      <div className="g8actions"><MatchAction action="archive" label="Read your history" primary/>
        <MatchAction action="home" label="Back to title"/></div>
    </div>
    <div className="g8heroart" dangerouslySetInnerHTML={{__html:stadium}}/>
  </section>;
}

const leagueFormat = ['8 CLUBS','15-PLAYER DRAFT','19 SEASONS'];

function TitleScreen({saved, resumeNote, colour, ink, stadium, icon}) {
  return <section className="g8hero" data-v9-title="react">
    <div className="g8welcomepanel">
      <span className="g8gccsignature" aria-hidden="true">GCC</span>
      <span className="g8panelart" aria-hidden="true" dangerouslySetInnerHTML={{__html:icon}}/>
      <span className="g8eyebrow">Build a T20 dynasty · 2008–2026</span>
      <h1 className="gccBrandTitle">
        <button type="button" className="gccBrandStart" data-action="play" data-args="[]"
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
        {saved && <button type="button" className="g8button g8primary g8continueclub" data-action="continue"
          style={{'--resumeclub':colour,'--resumetext':ink,'--gcc-accent':'var(--resumeclub)',
            '--gcc-accent-ink':'var(--resumetext)','--club-ink':'var(--resumetext)'}}>
          <span className="g8continuelabel">Continue career</span><span className="g8resumemeta">{resumeNote}</span>
        </button>}
        <button type="button" className={`g8button ${saved ? 'g8ghost' : 'g8primary'}`} data-action="play" data-args="[]">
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

function SelectionDesk({kicker, count, rating, returnLabel, problem, openQuestion, swapping}) {
  return (
    <div className="gccuiSelectionHeader gccV9SelectionDesk" data-v9-selection="react">
      <header className="gccV9SelectionTitle">
        <span>{kicker}</span>
        <h1>Name your XI</h1>
        {openQuestion && <p role="status">{openQuestion}</p>}
      </header>
      <section className="gccuiSelectionStatus" aria-label="XI selection progress and confirmation">
        <div><strong>{count}/11</strong><span>Selected</span></div>
        <div>{rating ? <Rating {...rating}/> : <strong>–</strong>}<span>XI rating</span></div>
        <div className="gccuiSelectionActions">
          <button type="button" className="g8button g8ghost" data-action="teamAnalysis" data-args="[]"
            aria-label="Team analysis for selected XI" disabled={swapping}><span>View analysis</span></button>
          <button type="button" className="g8button g8primary" data-action="lodge" data-args="[]"
            disabled={Boolean(problem) || swapping}><span>{returnLabel}</span></button>
        </div>
        {problem && <p className="gccuiSelectionBlocker" role="status">{problem}</p>}
      </section>
    </div>
  );
}

// The existing game owns events, focus reconciliation and saves during this pilot.

function HudButton({label, action, args = [], className = 'gccMenuItem', icon, current, children}) {
  return <button type="button" className={className} data-action={action}
    data-args={JSON.stringify(args)} aria-current={current ? 'page' : undefined}>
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
    </div> : status.recovery ? <div className="g8savepending" role="status">{status.recovery}</div> : null}
  </div>;
}

function GameHud({club, seasonLabel, menuItems, careerItems, saveStatus}) {
  return <>
    <div className="g8hudclub">
      <HudButton action="home" args={[]} className="g8brand" label="Global Champions Cricket home">
        <svg className="gccBrandMini" viewBox="0 0 1222 1287" aria-hidden="true"><use href="#gcc-brand-crest"/></svg>
      </HudButton>
      {club && <><HudClubBadge club={club}/><div><strong>{club.name}</strong><small>{seasonLabel}</small></div></>}
    </div>
    <p className="g8headerslogan">BUILD YOUR XI. <span>LEAVE A LEGACY.</span></p>
    <nav aria-label="Game menu"><details className="gccUtilityMenu">
      <summary>Menu</summary>
      <div>{menuItems.map(item => <HudButton key={item.action} {...item}/>)}</div>
    </details></nav>
    {careerItems.length > 0 && <nav className="g8careernav" aria-label="Season navigation">
      {careerItems.map(item => <HudButton key={item.key} label={item.label} action="careerSection"
        args={[item.key]} className={`g8button g8navitem ${item.selected ? 'selected' : ''}`}
        icon={item.icon} current={item.selected}/>) }
    </nav>}
    <HudSaveStatus status={saveStatus}/>
  </>;
}



function DialogClose({title}) {
  return <button type="button" className="g8dialogclose" data-action="close" data-args="[]"
    aria-label={`Close ${title}`}>×</button>;
}

function PlayerButton({label,action,args=[],className='',disabled=false,id,pressed,icon,ariaLabel}) {
  return <button type="button" id={id} className={`g8button ${className}`} data-action={action} data-args={JSON.stringify(args)} disabled={disabled} aria-pressed={pressed} aria-label={ariaLabel}>{icon&&<ClubMark markup={icon}/>} {action!=='move'&&<span>{label}</span>}</button>;
}
function PlayerHeader({title,body}) {
  return <header className="g8modalhead gccuiProfileHead" data-v9-player-header="react">
    <ScoutIdentity {...body.identity} title={title}/><DialogClose title={title}/>
    <div className="gccuiDossierRail"><div className="gccuiProfileViews" role="group" aria-label="Player report views">
      {body.views.map(([key,label])=><PlayerButton key={key} label={label} action="playerTab" args={[key]} className={`g8ghost ${body.tab===key?'selected':''}`} id={`gccuiProfileView-${key}`} pressed={body.tab===key}/>)}
    </div><div className="gccuiDossierActions"><div className="g8actions g8playerdecision">{body.actions.map(a=><PlayerButton key={a.action} {...a}/>)}</div></div></div>
  </header>;
}
function PlayerSkills({core,details}) {
  return <div className="g8playerdetail" data-v9-player-skills="react"><SkillMeters ratings={core}/><details className="gccGuideDisclosure"><summary>Detailed attributes</summary><div className="gccGuideDisclosureBody"><SkillMeters ratings={details}/></div></details></div>;
}
function PlayerPhases({groups}) {
  return <details className="g8disclosure" data-v9-player-phases="react"><summary>Innings phases</summary><div className="g8disclosurebody"><div className="g8playerphases">{groups.map(g=><section key={g.title}><h3><ClubMark markup={g.icon}/>{g.title}</h3><div>{g.values.map(v=><div key={v.label} className="g8phasetile"><span>{v.label}</span><strong style={{'--rating-color':v.tone}}>{v.value}</strong></div>)}</div></section>)}</div></div></details>;
}
function RecordTiles({rows}) {return <div className="g8recordstats">{rows.map(([label,value])=><div key={label}><strong>{value}</strong><span>{label}</span></div>)}</div>;}
function PlayerRecord({record}) {
  if(!record)return null;
  return <section className="g8gccrecord" data-v9-player-record="react"><h3><ClubMark markup={record.icon}/>Record</h3><span className="g8recordyear">{record.latest} season{record.latest!==record.current?' · most recent':''}</span><RecordTiles rows={record.season}/>{record.career&&<><span className="g8recordyear gccuiCareerLabel">GCC career · {record.span}</span><RecordTiles rows={record.career}/></>}<details className="gccuiCareerRates"><summary>Career averages &amp; scoring</summary><RecordTiles rows={record.rates}/><p className="g8fine">GCC matches only. Batting average uses dismissals; economy uses legal bowling balls.</p></details></section>;
}
function ManagementAction({label,action,args,disabled=false,primary=false,small=false,describedBy}) {
  return <button type="button" className={`g8button ${primary?'g8primary':'g8ghost'}${small?' g8small':''}`} data-action={action} data-args={JSON.stringify(args)} disabled={disabled} aria-describedby={describedBy}><span>{label}</span></button>;
}
function PlayerManagement({id,title,medical,reasons,commitment,actions,moveNote,rotation,blocked,context,choices}) {
  return <section className="g8relationship gccuiManagementFocus" aria-label="Player management" data-v9-player-management="react">
    <header><h3>{title}</h3></header>{medical&&<p className="gccuiManagementMedical">{medical}</p>}
    {reasons&&<p className="g8concernreason"><b>Why this matters</b> {reasons}</p>}
    {commitment&&<div className={`g8commitment ${commitment.status}`}><b>{commitment.label}</b><span>{commitment.terms}</span></div>}
    <div className="g8managementactions">{actions.map(a=><ManagementAction key={a.action+JSON.stringify(a.args)} {...a}/>)}</div>
    {moveNote&&<p>{moveNote}</p>}
    {rotation&&<section className="g8rotationconversation" aria-label="Selection conversation"><h4>Talk about selection</h4>{rotation.explained?<p>Rotation explained. {rotation.grace?`${rotation.grace} fully fit omission${rotation.grace===1?'':'s'} of breathing room remaining.`:'Further omissions can increase selection pressure again.'} Opportunities are still needed to resolve the concern.</p>:<><p>Explain why he is out of the XI. The next two fully fit omissions will not add selection pressure. This does not resolve a transfer request.</p><ManagementAction label="Explain squad rotation" action="managePlayer" args={[id,'rotation']} disabled={blocked||!!rotation.problem}/>{rotation.problem&&<p className="g8managementnote">{rotation.problem}</p>}</>}</section>}
    <details className="gccuiManagementContext"><summary>Role, form &amp; relationship context</summary><p>{context.description}</p><dl className="g8playercontext">{[['Form',context.form],['Fitness',context.fitness],['Trust',context.trust]].map(([label,value])=><div key={label}><dt>{label}</dt><dd>{value}</dd></div>)}</dl>{context.batting&&<p className="g8recentform"><b>Recent innings</b> {context.batting}</p>}{context.bowling&&<p className="g8recentform"><b>Recent spells</b> {context.bowling}</p>}{!context.batting&&!context.bowling&&<p className="g8recentform">No performances recorded this season yet.</p>}<p className="g8managementnote">Use these commitments when they matter. Broken commitments damage trust; unresolved concerns can lead to a transfer request.</p></details>
    {choices&&<details className="g8commitmentoptions gccuiOptionalPromises"><summary>Make an optional commitment</summary><div className="gccuiOptionalPromiseBody"><p>Choose a promise you can keep. Breaking it damages trust.</p><p className="g8commitmentpause">Medical absences pause commitments. A selected player who is being managed medically is not assessed against the promise.</p><div className="g8commitmentchoices">{choices.map(({kind,label,terms})=>{const desc=`g8commitment-${id}-${kind}`;return <div className="g8commitmentchoice" key={kind}><p id={desc}>{terms}</p><ManagementAction label={label} action="managePlayer" args={[id,kind]} disabled={blocked} describedBy={desc}/></div>})}</div></div></details>}
  </section>;
}
function DevelopmentChanges({changes}) {
  return <ul className="gccDevSkills">{changes.map(c=><li key={c.label}><span>{c.label}</span><span className="gccDevTransition">{c.from} → {c.to}</span><b className={c.delta>0?'gccDevUp':c.delta<0?'gccDevDown':''}>{c.delta>0?'+':''}{c.delta}</b></li>)}</ul>;
}
function DevelopmentRow({name,delta,from,to,recorded,changes}) {
  const tone=delta>0?'gccDevUp':delta<0?'gccDevDown':'gccDevSteady';
  return <article className="gccDevRow" data-v9-development-row={delta>0?'improved':delta<0?'declined':'steady'}>
    <header><b className="gccDevName">{name}</b><span className="gccDevOverall" aria-label={`Overall ${from} to ${to}`}><span className="gccDevTransition">{from} →</span> <strong>{to}</strong></span><b className={`gccDevDelta ${tone}`} aria-label={`Overall change ${delta}`}>{delta>0?'+':''}{delta}</b></header>
    {changes.length?<details className="gccDevDetail"><summary>{changes.length} skill {changes.length===1?'change':'changes'}</summary><DevelopmentChanges changes={changes}/></details>:<p className="gccDevNote">{recorded?'No recorded skill changes.':'Skill history unavailable.'}</p>}
  </article>;
}
function DevelopmentPanel({data}) {
  if(!data)return null;
  const {year,top,rows}=data,up=rows.filter(r=>r.delta>0).length,down=rows.filter(r=>r.delta<0).length;
  const highlights=new Set(top.map(r=>r.id)),remaining=rows.filter(r=>!highlights.has(r.id));
  return <section className="gccDevPanel" data-v9-development="react"><header className="gccDevHeading"><span>{year} · PLAYER DEVELOPMENT</span><h3>How your players changed</h3><p>Permanent overall ability of {rows.length} returning {rows.length===1?'player':'players'}. Form and fitness are separate.</p></header>
    <dl className="gccDevSummary">{[['Improved',up,'gccDevUp'],['Unchanged',rows.length-up-down,'gccDevSteady'],['Declined',down,'gccDevDown']].map(([label,count,tone])=><div key={label}><dt>{label}</dt><dd className={tone}>{count}</dd></div>)}</dl>
    {top.length?<div className="gccDevGroup"><h4>Notable changes</h4><div className="gccDevGrid">{top.map(r=><DevelopmentRow key={r.id} {...r}/>)}</div></div>:<p className="gccDevNote">No changes of two points or more.</p>}
    {remaining.length>0&&<details className="gccDevAll"><summary>{top.length?'Other returning players':'Returning players'} · {remaining.length}</summary><div className="gccDevGrid">{remaining.map(r=><DevelopmentRow key={r.id} {...r}/>)}</div></details>}
  </section>;
}
function ManagementConsequences({data}) {if(!data)return null;const {events,urgent,concerns,positive}=data,n=events.length;return <section className={`g8dressingroom gccuiConsequences ${urgent?'has-urgent':''}`} aria-label="Match management consequences" data-v9-consequences="react"><header><span className="g8eyebrow">BEYOND THE SCORE</span><h2>What this changes</h2></header>{n?<><p className="gccuiConsequenceCount"><strong>{n} management consequence{n===1?'':'s'}</strong>{urgent?` · ${urgent} urgent`:''}{concerns?` · ${concerns} role or selection concern${concerns===1?'':'s'}`:''}{positive?` · ${positive} positive`:''}</p>{urgent>0&&<p className="gccuiConsequenceAlert">A commitment was not met or a player requested a move. Review the changes before continuing.</p>}<details className="gccuiConsequenceList"><summary>{n===1?'Review this consequence and affected player':`Review all ${n} consequences and affected players`}</summary><ol>{events.map((e,i)=><li key={i}><div><strong>{e.label}</strong><p>{e.text}</p></div>{e.player&&<ManagementAction label={`Review ${e.player.name}`} action="manageInspect" args={[e.player.id]} small/>}</li>)}</ol></details></>:<p className="gccuiConsequenceQuiet">No new management consequences recorded for this match.</p>}</section>}
function PlayerReport({name,order,tab,views,skills,phases,record,management}) {
  return <>{order&&<section className="g8ordereditor"><span>Batting position {order.position+1}</span><div className="g8actions"><PlayerButton label="↑" ariaLabel="Move batter up" icon={order.upIcon} action="move" args={[order.id,-1]} className="g8small" disabled={order.position===0}/><PlayerButton label="↓" ariaLabel="Move batter down" icon={order.downIcon} action="move" args={[order.id,1]} className="g8small" disabled={order.position===order.total-1}/><PlayerButton label="Move to bench" action="remove" args={[order.id]} className="g8small"/></div></section>}<section className="gccuiProfilePanel" aria-label={`${views.find(([key])=>key===tab)[1]} for ${name}`} data-v9-player-report="react">{tab==='management'?<PlayerManagement {...management}/>:<div className="gccuiProfileOverview"><PlayerSkills {...skills}/><PlayerPhases groups={phases}/><PlayerRecord record={record}/></div>}</section></>;
}
function DraftSummary({available,rating,tone}) {
  return <section className="g8draftsummary g8draftscore" aria-label="Best XI" data-v9-draft-summary="react"><div className="g8draftscorevalue" style={{'--rating-color':tone}}><strong>{rating}</strong></div><div><h3>Best XI</h3><p>{available<11?`From ${available} player${available===1?'':'s'} so far`:'Best XI from this squad'}</p></div></section>;
}
function DraftAnalysis({club,figures,analysis}) {
  return <section className="gccSquadAnalysis" data-v9-draft-analysis="react"><header className="gccSquadOverview"><div><h3>{club}</h3></div></header><div className="gccSquadFigures">{figures.map(([label,value])=><div key={label}><span>{label}</span><strong>{value}</strong></div>)}</div>{analysis?<TeamAnalysis {...analysis}/>:<section className="gccSquadForm"><h3>Build a balanced squad</h3><p>Pick a recognised keeper, batting for different stages of the innings, and enough bowlers to cover 20 overs.</p></section>}</section>;
}
function RecentPicks({picks}) {
  return <div className="g8pickhistory" data-v9-recent-picks="react">{picks.length?picks.map((p,i)=><article key={i} style={{'--pickclub':p.colour}}><span className="g8picknumber">Pick {p.number}</span><b>{p.name}</b>{p.badge?<ClubMark markup={p.badge}/>:<span>{p.abbr}</span>}</article>):<p>No selections yet. Each club’s picks will appear here.</p>}</div>;
}
const guideLinks = [['how','How to play'],['howItWorks','How it works'],
  ['breakawayStory','The breakaway story'],['nerdGuide','Stuff for nerds']];

function GuideIntro({kicker,heading,copy,opening}) {
  return <header className="g8guideintro">
    <span className="g8eyebrow">{kicker}</span><h3>{heading}</h3>
    {copy && <p>{copy}</p>}{opening && <p className="g8storyopening">{opening}</p>}
  </header>;
}

function ProfileBody({clubName,stats}) {
  return <>
    <article className="g8guide" data-v9-dialog-body="profile">
      <GuideIntro kicker="CAREER PROFILE" heading={clubName || 'Your first season awaits'} copy={clubName
        ? 'These stats cover completed seasons in the career saved in this browser.'
        : 'Choose a club to begin. Your completed seasons and results will appear here.'}/>
      {stats.length > 0 && <div className="g8guidegrid">{stats.map(([label,value]) =>
        <section className="g8guidecard gccProfileStat" key={label}><h3>{label}</h3><strong>{value}</strong></section>)}
      </div>}
    </article>
    <footer className="g8guidefooter"><MatchAction action="close" label="Back to game" primary/></footer>
  </>;
}

function GuideCards({cards}) {
  return cards.map(({heading,copy,icon,number}) =>
    <section className="g8guidecard" key={heading}>
      <div className="g8guidecardhead">
        {number ? <span className="g8guidenumber">{number}</span> : <ClubMark markup={icon}/>}
        <h3>{heading}</h3>
      </div>
      <p>{copy}</p>
    </section>);
}

function GuideBody({active,sectionClass,gridClass,intro,cards,rules,icons}) {
  return <>
    <article className={sectionClass ? `g8guide ${sectionClass}` : 'g8guide'} data-v9-dialog-body={active}>
      <GuideIntro {...intro}/>
      <div className={gridClass}><GuideCards cards={cards}/></div>
      {rules.length > 0 && <div className="g8guiderules">{rules.map(rule =>
        <details className="gccGuideDisclosure" key={rule.heading}>
          <summary>{rule.heading}</summary>
          <div className="gccGuideDisclosureBody">
            <div className="g8rulegrid"><GuideCards cards={rule.cards}/></div>
          </div>
        </details>)}</div>}
    </article>
    <footer className="g8guidefooter">
      <nav aria-label="Game guides">{guideLinks.map(([key,label]) =>
        <button key={key} type="button" className={`gccGuideNav ${key===active?'g8guidecurrent':''}`}
          data-action={key} data-args="[]" aria-label={label} aria-current={key===active?'page':undefined} disabled={key===active}>
          <ClubMark markup={icons[key]}/><span>{label}</span>
        </button>)}
      </nav>
      <MatchAction action="close" label="Back to game" primary/>
    </footer>
  </>;
}

function CareerChoice({resume}) {
  return <div className="gccV9CareerChoice" data-v9-career-choice="react">
    <div className="gccV9CareerChoiceCopy">
      {resume && <p>A saved career is available. Open it, or start again with a new club.</p>}
      <p>{resume ? 'Starting again replaces the saved career.' : 'Starting again replaces your saved dynasty.'}</p>
    </div>
    <div className="g8actions">
      <MatchAction action={resume ? 'continueSaved' : 'close'} label={resume ? 'Open saved career' : 'Keep career'}/>
      <MatchAction action="fresh" label="Start again" primary/>
    </div>
  </div>;
}
function ClubConfirm({name,colour,ink,badge,meta,identity,ground,trait,groundRead,plan,bands}) {
  return <div data-v9-club-confirm="react" style={{'--club-accent':colour}}><section className="g8clubidentity g8clubidentitypanel" aria-label={`${name} club identity`}><div className="g8clubmark"><ClubMark markup={badge}/></div><div className="g8clubmetastrip">{meta.map((text,i)=><span key={i}>{text}</span>)}</div>{identity&&<p className="g8clubidentitytext">{identity}</p>}</section><div className="g8clubbrief"><section className="g8sheet"><header className="g8briefhead"><span className="g8eyebrow">HOME GROUND</span><h3>{ground}</h3></header><div className="g8briefbody"><span className="g8groundtrait">{trait}</span><p>{groundRead}</p><div className="g8groundbands">{bands.map(b=><div className="g8conditionread" key={b.label}><div><b>{b.label}</b><strong>{b.band}</strong></div><div className="g8conditiongauge" role="img" aria-label={`${b.label}: ${b.band}`}><span style={{'--position':`${b.position}%`}}/></div><div className="g8conditionends">{b.ends.map((e,i)=><span key={i}>{e}</span>)}</div></div>)}</div></div></section><section className="g8sheet g8clubplan"><header className="g8briefhead"><span className="g8eyebrow">BUILD YOUR SIDE</span><h3>{plan.title}</h3></header><div className="g8briefbody"><ol className="g8clubpriorities">{plan.priorities.map(([title,note],i)=><li key={i}><span className="g8prioritynumber" aria-hidden="true">{i+1}</span><div><strong>{title}</strong><p>{note}</p></div></li>)}</ol></div></section></div><div className="g8actions g8clubconfirm" style={{'--gcc-accent':colour,'--gcc-accent-ink':ink}}><MatchAction action="confirmClub" label="Select club" primary/></div></div>;
}
function RatingDetail({value,explanation,overall,roles,keeping,options}) {
  return <div data-v9-rating-detail="react"><p>{value}/99 · {explanation}</p><p>XI ability {overall}/99 · Roles {roles}/99 · Keeping {keeping}/99</p>{options&&<div className="g8phaseoptions"><span className="g8eyebrow">LEADING OPTIONS · {options.squad?'SQUAD':'XI'}</span>{options.options.map(o=><div className="g8statrow" key={o.id}><b>{o.name}</b><AbilityMeter {...o.ability}/></div>)}<p className="g8fine">Available options, including managed-fitness effects. Team roles, conditions and workload still affect the match.</p></div>}</div>;
}
function InjuryCover({name,current,options}) {
  return <div data-v9-injury-cover="react"><p>{current?`${current} is unavailable. The new replacement takes over this cover spell.`:'Choose a fit temporary replacement.'} They stay until {name} is cleared to play. Selection in the XI remains your decision.</p><div className="g8board">{options.map(p=><article key={p.id} data-key={`player-${p.id}`} className={`g8player g8role-${p.role}`}><div className="g8playerhead"><div><small>{p.country} · {p.roleLabel} · Age {p.age}</small><h3>{p.name}</h3></div><strong className="g8rating" aria-label={`Current player rating ${p.overall} out of 99`} title="Current ability, out of 99">{p.overall}</strong></div><p className="g8cricketrole">{p.detail}</p><p className="g8fine">{p.fitness}</p><button type="button" className="g8button" data-action="signCover" data-args={JSON.stringify([p.id])}>Sign as cover</button></article>)}</div></div>;
}
const decisionDialogViews={swapChoices:SwapChoices,matchPreview:MatchPreview,tossChoice:TossChoice,
  releaseReview:ReleaseReview,tradeReview:TradeReview,tradeBuilder:TradeBuilder,tradeOutcome:TradeOutcome,
  drawReview:DraftDrawReview,finalCut:FinalCut,careerChoice:CareerChoice,clubConfirm:ClubConfirm,ratingDetail:RatingDetail,injuryCover:InjuryCover};
function DialogBody({body}) {
  const View=decisionDialogViews[body.kind];
  if(View)return <View {...body}/>;
  if(body.kind==='playerReport')return <PlayerReport {...body}/>;
  if(body.kind==='draftSquad')return <div className="gccuiDraftSquadReport"><DraftCompanion {...body}/></div>;
  if(body.kind==='draftAnalysis')return <DraftAnalysis {...body}/>;
  if(body.kind==='recentPicks')return <RecentPicks {...body}/>;
  if(body.kind==='teamAnalysis')return <><TeamAnalysis {...body.analysis}/><DevelopmentPanel data={body.development}/></>;
  if(body.kind==='archiveSeason')return <ArchiveSeason {...body}/>;
  if(body.kind==='seasonAverages')return <PlayerStatTables {...body}/>;
  if(body.kind==='profile')return <ProfileBody {...body}/>;
  if(body.kind==='scorebook')return <><Scorebook {...body}/><SuperOvers {...body.tieBreak}/></>;
  if(body.kind==='guide')return <GuideBody {...body}/>;
  throw Error(`Unsupported dialog kind: ${body.kind}`);
}
const ownsDialog=body=>body!=null&&typeof body==='object'&&(Object.hasOwn(decisionDialogViews,body.kind)||['playerReport','draftSquad','draftAnalysis','recentPicks','teamAnalysis','archiveSeason','seasonAverages','profile','scorebook','guide'].includes(body.kind));
function GameDialogShell({title, body}) {
  return <>
    {body.kind==='playerReport' ? <PlayerHeader title={title} body={body}/> :
      <header className="g8modalhead">
        <div><span className="g8eyebrow">GLOBAL CHAMPIONS CRICKET</span><h2 id="g8dialogTitle">{title}</h2></div>
        <DialogClose title={title}/>
      </header>}
      <div className="g8modalbody">
        <div id="g8dialogFeedback" className="g8notice" role="status" hidden/>
        <DialogBody key={body.kind} body={body}/>
      </div>
  </>;
}

// The dispatcher reads/restores focus synchronously after render.
const presentationRoots = new WeakMap();
function renderPresentation(container, element) {
  let root = presentationRoots.get(container);
  if (!root) {
    root = createRoot(container);
    presentationRoots.set(container, root);
  }
  flushSync(() => root.render(element));
}

function FoundationHeading({kicker, title, description, art, icon, actions}) {
  return <div className="g8heading">
    <span className="g8panelart" aria-hidden="true" dangerouslySetInnerHTML={{__html:art}}/>
    <div><span className="g8eyebrow g8iconlabel"><ClubMark markup={icon}/>{kicker}</span>
      <h1>{title}</h1>{description && <p>{description}</p>}</div>
    <div className="g8actions">{actions}</div>
  </div>;
}

function FoundationClub({club, index, choosing}) {
  return <article data-key={`club-${index}`}
    className={`g8club g8franchise${choosing ? ' g8selectable' : ''}${club.selected ? ' selected' : ''}`}
    style={{'--accent':club.colour,'--club-ink':club.ink,'--club-secondary':club.secondary}}>
    <div className="g8clubcover">
      <span className="g8clubwatermark" aria-hidden="true">{club.abbr}</span>
      <HudClubBadge club={club}/>
      <div className="g8clubticket"><span className="g8clubcompetition">{club.league}</span>
        <span className="g8clubentry">{club.selected ? 'YOUR SELECTION' : `CLUB ${index+1}`}</span></div>
    </div>
    <div className="g8clubbody">
      <div className="g8clublocation">{club.city} · {club.region}</div><h3>{club.name}</h3>
      <div className="gccuiClubMeta">{club.league} · {club.region}</div>
      <div className="g8clubground" title={club.ground}><div><ClubMark markup={club.groundIcon}/><strong>{club.shortGround}</strong></div></div>
      <div className="g8clubcardaction">{choosing ?
        <button type="button" id={`g8club-${index}`} className={`g8button${club.selected ? ' g8primary' : ''}`}
          data-action="club" data-args={JSON.stringify([index])} aria-pressed={club.selected}
          aria-label={club.selected ? `Selected club: ${club.name}. Open club guide` : `Open club guide for ${club.name}`}>
          <span>Club guide</span>
        </button> : <div className="g8clubcommit"><ClubMark markup={club.commitIcon}/><span>COMMITTED TO GCC</span></div>}
      </div>
    </div>
  </article>;
}

function RevealControls({kind,count,running,speed,label,action,icons}) {
  const done=count===8;
  return <div className="g8decisionbar g8revealbar g8drawcontrols" data-v9-reveal-controls="react">
    <div><span className="g8eyebrow">{kind === 'league' ? 'THE CLUBS' : 'THE DRAFT ORDER'}</span>
      <p><span className="g8drawstatusreserve" aria-hidden="true">8 of 8 revealed · Drawing next club</span>
        <span className="g8drawstatusreserve" aria-hidden="true">8 of 8 revealed · Draw complete</span>
        <span role="status" aria-live="polite" aria-atomic="true">{count} of 8 revealed · {done ? 'Draw complete' : running ? 'Drawing next club' : 'Paused'}</span></p>
    </div>
    <div className="g8actions g8drawstable">
      <div className="g8drawpace" inert={done} aria-hidden={done || undefined}>
        <button type="button" className="g8button g8ghost" data-action="revealRun" data-args="[]" disabled={done}>
          <span className="g8runlabel"><span className="g8runreserve" aria-hidden="true">Resume reveal</span>
            <span>{running ? 'Pause reveal' : 'Resume reveal'}</span></span>
        </button>
        <LineupAction action="revealSpeed" args={[]} disabled={done} icon={icons.speed}>{`Speed ${speed}×`}</LineupAction>
        <LineupAction action="revealAll" args={[]} disabled={done} icon={icons.reveal}>Reveal all</LineupAction>
      </div>
      <div className="g8drawnext" inert={!done} aria-hidden={!done || undefined}>
        <button id="gccuiRevealNext" type="button" className="g8button g8primary" data-action={action} data-args="[]" disabled={!done}>
          <ClubMark markup={icons.next}/><span>{label}</span>
        </button>
      </div>
    </div>
  </div>;
}

function DraftDrawScreen({heading,controls,cards,trade}) {
  return <><FoundationHeading {...heading}/><p className="g8snakeintro"><strong>Snake draft.</strong> The order reverses each round. A fresh order is drawn every year, regardless of league finish.</p><RevealControls {...controls}/><DraftOrder cards={cards} trade={trade}/></>;
}

function FoundationClubs({heading, clubs, count, controls, choosing}) {
  return <>
    <FoundationHeading {...heading}/>
    {controls && <RevealControls {...controls}/>}
    <div className={choosing ? 'g8clubgrid g8clubchooser' : 'g8clubgrid g8revealgrid g8invitationgrid'}
      data-v9-foundation={choosing ? 'selection' : 'reveal'}>
      {clubs.map((club,index) => choosing || index < count
        ? <FoundationClub key={club.abbr} club={club} index={index} choosing={choosing}/>
        : <div key={club.abbr} data-key={`club-${index}`} className="g8sealed g8invitationsealed">
          <div className="g8revealreserve" aria-hidden="true" inert><FoundationClub club={club} index={index}/></div>
          <div className="g8sealedlabel"><span>INVITATION</span><b>{index+1}</b><small>Still sealed</small></div>
        </div>)}
    </div>
  </>;
}

function SigningWeek({heading,day,complete,running,started,speed,joined,declined,feed}) {
  const status = complete ? 'Window closed' : running ? 'Window open' : started ? 'Signings paused' : 'Ready to open';
  return <>
    <FoundationHeading {...heading}/>
    <div id="g8live" data-v9-signing="react">
      <div className="g8days" aria-label="Five-day signing window">
        {[1,2,3,4,5].map(number => <span key={number} className={day === number ? 'active' : undefined}>{`Day ${number}`}</span>)}
      </div>
      <div className="g8signing">
        <section className={`g8windowpanel${complete ? ' g8windowclosed' : ''}`}>
          <div className="g8windowhead"><span className="g8windowstatus" role="status" aria-live="polite" aria-atomic="true">{status}</span></div>
          <h2 className="g8signingtitle">{complete ? 'The draft pool is ready.' : started ? 'Building the draft pool.' : 'Five days. A new league.'}</h2>
          <div className="g8actions g8signingactions">
            {complete ? <MatchAction action="draftDraw" label="Draft-order draw" primary/> : <>
              <MatchAction action="signingRun" label={running ? 'Pause signing' : started ? 'Resume signing' : 'Start signings'} primary/>
              <MatchAction action="signingSpeed" label={`Speed ${speed}×`}/>
              <MatchAction action="signingSkip" label="Skip to end"/>
            </>}
          </div>
          <div className="g8signingcounts">
            <div><strong>{joined}</strong><span>Committed to GCC</span></div>
            <div><strong>{declined}</strong><span>Declined the invitation</span></div>
          </div>
        </section>
        <section className="g8wirepanel">
          <div className="g8wirehead"><h2 id="g8wire-heading">Signing wire</h2><span>Latest first</span></div>
          <div className={`g8wire${feed.length ? '' : ' gccQuietWire'}`} id="g8wire" tabIndex={0} role="region" aria-labelledby="g8wire-heading">
            {feed.length ? feed.map(({id,title,detail,tone}) =>
              <article key={id} data-key={`feed-${id}`} className={`g8wireline ${tone === 'signed' ? 'g8wirein' : tone === 'declined' ? 'g8wireout' : 'g8wireupdate'}`}>
                <div className="g8wiretop">
                  <span className="g8wirekind">{tone === 'update' ? 'LEAGUE UPDATE' : 'PLAYER DECISION'}</span>
                  <span className={`g8stamp${tone === 'declined' ? ' declined' : ''}`}>{tone.toUpperCase()}</span>
                </div>
                <div className="g8wireidentity"><b className="g8signedname">{title}</b><p>{detail}</p></div>
              </article>) : <div><strong>THE WIRE IS QUIET</strong><span>Player commitments will appear here as the five-day window unfolds.</span><em>Start signings to open the feed</em></div>}
          </div>
        </section>
      </div>
    </div>
  </>;
}

function DraftCompanion({count,coverage,groups,summary}) {
  return <>
    {summary && <DraftSummary {...summary}/>}
    <section className="gccuiRoleCoverage" aria-label="Squad skill coverage">
      <header><h3>Roles in your squad</h3><span>A player can count in more than one role.</span></header>
      <div>{coverage.map(([label,value]) => <div className="gccuiCoverageItem" key={label}>
        <span>{label}</span><b>{value}</b>
        <span className="gccuiCoverageTrack" role="meter" aria-label={`${label} in your squad`}
          aria-valuemin={0} aria-valuemax={15} aria-valuenow={value} aria-valuetext={`${value} ${value===1?'player':'players'} with this role`}>
          <i style={{width:`${value*100/15}%`}}/>
        </span>
      </div>)}</div>
    </section>
    <section className="gccuiDraftSelected" aria-label="Selected players" data-v9-draft-companion="react">
      <header><h3>Selected players</h3><span>{count}/15</span></header>
      {groups.length ? groups.map(({role,label,icon,players}) => <section key={role} className={`gccuiDraftGroup g8role-${role}`}>
        <h3><ClubMark markup={icon}/><span>{label}</span><small>{players.length}</small></h3>
        {players.map(({id,name,age,country,roleLabel,rating}) => <button key={id}
          type="button" className="gccuiPickedPlayer" data-action="inspect" data-args={JSON.stringify([id])}
          aria-label={`Scout selected ${name}, age ${age}, ${label}, overall ${rating.value}`}>
          <span><b><span className="gccuiSelectedName">{name}</span><small className="gccuiPlayerAge">Age {age}</small></b>
            <span className="gccuiSelectedMeta">{country} · {roleLabel}</span></span><Rating {...rating}/>
        </button>)}
      </section>) : <p className="gccuiEmpty">Your selections will appear here as you pick.</p>}
    </section>
    <div className="gccuiDraftTools">{[['analysis','Analysis'],['picks','League picks']].map(([key,label]) =>
      <button key={key} type="button" className="g8button g8ghost g8small" data-action="draftDetail"
        data-args={JSON.stringify([key])}><span>{label}</span></button>)}</div>
  </>;
}

function NativeDisclosure({title,kind='',children}) {
  return <details className={`g8disclosure ${kind}`}><summary>{title}</summary><div className="g8disclosurebody">{children}</div></details>;
}
function RuleNote({title,copy}) {return <section className="g8rulenote"><strong>{title}</strong><p>{copy}</p></section>}
function DraftGuide({data}) {
  if(!data)return null;
  if(data.foundation)return <NativeDisclosure title="Draft guide"><RuleNote title="The fifteen" copy="A keeper, and enough bowlers. You name the XI after the draft. No trades in the first season."/></NativeDisclosure>;
  const sup=data.mine.filter(p=>p.supplementary).length;
  return <details className="g8pickguide" data-v9-pick-guide="react"><summary>Your draft selections · {data.mine.length}{sup?` · ${sup} supplementary`:''}</summary><p>Clubs stop selecting when their squad reaches fifteen. Supplementary picks fill remaining vacancies after the ordinary rounds.{data.snake?' The snake continues in the next round’s direction; affected clubs keep their drawn positions.':' This older saved draft keeps its existing pick order.'}</p>{data.mine.length?<ol>{data.mine.map(p=><li key={p.number}><strong>Pick {p.number}</strong><span>{p.supplementary?'Supplementary':`Round ${p.round}`}{p.from?` · from ${p.from}`:''}</span></li>)}</ol>:<p>You have no allocated selections.</p>}<p>Traded picks follow their current owner. Full squads pass; unused picks do not force you to release anyone.</p></details>;
}
function ScoutingBrief({data}) {
  if(!data)return null;
  if(data.unavailable)return <p className="gccuiBriefUnavailable" data-v9-scouting-brief="react">Previous-season phase data unavailable for this save.</p>;
  const w=data.phases[0];
  return <NativeDisclosure title={`${data.year} scouting brief`} kind="gccuiScoutingBrief"><section className="g8seasonplan gccuiSeasonBrief" aria-label="Previous season planning" data-v9-scouting-brief="react"><span className="g8eyebrow">{data.year} · BEFORE YOU BUILD AGAIN</span>{w?<><p>{w.scored<w.conceded?`${w.label} had your largest sampled scoring-rate deficit: ${w.scored.toFixed(2)} scored and ${w.conceded.toFixed(2)} conceded per over.`:'You matched or outscored opponents in every sampled phase.'} Use the scorebooks as a starting point for scouting.</p><details className="g8moredata"><summary>Review {data.year} phase evidence</summary>{data.phases.map(p=><p key={p.key}><b>{p.label}</b> · {p.scored.toFixed(2)} scored / {p.conceded.toFixed(2)} conceded per over · {p.batBalls} batting / {p.bowlBalls} bowling balls.</p>)}<p>Regular-season scorebooks only. Phases require at least 36 legal balls per side. Chase lengths and wickets affect these rates; they do not establish causes.</p></details></>:<p>No previous-season phase evidence was retained for this save. Review the current squad before making changes.</p>}{data.market&&<LineupAction action="offseasonPane" args={['players']}>Review squad</LineupAction>}</section></NativeDisclosure>;
}
const plural=(n,word)=>`${n} ${word}${n===1?'':'s'}`;
function DepartureGuide({data:d}) {return <section className="g8departureguide" aria-label="Your departure allowance" data-v9-departure-guide="react"><h3>{plural(d.retired,'retirement')} · {plural(d.remaining,'voluntary departure')} left</h3><p>Retirements are uncapped. Each retirement, release or player traded out uses the four-departure allowance. Incoming players do not restore it.</p><div className="g8rulefacts"><span><strong>{plural(d.releases,'optional release')} left</strong><small>Maximum two per year</small></span><span><strong>{plural(d.trades,'trade')} left</strong><small>Outgoing players also use the allowance</small></span></div>{d.retired>=4&&<p>All retirements stand. No further voluntary departures are available.</p>}{d.vacancies>0&&<p>All vacant places can be filled in the draft. Any supplementary picks come after the ordinary rounds, continuing the snake order.</p>}</section>}
function ManagementAllowance({data:d}) {return <section className="gccuiAllowance" aria-label="Available squad changes" data-v9-allowance="react"><strong>{plural(d.releases,'release')} · {plural(d.trades,'trade')} left</strong><span>{plural(d.remaining,'voluntary departure')} remaining</span><NativeDisclosure title="Departure rules"><DepartureGuide data={d}/></NativeDisclosure></section>}
function SquadFilters({value}) {return <label className="g8squadfilters" htmlFor="g8squadrole" data-v9-squad-filter="react"><span>Role</span><select id="g8squadrole" data-input="squadFilter" value={value} onChange={()=>{}}>{[['ALL','All roles'],['BAT','Batters'],['WK-BAT','Keepers'],['AR','All-rounders'],['BOWL','Bowlers']].map(([key,label])=><option key={key} value={key}>{label}</option>)}</select></label>}
function ManagementRules(){return <NativeDisclosure title="Releases, trades & replacement picks"><div className="g8rulesgrid"><RuleNote title="Your squad stays" copy="Keeping players requires no action. Releases are optional and return a player to the pool for any club to draft."/><RuleNote title="Trading window" copy="Up to two deals per club each year, from 2009. Offseason trades close when the draft begins. Only owned Round 1 and Round 2 picks can be traded, after the draw."/><RuleNote title="Replacement selections" copy="Ordinary selections cover up to four retirement vacancies. Vacancies from releases, net outgoing trades and further retirements are filled by supplementary picks at the end, continuing the snake order. Your exact selections appear after the draw."/></div></NativeDisclosure>}
function SquadMovements({groups}) {return <NativeDisclosure title="Squad changes">{groups.map(g=><section key={g.title} className="g8listdepartures" data-v9-movement="react"><h3>{g.title}</h3>{g.players.length?g.players.map(p=><div key={p.id}><b>{p.name}</b><span>{p.role}</span></div>):<p>{g.empty}</p>}</section>)}</NativeDisclosure>}
function ArrivalCard({p}) {return <article className={`gccuiPlayer g8role-${p.role}`} data-key={`player-${p.id}`} data-v9-arrival="react"><button className="gccuiPlayerScout" type="button" data-action="inspect" data-args={JSON.stringify([p.id])} aria-label={`Scout ${p.name}`} aria-description={`Overall ability: ${p.rating.value}`}><span className="gccuiPlayerOverall" title="Overall ability"><span className="gccuiPlayerMonogram" aria-hidden="true">{p.monogram}</span><Rating {...p.rating}/><small>OVR</small></span><span className="gccuiPlayerIdentity"><b><span className="gccuiPlayerName">{p.name}</span><small className="gccuiPlayerAge">Age {p.age}</small></b><span className="gccuiPlayerBio"><abbr title={p.country}>{p.code}</abbr><span>Age {p.age}</span></span><span className="gccuiPlayerRole"><ClubMark markup={p.roleIcon}/>{p.roleLabel}</span></span></button><dl className="gccuiPlayerSkills" style={{'--skill-count':p.skills.length}}>{p.skills.map(({label,rating})=><div key={label}><dt>{label}</dt><dd><Rating {...rating}/></dd></div>)}</dl><footer><button type="button" className="gccuiScoutAction" data-action="inspect" data-args={JSON.stringify([p.id])} aria-label={`Full report for ${p.name}`}><ClubMark markup={p.searchIcon}/>Scout</button></footer></article>}
function Arrivals({data}) {const cards=list=><div className="gccui gccuiPlayers">{list.map(p=><ArrivalCard key={p.id} p={p}/>)}</div>;return <NativeDisclosure title={`New arrivals · ${data.count}`}>{cards(data.players.slice(0,12))}{data.players.length>12&&<NativeDisclosure title="View remaining arrivals">{cards(data.players.slice(12))}</NativeDisclosure>}<p>New to the league this year. Other free agents also enter the draft.</p></NativeDisclosure>}

function DraftRoom({year,annual,keeperWarning,turn,selected,club,speed,filters,pool,companion,scouting,guide,icons}) {
  const mine=pool.canPick;
  const pickLabel=turn ? `${turn.supplementary ? 'Supplementary' : 'Round '+turn.round} · Pick ${turn.number}` : 'Draft complete';
  return <div className="gccui gccuiDraft gccV9Draft" data-v9-draft-room="react">
    <div className="gccV9Desk">
      <ScreenHeading kicker={year + (annual ? " · Annual draft" : " · Foundation draft")}
        title="Build your squad" icon={icons.heading}
        note={keeperWarning && "No specialist keeper selected. Consider drafting one before the last pick."}/>
      <section className="gccuiTurn" data-v9-turn={turn ? mine ? 'user' : 'league' : 'complete'} aria-label="Current draft turn">
        <div className="gccuiTurnMark"><ClubMark markup={turn?.badge || icons.complete}/></div>
        <div><span className="gccuiKicker">{pickLabel}</span>
          <h2 id={turn ? 'gccuiDraftTurnTitle' : undefined} tabIndex={turn ? -1 : undefined}>
            {turn ? mine ? 'Your pick' : <>{turn.club} <span className="gccuiTurnVerb">are choosing</span></> : 'Squad complete'}
          </h2>
          <p>{turn ? mine ? '' : 'Watch the room or skip to your next selection.' : 'Review your players and name the opening XI.'}</p>
        </div>
        <div className="gccuiTurnActions" aria-label="Draft controls">
          <button type="button" className="g8button g8ghost gccuiMobileSquad" data-action="draftSquad" data-args="[]" aria-haspopup="dialog">
            <span>Squad · {selected}/15</span></button>
          {turn ? <>
            <LineupAction action="draftSpeed" args={[]} icon={icons.speed}>{`Speed ${speed}×`}</LineupAction>
            <LineupAction action="skipPick" args={[]} icon={icons.speed} disabled={mine}>Skip to my pick</LineupAction>
          </> : <MatchAction action={annual ? 'annualList' : 'team'} label={annual ? 'Review final list' : 'Enter the team room'} primary/>}
        </div>
      </section>
    </div>
    {scouting && <ScoutingBrief data={scouting}/>}
    <div className="gccuiDraftGrid">
      <section className="gccuiPanel gccuiPool">
        <PanelHeading title="Available players" icon={icons.search} meta={pool.players.length + " available"}/>
        <div className="gccuiFilters">
          <label htmlFor="g8search">Find player<input id="g8search" type="search" data-input="search" placeholder="Name or country" defaultValue={filters.search}/></label>
          {filters.selects.map(({id,label,input,value,options}) => <label key={id} htmlFor={id}>{label}
            <select id={id} data-input={input} defaultValue={value}>{options.map(([key,name]) =>
              <option key={key} value={key}>{name}</option>)}</select>
          </label>)}
        </div>
        <div id="g8pool"><PlayerPool {...pool}/></div>
      </section>
      <aside className="gccuiPanel gccuiCompanion" aria-label="Your draft squad">
        <header className="gccuiClubHead"><ClubMark markup={club.badge}/>
          <div><h2>{club.name}</h2><p>{selected}/15 players selected</p></div></header>
        <div className="gccuiCompanionBody"><DraftCompanion {...companion}/></div>
      </aside>
    </div>
    <div className="gccuiHelp"><DraftGuide data={guide}/></div>
  </div>;
}

function TeamScreen({desk,venue,returning,pane,bench,order,incoming,brief,benchIcon,xiIcon}) {
  const swapping=desk.swapping;
  const tab=(key,label,disabled)=> <button type="button" className={`g8button${pane===key?' selected':''}`}
    aria-pressed={pane===key} disabled={disabled} data-action="teamPane" data-args={JSON.stringify([key])}><span>{label}</span></button>;
  return <div className={`gccui gccuiSelection${swapping?' gccuiSwapping':''}`} data-v9-team="react">
    <SelectionDesk {...desk}/>
    <details className="gccuiSelectionVenue"><summary>Venue &amp; conditions</summary><VenueSummary {...venue}/></details>
    {returning>0 && <section className="gccuiReturning"><p>{returning} of last season’s XI available. Keep their order, then review the side.</p>
      <MatchAction action="retainXI" label="Retain available XI"/></section>}
    <div className="gccuiPaneTabs" role="group" aria-label="Selection view">
      {tab('squad',`Bench · ${bench.length}`,swapping)}{tab('xi',`Starting XI · ${order.length}`,false)}
    </div>
    <div className="gccuiSelectionGrid" data-pane={pane}>
      <section className="gccuiPanel gccuiBench">
        <header className="gccuiPanelHead"><h2><ClubMark markup={benchIcon}/>{order.length===11?'Bench':'Available players'}</h2><span>{bench.length} players</span></header>
        {bench.length ? bench.map(player=><LineupRow key={player.id} {...player}/>) : <p className="gccuiEmpty">Every available player is selected.</p>}
      </section>
      <section className="gccuiPanel gccuiXI">
        <header className="gccuiPanelHead"><h2><ClubMark markup={xiIcon}/>Starting XI</h2><span>Batting order</span></header>
        {swapping ? <div className="gccuiSwapPrompt" role="status"><strong>{incoming} is coming in.</strong>
          <span>Choose who they replace.</span><MatchAction action="cancelSwap" label="Cancel swap"/></div> :
          <p className="gccuiOrderHint">Select a name to scout. Use the arrows to change the order.</p>}
        <ol className="gccuiOrder">{order.map(player=><LineupRow key={player.id} {...player}/>)}</ol>
        {!order.length && <p className="gccuiEmpty">Select eleven players from your squad.</p>}
        <OrderTools swapping={swapping}/>
      </section>
      <div className="gccuiTeamDetails"><ManagementBrief {...brief}/><details className="g8disclosure"><summary>Selection essentials</summary><div className="g8disclosurebody"><div className="g8rulesgrid">{[
['Choose roles, not just ratings','Batting order affects performance. Open a player to see their batting position and detailed skills; select a name in your XI to change their place.'],
['Cover a full innings','Choose a recognised keeper when your squad has one. With no specialist on the list, the best keeper in your XI takes the gloves at their actual rating. Choose an attack suited to the contest.'],
['Read the conditions','The preview uses the match venue and weather. Your home ground is not used for every fixture. Ratings describe ability, not a predicted score or a guaranteed win.']].map(([title,copy])=><section key={title} className="g8rulenote"><strong>{title}</strong><p>{copy}</p></section>)}</div></div></details></div>
    </div>
  </div>;
}

function SeasonAnalysis({matches,rows}) {
  if (!matches) return <p className="g8fine" data-v9-season-analysis="react">Season analysis opens after your first league match.</p>;
  return <section className="gccSeasonAnalysis" aria-label="League season performance" data-v9-season-analysis="react">
    <p className="gccSeasonSample">{matches} league match{matches===1?'':'es'} played</p>
    <div className="gccSeasonMetrics">{rows.map(({label,metrics}) =>
      <section className="gccSeasonMetric" key={label}><h3>{label}</h3><dl>{metrics.map(({label,value})=><div key={label}><dt>{label}</dt><dd>{value}</dd></div>)}</dl></section>)}</div>
  </section>;
}

function SeasonAnalysisDisclosure({analysis}) {
  return <details className="gccGuideDisclosure"><summary>Season analysis</summary>
    <div className="gccGuideDisclosureBody"><SeasonAnalysis {...analysis}/></div></details>;
}

function CampaignOverview({played,position,race,wins,losses,nrr,recent}) {
  return <section className="gccuiCampaignRibbon" aria-label="Campaign overview" data-v9-campaign="react">
    <div><span>League position</span><strong>{position}</strong><small>{race}</small></div>
    <div><span>Season record</span><strong>{wins}-{losses}</strong><small>{played} of 14 played</small></div>
    <div><span>Net run rate</span><strong>{nrr}</strong><small>Runs per over difference</small></div>
    <div><span>Recent form</span><div className="gccuiCampaignForm" aria-label="Recent form, oldest to newest">{recent.length?recent.map(({round,won,margin})=><span key={round} className={won?'is-won':'is-lost'} aria-label={`Round ${round}: ${won?'won':'lost'}`} title={`Round ${round} · ${won?'Won':'Lost'} ${margin}`}>{won?'W':'L'}</span>):<small>First match ahead</small>}</div><small>Last {recent.length||'five'} league {recent.length===1?'match':'matches'}</small></div>
  </section>;
}
function FixtureClub({name,site,own,colour,ink,badge}) {
  return <div className="gccuiFixtureClub" style={{'--side':colour,'--side-ink':ink}}><ClubMark markup={badge}/><div><span>{site}{own?' · Your club':''}</span><b>{name}</b></div></div>;
}
function NextFixture({year,round,home,away,problem,overall,emergency,conditions,trait,ground,stadium,brief,icons}) {
  const decisions=!!brief?.decisions?.length;
  return <div className="gccui gccuiMatchday" data-v9-next-fixture="react"><div className={`gccuiMatchGrid${decisions?'':' gccuiMatchGridSingle'}`}>
    <section className="gccuiPanel gccuiFixture" aria-label="Next cricket match">
      <div className="gccuiFixtureActions" role="group" aria-label="Match controls"><p className={problem?'gccuiBlocked':undefined}><ClubMark markup={icons.selection}/><span><b className="gccuiNextOpponent">{problem?'Selection needed':`XI named · ${overall} overall`}</b>{problem?<small className="gccuiXIReady">{problem}</small>:emergency?<small className="gccuiXIReady">{emergency.name} keeps wicket (keeping {emergency.keeping}).</small>:null}</span></p>
      <div>{!problem&&<MatchAction action="editXI" label="Review XI"/>}<button type="button" className="g8button g8ghost g8small" data-action="prepare" data-args="[]"><span>Match preview</span></button><MatchAction action={problem?'editXI':'watchNext'} label={problem?'Choose XI':'Watch match'} primary/></div></div>
      <div className="gccuiContest" aria-label="Matchup"><span className="gccuiKicker">{year} · Round {round}</span><h1 className="gccuiContestHeading gccuiAccessibleTitle">{home.name} <span>v</span> {away.name}</h1><div className="gccuiFixtureTeams"><FixtureClub {...home}/><span className="gccuiVersus">v</span><FixtureClub {...away}/></div></div>
      <div className="gccuiMatchConditions" aria-label="Conditions and selection"><ClubMark markup={icons.conditions}/><div><strong>{trait}</strong>{conditions&&<p>{conditions}</p>}</div></div>
      <div className="gccuiVenue"><div className="gccuiVenuePhoto"><ClubMark markup={stadium}/></div><div><span className="gccuiKicker">{home.own?'Home ground':'Away ground'}</span><p className="gccuiVenueName">{ground}</p></div></div>
    </section>{decisions&&<aside className="gccuiMatchDecisions" aria-label="Your match preparation"><ManagementBrief {...brief}/></aside>}
  </div></div>;
}
function SeasonFormat(){return <section className="g8rulenote" data-v9-season-format="react"><strong>Fourteen matches, then finals</strong><p>Each club plays every opponent home and away. The top four reach two semi-finals and a Grand Final. Ladder position does not determine next year’s draft draw.</p></section>}
function SeasonPlan({final,note,rows}) {
  return <section className="g8seasonplan" data-v9-season-plan="react"><span className="g8eyebrow">{final?'FINAL-SEASON PHASES':'BEFORE YOU BUILD AGAIN'}</span><p>{note}</p><div className="g8seasoncomparison">{rows.map(({label,scored,conceded})=><article key={label} className="g8compare"><h3>{label}</h3><div className="g8comparebars">{[['Scored',scored],['Conceded',conceded]].map(([name,n])=><div key={name}><span>{name}</span><div className="g8strengthtrack" role="img" aria-label={`${name} ${label} ${n}`}><span style={{'--strength':`${Math.max(0,Number(n)||0)*100/Math.max(1,Number(scored)||0,Number(conceded)||0)}%`}}/></div><b>{n}</b></div>)}</div></article>)}</div><details className="g8moredata"><summary>How to read these rates</summary><p>Runs per over across your regular-season scorebooks. Different chase lengths and wickets affect these rates; {final?'they describe the final season, with no further season to prepare for.':'use them as a starting point for scouting.'}</p></details></section>;
}
function TradeRestrictions({guide,problem,keeper,after,departures}) {
  if(guide)return <p className="g8tradeguide">{guide}</p>;
  if(after==null)return null;
  return <section className="gccTradeRestrictions" aria-label="Trade restrictions">
    {problem&&<p className="g8decisionwarning">{problem}</p>}
    {keeper&&<p className="g8decisionwarning">You would lose your last recognised wicketkeeper.</p>}
    <p>Squad after trade: <strong>{after} players</strong> · Uses <strong>1 trade</strong>{departures>0&&<> and <strong>{departures} voluntary {departures===1?'departure':'departures'}</strong></>}</p>
  </section>;
}
function TradePlayerCard({id,name,overall,role,age}) {
  return <article className="gccTradePlayer" data-v9-trade-card="react">
    <header><h3>{name}</h3><strong className="g8rowrating" aria-label={`Current ability ${overall}`}>{overall}</strong></header>
    <p>{role} · Age {age}</p>
    <button className="g8button" type="button" aria-label={`Scout ${name}`} data-trade-scout={id} data-action="inspect" data-args={JSON.stringify([id])}><span>Scout player</span></button>
  </article>;
}

function MatchdayDisclosure({title,pitch,format}) {
  return <details className="gccGuideDisclosure">
    <summary>{title}</summary><div className="gccGuideDisclosureBody">{pitch?<PitchBrief {...pitch}/>:format?<SeasonFormat/>:null}</div>
  </details>;
}

function MatchdayHub({overview,trade,fixture,last,information,analysis,icons}) {
  return <div className="gccui gccuiCommandCentre" data-v9-matchday="react">
    <CampaignOverview {...overview}/>
    {trade && <div className="gccuiTradeEntry">
      <LineupAction action="trade" args={[true]}>Trade window · closes after Round 3</LineupAction>
    </div>}
    <NextFixture {...fixture}/>
    <div className="gccuiMatchdayLower">
      {last && <section className="gccuiPanel gccuiLatestMatch" aria-label="Latest match">
        <PanelHeading title="Last match" icon={icons.last} meta={"Round " + last.round}/>
        <div><strong className={last.won ? 'is-won' : 'is-lost'}>{last.won ? 'Won' : 'Lost'} {last.margin}</strong>
          <dl className="gccuiLatestScores">{last.scores.map(({name,score}) =>
            <div key={name}><dt>{name}</dt><dd>{score}</dd></div>)}</dl>
          <LineupAction action="result" args={[last.round]}>View result</LineupAction>
        </div>
      </section>}
      <section className="gccuiPanel gccuiMatchdayInfo" aria-label="Matchday information">
        <PanelHeading title="Matchday information" icon={icons.info}/>
        <div>{information.map(info => <MatchdayDisclosure key={info.title} {...info}/>)}</div>
      </section>
    </div>
    {analysis && <SeasonAnalysisDisclosure analysis={analysis}/>}
  </div>;
}

function FixturesScreen({club,year,round,fixtures,icon}) {
  return <div className="gccui gccuiTableView" data-v9-fixtures="react">
    <div className="gccuiFixtureHeading">
      <ScreenHeading kicker={year + " · " + club} title="Your fixtures" icon={icon}/>
      {round && <MatchAction action="fixtureNext" label={`Jump to Round ${round}`}/>}
    </div>
    <div className="gccuiSchedule">{fixtures.map(fixture =>
      <article key={fixture.round} className={`gccuiScheduleCard${fixture.next ? ' is-next' : ''}`}
        id={fixture.next ? 'gccuiNextFixture' : undefined} tabIndex={fixture.next ? -1 : undefined}>
        <header><b>Round {fixture.round}</b><span>{fixture.ground}</span></header>
        {fixture.sides.map(({name, site, colour, score, overs}) =>
          <div key={site} className="gccuiScheduleSide" style={{'--schedule-club':colour}}>
            <span><b>{name}</b><small>{site}</small></span>
            <span className="gccFixtureScore"><strong>{score}</strong>{overs && <small>{overs}</small>}</span>
          </div>)}
        <footer><span className={fixture.result ? fixture.won ? 'won' : 'lost' : undefined}>{fixture.status}</span>
          {fixture.result ? <button className="g8button g8ghost g8small" type="button"
            data-action="scorecard" data-args={JSON.stringify([fixture.round])}><span>Scorebook</span></button> :
            fixture.next && <button className="g8button g8primary" type="button" data-action="seasonTab"
              data-args='["matchday"]'><span>Prepare match</span></button>}
        </footer>
      </article>)}</div>
  </div>;
}

function LeagueLadder({rows}) {
  return <section className="g8sheet g8tablewrap gccuiLadderTable">
    <table className="g8table g8ladder"><caption>The ladder</caption>
      <thead><tr>{['Pos','Club','P','W','L','Pts','NRR'].map(label => <th key={label} scope="col">{label}</th>)}</tr></thead>
      <tbody>{rows.map(({club,colour,ink,position,own,played,wins,losses,points,rate}) =>
        <tr key={club} className={own ? 'mine' : undefined}>
          <td>{position}</td><th scope="row">
            <span className="g8teamlabel" style={{'--team-color':colour,'--team-ink':ink}}>{club}</span>
            <span className="gccuiLadderRecord" aria-label={`Played ${played}, won ${wins}, lost ${losses}`}>{played} P · {wins} W · {losses} L</span>
          </th><td>{played}</td><td>{wins}</td><td>{losses}</td><td>{points}</td><td>{rate}</td>
        </tr>)}</tbody>
    </table>
  </section>;
}

function PlayerStatTables({tables,league}) {
  const content=tables.map(({caption,columns,rows,detail}) =>
    <section key={caption} className={`g8sheet g8tablewrap${league?'':' gccuiPlayerStatsTable'}${detail?' g8seasonread':''}`}>
      {detail && <h2 className="gccuiStatsSubheading">Season detail</h2>}
      <table className="g8table" data-v9-player-stats="react">
        <caption>{caption}</caption>
        <thead><tr>{columns.map(([label,description]) => <th key={label} scope="col" aria-label={description}>{label}</th>)}</tr></thead>
        <tbody>{rows.map(({id,name,values}) => <tr key={id}>
          {league ? <td>{name}</td> : <th scope="row"><button className="g8button gccuiStatPlayer" type="button"
            data-action="inspect" data-args={JSON.stringify([id])} aria-label={`View ${name} player report`}><span>{name}</span></button></th>}
          {values.map((value,index) => <td key={index}>{value}</td>)}
        </tr>)}
        {league && !rows.length && <tr><td colSpan={columns.length} className="gccuiTableEmpty">No league performances yet. Records appear after the opening round.</td></tr>}
        </tbody>
      </table>
    </section>);
  return league ? <div className="g8finals">{content}</div> : <>{content}</>;
}

function SeasonTables({tab,club,year,title,icon,rows,statistics}) {
  return <div className="gccui gccuiTableView" data-v9-season-table={tab}>
    <ScreenHeading kicker={year + " · " + club} title={title} icon={icon}/>
    {tab === 'ladder' ? <LeagueLadder rows={rows}/> : <>
      <div className="g8tabs">{[['players','My players'],['leaguePlayers','League leaders']].map(([key,label]) =>
        <button key={key} type="button" className={`g8button g8ghost${tab === key ? ' selected' : ''}`}
          data-action="seasonTab" data-args={JSON.stringify([key])}><span>{label}</span></button>)}</div>
      <PlayerStatTables {...statistics}/>
    </>}
  </div>;
}

function LeagueComplete({year,club,qualified,latest,overview,format,analysis,icon}) {
  return <div className="gccui gccuiCampaign" data-v9-league-complete="react">
    <ScreenHeading kicker={year + " · " + club} title="League complete" icon={icon}/>
    <section className="g8sheet g8seasoncomplete">
      <div><span className="g8eyebrow">FOURTEEN MATCHES PLAYED</span>
        <h2>{qualified ? 'Finals await.' : 'Your season is complete.'}</h2></div>
      <MatchAction action="postSeason" label={qualified ? 'Enter finals' : 'Review the season'} primary/>
    </section>
    <CampaignOverview {...overview}/>
    <div className="g8matchbelow">
      {latest && <div className="g8lastmatch"><span>Last match · {latest.result}</span>
        <button type="button" className="g8button g8ghost g8small" data-action="result"
          data-args={JSON.stringify([latest.round])}><span>View result</span></button></div>}
    </div>
    <details className="g8disclosure"><summary>Season format</summary>
      <div className="g8disclosurebody"><SeasonFormat/></div></details>
    {analysis && <SeasonAnalysisDisclosure analysis={analysis}/>}
  </div>;
}

function SeasonScreen(props) {
  if (props.tab === 'complete') return <LeagueComplete {...props}/>;
  if (props.tab === 'fixtures') return <FixturesScreen {...props}/>;
  if (props.tab) return <SeasonTables {...props}/>;
  return <MatchdayHub {...props}/>;
}

function ResultBody({score,worm,awards,continuation,ladder,analysis}) {
  return <><ResultScoreCard {...score}/><MatchWorm {...worm}/><MatchAwards {...awards}/>
    {continuation && <><NextMatch {...continuation}/><div className="g8resulttools">{ladder && <span>Ladder position {ladder}</span>}</div></>}
    {analysis && <NativeDisclosure title="Match analysis" kind="gccuiResultDetails"><ResultAnalysis {...analysis}/></NativeDisclosure>}</>;
}
function ResultsScreen({top,body}) {
  return <div className="gccui gccuiResult"><ResultTop {...top}/><ResultBody {...body}/></div>;
}

function FinalsScreen({outcome,header,bracket,completed,brief,footer}) {
  return <div className={`gccui gccuiCampaign gccuiFinals${outcome}`}>
    <FinalsHeader {...header}/>
    {bracket ? <FinalsBracket {...bracket}/> : <ResultBody {...completed}/>}
    {brief && <ManagementBrief {...brief}/>}<FinalsFooter {...footer}/>
  </div>;
}

function SeasonReviewScreen(props) {
  return <div className="gccui gccuiCampaign gccuiReview"><SeasonReview {...props}/></div>;
}

function ArchiveScreen(props) {
  return <div className="gccui gccuiCampaign gccuiArchive"><ClubHistory {...props}/></div>;
}

function ClassicPlayback({heading,context,progress,beat,running,speed,innings,tie}) {
  if (!heading) return <p className="g8empty">No match to reveal.</p>;
  return <div data-v9-classic-playback="react" style={{display:'contents'}}>
    <FoundationHeading {...heading}/>
    <div className="g8decisionbar g8revealbar g8matchcontrols">
      <div><span className="g8eyebrow">{context}</span><p>{progress}</p><b className="g8matchbeat">{beat}</b></div>
      <div className="g8actions">
        <MatchAction action="matchRun" label={running?'Pause highlights':'Resume highlights'} primary/>
        <MatchAction action="matchSpeed" label={`Speed ${speed}×`}/>
        <MatchAction action="matchSkip" label="Show result now"/>
      </div>
    </div>
    <div className="g8finals g8matchinnings">{innings.map((card,index)=>
      <section key={index} className="g8sheet g8inningsreveal" data-key={`innings-${index}`}>
        <span className="g8eyebrow">{index?'THE CHASE':'FIRST INNINGS'}</span>
        <div className="g8inningsclub"><ClubMark markup={card.badge}/><h2>{card.club}</h2></div>
        <div className="g8revealScore"><strong>{card.score}</strong><span>{card.detail}</span></div>
        <ol className="g8phaseReveal">{card.phases.map(({label,value})=><li key={label}><span>{label}</span><b>{value}</b></li>)}</ol>
        <p className="g8inningsstatus">{card.status}</p>
        <div className="g8spotlightreserve">{card.spotlight ? <InningsSpotlight {...card.performances}/> : <>
          <div className="g8spotlightghost" inert aria-hidden="true"><InningsSpotlight {...card.performances}/></div>
          <p className="g8spotlightwaiting">Player performances appear when this innings is complete.</p>
        </>}</div>
      </section>)}</div>
    {tie && <SuperOvers {...tie}/>}
  </div>;
}

function MatchPlaybackScreen({preMatch,scoreboard,controls,delivery,crease,history,story,classic}) {
  if (classic) return <ClassicPlayback {...classic}/>;
  if (preMatch) return <PreMatch {...preMatch}/>;
  return <>{story && <p className="gccuiOpenQuestion" role="status" data-v9-live-story="react">{story}</p>}<section className="g8ballarena gcc-broadcast" data-v9-match-stage="react">
    <LiveScoreboard {...scoreboard}/><PlaybackControls {...controls}/>
    <div className="gcc-livegrid"><LiveDelivery {...delivery}/><AtTheCrease {...crease}/></div>
    {history && <div className="gcc-history"><OverHistory {...history}/></div>}
  </section></>;
}

function MarketScreen({heading,managing,steps,allowance,overview,scouting,development,rules,movements,analysis,arrivals,
  players,remaining,filters,managed,continueAction,continueLabel}) {
  return <>
    <FoundationHeading {...heading} actions={managing &&
      <LineupAction action="offseasonPane" args={['overview']}>Back to overview</LineupAction>}/>
    {managing ? <>
      <ManagementAllowance data={allowance}/>
      <section className="g8sheet g8manageworkspace">
        <div className="g8sectionhead"><h2>{players} players</h2><span>{remaining} optional {remaining===1?'release':'releases'} left</span></div>
        <SquadFilters value={filters}/>
        {managed.length ? <ManagedPlayers players={managed}/> : <p>No players in this role.</p>}
        <ScoutingBrief data={scouting}/>
        <div className="gccuiManageContinue"><MatchAction action={continueAction} label={continueLabel} primary/></div>
        <ManagementRules/>
      </section>
    </> : <>
      {steps&&<OffseasonSteps {...steps}/>}
      <div className="g8annualworkspace"><OffseasonOverview {...overview}/><ScoutingBrief data={scouting}/>
        {development && <aside className="g8annualdevelopment" aria-label="Returning player development"><DevelopmentPanel data={development}/></aside>}
      </div>
      <NativeDisclosure title="Squad rules & departure allowance"><DepartureGuide data={rules}/></NativeDisclosure>
      <div className="g8annualdetails"><SquadMovements groups={movements}/><NativeDisclosure title="Squad analysis"><TeamAnalysis {...analysis}/></NativeDisclosure><Arrivals data={arrivals}/></div>
    </>}
  </>;
}

function DynastyStage({phase,steps,draw,draft,heading,squad,market}) {
  if (phase === 'draft') return <>{steps&&<OffseasonSteps {...steps}/>}<DraftRoom {...draft}/></>;
  return <div className="gccui gccuiCampaign gccuiCareer" data-v9-dynasty={phase}>
    {phase === 'market' ? <MarketScreen {...market}/> : phase === 'lottery' ? <>{steps&&<OffseasonSteps {...steps}/>}<DraftDrawScreen {...draw}/></> :
      <><FoundationHeading {...heading}/><FinalSquad {...squad}/></>}
  </div>;
}

const stageScreens = Object.freeze({
  home: TitleScreen,
  story: CareerIntro,
  leagueDraw: FoundationClubs,
  clubs: FoundationClubs,
  recruit: SigningWeek,
  draftDraw: DraftDrawScreen,
  draft: DraftRoom,
  team: TeamScreen,
  season: SeasonScreen,
  result: ResultsScreen,
  finals: FinalsScreen,
  review: SeasonReviewScreen,
  archive: ArchiveScreen,
  legacy: Legacy,
  matchReveal: MatchPlaybackScreen,
  dynasty: DynastyStage,
});

function ownsStage(screen, props) {
  return Object.hasOwn(stageScreens, screen) && props != null && typeof props === 'object';
}

function renderStage(container, screen, props) {
  if (!ownsStage(screen, props)) throw Error("Unsupported stage presentation");
  const View = stageScreens[screen];
  renderPresentation(container, <View {...props}/>);
}

function releaseStage(container) {
  const root = presentationRoots.get(container);
  if (!root) return;
  root.unmount();
  presentationRoots.delete(container);
}

window.GCCV9 = Object.freeze({
  renderHud: (container, props) => renderPresentation(container, <GameHud {...props}/>),
  ownsDialog,
  renderDialog: (container, props) => {if(!ownsDialog(props.body))throw Error("Unsupported dialog presentation");return renderPresentation(container, <GameDialogShell {...props}/>);},
  ability: props => renderToStaticMarkup(<AbilityMeter {...props}/>),
  analysis: props => renderToStaticMarkup(<TeamAnalysis {...props}/>),
  matchup: props => renderToStaticMarkup(<Matchup {...props}/>),
  resultScoreCard: props => renderToStaticMarkup(<ResultScoreCard {...props}/>),
  draftCompanion: props => renderToStaticMarkup(<DraftCompanion {...props}/>),
  playerStatTables: props => renderToStaticMarkup(<PlayerStatTables {...props}/>),
  classicPlayback: props => renderToStaticMarkup(<ClassicPlayback {...props}/>),
  ownsStage,
  renderStage,
  releaseStage,
  historyRecords: props => renderToStaticMarkup(<HistoryRecords {...props}/>),
  archiveSeason: props => renderToStaticMarkup(<ArchiveSeason {...props}/>),
  seasonProgress: data => renderToStaticMarkup(<SeasonProgress data={data}/>),
  seasonContributors: props => renderToStaticMarkup(<SeasonContributors {...props}/>),
  inningsSpotlight: props => renderToStaticMarkup(<InningsSpotlight {...props}/>),
  legacy: props => renderToStaticMarkup(<Legacy {...props}/>),
  finalSquad: props => renderToStaticMarkup(<FinalSquad {...props}/>),
  finalCut: props => renderToStaticMarkup(<FinalCut {...props}/>),
  tradeOutcome: props => renderToStaticMarkup(<TradeOutcome {...props}/>),
  offseasonSteps: props => renderToStaticMarkup(<OffseasonSteps {...props}/>),
  seasonAnalysis: props => renderToStaticMarkup(<SeasonAnalysis {...props}/>),
  managementBrief: props => renderToStaticMarkup(<ManagementBrief {...props}/>),
  matchAwards: props => renderToStaticMarkup(<MatchAwards {...props}/>),
  matchWorm: props => renderToStaticMarkup(<MatchWorm {...props}/>),
  finalsHeader: props => renderToStaticMarkup(<FinalsHeader {...props}/>),
  nextMatch: props => renderToStaticMarkup(<NextMatch {...props}/>),
  knockout: props => renderToStaticMarkup(<KnockoutFixture {...props}/>),
  resultSummary: props => renderToStaticMarkup(<ResultSummary {...props}/>),
  resultAnalysis: props => renderToStaticMarkup(<ResultAnalysis {...props}/>),
  superOvers: props => renderToStaticMarkup(<SuperOvers {...props}/>),
  scorebook: props => renderToStaticMarkup(<Scorebook {...props}/>),
  venue: props => renderToStaticMarkup(<VenueSummary {...props}/>),
  seasonPlan: props => props?renderToStaticMarkup(<SeasonPlan {...props}/>):'',
  pitch: props => renderToStaticMarkup(<PitchBrief {...props}/>),
  pool: props => renderToStaticMarkup(<PlayerPool {...props}/>),
  draftSummary: props => renderToStaticMarkup(<DraftSummary {...props}/>),
  draftAnalysis: props => renderToStaticMarkup(<DraftAnalysis {...props}/>),
  playerSkills: props => renderToStaticMarkup(<PlayerSkills {...props}/>),
  playerPhases: props => renderToStaticMarkup(<PlayerPhases groups={props}/>),
  playerRecord: props => renderToStaticMarkup(<PlayerRecord record={props}/>),
});

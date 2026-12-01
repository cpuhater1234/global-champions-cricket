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


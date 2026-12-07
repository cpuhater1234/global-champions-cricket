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

function CampaignOverview({played,position,race,wins,losses,noResults=0,nrr,recent}) {
  return <section className="gccuiCampaignRibbon" aria-label="Campaign overview" data-v9-campaign="react">
    <div><span>League position</span><strong>{position}</strong><small>{race}</small></div>
    <div><span>Season record</span><strong>{wins}-{losses}</strong><small>{played} of 14 fixtures{noResults>0&&` · ${noResults} NR`}</small></div>
    <div><span>Net run rate</span><strong>{nrr}</strong><small>Runs per over difference</small></div>
    <div><span>Recent form</span><div className="gccuiCampaignForm" aria-label="Recent form, oldest to newest">{recent.length?recent.map(({round,won,margin,noResult})=><span key={round} className={noResult?'is-no-result':won?'is-won':'is-lost'} aria-label={`Round ${round}: ${noResult?'no result':won?'won':'lost'}`} title={noResult?`Round ${round} · No result`:`Round ${round} · ${won?'Won':'Lost'} ${margin}`}>{noResult?'NR':won?'W':'L'}</span>):<small>First match ahead</small>}</div><small>Last {recent.length||'five'} league {recent.length===1?'match':'matches'}</small></div>
  </section>;
}
// Guarantee a legible ink on a club fill for small labels. The authored ink is kept when it
// clearly passes WCAG 4.5:1; otherwise the darker/lighter extreme wins so text never sinks.
function legibleInk(fill, preferred) {
  const parse = value => {
    const text = String(value || '').trim();
    const hex = /^#([0-9a-f]{3}|[0-9a-f]{6})$/i.exec(text);
    if (hex) {
      const digits = hex[1].length === 3 ? hex[1].split('').map(d => d + d).join('') : hex[1];
      return [0,2,4].map(i => parseInt(digits.slice(i,i+2),16));
    }
    const rgb = /^rgba?\(\s*([\d.]+)[,\s]+([\d.]+)[,\s]+([\d.]+)/i.exec(text);
    return rgb ? [rgb[1],rgb[2],rgb[3]].map(Number) : null;
  };
  const lum = value => {
    const channels = parse(value);
    if (!channels) return null;
    return channels.map(v => (v/255) <= .04045 ? v/255/12.92 : ((v/255+.055)/1.055)**2.4)
      .reduce((sum,v,i) => sum + v*[.2126,.7152,.0722][i], 0);
  };
  const contrast = (a,b) => (Math.max(a,b)+.05)/(Math.min(a,b)+.05);
  const base = lum(fill);
  if (base === null) return preferred;
  const candidates = [preferred, '#050b12', '#ffffff'].filter(Boolean).map(c => ({c, l: lum(c)})).filter(x => x.l !== null);
  const passing = candidates.find(({l, c}) => c === preferred && contrast(base, l) >= 4.6)
    || candidates.filter(({l}) => contrast(base, l) >= 4.5).sort((a,b) => contrast(base,b.l) - contrast(base,a.l))[0];
  return (passing || candidates.sort((a,b) => contrast(base,b.l) - contrast(base,a.l))[0])?.c || preferred;
}
function FixtureClub({name,site,own,colour,ink,badge}) {
  return <div className="gccuiFixtureClub" style={{'--side':colour,'--side-ink':legibleInk(colour, ink)}}><ClubMark markup={badge}/><div><span>{site}{own?' · Your club':''}</span><b>{name}</b></div></div>;
}
function NextFixture({year,round,home,away,problem,overall,emergency,conditions,trait,ground,stadium,brief,icons}) {
  const decisions=!!brief?.decisions?.length;
  const named=!problem;
  const exception=problem||(emergency?`Emergency keeper: ${emergency.name} (keeping ${emergency.keeping}). No specialist in squad.`:'');
  return <div className="gccui gccuiMatchday" data-v9-next-fixture="react"><div className={`gccuiMatchGrid${decisions?'':' gccuiMatchGridSingle'}`}>
    <section className="gccuiPanel gccuiFixture" aria-label="Next cricket match">
      <div className="gccuiFixtureActions" role="group" aria-label="Match controls">{exception&&<p className={problem?'gccuiBlocked':undefined}><ClubMark markup={icons.selection}/><span>{problem&&<b className="gccuiNextOpponent">Selection needed</b>}<small className="gccuiXIReady">{exception}</small></span></p>}
      <div style={{marginInlineStart:'auto'}}>{!problem&&<MatchAction action="editXI" label="Review XI"/>}<button type="button" className="g8button g8ghost g8small" data-action="prepare" data-args="[]"><span>Match preview</span></button><MatchAction action={problem?'editXI':'watchNext'} label={problem?'Choose XI':'Watch match'} primary/></div></div>
      <div className="gccuiContest" aria-label="Matchup"><span className="gccuiKicker">{year} · Round {round}</span><h1 className="gccuiContestHeading gccuiAccessibleTitle">{home.name} <span>v</span> {away.name}</h1><div className="gccuiFixtureTeams"><FixtureClub {...home}/><span className="gccuiVersus">v</span><FixtureClub {...away}/></div></div>
      <div className="gccuiMatchConditions" aria-label="Conditions and selection"><ClubMark markup={icons.conditions}/><div><strong>{trait}</strong>{conditions&&<p>{conditions}</p>}</div></div>
      <div className="gccuiVenue"><div className="gccuiVenuePhoto"><ClubMark markup={stadium}/></div><div><span className="gccuiKicker">{home.own?'Home ground':'Away ground'}</span><p className="gccuiVenueName">{ground}</p></div></div>
      <DecisionRail
        state={named?`XI named · ${overall} overall`:null}
        evidence={null}
        consequence={named?'Your named XI is ready for the toss.':null}
        nextAction={problem?'Choose XI':'Watch match or check Match preview'}
        tone={named?'positive':'warn'}
      />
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
    {keeper&&!problem?.includes('recognised wicketkeeper')&&<p className="g8decisionwarning">You would lose your last recognised wicketkeeper.</p>}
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
        <div><strong className={last.noResult?'is-no-result':last.won?'is-won':'is-lost'}>{last.noResult?'No result · Rain':`${last.won?'Won':'Lost'} ${last.margin}`}</strong>
          {!last.noResult&&<dl className="gccuiLatestScores">{last.scores.map(({name,score}) =>
            <div key={name}><dt>{name}</dt><dd>{score}</dd></div>)}</dl>}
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
            {!fixture.noResult&&<span className="gccFixtureScore"><strong>{score}</strong>{overs && <small>{overs}</small>}</span>}
          </div>)}
        <footer><span className={fixture.noResult?'is-no-result':fixture.result ? fixture.won ? 'won' : 'lost' : undefined}>{fixture.status}</span>
          {fixture.result ? <button className="g8button g8ghost g8small" type="button"
            data-action={fixture.noResult?"result":"scorecard"} data-args={JSON.stringify([fixture.round])}><span>{fixture.noResult?"View result":"Scorebook"}</span></button> :
            fixture.next && <button className="g8button g8primary" type="button" data-action="seasonTab"
              data-args='["matchday"]'><span>Prepare match</span></button>}
        </footer>
      </article>)}</div>
  </div>;
}

function LeagueLadder({rows}) {
  const showTies=rows.some(row=>row.ties>0);
  const recordLabel=showTies?'W-L-T-NR':'W-L-NR';
  const columns=[
    ['Pos','Position'],['Team','Team'],['P','Played'],
    ['W','Won','full'],['L','Lost','full'],
    ...(showTies?[['T','Tied','full']]:[]),['NR','No result','full'],
    [recordLabel,showTies?'Won, lost, tied and no result':'Won, lost and no result','compact'],
    ['Pts','Points'],['NRR','Net run rate']
  ];
  return <section className="g8sheet g8tablewrap gccuiLadderTable">
    <table className="g8table g8ladder"><caption>The ladder</caption>
      <thead><tr>{columns.map(([label,title,layout])=>
        <th key={label} scope="col" aria-label={title} data-ladder-column={layout==='compact'?'Record':label} data-ladder-layout={layout}>{label}</th>
      )}</tr></thead>
      <tbody>{rows.map(({club,code,colour,ink,position,own,played,wins,losses,ties=0,noResults=0,points,rate}) =>
        <tr key={club} className={own?'mine':undefined}>
          <td data-ladder-column="Pos">{position}</td>
          <th scope="row" data-ladder-column="Team"><span className="g8teamlabel" style={{'--team-color':colour,'--team-ink':ink}} title={club}><span className="gccLadderTeamName">{club}</span>{code&&<abbr className="gccLadderTeamCode" title={club} aria-label={club}>{code}</abbr>}</span></th>
          <td data-ladder-column="P">{played}</td>
          <td data-ladder-layout="full">{wins}</td>
          <td data-ladder-layout="full">{losses}</td>
          {showTies&&<td data-ladder-layout="full">{ties}</td>}
          <td data-ladder-layout="full">{noResults}</td>
          <td data-ladder-column="Record" data-ladder-layout="compact">{[wins,losses,...(showTies?[ties]:[]),noResults].join('-')}</td>
          <td data-ladder-column="Pts">{points}</td>
          <td data-ladder-column="NRR">{rate}</td>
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


function DraftCompanion({count,coverage,groups,summary}) {
  return <>
    <DecisionRail
      state={`${count}/15 selected`}
      evidence={summary ? `Best XI rating ${summary.rating}` : 'Building initial squad'}
      consequence="Balanced squads cover keeping, batting across phases, and 20 overs of bowling."
      nextAction={count < 15 ? 'Pick a player from the pool' : 'Squad complete · proceed to XI'}
      tone={count === 15 ? 'positive' : 'neutral'}
    />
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
  return <NativeDisclosure title={`${data.year} scouting brief`} kind="gccuiScoutingBrief"><section className="g8seasonplan gccuiSeasonBrief" aria-label="Previous season planning" data-v9-scouting-brief="react"><span className="g8eyebrow">{data.year} · BEFORE YOU BUILD AGAIN</span>{w?<><p>{w.scored<w.conceded?`${w.label} had your largest sampled scoring-rate deficit: ${w.scored.toFixed(2)} scored and ${w.conceded.toFixed(2)} conceded per over.`:'You matched or outscored opponents in every sampled phase.'} Use the scorebooks as a starting point for scouting.</p><details className="g8moredata"><summary>Review {data.year} phase evidence</summary>{data.phases.map(p=><p key={p.key}><b>{p.label}</b> · {p.scored.toFixed(2)} scored / {p.conceded.toFixed(2)} conceded per over · {p.batBalls} batting / {p.bowlBalls} bowling balls.</p>)}<p>Regular-season scorebooks only. Phases require at least 36 legal balls per side. Chase lengths and wickets affect these rates; they do not establish causes.</p></details></>:<p>No previous-season phase evidence was retained for this save. Review the current squad before making changes.</p>}{data.market&&<OffseasonControl label="Review squad" action="offseasonPane" args={['players']}/>}</section></NativeDisclosure>;
}
const plural=(n,word)=>`${n} ${word}${n===1?'':'s'}`;
function DepartureGuide({data:d}) {return <section className="g8departureguide" aria-label="Your departure allowance" data-v9-departure-guide="react"><h3>{plural(d.retired,'retirement')} · {plural(d.remaining,'voluntary departure')} left</h3><p>Retirements are uncapped. Each retirement, release or player traded out uses the four-departure allowance. Incoming players do not restore it.</p><div className="g8rulefacts"><span><strong>{plural(d.releases,'optional release')} left</strong><small>Maximum two per year</small></span><span><strong>{plural(d.trades,'trade')} left</strong><small>Outgoing players also use the allowance</small></span></div>{d.retired>=4&&<p>All retirements stand. No further voluntary departures are available.</p>}{d.vacancies>0&&<p>All vacant places can be filled in the draft. Any supplementary picks come after the ordinary rounds, continuing the snake order.</p>}</section>}
function ManagementAllowance({data:d}) {return <section className="gccuiAllowance" aria-label="Available squad changes" data-v9-allowance="react"><strong>{plural(d.releases,'release')} · {plural(d.trades,'trade')} left</strong><span>{plural(d.remaining,'voluntary departure')} remaining</span><NativeDisclosure title="Departure rules"><DepartureGuide data={d}/></NativeDisclosure></section>}
function SquadFilters({value}) {
  const options=[['ALL','All roles'],['BAT','Batters'],['WK-BAT','Keepers'],['AR','All-rounders'],['BOWL','Bowlers']];
  return <div className="g8squadfilters gccOffseasonRoles" role="group" aria-labelledby="gccSquadRoleLabel" data-v9-squad-filter="react">
    <span id="gccSquadRoleLabel">Role</span>
    {options.map(([key,label]) => <OffseasonControl key={key} action="squadFilter" args={[key]} label={label} pressed={value===key}/>)}
  </div>;
}
function ManagementRules(){return <NativeDisclosure title="Releases, trades & replacement picks"><div className="g8rulesgrid"><RuleNote title="Your squad stays" copy="Keeping players requires no action. Releases are optional and return a player to the pool for any club to draft."/><RuleNote title="Trading window" copy="Up to two deals per club each year, from 2009. Offseason trades close when the draft begins. Only owned Round 1 and Round 2 picks can be traded, after the draw."/><RuleNote title="Replacement selections" copy="Ordinary selections cover up to four retirement vacancies. Vacancies from releases, net outgoing trades and further retirements are filled by supplementary picks at the end, continuing the snake order. Your exact selections appear after the draw."/></div></NativeDisclosure>}
function SquadMovements({groups}) {return <NativeDisclosure title="Squad changes">{groups.map(g=><section key={g.title} className="g8listdepartures" data-v9-movement="react"><h3>{g.title}</h3>{g.players.length?g.players.map(p=><div key={p.id}><b>{p.name}</b><span>{p.role}</span></div>):<p>{g.empty}</p>}</section>)}</NativeDisclosure>}
function ArrivalCard({p}) {return <article className={`gccuiPlayer g8role-${p.role}`} data-key={`player-${p.id}`} data-v9-arrival="react"><button className="gccuiPlayerScout" type="button" data-action="inspect" data-args={JSON.stringify([p.id])} aria-label={`Scout ${p.name}`} aria-description={`Overall ability: ${p.rating.value}`}><span className="gccuiPlayerOverall" title="Overall ability"><span className="gccuiPlayerMonogram" aria-hidden="true">{p.monogram}</span><Rating {...p.rating}/><small>OVR</small></span><span className="gccuiPlayerIdentity"><b><span className="gccuiPlayerName">{p.name}</span><small className="gccuiPlayerAge">Age {p.age}</small></b><span className="gccuiPlayerBio"><abbr title={p.country}>{p.code}</abbr><span>Age {p.age}</span></span><span className="gccuiPlayerRole"><ClubMark markup={p.roleIcon}/>{p.roleLabel}</span></span></button><dl className="gccuiPlayerSkills" style={{'--skill-count':p.skills.length}}>{p.skills.map(({label,rating})=><div key={label}><dt>{label}</dt><dd><Rating {...rating}/></dd></div>)}</dl><footer><button type="button" className="gccuiScoutAction" data-action="inspect" data-args={JSON.stringify([p.id])} aria-label={`Full report for ${p.name}`}><ClubMark markup={p.searchIcon}/>Scout</button></footer></article>}
function Arrivals({data}) {const cards=list=><div className="gccui gccuiPlayers">{list.map(p=><ArrivalCard key={p.id} p={p}/>)}</div>;return <NativeDisclosure title={`New arrivals · ${data.count}`}>{cards(data.players.slice(0,12))}{data.players.length>12&&<NativeDisclosure title="View remaining arrivals">{cards(data.players.slice(12))}</NativeDisclosure>}<p>New to the league this year. Other free agents also enter the draft.</p></NativeDisclosure>}

function DraftRoom({year,annual,keeperWarning,turn,selected,club,speed,filters,pool,companion,scouting,guide,icons}) {
  const mine=pool.canPick;
  const pickLabel=turn ? `${turn.supplementary ? 'Supplementary' : 'Round '+turn.round} · Pick ${turn.number}` : 'Draft complete';
  return <div className="gccui gccuiDraft gccV9Draft" data-v9-draft-room="react">
    <div className="gccV9Desk">
      <ScreenHeader kicker={year + (annual ? " · Annual draft" : " · Foundation draft")}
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
        <ActionBar className="gccuiTurnActions" data-v9-draft-controls={turn ? "active" : undefined} aria-label="Draft controls">
          <button type="button" className="g8button g8ghost gccuiMobileSquad" data-action="draftSquad" data-args="[]" aria-haspopup="dialog"
            onClick={event => event.currentTarget.focus({preventScroll:true})}>
            <span>Squad · {selected}/15</span></button>
          {turn ? <>
            <div className="gccDraftSpeedGroup" role="group" aria-label="Draft speed">
              {[1, 2, 4].map((pace, index) =>
                <button key={pace} type="button" className="gccDraftControl"
                  data-action="setDraftSpeed" data-args={JSON.stringify([index])}
                  aria-pressed={speed === pace}>{pace}×</button>)}
            </div>
            <button type="button" className="gccDraftControl" data-action="skipPick"
              data-args="[]" disabled={mine}>Skip to my pick</button>
          </> : <MatchAction action={annual ? 'annualList' : 'team'} label={annual ? 'Review final list' : 'Enter the team room'} primary/>}
        </ActionBar>
      </section>
    </div>
    {scouting && <ScoutingBrief data={scouting}/>}
    <div className="gccuiDraftGrid">
      <Panel className="gccuiPool" primary>
        <SectionHeader title="Available players" icon={icons.search} meta={pool.players.length + " available"}/>
        <div className="gccDraftFilters">
          <div className="gccDraftSearch">
            <label htmlFor="g8search">Find player</label>
            <div className="gccDraftSearchRow">
              <input id="g8search" className="gccDraftField" type="search" data-input="search"
                placeholder="Name or country" defaultValue={filters.search}/>
              <button type="button" className="gccDraftControl" data-action="clearDraftSearch"
                data-args="[]" aria-label="Clear player search" disabled={!filters.search}>Clear</button>
            </div>
          </div>
          {filters.selects.map(({id,label,input,value,options}) => input === 'filter' ?
            <div key={id} className="gccDraftRoles">
              <span id="gccDraftRoleLabel">{label}</span>
              <div id={id} className="gccDraftRoleGroup" role="group" aria-labelledby="gccDraftRoleLabel">
                {options.map(([key,name]) =>
                  <button key={key} id={`gccDraftRole-${key}`} type="button" className="gccDraftControl"
                    data-action="setDraftRole" data-args={JSON.stringify([key])}
                    aria-pressed={value===key}>{name}</button>)}
              </div>
            </div> :
            <label key={id} htmlFor={id} className="gccDraftSort">{label}
              <select id={id} className="gccDraftField" data-input={input} defaultValue={value}>
                {options.map(([key,name]) => <option key={key} value={key}>{name}</option>)}
              </select>
            </label>)}
        </div>
        <div id="g8pool"><PlayerPool {...pool}/></div>
      </Panel>
      <Panel as="aside" className="gccuiCompanion" aria-label="Your draft squad">
        <header className="gccuiClubHead"><ClubMark markup={club.badge}/>
          <div><h2>{club.name}</h2><p>{selected}/15 players selected</p></div></header>
        <div className="gccuiCompanionBody"><DraftCompanion {...companion}/></div>
      </Panel>
    </div>
    <div className="gccuiHelp"><DraftGuide data={guide}/></div>
  </div>;
}

function TeamScreen({desk,venue,returning,pane,bench,order,incoming,pendingSwapIn,brief,benchIcon,xiIcon}) {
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
      <Panel className="gccuiBench">
        <SectionHeader title={order.length===11?'Bench':'Available players'} icon={benchIcon} meta={bench.length+' players'}/>
        {bench.length ? bench.map(player=><LineupRow key={player.id} {...player} pendingSwapIn={pendingSwapIn}/>) : <p className="gccuiEmpty">Every available player is selected.</p>}
      </Panel>
      <Panel className="gccuiXI" primary>
        <SectionHeader title="Starting XI" icon={xiIcon} meta="Batting order"/>
        {swapping ? <div className="gccuiSwapPrompt" role="status"><strong>{incoming} is coming in.</strong>
          <span>Choose who they replace.</span><MatchAction action="cancelSwap" label="Cancel swap"/></div> :
          <p className="gccuiOrderHint">Select a name to scout. Use the arrows to change the order.</p>}
        <ol className="gccuiOrder">{order.map(player=><LineupRow key={player.id} {...player} pendingSwapIn={pendingSwapIn}/>)}</ol>
        {!order.length && <p className="gccuiEmpty">Select eleven players from your squad.</p>}
        <OrderTools swapping={swapping}/>
      </Panel>
      <div className="gccuiTeamDetails"><ManagementBrief {...brief}/><details className="g8disclosure"><summary>Selection essentials</summary><div className="g8disclosurebody"><div className="g8rulesgrid">{[
['Choose roles, not just ratings','Batting order affects performance. Open a player to see their batting position and detailed skills; select a name in your XI to change their place.'],
['Cover a full innings','Choose a recognised keeper when your squad has one. With no specialist on the list, the best keeper in your XI takes the gloves at their actual rating. Choose an attack suited to the contest.'],
['Read the conditions','The preview uses the match venue and weather. Your home ground is not used for every fixture. Ratings describe ability, not a predicted score or a guaranteed win.']].map(([title,copy])=><section key={title} className="g8rulenote"><strong>{title}</strong><p>{copy}</p></section>)}</div></div></details></div>
    </div>
  </div>;
}


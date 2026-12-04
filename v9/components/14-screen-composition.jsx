// Opt-in reference-screen primitives; legacy callers retain existing presentation.
function ScreenHeader({kicker,title,icon,note,actions,selection=false}) {
  return <header className={`gccPrimitiveScreenHeader ${selection?'gccV9SelectionTitle':'gccuiHeading gccV9ScreenHeading'}`} data-v9-primitive="screen-header">
    {icon && <div className="gccuiHeadingIcon"><ClubMark markup={icon}/></div>}
    {selection ? <><span>{kicker}</span><h1>{title}</h1>{note && <p role="status">{note}</p>}</> :
      <div className="gccV9HeadingCopy"><span className="gccuiKicker">{kicker}</span><h1>{title}</h1>{note && <p>{note}</p>}</div>}
    {actions && <ActionBar>{actions}</ActionBar>}
  </header>;
}
function Panel({as:Tag='section',className='',primary=false,children,...attrs}) {
  return <Tag {...attrs} className={`gccuiPanel gccPrimitivePanel ${primary?'gccPrimitivePanelPrimary':''} ${className}`} data-v9-primitive="panel">{children}</Tag>;
}
function SectionHeader({title,icon,meta,actions}) {
  return <header className="gccuiPanelHead gccV9PanelHeading gccPrimitiveSectionHeader" data-v9-primitive="section-header">
    <h2>{icon && <ClubMark markup={icon}/>}<span>{title}</span></h2>
    {meta && <span>{meta}</span>}{actions}
  </header>;
}
function ActionBar({className='',children,...attrs}) {
  return <div {...attrs} className={`gccPrimitiveActionBar ${className}`} data-v9-primitive="action-bar">{children}</div>;
}

function ResultBody({score,worm,awards,continuation,ladder,analysis}) {
  return <><ResultScoreCard {...score}/>{!score?.noResult&&<><MatchWorm {...worm}/><MatchAwards {...awards}/></>}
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
      <OffseasonControl label="Back to overview" action="offseasonPane" args={['overview']}/>}/>
    {managing ? <>
      <ManagementAllowance data={allowance}/>
      <section className="g8sheet g8manageworkspace">
        <div className="g8sectionhead"><h2>{players} players</h2><span>{remaining} optional {remaining===1?'release':'releases'} left</span></div>
        <SquadFilters value={filters}/>
        {managed.length ? <ManagedPlayers players={managed}/> : <p>No players in this role.</p>}
        <ScoutingBrief data={scouting}/>
        <div className="gccuiManageContinue"><OffseasonControl action={continueAction} label={continueLabel} primary/></div>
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


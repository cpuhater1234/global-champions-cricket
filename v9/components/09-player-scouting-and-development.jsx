function DialogClose({title}) {
  return <button type="button" className="g8dialogclose gccShellControl gccShellAction" data-action="close" data-args="[]"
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
function ManagementConsequences({data, finals=false}) {if(!data)return null;const {events,urgent,concerns,positive}=data,n=events.length;return <section className={`gccuiConsequences ${finals ? '' : 'g8dressingroom'} ${urgent?'has-urgent':''}`} aria-label="Match management consequences" data-v9-consequences="react"><header><span className="g8eyebrow">BEYOND THE SCORE</span><h2>What this changes</h2></header>{n?<><p className="gccuiConsequenceCount"><strong>{n} management consequence{n===1?'':'s'}</strong>{urgent?` · ${urgent} urgent`:''}{concerns?` · ${concerns} role or selection concern${concerns===1?'':'s'}`:''}{positive?` · ${positive} positive`:''}</p>{urgent>0&&<p className="gccuiConsequenceAlert">A commitment was not met or a player requested a move. Review the changes before continuing.</p>}<details className="gccuiConsequenceList"><summary>{n===1?'Review this consequence and affected player':`Review all ${n} consequences and affected players`}</summary><ol>{events.map((e,i)=><li key={i}><div><strong>{e.label}</strong><p>{e.text}</p></div>{e.player&&<ResultAction label={`Review ${e.player.name}`} action="manageInspect" args={[e.player.id]}/>}</li>)}</ol></details></>:<p className="gccuiConsequenceQuiet">No new management consequences recorded for this match.</p>}</section>}
function DecisionRail({state, evidence, consequence, nextAction, tone='neutral', className='', label='Decision summary', children}) {
  const items = [
    state && ['State', state],
    evidence && ['Evidence', evidence],
    consequence && ['Consequence', consequence],
    nextAction && ['Next action', nextAction]
  ].filter(Boolean);
  if (!items.length && !children) return null;
  return <section className={`gccDecisionRail gccDecisionRail-${tone} ${className}`} aria-label={label} data-v9-decision-rail="react" data-v9-primitive="decision-rail">
    {children ||
    <dl className="gccDecisionRailGrid">
      {items.map(([label, value]) => <div key={label} className="gccDecisionRailItem" data-decision-beat={label.toLowerCase().replace(/ /g,'-')}>
        <dt>{label}</dt>
        <dd>{value}</dd>
      </div>)}
    </dl>}
  </section>;
}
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

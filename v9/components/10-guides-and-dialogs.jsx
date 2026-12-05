function ShellDialogAction({action,label,primary=false,danger=false}) {
  const variant=danger ? 'Danger' : primary ? 'Primary' : 'Secondary';
  return <button type="button" className={`gccShellControl gccShellAction gccShellControl${variant}`}
    data-action={action} data-args="[]"><span>{label}</span></button>;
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
    <footer className="g8guidefooter"><ShellDialogAction action="close" label="Back to game" primary/></footer>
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
          <summary onMouseDown={event=>{if(event.button===0)event.preventDefault();}}
            onClick={event=>event.currentTarget.focus({preventScroll:true})}>{rule.heading}</summary>
          <div className="gccGuideDisclosureBody">
            <div className="g8rulegrid"><GuideCards cards={rule.cards}/></div>
          </div>
        </details>)}</div>}
    </article>
    <footer className="g8guidefooter">
      <nav aria-label="Game guides">{guideLinks.map(([key,label]) =>
        <button key={key} type="button" className={`gccGuideNav gccShellControl gccShellAction ${key===active?'g8guidecurrent':''}`}
          data-action={key} data-args="[]" aria-label={label} aria-current={key===active?'page':undefined} disabled={key===active}>
          <ClubMark markup={icons[key]}/><span>{label}</span>
        </button>)}
      </nav>
      <ShellDialogAction action="close" label="Back to game" primary/>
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
      <ShellDialogAction action={resume ? 'continueSaved' : 'close'} label={resume ? 'Open saved career' : 'Keep career'}/>
      <ShellDialogAction action="fresh" label="Start again" danger/>
    </div>
  </div>;
}
function ClubConfirm({name,colour,ink,badge,meta,identity,ground,trait,groundRead,plan,bands}) {
  return <div data-v9-club-confirm="react" style={{'--club-accent':colour}}><section className="g8clubidentity g8clubidentitypanel" aria-label={`${name} club identity`}><div className="g8clubmark"><ClubMark markup={badge}/></div><div className="g8clubmetastrip">{meta.map((text,i)=><span key={i}>{text}</span>)}</div>{identity&&<p className="g8clubidentitytext">{identity}</p>}</section><div className="g8clubbrief"><section className="g8sheet"><header className="g8briefhead"><span className="g8eyebrow">HOME GROUND</span><h3>{ground}</h3></header><div className="g8briefbody"><span className="g8groundtrait">{trait}</span><p>{groundRead}</p><div className="g8groundbands">{bands.map(b=><div className="g8conditionread" key={b.label}><div><b>{b.label}</b><strong>{b.band}</strong></div><div className="g8conditiongauge" role="img" aria-label={`${b.label}: ${b.band}`}><span style={{'--position':`${b.position}%`}}/></div><div className="g8conditionends">{b.ends.map((e,i)=><span key={i}>{e}</span>)}</div></div>)}</div></div></section><section className="g8sheet g8clubplan"><header className="g8briefhead"><span className="g8eyebrow">BUILD YOUR SIDE</span><h3>{plan.title}</h3></header><div className="g8briefbody"><ol className="g8clubpriorities">{plan.priorities.map(([title,note],i)=><li key={i}><span className="g8prioritynumber" aria-hidden="true">{i+1}</span><div><strong>{title}</strong><p>{note}</p></div></li>)}</ol></div></section></div><div className="g8actions g8clubconfirm" style={{'--gcc-accent':colour,'--gcc-accent-ink':ink}}><ShellDialogAction action="confirmClub" label="Select club" primary/></div></div>;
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


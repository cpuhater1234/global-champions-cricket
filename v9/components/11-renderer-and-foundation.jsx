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
        <button type="button" id={`g8club-${index}`} className="gccShellControl gccShellAction gccShellControlSecondary" aria-haspopup="dialog" aria-expanded={false}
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


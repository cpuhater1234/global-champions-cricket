function TradeControl({action='close', label, primary=false, args=[], disabled=false, scout, ariaLabel, popup=false}) {
  return <button type="button" className={`gccTradeControl${primary ? ' gccTradePrimary' : ''}`}
    data-action={action} data-args={JSON.stringify(args)} disabled={disabled}
    data-trade-scout={scout} aria-label={ariaLabel}
    aria-haspopup={popup ? 'dialog' : undefined} aria-expanded={popup ? false : undefined}>
    <span>{label}</span></button>;
}
function OffseasonControl({action, label, primary=false, args=[], disabled=false, danger=false, pressed, ariaLabel, icon}) {
  return <button type="button" className={`gccOffseasonControl${primary ? ' gccOffseasonPrimary' : ''}${danger ? ' gccOffseasonDanger' : ''}`}
    data-action={action} data-args={JSON.stringify(args)} disabled={disabled}
    aria-pressed={pressed} aria-label={ariaLabel}>
    {icon && <ClubMark markup={icon}/>}<span>{label}</span></button>;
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
      <OffseasonControl label="Keep player" action="close" primary/>
      <OffseasonControl label={`Release ${name}`} action="confirmRelease" args={[id]} danger/>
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
      <TradeControl label="Confirm and send offer" action="confirmTrade" primary disabled={blocked}/>
      <TradeControl label="Edit trade" action="editTrade"/>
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
    <DecisionRail
      state={blocked ? 'Deal incomplete or blocked' : impact.problem ? 'Review only · offer blocked' : 'Deal ready for review'}
      evidence={status}
      consequence="Outgoing players use your four-departure allowance; incoming players do not restore it."
      nextAction={blocked ? 'Adjust players or picks to form a valid deal' : 'Select Review trade to inspect the full impact'}
      tone={blocked ? 'warn' : 'positive'}
    />
    <div className="g8actions">
      <TradeControl label="Review trade" action="propose" primary disabled={blocked}/>
      <TradeControl label="Keep my squad" action="close"/>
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
      <div className="g8actions"><TradeControl label="Back to my squad" action="close" primary/></div>
    </> : <>
      <p>No players or picks moved. You can change the package or keep your side.</p>
      <div className="g8actions">
        <TradeControl label="Try another offer" action="editTrade" primary/>
        <TradeControl label="Keep my squad" action="close"/>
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
      <OffseasonControl label="Confirm list · reveal order" action="annualDraw" primary/>
      <OffseasonControl label="Back to my squad" action="close"/>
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

function FinalSquad({players, ready, year, additions, departures}) {
  const cutting = !ready && players.length > 15;
  return <section className="g8sheet" data-v9-final-squad="react">
    {additions && <section aria-label="Squad changes">
      <h2>Squad changes</h2>
      <dl>
        <div><dt>Joined</dt><dd>{additions.join(', ') || 'None'}</dd></div>
        <div><dt>Departed</dt><dd>{departures.join(', ') || 'None'}</dd></div>
      </dl>
    </section>}
    <h2>{players.length}/15 players</h2>
    <ol className="g8roster">{players.map(({id,name,overall,role}) => <li key={id}>
      <div><b>{name} <span className="g8rowrating" aria-label={`Current player rating ${overall}`}>{overall}</span></b>
        <small>{role}</small></div>
      <OffseasonControl action={cutting ? 'finalCut' : 'inspect'} args={[id]}
        ariaLabel={cutting ? `Release ${name}` : `Scout ${name}`} label={cutting ? 'Release' : 'Scout'}/>
    </li>)}</ol>
    <div className="g8actions">
      <OffseasonControl action={ready ? 'annualTeam' : 'lodgeList'} primary
        disabled={!ready && players.length !== 15}
        label={ready ? `Name ${year} XI` : 'Lodge the final fifteen'}/>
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
      <OffseasonControl label="Keep player" action="close" primary/>
      <OffseasonControl label="Confirm release" action="confirmFinalCut" args={[id]} danger/>
    </div>
  </div>;
}


import React from 'react';
import {createRoot} from 'react-dom/client';
import {flushSync} from 'react-dom';
import {renderToStaticMarkup} from 'react-dom/server.browser';

function Rating({value, band, tone}) {
  return value === null ? <strong>—</strong> :
    <strong className="gccRatingValue" data-tier={band} style={{'--rating-color': tone}}>{value}</strong>;
}

// View models are recreated by the controller on every render. Compare the
// displayed fields explicitly rather than relying on object identity.
// Keep static scout content separate from the changing Pick availability.
function sameDraftPlayer(a,b) {
  return a.id===b.id && a.name===b.name && a.age===b.age &&
    a.role===b.role && a.roleLabel===b.roleLabel && a.roleIcon===b.roleIcon &&
    a.metric===b.metric && a.rating.value===b.rating.value &&
    a.rating.band===b.rating.band && a.rating.tone===b.rating.tone;
}

const DraftScoutButton = React.memo(function DraftScoutButton({player}) {
  const {id, name, age, roleLabel, roleIcon, rating, metric} = player;
  const args = JSON.stringify([id]);
  return <button className="gccuiPlayerScout" type="button" data-action="inspect" data-args={args}
        aria-label={`Scout ${name}`} aria-description={`${metric}: ${rating.value ?? 'not applicable'}`}>
        <span className="gccuiPlayerOverall" title={metric}><Rating {...rating}/></span>
        <span className="gccuiPlayerIdentity">
          <b><span className="gccuiPlayerName">{name}</span><small className="gccuiPlayerAge">Age {age}</small></b>
          <span className="gccuiPlayerRole">
            <span className="gccV9RoleIcon" aria-hidden="true" dangerouslySetInnerHTML={{__html: roleIcon}}/>
            {roleLabel}
          </span>
        </span>
      </button>;
}, (a,b)=>sameDraftPlayer(a.player,b.player));

const PlayerRow = React.memo(function PlayerRow({player, canPick}) {
  const {id, name, role} = player;
  const args = JSON.stringify([id]);
  return (
    <article className={`gccuiPlayer g8role-${role}`} data-key={`player-${id}`}>
      <DraftScoutButton player={player}/>
      <footer><button type="button" className="g8button g8primary" data-action="draftPlayer"
        data-args={args} disabled={!canPick} aria-label={`Pick ${name}`}><span>Pick</span></button></footer>
    </article>
  );
}, (a,b)=>a.canPick===b.canPick && sameDraftPlayer(a.player,b.player));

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


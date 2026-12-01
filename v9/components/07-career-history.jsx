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


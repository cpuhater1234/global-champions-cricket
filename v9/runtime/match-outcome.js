/* GCC rain result contract. No resource approximation: caller supplies a verified target or par. */
window.GCC8_MATCH_OUTCOME=(()=>{
 const require=(ok,msg)=>{if(!ok)throw Error(msg);};
 const int=(n,min,max)=>Number.isSafeInteger(n)&&n>=min&&n<=max;
 function innings(i){
  if(i===null)return null;
  require(i&&int(i.total,0,10000)&&int(i.wickets,0,10)&&int(i.balls,0,120),'Invalid innings');
  const limit=(i.allocatedOvers??20)*6;
  require(int(limit,30,120)&&limit%6===0&&i.balls<=limit,'Invalid innings allocation');
  return {runs:i.total,wickets:i.wickets,balls:i.balls,limit,stopped:i.rain?.stopped===true};
 }
 function decide({firstClub,secondClub,first,second,termination='complete',minimumBalls=30,adjustment=null,superOverWinner=null}){
  require(typeof firstClub==='string'&&typeof secondClub==='string'&&firstClub&&secondClub&&firstClub!==secondClub,'Invalid clubs');
  require(['complete','rain'].includes(termination)&&int(minimumBalls,30,120),'Invalid match conditions');
  const a=innings(first),b=innings(second),rain=termination==='rain';
  const noResult=()=>({status:'noResult',winner:null,method:null,margin:null,nrr:null,label:'Match abandoned - no result'});
  const aComplete=a&&(a.balls===a.limit||a.wickets===10);
  if(!a||!b||!aComplete||a.balls<minimumBalls&&a.wickets!==10){require(rain,'First innings not complete');return noResult();}
  // A target already achieved before a scheduled stoppage is a completed match,
  // not a retrospective par comparison. Rain termination requires the minimum.
  if(rain&&b.balls<minimumBalls&&b.wickets!==10)return noResult();
  const changed=a.limit!==b.limit||first.initialAllocation!==undefined||second.initialAllocation!==undefined;
  if(adjustment===null){require(!rain&&!changed,'Verified revised target or par required');}
  else {
   require(['standardDL','DLS'].includes(adjustment.method)&&typeof adjustment.source==='string'&&adjustment.source.trim().length>0,'Target method and provenance required');
   require(adjustment.firstRuns===a.runs&&adjustment.secondBalls===b.balls&&adjustment.secondWickets===b.wickets&&adjustment.secondLimit===b.limit,'Stale target snapshot');
   require(adjustment.kind===(rain?'par':'target')&&int(adjustment.value,rain?0:1,10001),'Incorrect target or par');
  }
  const par=adjustment?(rain?adjustment.value:adjustment.value-1):a.runs;
  const reached=b.runs>par, completed=b.balls===b.limit||b.wickets===10;
  require(rain||completed||reached,'Second innings not complete');
  require(b.balls>=minimumBalls||b.wickets===10||(!rain&&reached),'Minimum overs not met');
  const difference=b.runs-par, tied=difference===0;
  require(!superOverWinner||tied&&[firstClub,secondClub].includes(superOverWinner),'Invalid Super Over winner');
  const winner=tied?(superOverWinner||null):difference>0?secondClub:firstClub;
  const status=winner?'win':'tie',method=adjustment?.method??null;
  // NRR uses regulation innings only. A zero-legal-ball completed chase needs
  // an explicit competition policy; never invent an extra legal delivery.
  const nrrA=adjustment?{runs:par,balls:rain?b.balls:b.limit}:{runs:a.runs,balls:a.wickets===10?a.limit:a.balls};
  const nrrB={runs:b.runs,balls:rain?b.balls:b.wickets===10?b.limit:b.balls};
  require(nrrA.balls>0&&nrrB.balls>0,'Zero-ball NRR requires competition policy');
  const margin=tied?null:rain||difference<0?{value:Math.abs(difference),unit:'runs'}:{value:10-b.wickets,unit:'wickets',ballsRemaining:b.limit-b.balls};
  require(!margin||margin.value>0,'Invalid winning margin');
  const label=tied?(winner?'Won in a Super Over':'Match tied'):margin.unit==='runs'?`Won by ${margin.value} ${margin.value===1?'run':'runs'}`:`Won by ${margin.value} ${margin.value===1?'wicket':'wickets'}`;
  return {status,winner,method,margin,nrr:{[firstClub]:nrrA,[secondClub]:nrrB},label:label+(method?` (${method==='DLS'?'DLS':'D/L Standard'})`:'')};
 }
 const numTies=row=>row.t===undefined?row.p-row.w-row.l-(row.nr??0):row.t;
 function update(table,teamGames,home,away,outcome){
  require(home!==away&&table[home]&&table[away]&&['win','tie','noResult'].includes(outcome?.status),'Invalid table result');
  const codes=[home,away],win=outcome.status==='win';
  require(win?codes.includes(outcome.winner):outcome.winner===null,'Invalid result winner');
  require(outcome.status==='noResult'?outcome.nrr===null:outcome.nrr&&codes.every(c=>int(outcome.nrr[c]?.runs,0,10000)&&int(outcome.nrr[c]?.balls,1,120)),'Invalid NRR contribution');
  const rows=codes.map(c=>{
   const r=table[c],t=numTies(r),nr=r.nr??0;
   require(['p','w','l','pts','runsFor','runsAgainst','ballsFor','ballsAgainst'].every(k=>int(r[k],0,Number.MAX_SAFE_INTEGER))&&int(t,0,r.p)&&int(nr,0,r.p)&&r.p===r.w+r.l+t+nr&&r.pts===2*r.w+t+nr&&int(teamGames[c],0,Number.MAX_SAFE_INTEGER)&&teamGames[c]===r.p,'Invalid existing ladder row');
   return {...r,t,nr};
  });
  for(let i=0;i<2;i++){
   const c=codes[i],o=codes[1-i],r=rows[i];r.p++;
   if(win){if(outcome.winner===c){r.w++;r.pts+=2;}else r.l++;}
   else {r[outcome.status==='tie'?'t':'nr']++;r.pts++;}
   if(outcome.nrr){const f=outcome.nrr[c],a=outcome.nrr[o];r.runsFor+=f.runs;r.runsAgainst+=a.runs;r.ballsFor+=f.balls;r.ballsAgainst+=a.balls;}
   r.nrr=r.ballsFor&&r.ballsAgainst?r.runsFor/(r.ballsFor/6)-r.runsAgainst/(r.ballsAgainst/6):0;
  }
  // Validate both rows before committing either one.
  for(let i=0;i<2;i++){Object.assign(table[codes[i]],rows[i]);teamGames[codes[i]]++;}
 }
 function validLadderRow(t){
  if(!t||typeof t!=='object'||Array.isArray(t)||!Number.isFinite(t.nrr))return false;
  const ties=numTies(t),noResults=t.nr===undefined?0:t.nr;
  return ['p','w','l','pts','runsFor','runsAgainst','ballsFor','ballsAgainst'].every(k=>Number.isSafeInteger(t[k])&&t[k]>=0)&&Number.isInteger(ties)&&ties>=0&&Number.isInteger(noResults)&&noResults>=0&&t.p<=14&&t.w<=14&&t.l<=14&&t.pts<=28&&t.p===t.w+t.l+ties+noResults&&t.pts===2*t.w+ties+noResults;
 }
 return {decide,update,validLadderRow,numTies};
})();

'use strict';
// Staged view model: preserve actual scorecards, never substitute NRR figures.
const {readNativeRainResult}=require('./native-rain-save-bridge.cjs');
const overs=b=>Math.floor(b/6)+'.'+b%6;
const name=p=>typeof p?.name==='string'&&p.name.trim()?p.name:'Player '+p.id;
function rainPresentation(r,fixture,year,ids,deps){
 const d=readNativeRainResult(r,fixture,year,ids,deps),a=r.rainRecord.adjudication;
 const clubs={[r.home.abbr]:r.home,[r.away.abbr]:r.away};
 const sides=d.innings.map(({club,scorecard:i},index)=>{
  const c=clubs[club],base={club,name:c.name,colour:c.c||'#334155',ink:c.ink||c.t||'#fff',points:d.status==='win'?(d.winner===club?2:0):1};
  if(!i)return {...base,played:false};
  let runs=0,balls=0,wickets=0;const fall=[];
  for(const delivery of i.deliveries){runs+=delivery.runs;if(delivery.legal)balls++;if(delivery.wicket)fall.push({wicket:++wickets,runs,overs:overs(balls)});}
  const ledger=index?a.secondLedger:a.firstLedger,initial=index?r.rainRecord.secondLimit:r.rainRecord.firstLimit;
  const finalReduction=index?r.rainRecord.finalReduction:null;
  const last=(i.rain?.events||[]).filter(e=>e.action==='reduce').at(-1);
  const limit=ledger?.limit??finalReduction?.newLimit??(last?last.newOvers*6:initial);
  return {...base,played:true,score:i.wickets===10?String(i.total):i.total+'/'+i.wickets,overs:overs(i.balls),allocation:limit/6,
   note:i.wickets===10?'All out':i.rain?.stopped?(finalReduction?'Target reached after reduction':'Rain stopped play'):i.balls===limit?'Innings complete':index===1&&d.winner===club?'Target reached':'Innings closed',
   batting:i.card.batting.filter(b=>!b.dnb).map(b=>({id:b.player.id,name:name(b.player),dismissal:b.dismissal,runs:b.runs,balls:b.balls,fours:b.fours,sixes:b.sixes,strike:b.balls?(100*b.runs/b.balls).toFixed(1):'–'})),
   dnb:i.card.batting.filter(b=>b.dnb).map(b=>name(b.player)),extras:i.card.extras,fall,
   bowling:i.card.bowling.map(b=>({id:b.player.id,name:name(b.player),overs:overs(b.balls),runs:b.runs,wickets:b.wickets,economy:b.balls?(6*b.runs/b.balls).toFixed(2):'–'})),
   interruptions:(i.rain?.events||[]).filter(e=>['stop','reduce','resume'].includes(e.action)).map(e=>({at:overs(e.atBall),text:e.action==='stop'?(finalReduction?'Allocation reduced to '+finalReduction.newLimit/6+' overs; revised target reached':'Play stopped'):e.action==='resume'?'Play resumed':'Allocation reduced to '+e.newOvers+' overs'}))
  };
 });
 const winner=d.winner?clubs[d.winner].name:null;
 const unit=d.margin?.unit.replace(/s$/,'');
 const margin=d.margin?d.margin.value+' '+unit+(d.margin.value===1?'':'s'):null;
 const reason={'First innings below minimum':'Rain ended the first innings before five overs could be completed.','Second innings not started':'Rain prevented the chase from starting.','Second innings below minimum':'Rain ended the chase before five overs could be completed.'}[d.reason]||'';
 return {context:'Round '+r.round+' · '+fixture.home.ground,status:d.status,method:d.method==='standardDL'?'D/L Standard':null,
  headline:d.status==='win'?winner+' won by '+margin:d.status==='tie'?'Match tied':'Match abandoned',
  reason:d.status==='noResult'?reason:a.rainStop?'Result decided at the rain stoppage.':'Result decided using the revised chase target.',
  target:d.target,par:d.par,rainStop:a.rainStop===true,sides,
  nrrNote:d.nrr?'Net run rate uses the competition-adjusted figures. Scorebooks show actual play.':'No net run rate contribution. Actual player statistics are retained.'};
}
module.exports={rainPresentation};

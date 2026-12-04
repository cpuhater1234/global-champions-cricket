'use strict';
// Research transaction only. Does not mutate the supplied career state or enable live rain.
function stageRainMatch({state,fixture,namedXI,first,second,firstLimit=120,secondLimit=120,finalReduction=null,provider,adjudicateDL,ladder,participation,recordStats}){
 const requireThat=(ok,msg)=>{if(!ok)throw Error(msg);};
 const clone=x=>JSON.parse(JSON.stringify(x));
 const int=(n,min,max)=>Number.isSafeInteger(n)&&n>=min&&n<=max;
 const sum=(arr,key)=>arr.reduce((n,row)=>n+row[key],0);
 requireThat(state&&state.table&&state.teamGames&&state.playerSeasonStats&&Array.isArray(state.committedFixtures),'Invalid transaction state');
 requireThat(fixture&&int(fixture.round,1,14)&&typeof fixture.home==='string'&&typeof fixture.away==='string'&&fixture.home!==fixture.away&&[fixture.home,fixture.away].includes(fixture.firstClub),'Invalid league fixture');
 const {home,away,firstClub,round}=fixture,secondClub=firstClub===home?away:home;
 const key=JSON.stringify([round,home,away]);
 requireThat(!state.committedFixtures.includes(key),'Fixture already committed');
 requireThat([home,away].every(c=>Object.hasOwn(state.table,c)&&Object.hasOwn(state.teamGames,c)&&state.teamGames[c]<14&&ladder.validLadderRow(state.table[c])),'Invalid or exhausted ladder row');
 requireThat(namedXI&&Array.isArray(namedXI[home])&&Array.isArray(namedXI[away]),'Named XIs required');
 const xiIds=[...namedXI[home],...namedXI[away]].map(p=>p?.id);
 requireThat(xiIds.length===22&&new Set(xiIds).size===22,'Players cannot appear for both clubs');
 function inspect(i,initialLimit,bat,bowl){
  requireThat(int(initialLimit,30,120)&&initialLimit%6===0,'Invalid initial allocation');
  if(i===null)return {record:null,batting:[],bowling:[]};
  requireThat(i&&int(i.total,0,10000)&&int(i.balls,0,initialLimit)&&int(i.wickets,0,10)&&i.card&&Array.isArray(i.deliveries)&&Array.isArray(i.card.batting)&&Array.isArray(i.card.bowling)&&int(i.card.extras,0,i.total),'Invalid innings scorebook');
  const batting=i.card.batting,bowling=i.card.bowling;
  participation.participants({tossMade:true,namedXI:namedXI[bat]},batting,[]);
  participation.participants({tossMade:true,namedXI:namedXI[bowl]},[],bowling);
  requireThat(i.deliveries.every(d=>int(d.runs,0,10000)&&typeof d.legal==='boolean'),'Invalid delivery row');
  requireThat(sum(i.deliveries,'runs')===i.total&&i.deliveries.filter(d=>d.legal).length===i.balls&&i.deliveries.filter(d=>d.wicket).length===i.wickets&&sum(batting,'runs')+i.card.extras===i.total&&sum(bowling,'balls')===i.balls,'Scorebook totals do not reconcile');
  const reductions=[];
  for(const e of i.rain?.events||[]){
   requireThat(int(e.after,0,i.deliveries.length)&&int(e.atBall,0,i.balls)&&int(e.total,0,i.total)&&int(e.wickets,0,i.wickets),'Invalid rain boundary');
   const prefix=i.deliveries.slice(0,e.after);
   requireThat(sum(prefix,'runs')===e.total&&prefix.filter(d=>d.legal).length===e.atBall&&prefix.filter(d=>d.wicket).length===e.wickets,'Rain boundary does not match deliveries');
   if(e.action==='reduce')reductions.push({balls:e.atBall,wickets:e.wickets,runs:e.total,newLimit:e.newOvers*6});
  }
  const record={runs:i.total,balls:i.balls,wickets:i.wickets,initialLimit,stopped:i.rain?.stopped===true,reductions};
  return {record,batting,bowling};
 }
 const a=inspect(first,firstLimit,firstClub,secondClub);
 const b=inspect(second,secondLimit,secondClub,firstClub);
 requireThat(a.record!==null,'First innings record required; use existing pre-toss washout path instead');
 if(finalReduction!==null){
  const last=second?.rain?.events?.at(-1);
  requireThat(b.record?.stopped&&last?.action==='stop'&&last.atBall===b.record.balls&&last.total===b.record.runs&&last.wickets===b.record.wickets&&finalReduction.balls===b.record.balls&&finalReduction.wickets===b.record.wickets&&finalReduction.runs===b.record.runs,'Immediate reduction win requires matching terminal boundary');
  b.record.stopped=false;b.record.reductions.push(clone(finalReduction));
 }
 const result=adjudicateDL(provider,{first:a.record,second:b.record});
 requireThat(['win','tie','noResult'].includes(result.status),'Cannot commit unfinished match');
 requireThat(finalReduction===null||(result.status==='win'&&result.winner==='second'),'Terminal reduction must produce immediate chase win');
 const outcome={status:result.status,winner:result.winner===null?null:result.winner==='first'?firstClub:secondClub,method:result.method,margin:result.margin,nrr:result.nrr===null?null:{[firstClub]:result.nrr.first,[secondClub]:result.nrr.second}};
 const cards={[firstClub]:{batting:a.batting,bowling:b.bowling},[secondClub]:{batting:b.batting,bowling:a.bowling}};
 // Validate both teams before invoking any recorder.
 for(const c of [home,away])participation.participants({tossMade:true,namedXI:namedXI[c]},cards[c].batting,cards[c].bowling);
 const draft=clone({table:state.table,teamGames:state.teamGames,playerSeasonStats:state.playerSeasonStats,committedFixtures:state.committedFixtures});
 ladder.update(draft.table,draft.teamGames,home,away,outcome);
 for(const c of [home,away]){
  // The recorder is explicitly supplied by the caller and operates on staged stats only.
  recordStats(draft.playerSeasonStats,{abbr:c},clone(cards[c].batting),clone(cards[c].bowling),{tossMade:true,namedXI:clone(namedXI[c])});
  requireThat(ladder.validLadderRow(draft.table[c]),'Invalid staged ladder');
 }
 draft.committedFixtures.push(key);
 // Return replacement fields. Caller must apply together with result/save record.
 return {patch:draft,fixtureKey:key,outcome,adjudication:result,actualScorecards:{[firstClub]:clone(first),[secondClub]:clone(second)},requiresCareerCommit:true};
}
module.exports={stageRainMatch};

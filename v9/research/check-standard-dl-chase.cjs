'use strict';
// Run against the exact compiled GCC playable; no browser or Actions required.
// node v9/research/check-standard-dl-chase.cjs /path/GCC_v9.html <sha256>
const fs=require('node:fs'),vm=require('node:vm'),crypto=require('node:crypto'),assert=require('node:assert/strict');
const {rows}=require('./standard-dl-resource-candidate.json');
const {provider,digest}=require('./standard-dl-provider.cjs');
const {simulate}=require('./standard-dl-chase.cjs');
const {run}=require('./reserve-day-checkpoint.cjs');
const bytes=fs.readFileSync(process.argv[2]);
assert.match(process.argv[3]||'',/^[a-f0-9]{64}$/);
assert.equal(crypto.createHash('sha256').update(bytes).digest('hex'),process.argv[3]);
const html=bytes.toString(),start=html.indexOf('/* GCC shortened-innings research.'),end=html.indexOf('</script>',start);
assert(start>=0&&end>start);
const ctx={window:{}};vm.createContext(ctx);vm.runInContext(html.slice(start,end),ctx);
const engine=ctx.window.GCC8_DELIVERY;
assert.equal(typeof engine.play,'function');
const p=provider(rows,digest(rows)); // Research table, not independently certified.
const R={isKeeper:p=>p.role==='WK',bowlingWorkload:p=>p.workload,bowlPhaseScore:(p,phase)=>p.bowl+({newBall:1,middle:0,death:2}[phase]||0),batPhaseScore:(p,phase)=>p.bat+({powerplay:2,middle:0,death:1}[phase]||0),battingPositionFit:()=>100,bowlingStyle:p=>p.style};
const players=offset=>Array.from({length:11},(_,i)=>({id:offset+i,name:'Player '+(offset+i),role:i===0?'WK':'OTHER',workload:i>=5?4:0,bat:90-i*2,bowl:55+i*3,keeping:i===0?88:20,style:i%2?'SPIN':'PACE',power:80}));
function fixture(){
 const order=players(1),bowlers=players(30);
 return {batClub:{abbr:'BAT',name:'Batting XI'},bowlClub:{abbr:'BWL',name:'Bowling XI'},order,bowlers,estimate:{pp:54,mid:72,death:44,wickets:6,bowlingPlan:Array.from({length:20},(_,i)=>bowlers[5+i%5].id)},batProfile:{powerplayBat:80,middleBat:80,finishing:80},bowlProfile:{newBall:80,middleBowl:80,death:80},context:{inningsOvers:20}};
}
const event=(atBall,action,overs)=>({atBall,action,minutes:20,...(overs===undefined?{}:{overs})});
const scenarios=[[],[event(17,'resume')],[event(7,'reduce',10)],[event(35,'reduce',12)],[event(36,'reduce',18),event(72,'reduce',15)],[event(29,'stop')],[event(60,'stop')],[event(61,'reduce',11)],[event(13,'reduce',16),event(49,'reduce',10)]];
const normalize=i=>{const {rain,...rest}=i;return {...rest,notices:rest.notices.filter(n=>!['rainDelay','rainResume'].includes(n.type))};};
let cases=0,reductions=0,earlyWins=0,stops=0,noResults=0,ignored=0,multi=0,unchanged=0;
for(let seed=1;seed<=40;seed++)for(const score of [100,180,260]){
 const first={runs:score,balls:120,wickets:6,initialLimit:120,stopped:false,reductions:[]};
 const inputs=fixture(),dry=run(engine,R,{...inputs,context:{...inputs.context,chasing:true,target:score+1}},seed,[]);
 for(const schedule of scenarios){
  const x=simulate({engine,R,provider:p,first,inputs,seed,schedule});
  assert(x.innings);const i=x.innings;cases++;
  assert.equal(i.deliveries.reduce((n,d)=>n+d.runs,0),i.total);
  assert.equal(i.deliveries.filter(d=>d.legal).length,i.balls);
  assert.equal(i.deliveries.filter(d=>d.wicket).length,i.wickets);
  assert.equal(i.card.batting.reduce((n,p)=>n+p.runs,0)+i.card.extras,i.total);
  assert.equal(i.card.bowling.reduce((n,p)=>n+p.balls,0),i.balls);
  if(!schedule.length||schedule.every(e=>e.action==='resume')){
   assert.deepEqual(normalize(i),normalize(dry.innings));assert.equal(x.rng,dry.rng);assert.equal(x.draws,dry.draws);unchanged++;
  }
  if(x.boundaries.length)assert.deepEqual(i.deliveries.slice(0,x.boundaries[0].after),dry.innings.deliveries.slice(0,x.boundaries[0].after));
  let limit=120,available=rows[120][0],count=0;
  for(const b of x.boundaries){
   if(b.action!=='reduce')continue;
   const newLimit=b.overs*6;
   available-=rows[limit-b.atBall][b.wickets]-rows[newLimit-b.atBall][b.wickets];
   assert.equal(b.target,1+Math.floor(score*available/rows[120][0]));
   limit=newLimit;count++;reductions++;
  }
  if(count>1)multi++;
  if(x.termination==='targetReachedAtReduction'){
   assert.equal(x.requiresMatchLevelCommit,true);assert.equal(x.outcome.winner,'second');assert(i.total>=x.outcome.target);assert(i.rain.stopped);earlyWins++;
  }else if(x.termination==='rainStop'){
   stops++;if(x.outcome.status==='noResult'){assert(i.balls<30);noResults++;}
   else {const unused=rows[limit-i.balls][i.wickets];assert.equal(x.outcome.target,1+Math.floor(score*(available-unused)/rows[120][0]));assert.equal(x.outcome.nrr.first.balls,i.balls);}
  }else if(schedule.length&&!x.boundaries.length)ignored++;
  assert.notEqual(x.outcome.status,'inProgress');
 }
}
assert(reductions>0&&multi>0&&stops>0&&noResults>0&&unchanged>0);
console.log(JSON.stringify({playableSha256:process.argv[3],cases,reductions,multipleReductions:multi,immediateReductionWins:earlyWins,rainStops:stops,noResults,completedBeforeRain:ignored,exactDryOrResumeReplays:unchanged,officialResourceTableIndependentlyVerified:false},null,2));

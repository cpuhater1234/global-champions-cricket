'use strict';
// Run against repository source, not a certified compiled playable.
// The standalone engine predates a later tail-end modifier in the archived
// engine; only that absent transform is skipped, explicitly and audibly.
const assert=require('node:assert/strict'),fs=require('node:fs'),vm=require('node:vm'),path=require('node:path');
const {orchestrate}=require('./rain-match-orchestration.cjs');
const {adjudicateDL}=require('./standard-dl-adjudication.cjs'),{rows}=require('./standard-dl-resource-candidate.json');
const {run}=require('./reserve-day-checkpoint.cjs');
const ctx={window:{}};vm.createContext(ctx);
const read=p=>fs.readFileSync(path.join(__dirname,p),'utf8');
let engine=read('../../v8/domain/delivery_engine.js'),skipped=[];
for(const n of ['shortened-delivery.json','rain-interruption-patches.json','rain-reduction-patches.json']){
 for(const [before,after,expected] of JSON.parse(read('../runtime/'+n))){
  const count=engine.split(before).length-1;
  if(n==='shortened-delivery.json'&&before==='wickets>=8&&over>=16?0.90:1'&&count===0){skipped.push(before);continue;}
  assert.equal(count,expected);engine=engine.split(before).join(after);
 }
}
for(const n of ['shortened-innings.js','match-outcome.js','participation.js'])vm.runInContext(read('../runtime/'+n),ctx);
vm.runInContext(engine,ctx);
const deps={engine:ctx.window.GCC8_DELIVERY,ladder:ctx.window.GCC8_MATCH_OUTCOME,participation:ctx.window.GCC8_PARTICIPATION,adjudicateDL,resourceId:'icc-standard-2013-14-candidate-v1',provider:{g50:245,lookup:(b,w)=>w===10?0:rows[b][w]}};
const R={isKeeper:p=>p.role==='WK',bowlingWorkload:p=>p.workload,bowlPhaseScore:(p,phase)=>p.bowl+({newBall:1,middle:0,death:2}[phase]||0),batPhaseScore:(p,phase)=>p.bat+({powerplay:2,middle:0,death:1}[phase]||0),battingPositionFit:()=>100,bowlingStyle:p=>p.style};
const players=offset=>Array.from({length:11},(_,i)=>({id:offset+i,name:'Player '+(offset+i),role:i===0?'WK':'OTHER',workload:i>=5?4:0,bat:90-i*2,bowl:55+i*3,keeping:i===0?88:20,style:i%2?'SPIN':'PACE',power:80}));

deps.R=R;
const home={abbr:'LAN',name:'Lancashire',ground:'Old Trafford'},away={abbr:'HEA',name:'Brisbane',ground:'Gabba'},fixture={home,away,round:1};
const A=players(1),B=players(30);
function inputs(batClub,bowlClub,order,bowlers){return {batClub,bowlClub,order,bowlers,estimate:{pp:54,mid:72,death:44,wickets:6,bowlingPlan:Array.from({length:20},(_,i)=>bowlers[5+i%5].id)},batProfile:{powerplayBat:80,middleBat:80,finishing:80},bowlProfile:{newBall:80,middleBowl:80,death:80},context:{inningsOvers:20}}}
const firstInputs=inputs(home,away,A,B),secondInputs=inputs(away,home,B,A);
const row=()=>({p:0,w:0,l:0,pts:0,runsFor:0,runsAgainst:0,ballsFor:0,ballsAgainst:0,nrr:0});
const state=()=>({table:{LAN:row(),HEA:row()},teamGames:{LAN:0,HEA:0},playerSeasonStats:{},committedFixtures:[]});
function recordStats(stats,c,bat,bowl,x){for(const p of x.namedXI){const s=stats[p.id]??={matches:0,runs:0,bowlBalls:0};s.matches++;s.runs+=bat.find(b=>b.player.id===p.id)?.runs??0;s.bowlBalls+=bowl.find(b=>b.player.id===p.id)?.balls??0;}}
function args(seed,planOverride){return {state:state(),fixture,year:2008,firstInputs,secondInputs,cricketSeed:seed,weatherRequest:{seed,year:2008,round:1,home,away,weather:{code:'COOL_DAMP'}},deps,recordStats,planOverride}}
const e=(atBall,action,overs)=>({atBall,action,minutes:30,...(overs?{overs}:{})});
const plan=(innings,events)=>({version:'gcc-midmatch-rain-v1',innings,events});
const scenarios=[plan(1,[e(24,'stop')]),plan(1,[e(60,'stop')]),plan(1,[e(24,'reduce',15)]),plan(2,[e(24,'stop')]),plan(2,[e(60,'stop')]),plan(2,[e(24,'reduce',15)]),plan(2,[e(12,'resume'),e(36,'reduce',15),e(60,'reduce',12)])];
const counts={exceptional:0,legacy:0,win:0,tie:0,noResult:0,immediate:0,automatic:0},failures=[];
for(let seed=1;seed<=40;seed++)for(const p of scenarios){
 const request=args(seed,p),before=JSON.stringify(request.state);
 try{
 const x=orchestrate(request);assert.equal(JSON.stringify(request.state),before);counts[x.mode]++;
 if(x.mode==='legacy')continue;
 const o=x.record.rainRecord.outcome;counts[o.status]++;
 if(x.record.rainRecord.finalReduction)counts.immediate++;
 assert.equal(x.patch.table.LAN.p,1);assert.equal(x.patch.table.HEA.p,1);
 assert.equal(x.patch.table.LAN.pts+x.patch.table.HEA.pts,2);
 assert.equal(Object.keys(x.patch.playerSeasonStats).length,22);
 assert.equal(x.frames.at(-1).outcome,o.status);
 assert.equal(x.patch.committedFixtures.length,1);
 const rr=x.record.rainRecord;
 for(const [i,xi] of [[rr.first,A],[rr.second,B]])if(i)assert.equal(xi.reduce((n,p)=>n+x.patch.playerSeasonStats[p.id].runs,0)+i.card.extras,i.total);
 if(o.status==='noResult')assert.equal(x.patch.table.LAN.runsFor,0);
 assert.equal(JSON.stringify(orchestrate(request)),JSON.stringify(x));
 }catch(err){failures.push({seed,plan:p,error:err.message});}
}
for(let seed=1;seed<=1500;seed++){const x=orchestrate(args(seed));if(x.mode==='exceptional')counts.automatic++;}
assert.equal(failures.length,0);
assert(counts.exceptional>0&&counts.win>0&&counts.noResult>0&&counts.automatic>0);
console.log(JSON.stringify({counts,scheduledCases:40*scenarios.length,automaticFixtures:1500,skipped,failures,compiledPlayableVerified:false}));

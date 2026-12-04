'use strict';
const {extractNativePreparation}=require('./native-innings-preparation.cjs');
const {prepare}=require('./innings-preparation.cjs');
const {run}=require('./reserve-day-checkpoint.cjs');
function verify(s){
 const eq=(a,b,label)=>{if(JSON.stringify(a)!==JSON.stringify(b))throw Error(label);};
 const window={GCC8_CLOCK:{}},execute=x=>new Function('window',x)(window);
 const m=s.players.match(/window\.GCC_PLAYERS_2008 = (\[.*\]);/);
 if(!m)throw Error('Player array missing');
 const P=JSON.parse(m[1]); // Biography-only initialization is outside this fixture.
 const extract=(a,b)=>{const i=s.delivery.indexOf(a),j=s.delivery.indexOf(b,i+1);if(i<0||j<=i)throw Error('Missing source '+a);return s.delivery.slice(i,j);};
 execute(extract('window.GCC8_PHASE_EXPOSURE=(()=>','/* Keep essential cricket jobs'));
 execute(extract('window.GCC8_PLAYER_JOBS={','window.GCC8_JOB_MODEL=(()=>'));
 execute(s.ratings);
 const R=window.GCC_RATINGS;
 const used=new Set(),pick=(role,n)=>{const p=P.filter(p=>p.role===role&&!used.has(p.id)).slice(0,n);p.forEach(p=>used.add(p.id));return p;};
 const squads=[0,1].map(()=>[...pick('WK-BAT',1),...pick('BAT',4),...pick('AR',2),...pick('BOWL',4)]);
 if(squads.some(x=>x.length!==11))throw Error('Incomplete XIs');
 const A={abbr:'LAN'},B={abbr:'HEA'},byId=id=>P.find(p=>p.id===id);
 const ground={conditions:{pace:2,spin:1,boundary:1},weather:{newBallPace:1,middleSpin:0}};
 let delivery=extract('window.GCC8_DELIVERY=(()=>',' function scorecard(')+'return {play};})();',anchors=0;
 for(const patches of s.patches)for(const [a,b,n] of patches){if(delivery.split(a).length-1!==n)throw Error('Delivery patch mismatch: '+a);delivery=delivery.split(a).join(b);anchors++;}
 for(const h of s.helpers)execute(h);execute(delivery);
 const engine=window.GCC8_DELIVERY,bind=extractNativePreparation(s.native);
 const fixtureState=seed=>({seed,userClub:A,xi:squads[0].map(p=>p.id),teams:{LAN:squads[0].map(p=>p.id),HEA:squads[1].map(p=>p.id)},cpuXIs:{HEA:squads[1].map(p=>p.id)},teamGames:{LAN:8,HEA:5}});
 const deps=state=>({state,R,window,byId,bestXI:()=>{throw Error('Uncached XI');},selectedBattingOrder:()=>squads[0],userProfileXI:()=>squads[0],WEATHER_TYPES:{SETTLED:ground.weather}});
 const context={inningsOvers:20,weather:ground.weather,captaincy:{powerplay:'attack',middle:'matchup',death:'control'}};
 const template=(native,batClub,bowlClub,context)=>({batClub,bowlClub,ground,context,order:native.matchBattingOrder(batClub),bowlers:native.clubXI(bowlClub)});
 const cricket=i=>Object.fromEntries(Object.entries(i).filter(([k])=>k!=='rain'));

 const {orchestrate}=require('./rain-match-orchestration.cjs');
 const {adjudicateDL}=require('./standard-dl-adjudication.cjs');
 const {rows}=require('./standard-dl-resource-candidate.json');
 const {createChaseAdapter}=require('./standard-dl-chase.cjs');
 const {validNativeRainResult}=require('./native-rain-save-bridge.cjs');
 Object.assign(A,{name:'Lancashire',ground:'Old Trafford'});Object.assign(B,{name:'Brisbane',ground:'Gabba'});
 const fixture={home:A,away:B,round:1},year=2008;
 const provider={g50:245,lookup:(b,w)=>w===10?0:rows[b][w]};
 const engineDeps={engine,R,ladder:window.GCC8_MATCH_OUTCOME,participation:window.GCC8_PARTICIPATION,adjudicateDL,provider,resourceId:'icc-standard-2013-14-candidate-v1'};
 const slice=(a,b)=>{const i=s.native.indexOf(a),j=s.native.indexOf(b,i+1);if(i<0||j<=i)throw Error('Missing stats source');return s.native.slice(i,j);};
 let statsSource=slice('function emptyPlayerStat()','function matchBattingOrder(')+slice('function recordMatchStats(','function playerImpact(');
 const replace=(x,a,b)=>{if(x.split(a).length!==2)throw Error('Stats anchor changed');return x.replace(a,b);};
 statsSource=replace(statsSource,'function recordMatchStats(club, battingRows, bowlingRows) {','function recordMatchStats(club, battingRows, bowlingRows, participation=null) {\n    const participants=participation===null?clubXI(club):window.GCC8_PARTICIPATION.participants(participation,battingRows,bowlingRows);');
 statsSource=replace(statsSource,'clubXI(club).forEach(p => {','participants.forEach(p => {');
 const recorder=new Function('state','window','club','bat','bowl','context',statsSource+'\nrecordMatchStats(club,bat,bowl,context);');
 const recordStats=(stats,c,bat,bowl,x)=>recorder({playerSeasonStats:stats},window,c,bat,bowl,x);
 const row=()=>({p:0,w:0,l:0,pts:0,runsFor:0,runsAgainst:0,ballsFor:0,ballsAgainst:0,nrr:0});
 const counts={scripted:0,automatic:0,exceptional:0,legacy:0,win:0,tie:0,noResult:0,immediate:0,automaticExceptional:0,preparationCalls:0,draws:0,rollback:0},failures=[];
 const check=(ok,msg)=>{if(!ok)throw Error(msg);};
 const e=(atBall,action,overs)=>({atBall,action,minutes:30,...(overs?{overs}:{})}),plan=(innings,events)=>({version:'gcc-midmatch-rain-v1',innings,events});
 const scenarios=[plan(1,[e(24,'stop')]),plan(1,[e(60,'stop')]),plan(1,[e(24,'reduce',15)]),plan(2,[e(24,'stop')]),plan(2,[e(60,'stop')]),plan(2,[e(24,'reduce',15)]),plan(2,[e(12,'resume'),e(36,'reduce',15),e(60,'reduce',12)])];
 function request(seed,p,reverse){
  const state={...fixtureState(seed),table:{LAN:row(),HEA:row()},teamGames:{LAN:0,HEA:0},playerSeasonStats:{},committedFixtures:[]};
  const native=bind(deps(state)),[a,b]=reverse?[B,A]:[A,B],calls=[];
  const prepareInnings=x=>{calls.push({n:x.inningsNumber,context:JSON.parse(JSON.stringify(x.inputs.context)),first:x.first});return native.prepareInnings(x);};
  const req={state,fixture,year,firstInputs:template(native,a,b,context),secondInputs:template(native,b,a,context),cricketSeed:seed,weatherRequest:{seed,year,round:1,home:A,away:B,weather:{code:'COOL_DAMP'}},deps:engineDeps,recordStats,planOverride:p,prepareInnings};
  return {req,calls};
 }
 function exercise(seed,p,reverse,automatic){
  const {req,calls}=request(seed,p,reverse),before=JSON.stringify(req.state),inputs=JSON.stringify([req.firstInputs,req.secondInputs]);
  const x=orchestrate(req);
  eq(JSON.stringify(req.state),before,'Career state/RNG mutated');eq(JSON.stringify([req.firstInputs,req.secondInputs]),inputs,'Template mutated');
  check(calls.length<=2&&calls.every((c,i)=>c.n===i+1),'Preparation replayed or out of sequence');
  if(automatic)counts.automatic++;else counts.scripted++;
  counts[x.mode]++;counts.preparationCalls+=calls.length;
  if(x.mode==='legacy'){check(!x.requiresCareerCommit&&!Object.hasOwn(x,'finalRng'),'Fallback exposed staged RNG');return;}
  if(automatic)counts.automaticExceptional++;
  const rr=x.record.rainRecord,o=rr.outcome;
  counts[o.status]++;if(rr.finalReduction)counts.immediate++;
  eq(calls.length,rr.second?2:1,'Preparation count differs from played innings');
  if(rr.second){
   const adapter=createChaseAdapter(run,adjudicateDL),first=adapter.record(rr.first,120);
   const initialLimit=(rr.first.allocatedOvers??20)*6;
   const initial=adjudicateDL(provider,{first,second:{runs:0,balls:0,wickets:0,initialLimit,stopped:false,reductions:[]}});
   eq(calls[1].context.target,initial.target,'Chase estimator used incorrect target');
   eq(calls[1].context.inningsOvers,initialLimit/6,'Chase estimator used incorrect allocation');
   eq(calls[1].first.runs,rr.first.total,'Chase estimator used incorrect first score');
  }
  let cursor=seed;for(let i=0;i<x.draws;i++)cursor=(Math.imul(cursor,1664525)+1013904223)>>>0;
  eq(cursor,x.finalRng,'RNG draw count mismatch');counts.draws+=x.draws;
  check(x.patch.table.LAN.p===1&&x.patch.table.HEA.p===1&&x.patch.table.LAN.pts+x.patch.table.HEA.pts===2,'Ladder mismatch');
  check(Object.keys(x.patch.playerSeasonStats).length===22&&Object.values(x.patch.playerSeasonStats).every(s=>s.matches===1),'Participation mismatch');
  const ids=new Set(squads.flat().map(p=>p.id));
  check(validNativeRainResult(x.record,fixture,year,ids,engineDeps),'Native save record invalid');
  eq(x.frames.at(-1).outcome,o.status,'Broadcast mismatch');
  for(const innings of [rr.first,rr.second])if(innings){
   eq(innings.card.batting.reduce((n,b)=>n+x.patch.playerSeasonStats[b.player.id].runs,0)+innings.card.extras,innings.total,'Player runs mismatch');
   for(const b of innings.card.batting){const st=x.patch.playerSeasonStats[b.player.id];eq(st.runs,b.runs,'Batter runs mismatch');eq(st.innings,b.dnb?0:1,'Batter innings mismatch');}
   for(const b of innings.card.bowling){const st=x.patch.playerSeasonStats[b.player.id];eq(st.bowlBalls,b.balls,'Bowling balls mismatch');eq(st.wickets,b.wickets,'Bowling wickets mismatch');}
  }
  if(o.status==='noResult')eq(x.patch.table.LAN.runsFor,0,'No-result NRR pollution');
  const again=request(seed,p,reverse);eq(orchestrate(again.req),x,'Non-deterministic replay');
  if(!automatic){
   const bad=request(seed,p,reverse);const snapshot=JSON.stringify(bad.req.state);
   bad.req.recordStats=()=>{throw Error('Injected recording failure');};
   let caught=false;try{orchestrate(bad.req);}catch(err){caught=err.message==='Injected recording failure';}
   check(caught,'Injected failure did not propagate');eq(JSON.stringify(bad.req.state),snapshot,'Failed transaction mutated career');counts.rollback++;
  }
 }
 for(let seed=1;seed<=40;seed++)for(const p of scenarios){try{exercise(seed,p,seed%2===0,false);}catch(err){failures.push({seed,p,error:err.message});}}
 for(let seed=1;seed<=1500;seed++){try{exercise(seed,undefined,seed%2===0,true);}catch(err){failures.push({seed,automatic:true,error:err.message});}}
 return {counts,anchors,failures:failures.slice(0,12),failureCount:failures.length,actualRatings:true,actualPlayerData:true,nativeStats:true,compiledPlayable:false};
}
module.exports={verify};
if(require.main===module){
 const fs=require('node:fs'),path=require('node:path'),{execFileSync}=require('node:child_process');
 const archive=path.join(__dirname,'../GCC_v117_Draft_Visual_Refinement_Source.zip');
 const archived=n=>execFileSync('python3',['-c','import sys,zipfile; z=zipfile.ZipFile(sys.argv[1]); sys.stdout.buffer.write(z.read("GCC_v117_Draft_Visual_Refinement_Source/v117-source/"+sys.argv[2]))',archive,n],{maxBuffer:8*1024*1024}).toString('utf8');
 const runtime=n=>fs.readFileSync(path.join(__dirname,'../runtime',n),'utf8');
 const report=verify({native:archived('047-cricket-engine.js'),delivery:archived('033-compression-and-player-data.js'),ratings:archived('041-model-specification.js'),players:archived('037-player-database-2008.js'),patches:['shortened-delivery.json','rain-interruption-patches.json','rain-reduction-patches.json'].map(n=>JSON.parse(runtime(n))),helpers:['shortened-innings.js','match-outcome.js','participation.js'].map(runtime)}); console.log(JSON.stringify(report)); if(report.failureCount)process.exitCode=1;
}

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


 Object.assign(A,{name:'Lancashire',ground:'Old Trafford'});Object.assign(B,{name:'Brisbane',ground:'Gabba'});
 const fixture={home:A,away:B,round:1},weather={...ground.weather,code:'COOL_DAMP'};
 const row=()=>({p:0,w:0,l:0,pts:0,runsFor:0,runsAgainst:0,ballsFor:0,ballsAgainst:0,nrr:0});
 const factories={};for(const [name,source] of Object.entries(s.modules))if(name.endsWith('.cjs'))factories['./'+name]=new Function('module','exports','require',source);
 const rows=JSON.parse(s.modules['standard-dl-resource-candidate.json']).rows;
 new Function('window','factories','rows','resolvedNative','archivedNative',s.runtime)(window,factories,rows,s.resolvedNative??s.native,s.native);
 const api=window.GCC8_RAIN_SHADOW;

 let cases=0,excluded=0,committed=0,legacy=0,blocked=0,points=0;
 const copy=x=>JSON.parse(JSON.stringify(x));
 const ok=(v,m)=>{if(!v)throw Error(m)};
 for(let seed=1;seed<=1500;seed++){
  for(const p of squads.flat())p.form=(p.id%7)-3;
  const state={...fixtureState(seed),pool:squads.flat(),userClub:A,cpuXIs:{LAN:squads[0].map(p=>p.id),HEA:squads[1].map(p=>p.id)},year:2008,round:0,weatherSeed:seed,table:{LAN:row(),HEA:row()},teamGames:{LAN:0,HEA:0},playerSeasonStats:{},fullSchedule:[[fixture]],results:[]};
  const d=deps(state),buildHook=new Function('window','state','R','byId','bestXI','userProfileXI','selectedBattingOrder','WEATHER_TYPES','effectiveMatchGround','normalizeCaptaincyPlan',s.hook+'\nreturn probeMidMatchRain;');
  const probe=buildHook(window,state,R,byId,d.bestXI,d.userProfileXI,d.selectedBattingOrder,d.WEATHER_TYPES,()=>({...ground,weather}),()=>context.captaincy);
  const before=JSON.stringify({state,players:P}),skip=seed%5===0;
  window.GCC8_LIVE_RAIN={allocationFor:()=>skip?15:20,plan:()=>null};
  const r=probe(fixture,context.captaincy,{winner:'LAN',decision:'bat'},'user');
  if(!r){
   eq(JSON.stringify({state,players:P}),before,'Legacy/skip mutated career');
   if(skip)excluded++;else legacy++;
  }else{
   ok(!skip,'Pre-shortened user fixture committed');
   ok(r.kind==='rainMatchV1','Unexpected user result');
   eq(state.round,0,'Fixture advanced round');eq(state.results,[],'Fixture committed result prematurely');
   eq(state.table.LAN.p,1,'Home played');eq(state.table.HEA.p,1,'Away played');eq(state.teamGames,{LAN:1,HEA:1},'Team games');
   eq(state.table.LAN.pts+state.table.HEA.pts,2,'Points conservation');
   ok(window.GCC8_MATCH_OUTCOME.validLadderRow(state.table.LAN)&&window.GCC8_MATCH_OUTCOME.validLadderRow(state.table.HEA),'Invalid ladder');
   eq(Object.keys(state.playerSeasonStats).length,22,'Player participation');
   ok(Object.values(state.playerSeasonStats).every(p=>p.matches===1),'Player appearances');
   const post=JSON.stringify({state,players:P});let rejected=false;try{probe(fixture,context.captaincy,{winner:'LAN',decision:'bat'},'user')}catch(e){rejected=e.message.includes('already played');}
   ok(rejected,'Duplicate user commit accepted');eq(JSON.stringify({state,players:P}),post,'Duplicate attempt mutated state');
   state.results.push(r);state.round=1;
   const view=api.committedView(r,state,R);
   ok(view.frames.length>0&&view.frames.at(-1).outcome===r.status,'Terminal playback result differs');
   ok(window.GCC8_NATIVE_RAIN.validCurrentRainResult(r,state,new Set(state.pool.map(p=>p.id))),'Committed save invalid');
   const cursor={presentationVersion:4,preMatch:false,count:view.frames.length-1,returnView:'result',running:false,year:state.year,speedIndex:1,reference:{type:'regular',round:1}};
   ok(window.GCC8_NATIVE_RAIN.validRainPlayback(cursor,state,new Set(state.pool.map(p=>p.id))),'Committed cursor invalid');
   committed++;points+=2;
  }
  // The pilot API itself must refuse a user fixture, independently of the build guard.
  if(seed<=10){
   const own={...state,userClub:{abbr:'OTHER'}};
   let rejected=false;try{api.playUser({state:own,fixture},byId)}catch(e){rejected=e.message.includes('requires user fixture');}
   ok(rejected,'CPU fixture accepted');blocked++;
  }
  cases++;
 }
 const diagnostics=api.diagnostics();
 eq(diagnostics.userCommitted,committed,'User diagnostic count');ok(committed>0,'No committed matches');
 return {cases,excluded,committed,legacy,blocked,points,duplicatesRejected:committed,diagnostics,anchors,compiledPlayable:false};
}
module.exports={verify};
if(require.main===module){
 const fs=require('node:fs'),path=require('node:path'),{execFileSync}=require('node:child_process');
 const archive=path.join(__dirname,'../GCC_v117_Draft_Visual_Refinement_Source.zip');
 const archived=n=>execFileSync('python3',['-c','import sys,zipfile; z=zipfile.ZipFile(sys.argv[1]); sys.stdout.buffer.write(z.read("GCC_v117_Draft_Visual_Refinement_Source/v117-source/"+sys.argv[2]))',archive,n],{maxBuffer:8*1024*1024}).toString('utf8');
 const runtime=n=>fs.readFileSync(path.join(__dirname,'../runtime',n),'utf8');
 const names=['reserve-day-checkpoint.cjs','innings-preparation.cjs','standard-dl-adjudication.cjs','standard-dl-chase.cjs','rain-match-transaction.cjs','rain-save-record.cjs','native-rain-save-bridge.cjs','rain-presentation.cjs','rain-broadcast.cjs','midmatch-weather.cjs','rain-match-orchestration.cjs','native-innings-preparation.cjs','native-rain-form.cjs','league-rain-career.cjs','standard-dl-resource-candidate.json'];
 const modules=Object.fromEntries(names.map(n=>[n,fs.readFileSync(path.join(__dirname,n),'utf8')]));
 console.log(JSON.stringify(verify({native:archived('047-cricket-engine.js'),delivery:archived('033-compression-and-player-data.js'),ratings:archived('041-model-specification.js'),players:archived('037-player-database-2008.js'),patches:['shortened-delivery.json','rain-interruption-patches.json','rain-reduction-patches.json'].map(n=>JSON.parse(runtime(n))),helpers:['shortened-innings.js','match-outcome.js','participation.js'].map(runtime),modules,runtime:runtime('rain-shadow.js'),hook:runtime('rain-shadow-hook.js')})));
}

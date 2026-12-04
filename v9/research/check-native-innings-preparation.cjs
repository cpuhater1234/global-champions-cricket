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
 let matches=0,innings=0,revised=0,draws=0;
 for(const seed of [0,1,2,3,17,42,99,256,65535,123456789,2147483648,4294967295])for(const reverse of [false,true]){
  const state=fixtureState(seed),baseline=bind(deps(state)),stagedState=fixtureState(seed),native=bind(deps(stagedState));
  const [a,b]=reverse?[B,A]:[A,B],first=baseline.innings(a,b,ground,context),firstSeed=state.seed;
  const p1=prepare({inputs:template(native,a,b,context),seed,inningsNumber:1,prepareInnings:native.prepareInnings});
  const i1=run(engine,R,p1.inputs,p1.seed,[]);
  eq(cricket(i1.innings),cricket(first),'First innings mismatch '+seed);eq(i1.rng,firstSeed,'First RNG mismatch '+seed);
  const chase={...context,chasing:true,target:first.total+1},second=baseline.innings(b,a,ground,chase);
  const p2=prepare({inputs:template(native,b,a,chase),seed:i1.rng,inningsNumber:2,first:{runs:i1.innings.total},prepareInnings:native.prepareInnings});
  const i2=run(engine,R,p2.inputs,p2.seed,[]);
  eq(cricket(i2.innings),cricket(second),'Chase mismatch '+seed);eq(i2.rng,state.seed,'Final RNG mismatch '+seed);eq(stagedState.seed,seed,'Career RNG leaked');
  const altered={...chase,inningsOvers:15,target:Math.max(1,chase.target-30)};
  state.seed=i1.rng;const expected=baseline.innings(b,a,ground,altered),expectedSeed=state.seed;
  const p3=prepare({inputs:template(native,b,a,altered),seed:i1.rng,inningsNumber:2,first:{runs:i1.innings.total},prepareInnings:native.prepareInnings});
  const i3=run(engine,R,p3.inputs,p3.seed,[]);
  eq(cricket(i3.innings),cricket(expected),'Revised chase mismatch '+seed);eq(i3.rng,expectedSeed,'Revised RNG mismatch '+seed);eq(stagedState.seed,seed,'Revised career RNG leaked');
  matches++;innings+=2;revised++;draws+=p1.draws+p2.draws+p3.draws;
 }
 return {matches,innings,revised,preparationDraws:draws,anchors,actualRatings:true,actualPlayerData:true,compiledPlayable:false};
}
module.exports={verify};
if(require.main===module){
 const fs=require('node:fs'),path=require('node:path'),{execFileSync}=require('node:child_process');
 const archive=path.join(__dirname,'../GCC_v117_Draft_Visual_Refinement_Source.zip');
 const archived=n=>execFileSync('python3',['-c','import sys,zipfile; z=zipfile.ZipFile(sys.argv[1]); sys.stdout.buffer.write(z.read("GCC_v117_Draft_Visual_Refinement_Source/v117-source/"+sys.argv[2]))',archive,n],{maxBuffer:8*1024*1024}).toString('utf8');
 const runtime=n=>fs.readFileSync(path.join(__dirname,'../runtime',n),'utf8');
 console.log(JSON.stringify(verify({native:archived('047-cricket-engine.js'),delivery:archived('033-compression-and-player-data.js'),ratings:archived('041-model-specification.js'),players:archived('037-player-database-2008.js'),patches:['shortened-delivery.json','rain-interruption-patches.json','rain-reduction-patches.json'].map(n=>JSON.parse(runtime(n))),helpers:['shortened-innings.js','match-outcome.js','participation.js'].map(runtime)})));
}

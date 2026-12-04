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

 const bridge=require('./native-rain-save-bridge.cjs');
 const copy=x=>JSON.parse(JSON.stringify(x)),ok=(v,m)=>{if(!v)throw Error(m)};
 const clubs=[A,B,...['SIX','YOR','THU','DER','NOT','WAR'].map(abbr=>({abbr,name:abbr,ground:abbr+' ground'}))],codes=clubs.map(c=>c.abbr),ids=new Set(squads.flat().map(p=>p.id));
 const fullSchedule=Array.from({length:14},(_,i)=>Array.from({length:4},(_,j)=>({home:clubs[j*2],away:clubs[j*2+1],round:i+1})));
 const codecStart=s.delivery.indexOf('window.GCC8_SAVE_CODEC=(()=>'),codecEnd=s.delivery.indexOf('window.GCC8_IDENTITIES=',codecStart);
 new Function('window',s.delivery.slice(0,codecEnd))(window);
 const codec=window.GCC8_SAVE_CODEC;
 const start=s.dynasty.indexOf('function validSave(save){'),end=s.dynasty.indexOf('  function migrateLoadedSave',start);
 let source=s.dynasty.slice(start,end);
 const patch=(a,b)=>{ok(source.split(a).length===2,'Validator anchor changed');source=source.replace(a,b);};
 patch(' if(!Array.isArray(s.results)||s.results.some(r=>!match(r)||!club(r.winner)'," const validSavedWashout=r=>false;\n if(!Array.isArray(s.results)||s.results.some(r=>r?.status==='noResult'\n  ? !validSavedWashout(r)\n  : !match(r)||!club(r.winner)");
 const finals=' if(s.finals&&[...(s.finals.semis||[]),s.finals.gf]';
 patch(finals," const washouts=s.results.filter(r=>r.status==='noResult');\n if(!unique(washouts.map(r=>r.round))||washouts.some(r=>s.results.some(other=>other!==r&&other.round===r.round)))return false;\n if(washouts.length!==(s.table[s.userClub?.abbr]?.nr??0))return false;\n"+finals);
 const li=source.indexOf(' if(s.fullSchedule.length&&clubs.some(c=>{const t=s.table[c];'),le=source.indexOf('\n',li);
 source=source.slice(0,li)+" if(s.fullSchedule.length&&clubs.some(c=>!window.GCC8_MATCH_OUTCOME.validLadderRow(s.table[c])))return false;"+source.slice(le);
 patch('  if(d.developmentByYear!=null)',"  for(const h of d.history){if(!record(h))return false;}\n  if(d.developmentByYear!=null)");
 source=bridge.patchRainPlaybackValidator(bridge.patchRainArchiveValidator(bridge.patchNativeValidator(source)));
 window.GCC8_NATIVE_RAIN={isRain:bridge.isRain,validCurrentRainResult:(r,s,ids)=>bridge.validCurrentRainResult(r,s,ids,engineDeps),validRainArchive:(h,clubs,ids)=>bridge.validRainArchive(h,clubs,ids,engineDeps),validRainPlayback:(m,s,ids)=>bridge.validRainPlayback(m,s,ids,engineDeps)};
 const valid=new Function('window','END_YEAR',source+'\nreturn validSave;')(window,2026);
 let cases=0,packed=0,rejections=0,archiveReads=0,bytes=0,playbackReads=0,invalidPlayback=0;
 const {rainFrames}=require('./rain-broadcast.cjs');
 for(let seed=1;seed<=30;seed++){
  const state={...fixtureState(seed),year,round:0,pool:squads.flat(),league:clubs,teams:Object.fromEntries(clubs.map(c=>[c.abbr,c===A?squads[0].map(p=>p.id):c===B?squads[1].map(p=>p.id):[]])),battingOrder:squads[0].map(p=>p.id),table:Object.fromEntries(clubs.map(c=>[c.abbr,row()])),teamGames:Object.fromEntries(clubs.map(c=>[c.abbr,0])),playerSeasonStats:{},committedFixtures:[],fullSchedule,results:[]};
  const native=bind(deps(state)),plan={version:'gcc-midmatch-rain-v1',innings:seed%2?1:2,events:[{atBall:24,minutes:90,action:seed%3?'stop':'reduce',...(seed%3?{}:{overs:15})}]};
  const x=orchestrate({state,fixture,year,firstInputs:template(native,A,B,context),secondInputs:template(native,B,A,context),cricketSeed:seed,weatherRequest:{seed,year,round:1,home:A,away:B,weather:{code:'COOL_DAMP'}},deps:engineDeps,recordStats,planOverride:plan,prepareInnings:native.prepareInnings});
  if(x.mode!=='exceptional')continue;
  Object.assign(state,x.patch,{round:1,results:[{...x.record,toss:{winner:A.abbr,decision:'bat'},ladderBefore:1,ladderAfter:2}]});
  const user=state.table.LAN,h={year,played:1,wins:user.w,losses:user.l,ties:user.t??0,noResults:user.nr??0};
  h.rainArchive=bridge.archiveRainResults(state,engineDeps);
  state.dynasty={history:[h],transactions:[],manager:{},injuries:{},replacementFor:{},replacementOf:{}};
  const save={version:1,state};
  ok(valid(save),'Native validator rejected actual rain save');
  const raw=codec.stringify(save),decoded=codec.parse(raw);bytes+=raw.length;
  eq(decoded,save,'Codec roundtrip');ok(valid(decoded),'Decoded save rejected');
  const outer=JSON.parse(raw);if(outer.state.results?.gccPacked===1)packed++;
  const historical=bridge.readArchivedRainResult(decoded.state.dynasty.history,year,1,codes,ids,engineDeps);
  ok(historical?.hasScorebook,'Historical scorebook missing');archiveReads++;
  const bad=mutate=>{const z=copy(decoded);mutate(z.state);ok(!valid(z),'Tampered save accepted');rejections++;};
  bad(s=>s.results[0].rainRecord.resourceId='wrong');
  bad(s=>s.dynasty.history[0].rainArchive.records[0].rainRecord.resourceId='wrong');
  bad(s=>s.dynasty.history[0].rainArchive.records.push(copy(s.dynasty.history[0].rainArchive.records[0])));
  bad(s=>s.dynasty.history[0].rainArchive.records[0].rainRecord.year=2009);
  bad(s=>s.dynasty.history[0].rainArchive.club='SIX');
  bad(s=>s.dynasty.history[0].rainArchive.records[0].round=2);
  if(outer.state.results?.gccPacked===1){outer.state.results.checksum='bad';let caught=false;try{codec.parse(JSON.stringify(outer));}catch{caught=true;}ok(caught,'Corrupt compressed result accepted');rejections++;}
  const legacy=copy(decoded);delete legacy.state.dynasty.history[0].rainArchive;ok(valid(legacy),'Legacy archive rejected');
  const frames=rainFrames(state.results[0],fixture,year,ids,engineDeps);
  const cursors=[...new Set([0,frames.length-1,...frames.flatMap((f,i)=>f.kind.startsWith('rain')?[i]:[])])];
  for(const count of cursors){
   const cursor={presentationVersion:4,count,preMatch:false,returnView:'result',running:count%2===0,speedIndex:count%3,year,reference:{type:'regular',round:1}};
   const z=copy(decoded);z.state.dynasty.v8Match=cursor;
   const restored=codec.parse(codec.stringify(z));
   ok(valid(restored),'Valid rain playback rejected');eq(restored.state.dynasty.v8Match,cursor,'Playback cursor roundtrip');playbackReads++;
   for(const change of [{count:-1},{count:frames.length},{count:1.5},{year:year+1},{reference:{type:'regular',round:2}},{reference:{type:'final',round:1}},{speedIndex:3},{running:'true'},{preMatch:true},{returnView:'matchReveal'},{extra:true}]){
    const bad=copy(restored);Object.assign(bad.state.dynasty.v8Match,change);ok(!valid(bad),'Invalid rain cursor accepted: '+JSON.stringify(change));invalidPlayback++;
   }
  }
  cases++;
 }
 return {cases,packed,archiveReads,rejections,bytes,playbackReads,invalidPlayback,anchors,nativeCodec:true,nativeValidatorExtracted:true,compiledPlayable:false};
}
module.exports={verify};
if(require.main===module){
 const fs=require('node:fs'),path=require('node:path'),{execFileSync}=require('node:child_process');
 const archive=path.join(__dirname,'../GCC_v117_Draft_Visual_Refinement_Source.zip');
 const archived=n=>execFileSync('python3',['-c','import sys,zipfile; z=zipfile.ZipFile(sys.argv[1]); sys.stdout.buffer.write(z.read("GCC_v117_Draft_Visual_Refinement_Source/v117-source/"+sys.argv[2]))',archive,n],{maxBuffer:8*1024*1024}).toString('utf8');
 const runtime=n=>fs.readFileSync(path.join(__dirname,'../runtime',n),'utf8');
 const report=verify({native:archived('047-cricket-engine.js'),dynasty:archived('049-dynasty-engine.js'),delivery:archived('033-compression-and-player-data.js'),ratings:archived('041-model-specification.js'),players:archived('037-player-database-2008.js'),patches:['shortened-delivery.json','rain-interruption-patches.json','rain-reduction-patches.json'].map(n=>JSON.parse(runtime(n))),helpers:['shortened-innings.js','match-outcome.js','participation.js'].map(runtime)}); console.log(JSON.stringify(report)); 
}

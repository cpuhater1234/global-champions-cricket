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
 const squads=[0,1,2,3].map(()=>[...pick('WK-BAT',1),...pick('BAT',4),...pick('AR',2),...pick('BOWL',4)]);
 if(squads.some(x=>x.length!==11))throw Error('Incomplete XIs');
 const A={abbr:'LAN'},B={abbr:'HEA'},C={abbr:'SIX',name:'Sydney Sixers',ground:'SCG'},D={abbr:'YOR',name:'Yorkshire',ground:'Headingley'},clubs=[A,B,C,D],byId=id=>P.find(p=>p.id===id);
 const ground={conditions:{pace:2,spin:1,boundary:1},weather:{newBallPace:1,middleSpin:0}};
 let delivery=extract('window.GCC8_DELIVERY=(()=>',' function scorecard(')+'return {play};})();',anchors=0;
 for(const patches of s.patches)for(const [a,b,n] of patches){if(delivery.split(a).length-1!==n)throw Error('Delivery patch mismatch: '+a);delivery=delivery.split(a).join(b);anchors++;}
 for(const h of s.helpers)execute(h);execute(delivery);
 const engine=window.GCC8_DELIVERY,bind=extractNativePreparation(s.native);
 const roster=Object.fromEntries(clubs.map((c,i)=>[c.abbr,squads[i].map(p=>p.id)]));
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

 const {stageLeagueFixture,commitLeagueFixture}=require('./league-rain-career.cjs');
 const {createFormStager,extractNativeForm}=require('./native-rain-form.cjs');
 const nativeForm=extractNativeForm(s.native);
 const {planMidMatch}=require('./midmatch-weather.cjs');
 const copy=x=>JSON.parse(JSON.stringify(x));
 const ok=(v,m)=>{if(!v)throw Error(m);};
 const schedule=Array.from({length:14},(_,i)=>{
  const pairs=[[[A,B],[C,D]],[[A,C],[B,D]],[[A,D],[B,C]]][i%3];
  return pairs.map(([home,away])=>({home:i%2?away:home,away:i%2?home:away,round:i+1}));
 });
 const roundSource=slice('  function playNextRound(fromAuto','  function simulateSeason()').replace('simulateMatch(fx.home, fx.away, fx.round, captaincy, tossPlan)','playLeagueFixture(fx, captaincy, tossPlan)').replace('simulateMatch(f.home, f.away, f.round)','playLeagueFixture(f)');
 const plan=(innings,action)=>({version:'gcc-midmatch-rain-v1',innings,events:[{atBall:24,minutes:30,action,...(action==='reduce'?{overs:15}:{})}]});
 const counts={seasons:0,rounds:0,fixtures:0,exceptional:0,userExceptional:0,cpuExceptional:0,legacy:0,preTossWashout:0,win:0,tie:0,noResult:0,savedUserResults:0,invalidMetadataRejected:0,duplicateRejected:0};
 for(const seed of [1,42,65535,4294967295]){
  for(const p of squads.flat())p.form=0;
  const state={seed,year:2008,round:0,userClub:A,xi:roster.LAN,teams:roster,cpuXIs:{HEA:roster.HEA,SIX:roster.SIX,YOR:roster.YOR},teamGames:Object.fromEntries(clubs.map(c=>[c.abbr,0])),table:Object.fromEntries(clubs.map(c=>[c.abbr,row()])),playerSeasonStats:{},fullSchedule:schedule,results:[],seasonRunning:false,weatherSeed:seed};
  const native=bind(deps(state)),stageForm=createFormStager(s.native,{state,clubXI:native.clubXI});
  const ids=new Set(squads.flat().map(p=>p.id));
  const standings=()=>clubs.map(club=>({club,...state.table[club.abbr]})).sort((a,b)=>b.pts-a.pts||b.nrr-a.nrr);
  function playLeagueFixture(f,captaincy=null,tossPlan=null){
   const isUser=[f.home.abbr,f.away.abbr].includes('LAN'),weatherRequest={seed:state.weatherSeed,year:state.year,round:f.round,home:f.home,away:f.away,weather:{code:'COOL_DAMP'}};
   const kind=(f.round+(isUser?0:2))%5;
   // Policy-controlled fixture mix. Existing pre-toss path is represented by
   // its outcome update; unchanged legacy caller is represented by native
   // innings, native stats/form and normal competition accounting.
   if(kind===0&&!tossPlan){engineDeps.ladder.update(state.table,state.teamGames,f.home.abbr,f.away.abbr,{status:'noResult',winner:null,nrr:null});counts.preTossWashout++;counts.fixtures++;return {home:f.home,away:f.away,round:f.round,status:'noResult',winner:null};}
   const before=JSON.stringify(state),forms=JSON.stringify(squads.flat().map(p=>p.form));
   const req={state,fixture:f,weatherRequest,tossPlan,makeInputs:(a,b)=>template(native,a,b,{...context,captaincy:captaincy??context.captaincy}),prepareInnings:native.prepareInnings,deps:engineDeps,recordStats,stageForm,planOverride:kind===1?null:kind===2?plan(1,'stop'):kind===3?plan(1,'reduce'):plan(2,'reduce')};
   const x=stageLeagueFixture(req);
   eq(JSON.stringify(state),before,'Career mutated while staging');eq(JSON.stringify(squads.flat().map(p=>p.form)),forms,'Forms mutated while staging');
   counts.fixtures++;
   if(x.mode==='exceptional'){
    const r=commitLeagueFixture(state,x,byId);
    ok(validNativeRainResult(r,f,year,ids,engineDeps),'Committed rain invalid');
    counts.exceptional++;counts[isUser?'userExceptional':'cpuExceptional']++;counts[r.status]++;
    let rejected=false;try{stageLeagueFixture(req)}catch(e){rejected=e.message.includes('already played');}ok(rejected,'Duplicate accepted');counts.duplicateRejected++;
    return r;
   }
   counts.legacy++;
   const draw=(Math.imul(state.seed,1664525)+1013904223)>>>0;
   let a,b;
   if(tossPlan){const winner=tossPlan.winner===f.home.abbr?f.home:f.away,other=winner===f.home?f.away:f.home;a=tossPlan.decision==='bat'?winner:other;}
   else{state.seed=draw;a=draw/4294967296<.5?f.away:f.home;}
   b=a===f.home?f.away:f.home;
   const first=native.innings(a,b,ground,context),second=native.innings(b,a,ground,{...context,chasing:true,target:first.total+1});
   const winner=second.total>first.total?b:a; // Surrogate legacy tie policy, not finals/Super Over certification.
   const nrr=(i)=>({runs:i.total,balls:i.wickets===10?120:i.balls});
   engineDeps.ladder.update(state.table,state.teamGames,f.home.abbr,f.away.abbr,{status:'win',winner:winner.abbr,nrr:{[a.abbr]:nrr(first),[b.abbr]:nrr(second)}});
   recordStats(state.playerSeasonStats,a,first.card.batting,second.card.bowling,{tossMade:true,namedXI:native.clubXI(a)});
   recordStats(state.playerSeasonStats,b,second.card.batting,first.card.bowling,{tossMade:true,namedXI:native.clubXI(b)});
   nativeForm(state,native.clubXI)(f.home,f.away,{innings:[first.card,second.card]});
   return {home:f.home,away:f.away,winner,status:'win',round:f.round};
  }
  let renders=0,finished=0;
  const runner=new Function('state','standings','playLeagueFixture','renderSeason','renderMatchStory','updateSeasonTicker','finishRegularSeason','scheduleSeasonTick','toast',roundSource+'\nreturn playNextRound;')(state,standings,playLeagueFixture,()=>{renders++;},()=>{},()=>{},()=>{finished++;},()=>{},m=>{throw Error(m)});
  for(let round=1;round<=14;round++){
   const f=schedule[round-1][0];
   runner(false,false,context.captaincy,round%3===0?{winner:f.home.abbr,decision:'bat'}:null);
   eq(state.round,round,'Round progression');eq(state.results.length,round,'User result count');
   ok(clubs.every(c=>state.table[c.abbr].p===round&&state.teamGames[c.abbr]===round&&engineDeps.ladder.validLadderRow(state.table[c.abbr])),'Round table invariant');
   eq(clubs.reduce((n,c)=>n+state.table[c.abbr].pts,0),round*4,'Points conservation');
   const r=state.results.at(-1);
   if(r.kind==='rainMatchV1'){
    ok(validNativeRainResult(r,f,year,ids,engineDeps),'Round metadata invalid');
    ok(validNativeRainResult(copy(r),f,year,ids,engineDeps),'Serialized user result invalid');
    const bad=copy(r);bad.ladderAfter=9;ok(!validNativeRainResult(bad,f,year,ids,engineDeps),'Invalid rank accepted');bad.ladderAfter=r.ladderAfter;bad.toss.decision=bad.toss.decision==='bat'?'bowl':'bat';ok(!validNativeRainResult(bad,f,year,ids,engineDeps),'Invalid toss accepted');
    counts.invalidMetadataRejected+=2;counts.savedUserResults++;
   }
   counts.rounds++;
  }
  eq(renders,14,'Render count');eq(finished,1,'Season completion callback');
  counts.seasons++;
 }
 return {counts,anchors,actualRatings:true,actualPlayerData:true,nativeStats:true,nativeForm:true,nativeRoundLoop:true,legacySurrogate:true,compiledPlayable:false};
}
module.exports={verify};
if(require.main===module){
 const fs=require('node:fs'),path=require('node:path'),{execFileSync}=require('node:child_process');
 const archive=path.join(__dirname,'../GCC_v117_Draft_Visual_Refinement_Source.zip');
 const archived=n=>execFileSync('python3',['-c','import sys,zipfile; z=zipfile.ZipFile(sys.argv[1]); sys.stdout.buffer.write(z.read("GCC_v117_Draft_Visual_Refinement_Source/v117-source/"+sys.argv[2]))',archive,n],{maxBuffer:8*1024*1024}).toString('utf8');
 const runtime=n=>fs.readFileSync(path.join(__dirname,'../runtime',n),'utf8');
 const report=verify({native:archived('047-cricket-engine.js'),delivery:archived('033-compression-and-player-data.js'),ratings:archived('041-model-specification.js'),players:archived('037-player-database-2008.js'),patches:['shortened-delivery.json','rain-interruption-patches.json','rain-reduction-patches.json'].map(n=>JSON.parse(runtime(n))),helpers:['shortened-innings.js','match-outcome.js','participation.js'].map(runtime)}); console.log(JSON.stringify(report)); 
}

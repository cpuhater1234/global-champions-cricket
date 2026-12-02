'use strict';
// Exact pinned archive source and native player-statistics functions, with all
// current delivery patches. No claim of a compiled playable or native career integration.
const fs=require('node:fs'),vm=require('node:vm'),path=require('node:path'),assert=require('node:assert/strict');
const {execFileSync}=require('node:child_process');
const {orchestrate}=require('./rain-match-orchestration.cjs');
const {adjudicateDL}=require('./standard-dl-adjudication.cjs'),{rows}=require('./standard-dl-resource-candidate.json');
const archive=path.join(__dirname,'../GCC_v117_Draft_Visual_Refinement_Source.zip');
const archived=n=>execFileSync('python3',['-c','import sys,zipfile; z=zipfile.ZipFile(sys.argv[1]); sys.stdout.buffer.write(z.read("GCC_v117_Draft_Visual_Refinement_Source/v117-source/"+sys.argv[2]))',archive,n],{maxBuffer:8*1024*1024}).toString('utf8');
const ctx={window:{}};vm.createContext(ctx);
const read=n=>fs.readFileSync(path.join(__dirname,'../runtime',n),'utf8');
const source=archived('033-compression-and-player-data.js'),start=source.indexOf('window.GCC8_DELIVERY=(()=>'),stop=source.indexOf(' function scorecard(',start);
assert(start>=0&&stop>start);
let engine=source.slice(start,stop)+'return {play};})();',patches=0;
for(const n of ['shortened-delivery.json','rain-interruption-patches.json','rain-reduction-patches.json'])for(const [before,after,expected] of JSON.parse(read(n))){assert.equal(engine.split(before).length-1,expected);engine=engine.split(before).join(after);patches++;}
for(const n of ['shortened-innings.js','match-outcome.js','participation.js'])vm.runInContext(read(n),ctx);
vm.runInContext(engine,ctx);
const native=archived('047-cricket-engine.js');
function slice(a,b){const i=native.indexOf(a),j=native.indexOf(b,i);assert(i>=0&&j>i);return native.slice(i,j)}
let statsSource=slice('function emptyPlayerStat()','function matchBattingOrder(')+slice('function recordMatchStats(','function playerImpact(');
const anchor='function recordMatchStats(club, battingRows, bowlingRows) {';
assert.equal(statsSource.split(anchor).length-1,1);
statsSource=statsSource.replace(anchor,'function recordMatchStats(club, battingRows, bowlingRows, participation=null) {\n    const participants=participation===null?clubXI(club):window.GCC8_PARTICIPATION.participants(participation,battingRows,bowlingRows);');
assert.equal(statsSource.split('clubXI(club).forEach(p => {').length-1,1);
statsSource=statsSource.replace('clubXI(club).forEach(p => {','participants.forEach(p => {');
const nativeRecord=new Function('state','window','club','bat','bowl','context',statsSource+'\nrecordMatchStats(club,bat,bowl,context);');
function recordStats(stats,c,bat,bowl,x){nativeRecord({playerSeasonStats:stats},ctx.window,c,bat,bowl,x);}
const R={isKeeper:p=>p.role==='WK',bowlingWorkload:p=>p.workload,bowlPhaseScore:(p,phase)=>p.bowl+({newBall:1,middle:0,death:2}[phase]||0),batPhaseScore:(p,phase)=>p.bat+({powerplay:2,middle:0,death:1}[phase]||0),battingPositionFit:()=>100,bowlingStyle:p=>p.style};
const players=offset=>Array.from({length:11},(_,i)=>({id:offset+i,name:'Player '+(offset+i),role:i===0?'WK':'OTHER',workload:i>=5?4:0,bat:90-i*2,bowl:55+i*3,keeping:i===0?88:20,style:i%2?'SPIN':'PACE',power:80}));
const deps={engine:ctx.window.GCC8_DELIVERY,R,ladder:ctx.window.GCC8_MATCH_OUTCOME,participation:ctx.window.GCC8_PARTICIPATION,adjudicateDL,resourceId:'icc-standard-2013-14-candidate-v1',provider:{g50:245,lookup:(b,w)=>w===10?0:rows[b][w]}};
const home={abbr:'LAN',name:'Lancashire',ground:'Old Trafford'},away={abbr:'HEA',name:'Brisbane',ground:'Gabba'},fixture={home,away,round:1},A=players(1),B=players(30);
function inputs(batClub,bowlClub,order,bowlers){return {batClub,bowlClub,order,bowlers,estimate:{pp:54,mid:72,death:44,wickets:6,bowlingPlan:Array.from({length:20},(_,i)=>bowlers[5+i%5].id)},batProfile:{powerplayBat:80,middleBat:80,finishing:80},bowlProfile:{newBall:80,middleBowl:80,death:80},context:{inningsOvers:20}}}
const firstInputs=inputs(home,away,A,B),secondInputs=inputs(away,home,B,A);
const row=()=>({p:0,w:0,l:0,pts:0,runsFor:0,runsAgainst:0,ballsFor:0,ballsAgainst:0,nrr:0});
const state=()=>({table:{LAN:row(),HEA:row()},teamGames:{LAN:0,HEA:0},playerSeasonStats:{},committedFixtures:[]});
function args(seed,planOverride){return {state:state(),fixture,year:2008,firstInputs,secondInputs,cricketSeed:seed,weatherRequest:{seed,year:2008,round:1,home,away,weather:{code:'COOL_DAMP'}},deps,recordStats,planOverride}}
const e=(atBall,action,overs)=>({atBall,action,minutes:30,...(overs?{overs}:{})}),plan=(innings,events)=>({version:'gcc-midmatch-rain-v1',innings,events});
const scenarios=[plan(1,[e(24,'stop')]),plan(1,[e(60,'stop')]),plan(1,[e(24,'reduce',15)]),plan(2,[e(24,'stop')]),plan(2,[e(60,'stop')]),plan(2,[e(24,'reduce',15)]),plan(2,[e(12,'resume'),e(36,'reduce',15),e(60,'reduce',12)])];
const counts={exceptional:0,legacy:0,win:0,tie:0,noResult:0,immediate:0,automatic:0},failures=[];
function check(req,automatic=false){const before=JSON.stringify(req.state),x=orchestrate(req);assert.equal(JSON.stringify(req.state),before);if(!automatic)counts[x.mode]++;if(x.mode==='legacy')return;if(automatic)counts.automatic++;const rr=x.record.rainRecord,o=rr.outcome;if(!automatic){counts[o.status]++;if(rr.finalReduction)counts.immediate++;}
assert.equal(x.patch.table.LAN.p,1);assert.equal(x.patch.table.HEA.p,1);assert.equal(x.patch.table.LAN.pts+x.patch.table.HEA.pts,2);assert.equal(Object.keys(x.patch.playerSeasonStats).length,22);assert.equal(x.frames.at(-1).outcome,o.status);assert.equal(x.patch.committedFixtures.length,1);
assert(Object.values(x.patch.playerSeasonStats).every(s=>s.matches===1&&Number.isInteger(s.innings)&&Number.isInteger(s.bestRuns)&&Number.isInteger(s.bestWickets)));
for(const [i,xi] of [[rr.first,A],[rr.second,B]])if(i){assert.equal(xi.reduce((n,p)=>n+x.patch.playerSeasonStats[p.id].runs,0)+i.card.extras,i.total);for(const b of i.card.batting){const s=x.patch.playerSeasonStats[b.player.id];assert.equal(s.runs,b.runs);assert.equal(s.innings,b.dnb?0:1);assert.equal(s.bestRuns,b.runs);}}
if(o.status==='noResult')assert.equal(x.patch.table.LAN.runsFor,0);assert.equal(JSON.stringify(orchestrate(req)),JSON.stringify(x));}
for(let seed=1;seed<=40;seed++)for(const p of scenarios){try{check(args(seed,p))}catch(err){failures.push({seed,plan:p,error:err.message})}}
for(let seed=1;seed<=1500;seed++){try{check(args(seed),true)}catch(err){failures.push({seed,automatic:true,error:err.message})}}
console.log(JSON.stringify({counts,scheduledCases:40*scenarios.length,automaticFixtures:1500,deliveryPatchAnchors:patches,nativeStats:true,failures:failures.slice(0,8),failureCount:failures.length,compiledPlayableVerified:false}));assert.equal(failures.length,0);assert(counts.exceptional>0&&counts.win>0&&counts.noResult>0&&counts.automatic>0);

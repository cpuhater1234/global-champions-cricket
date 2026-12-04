'use strict';
// Native statistics integration: exercise actual source functions from a built playable.
// node v9/research/check-rain-native-accounting.cjs /path/GCC_v9.html <sha256>
const fs=require('node:fs'),vm=require('node:vm'),crypto=require('node:crypto'),assert=require('node:assert/strict');
const {stageRainMatch}=require('./rain-match-transaction.cjs');
const {adjudicateDL}=require('./standard-dl-adjudication.cjs');
const {rows}=require('./standard-dl-resource-candidate.json');
const bytes=fs.readFileSync(process.argv[2]);assert.match(process.argv[3]||'',/^[a-f0-9]{64}$/);assert.equal(crypto.createHash('sha256').update(bytes).digest('hex'),process.argv[3]);
const html=bytes.toString();const extract=(s,a,b)=>{const i=s.indexOf(a),j=s.indexOf(b,i);assert(i>=0&&j>i);return s.slice(i,j);};
const ctx={window:{}};vm.createContext(ctx);vm.runInContext(extract(html,'/* GCC rain result contract.','/* Research-only player participation.'),ctx);vm.runInContext(extract(html,'/* Research-only player participation.','/* A pre-toss no-result record'),ctx);
const nativeSource=extract(html,'function emptyPlayerStat()','function matchBattingOrder(')+extract(html,'function recordMatchStats(','function playerImpact(');
function makeRecorder(window,nativeSource){return (stats,club,bat,bowl,context)=>{const state={playerSeasonStats:stats};const invoke=new Function("state","window","club","bat","bowl","context",nativeSource+"\nrecordMatchStats(club,bat,bowl,context);");invoke(state,window,club,bat,bowl,context)}}
function checks(stageRainMatch,adjudicateDL,ladder,participation,rows,recordStats){
 const assert=(v,msg)=>{if(!v)throw Error(msg)};
 const eq=(a,b,msg)=>assert(JSON.stringify(a)===JSON.stringify(b),msg+': '+JSON.stringify(a));
 const provider={g50:245,lookup:(b,w)=>w===10?0:rows[b][w]};
 const XI={A:Array.from({length:11},(_,i)=>({id:i+1})),B:Array.from({length:11},(_,i)=>({id:i+21}))};
 const row=()=>({p:0,w:0,l:0,pts:0,runsFor:0,runsAgainst:0,ballsFor:0,ballsAgainst:0,nrr:0});
 const state=()=>({table:{A:row(),B:row()},teamGames:{A:0,B:0},playerSeasonStats:{},committedFixtures:[]});
 function card(bat,bowl,total,balls,wickets,stopped=false){
  const deliveries=Array.from({length:balls},(_,i)=>({legal:true,runs:Math.floor(total/balls)+(i<total%balls?1:0),wicket:i>=balls-wickets}));
  const batting=XI[bat].map((player,i)=>({player,runs:i===0?total:0,balls:i===0?balls:0,fours:0,sixes:0,dnb:i>Math.min(wickets+1,10),dismissal:i>Math.min(wickets+1,10)?'did not bat':i<wickets?'bowled':'not out'}));
  const bowling=balls?[{player:XI[bowl][5],runs:total,balls,wickets}]:[];
  return {total,balls,wickets,deliveries,card:{batting,bowling,extras:0},...(stopped?{rain:{stopped:true,events:[{action:'stop',atBall:balls,after:balls,total,wickets}]}}:{})};
 }
 function args(overrides={}){
  return {state:state(),fixture:{round:1,home:'A',away:'B',firstClub:'A'},namedXI:XI,first:card('A','B',180,120,6),second:card('B','A',90,60,2,true),provider,adjudicateDL,ladder,participation,recordStats,...overrides};
 }
 const tested=[];
 function test(name,fn){fn();tested.push(name);}
 test('rain win, actual stats distinct from credited NRR',()=>{
  const a=args(),before=JSON.stringify(a.state),x=stageRainMatch(a);
  eq(x.outcome.winner,'B','winner');eq(x.patch.table.B.pts,2,'winner points');eq(x.patch.table.A.runsFor,82,'adjusted NRR');eq(x.patch.playerSeasonStats[1].runs,180,'actual first score');eq(x.patch.playerSeasonStats[21].runs,90,'actual chase score');eq(x.patch.playerSeasonStats[6].bowlBalls,60,'actual bowling');eq(Object.keys(x.patch.playerSeasonStats).length,22,'appearances');eq(JSON.stringify(a.state),before,'original state');
 });
 test('rain tie',()=>{const x=stageRainMatch(args({second:card('B','A',82,60,2,true)}));eq(x.outcome.status,'tie','status');eq([x.patch.table.A.pts,x.patch.table.B.pts],[1,1],'points');eq(x.patch.table.A.t,1,'tie count');});
 test('insufficient play retains stats and excludes NRR',()=>{const x=stageRainMatch(args({second:card('B','A',40,29,1,true)}));eq(x.outcome.status,'noResult','status');eq(x.outcome.nrr,null,'NRR');eq([x.patch.table.A.nr,x.patch.table.B.nr],[1,1],'NR count');eq(x.patch.table.A.runsFor,0,'no NRR');eq(x.patch.playerSeasonStats[21].runs,40,'actual chase runs');});
 test('first innings abandoned, no chase',()=>{const x=stageRainMatch(args({first:card('A','B',40,24,2,true),second:null}));eq(x.outcome.status,'noResult','status');eq(x.patch.playerSeasonStats[21].matches,1,'named XI appearance');eq(x.actualScorecards.B,null,'no fake innings');});
 test('immediate reduction victory',()=>{const x=stageRainMatch(args({second:card('B','A',140,60,2,true),finalReduction:{balls:60,wickets:2,runs:140,newLimit:90}}));eq(x.outcome.winner,'B','winner');eq(x.adjudication.target,136,'revised target');eq(x.patch.table.A.runsFor,135,'credited runs');eq(x.patch.playerSeasonStats[21].runs,140,'actual runs');});
 test('away bats first',()=>{const x=stageRainMatch(args({fixture:{round:1,home:'A',away:'B',firstClub:'B'},first:card('B','A',180,120,6),second:card('A','B',90,60,2,true)}));eq(x.outcome.winner,'A','winner');eq(x.patch.table.B.runsFor,82,'credited first runs');eq(x.patch.playerSeasonStats[21].runs,180,'away actual runs');});
 test('second fixture preserves previous accounting',()=>{const x=stageRainMatch(args());const y=stageRainMatch(args({state:x.patch,fixture:{round:2,home:'B',away:'A',firstClub:'A'}}));eq(y.patch.table.B.pts,4,'cumulative points');eq(y.patch.playerSeasonStats[1].matches,2,'cumulative appearances');eq(y.patch.committedFixtures.length,2,'fixture ledger');});
 function reject(name,make){test(name,()=>{const a=make(),before=JSON.stringify(a.state);let threw=false;try{stageRainMatch(a)}catch{threw=true}assert(threw,'Expected rejection');eq(JSON.stringify(a.state),before,'state remains unchanged');});}
 reject('duplicate fixture',()=>{const a=args();a.state.committedFixtures.push(JSON.stringify([1,'A','B']));return a;});
 reject('bad second scorebook',()=>{const a=args();a.second.total++;return a;});
 reject('bad rain boundary',()=>{const a=args();a.second.rain.events[0].total--;return a;});
 reject('overlapping named XI',()=>{const a=args();a.namedXI={A:XI.A,B:XI.A};return a;});
 reject('unfinished match',()=>args({second:card('B','A',40,60,2)}));
 reject('invalid immediate reduction',()=>args({finalReduction:{balls:60,wickets:2,runs:90,newLimit:90}}));
 reject('recorder fails on second team',()=>args({recordStats:(s,c,b,o,x)=>{recordStats(s,c,b,o,x);if(c.abbr==='B')throw Error('Injected failure');}}));
 reject('invalid existing ladder',()=>{const a=args();a.state.table.B.pts=7;return a;});
 test('serialized staged state restores and rejects replay',()=>{const x=stageRainMatch(args());const restored=JSON.parse(JSON.stringify(x.patch));eq(restored,x.patch,'JSON roundtrip');let rejected=false;try{stageRainMatch(args({state:restored}));}catch(e){rejected=true}assert(rejected,'duplicate accepted after reload');eq(restored.playerSeasonStats[1].bestRuns,180,'native batting best');eq(restored.playerSeasonStats[26].bestWickets,6,'native bowling best');eq(restored.playerSeasonStats[26].bestBowlingRuns,180,'native bowling runs');eq(restored.playerSeasonStats[1].outs,1,'native dismissal accounting');});return tested;
}
const result=checks(stageRainMatch,adjudicateDL,ctx.window.GCC8_MATCH_OUTCOME,ctx.window.GCC8_PARTICIPATION,rows,makeRecorder(ctx.window,nativeSource));console.log(JSON.stringify({playableSha256:process.argv[3],passed:result.length,tests:result,wholeNativeSaveVerified:false}));

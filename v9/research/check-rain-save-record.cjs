'use strict';
const assert=require('node:assert/strict');
const {createRainRecord,validateRainRecord,validateRainHistory,scorebookData}=require('./rain-save-record.cjs');
const {adjudicateDL}=require('./standard-dl-adjudication.cjs');
const {rows}=require('./standard-dl-resource-candidate.json');
const fs=require('node:fs'),vm=require('node:vm'),path=require('node:path');
const ctx={window:{}};vm.createContext(ctx);for(const name of ['match-outcome.js','participation.js'])vm.runInContext(fs.readFileSync(path.join(__dirname,'../runtime',name),'utf8'),ctx);
const ladder=ctx.window.GCC8_MATCH_OUTCOME,participation=ctx.window.GCC8_PARTICIPATION;
const deps={resourceId:'icc-standard-2013-14-candidate-v1',provider:{g50:245,lookup:(b,w)=>w===10?0:rows[b][w]},adjudicateDL,ladder,participation};
 const XI={A:Array.from({length:11},(_,i)=>({id:i+1})),B:Array.from({length:11},(_,i)=>({id:i+21}))};
 const row=()=>({p:0,w:0,l:0,pts:0,runsFor:0,runsAgainst:0,ballsFor:0,ballsAgainst:0,nrr:0});
 const state=()=>({table:{A:row(),B:row()},teamGames:{A:0,B:0},playerSeasonStats:{},committedFixtures:[]});
 function card(bat,bowl,total,balls,wickets,stopped=false){
  const deliveries=Array.from({length:balls},(_,i)=>({legal:true,runs:Math.floor(total/balls)+(i<total%balls?1:0),wicket:i>=balls-wickets}));
  const batting=XI[bat].map((player,i)=>({player,runs:i===0?total:0,balls:i===0?balls:0,fours:0,sixes:0,dnb:i>Math.min(wickets+1,10),dismissal:i>Math.min(wickets+1,10)?'did not bat':i<wickets?'bowled':'not out'}));
  const bowling=balls?[{player:XI[bowl][5],runs:total,balls,wickets}]:[];
  return {total,balls,wickets,deliveries,card:{batting,bowling,extras:0},...(stopped?{rain:{stopped:true,events:[{action:'stop',atBall:balls,after:balls,total,wickets}]}}:{})};
 }

const fixture={round:1,home:'A',away:'B',firstClub:'A'};
const input={year:2008,fixture,namedXI:XI,first:card('A','B',180,120,6),second:card('B','A',90,60,2,true)};
const expected={year:2008,fixture};
const clone=x=>JSON.parse(JSON.stringify(x));
const base=createRainRecord(input,deps);
const passed=[];
function t(name,fn){fn();passed.push(name)}
function rejects(name,mutate){t(name,()=>{const r=clone(base);mutate(r);assert.equal(validateRainRecord(r,expected,deps),false)})}
t('win roundtrip with actual scorecards',()=>{const r=clone(base);assert(validateRainRecord(r,expected,deps));const data=scorebookData(r,expected,deps);assert.equal(data.innings[0].scorecard.total,180);assert.equal(data.nrr.A.runs,82);assert.equal(data.winner,'B')});
t('tie roundtrip',()=>{const r=createRainRecord({...input,second:card('B','A',82,60,2,true)},deps);assert(validateRainRecord(clone(r),expected,deps));assert.equal(r.outcome.status,'tie');assert.equal(r.outcome.winner,null)});
t('abandonment preserves both actual innings',()=>{const r=createRainRecord({...input,second:card('B','A',40,29,1,true)},deps);assert(validateRainRecord(clone(r),expected,deps));assert.equal(r.outcome.nrr,null);assert.equal(scorebookData(r,expected,deps).innings[1].scorecard.total,40)});
t('first innings abandonment preserves null chase',()=>{const r=createRainRecord({...input,first:card('A','B',40,24,2,true),second:null},deps);assert(validateRainRecord(clone(r),expected,deps));assert.equal(scorebookData(r,expected,deps).innings[1].scorecard,null)});
t('immediate revised target win',()=>{const r=createRainRecord({...input,second:card('B','A',140,60,2,true),finalReduction:{balls:60,wickets:2,runs:140,newLimit:90}},deps);assert(validateRainRecord(clone(r),expected,deps));assert.equal(r.adjudication.target,136)});
t('away bats first',()=>{const f={...fixture,firstClub:'B'};const r=createRainRecord({...input,fixture:f,first:card('B','A',180,120,6),second:card('A','B',90,60,2,true)},deps);assert(validateRainRecord(clone(r),{year:2008,fixture:f},deps));assert.equal(scorebookData(r,{year:2008,fixture:f},deps).innings[0].club,'B')});
t('same fixture different season is distinct',()=>{const r=createRainRecord({...input,year:2009},deps);assert(validateRainHistory([base,r],[expected,{year:2009,fixture}],deps))});
t('duplicate in same season rejected',()=>assert.equal(validateRainHistory([base,clone(base)],[expected],deps),false));
t('unlisted fixture rejected',()=>assert.equal(validateRainHistory([base],[],deps),false));
t('ordinary match rejected',()=>assert.throws(()=>createRainRecord({...input,second:card('B','A',181,110,2)},deps)));
t('pre-toss washout rejected',()=>assert.equal(validateRainRecord({status:'noResult',reason:'rainBeforeToss'},expected,deps),false));
t('impossible chase after short first innings rejected',()=>assert.throws(()=>createRainRecord({...input,first:card('A','B',40,24,2,true)},deps)));
t('provider version mismatch rejected',()=>assert.equal(validateRainRecord(base,expected,{...deps,resourceId:'other'}),false));
rejects('winner tampered',r=>r.outcome.winner='A');
rejects('NRR tampered',r=>r.outcome.nrr.A.runs++);
rejects('target tampered',r=>r.adjudication.target++);
rejects('actual total tampered',r=>r.first.total++);
rejects('rain boundary tampered',r=>r.second.rain.events[0].total--);
rejects('fixture year tampered',r=>r.year++);
rejects('fixture batting order tampered',r=>r.fixture.firstClub='B');
rejects('missing named XI member',r=>r.namedXI.A.pop());
rejects('foreign player on scorecard',r=>r.first.card.batting[0].player.id=999);
rejects('unknown envelope field',r=>r.unexpected=true);
rejects('missing scorecard',r=>delete r.second.card);
t('read model is detached',()=>{const data=scorebookData(base,expected,deps);data.innings[0].scorecard.total=0;assert.equal(base.first.total,180)});
console.log(JSON.stringify({passed:passed.length,tests:passed,nativeSaveIntegrated:false}));

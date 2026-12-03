'use strict';
// Run: node v9/research/check-rain-broadcast.cjs
const assert=require('node:assert/strict'),fs=require('node:fs'),vm=require('node:vm'),path=require('node:path');
const {rainFrames,broadcastData}=require('./rain-broadcast.cjs'),{makeRainBroadcast}=require('./rain-broadcast-view.cjs'),{createNativeRainResult}=require('./native-rain-save-bridge.cjs');
const {adjudicateDL}=require('./standard-dl-adjudication.cjs'),{rows}=require('./standard-dl-resource-candidate.json');
const ctx={window:{}};vm.createContext(ctx);for(const n of ['match-outcome.js','participation.js'])vm.runInContext(fs.readFileSync(path.join(__dirname,'../runtime',n),'utf8'),ctx);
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


const f={round:1,home:{abbr:'A',name:'Adelaide',ground:'Adelaide Oval'},away:{abbr:'B',name:'Brisbane',ground:'The Gabba'}};
const ids=new Set([...XI.A,...XI.B].map(p=>p.id));
const input={year:2008,fixture:{round:1,home:'A',away:'B',firstClub:'A'},namedXI:XI,first:card('A','B',180,120,6),second:card('B','A',90,60,2,true)};
function make(overrides={}){return createNativeRainResult({...input,...overrides},f,deps)}
const frames=r=>rainFrames(r,f,2008,ids,deps),base=make(),a=frames(base),chase=a.filter(x=>x.innings===1);
const runtime=fs.readFileSync(path.join(__dirname,'../react-runtime.js.part'),'utf8');
const renderer=new Function('return '+runtime+'\nreturn {React:u.default,render:B.renderToStaticMarkup};})();')(),View=makeRainBroadcast(renderer.React);
const html=f=>renderer.render(renderer.React.createElement(View,{data:broadcastData(f)}));
const passed=[];function t(n,fn){try{fn();passed.push(n)}catch(e){throw Error(n+': '+e.message)}}
const delay=chase.find(x=>x.kind==='rainDelay'),end=chase.at(-1);
t('initial target 181 and 120 legal balls',()=>{assert.equal(chase[0].target,181);assert.equal(chase[0].remaining,120);assert.equal(chase[0].requiredRate.toFixed(2),'9.05')});
t('live delivery identifies batting side without an interruption label',()=>{const play=html(a.find(f=>f.kind==='ball'));assert(play.includes('A batting'));assert(!play.includes('Weather interruption'));assert.equal((play.match(/aria-live="polite"/g)||[]).length,1)});
t('weather frame identifies the side at the interruption',()=>{const interruption=html(delay);assert(interruption.includes('Weather interruption'));assert(interruption.includes('B · 90/2'))});
t('future outcome and par never shown',()=>{assert(a.slice(0,-1).every(x=>x.outcome===undefined&&x.par===undefined));assert(!html(delay).includes('Par at stoppage'));assert(!html(delay).includes('Match decided'))});
t('delay preserves actual score and allocation',()=>{assert.equal(delay.total,90);assert.equal(delay.wickets,2);assert.equal(delay.balls,60);assert.equal(delay.target,181);assert.equal(delay.remaining,60);assert(delay.paused)});
t('terminal par and outcome',()=>{assert.equal(end.par,82);assert.equal(end.outcome,'win');assert(end.closed);assert(html(end).includes('Par at stoppage'));assert(!html(end).includes('Required run rate'));assert(!html(end).includes('Balls remaining'))});
t('abandonment below five overs has no par',()=>{const x=frames(make({second:card('B','A',40,29,1,true)})).at(-1);assert.equal(x.outcome,'noResult');assert.equal(x.par,null);assert(html(x).includes('No result'));assert(!html(x).includes('Par at stoppage'))});
t('no chase frames when first innings abandoned',()=>{const x=frames(make({first:card('A','B',40,24,2,true),second:null}));assert(x.every(f=>f.innings===0));assert.equal(x.at(-1).outcome,'noResult')});
t('immediate target reduction only visible after rain delay',()=>{const x=frames(make({second:card('B','A',140,60,2,true),finalReduction:{balls:60,wickets:2,runs:140,newLimit:90}})).filter(f=>f.innings===1);assert.equal(x.at(-2).target,181);assert.equal(x.at(-1).target,136);assert.equal(x.at(-1).allocation,15);assert.equal(x.at(-1).kind,'rainReductionWin');assert(html(x.at(-1)).includes('Target reached after reduction'))});
function withEvents(){
 const i=card('B','A',75,60,2,true);
 const event=(after,action,newOvers)=>{const p=i.deliveries.slice(0,after);return {action,after,atBall:after,total:p.reduce((v,d)=>v+d.runs,0),wickets:p.filter(d=>d.wicket).length,minutes:10,...(newOvers?{newOvers}:{})}};
 i.rain.events=[event(12,'resume'),event(24,'reduce',15),event(42,'reduce',12),event(60,'stop')];return i;
}
const multi=frames(make({second:withEvents()})).filter(f=>f.innings===1);
t('delay without reduction retains target and allocation',()=>{const x=multi.find(f=>f.kind==='rainResume');assert.equal(x.target,181);assert.equal(x.allocation,20);assert.equal(x.revised,false)});
t('two reductions reveal new targets only at resume',()=>{const x=multi.filter(f=>f.kind==='rainResume'&&f.revised);assert.equal(x.length,2);assert.equal(x[0].allocation,15);assert.equal(x[1].allocation,12);assert(x[0].target<181&&x[1].target<x[0].target);for(const y of x){const k=multi.indexOf(y);assert.equal(multi[k-1].kind,'rainDelay');assert(multi[k-1].target>y.target);assert.equal(multi[k-1].total,y.total);assert.equal(multi[k+1].target,y.target)}});
t('required rate uses current allocation',()=>{const x=multi.find(f=>f.kind==='rainResume'&&f.revised);assert.equal(x.remaining,66);assert.equal(x.requiredRate,(x.target-x.total)*6/66);assert(html(x).includes('Revised target'));assert(html(x).includes('Required run rate'))});
t('no mutation of stored record',()=>{const before=JSON.stringify(base);frames(base);assert.equal(JSON.stringify(base),before)});
t('malformed record rejected before rendering',()=>{const r=make();r.rainRecord.outcome.winner='A';assert.throws(()=>frames(r))});
console.log(JSON.stringify({passed:passed.length,tests:passed,reactVersion:renderer.React.version,livePlayableIntegrated:false}));

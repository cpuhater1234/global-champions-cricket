'use strict';
// Run: node v9/research/check-rain-presentation.cjs
const assert=require('node:assert/strict'),fs=require('node:fs'),vm=require('node:vm'),path=require('node:path');
const {rainPresentation}=require('./rain-presentation.cjs'),{createNativeRainResult}=require('./native-rain-save-bridge.cjs'),{makeRainViews}=require('./rain-views.cjs');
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


const fixture={round:1,home:{abbr:'A',name:'Adelaide',ground:'Adelaide Oval'},away:{abbr:'B',name:'Brisbane',ground:'The Gabba',c:'#00a6b2',t:'#102b34'}};
XI.A[0].name='A <script>';XI.B[0].name='Batter B';
const ids=new Set([...XI.A,...XI.B].map(p=>p.id));
const input={year:2008,fixture:{round:1,home:'A',away:'B',firstClub:'A'},namedXI:XI,first:card('A','B',180,120,6),second:card('B','A',90,60,2,true)};
const bundle=fs.readFileSync(path.join(__dirname,'../offline-react-bundle.js'),'utf8');
const anchor='window.GCCV9 = Object.freeze({';
assert.equal(bundle.split(anchor).length,2);
const browser={},channels=[];
class TestMessageChannel extends MessageChannel {
 constructor(){super();channels.push(this);}
}
new Function('window','MessageChannel',bundle.replace(anchor,'window.rainTestRenderer={React,render:renderToStaticMarkup,InningsCard};\n'+anchor))(browser,TestMessageChannel);
const renderer=browser.rainTestRenderer;
const views=makeRainViews(renderer.React,renderer.InningsCard),html=(view,data)=>renderer.render(renderer.React.createElement(view,{data}));
function data(overrides={}){return rainPresentation(createNativeRainResult({...input,...overrides},fixture,deps),fixture,2008,ids,deps)}
const passed=[];function t(n,fn){try{fn();passed.push(n)}catch(e){throw Error(n+': '+e.message)}}
const win=data();
t('rain-stop win uses margin and par',()=>{assert.equal(win.headline,'Brisbane won by 8 runs');assert.equal(win.par,82);const h=html(views.RainResult,win);assert(h.includes('Par score at stoppage'));assert(h.includes('180/6'));assert(h.includes('90/2'));assert(!h.includes('DLS'))});
t('par appears before scores and team ink is retained',()=>{const h=html(views.RainResult,win);assert(h.indexOf('Par score at stoppage')<h.indexOf('180/6'));assert(h.includes('--side-ink:#102b34'));assert.equal(win.sides[1].ink,'#102b34')});
t('actual scorecards not adjusted NRR',()=>{const h=html(views.RainScorebook,win);assert(h.includes('180/6 <small>(20.0 overs)</small>'));assert(h.includes('90/2 <small>(10.0 overs)</small>'));assert(h.includes('Adelaide batting'));assert(h.includes('Brisbane bowling'))});
t('winning points',()=>assert.equal(JSON.stringify(win.sides.map(s=>s.points)),'[0,2]'));
t('tie and points',()=>{const d=data({second:card('B','A',82,60,2,true)});assert.equal(d.headline,'Match tied');assert.equal(JSON.stringify(d.sides.map(s=>s.points)),'[1,1]');assert(html(views.RainResult,d).includes('Match tied'))});
t('incomplete chase and no NRR',()=>{const d=data({second:card('B','A',40,29,1,true)}),h=html(views.RainResult,d);assert(h.includes('40/1'));assert(h.includes('4.5 / 20 overs'));assert(h.includes('No net run rate contribution'));assert(!h.includes('Revised target'));assert(h.includes('before five overs'))});
t('unplayed chase no fabricated table',()=>{const d=data({first:card('A','B',40,24,2,true),second:null}),h=html(views.RainScorebook,d);assert(h.includes('Did not bat'));assert(h.includes('Innings not started.'));assert(!h.includes('Brisbane batting'));assert(!h.includes('0/0'))});
t('immediate target reduction',()=>{const d=data({second:card('B','A',140,60,2,true),finalReduction:{balls:60,wickets:2,runs:140,newLimit:90}}),h=html(views.RainResult,d);assert.equal(d.headline,'Brisbane won by 8 wickets');assert.equal(d.target,136);assert(h.includes('Revised target'));assert(h.includes('Target reached after reduction'));assert(!h.includes('Par score at stoppage'))});
t('player names escaped',()=>{const h=html(views.RainScorebook,win);assert(h.includes('A &lt;script&gt;'));assert(!h.includes('<script>'));assert(h.includes('Batter B'))});
t('fall of wickets reconciles',()=>{assert.equal(win.sides[0].fall.length,6);assert.equal(win.sides[0].fall.at(-1).runs,180);assert.equal(win.sides[1].fall.length,2)});
t('rain interruption',()=>{const h=html(views.RainScorebook,win);assert(h.includes('Rain interruptions'));assert(h.includes('10.0 overs · Play stopped'))});
t('no fabricated awards or charts',()=>{const h=html(views.RainResult,win)+html(views.RainScorebook,win);assert(!h.includes('Match awards'));assert(!h.includes('Match worm'))});
t('invalid record never renders',()=>{const r=createNativeRainResult(input,fixture,deps);r.rainRecord.outcome.winner='A';assert.throws(()=>rainPresentation(r,fixture,2008,ids,deps))});
for(const {port1,port2} of channels){port1.close();port2.close();}
console.log(JSON.stringify({passed:passed.length,tests:passed,reactVersion:renderer.React.version,browserLayoutVerified:false}));

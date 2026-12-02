'use strict';
// Run with the extracted v117 049-dynasty-engine.js as argv[2].
const assert=require('node:assert/strict'),fs=require('node:fs'),vm=require('node:vm'),path=require('node:path');
const {createNativeRainResult,validCurrentRainResult,readNativeRainResult,patchNativeValidator,isRain}=require('./native-rain-save-bridge.cjs');
const {adjudicateDL}=require('./standard-dl-adjudication.cjs'),{rows}=require('./standard-dl-resource-candidate.json');
const ctx={window:{}};vm.createContext(ctx);
for(const n of ['match-outcome.js','participation.js'])vm.runInContext(fs.readFileSync(path.join(__dirname,'../runtime',n),'utf8'),ctx);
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


const clubs=['AA','BB','CC','DD','EE','FF','GG','HH'].map(abbr=>({abbr,name:'Club '+abbr,ground:'Ground '+abbr})),[A,B]=clubs;
const f={round:1,home:A,away:B},xi={AA:XI.A,BB:XI.B};
const inp={year:2008,fixture:{round:1,home:'AA',away:'BB',firstClub:'AA'},namedXI:xi,first:card('A','B',180,120,6),second:card('B','A',90,60,2,true)};
const ids=new Set([...XI.A,...XI.B].map(p=>p.id)),cl=x=>JSON.parse(JSON.stringify(x));
const native=fs.readFileSync(process.argv[2],'utf8'),start=native.indexOf('function validSave(save){'),end=native.indexOf('  function migrateLoadedSave',start);assert(start>=0&&end>start);
let source=native.slice(start,end);
const replace=(a,b)=>{assert(source.split(a).length===2);source=source.replace(a,b)};
replace(' if(!Array.isArray(s.results)||s.results.some(r=>!match(r)||!club(r.winner)',` const validSavedWashout=r=>{
  if(!match(r)||!Number.isInteger(r.round)||r.round<1||r.round>s.round)return false;
  const own=s.userClub?.abbr;
  const fixture=(s.fullSchedule[r.round-1]||[]).find(f=>f.home.abbr===own||f.away.abbr===own);
  return !!fixture&&window.GCC8_WASHOUT.valid(r,fixture);
 };
 if(!Array.isArray(s.results)||s.results.some(r=>r?.status==='noResult'
  ? !validSavedWashout(r)
  : !match(r)||!club(r.winner)`);
const finals=' if(s.finals&&[...(s.finals.semis||[]),s.finals.gf]';
replace(finals,` const washouts=s.results.filter(r=>r.status==='noResult');
 if(!unique(washouts.map(r=>r.round))||washouts.some(r=>s.results.some(other=>other!==r&&other.round===r.round)))return false;
 if(washouts.length!==(s.table[s.userClub?.abbr]?.nr??0))return false;
`+finals);
const li=source.indexOf(' if(s.fullSchedule.length&&clubs.some(c=>{const t=s.table[c];'),le=source.indexOf('\n',li);assert(li>=0&&le>li);
source=source.slice(0,li)+" if(s.fullSchedule.length&&clubs.some(c=>!window.GCC8_MATCH_OUTCOME.validLadderRow(s.table[c])))return false;"+source.slice(le);
const patches=JSON.parse(fs.readFileSync(path.join(__dirname,'../runtime/washout-result-patches.json'),'utf8'));
vm.runInContext(patches[0][1].split('window.GCC8_DELIVERY=(()=>')[0],ctx);
const win={...ctx.window,GCC8_NATIVE_RAIN:{isRain,validCurrentRainResult:(r,s,ids)=>validCurrentRainResult(r,s,ids,deps)},GCC8_DELIVERY:{validResult:()=>false}};
const run=s=>new Function('window','END_YEAR',s+'\nreturn validSave;')(win,2026);
const legacy=run(source),valid=run(patchNativeValidator(source));
function saveFor(r){
 const table=Object.fromEntries(clubs.map(c=>[c.abbr,row()])),games=Object.fromEntries(clubs.map(c=>[c.abbr,0]));
 if(r)ladder.update(table,games,'AA','BB',r.rainRecord?.outcome??{status:'noResult',winner:null,nrr:null});
 return {state:{year:2008,seed:123,pool:[...XI.A,...XI.B].map(p=>({...p,name:'Player '+p.id,role:'BAT'})),league:clubs,userClub:A,teams:Object.fromEntries(clubs.map(c=>[c.abbr,(xi[c.abbr]||[]).map(p=>p.id)])),table,playerSeasonStats:{},round:r?1:0,xi:XI.A.map(p=>p.id),battingOrder:XI.A.map(p=>p.id),results:r?[r]:[],fullSchedule:Array.from({length:14},(_,i)=>Array.from({length:4},(_,j)=>({round:i+1,home:clubs[j*2],away:clubs[j*2+1]})))}};
}
const candidate=createNativeRainResult(inp,f,deps),resultsPassed=[];
function check(name,fn){try{fn();resultsPassed.push(name)}catch(e){throw Error(name+': '+e.message)}}
function bad(name,mutate){check(name,()=>{const x=cl(saveFor(candidate));mutate(x.state);assert.equal(valid(x),false)})}
check('empty season unchanged',()=>{assert(legacy(saveFor(null)));assert(valid(saveFor(null)))});
check('pre-toss washout unchanged',()=>{const s=saveFor(win.GCC8_WASHOUT.create(f));assert(legacy(s));assert(valid(s))});
check('original rejects rain result',()=>assert.equal(legacy(saveFor(candidate)),false));
check('rain victory survives native validator',()=>assert(valid(cl(saveFor(candidate)))));
check('rain tie survives native validator',()=>{const r=createNativeRainResult({...inp,second:card('B','A',82,60,2,true)},f,deps);assert(valid(cl(saveFor(r))))});
check('mid-match abandonment retains scorebook',()=>{const r=createNativeRainResult({...inp,second:card('B','A',40,29,1,true)},f,deps);assert(valid(cl(saveFor(r))));assert(readNativeRainResult(r,f,2008,ids,deps).hasScorebook)});
check('first innings abandonment has no invented chase',()=>{const r=createNativeRainResult({...inp,first:card('A','B',40,24,2,true),second:null},f,deps);assert(valid(cl(saveFor(r))));assert.equal(readNativeRainResult(r,f,2008,ids,deps).innings[1].scorecard,null)});
bad('unknown player',s=>{s.results[0].rainRecord.namedXI.AA[0].id=999});
bad('unplayed round',s=>s.round=0);
bad('changed fixture',s=>s.results[0].home.name='Fake');
bad('duplicate',s=>s.results.push(cl(candidate)));
bad('wrong winner',s=>s.results[0].winner=A);
bad('wrong status',s=>s.results[0].status='tie');
bad('missing record',s=>delete s.results[0].rainRecord);
bad('wrong target',s=>s.results[0].rainRecord.adjudication.target++);
check('changed patch anchor rejected',()=>assert.throws(()=>patchNativeValidator('invalid')));
console.log(JSON.stringify({passed:resultsPassed.length,tests:resultsPassed,nativeValidatorExtracted:true,liveBuildIntegrated:false}));

'use strict';
// Research save envelope, deliberately separate from native pre-toss washouts.
// Never enable live weather from this module. The resource provider is supplied
// by the caller and pinned by its identity; candidate data are not certified DLS.
const {stageRainMatch}=require('./rain-match-transaction.cjs');
const copy=x=>JSON.parse(JSON.stringify(x));
const ok=(v,m)=>{if(!v)throw Error(m)};
const keys=(v,k)=>v&&typeof v==='object'&&!Array.isArray(v)&&Object.keys(v).sort().join('|')===k.slice().sort().join('|');
const canonical=x=>Array.isArray(x)?x.map(canonical):x&&typeof x==='object'?Object.fromEntries(Object.keys(x).sort().map(k=>[k,canonical(x[k])])):x;
const same=(a,b)=>JSON.stringify(canonical(a))===JSON.stringify(canonical(b));
const integer=(n,a,b)=>Number.isSafeInteger(n)&&n>=a&&n<=b;
const row=()=>({p:0,w:0,l:0,pts:0,runsFor:0,runsAgainst:0,ballsFor:0,ballsAgainst:0,nrr:0});
const fields=['schema','year','fixture','namedXI','first','second','firstLimit','secondLimit','finalReduction','resourceId','outcome','adjudication'];
function derive(input,deps){
 const {year,fixture,namedXI,first,second,firstLimit,secondLimit,finalReduction,resourceId}=input;
 ok(integer(year,2008,2026),'Invalid career year');
 ok(keys(fixture,['round','home','away','firstClub'])&&typeof fixture.home==='string'&&typeof fixture.away==='string'&&fixture.home.length>0&&fixture.away.length>0,'Invalid fixture identity');
 ok(typeof resourceId==='string'&&resourceId.length>0&&resourceId===deps.resourceId,'Resource identity mismatch');
 ok(integer(firstLimit,30,120)&&firstLimit%6===0&&integer(secondLimit,30,120)&&secondLimit%6===0,'Invalid allocation');
 ok(keys(namedXI,[fixture.home,fixture.away]),'Invalid XI clubs');
 ok(first&&Object.hasOwn(input,'second')&&Object.hasOwn(input,'finalReduction'),'Missing innings or terminal reduction');
 ok(first.rain?.stopped===true||second?.rain?.stopped===true||[first,second].some(i=>i?.rain?.events?.some(e=>e.action==='reduce'))||firstLimit!==secondLimit,'Not an exceptional rain match');
 // A first innings cut short below the competition minimum cannot have a chase.
 ok(!(first.rain?.stopped&&first.balls<30&&second!==null),'Chase after insufficient first innings');
 // A missing chase is legitimate only when weather terminated the match.
 ok(second!==null||first.rain?.stopped===true||input.first.rain?.events?.some(e=>e.action==='reduce')||firstLimit!==secondLimit,'Missing chase without interruption');
 const state={table:{[fixture.home]:row(),[fixture.away]:row()},teamGames:{[fixture.home]:0,[fixture.away]:0},playerSeasonStats:{},committedFixtures:[]};
 return stageRainMatch({state,fixture,namedXI,first,second,firstLimit,secondLimit,finalReduction,provider:deps.provider,adjudicateDL:deps.adjudicateDL,ladder:deps.ladder,participation:deps.participation,recordStats:()=>{}});
}
function createRainRecord(input,deps){
 const payload=copy({year:input.year,fixture:input.fixture,namedXI:input.namedXI,first:input.first,second:input.second,firstLimit:input.firstLimit??120,secondLimit:input.secondLimit??120,finalReduction:input.finalReduction??null,resourceId:deps.resourceId});
 const x=derive(payload,deps);
 return {schema:'gcc-rain-match-v1',...payload,outcome:x.outcome,adjudication:x.adjudication};
}
function validateRainRecord(record,expected,deps){
 try{
  if(!keys(record,fields)||record.schema!=='gcc-rain-match-v1'||!expected||record.year!==expected.year||!same(record.fixture,expected.fixture))return false;
  const x=derive(record,deps);
  return same(record.outcome,x.outcome)&&same(record.adjudication,x.adjudication);
 }catch{return false;}
}
function validateRainHistory(records,expectedFixtures,deps){
 if(!Array.isArray(records)||!Array.isArray(expectedFixtures))return false;
 const seen=new Set();
 for(const r of records){
  if(!r?.fixture)return false;
  const f=expectedFixtures.find(x=>x.year===r.year&&same(x.fixture,r.fixture));
  const key=JSON.stringify([r.year,r.fixture.round,r.fixture.home,r.fixture.away]);
  if(!f||seen.has(key)||!validateRainRecord(r,f,deps))return false;
  seen.add(key);
 }
 return true;
}
function scorebookData(record,expected,deps){
 ok(validateRainRecord(record,expected,deps),'Invalid rain record');
 const {fixture,first,second,outcome,adjudication}=record;
 const side=fixture.firstClub===fixture.home?fixture.away:fixture.home;
 return copy({status:outcome.status,winner:outcome.winner,method:outcome.method,margin:outcome.margin,
  target:adjudication.target??null,par:adjudication.par??null,
  innings:[{club:fixture.firstClub,scorecard:first},{club:side,scorecard:second}],
  nrr:outcome.nrr,reason:adjudication.reason??null});
}
module.exports={createRainRecord,validateRainRecord,validateRainHistory,scorebookData};

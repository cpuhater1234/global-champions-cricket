'use strict';
// Research only: do not install in a live build before all consumers pass.
const {createRainRecord,validateRainRecord,scorebookData}=require('./rain-save-record.cjs');
const copy=x=>JSON.parse(JSON.stringify(x));
const sameClub=(a,b)=>a&&b&&['abbr','name','ground'].every(k=>typeof a[k]==='string'&&a[k]===b[k]);
const isRain=r=>r?.kind==='rainMatchV1';
function createNativeRainResult(input,f,deps){
 const rr=createRainRecord(input,deps),w=rr.outcome.winner;
 if(f.round!==rr.fixture.round||f.home.abbr!==rr.fixture.home||f.away.abbr!==rr.fixture.away)throw Error('Fixture mismatch');
 return copy({kind:'rainMatchV1',round:f.round,home:f.home,away:f.away,status:rr.outcome.status,winner:w===null?null:w===f.home.abbr?f.home:f.away,rainRecord:rr});
}
function validNativeRainResult(r,f,year,ids,deps){
 try{
  const required=['away','home','kind','rainRecord','round','status','winner'],optional=['toss','ladderBefore','ladderAfter'];
  if(!isRain(r)||required.some(k=>!Object.hasOwn(r,k))||Object.keys(r).some(k=>!required.includes(k)&&!optional.includes(k))||!f||r.round!==f.round||!sameClub(r.home,f.home)||!sameClub(r.away,f.away))return false;
  const rr=r.rainRecord,expected={year,fixture:{round:r.round,home:f.home.abbr,away:f.away.abbr,firstClub:rr.fixture.firstClub}};
  if(!validateRainRecord(rr,expected,deps)||r.status!==rr.outcome.status||Object.values(rr.namedXI).flat().some(p=>!ids.has(p.id)))return false;
  if(['ladderBefore','ladderAfter'].some(k=>Object.hasOwn(r,k)&&(!Number.isInteger(r[k])||r[k]<1||r[k]>8)))return false;
  if(Object.hasOwn(r,'toss')){
   const t=r.toss;
   if(!t||Object.keys(t).sort().join('|')!=='decision|winner'||![r.home.abbr,r.away.abbr].includes(t.winner)||!['bat','bowl'].includes(t.decision)||(t.winner===rr.fixture.firstClub)!==(t.decision==='bat'))return false;
  }
  const w=rr.outcome.winner;
  return w===null?r.winner===null:sameClub(r.winner,w===f.home.abbr?f.home:f.away);
 }catch{return false;}
}
function validCurrentRainResult(r,s,ids,deps){
 if(!Number.isInteger(r?.round)||r.round<1||r.round>s.round)return false;
 const f=(s.fullSchedule[r.round-1]||[]).find(f=>[f.home.abbr,f.away.abbr].includes(s.userClub?.abbr));
 return validNativeRainResult(r,f,s.year,ids,deps);
}
function readNativeRainResult(r,f,year,ids,deps){
 if(!validNativeRainResult(r,f,year,ids,deps))throw Error('Invalid rain result');
 const rr=r.rainRecord,data=scorebookData(rr,{year,fixture:rr.fixture},deps);
 return {...data,hasScorebook:data.innings.some(i=>i.scorecard!==null)};
}
function patchNativeValidator(source){
 const anchor="r?.status==='noResult'\n  ? !validSavedWashout(r)";
 const replacement="window.GCC8_NATIVE_RAIN.isRain(r)\n  ? !window.GCC8_NATIVE_RAIN.validCurrentRainResult(r,s,ids)\n  : r?.status==='noResult'\n  ? !validSavedWashout(r)";
 if(source.split(anchor).length!==2)throw Error('Native result anchor changed');
 source=source.replace(anchor,replacement);
 const count=" if(washouts.length!==(s.table[s.userClub?.abbr]?.nr??0))return false;";
 if(source.split(count).length!==2)throw Error('Native ladder anchor changed');
 return source.replace(count,count+"\n const ties=s.results.filter(r=>r.status==='tie');\n if(ties.length!==(s.table[s.userClub?.abbr]?.t??0))return false;\n const exceptional=s.results.filter(r=>window.GCC8_NATIVE_RAIN.isRain(r));\n if(exceptional.some(r=>s.results.some(other=>other!==r&&other.round===r.round)))return false;");
}
module.exports={isRain,createNativeRainResult,validNativeRainResult,validCurrentRainResult,readNativeRainResult,patchNativeValidator};

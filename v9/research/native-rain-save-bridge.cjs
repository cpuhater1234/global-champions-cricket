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

// Historical records retain their own fixture identity and resource version.
// Only exceptional user fixtures are copied; ordinary historical scorebooks
// were not persisted by the legacy archive.
function archiveRainResults(state,deps){
 const records=state.results.filter(isRain);
 if(!records.length)return null;
 const ids=new Set(state.pool.map(p=>p.id)),seen=new Set();
 for(const r of records){
  if(seen.has(r.round)||!validCurrentRainResult(r,state,ids,deps))throw Error('Invalid rain archive source');
  seen.add(r.round);
 }
 return copy({schema:'gcc-rain-archive-v1',club:state.userClub.abbr,records});
}
function validRainArchive(h,clubCodes,ids,deps){
 try{
  const a=h.rainArchive;
  if(a===undefined)return true;
  if(!a||Object.keys(a).sort().join('|')!=='club|records|schema'||a.schema!=='gcc-rain-archive-v1'||!clubCodes.includes(a.club)||!Array.isArray(a.records)||a.records.length<1||a.records.length>14||!Number.isInteger(h.year)||h.year<2008||h.year>2026)return false;
  if(!Number.isInteger(h.played)||h.played<0||h.played>14)return false;
  const seen=new Set(),counts={wins:0,losses:0,ties:0,noResults:0};
  for(const r of a.records){
   if(!Number.isInteger(r.round)||r.round<1||r.round>h.played||seen.has(r.round)||![r.home?.abbr,r.away?.abbr].includes(a.club)||![r.home?.abbr,r.away?.abbr].every(c=>clubCodes.includes(c)))return false;
   if(!validNativeRainResult(r,{home:r.home,away:r.away,round:r.round},h.year,ids,deps))return false;
   seen.add(r.round);
   const key=r.status==='tie'?'ties':r.status==='noResult'?'noResults':r.winner?.abbr===a.club?'wins':'losses';
   counts[key]++;
  }
  return Object.entries(counts).every(([k,n])=>Number.isInteger(h[k]??0)&&(h[k]??0)>=n);
 }catch{return false;}
}
function readArchivedRainResult(history,year,round,clubCodes,ids,deps){
 const h=history.find(x=>x.year===year);
 if(!h||!validRainArchive(h,clubCodes,ids,deps))return null;
 const r=h.rainArchive?.records.find(x=>x.round===round);
 return r?readNativeRainResult(r,{home:r.home,away:r.away,round:r.round},year,ids,deps):null;
}
function patchRainArchive(source){
 const a='d.history.push(record);d.archivedYears[y]=true;';
 if(source.split(a).length!==2)throw Error('Native archive anchor changed');
 return source.replace(a,"const rainArchive=window.GCC8_NATIVE_RAIN.archiveRainResults(state);if(rainArchive)record.rainArchive=rainArchive;"+a);
}
function patchRainArchiveValidator(source){
 const a="  for(const h of d.history){";
 if(source.split(a).length!==2)throw Error('Native archive validation anchor changed');
 return source.replace(a,a+"\n   if(!window.GCC8_NATIVE_RAIN.validRainArchive(h,clubs,ids))return false;");
}


function validRainPlayback(m,s,ids,deps){
 try{
  if(!m||Object.keys(m).sort().join('|')!=='count|preMatch|presentationVersion|reference|returnView|running|speedIndex|year'||m.presentationVersion!==4||m.year!==s.year||m.preMatch!==false||m.returnView!=='result'||typeof m.running!=='boolean'||!Number.isInteger(m.speedIndex)||m.speedIndex<0||m.speedIndex>2||!Number.isInteger(m.count)||m.count<0||!m.reference||Object.keys(m.reference).sort().join('|')!=='round|type'||m.reference.type!=='regular'||!Number.isInteger(m.reference.round))return false;
  const matches=s.results.filter(r=>r.round===m.reference.round);
  if(matches.length!==1||!validCurrentRainResult(matches[0],s,ids,deps))return false;
  const r=matches[0],fixture=s.fullSchedule[r.round-1].find(f=>[f.home.abbr,f.away.abbr].includes(s.userClub.abbr));
  const {rainFrames}=require('./rain-broadcast.cjs');
  return m.count<rainFrames(r,fixture,s.year,ids,deps).length;
 }catch{return false;}
}
function patchRainPlaybackValidator(source){
 const a='const m=d.v8Match;if(m&&(';
 if(source.split(a).length!==2)throw Error('Native playback anchor changed');
 source=source.replace(a,"const m=d.v8Match;if(m?.presentationVersion===4){if(!window.GCC8_NATIVE_RAIN.validRainPlayback(m,s,ids))return false;}else if(m&&(");
 const b="if(m?.presentationVersion!=null&&![2,3].includes(m.presentationVersion))return false;";
 if(source.split(b).length!==2)throw Error('Native playback version anchor changed');
 return source.replace(b,"if(m?.presentationVersion!=null&&![2,3,4].includes(m.presentationVersion))return false;");
}

module.exports={validRainPlayback,patchRainPlaybackValidator,archiveRainResults,validRainArchive,readArchivedRainResult,patchRainArchive,patchRainArchiveValidator,isRain,createNativeRainResult,validNativeRainResult,validCurrentRainResult,readNativeRainResult,patchNativeValidator};

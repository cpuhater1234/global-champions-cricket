// Closed CommonJS module registry. Reserve-day hashing is deliberately
// unavailable in this shadow-only path; normal deterministic replay needs no crypto.
const cache=Object.create(null);
function require(name){
 if(name==='node:crypto')return {createHash(){throw Error('Reserve-day hashing unavailable in shadow mode');}};
 if(cache[name])return cache[name].exports;
 if(!Object.hasOwn(factories,name))throw Error('Unknown rain module '+name);
 const m=cache[name]={exports:{}};factories[name](m,m.exports,require);return m.exports;
}
const {extractNativePreparation}=require('./native-innings-preparation.cjs');
const {createFormStager}=require('./native-rain-form.cjs');
const {stageLeagueFixture,commitLeagueFixture}=require('./league-rain-career.cjs');
const nativeSave=require('./native-rain-save-bridge.cjs');
const {validNativeRainResult}=nativeSave;
const {planMidMatch}=require('./midmatch-weather.cjs');
const {adjudicateDL}=require('./standard-dl-adjudication.cjs');
const {rainPresentation}=require('./rain-presentation.cjs');
const {rainFrames,broadcastData}=require('./rain-broadcast.cjs');
let lastPreview=null;
// Preview ownership is tied to the real completed user result, never round number alone.
const resultPreviews=new WeakMap();
const committedViews=new WeakMap();
const bind=extractNativePreparation(resolvedNative);
const slice=(a,b)=>{const i=archivedNative.indexOf(a),j=archivedNative.indexOf(b,i+1);if(i<0||j<=i)throw Error('Missing native statistics anchor');return archivedNative.slice(i,j);};
let stats=slice('function emptyPlayerStat()','function matchBattingOrder(')+slice('function recordMatchStats(','function playerImpact(');
const replace=(x,a,b)=>{if(x.split(a).length!==2)throw Error('Native statistics anchor changed');return x.replace(a,b);};
stats=replace(stats,'function recordMatchStats(club, battingRows, bowlingRows) {','function recordMatchStats(club, battingRows, bowlingRows, participation=null) {\n    const participants=participation===null?clubXI(club):window.GCC8_PARTICIPATION.participants(participation,battingRows,bowlingRows);');
stats=replace(stats,'clubXI(club).forEach(p => {','participants.forEach(p => {');
const record=new Function('state','window','club','bat','bowl','context',stats+'\nrecordMatchStats(club,bat,bowl,context);');
const summary={probed:0,exceptional:0,legacy:0,failures:0,lastError:null,lastOutcome:null,cpuCommitted:0,cpuLegacy:0,userCommitted:0,userLegacy:0};
window.GCC8_RAIN_SHADOW=Object.freeze({
 bind,planMidMatch,createFormStager:args=>createFormStager(archivedNative,args),
 dependencies:(w,R)=>({engine:w.GCC8_DELIVERY,R,ladder:w.GCC8_MATCH_OUTCOME,participation:w.GCC8_PARTICIPATION,adjudicateDL,resourceId:'icc-standard-2013-14-candidate-v1',provider:{g50:245,lookup:(b,w)=>w===10?0:rows[b][w]}}),
 recordStats:(stats,c,bat,bowl,x)=>record({playerSeasonStats:stats},window,c,bat,bowl,x),
 probe(args){
  summary.probed++;
  try{
   const x=stageLeagueFixture(args);
   summary[x.mode]++;
   summary.lastOutcome=x.mode==='exceptional'?x.record.status:null;
   if(x.mode==='exceptional'){
    const ids=new Set(Object.values(x.record.rainRecord.namedXI).flat().map(p=>p.id));
    lastPreview={result:rainPresentation(x.record,args.fixture,args.state.year,ids,args.deps),frames:rainFrames(x.record,args.fixture,args.state.year,ids,args.deps).map(broadcastData)};
    return JSON.parse(JSON.stringify(lastPreview));
   }
  }catch(e){summary.failures++;summary.lastError=String(e?.message||e);}
 },
 // Only non-user league fixtures can commit in the explicit pilot build.
 playCPU(args,byId){
  const {state,fixture,deps}=args;
  if(!state.userClub?.abbr||[fixture.home.abbr,fixture.away.abbr].includes(state.userClub.abbr))throw Error('CPU pilot cannot commit user fixtures');
  const x=stageLeagueFixture(args);
  if(x.mode==='legacy'){summary.cpuLegacy++;return null;}
  const ids=new Set(Object.values(x.record.rainRecord.namedXI).flat().map(p=>p.id));
  if(!validNativeRainResult({...x.record,toss:x.toss},fixture,state.year,ids,deps))throw Error('CPU pilot invalid staged result');
  // No legacy fallback after this point: an already committed fixture must
  // never be simulated a second time.
  const r=commitLeagueFixture(state,x,byId);
  summary.cpuCommitted++;
  return r;
 },
 // Explicit user pilot; validate the result and all playback frames before writing.
 playUser(args,byId){
  const {state,fixture,deps}=args;
  if(!state.userClub?.abbr||![fixture.home.abbr,fixture.away.abbr].includes(state.userClub.abbr))throw Error('User pilot requires user fixture');
  const x=stageLeagueFixture(args);
  if(x.mode==='legacy'){summary.userLegacy++;return null;}
  const record={...x.record,toss:x.toss};
  const ids=new Set(state.pool.map(p=>p.id));
  if(!validNativeRainResult(record,fixture,state.year,ids,deps))throw Error('User pilot invalid staged result');
  const result=rainPresentation(record,fixture,state.year,ids,deps),frames=rainFrames(record,fixture,state.year,ids,deps).map(broadcastData);
  if(!result.sides.some(s=>s.played)||!frames.length||!frames.at(-1).outcome)throw Error('User pilot missing terminal presentation');
  const committed=commitLeagueFixture(state,x,byId);
  summary.userCommitted++;
  return committed;
 },
 // This reader is for committed records only, not hypothetical previews.
 committedView(r,state,R){
  if(r?.kind!=='rainMatchV1'||!state.results.includes(r))throw Error('Not a committed rain result');
  const fixture=state.fullSchedule[r.round-1]?.find(f=>[f.home.abbr,f.away.abbr].includes(state.userClub?.abbr));
  const deps=this.dependencies(window,R),ids=new Set(state.pool.map(p=>p.id));
  const cached=committedViews.get(r);
  if(cached?.year===state.year&&cached.state===state)return cached.view;
  if(!validNativeRainResult(r,fixture,state.year,ids,deps))throw Error('Invalid committed rain result');
  const view={result:rainPresentation(r,fixture,state.year,ids,deps),frames:rainFrames(r,fixture,state.year,ids,deps).map(broadcastData)};
  // Views are never written into the career or save.
  committedViews.set(r,{year:state.year,state,view});
  return view;
 },
 diagnostics:()=>({...summary}),
 rememberUserResult(result,preview){if(result&&preview)resultPreviews.set(result,JSON.parse(JSON.stringify(preview)));},
 hasPreview:result=>!!result&&resultPreviews.has(result),
 previewFor:result=>result&&resultPreviews.has(result)?JSON.parse(JSON.stringify(resultPreviews.get(result))):null,
 // Explicit developer-only preview of the last hypothetical result. Never read by live playback.
 preview:()=>lastPreview===null?null:JSON.parse(JSON.stringify(lastPreview))
});

window.GCC8_NATIVE_RAIN=Object.freeze({
 isRain:nativeSave.isRain,
 validCurrentRainResult:(r,s,ids)=>nativeSave.validCurrentRainResult(r,s,ids,window.GCC8_RAIN_SHADOW.dependencies(window,null)),
 validRainPlayback:(m,s,ids)=>nativeSave.validRainPlayback(m,s,ids,window.GCC8_RAIN_SHADOW.dependencies(window,null)),
 validRainArchive:(h,clubs,ids)=>nativeSave.validRainArchive(h,clubs,ids,window.GCC8_RAIN_SHADOW.dependencies(window,null)),
 archiveRainResults:s=>nativeSave.archiveRainResults(s,window.GCC8_RAIN_SHADOW.dependencies(window,null))
});

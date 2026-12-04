'use strict';
// Staged league match orchestration. Caller owns toss, fixtures, career commit,
// engine input snapshots and release authorization. Never mutates career state.
const {run}=require('./reserve-day-checkpoint.cjs');
const {prepare}=require('./innings-preparation.cjs');
const {createChaseAdapter}=require('./standard-dl-chase.cjs');
const {stageRainMatch}=require('./rain-match-transaction.cjs');
const {createNativeRainResult,validNativeRainResult}=require('./native-rain-save-bridge.cjs');
const {rainPresentation}=require('./rain-presentation.cjs');
const {rainFrames}=require('./rain-broadcast.cjs');
const {planMidMatch,validPlan}=require('./midmatch-weather.cjs');
const ok=(v,m)=>{if(!v)throw Error(m)};
const clone=x=>JSON.parse(JSON.stringify(x));
const equal=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
const affected=i=>i?.rain?.stopped===true||i?.rain?.events?.some(e=>e.action==='reduce');
function orchestrate({state,fixture,year,firstInputs,secondInputs,cricketSeed,weatherRequest,deps,recordStats,planOverride,prepareInnings}){
 ok(Number.isSafeInteger(cricketSeed)&&cricketSeed>=0&&cricketSeed<=0xffffffff,'Invalid cricket RNG');
 ok(weatherRequest.year===year&&weatherRequest.round===fixture.round&&weatherRequest.home.abbr===fixture.home.abbr&&weatherRequest.away.abbr===fixture.away.abbr,'Weather fixture mismatch');
 const a=firstInputs.batClub.abbr,b=secondInputs.batClub.abbr;
 ok(a!==b&&[fixture.home.abbr,fixture.away.abbr].includes(a)&&[fixture.home.abbr,fixture.away.abbr].includes(b)&&firstInputs.bowlClub.abbr===b&&secondInputs.bowlClub.abbr===a,'Invalid batting order');
 ok([firstInputs,secondInputs].every(i=>i.context?.inningsOvers===20&&!i.context.rainEvents&&!Object.hasOwn(i,'random')&&!Object.hasOwn(i,'R')),'Expected original 20-over inputs');
 const namedXI={[a]:firstInputs.order,[b]:secondInputs.order};
 ok([firstInputs,secondInputs].every(i=>i.order.length===11&&i.bowlers.length===11&&equal(i.bowlers.map(p=>p.id).sort((a,b)=>a-b),namedXI[i.bowlClub.abbr].map(p=>p.id).sort((a,b)=>a-b))),'Inconsistent match XIs');
 const plan=planOverride===undefined?planMidMatch(weatherRequest):clone(planOverride);
 ok(validPlan(plan),'Invalid weather plan');
 if(plan===null)return {mode:'legacy',reason:'noNewWeather',requiresCareerCommit:false};
 const {engine,R,adjudicateDL,provider}=deps;
 const preparedFirst=prepare({inputs:firstInputs,seed:cricketSeed,inningsNumber:1,prepareInnings});
 const first=run(engine,R,preparedFirst.inputs,preparedFirst.seed,plan.innings===1?plan.events:[]);
 const adapter=createChaseAdapter(run,adjudicateDL);
 const initialSecond=first.innings.allocatedOvers??20;
 // A terminal first-innings stoppage means the match has been abandoned,
 // rather than inventing a later chase. For an actual resumed reduction,
 // the chase starts with the final first-innings allocation.
 let second=null,finalReduction=null,finalRng=first.rng,draws=preparedFirst.draws+first.draws;
 if(!first.innings.rain?.stopped){
  const inputs={...secondInputs,context:{...secondInputs.context,inningsOvers:initialSecond}};
  const result=adapter.simulate({engine,R,provider,first:adapter.record(first.innings,120),inputs,seed:first.rng,schedule:plan.innings===2?plan.events:[],prepareInnings});
  second=result.innings;finalRng=result.rng??first.rng;draws+=result.draws??0;
  if(result.termination==='targetReachedAtReduction'){
   const e=result.boundaries.at(-1);finalReduction={balls:e.atBall,wickets:e.wickets,runs:e.total,newLimit:e.overs*6};
  }
 }
 if(!affected(first.innings)&&!affected(second))return {mode:'legacy',reason:'noConsequentialInterruptionReached',requiresCareerCommit:false};
 const input={year,fixture:{round:fixture.round,home:fixture.home.abbr,away:fixture.away.abbr,firstClub:a},namedXI,first:first.innings,second,firstLimit:120,secondLimit:initialSecond*6,finalReduction};
 const staged=stageRainMatch({...input,state,...deps,recordStats});
 const record=createNativeRainResult(input,fixture,deps);
 const ids=new Set(Object.values(namedXI).flat().map(p=>p.id));
 ok(validNativeRainResult(record,fixture,year,ids,deps)&&equal(record.rainRecord.outcome,staged.outcome),'Accounting and save result disagree');
 const presentation=rainPresentation(record,fixture,year,ids,deps),frames=rainFrames(record,fixture,year,ids,deps);
 ok(frames.at(-1)?.outcome===staged.outcome.status,'Broadcast outcome mismatch');
 return {mode:'exceptional',plan,record,patch:staged.patch,fixtureKey:staged.fixtureKey,presentation,frames,finalRng,draws,requiresCareerCommit:true};
}
module.exports={orchestrate};

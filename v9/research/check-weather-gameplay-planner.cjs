'use strict';
const assert=require('node:assert/strict');
const {venues}=require('./venue-climate-reference.json');
const profiles=require('./weather-gameplay-profiles.json');
const {createWeatherPlanner}=require('./weather-gameplay-planner.cjs');
function runTests(profiles,venues,createWeatherPlanner,assert){
 const weather=createWeatherPlanner(profiles,venues);
 const totals={none:0,preTossNoResult:0,preTossShortened:0,preTossDelay:0,inPlayDelay:0};
 const clubs={},forecastOutcomes=new Map();
 let samples=0,finals=0;
 for(const v of venues){
  clubs[v.club]={samples:0,disruptions:0,washouts:0};
  for(let seed=1;seed<=1200;seed++){
   const x={seed,year:2008+seed%19,round:1+seed%14,home:v.club,away:venues.find(t=>t.club!==v.club).club};
   const a=weather.plan(x),b=weather.plan(x);
   assert(JSON.stringify(a)===JSON.stringify(b),"Fixture weather not reproducible");
   assert(!("privateEvent" in a.forecast)&&!("minutes" in a.forecast)&&!("oversPerSide" in a.forecast),"Forecast exposes event");
   assert(a.forecast.source==="simulated","Forecast provenance");
   const k=a.privateEvent.kind;totals[k]++;samples++;clubs[v.club].samples++;
   if(k!=="none")clubs[v.club].disruptions++;
   if(k==="preTossNoResult")clubs[v.club].washouts++;
   if(v.roofProtected){assert(k==="none"&&a.forecast.roofProtected&&!Object.hasOwn(a.forecast,"temperatureC"),"Roof protection failed");}
   else{
    assert(a.forecast.temperatureC>=12&&a.forecast.temperatureC<=40&&a.forecast.humidityPct>=0&&a.forecast.humidityPct<=100&&a.forecast.windKmh>=0&&a.forecast.windKmh<=32,"Weather metric outside plausible range");
    const f=a.forecast.disruptionRisk;if(!forecastOutcomes.has(f))forecastOutcomes.set(f,{dry:0,wet:0});forecastOutcomes.get(f)[k==="none"?"dry":"wet"]++;
   }
   if(k==="preTossShortened")assert(a.privateEvent.oversPerSide>=5&&a.privateEvent.oversPerSide<20,"Invalid shortened allocation");
   if(k==="inPlayDelay")assert(a.privateEvent.atBall>=6&&a.privateEvent.atBall<=90&&a.privateEvent.oversPerSide===20,"Invalid in-play delay");
   if(k==="preTossNoResult")assert(a.privateEvent.oversPerSide===0,"Washout simulated as play");
   for(const stage of ["semiFinal","grandFinal"])for(const day of [1,2]){
    const f=weather.plan({...x,stage,day});finals++;
    assert(f.minimumOvers===10,"Finals threshold");
    if(f.privateEvent.kind==="preTossShortened")assert(f.privateEvent.oversPerSide>=10,"Invalid finals allocation");
    if(v.roofProtected)assert(f.privateEvent.kind==="none","Roof finals washout");
   }
  }
 }
 for(const value of forecastOutcomes.values())assert(value.dry>0&&value.wet>0,"Risk category is a certain outcome");
 for(const c of ["SCO","RR","STR"])assert(clubs[c].disruptions<clubs.LAN.disruptions,"Dry venue more disrupted than Manchester");
 assert(clubs.REN.disruptions===0,"Indoor match disrupted");
 assert(totals.preTossNoResult<samples*0.03,"Provisional washouts excessive");
 const base={seed:1,year:2008,round:1,home:"SIX",away:"STA"};
 for(const x of [{...base,day:2},{...base,home:"INVALID"},{...base,away:"SIX"},{...base,year:2027},{...base,seed:-1}]){
  let threw=false;try{weather.plan(x)}catch(e){threw=true}assert(threw,"Invalid fixture accepted");
 }
 return {fixtures:samples,finalsDayFixtures:finals,clubs:Object.keys(clubs).length,totals,disruptionPct:Math.round(10000*(samples-totals.none)/samples)/100,washoutPct:Math.round(10000*totals.preTossNoResult/samples)/100,examples:Object.fromEntries(["SCO","LAN","HEA","REN","RR"].map(c=>[c,clubs[c]])),forecastOutcomes:Object.fromEntries(forecastOutcomes)};
}
console.log(JSON.stringify(runTests(profiles,venues,createWeatherPlanner,assert),null,2));

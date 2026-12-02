'use strict';
const {venues}=require('./venue-climate-reference.json');
const profiles=require('./weather-gameplay-profiles.json');
function createWeatherPlanner(profiles,venues){
 const fail=(ok,msg)=>{if(!ok)throw Error(msg)};
 const byClub=new Map();
 for(const [key,p] of Object.entries(profiles)){
  fail(Array.isArray(p.clubs)&&Number.isFinite(p.disruption)&&p.disruption>0&&p.disruption<0.3,"Invalid profile");
  for(const name of ["temperature","humidity","wind"]){
   const bounds=p[name];fail(Array.isArray(bounds)&&bounds.length===2&&bounds.every(Number.isFinite)&&bounds[0]<=bounds[1],"Invalid profile range");
  }
  fail(p.temperature[0]>=-10&&p.temperature[1]<=48&&p.humidity[0]>=0&&p.humidity[1]<=100&&p.wind[0]>=0&&p.wind[1]<=65,"Implausible weather bounds");
  for(const club of p.clubs){fail(!byClub.has(club),"Duplicate weather club");byClub.set(club,{...p,key});}
 }
 const registry=new Map(venues.map(v=>[v.club,v]));
 fail(byClub.size===registry.size&&[...registry.keys()].every(c=>byClub.has(c)),"Incomplete venue weather coverage");
 function stream(key){
  let h=2166136261;
  for(let i=0;i<key.length;i++)h=Math.imul(h^key.charCodeAt(i),16777619)>>>0;
  return ()=>{h=(h+0x6D2B79F5)>>>0;let t=h;t=Math.imul(t^t>>>15,t|1);t^=t+Math.imul(t^t>>>7,t|61);return ((t^t>>>14)>>>0)/4294967296;};
 }
 const integer=(rng,min,max)=>min+Math.floor(rng()*(max-min+1));
 const between=(rng,bounds)=>bounds[0]+rng()*(bounds[1]-bounds[0]);
 function plan({seed,year,round,home,away,stage="league",day=1}){
  fail(Number.isSafeInteger(seed)&&seed>=0&&Number.isInteger(year)&&year>=2008&&year<=2026&&Number.isInteger(round)&&round>=1&&round<=16,"Invalid fixture identity");
  fail(registry.has(home)&&registry.has(away)&&home!==away,"Unknown fixture clubs");
  fail(["league","semiFinal","grandFinal"].includes(stage)&&(day===1||day===2)&&(stage!=="league"||day===1),"Invalid match stage or day");
  const profile=byClub.get(home),venue=registry.get(home),key=JSON.stringify(["gcc-weather-v1",seed,year,round,home,away,stage,day]);
  const publicRng=stream(key+"|forecast"),privateRng=stream(key+"|play");
  const probability=venue.roofProtected?0:Math.min(0.32,profile.disruption*(0.65+publicRng()*0.8));
  const risk=probability===0?"protected":probability<0.08?"low":probability<0.16?"moderate":"elevated";
  const temperatureC=Math.round(between(publicRng,profile.temperature));
  const humidityPct=Math.round(between(publicRng,profile.humidity)/5)*5;
  const windKmh=Math.round(between(publicRng,profile.wind));
  const windDirection=["N","NE","E","SE","S","SW","W","NW"][integer(publicRng,0,7)];
  const condition=temperatureC>=30&&humidityPct<=50?"hotDry":humidityPct>=70?"cloudy":temperatureC<=19&&humidityPct>=60?"coolDamp":"partlyCloudy";
  const forecast={source:"simulated",seasonBasis:"typical local cricket season",condition:venue.roofProtected?"roofProtected":condition,disruptionRisk:risk,roofProtected:venue.roofProtected,...(!venue.roofProtected?{temperatureC,humidityPct,windKmh,windDirection}:{})};
  const minimumOvers=stage==="league"?5:10;
  let event={kind:"none",oversPerSide:20};
  if(privateRng()<probability){
   const choice=privateRng();
   if(choice<0.10)event={kind:"preTossNoResult",oversPerSide:0};
   else if(choice<0.37)event={kind:"preTossShortened",oversPerSide:integer(privateRng,minimumOvers,19),minutes:integer(privateRng,30,100)};
   else if(choice<0.65)event={kind:"preTossDelay",oversPerSide:20,minutes:integer(privateRng,5,20)};
   else event={kind:"inPlayDelay",oversPerSide:20,innings:integer(privateRng,1,2),atBall:integer(privateRng,6,90),minutes:integer(privateRng,5,20)};
  }
  // This is a proposed scenario, not a played match result. In-play delays
  // can be unreached if an innings ends early. Actual available time and
  // competition rules must be checked by the match-level caller.
  return {forecast,privateEvent:event,fixture:{year,round,home,away,stage,day},minimumOvers};
 }
 return {plan};
}
module.exports={createWeatherPlanner,planner:createWeatherPlanner(profiles,venues)};

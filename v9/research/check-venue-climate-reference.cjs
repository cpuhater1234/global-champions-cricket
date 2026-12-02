'use strict';
const fs=require('node:fs'),vm=require('node:vm'),crypto=require('node:crypto'),assert=require('node:assert/strict');
const data=require('./venue-climate-reference.json');
const {registry}=require('./venue-climate-reference.cjs');
function verifyClimateRegistry(data,registry,actualCatalogue,assert){
 const eq=(a,b,msg)=>assert(JSON.stringify(a)===JSON.stringify(b),msg||JSON.stringify({a,b}));
 eq(registry.venues.length,36);eq(registry.stationCount,14);
 eq(registry.venues.filter(v=>v.station!==null).length,16);
 eq(registry.venues.filter(v=>v.roofProtected).map(v=>v.club),["REN"]);
 if(actualCatalogue){
  eq(actualCatalogue.length,36);eq([...actualCatalogue.map(c=>c.abbr+"|"+c.ground)].sort(),[...registry.venues.map(v=>v.club+"|"+v.ground)].sort(),"Catalogue mismatch");
 }
 const home=club=>{const v=registry.venues.find(v=>v.club===club);return {abbr:club,ground:v.ground}};
 const get=(club,utc)=>registry.reference(home(club),utc);
 const jan="2026-01-15T04:00:00Z";
 eq(get("HEA",jan).outdoorReference.temperatureC,28.5);
 eq(get("SCO",jan).outdoorReference.meanDaysRainAtLeast1mm,1.6);
 eq(get("HUR",jan).outdoorReference.temperatureC,19.5);
 eq(get("THU",jan).outdoorReference.relativeHumidityPct,53);
 eq(get("SIX",jan).outdoorReference.relativeHumidityPct,62);
 eq(get("STR",jan).outdoorReference.relativeHumidityPct,36);
 eq(get("STA",jan).outdoorReference,get("REN",jan).outdoorReference);
 eq(get("REN",jan).roofProtected,true);
 eq(get("STA",jan).roofProtected,false);
 eq(get("HEA","2026-01-31T15:00:00Z").localDate,"2026-02-01");
 eq(get("HEA","2026-01-31T15:00:00Z").outdoorReference.temperatureC,28.2);
 eq(get("SCO","2026-01-31T15:00:00Z").localDate,"2026-01-31");
 eq(get("STA","2026-01-31T13:30:00Z").localDate,"2026-02-01");
 eq(get("HEA","2026-01-31T13:30:00Z").localDate,"2026-01-31");
 eq(get("SUR","2026-07-31T23:30:00Z").localDate,"2026-08-01");
 eq(get("MI","2026-01-31T19:00:00Z").localDate,"2026-02-01");
 eq(get("MI",jan).outdoorReference.meanDailyMaximumC,31.1);eq(get("SUR",jan).coverage,"stationReference");
 eq(get("RR",jan).outdoorReference,null);eq(get("LAN",jan).coverage,"notResearched");
 eq(get("SUR",jan).outdoorReference,get("MID",jan).outdoorReference);
 eq(get("CSK","2026-11-15T04:00:00Z").outdoorReference.meanMonthlyRainfallMm,373.6);
 eq(get("MI","2026-07-15T04:00:00Z").outdoorReference.meanReportedRainyDays,22.9);
 eq(get("RCB","2026-05-15T04:00:00Z").outdoorReference.meanDailyMaximumC,33.1);
 eq(get("NOT","2026-07-15T04:00:00Z").outdoorReference.meanDaysRainAtLeast1mm,9.44);
 eq(get("SUR","2026-07-15T04:00:00Z").outdoorReference.meanWindAt10mKmh,13.3);
 assert(!("meanWindAt10mKmh" in get("GLA",jan).outdoorReference),"Unreported wind invented");
 assert(!("meanDaysRainAtLeast1mm" in get("MI",jan).outdoorReference),"Incompatible rain metric relabelled");
 let total=0,known=0,missing=0;
 for(const v of registry.venues)for(let month=1;month<=12;month++){
  const ref=get(v.club,`2026-${String(month).padStart(2,"0")}-15T04:00:00Z`);
  eq(ref.localDate.slice(5,7),String(month).padStart(2,"0"));
  if(ref.outdoorReference){eq(ref.outdoorReference.month,month);eq(ref.outdoorReference.kind,"historicalMonthlyReference");if(v.country==="AU")eq(ref.outdoorReference.observationLocalTime,"15:00");else{assert(!("temperatureC" in ref.outdoorReference)&&!("relativeHumidityPct" in ref.outdoorReference)&&!("observationLocalTime" in ref.outdoorReference),"Daily extremes or missing humidity relabelled");assert(ref.outdoorReference.meanDailyMinimumC<=ref.outdoorReference.meanDailyMaximumC,"Invalid daily range");}assert(!("forecast" in ref)&&!("rainProbability" in ref)&&!("dewRisk" in ref),"Climatology masquerades as weather forecast");known++;}
  else missing++;
  total++;
 }
 for(const [venue,instant] of [[{abbr:"SIX",ground:"wrong"},jan],[{abbr:"NEW",ground:"Unknown"},jan],[home("STA"),"2026-02-30T00:00:00Z"],[home("STA"),"2026-02-28"],[home("STA"),"2026-02-28T00:00:00+11:00"]]){
  let thrown=false;try{registry.reference(venue,instant)}catch(e){thrown=true}assert(thrown,"Invalid fixture accepted");
 }
 const poisoned=get("SCO",jan);poisoned.outdoorReference.period.afternoon="invalid";eq(get("SCO",jan).outdoorReference.period.afternoon,"1994–2011");
 eq(total,432);eq(known,192);eq(missing,240);
 return {venues:36,stations:14,stationMonthRecords:14*12,clubMonthChecks:total,knownClubMonths:known,missingClubMonths:missing,roofProtectedClubs:1,exactCatalogueChecked:!!actualCatalogue};
}
const bytes=fs.readFileSync(process.argv[2]),fingerprint=crypto.createHash('sha256').update(bytes).digest('hex');assert.equal(fingerprint,process.argv[3]);
const html=bytes.toString();const start=html.indexOf('window.GCC_DATA = {'),end=html.indexOf('\n};',start);assert(start>=0&&end>start);const ctx={window:{}};vm.createContext(ctx);vm.runInContext(html.slice(start,end+3),ctx);
const expStart=html.indexOf('window.GCC8_CLUB_EXPANSION=')+'window.GCC8_CLUB_EXPANSION='.length,expEnd=html.indexOf(';\n/* Catalogue expansion',expStart);assert(expEnd>expStart);const expansion=JSON.parse(html.slice(expStart,expEnd));const actual=[...ctx.window.GCC_DATA.clubs,...expansion.clubs];
console.log(JSON.stringify(verifyClimateRegistry(data,registry,actual,(ok,msg)=>assert(ok,msg)),null,2));

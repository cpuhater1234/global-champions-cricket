'use strict';
const data=require('./venue-climate-reference.json');
function createClimateRegistry(data){
 const requireThat=(ok,message)=>{if(!ok)throw Error(message)};
 const days=[31,29,31,30,31,30,31,31,30,31,30,31],stations=data.stations,venues=new Map();
 requireThat(data.version===2&&data.months.length===12,"Unsupported climate data");
 function row(s,key,min,max){const v=s[key];requireThat(Array.isArray(v)&&v.length===12&&v.every((n,i)=>Number.isFinite(n)&&n>=min&&n<=(Array.isArray(max)?max[i]:max)),"Invalid station row: "+s.name+" "+key);}
 for(const [id,s] of Object.entries(stations)){
  requireThat(s.name&&s.period&&s.period.rain,"Station provenance required");
  if(/^\d{6}$/.test(id)){
   requireThat(s.source.startsWith("https://www.bom.gov.au/")&&s.period.afternoon&&s.period.wind,"Australian provenance required");
   row(s,"temperature",-60,60);row(s,"humidity",0,100);row(s,"wind",0,200);
  }else{
   requireThat((id.startsWith("GB-")&&s.provider==="Met Office"&&s.source.startsWith("https://www.metoffice.gov.uk/"))||(id.startsWith("IN-")&&s.provider==="IMD"&&/^https:\/\/(mausam|city)\.imd\.gov\.in\//.test(s.source)),"International provenance required");
   requireThat(s.period.dailyExtremes,"Missing temperature observation period");
   row(s,"dailyMax",-60,60);row(s,"dailyMin",-60,60);row(s,"rainMm",0,5000);
   requireThat(s.dailyMin.every((n,i)=>n<=s.dailyMax[i]),"Daily temperature bounds reversed");
   if(s.windKnots!==undefined){requireThat(s.provider==="Met Office"&&s.period.wind,"Wind provenance required");row(s,"windKnots",0,108);}
  }
  row(s,"wetDays",0,days);
 }
 for(const v of data.venues){
  requireThat(v.club&&v.ground&&v.city&&v.country&&typeof v.roofProtected==="boolean"&&!venues.has(v.club),"Invalid or duplicate venue");
  new Intl.DateTimeFormat("en-AU",{timeZone:v.timeZone});
  requireThat(v.station===null||Object.hasOwn(stations,v.station),"Unknown station");
  requireThat(v.station===null||(v.country==="AU"?/^\d{6}$/.test(v.station):v.station.startsWith(v.country+"-")),"Station country mismatch");
  venues.set(v.club,v);
 }
 function localDateForInstant(venue,instant){
  requireThat(typeof instant==="string"&&/^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}Z$/.test(instant),"UTC fixture instant required");
  const time=new Date(instant);requireThat(!Number.isNaN(time.getTime())&&time.toISOString()===instant.replace("Z",".000Z"),"Invalid fixture instant");
  const parts=new Intl.DateTimeFormat("en-CA",{timeZone:venue.timeZone,year:"numeric",month:"2-digit",day:"2-digit"}).formatToParts(time);
  const get=type=>parts.find(p=>p.type===type).value;return `${get("year")}-${get("month")}-${get("day")}`;
 }
 function reference(home,instant){
  const venue=venues.get(home?.abbr);
  requireThat(venue&&venue.ground===home.ground,"Unknown club/ground pairing");
  const localDate=localDateForInstant(venue,instant),month=Number(localDate.slice(5,7)),i=month-1;
  const s=venue.station===null?null:stations[venue.station];
  const common=s?{kind:"historicalMonthlyReference",stationId:venue.station,station:s.name,source:s.source,period:{...s.period},month}:null;
  const outside=!s?null:venue.country==="AU"?{...common,observationLocalTime:"15:00",temperatureC:s.temperature[i],relativeHumidityPct:s.humidity[i],windKmh:s.wind[i],meanDaysRainAtLeast1mm:s.wetDays[i]}:{...common,provider:s.provider,meanDailyMaximumC:s.dailyMax[i],meanDailyMinimumC:s.dailyMin[i],meanMonthlyRainfallMm:s.rainMm[i],...(s.provider==="Met Office"?{meanDaysRainAtLeast1mm:s.wetDays[i]}:{meanReportedRainyDays:s.wetDays[i],rainyDaysDefinition:"IMD reported rainy days; not normalized to 1 mm"}),...(s.windKnots?{meanWindAt10mKnots:s.windKnots[i],meanWindAt10mKmh:Math.round(s.windKnots[i]*1.852*10)/10}:{})};
  return {club:venue.club,ground:venue.ground,city:venue.city,timeZone:venue.timeZone,localDate,roofProtected:venue.roofProtected,outdoorReference:outside,coverage:s?"stationReference":"notResearched"};
 }
 return {reference,venues:[...venues.values()].map(v=>({...v})),stationCount:Object.keys(stations).length};
}
module.exports={createClimateRegistry,registry:createClimateRegistry(data)};

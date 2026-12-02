'use strict';
const data=require('./venue-climate-reference.json');
function createClimateRegistry(data){
 const requireThat=(ok,message)=>{if(!ok)throw Error(message)};
 const days=[31,29,31,30,31,30,31,31,30,31,30,31],stations=data.stations,venues=new Map();
 requireThat(data.version===1&&data.months.length===12,"Unsupported climate data");
 for(const [id,s] of Object.entries(stations)){
  requireThat(/^\d{6}$/.test(id)&&s.source.startsWith("https://www.bom.gov.au/")&&s.name&&s.period.afternoon&&s.period.wind&&s.period.rain,"Station provenance required");
  for(const key of ["temperature","humidity","wind","wetDays"]){
   const values=s[key];requireThat(Array.isArray(values)&&values.length===12&&values.every((v,i)=>Number.isFinite(v)&&(key==="temperature"?v>=-60&&v<=60:key==="humidity"?v>=0&&v<=100:key==="wind"?v>=0&&v<=200:v>=0&&v<=days[i])),"Invalid station row: "+id+" "+key);
  }
 }
 for(const v of data.venues){
  requireThat(v.club&&v.ground&&v.city&&v.country&&typeof v.roofProtected==="boolean"&&!venues.has(v.club),"Invalid or duplicate venue");
  new Intl.DateTimeFormat("en-AU",{timeZone:v.timeZone});
  requireThat(v.station===null||Object.hasOwn(stations,v.station),"Unknown station");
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
  const outside=s?{kind:"historicalMonthlyReference",stationId:venue.station,station:s.name,source:s.source,period:{...s.period},month,observationLocalTime:"15:00",temperatureC:s.temperature[i],relativeHumidityPct:s.humidity[i],windKmh:s.wind[i],meanDaysRainAtLeast1mm:s.wetDays[i]}:null;
  return {club:venue.club,ground:venue.ground,city:venue.city,timeZone:venue.timeZone,localDate,roofProtected:venue.roofProtected,outdoorReference:outside,coverage:s?"stationReference":"notResearched"};
 }
 return {reference,venues:[...venues.values()].map(v=>({...v})),stationCount:Object.keys(stations).length};
}
module.exports={createClimateRegistry,registry:createClimateRegistry(data)};

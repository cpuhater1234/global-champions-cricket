// Exceptional fixture display adapter. Actual scores only; never use NRR par values.
window.GCC8_RAIN_SEASON=(()=>{
 const isRain=r=>r?.kind==='rainMatchV1';
 const isTie=r=>{
  if(!r||r.status==='noResult'||r.winner||r.superOver?.winner)return false;
  const total=r.homeInnings?.total;
  return r.status==='tie'||(Number.isInteger(total)&&total>=0&&total===r.awayInnings?.total&&
   r.homeInnings.balls>0&&r.awayInnings.balls>0);
 };
 const overs=b=>Math.floor(b/6)+'.'+b%6+' overs';
 function describe(r,own){
  if(!r)return null;
  const noResult=r.status==='noResult',tied=isTie(r),won=!noResult&&!tied&&r.winner?.abbr===own;
  const rr=isRain(r)?r.rainRecord:null;
  const margin=rr?.outcome?.margin;
  const marginText=margin?'by '+margin.value+' '+margin.unit.replace(/s$/,'')+(margin.value===1?'':'s'):r.marginText||'';
  const label=noResult?'No result · Rain':tied?'Tied'+(rr?' · D/L':''):(won?'Won':'Lost')+(marginText?' '+marginText:'')+(rr?.outcome?.method==='standardDL'?' · D/L':'');
  const sides=rr?[r.home,r.away].map((club,index)=>{
   const i=club.abbr===rr.fixture.firstClub?rr.first:rr.second;
   return {name:club.name,site:index?'Away':'Home',colour:club.c,score:i?(i.wickets===10?String(i.total):i.total+'/'+i.wickets):'Did not bat',overs:i?overs(i.balls):undefined};
  }):null;
  return {round:r.round,won,tied,noResult,margin:marginText,status:label,hasPlayed:!!rr?.first,sides};
 }
 return Object.freeze({isRain,isTie,describe});
})();

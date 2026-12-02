// Actual performances survive rain; only comparable full allocations inform phase comparisons.
window.GCC8_RAIN_EVIDENCE=(()=>{
 const exceptional=r=>r?.kind==='rainMatchV1';
 const preToss=r=>r?.status==='noResult'&&!exceptional(r);
 const comparable=r=>!!r&&!exceptional(r)&&r.status!=='noResult'&&!!r.homeInnings&&!!r.awayInnings&&(r.homeInnings.allocatedOvers??20)===20&&(r.awayInnings.allocatedOvers??20)===20;
 function innings(r,abbr){
  if(!exceptional(r))return r?.scorecard?.innings?.find(i=>i.club.abbr===abbr)??null;
  if(![r.home.abbr,r.away.abbr].includes(abbr))return null;
  const rr=r.rainRecord,i=rr.fixture.firstClub===abbr?rr.first:rr.second;
  return i?{...i.card,balls:i.balls,total:i.total,wickets:i.wickets,club:abbr===r.home.abbr?r.home:r.away}:null;
 }
 function management(r,own,players){
  if(preToss(r))return null;
  const opponent=r.home.abbr===own?r.away.abbr:r.home.abbr,opp=innings(r,opponent),bat=innings(r,own);
  return {oppositionBalls:exceptional(r)?0:opp?.balls??0,players:players.map(p=>({...p,bowled:opp?.bowling?.find(b=>b.player.id===p.id)?.balls??0,battingOpportunity:!exceptional(r)||!!bat?.batting?.some(b=>b.player.id===p.id&&!b.dnb&&(b.balls>0||b.runs>0||b.dismissal&&!/not out|did not bat/i.test(b.dismissal)))}))};
 }
 return Object.freeze({exceptional,preToss,comparable,innings,management});
})();

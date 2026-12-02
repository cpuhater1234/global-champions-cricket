/* GCC shortened-innings research. BBL 2024/25 fielding restriction format. */
window.GCC8_SHORTENED=(()=>{
 function rules(overs){
  if(!Number.isInteger(overs)||overs<5||overs>20)throw RangeError('Innings must be 5 to 20 overs');
  const opening=overs>=16?4:overs>=12?3:2;
  const surgeOvers=overs>=19?2:overs>=9?1:0;
  const surgeEarliest=surgeOvers?Math.max(6,Math.floor(overs/2)+1):null;
  return {overs,opening,surgeOvers,surgeEarliest,surgeLatest:surgeOvers?overs-surgeOvers+1:null,deathStart:overs-Math.max(1,Math.round(overs/4))+1,base:overs<10?2:Math.floor(overs/5),extra:overs<10?0:overs%5};
 }
 function canBowl(rule,usedBalls,ownBalls){
  if(ownBalls<rule.base*6)return true;
  return ownBalls===rule.base*6&&rule.extra>0&&usedBalls.filter(n=>n>rule.base*6).length<rule.extra;
 }
 return {rules,canBowl};
})();

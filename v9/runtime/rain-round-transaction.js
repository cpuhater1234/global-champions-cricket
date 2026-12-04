// Experimental pilot rollback: restore match-owned state if any fixture fails.
function captureRainRound(state){
 const copy=x=>JSON.parse(JSON.stringify(x));
 const fields=['seed','round','table','teamGames','playerSeasonStats','cpuXIs','pendingToss'];
 return {fields:fields.map(key=>({key,own:Object.hasOwn(state,key),value:state[key]===undefined?undefined:copy(state[key])})),
  results:state.results.slice(),
  forms:(state.pool||[]).map(p=>({p,own:Object.hasOwn(p,'form'),value:p.form}))};
}
function restoreRainRound(state,snapshot){
 for(const {key,own,value} of snapshot.fields){if(own)state[key]=value;else delete state[key];}
 state.results.splice(0,state.results.length,...snapshot.results);
 for(const {p,own,value} of snapshot.forms){if(own)p.form=value;else delete p.form;}
}

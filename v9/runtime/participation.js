/* Research-only player participation. The XI is frozen at the toss. */
window.GCC8_PARTICIPATION=(()=>{
 const require=(ok,msg)=>{if(!ok)throw Error(msg);};
 const integer=(n)=>Number.isSafeInteger(n)&&n>=0;
 function participants(context,batting,bowling){
  require(context&&typeof context.tossMade==='boolean'&&Array.isArray(context.namedXI)&&Array.isArray(batting)&&Array.isArray(bowling),'Invalid match participation');
  if(!context.tossMade){require(!context.namedXI.length&&!batting.length&&!bowling.length,'Pre-toss abandonment cannot have appearances or scorecard rows');return [];}
  const xi=context.namedXI,ids=new Set(xi.map(p=>p?.id));
  require(xi.length===11&&ids.size===11&&[...ids].every(id=>Number.isSafeInteger(id)&&id>0),'A complete named XI is required');
  for(const [rows,kind] of [[batting,'batting'],[bowling,'bowling']]){
   const seen=new Set();
   for(const row of rows){
    const id=row?.player?.id;require(ids.has(id)&&!seen.has(id),'Scorecard player outside named XI or duplicated');seen.add(id);
    const fields=kind==='batting'?['runs','balls','fours','sixes']:['runs','balls','wickets'];
    require(fields.every(k=>integer(row[k])),'Invalid player statistics');
    if(kind==='batting')require(typeof row.dnb==='boolean'&&typeof row.dismissal==='string'&&(row.dnb?row.dismissal==='did not bat'&&fields.every(k=>row[k]===0):row.dismissal!=='did not bat'&&row.dismissal.length>0),'Invalid batting participation');
   }
  }
  // A real batting card contains the whole named XI, including DNB rows.
  require(!batting.length||batting.length===11,'Incomplete batting card');
  return xi;
 }
 return {participants};
})();

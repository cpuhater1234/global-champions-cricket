'use strict';
// Research foundation; integer tenths of one percent of a 50-over innings.
// Caller supplies verified resources; Standard Edition is not professional DLS.
function integer(n,min,max,label){if(!Number.isSafeInteger(n)||n<min||n>max)throw RangeError(label);return n;}
function resource(lookup,balls,wickets){integer(balls,0,120,'balls remaining');integer(wickets,0,10,'wickets');if(!balls||wickets===10)return 0;return integer(lookup(balls,wickets),0,1000,'resource lookup value');}
function beginInnings(lookup,limit){integer(limit,30,120,'initial ball allocation');return {initialLimit:limit,limit,resource:resource(lookup,limit,0),interruptions:[]};}
function interrupt(lookup,ledger,balls,wickets,newLimit){
  integer(balls,0,ledger.limit,'legal balls bowled');integer(wickets,0,9,'wickets');integer(newLimit,balls,ledger.limit,'revised allocation');
  const last=ledger.interruptions.at(-1);if(last&&(balls<last.balls||wickets<last.wickets||last.newLimit===last.balls))throw Error('Invalid interruption sequence');
  const lost=resource(lookup,ledger.limit-balls,wickets)-resource(lookup,newLimit-balls,wickets);
  if(lost<0||lost>ledger.resource)throw Error('Inconsistent resource table');
  return {...ledger,limit:newLimit,resource:ledger.resource-lost,interruptions:[...ledger.interruptions,{balls,wickets,oldLimit:ledger.limit,newLimit,lost}]};
}
function standardTarget(score,r1,r2,g50){integer(score,0,10000,'first innings runs');integer(r1,1,1000,'first innings resources');integer(r2,0,1000,'second innings resources');integer(g50,1,10000,'G50');return 1+(r2<=r1?Math.floor(score*r2/r1):score+Math.floor((r2-r1)*g50/1000));}
function result({first,second,target,terminated=false,minimumBalls=30,revised=false}){
  integer(minimumBalls,30,120,'minimum balls');integer(target,1,10001,'target');
  if(!first||!second)return {kind:'noResult',winner:null};
  for(const x of [first,second]){integer(x.runs,0,10000,'runs');integer(x.limit,0,120,'allocation');integer(x.balls,0,x.limit,'balls');integer(x.wickets,0,10,'wickets');}
  const won=second.runs>=target,firstComplete=first.balls===first.limit||first.wickets===10,firstEligible=first.balls>=minimumBalls||first.wickets===10,secondEligible=second.balls>=minimumBalls||second.wickets===10||(!terminated&&won);
  // Above a newly calculated par is not an early completed chase.
  if(!firstComplete)return {kind:terminated?'noResult':'inProgress',winner:null};
  if(!firstEligible||!secondEligible)return {kind:terminated?'noResult':'inProgress',winner:null};
  if(!won&&!terminated&&second.wickets!==10&&second.balls<second.limit)return {kind:'inProgress',winner:null};
  if(terminated&&!revised)throw Error('Rain termination requires a verified par score');
  const par=target-1,difference=second.runs-par;
  if(difference===0)return {kind:'tie',winner:null,par,method:revised?'standardDL':null};
  const chase=difference>0;
  return {kind:'win',winner:chase?'second':'first',par,margin:terminated&&revised?Math.abs(difference):chase?10-second.wickets:Math.abs(difference),marginUnit:terminated&&revised?'runs':chase?'wickets':'runs',method:revised?'standardDL':null};
}
function nrrContribution(first,second,outcome,{terminated=false,revised=false,target}={}){
  if(!['win','tie'].includes(outcome.kind))return null;
  const normal=x=>({runs:x.runs,balls:x.wickets===10?x.limit:x.balls});
  const a=revised?{runs:integer(target,1,10001,'target')-1,balls:terminated?second.balls:second.limit}:normal(first);
  const b=terminated&&revised?{runs:second.runs,balls:second.balls}:normal(second);
  return {first:a,second:b};
}
function leaguePoints(outcome,winPoints=2){integer(winPoints,2,100,'win points');if(winPoints%2)throw Error('Win points must split evenly');if(outcome.kind==='win'){if(!['first','second'].includes(outcome.winner))throw Error('Invalid winner');return outcome.winner==='first'?[winPoints,0]:[0,winPoints];}if(['tie','noResult'].includes(outcome.kind))return [winPoints/2,winPoints/2];throw Error('Match has not finished');}
function maximumBowlerOvers(overs){integer(overs,5,20,'overs');return overs<10?2:Math.ceil(overs/5);}
module.exports={resource,beginInnings,interrupt,standardTarget,result,nrrContribution,leaguePoints,maximumBowlerOvers};

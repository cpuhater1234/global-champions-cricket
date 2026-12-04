'use strict';
// Research-only pure match adjudication. Not wired into careers.
// Uses externally supplied Standard Edition provider; never claims professional DLS.
function adjudicateDL(provider,input){
  const {lookup,g50}=provider;
  const {first,second,minimumBalls=30}=input;
  const ok=(condition,message)=>{if(!condition)throw Error(message);};
  const int=(n,min,max)=>Number.isSafeInteger(n)&&n>=min&&n<=max;
  ok(typeof lookup==='function'&&int(g50,1,10000),'Invalid resource provider');
  ok(int(minimumBalls,30,120),'Invalid minimum allocation');
  const resource=(balls,wickets)=>{const v=lookup(balls,wickets);ok(int(v,0,1000),'Invalid resource value');return v;};
  function ledger(i){
    ok(i&&int(i.initialLimit,minimumBalls,120)&&i.initialLimit%6===0&&int(i.balls,0,i.initialLimit)&&int(i.wickets,0,10)&&int(i.runs,0,10000)&&typeof i.stopped==='boolean'&&Array.isArray(i.reductions),'Invalid innings');
    let limit=i.initialLimit,available=resource(limit,0),previousBalls=0,previousWickets=0,previousRuns=0;
    const history=[];
    for(const e of i.reductions){
      ok(e&&int(e.balls,previousBalls,i.balls)&&int(e.wickets,previousWickets,Math.min(i.wickets,9))&&int(e.runs,previousRuns,i.runs)&&int(e.newLimit,Math.max(minimumBalls,e.balls),limit-1)&&e.newLimit%6===0&&e.balls<e.newLimit,'Invalid reduction');
      const lost=resource(limit-e.balls,e.wickets)-resource(e.newLimit-e.balls,e.wickets);
      ok(int(lost,0,available),'Invalid resource loss');
      history.push({...e,oldLimit:limit,lost,available:available-lost});
      available-=lost;limit=e.newLimit;previousBalls=e.balls;previousWickets=e.wickets;previousRuns=e.runs;
    }
    ok(i.balls<=limit,'Innings exceeded revised allocation');
    ok(!i.stopped||i.balls<limit&&i.wickets<10,'Natural completion cannot also be a rain stop');
    const remaining=resource(limit-i.balls,i.wickets);
    ok(remaining<=available,'Remaining resources exceed available resources');
    return {limit,available,remaining,history};
  }
  const noResult=reason=>({status:'noResult',winner:null,method:null,margin:null,nrr:null,reason});
  const a=ledger(first);
  if(first.stopped&&first.balls<minimumBalls)return noResult('First innings below minimum');
  ok(first.stopped||first.balls===a.limit||first.wickets===10,'First innings incomplete');
  const r1=a.available-(first.stopped?a.remaining:0);
  if(!second)return noResult('Second innings not started');
  const b=ledger(second);
  ok(r1>0,'No first-innings resources');
  const targetFor=r2=>1+(r2<=r1?Math.floor(first.runs*r2/r1):first.runs+Math.floor((r2-r1)*g50/1000));
  // A chase that had already reached its established target is complete;
  // an abandonment comparison cannot retrospectively change it.
  const establishedTarget=targetFor(b.available);
  for(const e of b.history){
    const before=e.available+e.lost;
    ok(e.runs<targetFor(before),'Reduction after chase was already won');
    if(e.runs>=targetFor(e.available))ok(e.balls===second.balls&&e.wickets===second.wickets&&e.runs===second.runs&&!second.stopped,'Play continued after revised target achieved');
  }
  const reached=second.runs>=establishedTarget;
  const rainStop=second.stopped&&!reached;
  if(rainStop&&second.balls<minimumBalls)return noResult('Second innings below minimum');
  if(!rainStop&&!reached&&second.balls!==b.limit&&second.wickets!==10)return {status:'inProgress',target:establishedTarget,par:establishedTarget-1,firstResources:r1,secondResources:b.available};
  const r2=b.available-(rainStop?b.remaining:0),target=targetFor(r2),par=target-1;
  const revised=first.stopped||a.history.length>0||b.history.length>0||first.initialLimit!==second.initialLimit||rainStop;
  const difference=second.runs-par,winner=difference===0?null:difference>0?'second':'first';
  const margin=winner===null?null:rainStop||winner==='first'?{value:Math.abs(difference),unit:'runs'}:{value:10-second.wickets,unit:'wickets'};
  const actual=x=>({runs:x.runs,balls:x.wickets===10?x.limit:x.balls});
  const nrr={first:revised?{runs:par,balls:rainStop?second.balls:b.limit}:actual({...first,limit:a.limit}),second:rainStop?{runs:second.runs,balls:second.balls}:actual({...second,limit:b.limit})};
  ok(nrr.first.balls>0&&nrr.second.balls>0,'Zero-ball NRR requires explicit competition policy');
  ok(!margin||margin.value>0,'Invalid margin');
  return {status:winner?'win':'tie',winner,method:revised?'standardDL':null,margin,nrr,target,par,firstResources:r1,secondResources:r2,rainStop,firstLedger:a,secondLedger:b};
}
module.exports={adjudicateDL};

'use strict';
// Research-only bridge to the compiled GCC delivery engine. Deterministic
// prefix replay computes the target from actual deliveries; not a live career caller.
const {run}=require('./reserve-day-checkpoint.cjs');
const {prepare}=require('./innings-preparation.cjs');
const {adjudicateDL}=require('./standard-dl-adjudication.cjs');
function createChaseAdapter(run, adjudicateDL) {
  const ensure=(ok,msg)=>{if(!ok)throw Error(msg);};
  const equal=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
  const integer=(n,min,max)=>Number.isSafeInteger(n)&&n>=min&&n<=max;
  function record(i,initialLimit){
    return {runs:i.total,balls:i.balls,wickets:i.wickets,initialLimit,
      stopped:!!i.rain?.stopped,
      reductions:(i.rain?.events||[]).filter(e=>e.action==='reduce').map(e=>({
        balls:e.atBall,wickets:e.wickets,runs:e.total,newLimit:e.newOvers*6
      }))};
  }
  function simulate({engine,R,provider,first,inputs,seed,schedule=[],prepareInnings}){
    ensure(integer(seed,0,0xffffffff),'Invalid replay seed');
    ensure(inputs&&typeof inputs==='object'&&!('random' in inputs)&&!('R' in inputs)&&!inputs.context?.rainEvents,'Invalid chase inputs');
    const initialLimit=(inputs.context?.inningsOvers??20)*6;
    ensure(integer(initialLimit,30,120)&&initialLimit%6===0,'Invalid chase allocation');
    ensure(Array.isArray(schedule),'Invalid rain schedule');
    let last=-1,limit=initialLimit,terminal=false;
    for(const e of schedule){
      ensure(e&&integer(e.atBall,0,limit-1)&&e.atBall>last&&!terminal&&integer(e.minutes,1,1440)&&['resume','reduce','stop'].includes(e.action)&&!Object.hasOwn(e,'target'),'Invalid rain schedule event');
      if(e.action==='reduce'){
        ensure(integer(e.overs,5,20)&&e.overs*6<limit&&e.overs*6>e.atBall,'Invalid revised allocation');
        limit=e.overs*6;
      }else ensure(!Object.hasOwn(e,'overs'),'Only reductions can change allocation');
      last=e.atBall;terminal=e.action==='stop';
    }
    const empty={runs:0,balls:0,wickets:0,initialLimit,stopped:false,reductions:[]};
    const start=adjudicateDL(provider,{first,second:empty});
    if(start.status==='noResult')return {outcome:start,innings:null,boundaries:[],termination:'beforeChase'};
    ensure(start.status==='inProgress','Unexpected initial chase status');
    const prepared=prepare({inputs:{...inputs,context:{...inputs.context,chasing:true,target:start.target}},seed,inningsNumber:2,first,prepareInnings});
    const args=prepared.inputs;
    seed=prepared.seed;
    const events=[],boundaries=[];
    function verifyReplay(result){
      for(const b of boundaries){
        const actual=result.innings.rain?.events?.find(e=>e.atBall===b.atBall);
        ensure(actual&&actual.after===b.after&&actual.total===b.total&&actual.wickets===b.wickets,'Rain boundary did not reproduce');
        ensure(equal(result.innings.deliveries.slice(0,b.after),b.prefix),'Previously played deliveries changed');
        if(b.action==='reduce')ensure(actual.newTarget===b.target&&actual.newOvers===b.overs,'Revised target or allocation did not reproduce');
      }
    }
    const publicBoundaries=()=>boundaries.map(({prefix,...b})=>b);
    function finish(result){
      verifyReplay(result);
      const outcome=adjudicateDL(provider,{first,second:record(result.innings,initialLimit)});
      return {...result,draws:result.draws+prepared.draws,outcome,boundaries:publicBoundaries(),termination:result.innings.rain?.stopped?'rainStop':'engineCompletion'};
    }
    for(const e of schedule){
      // Reconstruct the exact actual score at this legal-ball boundary.
      const probe=run(engine,R,args,seed,[...events,{atBall:e.atBall,minutes:e.minutes,action:'stop'}]);
      verifyReplay(probe);
      const i=probe.innings;
      if(!i.rain?.stopped)return finish(probe); // Match finished before interruption.
      ensure(i.balls===e.atBall,'Probe stopped at wrong ball');
      if(e.action==='stop')return finish(probe);
      const snapshot={atBall:e.atBall,after:i.deliveries.length,total:i.total,wickets:i.wickets,action:e.action,prefix:i.deliveries};
      if(e.action==='resume'){
        events.push({...e});boundaries.push(snapshot);continue;
      }
      const current=record(i,initialLimit);
      current.stopped=false;
      current.reductions.push({balls:i.balls,wickets:i.wickets,runs:i.total,newLimit:e.overs*6});
      const revised=adjudicateDL(provider,{first,second:current});
      ensure(integer(revised.target,1,10001),'Revised target unavailable');
      snapshot.target=revised.target;snapshot.overs=e.overs;
      boundaries.push(snapshot);
      if(revised.status==='win'){
        // No replay past a target already reached. Preserve the raw stopped
        // scorebook; the match-level consumer must commit the revised outcome.
        return {...probe,draws:probe.draws+prepared.draws,outcome:revised,boundaries:publicBoundaries(),termination:'targetReachedAtReduction',requiresMatchLevelCommit:true};
      }
      ensure(revised.status==='inProgress','Unexpected result at reduction');
      events.push({...e,target:revised.target});
    }
    return finish(run(engine,R,args,seed,events));
  }
  return {simulate,record};
}
module.exports={...createChaseAdapter(run,adjudicateDL),createChaseAdapter};

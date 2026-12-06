'use strict';
// Research adapter: deterministic replay-backed innings checkpoint, not a career save.
const crypto=require('node:crypto');
const clone=x=>JSON.parse(JSON.stringify(x));
const digest=x=>crypto.createHash('sha256').update(JSON.stringify(x)).digest('hex');
const requireThat=(ok,message)=>{if(!ok)throw Error(message);};
function run(engine,R,inputs,seed,events){
  let rng=seed,draws=0;
  const random=()=>{draws++;rng=(Math.imul(rng,1664525)+1013904223)>>>0;return rng/4294967296;};
  const args=clone(inputs);
  const innings=clone(engine.play({...args,context:{...args.context,rainEvents:clone(events)},random,R}));
  return {innings,rng,draws};
}
function pause({engine,R,fingerprint,inputs,seed,atBall,priorEvents=[],minutes=720}){
  requireThat(/^[a-f0-9]{64}$/.test(fingerprint),'Invalid build fingerprint');
  requireThat(Number.isInteger(seed)&&seed>=0&&seed<=0xffffffff,'Invalid initial RNG state');
  requireThat(inputs&&typeof inputs==='object'&&!('R' in inputs)&&!('random' in inputs)&&!inputs.context?.rainEvents,'Input must contain only match data');
  requireThat(Number.isInteger(atBall)&&atBall>=0&&Array.isArray(priorEvents)&&priorEvents.every(e=>e.atBall<atBall&&['reduce','resume'].includes(e.action)),'Invalid reserve-day boundary');
  const stop={atBall,action:'stop',minutes};
  const snapshot=run(engine,R,inputs,seed,[...priorEvents,stop]);
  requireThat(snapshot.innings.rain?.stopped&&snapshot.innings.balls===atBall,'Innings finished before reserve-day suspension');
  const payload=clone({version:1,fingerprint,inputs,seed,priorEvents,stop,snapshot});
  return {payload,checksum:digest(payload)};
}
function resume({engine,R,fingerprint,checkpoint,laterEvents=[]}){
  const {payload:p,checksum}=checkpoint||{};
  requireThat(p&&p.version===1&&p.fingerprint===fingerprint&&digest(p)===checksum,'Invalid checkpoint or build fingerprint');
  requireThat(p.stop.action==='stop'&&Array.isArray(laterEvents)&&laterEvents.every(e=>e.atBall>p.stop.atBall),'Invalid continuation schedule');
  const verified=pause({engine,R,fingerprint,inputs:p.inputs,seed:p.seed,atBall:p.stop.atBall,priorEvents:p.priorEvents,minutes:p.stop.minutes});
  requireThat(verified.checksum===checksum,'Checkpoint does not match original innings or RNG');
  const next=run(engine,R,p.inputs,p.seed,[...p.priorEvents,{...p.stop,action:'resume'},...laterEvents]);
  const old=p.snapshot.innings,events=next.innings.rain?.events||[],boundary=events.find(e=>e.atBall===p.stop.atBall);
  requireThat(boundary&&boundary.action==='resume'&&boundary.after===old.deliveries.length&&boundary.total===old.total&&boundary.wickets===old.wickets,'Reserve day did not resume the stored score');
  requireThat(digest(next.innings.deliveries.slice(0,boundary.after))===digest(old.deliveries),'Previously played deliveries changed');
  const oldNotices=old.notices.slice(0,-2);
  requireThat(digest(next.innings.notices.slice(0,oldNotices.length))===digest(oldNotices),'Previously recorded notices changed');
  requireThat(next.draws>=p.snapshot.draws,'RNG cursor moved backwards');
  return {...next,reserveDay:{day:2,atBall:boundary.atBall,score:boundary.total,wickets:boundary.wickets,previousDraws:p.snapshot.draws,newDraws:next.draws-p.snapshot.draws}};
}
module.exports={pause,resume,run};

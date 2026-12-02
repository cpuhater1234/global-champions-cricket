'use strict';
const fs=require('node:fs'),vm=require('node:vm'),crypto=require('node:crypto'),assert=require('node:assert/strict');
const {pause,resume,run}=require('./reserve-day-checkpoint.cjs');
const bytes=fs.readFileSync(process.argv[2]),fingerprint=crypto.createHash('sha256').update(bytes).digest('hex');
assert.equal(fingerprint,process.argv[3]);
const html=bytes.toString(),start=html.indexOf('/* GCC shortened-innings research.'),end=html.indexOf('</script>',start);assert(start>=0&&end>start);
const vmctx={window:{}};vm.createContext(vmctx);vm.runInContext(html.slice(start,end),vmctx);const engine=vmctx.window.GCC8_DELIVERY;
const R={isKeeper:p=>p.role==='WK',bowlingWorkload:p=>p.workload,bowlPhaseScore:(p,phase)=>p.bowl+({newBall:1,middle:0,death:2}[phase]||0),batPhaseScore:(p,phase)=>p.bat+({powerplay:2,middle:0,death:1}[phase]||0),battingPositionFit:()=>100,bowlingStyle:p=>p.style};
const players=offset=>Array.from({length:11},(_,i)=>({id:offset+i,name:`Player ${offset+i}`,role:i===0?'WK':'OTHER',workload:i>=5?4:0,bat:90-i*2,bowl:55+i*3,keeping:i===0?88:20,style:i%2?'SPIN':'PACE',power:80}));
function fixture(overs,target){const order=players(1),bowlers=players(30);return {batClub:{abbr:'BAT',name:'Batting XI'},bowlClub:{abbr:'BWL',name:'Bowling XI'},order,bowlers,estimate:{pp:54,mid:72,death:44,wickets:6,bowlingPlan:Array.from({length:20},(_,i)=>bowlers[5+i%5].id)},batProfile:{powerplayBat:80,middleBat:80,finishing:80},bowlProfile:{newBall:80,middleBowl:80,death:80},context:{inningsOvers:overs,...(target?{chasing:true,target}:{})}};}
const normalize=i=>{const {rain,...rest}=i;return {...rest,notices:rest.notices.filter(n=>!['rainDelay','rainResume'].includes(n.type))};};
let restored=0,midOver=0,priorReduction=0,lateReduction=0,ignored=0,maxBytes=0;
for(let seed=1;seed<=40;seed++)for(const target of [undefined,220])for(const scenario of [{overs:20,at:0},{overs:20,at:17},{overs:20,at:59},{overs:12,at:31},{overs:20,at:29,prior:[{atBall:7,action:'reduce',minutes:15,overs:12,...(target?{target:180}:{})}]},{overs:20,at:17,later:[{atBall:29,action:'reduce',minutes:15,overs:12,...(target?{target:180}:{})}]}]){
 const inputs=fixture(scenario.overs,target),priorEvents=scenario.prior||[],laterEvents=scenario.later||[];
 const baseline=run(engine,R,inputs,seed,[...priorEvents,...laterEvents]);
 if(baseline.innings.balls<=scenario.at){ignored++;continue;}
 const checkpoint=pause({engine,R,fingerprint,inputs,seed,atBall:scenario.at,priorEvents});
 const serialized=JSON.stringify(checkpoint);maxBytes=Math.max(maxBytes,Buffer.byteLength(serialized));
 const restoredCheckpoint=JSON.parse(serialized);
 const result=resume({engine,R,fingerprint,checkpoint:restoredCheckpoint,laterEvents});
 assert.deepEqual(normalize(result.innings),normalize(baseline.innings));assert.equal(result.rng,baseline.rng);assert.equal(result.draws,baseline.draws);assert.equal(result.reserveDay.previousDraws+result.reserveDay.newDraws,result.draws);
 assert.equal(result.reserveDay.score,checkpoint.payload.snapshot.innings.total);assert.equal(result.reserveDay.wickets,checkpoint.payload.snapshot.innings.wickets);
 if(scenario.at%6)midOver++;if(priorEvents.length)priorReduction++;if(laterEvents.length)lateReduction++;
 restored++;
}
const inputs=fixture(20,220),checkpoint=pause({engine,R,fingerprint,inputs,seed:9,atBall:17});
const copy=()=>JSON.parse(JSON.stringify(checkpoint));let corrupt=0;
for(const mutate of [c=>c.payload.snapshot.innings.total++,c=>c.payload.snapshot.rng++,c=>c.payload.seed++,c=>c.payload.inputs.order[0].bat++,c=>c.payload.stop.atBall++,c=>c.payload.fingerprint='0'.repeat(64),c=>c.checksum='0'.repeat(64)]){
 const c=copy();mutate(c);assert.throws(()=>resume({engine,R,fingerprint,checkpoint:c}),/checkpoint|fingerprint/i);corrupt++;
}
const c=copy();c.payload.snapshot.innings.total++;c.checksum=crypto.createHash('sha256').update(JSON.stringify(c.payload)).digest('hex');assert.throws(()=>resume({engine,R,fingerprint,checkpoint:c}),/does not match/);corrupt++;
assert.throws(()=>resume({engine,R,fingerprint:'0'.repeat(64),checkpoint}),/fingerprint/);corrupt++;
assert.throws(()=>resume({engine,R,fingerprint,checkpoint,laterEvents:[{atBall:16,action:'resume',minutes:5}]}),/continuation schedule/);corrupt++;
console.log(JSON.stringify({fingerprint,restored,midOver,priorReduction,lateReduction,finishedBeforeSuspension:ignored,invalidCheckpointsRejected:corrupt,maxCheckpointBytes:maxBytes},null,2));

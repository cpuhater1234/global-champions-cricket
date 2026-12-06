'use strict';
const fs=require('node:fs'),vm=require('node:vm'),assert=require('node:assert/strict');
function runtime(file){const s=fs.readFileSync(file,'utf8'),start=s.indexOf('/* GCC shortened-innings research.'),end=s.indexOf('</script>',start);assert(start>=0&&end>start);const ctx={window:{}};vm.createContext(ctx);vm.runInContext(s.slice(start,end),ctx);return ctx.window;}
const original=runtime(process.argv[2]),candidate=runtime(process.argv[3]);
const R={isKeeper:p=>p.role==='WK',bowlingWorkload:p=>p.workload,bowlPhaseScore:(p,phase)=>p.bowl+({newBall:1,middle:0,death:2}[phase]||0),batPhaseScore:(p,phase)=>p.bat+({powerplay:2,middle:0,death:1}[phase]||0),battingPositionFit:()=>100,bowlingStyle:p=>p.style};
const players=(offset)=>Array.from({length:11},(_,i)=>({id:offset+i,name:`Player ${offset+i}`,role:i===0?'WK':'OTHER',workload:i>=5?4:0,bat:90-i*2,bowl:55+i*3,keeping:i===0?88:20,style:i%2?'SPIN':'PACE',power:80}));
function run(win,seed,allocation,target,events){let state=seed;const random=()=>((state=(Math.imul(state,1664525)+1013904223)>>>0)/4294967296);const order=players(1),bowlers=players(30),context={inningsOvers:allocation,...(target?{chasing:true,target}:{}),...(events===undefined?{}:{rainEvents:events})};const result=win.GCC8_DELIVERY.play({batClub:{abbr:'BAT',name:'Batting XI'},bowlClub:{abbr:'BWL',name:'Bowling XI'},order,bowlers,estimate:{pp:54,mid:72,death:44,wickets:6,bowlingPlan:Array.from({length:20},(_,i)=>bowlers[5+i%5].id)},batProfile:{powerplayBat:80,middleBat:80,finishing:80},bowlProfile:{newBall:80,middleBowl:80,death:80},context,random,R});return {result:JSON.parse(JSON.stringify(result)),seed:state};}
let revised=0,midOver=0,multiple=0,grandfathered=0,ignored=0,afterSurge=0;
const reduce=(atBall,overs,target)=>({atBall,action:'reduce',minutes:20,overs,...(target===undefined?{}:{target})});
function verify(i,events,base){
 const reached=i.rain?.events.filter(e=>e.action==='reduce')||[];
 if(!reached.length){assert.deepEqual(i,base);ignored++;return;}
 revised++;if(reached.length>1)multiple++;
 const first=reached[0],last=reached.at(-1),cut=first.after;
 assert.deepEqual(i.deliveries.slice(0,cut),base.deliveries.slice(0,cut));
 assert.equal(i.allocatedOvers,last.newOvers);assert(i.balls<=last.newOvers*6);assert(i.balls===last.newOvers*6||i.wickets===10||(last.newTarget&&i.total>=last.newTarget));
 assert.equal(i.deliveries.reduce((a,d)=>a+d.runs,0),i.total);assert.equal(i.deliveries.filter(d=>d.legal).length,i.balls);assert.equal(i.deliveries.filter(d=>d.wicket).length,i.wickets);assert.equal(i.card.batting.reduce((a,p)=>a+p.runs,0)+i.card.extras,i.total);assert.equal(i.card.bowling.reduce((a,p)=>a+p.balls,0),i.balls);
 const used=new Map();let priorOver=0,priorBowler=null,active=null,currentLimit=20,restricted=0,activeBudget=Infinity,idx=0;
 for(let j=0;j<i.deliveries.length;j++){
  while(idx<reached.length&&reached[idx].after===j){const r=reached[idx++];assert.equal(r.restrictedBallsAlreadyBowled,restricted);currentLimit=r.newOvers;activeBudget=r.restrictionBudget;if(r.atBall%6){midOver++;assert.equal(i.deliveries[j].bowlerId,priorBowler);}if([...used.values()].some(n=>n>Math.ceil(currentLimit/5)*6))grandfathered++;if(i.deliveries.slice(0,j).some(d=>d.surge))afterSurge++;}
  const d=i.deliveries[j];const rule=candidate.GCC8_SHORTENED.rules(currentLimit);
  if(d.over!==priorOver){assert.notEqual(d.bowlerId,priorBowler);const n=used.get(d.bowlerId)||0;assert(candidate.GCC8_SHORTENED.canBowl(rule,[...used.values()],n),JSON.stringify({d,currentLimit,n,used:[...used]}));priorOver=d.over;priorBowler=d.bowlerId;}
  if(d.phase==='pp')assert(restricted<activeBudget);if(d.legal){used.set(d.bowlerId,(used.get(d.bowlerId)||0)+1);if(d.phase==='pp')restricted++;}
 }
 assert.equal(i.restrictedBalls,restricted);assert.equal(i.surgeBalls,i.deliveries.filter(d=>d.legal&&d.surge).length);
}
for(let seed=1;seed<=60;seed++)for(const target of [undefined,300]){
 const base=run(original,seed,20,target).result;
 const schedules=[[reduce(0,5,target?250:undefined)],[reduce(7,9,target?250:undefined)],[reduce(19,10,target?250:undefined)],[reduce(35,8,target?250:undefined)],[reduce(49,12,target?250:undefined)],[reduce(61,14,target?250:undefined)],[reduce(77,15,target?250:undefined)],[reduce(91,17,target?250:undefined)],[reduce(13,16,target?280:undefined),reduce(49,10,target?250:undefined)]];
 for(const events of schedules)verify(run(candidate,seed,20,target,events).result,events,base);
}
for(const [target,events] of [[undefined,[reduce(1,20)]],[undefined,[reduce(30,5)]],[undefined,[reduce(2,4)]],[200,[reduce(5,10)]],[undefined,[reduce(5,10,100)]],[undefined,[reduce(7,8),reduce(50,7)]],[300,[reduce(19,10,1)]]])assert.throws(()=>run(candidate,1,20,target,events),/Invalid reduced|Verified revised|First innings|outside revised|adjudication/);
console.log(JSON.stringify({revised,midOver,multiple,grandfathered,ignored,afterSurge}));

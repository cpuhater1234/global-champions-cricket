'use strict';
const fs=require('node:fs'),vm=require('node:vm'),assert=require('node:assert/strict');
function runtime(file){const s=fs.readFileSync(file,'utf8'),start=s.indexOf('/* GCC shortened-innings research.'),end=s.indexOf('</script>',start);assert(start>=0&&end>start);const ctx={window:{}};vm.createContext(ctx);vm.runInContext(s.slice(start,end),ctx);return ctx.window;}
const original=runtime(process.argv[2]),candidate=runtime(process.argv[3]);
const R={isKeeper:p=>p.role==='WK',bowlingWorkload:p=>p.workload,bowlPhaseScore:(p,phase)=>p.bowl+({newBall:1,middle:0,death:2}[phase]||0),batPhaseScore:(p,phase)=>p.bat+({powerplay:2,middle:0,death:1}[phase]||0),battingPositionFit:()=>100,bowlingStyle:p=>p.style};
const players=(offset)=>Array.from({length:11},(_,i)=>({id:offset+i,name:`Player ${offset+i}`,role:i===0?'WK':'OTHER',workload:i>=5?4:0,bat:90-i*2,bowl:55+i*3,keeping:i===0?88:20,style:i%2?'SPIN':'PACE',power:80}));
function run(win,seed,allocation,target,events){let state=seed;const random=()=>((state=(Math.imul(state,1664525)+1013904223)>>>0)/4294967296);const order=players(1),bowlers=players(30),context={inningsOvers:allocation,...(target?{chasing:true,target}:{}),...(events===undefined?{}:{rainEvents:events})};const result=win.GCC8_DELIVERY.play({batClub:{abbr:'BAT',name:'Batting XI'},bowlClub:{abbr:'BWL',name:'Bowling XI'},order,bowlers,estimate:{pp:54,mid:72,death:44,wickets:6,bowlingPlan:Array.from({length:20},(_,i)=>bowlers[5+i%5].id)},batProfile:{powerplayBat:80,middleBat:80,finishing:80},bowlProfile:{newBall:80,middleBowl:80,death:80},context,random,R});return {result:JSON.parse(JSON.stringify(result)),seed:state};}
const event=(atBall,action='resume',minutes=12)=>({atBall,action,minutes});
let dry=0,resumed=0,stopped=0,midOver=0,afterExtra=0,ignored=0,zero=0;
function reconcile(i){assert.equal(i.deliveries.reduce((a,d)=>a+d.runs,0),i.total);assert.equal(i.deliveries.filter(d=>d.legal).length,i.balls);assert.equal(i.deliveries.filter(d=>d.wicket).length,i.wickets);assert.equal(i.card.batting.reduce((a,p)=>a+p.runs,0)+i.card.extras,i.total);assert.equal(i.card.bowling.reduce((a,p)=>a+p.balls,0),i.balls);assert.equal(Object.values(i.phaseBalls).reduce((a,v)=>a+v,0),i.balls);}
for(const allocation of [5,9,12,17,20])for(let seed=1;seed<=48;seed++)for(const target of [undefined,25,allocation*8]){
 const base=run(original,seed,allocation,target),fresh=run(candidate,seed,allocation,target);assert.deepEqual(fresh,base);dry++;
 const points=[0,1,5,6,11,Math.min(24,allocation*6-1)];const r=run(candidate,seed,allocation,target,points.map(n=>event(n)));const {rain,...withoutRain}=r.result;assert(rain&&!rain.stopped);assert.deepEqual(rain.events.map(x=>x.atBall),points.filter(n=>n<base.result.balls));const notices=withoutRain.notices.filter(n=>!['rainDelay','rainResume'].includes(n.type));assert.deepEqual({...withoutRain,notices},base.result);assert.equal(r.seed,base.seed);resumed++;
 for(const n of points){const r=run(candidate,seed,allocation,target,[event(n,'stop')]),i=r.result;if(n>=base.result.balls){assert.deepEqual(r,base);ignored++;continue;}
  assert.equal(i.balls,n);assert(i.rain.stopped);assert.equal(i.rain.events.length,1);assert.equal(i.notices.at(-1).type,'rainStop');assert(!i.notices.some(x=>x.type==='inningsEnd'));reconcile(i);
  const cut=n===0?0:base.result.deliveries.findIndex(d=>d.legal&&d.balls===n)+1;assert(cut>=0);assert.deepEqual(i.deliveries,base.result.deliveries.slice(0,cut));assert.equal(i.rain.events[0].after,cut);assert.equal(i.rain.events[0].total,i.total);assert.equal(i.rain.events[0].wickets,i.wickets);
  if(n===0){assert.equal(r.seed,seed);assert(i.card.batting.every(p=>p.dnb));assert.equal(i.bowlingPlan.length,0);zero++;}
  if(n%6){midOver++;const d=base.result.deliveries[cut];if(d&&!d.legal)afterExtra++;}
  stopped++;
 }
}
for(const schedule of [null,{},[event(-1)],[event(120)],[event(1),event(1)],[event(2),event(1)],[event(1,'stop'),event(2)],[event(1,'bad')],[event(1,'resume',0)],[event(1,'resume',1441)],[event(1.5)]])assert.throws(()=>run(candidate,1,20,undefined,schedule),/Rain events|Invalid rain/);
console.log(JSON.stringify({dryReplays:dry,resumedInnings:resumed,stoppedInnings:stopped,midOverStops:midOver,stopsAtZero:zero,unreachedEventsIgnored:ignored,nextDeliveryWouldBeExtra:afterExtra,invalidSchedulesRejected:11}));

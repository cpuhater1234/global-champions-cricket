'use strict';
const fs=require('node:fs'),vm=require('node:vm'),assert=require('node:assert/strict');
function extract(file,marker){const html=fs.readFileSync(file,'utf8'),start=html.indexOf(marker),end=html.indexOf('</script>',start);assert(start>=0&&end>start);return html.slice(start,end);}
const original=extract(process.argv[2],'window.GCC8_DELIVERY=(()=>'),candidate=extract(process.argv[3],'/* GCC shortened-innings research.');
function runtime(src){const context={window:{}};vm.createContext(context);vm.runInContext(src,context);return context.window;}
const a=runtime(original),b=runtime(candidate),R={isKeeper:p=>p.role==='WK',bowlingWorkload:p=>p.workload,bowlPhaseScore:(p,phase)=>p.bowl+({newBall:1,middle:0,death:2}[phase]||0),batPhaseScore:(p,phase)=>p.bat+({powerplay:2,middle:0,death:1}[phase]||0),battingPositionFit:()=>100,bowlingStyle:p=>p.style};
const players=(offset)=>Array.from({length:11},(_,i)=>({id:offset+i,name:`Player ${offset+i}`,role:i===0?'WK':'OTHER',workload:i>=5?4:0,bat:90-i*2,bowl:55+i*3,keeping:i===0?88:20,style:i%2?'SPIN':'PACE',power:80}));
function run(win,seed,allocation,target){let state=seed;const random=()=>((state=(Math.imul(state,1664525)+1013904223)>>>0)/4294967296);const order=players(1),bowlers=players(30);const context={...(allocation===undefined?{}:{inningsOvers:allocation}),...(target?{chasing:true,target}:{})};const result=win.GCC8_DELIVERY.play({batClub:{abbr:'BAT',name:'Batting XI'},bowlClub:{abbr:'BWL',name:'Bowling XI'},order,bowlers,estimate:{pp:54,mid:72,death:44,wickets:6,bowlingPlan:Array.from({length:20},(_,i)=>bowlers[5+i%5].id)},batProfile:{powerplayBat:80,middleBat:80,finishing:80},bowlProfile:{newBall:80,middleBowl:80,death:80},context,random,R});return {result:JSON.parse(JSON.stringify(result)),seed:state};}
const expected=[null,null,null,null,null,[2,0],[2,0],[2,0],[2,0],[2,1,6,9],[2,1,6,10],[2,1,6,11],[3,1,7,12],[3,1,7,13],[3,1,8,14],[3,1,8,15],[4,1,9,16],[4,1,9,17],[4,1,10,18],[4,2,10,18],[4,2,11,19]];
let full=0,short=0,quota=0,complete=0;
for(let n=5;n<=20;n++){
 const r=JSON.parse(JSON.stringify(b.GCC8_SHORTENED.rules(n))),e=expected[n];assert.equal(r.opening,e[0]);assert.equal(r.surgeOvers,e[1]);if(e[1]){assert.equal(r.surgeEarliest,e[2]);assert.equal(r.surgeLatest,e[3]);}
 if(n>=10&&n%5){const base=Math.floor(n/5)*6,used=Array(n%5).fill(base+6);assert.equal(b.GCC8_SHORTENED.canBowl(r,used,base),false);assert.equal(b.GCC8_SHORTENED.canBowl(r,used,base-6),true);quota++;}
 for(let seed=1;seed<=60;seed++){
  for(const target of [undefined,25,Math.round(n*8)]){
   const f=run(b,seed,n,target),i=f.result;if(n===20){assert.deepEqual(f,run(a,seed,undefined,target));full++;continue;}
   assert.equal(i.allocatedOvers,n);assert(i.balls<=n*6);assert(i.balls===n*6||i.wickets===10||(target&&i.total>=target));assert.equal(i.deliveries.reduce((a,d)=>a+d.runs,0),i.total);assert.equal(i.deliveries.filter(d=>d.legal).length,i.balls);assert.equal(i.deliveries.filter(d=>d.wicket).length,i.wickets);assert.equal(i.card.batting.reduce((a,p)=>a+p.runs,0)+i.card.extras,i.total);assert.equal(i.card.bowling.reduce((a,p)=>a+p.balls,0),i.balls);
   assert(i.card.bowling.every(p=>p.balls<=(r.base+(r.extra?1:0))*6));assert(i.card.bowling.filter(p=>p.balls>r.base*6).length<=r.extra);assert(i.bowlingPlan.every((id,k)=>k===0||id!==i.bowlingPlan[k-1]));
   if(i.surge.startOver!==null){assert(r.surgeOvers>0);assert(i.surge.startOver>=r.surgeEarliest&&i.surge.startOver<=r.surgeLatest);} else if(i.balls===n*6){assert.equal(r.surgeOvers,0);}
   assert.equal(i.surge.overs,r.surgeOvers);
   for(const d of i.deliveries){const surge=i.surge.startOver!==null&&d.over>=i.surge.startOver&&d.over<i.surge.startOver+i.surge.overs;assert.equal(d.surge,surge);assert.equal(d.phase,d.over<=r.opening||surge?'pp':d.over<r.deathStart?'mid':'death');}
   if(i.balls===n*6)complete++;short++;
  }
 }
}
for(const n of [0,4,21,9.5,NaN])assert.throws(()=>b.GCC8_SHORTENED.rules(n));
console.log(JSON.stringify({dryReplaysByteEquivalent:full,shortenedInnings:short,fullShortenedAllocationsCompleted:complete,extraQuotaCases:quota,allocationRange:'5-19 overs'}));

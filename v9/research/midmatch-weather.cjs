'use strict';
// Research only. Weather events are scheduled before play but are not shown to
// the player until their actual delivery boundary. Never generate a D/L target.
// Rates are provisional gameplay parameters inherited from GCC's venue ordering,
// not measured probabilities of match disruption.
const groups=[[.055,'SCO STR RR GT DC PBKS LSG'],[.14,'SIX THU DER NOT LEI NOR WAR'],[.19,'HEA'],[.12,'STA REN RCB SRH SUR MID ESS KEN SUS HAM'],[.13,'HUR'],[.10,'CSK MI KKR'],[.20,'LAN GLA GLO SOM WOR'],[.17,'YOR DUR']];
const weights=Object.freeze(Object.fromEntries(groups.flatMap(([rate,codes])=>codes.split(' ').map(code=>[code,rate]))));
const ok=(v,m)=>{if(!v)throw Error(m)};
const int=(n,a,b)=>Number.isSafeInteger(n)&&n>=a&&n<=b;
function randomFor(seed,year,round,home,away){
 const key=JSON.stringify(['gcc-midmatch-rain-v1',seed,year,round,home,away]);
 let h=2166136261;
 for(let i=0;i<key.length;i++)h=Math.imul(h^key.charCodeAt(i),16777619)>>>0;
 return ()=>{h=(h+0x6D2B79F5)>>>0;let t=h;t=Math.imul(t^t>>>15,t|1);t^=t+Math.imul(t^t>>>7,t|61);return ((t^t>>>14)>>>0)/4294967296;};
}
function planMidMatch({seed,year,round,home,away,weather,stage='league',initialOvers=20,preTossWashout=false,legacyDelay=null}){
 ok(int(seed,0,0xffffffff)&&int(year,2008,2026)&&home&&away&&typeof home.abbr==='string'&&typeof away.abbr==='string'&&home.abbr!==away.abbr&&typeof home.ground==='string','Invalid weather fixture');
 ok(['league','finals'].includes(stage)&&int(initialOvers,5,20)&&typeof preTossWashout==='boolean','Invalid weather policy');
 // Preserve existing features exactly: no stacking on an existing delay,
 // shortened pre-toss fixture, washout, or finals reserve-day policy.
 if(stage!=='league'||!int(round,1,14)||preTossWashout||initialOvers!==20||legacyDelay!==null||home.ground==='Docklands Stadium'||!Object.hasOwn(weights,home.abbr)||!weather||weather.code==='HOT_DRY')return null;
 const wet=['COOL_DAMP','OVERCAST'].includes(weather.code);
 const random=randomFor(seed,year,round,home.abbr,away.abbr);
 if(random()>=weights[home.abbr]*.18*(wet?1.5:.65))return null;
 const innings=random()<.5?1:2,events=[];
 let limit=initialOvers*6;
 const atBall=6+Math.floor(random()*85);
 // One consequential interruption; an occasional earlier, no-loss shower
 // is independent of the severity and never displaces the principal event.
 if(atBall>=18&&random()<.20){
  const earlier=6+Math.floor(random()*(atBall-11));
  events.push({atBall:earlier,minutes:5+Math.floor(random()*11),action:'resume'});
 }
 const severity=random(),minutes=25+Math.floor(random()*66);
 if(severity<.24){
  events.push({atBall,minutes:90+Math.floor(random()*91),action:'stop'});
 }else{
  // Approximate match-clock budget: 20 minutes of allowance, then one
  // whole over lost for each four minutes. Not an official time-loss rule.
  const lost=Math.max(1,Math.ceil((minutes-20)/4));
  const nextOvers=Math.max(5,initialOvers-lost);
  if(nextOvers*6<=atBall){
   events.push({atBall,minutes,action:'stop'});
  }else{
   limit=nextOvers*6;
   events.push({atBall,minutes,action:'reduce',overs:nextOvers});
   // A second shower is permitted only where there is room for another
   // legal-ball boundary. No reduction to an already completed allocation.
   if(limit-atBall>=13&&random()<.12){
    const next=atBall+6+Math.floor(random()*(limit-atBall-6));
    const secondMinutes=25+Math.floor(random()*36);
    const reduced=Math.max(5,nextOvers-Math.max(1,Math.ceil((secondMinutes-20)/4)));
    if(reduced>=nextOvers||reduced*6<=next||random()<.25)events.push({atBall:next,minutes:secondMinutes,action:'stop'});
    else events.push({atBall:next,minutes:secondMinutes,action:'reduce',overs:reduced});
   }
  }
 }
 return {version:'gcc-midmatch-rain-v1',innings,events};
}
function validPlan(plan,initialOvers=20){
 if(plan===null)return true;
 if(!plan||plan.version!=='gcc-midmatch-rain-v1'||![1,2].includes(plan.innings)||!Array.isArray(plan.events)||!plan.events.length||plan.events.length>3||!int(initialOvers,5,20))return false;
 let limit=initialOvers*6,last=-1,terminal=false,consequential=false;
 for(const e of plan.events){
  if(!e||terminal||!int(e.atBall,0,limit-1)||e.atBall<=last||!int(e.minutes,1,180)||!['resume','reduce','stop'].includes(e.action))return false;
  const keys=Object.keys(e).sort().join('|');
  if(e.action==='reduce'){
   if(keys!=='action|atBall|minutes|overs'||!int(e.overs,5,20)||e.overs*6>=limit||e.overs*6<=e.atBall)return false;
   limit=e.overs*6;consequential=true;
  }else{
   if(keys!=='action|atBall|minutes')return false;
   if(e.action==='stop'){terminal=true;consequential=true;}
  }
  last=e.atBall;
 }
 return consequential;
}
module.exports={planMidMatch,validPlan,weights};

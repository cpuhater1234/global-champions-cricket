'use strict';
const assert=require('node:assert/strict'),fs=require('node:fs'),vm=require('node:vm'),path=require('node:path');
const {planMidMatch,validPlan,weights}=require('./midmatch-weather.cjs');
const read=n=>JSON.parse(fs.readFileSync(path.join(__dirname,'../runtime',n),'utf8'));
// Recover the actual existing weather scheduler, preserving its build transforms.
let existing=read('live-rain-patches.json')[0][1];
for(const n of ['short-preview-patches.json','automatic-short-patches.json']){
 for(const [before,after] of read(n)){if(existing.includes(before))existing=existing.replace(before,after);}
}
const ctx={window:{}};vm.createContext(ctx);vm.runInContext(existing.split('window.GCC8_DELIVERY=(()=>')[0].split('window.GCC8_DELIVERY=')[0],ctx);
const legacy=ctx.window.GCC8_LIVE_RAIN;
let wash=read('washout-result-patches.json')[0][1].split('window.GCC8_DELIVERY=(()=>')[0];
const scheduled=read('washout-result-patches.json').find(x=>x[1].includes('function scheduled(seed'));
assert(scheduled);wash=wash.replace(scheduled[0],scheduled[1]);vm.runInContext(wash,ctx);
const oldWashout=ctx.window.GCC8_WASHOUT;
const clubs=Object.keys(weights),weatherCodes=['HOT_DRY','NORMAL','OVERCAST','COOL_DAMP'];
const base={seed:1,year:2008,round:1,home:{abbr:'LAN',ground:'Old Trafford'},away:{abbr:'HEA'},weather:{code:'COOL_DAMP'}};
const counts={};let fixtures=0,planned=0,stops=0,reductions=0,repeat=0,legacyProtected=0,roof=0,earlyStop=0,lateStop=0;
const beforeRng=Math.random;Math.random=()=>{throw Error('Scheduler touched shared RNG')};
try{
 for(const code of weatherCodes)for(const home of clubs){
  const stats=counts[code+' '+home]={n:0,plans:0,eligible:0};
  for(let seed=1;seed<=500;seed++){
   const x={...base,seed,year:2008+seed%19,round:1+seed%14,home:{abbr:home,ground:home==='REN'?'Docklands Stadium':'Outdoor ground'},away:{abbr:home==='HEA'?'LAN':'HEA'},weather:{code}};
   const args=[x.seed,x.year,x.round,x.home,x.away,x.weather];
   const preTossWashout=oldWashout.scheduled(...args),initialOvers=legacy.allocationFor(...args),legacyDelay=legacy.plan(...args);
   const request={...x,preTossWashout,initialOvers,legacyDelay};
   const p=planMidMatch(request);fixtures++;stats.n++;
   assert.equal(JSON.stringify(p),JSON.stringify(planMidMatch(JSON.parse(JSON.stringify(request)))));
   assert(validPlan(p));
   if(preTossWashout||initialOvers<20||legacyDelay){legacyProtected++;assert.equal(p,null);}
   else if(x.home.ground!=='Docklands Stadium'&&code!=='HOT_DRY')stats.eligible++;
   if(x.home.ground==='Docklands Stadium'){roof++;assert.equal(p,null);}
   if(code==='HOT_DRY')assert.equal(p,null);
   if(p){planned++;stats.plans++;if(p.events.length>1)repeat++;
    for(const e of p.events){if(e.action==='stop'){stops++;if(e.atBall<30)earlyStop++;else lateStop++;}if(e.action==='reduce')reductions++;assert(!Object.hasOwn(e,'target'));}
   }
   assert.equal(oldWashout.scheduled(...args),preTossWashout);assert.equal(legacy.allocationFor(...args),initialOvers);assert.equal(JSON.stringify(legacy.plan(...args)),JSON.stringify(legacyDelay));
  }
 }
}finally{Math.random=beforeRng;}
const passed=[];function t(n,f){f();passed.push(n)}
t('all 36 venues covered',()=>assert.equal(clubs.length,36));
t('all scheduled plans valid and deterministic',()=>assert(planned>0));
t('roof and dry conditions never interrupted',()=>assert(roof>0));
t('legacy weather protected',()=>assert(legacyProtected>0));
t('both early and late abandonments',()=>assert(earlyStop>0&&lateStop>0));
t('multiple interruptions present',()=>assert(repeat>0&&reductions>0&&stops>0));
t('finals excluded',()=>{for(let s=0;s<1000;s++)assert.equal(planMidMatch({...base,seed:s,stage:'finals'}),null)});
t('unknown venue excluded',()=>assert.equal(planMidMatch({...base,home:{abbr:'UNKNOWN',ground:'Outdoor'}}),null));
t('no target injected',()=>assert.equal(validPlan({version:'gcc-midmatch-rain-v1',innings:2,events:[{atBall:24,minutes:30,action:'reduce',overs:15,target:120}]}),false));
t('no play past stop',()=>assert.equal(validPlan({version:'gcc-midmatch-rain-v1',innings:2,events:[{atBall:24,minutes:90,action:'stop'},{atBall:30,minutes:5,action:'resume'}]}),false));
t('reduction cannot end before already bowled balls',()=>assert.equal(validPlan({version:'gcc-midmatch-rain-v1',innings:1,events:[{atBall:40,minutes:45,action:'reduce',overs:5}]}),false));
t('invalid fixture rejected',()=>assert.throws(()=>planMidMatch({...base,seed:-1})));
const summary=Object.fromEntries(weatherCodes.map(code=>{const rows=Object.entries(counts).filter(([k])=>k.startsWith(code+' ')).map(([,v])=>v);return [code,rows.reduce((a,b)=>({n:a.n+b.n,plans:a.plans+b.plans,eligible:a.eligible+b.eligible}),{n:0,plans:0,eligible:0})]}));
t('wet conditions increase frequency',()=>assert(summary.COOL_DAMP.plans/summary.COOL_DAMP.eligible>summary.NORMAL.plans/summary.NORMAL.eligible&&summary.OVERCAST.plans/summary.OVERCAST.eligible>summary.NORMAL.plans/summary.NORMAL.eligible));
console.log(JSON.stringify({passed:passed.length,tests:passed,fixtures,planned,stops,reductions,repeat,legacyProtected,roof,earlyStop,lateStop,summary,livePlayableIntegrated:false}));

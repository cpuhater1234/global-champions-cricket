'use strict';
function verify(native,build,washout,evidence,ladderSource,evidenceSource,transaction){
 let checks=0;const ok=(v,m)=>{if(!v)throw Error(m);checks++;};
 const replace=(s,a,b)=>{ok(s.split(a).length===2,"Missing or duplicated round anchor: "+a);return s.replace(a,b);};
 const start=native.indexOf("  function playNextRound(fromAuto"),end=native.indexOf("  function simulateSeason()",start);
 ok(start>=0&&end>start,"Original round owner");
 let source=native.slice(start,end);
 for(const [a,b] of washout)if(source.includes(a))source=replace(source,a,b);
 for(const [a,b] of evidence)if(source.includes(a))source=replace(source,a,b);
 ok(source.includes("const userRes = playLeagueFixture(fx, captaincy, tossPlan);")&&source.includes(".forEach(f => playLeagueFixture(f));"),"Both resolved callers");
 const marker="resolved_native = resolved_native.replace(anchor, '''",p=build.indexOf(marker,build.indexOf("# Explicit pilot modes")),q=build.indexOf("''')",p+marker.length);
 ok(p>=0&&q>p,"Pilot template");
 const template=build.slice(p+marker.length,q);
 let seasons=0,rounds=0,fixtures=0,rain=0,washouts=0,ordinary=0,rollbacks=0,retries=0;
 const row=()=>({p:0,w:0,l:0,pts:0,runsFor:0,runsAgainst:0,ballsFor:0,ballsAgainst:0,nrr:0});
 for(const userPilot of [false,true])for(const cpuPilot of [false,true])for(let seed=0;seed<4;seed++){
  const window={};new Function("window",ladderSource)(window);new Function("window",evidenceSource)(window);
  const clubs=Array.from({length:8},(_,i)=>({abbr:"C"+i,name:"Club "+i}));
  const order=clubs.slice(),schedule=[];
  for(let r=1;r<=14;r++){if(r===8)order.splice(0,8,...clubs);const first=order.slice(0,4),last=order.slice(4).reverse();schedule.push(first.map((c,i)=>({home:r<=7?c:last[i],away:r<=7?last[i]:c,round:r})));order.splice(1,0,order.pop());}
  const state={year:2008,round:0,seasonRunning:false,userClub:clubs[0],fullSchedule:schedule,results:[],table:Object.fromEntries(clubs.map(c=>[c.abbr,row()])),teamGames:Object.fromEntries(clubs.map(c=>[c.abbr,0])),weatherSeed:seed,seed:seed+1,pool:[{id:1,form:0},{id:2}],playerSeasonStats:{},cpuXIs:{C1:[1]},pendingToss:null};
  let renders=0,stories=0,ticks=0,finished=0,scheduled=0,fail=false;
  const wet=f=>!fail&&(f.round+Number(f.home.abbr.slice(1))+seed)%9===0;
  const rainEligible=f=>(f.round+Number(f.away.abbr.slice(1))+seed)%4===0;
  function outcome(f,kind){state.seed++;state.playerSeasonStats[f.home.abbr]={runs:state.seed};state.pool[0].form=state.seed;state.pool[1].form=1;state.cpuXIs[f.home.abbr]=[state.seed];state.pendingToss={round:f.round};const nr=kind==="washout",home=f.home.abbr,away=f.away.abbr;const o=nr?{status:"noResult",winner:null,nrr:null}:{status:"win",winner:home,nrr:{[home]:{runs:160,balls:120},[away]:{runs:140,balls:120}}};window.GCC8_MATCH_OUTCOME.update(state.table,state.teamGames,home,away,o);if(nr)washouts++;else if(kind==="rainMatchV1")rain++;else ordinary++;return {...f,kind,status:o.status,winner:nr?null:f.home};}
  window.GCC8_WASHOUT={scheduled:(s,y,f)=>wet(f),create:f=>{washouts++;return {...f,status:"noResult",winner:null};}};
  window.GCC8_RAIN_SHADOW={rememberUserResult:()=>{}};
  let target=schedule[0][2];function injected(f){if(fail&&f.home.abbr===target.home.abbr&&f.away.abbr===target.away.abbr)throw Error("CPU fixture failure");}
  function probe(f,c,t,m){if(m===true||m==="user")injected(f);if(!m||!rainEligible(f))return null;return outcome(f,"rainMatchV1");}
  function simulate(home,away,round){injected({home,away});return outcome({home,away,round},"ordinary");}
  const replacement=template.replace("'''+user_pilot+'''",String(userPilot)).replace("'''+pilot+'''",String(cpuPilot));
  let resolved=replace(source,"    return simulateMatch(home,away,round,captaincy,tossPlan);",replacement);
  if(userPilot||cpuPilot){
   for(const [varname,anchor] of [["round_begin","    const userRes = playLeagueFixture(fx, captaincy, tossPlan);"],["round_end","    state.round = r;"]]){
    const needle="round_source = round_source.replace("+varname+", '''",i=build.indexOf(needle),j=build.indexOf("''')",i+needle.length);
    ok(i>=0&&j>i,"Missing transaction build transformation "+varname);
    resolved=replace(resolved,anchor,build.slice(i+needle.length,j));
   }
   resolved=transaction+"\n"+resolved;
  }
  const standings=()=>clubs.map(club=>({club,...state.table[club.abbr]})).sort((a,b)=>b.pts-a.pts||b.nrr-a.nrr);
  const runner=new Function("state","window","standings","simulateMatch","probeMidMatchRain","matchWeather","renderSeason","renderMatchStory","updateSeasonTicker","finishRegularSeason","scheduleSeasonTick","toast",resolved+"\nreturn playNextRound;")(state,window,standings,simulate,probe,()=>({}),()=>renders++,()=>stories++,()=>ticks++,()=>finished++,()=>scheduled++,m=>{throw Error(m);});
  for(let r=1;r<=14;r++){const before=rain+washouts+ordinary;runner(false,false,null,null);ok(state.round===r&&state.results.length===r,"Round result cardinality");ok(clubs.every(c=>state.table[c.abbr].p===r&&state.teamGames[c.abbr]===r&&window.GCC8_MATCH_OUTCOME.validLadderRow(state.table[c.abbr])),"Ladder/round reconciliation");ok(clubs.reduce((n,c)=>n+state.table[c.abbr].pts,0)===8*r,"League points conservation");ok(rain+washouts+ordinary===before+4,"Exactly four completed fixtures");ok(state.results.at(-1).ladderBefore>=1&&state.results.at(-1).ladderAfter<=8,"Ladder metadata");rounds++;fixtures+=4;}
  ok(renders===14&&ticks===14&&finished===1&&scheduled===0,"Season completion callbacks");runner();ok(state.results.length===14,"Completed season cannot replay");seasons++;
  // Fail at each of the four fixture positions; all prior fixtures must roll back.
  if(userPilot||cpuPilot)for(let failurePosition=0;failurePosition<4;failurePosition++){
   target=schedule[0][failurePosition];
   const renderBaseline=renders,tickBaseline=ticks,storyBaseline=stories,finishedBaseline=finished,scheduledBaseline=scheduled;
   const counters=[rain,washouts,ordinary];
   state.round=0;state.results=[];state.table=Object.fromEntries(clubs.map(c=>[c.abbr,row()]));state.teamGames=Object.fromEntries(clubs.map(c=>[c.abbr,0]));delete state.pool[1].form;fail=true;
   const snapshot=JSON.stringify(state),resultRef=state.results,playerRef=state.pool[0];let caught=false;
   try{runner(false,false);}catch(e){if(e.message!=="CPU fixture failure")throw e;caught=true;}
   ok(caught,"Failure injection must reach fixture "+(failurePosition+1));
   ok(JSON.stringify(state)===snapshot,"Complete match-owned state rollback");
   ok(state.results===resultRef&&state.pool[0]===playerRef,"Result and player identity retained");
   ok(renders===renderBaseline&&ticks===tickBaseline&&stories===storyBaseline&&finished===finishedBaseline&&scheduled===scheduledBaseline,"No premature presentation or scheduling");
   rollbacks++;fail=false;runner(false,false);
   ok(state.round===1&&state.results.length===1&&clubs.every(c=>state.table[c.abbr].p===1&&state.teamGames[c.abbr]===1),"Retry commits exactly once");
   ok(clubs.reduce((n,c)=>n+state.table[c.abbr].pts,0)===8,"Retry conserves league points");
   ok(renders===renderBaseline+1&&ticks===tickBaseline+1,"Retry presents exactly once");
   retries++;[rain,washouts,ordinary]=counters;
  }
 }
 return {checks,seasons,rounds,fixtures,rain,washouts,ordinary,rollbacks,retries,scope:"Pinned original round function + exact build wrapper and outcome ladder; controlled match/weather dependencies. No browser, delivery-engine or full-career certification."};
}
const fs=require('node:fs'),path=require('node:path'),{execFileSync}=require('node:child_process');
const root=path.join(__dirname,'..'),archive=path.join(root,'GCC_v117_Draft_Visual_Refinement_Source.zip');
const native=execFileSync('python3',['-c','import sys,zipfile; z=zipfile.ZipFile(sys.argv[1]); sys.stdout.buffer.write(z.read("GCC_v117_Draft_Visual_Refinement_Source/v117-source/047-cricket-engine.js"))',archive],{maxBuffer:8*1024*1024}).toString('utf8');
const read=n=>fs.readFileSync(path.join(root,n),'utf8');
console.log(JSON.stringify(verify(native,read('build.py'),JSON.parse(read('runtime/washout-result-patches.json')),JSON.parse(read('runtime/rain-evidence-patches.json')),read('runtime/match-outcome.js'),read('runtime/rain-evidence.js'),read('runtime/rain-round-transaction.js')),null,2));

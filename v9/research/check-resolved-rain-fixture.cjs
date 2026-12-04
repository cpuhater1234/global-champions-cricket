'use strict';
const fs=require('node:fs');
const path=require('node:path');
function verify(build,patches) {
  let checks=0;
  const ok=(v,m)=>{if(!v)throw Error(m);checks++;};
  const count=(s,x)=>s.split(x).length-1;
  const washout=patches.find(p=>p[0].includes("function playNextRound"));
  const wrapper=washout[1].split("  function playNextRound")[0];
  const user=patches.find(p=>p[0].includes("const userRes = simulateMatch"));
  const cpu=patches.find(p=>p[0].includes(".forEach(f => simulateMatch"));
  ok(user[1]==="const userRes = playLeagueFixture(fx, captaincy, tossPlan);","user caller");
  ok(cpu[1]===".forEach(f => playLeagueFixture(f));","CPU caller");
  ok(count(build,"install(root, resolved_native, archived_native)")==1,"single registry install");
  const marker="resolved_native = resolved_native.replace(anchor, '''";
  const start=build.indexOf(marker,build.indexOf("# Explicit pilot modes"));
  const end=build.indexOf("''')",start+marker.length);
  ok(start>=0&&end>start,"actual pilot replacement");
  const template=build.slice(start+marker.length,end);
  const fallback="    return simulateMatch(home,away,round,captaincy,tossPlan);";
  ok(count(wrapper,fallback)===1,"washout wrapper fallback");
  const clubs=[{abbr:"A"},{abbr:"B"},{abbr:"C"}];
  const userFixture={home:clubs[0],away:clubs[1],round:1},cpuFixture={home:clubs[1],away:clubs[2],round:1};
  for(const up of [false,true])for(const cp of [false,true]){
    const replacement=template.replace("'''+user_pilot+'''",String(up)).replace("'''+pilot+'''",String(cp));
    const source=wrapper.replace(fallback,replacement);
    ok(!source.includes("'''"),"unresolved Python template");
    for(const isUser of [false,true])for(const wet of [false,true])for(const toss of [false,true])for(const commit of [false,true]){
      const fixture=isUser?userFixture:cpuFixture;
      const calls=[];
      const state={userClub:clubs[0],year:2020,weatherSeed:1,table:{},teamGames:{}};
      const window={GCC8_WASHOUT:{scheduled:()=>wet,create:()=>({kind:"washout"})},GCC8_MATCH_OUTCOME:{update:()=>calls.push("washout")},GCC8_RAIN_SHADOW:{rememberUserResult:()=>calls.push("remember")}};
      const match=new Function("state","window","matchWeather","simulateMatch","probeMidMatchRain",source+"\nreturn playLeagueFixture;")(state,window,()=>({}),()=>{calls.push("ordinary");return {kind:"ordinary"};},(f,c,t,m)=>{calls.push(m==="user"?"user":m===true?"cpu":"preview");return m&&commit?{kind:"rain"}:null;});
      const result=match(fixture,null,toss?{winner:"A",decision:"bat"}:null);
      const activated=isUser?up:cp;
      const expected=wet&&!toss?["washout"]:activated?[isUser?"user":"cpu",...(!commit?["ordinary"]:[])]:["preview","ordinary"];
      ok(JSON.stringify(calls)===JSON.stringify(expected),"routing "+JSON.stringify({up,cp,isUser,wet,toss,commit,calls,expected}));
      ok(result.kind===(wet&&!toss?"washout":activated&&commit?"rain":"ordinary"),"result kind");
    }
  }
  return {checks,scenarios:64,scope:"Actual washout wrapper and pilot template from checked-in build inputs; controlled dependencies, not compiled browser"};
}
const root=path.join(__dirname,'..');
console.log(JSON.stringify(verify(fs.readFileSync(path.join(root,'build.py'),'utf8'),JSON.parse(fs.readFileSync(path.join(root,'runtime/washout-result-patches.json'),'utf8'))),null,2));

'use strict';
// Research-only career boundary. No browser caller or build activation.
const {orchestrate}=require('./rain-match-orchestration.cjs');
const {planMidMatch}=require('./midmatch-weather.cjs');
const copy=x=>JSON.parse(JSON.stringify(x));
const eq=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
const ok=(v,m)=>{if(!v)throw Error(m)};
const u32=n=>Number.isInteger(n)&&n>=0&&n<=0xffffffff;
const advance=n=>(Math.imul(n,1664525)+1013904223)>>>0;
const capture=s=>copy({round:s.round,year:s.year,seed:s.seed,table:s.table,teamGames:s.teamGames,playerSeasonStats:s.playerSeasonStats});
function stageLeagueFixture({state,fixture,weatherRequest,tossPlan=null,makeInputs,prepareInnings,deps,recordStats,planOverride,stageForm,stage=orchestrate}){
 const {home,away,round}=fixture,clubs=[home.abbr,away.abbr];
 ok(clubs[0]!==clubs[1]&&round===state.round+1&&round>=1&&round<=14&&u32(state.seed),'Invalid career fixture or RNG');
 const scheduled=state.fullSchedule?.[round-1]?.filter(f=>f.home.abbr===home.abbr&&f.away.abbr===away.abbr&&f.round===round);
 ok(scheduled?.length===1,'Fixture not in current schedule');
 // One fixture per club per round; no extra persistent ledger needed.
 ok(clubs.every(c=>state.table[c]?.p===state.round&&state.teamGames[c]===state.round),'Fixture already played or inconsistent round');
 ok(weatherRequest.year===state.year&&weatherRequest.round===round&&weatherRequest.home.abbr===home.abbr&&weatherRequest.away.abbr===away.abbr,'Weather fixture mismatch');
 const plan=planOverride===undefined?planMidMatch(weatherRequest):planOverride;
 if(plan===null)return {mode:'legacy',reason:'noNewWeather',requiresCareerCommit:false};
 ok(weatherRequest.stage==='league'||weatherRequest.stage===undefined,'Not a league fixture');
 ok(weatherRequest.initialOvers===undefined||weatherRequest.initialOvers===20,'Pre-shortened fixture');
 ok(!weatherRequest.preTossWashout&&weatherRequest.legacyDelay==null,'Conflicting weather policy');
 const snapshot=capture(state);
 let cricketSeed=state.seed,firstClub,secondClub,toss,tossDraws=0;
 if(tossPlan&&clubs.includes(tossPlan.winner)&&['bat','bowl'].includes(tossPlan.decision)){
  const winner=tossPlan.winner===home.abbr?home:away,other=winner===home?away:home;
  firstClub=tossPlan.decision==='bat'?winner:other;secondClub=firstClub===home?away:home;
  toss={winner:tossPlan.winner,decision:tossPlan.decision};
 }else{
  cricketSeed=advance(cricketSeed);tossDraws=1;
  const draw=cricketSeed/4294967296;firstClub=draw<.5?away:home;secondClub=firstClub===home?away:home;
  const winner=Math.floor(draw*4)%2===0?home:away;
  toss={winner:winner.abbr,decision:winner===firstClub?'bat':'bowl'};
 }
 const firstInputs=makeInputs(firstClub,secondClub),secondInputs=makeInputs(secondClub,firstClub);
 const x=stage({state:{...copy(snapshot),committedFixtures:[]},fixture,year:state.year,firstInputs,secondInputs,cricketSeed,weatherRequest,deps,recordStats,planOverride:plan,prepareInnings});
 if(x.mode==='legacy')return x;
 ok(x.mode==='exceptional'&&u32(x.finalRng)&&x.requiresCareerCommit,'Invalid staged match');
 const draft=copy({table:x.patch.table,teamGames:x.patch.teamGames,playerSeasonStats:x.patch.playerSeasonStats,seed:x.finalRng});
 // Form is another native mutation and RNG consumer; do not silently omit it.
 ok(typeof stageForm==='function','Native form staging required');
 const forms=stageForm({record:copy(x.record),seed:draft.seed});
 ok(forms&&u32(forms.seed)&&Array.isArray(forms.players),'Invalid staged form result');
 const xi=new Set(Object.values(x.record.rainRecord.namedXI).flat().map(p=>p.id));
 const validForm=n=>Number.isInteger(n)&&n>=-3&&n<=3;
 ok(new Set(forms.players.map(p=>p.id)).size===forms.players.length&&forms.players.every(p=>xi.has(p.id)&&validForm(p.before)&&validForm(p.form)),'Invalid staged player forms');
 draft.seed=forms.seed;
 ok(eq(capture(state),snapshot),'Staging mutated career');
 return {mode:'exceptional',snapshot,patch:draft,forms:copy(forms.players),record:copy(x.record),toss,tossDraws,deliveryAndPreparationDraws:x.draws,requiresCareerCommit:true};
}
function commitLeagueFixture(state,staged,byId){
 ok(staged?.mode==='exceptional'&&staged.requiresCareerCommit,'No exceptional fixture to commit');
 ok(eq(capture(state),staged.snapshot),'Career changed since staging');
 const {home,away,round}=staged.record;
 ok(round===state.round+1&&[home.abbr,away.abbr].every(c=>staged.patch.table[c].p===state.round+1&&staged.patch.teamGames[c]===state.round+1),'Invalid staged round increment');
 const targets=staged.forms.map(f=>({p:byId(f.id),f}));
 ok(targets.every(({p,f})=>p&&p.id===f.id&&(p.form??0)===f.before),'Player form changed since staging');
 const patch=copy(staged.patch),record=copy({...staged.record,toss:staged.toss});
 // Plain native mutable state: all validation/copying before assignments.
 Object.assign(state,patch);
 for(const {p,f} of targets)p.form=f.form;
 return record; // Existing playNextRound owns result insertion and round advance.
}
module.exports={stageLeagueFixture,commitLeagueFixture};

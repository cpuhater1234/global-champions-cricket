'use strict';
const {stageLeagueFixture,commitLeagueFixture}=require('./league-rain-career.cjs');
const eq=(a,b)=>{if(JSON.stringify(a)!==JSON.stringify(b))throw Error('Mismatch: '+JSON.stringify([a,b]));};
const throws=(f,m)=>{let error;try{f()}catch(e){error=e;}if(!error||!error.message.includes(m))throw Error('Expected '+m);};
function verify(){
 const home={abbr:'LAN',name:'Lancashire',ground:'Old Trafford'},away={abbr:'HEA',name:'Brisbane',ground:'Gabba'},fixture={home,away,round:1};
 const row=()=>({p:0,w:0,l:0,pts:0}),players=[{id:1,form:0},{id:2,form:1}];
 const create=seed=>({seed,round:0,year:2008,fullSchedule:[[fixture]],table:{LAN:row(),HEA:row()},teamGames:{LAN:0,HEA:0},playerSeasonStats:{},results:[]});
 const weatherRequest={seed:10,year:2008,round:1,home,away,weather:{code:'COOL_DAMP'}};
 const plan={version:'gcc-midmatch-rain-v1',innings:1,events:[{atBall:24,action:'stop',minutes:120}]};
 let cases=0;
 for(const seed of [0,1,10,4294967295])for(const tossPlan of [null,{winner:'LAN',decision:'bat'},{winner:'HEA',decision:'bowl'}]){
  const state=create(seed),before=JSON.stringify(state),actualPlayers=players.map(p=>({...p}));
  const stage=({state,firstInputs,cricketSeed})=>{const draft=JSON.parse(JSON.stringify(state));for(const c of ['LAN','HEA']){draft.table[c].p++;draft.teamGames[c]++;}return {mode:'exceptional',requiresCareerCommit:true,patch:draft,finalRng:cricketSeed,draws:0,record:{home,away,round:fixture.round,rainRecord:{namedXI:{LAN:[players[0]],HEA:[players[1]]},fixture:{firstClub:firstInputs.batClub.abbr}}}};};
  const req={state,fixture,weatherRequest,tossPlan,planOverride:plan,makeInputs:(batClub,bowlClub)=>({batClub,bowlClub}),stage,stageForm:({seed})=>({seed,players:[{id:1,before:0,form:1}]})};
  const x=stageLeagueFixture(req);
  eq(JSON.stringify(state),before);eq(x.tossDraws,tossPlan?0:1);
  const cursor=tossPlan?seed:(Math.imul(seed,1664525)+1013904223)>>>0;
  eq(x.patch.seed,cursor);
  if(tossPlan)eq(x.toss,tossPlan);
  else {const draw=cursor/4294967296,first=draw<.5?'HEA':'LAN',winner=Math.floor(draw*4)%2===0?'LAN':'HEA';eq(x.toss,{winner,decision:winner===first?'bat':'bowl'});eq(x.record.rainRecord.fixture.firstClub,first);}
  const byId=id=>actualPlayers.find(p=>p.id===id);
  const stale=create(seed);stale.seed=(seed+1)>>>0;throws(()=>commitLeagueFixture(stale,x,byId),'Career changed');
  actualPlayers[0].form=2;throws(()=>commitLeagueFixture(state,x,byId),'Player form changed');actualPlayers[0].form=0;
  eq(JSON.stringify(state),before);
  eq(commitLeagueFixture(state,x,byId),{...x.record,toss:x.toss});eq(state.seed,cursor);eq(state.table.LAN.p,1);eq(actualPlayers[0].form,1);eq(state.results,[]);eq(state.round,0);
  throws(()=>commitLeagueFixture(state,x,byId),'Career changed');throws(()=>stageLeagueFixture(req),'already played');
  const fallback=create(seed);const no=stageLeagueFixture({...req,state:fallback,planOverride:null});eq(no.mode,'legacy');eq(fallback,create(seed));
  throws(()=>stageLeagueFixture({...req,state:fallback,stageForm:undefined}),'form staging required');
  eq(fallback,create(seed));cases++;
 }
 return {cases,scope:'career boundary contract with injected staged match; not native round integration'};
}
module.exports={verify};if(require.main===module)console.log(JSON.stringify(verify()));

'use strict';
const {extractNativeForm,createFormStager}=require('./native-rain-form.cjs');
const eq=(a,b,m)=>{if(JSON.stringify(a)!==JSON.stringify(b))throw Error(m);};
function verify(source){
 const native=extractNativeForm(source),home={abbr:'LAN'},away={abbr:'HEA'};
 const create=(offset)=>Array.from({length:11},(_,i)=>({id:offset+i,form:(i%7)-3}));
 const card=(club,bat,bowl)=>({club,batting:bat.map((p,i)=>({player:p,dnb:i>=7,runs:[60,35,2,18,4,10,0][i]??0,balls:i>=7?0:10,sr:[150,140,20,120,40,100,0][i]??null})),bowling:bowl.slice(4,10).map((p,i)=>({player:p,balls:i%2?6:24,wickets:i%4,economy:5+i*2}))});
 let cases=0,draws=0,missingChases=0;
 for(const seed of [0,1,2,17,42,256,65535,2147483648,4294967295])for(const reverse of [false,true])for(const missing of [false,true])for(const round of [0,7,13]){
  const clubs=[home,away],xi={LAN:create(1),HEA:create(20)},state={seed:33,round,year:2017,weatherSeed:987654};
  const [a,b]=reverse?[away,home]:[home,away];
  const first={card:card(a,xi[a.abbr],xi[b.abbr])},second=missing?null:{card:card(b,xi[b.abbr],xi[a.abbr])};
  // Saved batting orders differ from native XI ordering.
  const record={home,away,round:round+1,rainRecord:{year:state.year,fixture:{firstClub:a.abbr},first,second,namedXI:{LAN:[...xi.LAN].reverse(),HEA:[...xi.HEA].reverse()}}};
  const snapshot=JSON.stringify({state,xi,record});
  const expectedXI=JSON.parse(JSON.stringify(xi)),expectedState={...state,seed};
  const innings=clubs.map(c=>{const i=c.abbr===a.abbr?first:second;return {club:c,batting:i?.card.batting??[],bowling:i?.card.bowling??[]};});
  native(expectedState,c=>expectedXI[c.abbr])(home,away,{innings});
  const stage=createFormStager(source,{state,clubXI:c=>xi[c.abbr]});
  const result=stage({record,seed});
  eq(result.seed,expectedState.seed,'Form RNG mismatch');
  eq(result.players,clubs.flatMap(c=>expectedXI[c.abbr].map((p,i)=>({id:p.id,before:xi[c.abbr][i].form,form:p.form}))),'Player form mismatch');
  eq(JSON.stringify({state,xi,record}),snapshot,'Staging mutation');
  eq(stage({record,seed}),result,'Non-deterministic form replay');
  let cursor=seed,n=0;while(cursor!==result.seed&&n<=22){cursor=(Math.imul(cursor,1664525)+1013904223)>>>0;n++;}
  eq(cursor,result.seed,'Unexpected RNG cursor');draws+=n;
  const bad=JSON.parse(JSON.stringify(record));bad.rainRecord.namedXI.LAN[0].id=999;
  let rejected=false;try{stage({record:bad,seed});}catch(e){rejected=e.message==='Form XI mismatch';}
  eq(rejected,true,'Invalid XI accepted');
  cases++;if(missing)missingChases++;
 }
 return {cases,missingChases,draws,sourceLevel:true,compiledPlayable:false};
}
module.exports={verify};
if(require.main===module){const path=require('node:path'),{execFileSync}=require('node:child_process');const archive=path.join(__dirname,'../GCC_v117_Draft_Visual_Refinement_Source.zip');const source=execFileSync('python3',['-c','import sys,zipfile; z=zipfile.ZipFile(sys.argv[1]); sys.stdout.buffer.write(z.read("GCC_v117_Draft_Visual_Refinement_Source/v117-source/047-cricket-engine.js"))',archive],{maxBuffer:8*1024*1024}).toString('utf8');console.log(JSON.stringify(verify(source)));}

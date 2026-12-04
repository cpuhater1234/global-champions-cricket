'use strict';
// Research adapter: native form logic on isolated copies, in native XI order.
const copy=x=>JSON.parse(JSON.stringify(x));
const ok=(v,m)=>{if(!v)throw Error(m)};
const u32=n=>Number.isInteger(n)&&n>=0&&n<=0xffffffff;
function extractNativeForm(source){
 const slice=(a,b)=>{const i=source.indexOf(a),j=source.indexOf(b,i+1);ok(i>=0&&j>i&&source.indexOf(a,i+1)===-1,'Native form anchor changed: '+a);return source.slice(i,j);};
 const rng=slice('  function rng() {','  function randint(');
 const form=slice('  function formNegRoll(playerId) {','  function matchdayEsc(');
 const card=slice('  function scorecardInningsFor(scorecard,club){','  function recordMatchStats(');
 return new Function('state','clubXI',rng+'\n'+card+'\n'+form+'\nreturn updateFormForMatch;');
}
function createFormStager(source,{state,clubXI}){
 const native=extractNativeForm(source);
 return ({record,seed})=>{
  ok(u32(seed)&&record?.rainRecord,'Invalid form staging request');
  const {home,away,round,rainRecord:r}=record,first=r.fixture.firstClub;
  ok(round===state.round+1&&r.year===state.year&&[home.abbr,away.abbr].includes(first),'Form fixture mismatch');
  const clubs=[home,away],players={};
  for(const c of clubs){
   const xi=clubXI(c),named=r.namedXI[c.abbr];
   ok(Array.isArray(xi)&&xi.length===11&&Array.isArray(named)&&named.length===11,'Missing form XI');
   const ids=a=>a.map(p=>p.id).sort((a,b)=>a-b).join(',');
   ok(ids(xi)===ids(named)&&new Set(xi.map(p=>p.id)).size===11,'Form XI mismatch');
   players[c.abbr]=copy(xi);
  }
  const all=Object.values(players).flat();
  ok(new Set(all.map(p=>p.id)).size===22&&all.every(p=>Number.isInteger(p.form??0)&&Math.abs(p.form??0)<=3),'Invalid player forms');
  const before=new Map(all.map(p=>[p.id,p.form??0]));
  // A missing chase is an empty card, not invented batting or bowling.
  const innings=clubs.map(c=>{
   const i=c.abbr===first?r.first:r.second;
   return {club:c,batting:copy(i?.card?.batting??[]),bowling:copy(i?.card?.bowling??[])};
  });
  const shadow={seed,year:state.year,round:state.round,weatherSeed:state.weatherSeed};
  native(shadow,c=>players[c.abbr])(home,away,{innings});
  return {seed:shadow.seed,players:all.map(p=>({id:p.id,before:before.get(p.id),form:p.form??0}))};
 };
}
module.exports={extractNativeForm,createFormStager};

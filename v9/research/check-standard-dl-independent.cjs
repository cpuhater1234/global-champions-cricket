'use strict';
// Independently calculated integer targets from the published Standard Edition
// formula (ICC 2013-14, 6.3 sections 5.5-5.6; result descriptions 6.4).
const {adjudicateDL}=require('./standard-dl-adjudication.cjs');
const {rows}=require('./standard-dl-resource-candidate.json');
function verify(){
 const lookup=(b,w)=>w===10?0:rows[b][w],provider={lookup,g50:245};
 const innings=(initialLimit,balls,runs,wickets=0,stopped=false,reductions=[])=>({initialLimit,balls,runs,wickets,stopped,reductions});
 const target=(score,a,b)=>Number(b<a?BigInt(score)*BigInt(b)/BigInt(a):BigInt(score)+BigInt(b-a)*245n/1000n)+1;
 const check=(x,y,label)=>{if(JSON.stringify(x)!==JSON.stringify(y))throw Error(label+': '+JSON.stringify([x,y]));};
 let allocationCases=0,less=0,equal=0,greater=0;
 for(let a=5;a<=20;a++)for(let b=5;b<=20;b++)for(const score of [0,1,20,49,100,180,199,250,350,999]){
  const x=adjudicateDL(provider,{first:innings(a*6,a*6,score),second:innings(b*6,0,0)});
  const r1=lookup(a*6,0),r2=lookup(b*6,0),t=target(score,r1,r2);
  check([x.status,x.target,x.par],['inProgress',t,t-1],'allocation '+a+'/'+b+'/'+score);
  allocationCases++;if(r2<r1)less++;else if(r2===r1)equal++;else greater++;
 }
 const first=innings(120,120,180,6);
 const outcomes=[];
 const cases=[
  {name:'rain defeat',second:innings(120,60,81,2,true),status:'win',winner:'first',margin:{value:1,unit:'runs'},target:83,nrr:{first:{runs:82,balls:60},second:{runs:81,balls:60}}},
  {name:'rain tie',second:innings(120,60,82,2,true),status:'tie',winner:null,margin:null,target:83,nrr:{first:{runs:82,balls:60},second:{runs:82,balls:60}}},
  {name:'rain victory',second:innings(120,60,83,2,true),status:'win',winner:'second',margin:{value:1,unit:'runs'},target:83,nrr:{first:{runs:82,balls:60},second:{runs:83,balls:60}}},
  {name:'under five overs',second:innings(120,29,50,1,true),status:'noResult',winner:null,margin:null,nrr:null},
  {name:'no chase',second:null,status:'noResult',winner:null,margin:null,nrr:null},
  {name:'shortened chase completed',second:innings(90,90,142,5),status:'win',winner:'first',margin:{value:1,unit:'runs'},target:144,nrr:{first:{runs:143,balls:90},second:{runs:142,balls:90}}},
  {name:'shortened chase won',second:innings(90,85,144,4),status:'win',winner:'second',margin:{value:6,unit:'wickets'},target:144,nrr:{first:{runs:143,balls:90},second:{runs:144,balls:85}}}
 ];
 for(const c of cases){const x=adjudicateDL(provider,{first,second:c.second});for(const k of ['status','winner','margin','nrr','target'])if(Object.hasOwn(c,k))check(x[k],c[k],c.name+' '+k);outcomes.push(c.name);}
 return {allocationCases,less,equal,greater,outcomes,passed:allocationCases+outcomes.length};
}
module.exports={verify};if(require.main===module)console.log(JSON.stringify(verify()));

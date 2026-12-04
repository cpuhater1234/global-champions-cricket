'use strict';
const assert=require('node:assert/strict');
const {rows}=require('./standard-dl-resource-candidate.json');
const {provider,digest}=require('./standard-dl-provider.cjs');
const {adjudicateDL}=require('./standard-dl-adjudication.cjs');
// Structural candidate validation only; does not establish independent provenance.
const p=provider(rows,digest(rows));
const innings=(runs,balls,wickets,extra={})=>({runs,balls,wickets,initialLimit:120,stopped:false,reductions:[],...extra});
const first=innings(180,120,6);
const reduction={balls:60,wickets:2,runs:70,newLimit:90};
const cases=[
 ['normal chase',first,innings(181,112,4),'win','second',181,6],
 ['normal tie',first,innings(180,120,6),'tie',null,181,null],
 ['pre-start shortening',first,innings(103,55,2,{initialLimit:60}),'win','second',103,8],
 ['mid-chase reduction',first,innings(136,89,4,{reductions:[reduction]}),'win','second',136,6],
 ['rain winner',first,innings(90,60,2,{stopped:true}),'win','second',83,8],
 ['rain tie',first,innings(82,60,2,{stopped:true}),'tie',null,83,null],
 ['rain loss',first,innings(80,60,2,{stopped:true}),'win','first',83,2],
 ['below minimum',first,innings(75,29,0,{stopped:true}),'noResult',null,undefined,null],
 ['early completed chase',innings(30,120,10),innings(31,15,0),'win','second',31,10],
 ['first shortened',innings(180,60,5,{initialLimit:60}),innings(241,110,5),'win','second',241,5],
 ['first rain stop below minimum',innings(50,25,2,{stopped:true}),null,'noResult',null,undefined,null],
 ['ongoing chase',first,innings(70,60,2),'inProgress',undefined,181,null],
 ['immediate win on reduction',first,innings(140,60,2,{reductions:[{...reduction,runs:140}]}),'win','second',136,8],
 ['multiple reductions',first,innings(136,89,4,{reductions:[{balls:36,wickets:1,runs:40,newLimit:108},{balls:72,wickets:3,runs:90,newLimit:90}]}),'win','second',136,6],
 ['first innings stopped',innings(80,60,3,{stopped:true}),innings(93,50,2,{initialLimit:60}),'win','second',93,8]
];
for(const [label,a,b,status,winner,target,margin] of cases){
 const x=adjudicateDL(p,{first:a,second:b});
 assert.equal(x.status,status,label);
 assert.equal(x.winner,winner,label);
 assert.equal(x.target,target,label);
 assert.equal(x.margin?.value??null,margin,label);
}
const stop=adjudicateDL(p,{first,second:innings(90,60,2,{stopped:true})});
assert.deepEqual(stop.nrr,{first:{runs:82,balls:60},second:{runs:90,balls:60}});
assert.equal(stop.margin.unit,'runs');
const reduced=adjudicateDL(p,{first,second:innings(136,89,4,{reductions:[reduction]})});
assert.deepEqual(reduced.nrr,{first:{runs:135,balls:90},second:{runs:136,balls:89}});
assert.equal(reduced.margin.unit,'wickets');
const invalid=[
 {first,second:innings(160,91,4,{reductions:[reduction]})},
 {first,second:innings(160,90,4,{reductions:[{...reduction,newLimit:59}]})},
 {first,second:innings(150,80,4,{reductions:[{...reduction,runs:140}]})},
 {first,second:innings(180,120,4,{stopped:true})},
 {first,second:innings(181,0,0)},
 {first,second:innings(160,90,4,{reductions:[{...reduction,wickets:5}]})}
];
for(const input of invalid)assert.throws(()=>adjudicateDL(p,input));
console.log(JSON.stringify({scenarioChecks:cases.length,invalidCasesRejected:invalid.length,nrrAssertions:2,sourceVerifiedIndependently:false}));

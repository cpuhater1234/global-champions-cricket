'use strict';
// Research-only transactional preparation. A synchronous native adapter must
// use the supplied random function for every preparation draw, not career RNG.
const clone=x=>JSON.parse(JSON.stringify(x));
const ok=(v,m)=>{if(!v)throw Error(m)};
const ids=a=>JSON.stringify(a.map(p=>p.id));
function prepare({inputs,seed,inningsNumber,first,prepareInnings}){
 ok(Number.isSafeInteger(seed)&&seed>=0&&seed<=0xffffffff,'Invalid preparation seed');
 ok(inningsNumber===1||inningsNumber===2,'Invalid innings number');
 if(prepareInnings===undefined)return {inputs:clone(inputs),seed,draws:0};
 ok(typeof prepareInnings==='function','Invalid preparation callback');
 let cursor=seed,draws=0,active=true;
 const random=()=>{ok(active,'Preparation RNG expired');draws++;cursor=(Math.imul(cursor,1664525)+1013904223)>>>0;return cursor/4294967296;};
 const template=clone(inputs);let result;
 try{result=prepareInnings({inningsNumber,first:first===undefined?null:clone(first),inputs:clone(template),random});}finally{active=false;}
 ok(result&&typeof result==='object'&&!Object.hasOwn(result,'R')&&!Object.hasOwn(result,'random')&&!result.context?.rainEvents,'Invalid prepared inputs');
 ok(result.batClub?.abbr===template.batClub.abbr&&result.bowlClub?.abbr===template.bowlClub.abbr&&Array.isArray(result.order)&&Array.isArray(result.bowlers)&&ids(result.order)===ids(template.order)&&ids(result.bowlers)===ids(template.bowlers),'Preparation changed match XIs');
 for(const key of ['inningsOvers','chasing','target'])ok(result.context?.[key]===template.context?.[key],'Preparation changed match context: '+key);
 ok(result.estimate&&result.batProfile&&result.bowlProfile,'Incomplete prepared inputs');
 return {inputs:clone(result),seed:cursor,draws};
}
module.exports={prepare};

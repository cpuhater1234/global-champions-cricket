'use strict';
// Research-only adapter: use the actual native estimator and bowling plan.
function extractNativePreparation(source){
 const slice=(a,b)=>{const i=source.indexOf(a),j=source.indexOf(b,i+1);if(i<0||j<=i||source.indexOf(a,i+1)!==-1)throw Error('Native anchor changed: '+a);return source.slice(i,j);};
 const rng=slice('  function rng() {','  function randint(');
 const section=slice('  function clubXI(c) {','  // A successful chase can clear the target');
 const order=slice('  function matchBattingOrder(club) {','  function allocateRuns(');
 const a='  function innings(batClub,bowlClub,ground,context={}){',b='  function estimateInnings(';
 const original=section.slice(section.indexOf(a),section.indexOf(b));
 if(!original||original.split('return window.GCC8_DELIVERY.play({').length!==2||original.split(',random:rng,R});').length!==2)throw Error('Native innings call changed');
 const prepared=original.replace(a,'  function prepareNativeInputs(batClub,bowlClub,ground,context={}){').replace('return window.GCC8_DELIVERY.play({','return {').replace(',random:rng,R});','};');
 return function bind({state,R,window,byId,bestXI,userProfileXI,selectedBattingOrder,WEATHER_TYPES}){
  const create=new Function('state','R','window','byId','bestXI','userProfileXI','selectedBattingOrder','WEATHER_TYPES',rng.replace('function rng()','function nativeRng()')+'\nlet scopedRandom=null;function rng(){return scopedRandom?scopedRandom():nativeRng();}\n'+section+'\n'+order+'\n'+prepared+'\nreturn {innings,matchBattingOrder,clubXI,prepareInnings({inputs,random}){if(scopedRandom)throw Error("Reentrant native preparation");scopedRandom=random;try{return prepareNativeInputs(inputs.batClub,inputs.bowlClub,inputs.ground,inputs.context);}finally{scopedRandom=null;}}};');
  return create(state,R,window,byId,bestXI,userProfileXI,selectedBattingOrder,WEATHER_TYPES);
 };
}
module.exports={extractNativePreparation};

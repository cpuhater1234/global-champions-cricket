// Dispatcher helpers. Real rain playback is a normal matchReveal state,
// with a separate version so older save validators fail closed.
function isRainResult(r){return r?.kind==='rainMatchV1';}
function rainView(r){return window.GCC8_RAIN_SHADOW.committedView(r,s,R);}
function rainMatchState(r,returnView,snapshot){
 const frames=rainView(r).frames,last=frames.length-1;
 if(last<0)throw Error('Rain playback has no frames');
 if(snapshot){
  if(snapshot.presentationVersion!==4||!Number.isInteger(snapshot.count)||snapshot.count<0||snapshot.count>last||snapshot.year!==s.year||snapshot.reference?.type!=='regular'||snapshot.reference.round!==r.round||snapshot.returnView!=='result'||!Number.isInteger(snapshot.speedIndex)||snapshot.speedIndex<0||snapshot.speedIndex>2||typeof snapshot.running!=='boolean')throw Error('Invalid rain playback recovery');
  return {...snapshot,preMatch:false};
 }
 return {count:0,preMatch:false,presentationVersion:4,speedIndex:0,running:true,year:s.year,reference:matchReference(r),returnView};
}
function rainStage(){
 if(!isRainResult(ui.result))return null;
 if(ui.view==='result'){
  const next=G.nextUserFixture(),needsSide=!!next&&!!X.nextCommitment(),opponent=next?(next.home.abbr===s.userClub.abbr?next.away:next.home):null;
  return {screen:'rainResult',body:{top:{year:s.year,nextAction:needsSide?'nameSide':'matchday',nextLabel:needsSide?'Name the side':next?'Next match':'League wrap-up'},data:rainView(ui.result).result,ladder:ui.result.ladderAfter,continuation:{kicker:next?'UP NEXT · ROUND '+next.round:'LEAGUE COMPLETE',headline:next?opponent.name+' · '+(next.home.abbr===s.userClub.abbr?'Home':'Away'):'Fourteen fixtures complete',deed:X.matchDeed?.(ui.result)||'',advice:next?X.nextCommitment():''}}};
 }
 if(ui.view==='matchReveal'&&ui.match?.presentationVersion===4){
  const frames=rainView(ui.result).frames,m=ui.match;
  return {screen:'rainBroadcast',body:{data:frames[m.count],playback:{index:m.count,length:frames.length,running:m.running,speed:[1,2,4][m.speedIndex]}}};
 }
 return null;
}

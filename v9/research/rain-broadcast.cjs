'use strict';
// Research-only playback adapter. No final result or future rain is revealed
// until its corresponding playback boundary. No RNG or career writes.
const {validNativeRainResult}=require('./native-rain-save-bridge.cjs');
const ok=(v,m)=>{if(!v)throw Error(m)};
const overs=b=>Math.floor(b/6)+'.'+b%6;
function rainFrames(r,fixture,year,ids,deps){
 ok(validNativeRainResult(r,fixture,year,ids,deps),'Invalid rain result');
 const rr=r.rainRecord,first=rr.first,second=rr.second;
 const firstClub=rr.fixture.firstClub,secondClub=firstClub===rr.fixture.home?rr.fixture.away:rr.fixture.home;
 const frames=[];
 const inningsRecord=(i,limit)=>({runs:i.total,balls:i.balls,wickets:i.wickets,initialLimit:limit,stopped:!!i.rain?.stopped,reductions:(i.rain?.events||[]).filter(e=>e.action==='reduce').map(e=>({balls:e.atBall,wickets:e.wickets,runs:e.total,newLimit:e.newOvers*6}))});
 const firstRecord=inningsRecord(first,rr.firstLimit);
 function play(i,n,initialLimit){
  if(!i)return;
  const club=n?secondClub:firstClub;
  let limit=initialLimit,total=0,balls=0,wickets=0,revised=false,closed=false,paused=false;
  const reductions=[];
  const chase=(stopped=false)=>deps.adjudicateDL(deps.provider,{first:firstRecord,second:{runs:total,balls,wickets,initialLimit,stopped,reductions}});
  let target=n?chase().target:null;
  if(n)ok(Number.isSafeInteger(target),'Initial chase target unavailable');
  function emit(kind,extra={}){
   const needed=target===null?null:Math.max(0,target-total);
   const remaining=closed?0:Math.max(0,limit-balls);
   frames.push({kind,innings:n,club,total,wickets,balls,overs:overs(balls),allocation:limit/6,target,revised,paused,closed,
    needed:closed||!n?null:needed,remaining,requiredRate:!closed&&n&&remaining&&needed>0?needed*6/remaining:null,...extra});
  }
  const events=i.rain?.events||[];
  const handle=after=>{
   for(const e of events.filter(e=>e.after===after)){
    ok(e.atBall===balls&&e.total===total&&e.wickets===wickets,'Rain boundary mismatch');
    paused=true;emit('rainDelay');
    if(e.action==='stop'){
     paused=false;closed=true;
     if(n&&rr.finalReduction){
      const x=rr.finalReduction;reductions.push(x);limit=x.newLimit;target=chase().target;revised=true;
      emit('rainReductionWin',{outcome:rr.outcome.status,par:null,method:rr.outcome.method});
     }else if(n||!second){
      emit('rainEnd',{outcome:rr.outcome.status,par:rr.adjudication.rainStop?rr.adjudication.par:null,method:rr.outcome.method});
     }else emit('rainInningsEnd');
    }else if(e.action==='reduce'){
     paused=false;limit=e.newOvers*6;revised=true;
     if(n){reductions.push({balls,wickets,runs:total,newLimit:limit});target=chase().target;ok(Number.isSafeInteger(target)&&target>total,'Invalid continuing chase target');}
     emit('rainResume',{minutes:e.minutes??null});
    }else if(e.action==='resume'){paused=false;emit('rainResume',{minutes:e.minutes??null});}
    else throw Error('Unknown rain action');
   }
  };
  emit('inningsStart');handle(0);
  for(const [idx,d] of i.deliveries.entries()){
   ok(!closed,'Delivery after terminal rain');
   total+=d.runs;balls+=d.legal?1:0;wickets+=d.wicket?1:0;
   emit('ball',{logIndex:idx});handle(idx+1);
  }
  if(!closed){closed=true;emit('inningsEnd',n?{outcome:rr.outcome.status,method:rr.outcome.method}:{});}
 }
 play(first,0,rr.firstLimit);play(second,1,rr.secondLimit);
 return frames;
}
function broadcastData(frame){
 const f=frame;
 const heading={inningsStart:'Innings begins',ball:'Live play',rainDelay:'Rain stops play',rainResume:'Play resumes',rainEnd:'No further play',rainInningsEnd:'Innings closed by rain',rainReductionWin:'Target reached after reduction',inningsEnd:'Innings complete'}[f.kind];
 const context=f.closed?f.kind==='rainReductionWin'?'Revised target reached.':f.kind.startsWith('rain')?'No further deliveries.':'Innings complete.':f.paused?'Play suspended.':f.target===null?'Batting first.':f.needed===0?'Target reached.':f.needed+' needed from '+f.remaining+' balls';
 return {heading,context,club:f.club,weatherEvent:f.kind.startsWith('rain'),score:f.wickets===10?f.total+' all out':f.total+'/'+f.wickets,overs:f.overs,allocation:f.allocation,target:f.target,revised:f.revised,remaining:f.closed?null:f.remaining,requiredRate:f.requiredRate===null?null:f.requiredRate.toFixed(2),par:f.par??null,outcome:f.outcome??null,method:f.method==='standardDL'?'D/L Standard':null};
}
module.exports={rainFrames,broadcastData};

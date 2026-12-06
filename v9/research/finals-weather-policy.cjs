'use strict';
// Research-only GCC finals progression policy, distinct from the match result.
function finalsPolicy(input){
  const fail=(ok,reason)=>{if(!ok)throw Error(reason)};
  const {stage,teams,day,dayExhausted,superOverPossible,tossMade,match,continuation}=input;
  fail(['semiFinal','grandFinal'].includes(stage),'Invalid finals stage');
  fail(Array.isArray(teams)&&teams.length===2&&teams.every(t=>typeof t.club==='string'&&t.club&&Number.isInteger(t.rank)&&t.rank>=1&&t.rank<=4)&&teams[0].club!==teams[1].club&&teams[0].rank!==teams[1].rank,'Two distinct qualified clubs and frozen league positions are required');
  fail(day===1||day===2,'Invalid finals day');
  fail([dayExhausted,superOverPossible,tossMade].every(x=>typeof x==='boolean'),'Invalid play availability');
  fail(match&&['inProgress','win','tie','noResult'].includes(match.status),'Invalid match state');
  fail(match.status==='win'?tossMade&&teams.some(t=>t.club===match.winner):match.winner===null,'Invalid match winner');
  fail(!['tie','inProgress'].includes(match.status)||tossMade,'A match cannot be in progress or tied before the toss');
  fail(!superOverPossible||match.status==='tie','Super Over is available only for a tied match');
  if(match.status==='win')return {action:'decided',qualifiedClub:match.winner,basis:'matchResult',matchStatus:'win',champion:stage==='grandFinal'?match.winner:null};
  if(match.status==='tie'&&superOverPossible)return {action:'superOver',qualifiedClub:null,basis:null,matchStatus:'tie',champion:null};
  if(!dayExhausted)return {action:'awaitPlay',qualifiedClub:null,basis:null,matchStatus:match.status,champion:null};
  if(day===1){
    if(tossMade){
      fail(continuation&&Number.isInteger(continuation.committedOvers)&&continuation.committedOvers>=10&&continuation.committedOvers<=20,'Committed finals allocation is required');
      fail(continuation.pendingOvers===null||(Number.isInteger(continuation.pendingOvers)&&continuation.pendingOvers>=10&&continuation.pendingOvers<continuation.committedOvers),'Invalid proposed allocation');
      return {action:'reserveDay',nextDay:2,resume:'continueMatch',retainToss:true,retainXI:true,retainScorecard:true,allocatedOvers:continuation.committedOvers,discardUnplayedReduction:continuation.pendingOvers!==null,qualifiedClub:null,basis:null,matchStatus:match.status,champion:null};
    }
    return {action:'reserveDay',nextDay:2,resume:'newToss',retainToss:false,retainXI:false,retainScorecard:false,allocatedOvers:20,discardUnplayedReduction:false,qualifiedClub:null,basis:null,matchStatus:match.status,champion:null};
  }
  fail(match.status==='tie'||match.status==='noResult','Match must be adjudicated before applying the final fallback');
  const higher=teams.reduce((a,b)=>a.rank<b.rank?a:b).club;
  return {action:'decided',qualifiedClub:higher,basis:'leaguePosition',matchStatus:match.status,champion:stage==='grandFinal'?higher:null};
}
module.exports={finalsPolicy,minimumBalls:60};

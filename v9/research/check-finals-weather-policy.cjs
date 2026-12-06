'use strict';
const {finalsPolicy}=require('./finals-weather-policy.cjs');
function runTests(decide){
 const eq=(actual,expected)=>{if(JSON.stringify(actual)!==JSON.stringify(expected))throw Error(JSON.stringify({actual,expected}))};
 const base={stage:'semiFinal',teams:[{club:'B',rank:4},{club:'A',rank:1}],day:1,dayExhausted:true,superOverPossible:false,tossMade:true,match:{status:'noResult',winner:null},continuation:{committedOvers:20,pendingOvers:null}};
 const evaluate=(overrides={})=>decide({...base,...overrides});
 const tests=[
 ['on-field result overrides league position',()=>{let r=evaluate({match:{status:'win',winner:'B'}});eq([r.qualifiedClub,r.basis,r.matchStatus,r.champion],['B','matchResult','win',null])}],
 ['Grand Final on-field result crowns actual winner',()=>eq(evaluate({stage:'grandFinal',match:{status:'win',winner:'B'}}).champion,'B')],
 ['tied game goes to Super Over even on reserve day',()=>eq(evaluate({day:2,match:{status:'tie',winner:null},superOverPossible:true}).action,'superOver')],
 ['no result does not trigger an invented Super Over',()=>eq(evaluate({dayExhausted:false}).action,'awaitPlay')],
 ['unfinished scheduled day awaits play',()=>eq(evaluate({dayExhausted:false,match:{status:'inProgress',winner:null}}).action,'awaitPlay')],
 ['reserve day after toss keeps existing match',()=>{let r=evaluate();eq([r.action,r.resume,r.retainToss,r.retainXI,r.retainScorecard,r.allocatedOvers],['reserveDay','continueMatch',true,true,true,20])}],
 ['reserve day before toss permits a fresh toss',()=>{let r=evaluate({tossMade:false,continuation:null});eq([r.resume,r.retainToss,r.retainXI,r.retainScorecard],['newToss',false,false,false])}],
 ['unplayed reduction is not committed',()=>{let r=evaluate({continuation:{committedOvers:20,pendingOvers:17}});eq([r.allocatedOvers,r.discardUnplayedReduction],[20,true])}],
 ['played reduced allocation stays committed',()=>{let r=evaluate({continuation:{committedOvers:17,pendingOvers:null}});eq([r.allocatedOvers,r.discardUnplayedReduction],[17,false])}],
 ['reserve day washout advances higher seed, not a fake win',()=>{let r=evaluate({day:2});eq([r.qualifiedClub,r.basis,r.matchStatus,r.champion],['A','leaguePosition','noResult',null])}],
 ['reserve day Grand Final washout crowns higher seed',()=>{let r=evaluate({stage:'grandFinal',day:2});eq([r.champion,r.basis,r.matchStatus],['A','leaguePosition','noResult'])}],
 ['unresolved Super Over preserves tie in scorebook',()=>{let r=evaluate({stage:'grandFinal',day:2,match:{status:'tie',winner:null}});eq([r.champion,r.matchStatus],['A','tie'])}],
 ['rank fallback independent of home/away ordering',()=>eq(evaluate({day:2,teams:[...base.teams].reverse()}).qualifiedClub,'A')],
 ['completed result never schedules a reserve day',()=>eq(evaluate({dayExhausted:false,match:{status:'win',winner:'A'}}).action,'decided')],
 ['reserve day cannot silently settle an unfinished match',()=>{let threw=false;try{evaluate({day:2,match:{status:'inProgress',winner:null}})}catch(e){threw=true};eq(threw,true)}],
 ['invalid foreign winner rejected',()=>{let threw=false;try{evaluate({match:{status:'win',winner:'C'}})}catch(e){threw=true};eq(threw,true)}],
 ['no result cannot carry a winner',()=>{let threw=false;try{evaluate({match:{status:'noResult',winner:'B'}})}catch(e){threw=true};eq(threw,true)}],
 ['duplicate league positions rejected',()=>{let threw=false;try{evaluate({teams:[{club:'A',rank:1},{club:'B',rank:1}]})}catch(e){threw=true};eq(threw,true)}],
 ['unverified five-over finals allocation rejected',()=>{let threw=false;try{evaluate({continuation:{committedOvers:5,pendingOvers:null}})}catch(e){threw=true};eq(threw,true)}],
 ['Super Over cannot replace an abandoned no-result match',()=>{let threw=false;try{evaluate({superOverPossible:true})}catch(e){threw=true};eq(threw,true)}],
 ];
 for(const [name,test] of tests){test();}return {checks:tests.length,names:tests.map(t=>t[0])};
}
const results=runTests(finalsPolicy);for(const n of results.names)console.log('PASS',n);console.log(results.checks+' checks passed');

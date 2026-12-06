'use strict';
const fs=require('node:fs'),vm=require('node:vm'),assert=require('node:assert/strict');
function extract(s,a,b){const i=s.indexOf(a),j=s.indexOf(b,i);assert(i>=0&&j>i);return s.slice(i,j);}
const old=fs.readFileSync(process.argv[2],'utf8'),fresh=fs.readFileSync(process.argv[3],'utf8');
const teams={A:Array.from({length:11},(_,i)=>({id:i+1})),B:Array.from({length:11},(_,i)=>({id:i+21}))};
function runtime(s){const state={playerSeasonStats:{}};const c={state,window:{},clubXI:club=>teams[club.abbr]};vm.createContext(c);if(s.includes('window.GCC8_PARTICIPATION='))vm.runInContext(extract(s,'/* Research-only player participation.','window.GCC8_DELIVERY=(()=>'),c);vm.runInContext(extract(s,'function emptyPlayerStat()','function matchBattingOrder(')+extract(s,'function recordMatchStats(','function playerImpact(')+'\nthis.record=recordMatchStats;',c);return c;}
const a=runtime(old),b=runtime(fresh),A={abbr:'A'},B={abbr:'B'},named=club=>({tossMade:true,namedXI:teams[club.abbr]}),pre={tossMade:false,namedXI:[]};
const card=(club,score=0,balls=0)=>teams[club.abbr].map((player,i)=>({player,runs:i===0?score:0,balls:i===0?balls:0,fours:0,sixes:0,dnb:i>1,dismissal:i>1?'did not bat':'not out'}));
const bowl=(club,runs,balls,wickets=0)=>[{player:teams[club.abbr][5],runs,balls,wickets}];
let checks=0;function test(name,fn){fn();checks++;console.log('PASS',name);}function reset(c){c.state.playerSeasonStats={};}const snapshot=c=>JSON.parse(JSON.stringify(c.state.playerSeasonStats));
test('pre-toss abandonment adds no appearances',()=>{reset(b);b.record(A,[],[],pre);b.record(B,[],[],pre);assert.deepEqual(snapshot(b),{});});
test('post-toss washout counts named XI but no innings',()=>{reset(b);b.record(A,[],[],named(A));b.record(B,[],[],named(B));const ss=snapshot(b);assert.equal(Object.keys(ss).length,22);assert(Object.values(ss).every(s=>s.matches===1&&s.innings===0&&s.balls===0&&s.bestBowlingRuns===null));});
test('partially played match keeps actual runs and appearances',()=>{reset(b);b.record(A,card(A,20,12),[],named(A));b.record(B,[],bowl(B,20,12),named(B));const s=snapshot(b);assert.equal(s[1].runs,20);assert.equal(s[1].balls,12);assert.equal(s[1].innings,1);assert.equal(s[2].innings,1);assert.equal(s[3].innings,0);assert.equal(s[26].bowlBalls,12);assert.equal(s[26].runsConceded,20);assert.equal(s[21].innings,0);assert(Object.values(s).every(x=>x.matches===1));});
test('illegal-delivery-only play counts actual scorebook entry',()=>{reset(b);b.record(A,card(A),[],named(A));b.record(B,[],bowl(B,1,0),named(B));const s=snapshot(b);assert.equal(s[1].innings,1);assert.equal(s[26].runsConceded,1);assert.equal(s[26].bowlBalls,0);});
test('pre-toss scorecard rejected atomically',()=>{reset(b);assert.throws(()=>b.record(A,card(A),[],pre),/Pre-toss/);assert.deepEqual(snapshot(b),{});});
test('duplicate/foreign player rows rejected before mutation',()=>{reset(b);assert.throws(()=>b.record(A,[],[...bowl(A,5,6),...bowl(A,5,6)],named(A)),/duplicated/);assert.throws(()=>b.record(A,[],bowl(B,5,6),named(A)),/outside/);assert.deepEqual(snapshot(b),{});});
test('invalid named XI rejected',()=>{reset(b);assert.throws(()=>b.record(A,[],[],{tossMade:true,namedXI:teams.A.slice(0,10)}),/named XI/);assert.deepEqual(snapshot(b),{});});
test('DNB with scored runs and incomplete batting card rejected',()=>{reset(b);const c=card(A);c[3].runs=1;assert.throws(()=>b.record(A,c,[],named(A)),/batting participation/);assert.throws(()=>b.record(A,c.slice(0,2),[],named(A)),/Incomplete/);assert.deepEqual(snapshot(b),{});});
test('named XI is frozen rather than read from current selection',()=>{reset(b);const changed=[...teams.A.slice(0,10),{id:99}];b.record(A,[],[],{tossMade:true,namedXI:changed});assert.equal(snapshot(b)[99].matches,1);assert(!snapshot(b)[11]);});
reset(a);reset(b);for(let i=0;i<1000;i++){const bat=card(A,i%90,i%60),bow=bowl(A,i%35,18,i%4);a.record(A,bat,bow);b.record(A,bat,bow);assert.deepEqual(snapshot(b),snapshot(a));}
// Exercise actual compiled delivery engine, including a stop before first ball.
const ctx={window:{}};vm.createContext(ctx);vm.runInContext(extract(fresh,'/* GCC shortened-innings research.','</script>'),ctx);const runtimeDelivery=ctx.window.GCC8_DELIVERY;
const R={isKeeper:p=>p.role==='WK',bowlingWorkload:p=>p.workload,bowlPhaseScore:(p,phase)=>p.bowl+({newBall:1,middle:0,death:2}[phase]||0),batPhaseScore:(p,phase)=>p.bat+({powerplay:2,middle:0,death:1}[phase]||0),battingPositionFit:()=>100,bowlingStyle:p=>p.style};
const players=club=>teams[club.abbr].map((p,i)=>({...p,name:`Player ${p.id}`,role:i===0?'WK':'OTHER',workload:i>=5?4:0,bat:90-i*2,bowl:55+i*3,keeping:i===0?88:20,style:i%2?'SPIN':'PACE',power:80}));
let actual=0;for(let seed=1;seed<=40;seed++)for(const atBall of [0,1,5,13,29,60]){
 let state=seed;const random=()=>((state=(Math.imul(state,1664525)+1013904223)>>>0)/4294967296),order=players(A),bowlers=players(B);
 const i=runtimeDelivery.play({batClub:{...A,name:'Batting XI'},bowlClub:{...B,name:'Bowling XI'},order,bowlers,estimate:{pp:54,mid:72,death:44,wickets:6,bowlingPlan:Array.from({length:20},(_,i)=>bowlers[5+i%5].id)},batProfile:{powerplayBat:80,middleBat:80,finishing:80},bowlProfile:{newBall:80,middleBowl:80,death:80},context:{rainEvents:[{atBall,action:'stop',minutes:30}]},random,R});
 reset(b);b.record(A,i.card.batting,[],named(A));b.record(B,[],i.card.bowling,named(B));const s=snapshot(b),sum=(club,k)=>teams[club.abbr].reduce((n,p)=>n+s[p.id][k],0);assert.equal(sum(A,'runs')+i.card.extras,i.total);assert.equal(sum(B,'bowlBalls'),i.balls);assert.equal(sum(A,'outs'),i.wickets);assert.equal(sum(A,'innings'),i.card.batting.filter(p=>!p.dnb).length);assert.equal(sum(B,'innings'),0);assert.equal(sum(A,'matches'),11);assert.equal(sum(B,'matches'),11);if(atBall===0){assert.equal(sum(A,'innings'),0);assert.equal(sum(B,'bowlBalls'),0);}actual++;
}
console.log(JSON.stringify({checks,legacyUpdatesIdentical:1000,actualDeliveryScorecards:actual}));

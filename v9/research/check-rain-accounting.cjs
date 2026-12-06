'use strict';
const assert=require('node:assert/strict'),fs=require('node:fs'),vm=require('node:vm');
const [oldFile,newFile]=process.argv.slice(2);
const original=fs.readFileSync(oldFile,'utf8'),candidate=fs.readFileSync(newFile,'utf8');
function extract(s,a,b){const i=s.indexOf(a),j=s.indexOf(b,i);assert(i>=0&&j>i);return s.slice(i,j);}
function runtime(s){const state={table:{},teamGames:{}};const ctx={window:{},state};vm.createContext(ctx);if(s.includes('window.GCC8_MATCH_OUTCOME='))vm.runInContext(extract(s,'/* GCC rain result contract.','window.GCC8_DELIVERY=(()=>'),ctx);vm.runInContext(extract(s,'function nrrBalls(inn)','function resultMarginText(')+'\nthis.apply=updateTableNumbers;',ctx);return ctx;}
const old=runtime(original),now=runtime(candidate),R=now.window.GCC8_MATCH_OUTCOME;
const A={abbr:'A'},B={abbr:'B'},inn=(total,balls,wickets=3,allocatedOvers=20)=>({total,balls,wickets,allocatedOvers});
const first=inn(180,120),chase=inn(181,110);
const input=(first,second,more={})=>({firstClub:'A',secondClub:'B',first,second,...more});
const adj=(first,second,kind,value,method='standardDL')=>({kind,value,method,source:'Synthetic test vector; not a calculated DLS result',firstRuns:first.total,secondBalls:second.balls,secondWickets:second.wickets,secondLimit:second.allocatedOvers*6});
const decide=(...args)=>JSON.parse(JSON.stringify(R.decide(input(...args))));
const blank=c=>({club:c,p:0,w:0,l:0,pts:0,nrr:0,runsFor:0,runsAgainst:0,ballsFor:0,ballsAgainst:0});
function reset(ctx){ctx.state.table={A:blank(A),B:blank(B)};ctx.state.teamGames={A:0,B:0};}
function apply(o){now.apply(A,B,null,null,null,o);}
let checks=0;
function test(label,fn){fn();checks++;console.log('PASS',label);}
reset(now);reset(old);
test('ordinary chase uses wickets and balls remaining',()=>{const o=decide(first,chase);assert.equal(o.winner,'B');assert.deepEqual(o.margin,{value:7,unit:'wickets',ballsRemaining:10});});
test('ordinary loss uses runs',()=>assert.deepEqual(decide(first,inn(160,120)).margin,{value:20,unit:'runs'}));
test('early all-out uses full allocation',()=>assert.deepEqual(decide(first,inn(80,57,10)).nrr.B,{runs:80,balls:120}));
test('same reduced allocation before play needs no adjustment',()=>assert.equal(decide(inn(80,60,2,10),inn(81,48,2,10)).winner,'B'));
test('abandoned before play',()=>assert.equal(decide(null,null,{termination:'rain'}).status,'noResult'));
test('incomplete first innings is no result',()=>assert.equal(decide(inn(70,40),null,{termination:'rain'}).status,'noResult'));
test('4.5 overs above par is still no result',()=>{const b=inn(70,29);assert.equal(decide(first,b,{termination:'rain',adjustment:adj(first,b,'par',55)}).status,'noResult');});
test('5 overs above par wins by runs',()=>{const b=inn(60,30);const o=decide(first,b,{termination:'rain',adjustment:adj(first,b,'par',55)});assert.equal(o.winner,'B');assert.deepEqual(o.margin,{value:5,unit:'runs'});assert.deepEqual(o.nrr.A,{runs:55,balls:30});assert.deepEqual(o.nrr.B,{runs:60,balls:30});});
test('5 overs below par loses by runs',()=>{const b=inn(50,30);assert.equal(decide(first,b,{termination:'rain',adjustment:adj(first,b,'par',55)}).winner,'A');});
test('equal par ties without a Super Over',()=>{const b=inn(55,30);assert.equal(decide(first,b,{termination:'rain',adjustment:adj(first,b,'par',55)}).status,'tie');});
test('10-over finals threshold remains configurable',()=>{const b=inn(100,59);assert.equal(decide(first,b,{termination:'rain',minimumBalls:60,adjustment:adj(first,b,'par',80)}).status,'noResult');});
test('completed revised chase uses target minus one',()=>{const b=inn(103,55,3,10);const o=decide(first,b,{adjustment:adj(first,b,'target',103)});assert.equal(o.winner,'B');assert.equal(o.margin.ballsRemaining,5);assert.deepEqual(o.nrr.A,{runs:102,balls:60});});
test('target already reached after a revision can conclude',()=>{const b=inn(104,35,2,10);const o=decide(first,b,{adjustment:adj(first,b,'target',103)});assert.equal(o.winner,'B');assert.equal(o.margin.value,8);});
test('early completed chase exception',()=>assert.equal(decide(inn(12,15,10),inn(13,8,0)).winner,'B'));
test('early all-out chase exception',()=>assert.equal(decide(first,inn(20,25,10)).winner,'A'));
test('unresolved tie has no winner',()=>assert.equal(decide(first,inn(180,120)).winner,null));
test('Super Over excludes extra runs from NRR',()=>{const o=decide(first,inn(180,120),{superOverWinner:'A'});assert.equal(o.winner,'A');assert.equal(o.nrr.A.runs,180);assert.equal(o.nrr.B.runs,180);});
test('unverified rain par rejected',()=>assert.throws(()=>decide(first,inn(50,30),{termination:'rain'}),/Verified/));
test('target and par cannot be confused',()=>{const b=inn(50,30);assert.throws(()=>decide(first,b,{termination:'rain',adjustment:adj(first,b,'target',55)}),/Incorrect/);});
test('stale resource snapshot rejected',()=>{const b=inn(50,30);assert.throws(()=>decide(first,inn(50,31),{termination:'rain',adjustment:adj(first,b,'par',55)}),/Stale/);});
test('incomplete dry chase rejected',()=>assert.throws(()=>decide(first,inn(50,30)),/Second innings/));
test('foreign Super Over winner rejected',()=>assert.throws(()=>decide(first,inn(180,120),{superOverWinner:'C'}),/Invalid Super Over/));
test('zero-ball chase fails closed rather than inventing NRR balls',()=>assert.throws(()=>decide(inn(0,5,10),inn(1,0,0)),/Zero-ball NRR/));
test('no result updates actual ladder function, but leaves NRR unchanged',()=>{reset(now);apply(decide(first,chase));const before=JSON.parse(JSON.stringify(now.state.table));apply(decide(null,null,{termination:'rain'}));for(const c of ['A','B']){const r=now.state.table[c];assert.equal(r.p,2);assert.equal(r.nr,1);assert.equal(r.pts,before[c].pts+1);for(const k of ['runsFor','runsAgainst','ballsFor','ballsAgainst','nrr','w','l'])assert.equal(r[k],before[c][k]);}});
test('invalid result cannot partially update either club',()=>{const before=JSON.stringify(now.state);assert.throws(()=>apply({status:'win',winner:'C',nrr:null}));assert.equal(JSON.stringify(now.state),before);});
let dry=0,wet=0;
reset(old);reset(now);
for(let i=1;i<=1000;i++){const a=inn(100+i%110,120),b=inn(80+i%150,120),winner=a.total===b.total?A:a.total>b.total?A:B;old.apply(A,B,a,b,winner);now.apply(A,B,a,b,winner);dry++;}
assert.deepEqual(now.state,old.state);
reset(now);
for(let i=0;i<1000;i++){const a=inn(180,120),b=inn(30+i%80,30+i%30),o=i%3===0?decide(null,null,{termination:'rain'}):decide(a,b,{termination:'rain',adjustment:adj(a,b,'par',55)});apply(o);wet++;const {A:aRow,B:bRow}=now.state.table;for(const r of [aRow,bRow]){assert.equal(r.p,r.w+r.l+r.t+r.nr);assert.equal(r.pts,2*r.w+r.t+r.nr);}assert.equal(aRow.pts+bRow.pts,2*(i+1));assert.equal(aRow.runsFor,bRow.runsAgainst);assert.equal(aRow.ballsFor,bRow.ballsAgainst);assert.equal(aRow.w,bRow.l);assert.equal(aRow.nr,bRow.nr);assert.equal(aRow.t,bRow.t);assert(Math.abs(aRow.nrr+bRow.nrr)<1e-12);}
console.log(JSON.stringify({checks,dryTableUpdatesIdentical:dry,rainTableUpdates:wet}));

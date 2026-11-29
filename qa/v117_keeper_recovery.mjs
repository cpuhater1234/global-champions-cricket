import assert from 'node:assert/strict';
import {loadGame} from './offline_game_host.mjs';
const [base,candidate]=process.argv.slice(2);
assert.ok(base&&candidate);
const start=(file,seed)=>loadGame(file,seed,new Map(),{strictIds:true});
function action(h,name,...args){assert.ok(h.context.GCC8.dispatch(name,args),name+': '+h.get('g8feedback').textContent)}
function draft(file,withKeeper,seed){
 const h=start(file,seed),{G,context}=h,X=context.GCC8,s=G.state,R=context.GCC_RATINGS;
 action(h,'play');action(h,'world');for(let i=0;i<8;i++)action(h,'revealClub');if(X.ui.view==='leagueDraw')action(h,'clubs');action(h,'club',0);action(h,'confirmClub');
 action(h,'signingSkip');action(h,'draftDraw');action(h,'revealAll');action(h,'beginDraft');
 for(let i=0;i<40&&s.pickIndex<120;i++){
  action(h,'skipPick');if(s.pickIndex>=120)break;
  const ps=X.roster(),pool=X.pool(),p=(withKeeper&&!ps.length?pool.find(R.isKeeper):null)||
    pool.find(p=>!R.isKeeper(p)&&p.maxOvers>=4&&ps.filter(p=>!R.isKeeper(p)&&p.maxOvers>=4).length<6)||
    pool.find(p=>!R.isKeeper(p));
  assert.ok(p,'available pick');action(h,'inspect',p.id);action(h,'draftPlayer',p.id);
 }
 assert.equal(s.pickIndex,120);assert.equal(X.roster().length,15);assert.equal(X.roster().filter(R.isKeeper).length,withKeeper?1:0);
 assert.equal(new Set(Object.values(s.teams).flat()).size,120);
 if(X.ui.view==='draft')action(h,'team');
 assert.equal(X.ui.view,'team');
 const eligible=X.roster().filter(p=>!R.isKeeper(p));
 const bowl=eligible.filter(p=>p.maxOvers>=4).slice(0,6),xi=bowl.concat(eligible.filter(p=>!bowl.includes(p)).slice(0,11-bowl.length));
 assert.equal(xi.length,11);assert.ok(R.oversCapacity(xi)>=20,'legal bowling resources');
 action(h,'clearXI');for(const p of xi)action(h,'select',p.id);assert.equal(s.xi.length,11);
 return h;
}
const read=h=>h.context.GCC8_ENGINE_READ;
const truth=h=>JSON.stringify({teams:h.G.state.teams,xi:h.G.state.xi,order:h.G.state.battingOrder,round:h.G.state.round,year:h.G.state.year,skills:h.context.GCC8.roster().map(p=>[p.id,p.role,p.keeping,p.overall])});
const old=draft(base,false,101);
assert.match(read(old).xiProblem(),/recognised wicketkeeper/i);
assert.equal(old.context.GCC8.dispatch('lodge'),false,'old build reproduces deadlock');
const backup=read(old).backupRaw();
assert.ok(typeof backup==='string'&&backup.length>0,'original save exported');
const recovered=loadGame(candidate,777,new Map([['gcc_dynasty_v8',backup]]),{strictIds:true});
action(recovered,'continue');assert.equal(truth(recovered),truth(old),'old save and ratings preserved');
function recover(h,label){
 const {G,context}=h,X=context.GCC8,s=G.state,R=context.GCC_RATINGS;
 assert.equal(read(h).xiProblem(),'');
 const e=read(h).emergencyKeeper(),top=Math.max(...s.xi.map(id=>G.byId(id).keeping||0));assert.ok(e&&s.xi.includes(e.id));assert.equal(e.keeping,top);assert.ok(!R.isKeeper(G.byId(e.id)));
 assert.match(X.views.team(),/No specialist keeper in the squad/);assert.ok(X.views.team().includes(e.name));
 const state=truth(h);action(h,'lodge');assert.equal(truth(h),state,'lodge changes no roster or ratings');
 assert.equal(s.fullSchedule.length,14);assert.ok(X.views.season().includes(e.name));
 action(h,'prepare');action(h,'playMatch',1);if(s.pendingToss?.winner===s.userClub.abbr)action(h,'tossBat');
 if(X.ui.view==='matchReveal')action(h,'matchSkip');
 assert.equal(s.round,1);const result=s.results.at(-1);assert.ok(result?.scorecard?.innings?.length===2);
 for(const i of result.scorecard.innings)assert.equal(i.batting.reduce((n,b)=>n+b.runs,0)+i.extras,i.total);
 const raw=read(h).backupRaw();const cold=loadGame(candidate,777,new Map([['gcc_dynasty_v8',raw]]),{strictIds:true});action(cold,'continue');assert.equal(truth(cold),truth(h));assert.equal(cold.G.state.round,1);
 assert.equal(h.errors.length,0);assert.equal(cold.errors.length,0);
 console.log('PASS '+label+': real draft / XI / match / save round trip, keeper '+e.name+' ('+e.keeping+')');
}
recover(recovered,'existing keeperless save');
recover(draft(candidate,false,102),'new keeperless foundation draft');
const normal=draft(candidate,true,103),{G,context}=normal,X=context.GCC8,s=G.state,R=context.GCC_RATINGS;
assert.match(read(normal).xiProblem(),/recognised wicketkeeper/);assert.equal(read(normal).emergencyKeeper(),null);assert.equal(X.dispatch('lodge'),false,'specialist on bench still required');
const specialist=X.roster().find(R.isKeeper);action(normal,'clearXI');for(const p of [specialist,...X.roster().filter(p=>!R.isKeeper(p)).slice(0,10)])action(normal,'select',p.id);
assert.equal(read(normal).xiProblem(),'');assert.equal(read(normal).emergencyKeeper(),null);assert.ok(!X.views.team().includes('No specialist keeper in the squad'));
const xi=s.xi.slice();s.xi[1]=xi[0];assert.match(read(normal).xiProblem(),/duplicate/);s.xi=xi; s.dynasty.injuries[xi[1]]={status:'OUT',roundsLeft:2};assert.match(read(normal).xiProblem(),/is out/);delete s.dynasty.injuries[xi[1]];
assert.equal(normal.errors.length,0);console.log('PASS specialist requirement, duplicate selection and injury guards preserved');

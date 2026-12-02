"""Paired first-match tactical probes against an unchanged certified playable."""
import argparse, hashlib, json
from pathlib import Path
from playwright.sync_api import sync_playwright
p=argparse.ArgumentParser();p.add_argument('playable',type=Path);p.add_argument('--sha256',required=True);p.add_argument('--seed',type=int,required=True);p.add_argument('--club-index',type=int,default=0);p.add_argument('--decision',choices=('bat','bowl'),default='bat');p.add_argument('--output',type=Path,required=True);p.add_argument('--executable');a=p.parse_args()
assert hashlib.sha256(a.playable.read_bytes()).hexdigest()==a.sha256
plans={k:dict.fromkeys(('powerplay','middle','death'),k) for k in ('matchup','control','attack')}
plans['powerplay_attack']={**plans['matchup'],'powerplay':'attack'}
results=[]
with sync_playwright() as w:
 b=w.chromium.launch(executable_path=a.executable)
 for name,plan in plans.items():
  page=b.new_page(viewport={'width':1280,'height':900},reduced_motion='reduce')
  errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
  page.evaluate('(value)=>{let seed=value>>>0;Math.random=()=>((seed=(1664525*seed+1013904223)>>>0)/4294967296)}',a.seed)
  page.set_content(a.playable.read_text(),wait_until='domcontentloaded');page.wait_for_function('GCC8.read.storageReady()===true')
  def go(action,*v):assert page.evaluate('([a,args])=>GCC8.dispatch(a,args)',[action,list(v)]),action
  go('play');assert page.evaluate('(seed)=>{const clock=Date.now;try{Date.now=()=>seed;return GCC8.dispatch("world",[])}finally{Date.now=clock}}',a.seed)
  go('revealAll');go('clubs');page.locator('#g8stage [data-action=club]').nth(a.club_index).click();go('confirmClub');go('signingSkip');go('draftDraw');go('revealAll');go('beginDraft')
  for i in range(15):
   go('skipPick');available=page.locator('#g8stage [data-action=draftPlayer]:enabled');idx=available.evaluate_all('bs=>bs.findIndex(b=>GCC8.R.isKeeper(GCC8.G.byId(JSON.parse(b.dataset.args)[0])))') if i==0 else 0
   assert idx>=0;go('draftPlayer',available.nth(idx).evaluate('b=>JSON.parse(b.dataset.args)[0]'))
   if page.locator('#g8dialog[open]').count():page.keyboard.press('Escape')
  go('team');page.evaluate('GCC8.G.selectRecommendedXI()');assert not page.evaluate('GCC8.read.xiProblem()');go('lodge')
  record=page.evaluate('''({plan,decision})=>{const X=GCC8,G=X.G,s=G.state,own=s.userClub.abbr,fx=s.fullSchedule[0].find(f=>[f.home.abbr,f.away.abbr].includes(own));const starting={seed:s.seed,weatherSeed:s.weatherSeed,own,home:fx.home.abbr,away:fx.away.abbr,teams:JSON.parse(JSON.stringify(s.teams)),xi:s.xi.slice(),order:s.battingOrder.slice()};const estimates=[],play=GCC8_DELIVERY.play;GCC8_DELIVERY.play=function(args){if([args.batClub.abbr,args.bowlClub.abbr].includes(own))estimates.push({bat:args.batClub.abbr,bowl:args.bowlClub.abbr,estimate:JSON.parse(JSON.stringify(args.estimate)),order:args.order.map(p=>p.id),bowlers:args.bowlers.map(p=>p.id),captaincy:args.context.captaincy});return play.call(this,args)};try{G.playNextRound(false,false,plan,{winner:own,decision})}finally{GCC8_DELIVERY.play=play}const m=s.results[0];if(!m||(m.battingFirst.abbr===own)!==(decision==='bat')||s.round!==1)throw Error('First match failed');const inn=(club,i)=>({club,runs:i.total,wickets:i.wickets,balls:i.balls,phases:[i.pp,i.mid,i.death],phaseBalls:i.phaseBalls,bowlingPlan:i.bowlingPlan,calendar:[1,2,3].map(k=>{const ds=i.deliveries.filter(d=>k===1?d.over<=4:k===2?d.over>=5&&d.over<=15:d.over>=16);return {runs:ds.reduce((a,d)=>a+d.runs,0),wickets:ds.filter(d=>d.wicket).length,balls:ds.filter(d=>d.legal).length}})});return {starting,estimates,plan:m.captaincy,winner:m.winner.abbr,innings:[inn(m.home.abbr,m.homeInnings),inn(m.away.abbr,m.awayInnings)]}}''',dict(plan=plan,decision=a.decision))
  assert record['plan']==plan and record['starting']['weatherSeed']==a.seed and len(record['estimates'])==2 and not errors,(name,errors)
  assert all(sum(x['phases'])==x['runs'] and sum(v['balls'] for v in x['calendar'])==x['balls'] for x in record['innings'])
  if results:assert record['starting']==results[0]['starting'],'starting state mismatch'
  results.append(dict(name=name,**record));print('PASS',a.seed,name,record['winner'],[(x['club'],x['runs'],x['wickets']) for x in record['innings']],flush=True);page.close()
 b.close()
a.output.parent.mkdir(parents=True,exist_ok=True);a.output.write_text(json.dumps(dict(seed=a.seed,sha256=a.sha256,club_index=a.club_index,decision=a.decision,results=results),indent=2))

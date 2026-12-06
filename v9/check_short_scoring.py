import argparse,hashlib,json
from pathlib import Path
from playwright.sync_api import sync_playwright
p=argparse.ArgumentParser();p.add_argument('playable',type=Path);p.add_argument('--sha256',required=True);p.add_argument('--browser',default='chromium',choices=['chromium','firefox','webkit']);p.add_argument('--executable');p.add_argument('--evidence',type=Path,required=True);p.add_argument('--samples',type=int,default=30);a=p.parse_args();assert hashlib.sha256(a.playable.read_bytes()).hexdigest()==a.sha256;a.evidence.mkdir(exist_ok=True,parents=True)
with sync_playwright() as w:
 b=getattr(w,a.browser).launch(executable_path=a.executable)
 def run():
  page=b.new_page(viewport={'width':1440,'height':900},reduced_motion='reduce');page.set_default_timeout(12000);errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
  page.evaluate('()=>{let seed=101;Math.random=()=>((seed=(1664525*seed+1013904223)>>>0)/4294967296)}');source=a.playable.read_text();anchor='  function emptyPlayerStat() {';assert source.count(anchor)==1;source=source.replace(anchor,'  window.GCC_TEST_PAIR=simulateInningsPair;\n'+anchor);page.set_content(source,wait_until='domcontentloaded');page.wait_for_function('GCC8.read.storageReady()===true');page.evaluate('document.fonts.ready')
  def go(action,*v):assert page.evaluate('([a,args])=>GCC8.dispatch(a,args)',[action,list(v)]),action
  go('play');assert page.evaluate('()=>{const d=Date.now;try{Date.now=()=>101;return GCC8.dispatch("world",[])}finally{Date.now=d}}');go('revealAll');go('clubs');page.locator('#g8stage [data-action=club]').first.click();go('confirmClub');go('signingSkip');go('draftDraw');go('revealAll');go('beginDraft')
  for i in range(15):
   go('skipPick');available=page.locator('#g8stage [data-action=draftPlayer]:enabled');idx=available.evaluate_all('bs=>bs.findIndex(b=>GCC8.R.isKeeper(GCC8.G.byId(JSON.parse(b.dataset.args)[0])))') if i==0 else 0;go('draftPlayer',json.loads(available.nth(max(0,idx)).get_attribute('data-args'))[0]);
   if page.locator('#g8dialog[open]').count():page.keyboard.press('Escape');page.wait_for_function('!document.querySelector("#g8dialog").open&&!GCC8.ui.modal')
  go('team')
  for i in range(11):
   available=page.locator('#g8stage [data-action=select]:enabled');idx=available.evaluate_all('bs=>bs.findIndex(b=>GCC8.R.isKeeper(GCC8.G.byId(JSON.parse(b.dataset.args)[0])))') if i==0 else 0;go('select',json.loads(available.nth(max(0,idx)).get_attribute('data-args'))[0])
  go('lodge')
  data=page.evaluate("""samples=>{const X=GCC8,s=X.G.state,priorSeed=s.seed;const plan=GCC8_LIVE_RAIN.plan,allocationProvider=GCC8_LIVE_RAIN.equalAllocation;GCC8_LIVE_RAIN.plan=()=>null;const rows=[];const fixtures=s.fullSchedule[0];for(const f of fixtures)for(let i=0;i<samples;i++){const seed=(Math.imul(i+1,2654435761)>>>0);for(const allocation of [5,10,13,19,20]){s.seed=seed;GCC8_LIVE_RAIN.equalAllocation=()=>allocation;const r=GCC_TEST_PAIR(f.home,f.away,1,{powerplay:'matchup',middle:'matchup',death:'matchup'},{winner:f.home.abbr,decision:i%2?'bat':'bowl'});const a=r.firstInnings,b=r.secondInnings;rows.push({allocation,seed,home:f.home.abbr,away:f.away.abbr,first:a.total,firstBalls:a.balls,firstWickets:a.wickets,second:b.total,secondBalls:b.balls,secondWickets:b.wickets,chaseWin:r.winner.abbr===r.secondClub.abbr,tie:r.tieBreak,firstBowlingMax:Math.max(...a.card.bowling.map(x=>x.balls)),firstBoundaries:a.card.batting.reduce((n,x)=>n+x.fours+x.sixes,0),valid:a.balls<=allocation*6&&b.balls<=allocation*6&&a.wickets<=10&&b.wickets<=10&&[a,b].every(z=>z.total===z.deliveries.reduce((n,d)=>n+d.runs,0))});}}s.seed=priorSeed;GCC8_LIVE_RAIN.equalAllocation=allocationProvider;GCC8_LIVE_RAIN.plan=plan;return rows;}""",a.samples)
  assert all(x['valid'] for x in data);assert not errors,errors;page.close();return data
 rows=run();b.close()
import statistics as st
out=[]
for n in (5,10,13,19,20):
 x=[r for r in rows if r['allocation']==n];scores=[r['first'] for r in x];rate=[r['first']*6/r['firstBalls'] for r in x];out.append(dict(overs=n,matches=len(x),meanFirstRuns=round(st.mean(scores),2),medianFirstRuns=st.median(scores),meanFirstRpo=round(st.mean(rate),2),meanFirstWickets=round(st.mean(r['firstWickets'] for r in x),2),allOut=sum(r['firstWickets']==10 for r in x),chaseWins=sum(r['chaseWin'] for r in x),ties=sum(r['tie'] for r in x),minScore=min(scores),maxScore=max(scores)))
(a.evidence/'scoring.json').write_text(json.dumps({'summary':out,'rows':rows},indent=2));print(json.dumps(out,indent=2),flush=True)

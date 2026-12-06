import argparse,hashlib,json
from pathlib import Path
from playwright.sync_api import sync_playwright
p=argparse.ArgumentParser();p.add_argument('playable',type=Path);p.add_argument('--sha256',required=True);p.add_argument('--browser',default='chromium',choices=['chromium','firefox','webkit']);p.add_argument('--executable');p.add_argument('--evidence',type=Path,required=True);a=p.parse_args();assert hashlib.sha256(a.playable.read_bytes()).hexdigest()==a.sha256;a.evidence.mkdir(exist_ok=True,parents=True)
with sync_playwright() as w:
 b=getattr(w,a.browser).launch(executable_path=a.executable)
 def run(dry):
  page=b.new_page(viewport={'width':1440,'height':900},reduced_motion='reduce');page.set_default_timeout(12000);errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
  page.evaluate('()=>{let seed=101;Math.random=()=>((seed=(1664525*seed+1013904223)>>>0)/4294967296)}');page.set_content(a.playable.read_text(),wait_until='domcontentloaded');page.wait_for_function('GCC8.read.storageReady()===true');page.evaluate('document.fonts.ready')
  def go(action,*v):assert page.evaluate('([a,args])=>GCC8.dispatch(a,args)',[action,list(v)]),action
  go('play');assert page.evaluate('()=>{const d=Date.now;try{Date.now=()=>101;return GCC8.dispatch("world",[])}finally{Date.now=d}}');go('revealAll');go('clubs');page.locator('#g8stage [data-action=club]').first.click();go('confirmClub');go('signingSkip');go('draftDraw');go('revealAll');go('beginDraft')
  for i in range(15):
   go('skipPick');available=page.locator('#g8stage [data-action=draftPlayer]:enabled');idx=available.evaluate_all('bs=>bs.findIndex(b=>GCC8.R.isKeeper(GCC8.G.byId(JSON.parse(b.dataset.args)[0])))') if i==0 else 0;go('draftPlayer',json.loads(available.nth(max(0,idx)).get_attribute('data-args'))[0]);
   if page.locator('#g8dialog[open]').count():page.keyboard.press('Escape');page.wait_for_function('!document.querySelector("#g8dialog").open&&!GCC8.ui.modal')
  go('team')
  for i in range(11):
   available=page.locator('#g8stage [data-action=select]:enabled');idx=available.evaluate_all('bs=>bs.findIndex(b=>GCC8.R.isKeeper(GCC8.G.byId(JSON.parse(b.dataset.args)[0])))') if i==0 else 0;go('select',json.loads(available.nth(max(0,idx)).get_attribute('data-args'))[0])
  go('lodge');page.evaluate("overs=>{GCC8_LIVE_RAIN.equalAllocation=()=>overs;GCC8_LIVE_RAIN.plan=()=>null}",dry)
  go('prepare');page.get_by_role('button',name='Play match',exact=True).click()
  if page.locator('#g8dialog [data-action=tossBat]:visible').count():go('tossBat')
  data=page.evaluate("""()=>{const X=GCC8,s=X.G.state,r=s.results[0],ids=new Set(s.pool.map(p=>p.id)),a=r.homeInnings,b=r.awayInnings,valid=GCC8_DELIVERY.validResult(r,ids),bad=[];for(const mutate of [r=>r.homeInnings.allocatedOvers++,r=>r.awayInnings.openingPowerplay++,r=>r.homeInnings.initialAllocation=20,r=>r.awayInnings.revisedTarget=100]){const c=structuredClone(r);mutate(c);bad.push(!GCC8_DELIVERY.validResult(c,ids))}return {valid,roundTrip:GCC8_DELIVERY.validResult(JSON.parse(JSON.stringify(r)),ids),bad,innings:[a,b].map(i=>({total:i.total,balls:i.balls,wickets:i.wickets,overs:i.allocatedOvers})),clubs:[r.home.abbr,r.away.abbr],chaser:r.battingSecond.abbr,winningClub:r.winner.abbr,tieBreak:r.tieBreak,display:X.designResultCardData(r),table:s.table};}""")
  assert data['valid'] and data['roundTrip'],data
  assert all(data['bad']),data['bad']
  assert all(i['overs']==dry and i['balls']<=dry*6 for i in data['innings']),data
  assert all('of '+str(dry)+' overs' in side['overs'] for side in data['display']['sides']),data['display']
  assert 'Reduced to '+str(dry)+' overs per side' in data['display']['context']
  for index,club in enumerate(data['clubs']):
   a1,b1=data['innings'][index],data['innings'][1-index]
   balls=lambda i:dry*6 if i['wickets']==10 else max(1,i['balls'])
   row=data['table'][club]
   assert row['p']==1 and row['runsFor']==a1['total'] and row['runsAgainst']==b1['total'] and row['ballsFor']==balls(a1) and row['ballsAgainst']==balls(b1)
   assert abs(row['nrr']-(6*a1['total']/balls(a1)-6*b1['total']/balls(b1)))<1e-9
  if not data['tieBreak'] and data['winningClub']==data['chaser']:
   chase=data['innings'][data['clubs'].index(data['chaser'])]
   left=dry*6-chase['balls']
   assert (str(left)+' ball'+('' if left==1 else 's')+' remaining' in data['display']['margin']) if left else 'remaining' not in data['display']['margin']
  page.get_by_role('button',name='Start match',exact=True).click();page.locator('[data-v9-scoreboard=react]').wait_for()
  assert page.locator('[data-v9-reduced-score]').is_visible()
  for width in (320,390,600,768,1024,1440):
   page.set_viewport_size({'width':width,'height':900});page.wait_for_function('(w)=>innerWidth===w',arg=width);page.evaluate('async()=>{for(let i=0;i<4;i++)await new Promise(requestAnimationFrame)}');assert page.locator('[data-v9-reduced-score]').evaluate('e=>e.scrollWidth<=e.clientWidth+1&&e.getBoundingClientRect().right<=innerWidth+1')
   if width in (390,1440):page.screenshot(path=str(a.evidence/f'short-{dry}-{width}.png'),animations='disabled')
  assert not errors,errors;page.close();print('PASS',dry,data['innings'],data['bad'],flush=True);return data
 results=[run(n) for n in (5,10,13,19)];(a.evidence/'report.json').write_text(json.dumps(results,indent=2));b.close()

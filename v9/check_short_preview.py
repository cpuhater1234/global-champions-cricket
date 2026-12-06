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
  # Force a user toss win in this controlled UI fixture, not in normal careers.
  page.evaluate("()=>{GCC8.G.drawToss=()=>GCC8.G.state.userClub.abbr}")
  go('prepare')
  conditions=page.locator('#g8dialog [data-v9-short-conditions]')
  expected=page.evaluate('n=>GCC8_LIVE_RAIN.describe(n)',dry)
  phase_labels=page.locator('.gccTacticsPhase small').all_inner_texts()
  assert phase_labels==(['Overs 1–4','Overs 5–15','Overs 16–20'] if dry==20 else ['Overs '+r[2] for r in expected['phases']]),(dry,phase_labels,expected)
  if dry<20:
   assert conditions.is_visible() and conditions.get_attribute('data-v9-short-conditions')==str(dry)
   assert conditions.locator('dd').all_inner_texts()==[str(expected['opening'])+' overs',str(expected['surge'])+(' over' if expected['surge']==1 else ' overs') if expected['surge'] else 'None',expected['bowling']]
   assert conditions.locator('[data-weather-icon=rain]').count()==1
  else:assert conditions.count()==0
  for width in (320,390,600,768,1024,1440):
   page.set_viewport_size({'width':width,'height':900});page.wait_for_function('(w)=>innerWidth===w',arg=width);page.evaluate('async()=>{for(let i=0;i<4;i++)await new Promise(requestAnimationFrame)}');assert page.locator('#g8dialog').evaluate('e=>e.scrollWidth<=e.clientWidth+1')
   if dry<20:assert conditions.evaluate('e=>e.scrollWidth<=e.clientWidth+1&&e.getBoundingClientRect().right<=innerWidth+1&&[...e.querySelectorAll("dd,dt")].every(n=>n.scrollWidth<=n.clientWidth+1)')
   if width in (390,1440):page.locator('#g8dialog').evaluate('e=>e.scrollTop=0');page.screenshot(path=str(a.evidence/f'preview-{dry}-{width}.png'),animations='disabled')
  for key,plan in [('powerplay','attack'),('middle','control'),('death','matchup')]:page.locator('#gccCaptaincy-'+key).select_option(plan)
  page.get_by_role('button',name='Play match',exact=True).click()
  toss=page.locator('#g8dialog [data-v9-toss]');assert toss.is_visible()
  if dry<20:assert toss.locator('[data-v9-short-conditions]').get_attribute('data-v9-short-conditions')==str(dry)
  else:assert toss.locator('[data-v9-short-conditions]').count()==0
  for width in (320,390,600,768,1024,1440):
   page.set_viewport_size({'width':width,'height':900});page.wait_for_function('(w)=>innerWidth===w',arg=width);assert toss.evaluate('e=>e.scrollWidth<=e.clientWidth+1')
   if width==390:page.screenshot(path=str(a.evidence/f'toss-{dry}-390.png'),animations='disabled')
  go('tossBat' if dry in (5,13,20) else 'tossField')
  actual=page.evaluate("()=>{const r=GCC8.G.state.results[0];return {overs:[r.homeInnings.allocatedOvers??20,r.awayInnings.allocatedOvers??20],captaincy:r.captaincy,toss:r.toss}}")
  assert actual['overs']==[dry,dry] and actual['captaincy']=={'powerplay':'attack','middle':'control','death':'matchup'},actual
  prematch=page.locator('[data-v9-prematch]');assert prematch.is_visible()
  if dry<20:assert prematch.locator('[data-v9-short-conditions]').get_attribute('data-v9-short-conditions')==str(dry)
  else:assert prematch.locator('[data-v9-short-conditions]').count()==0
  for width in (320,390,600,768,1024,1440):
   page.set_viewport_size({'width':width,'height':900});page.wait_for_function('(w)=>innerWidth===w',arg=width);assert prematch.evaluate('e=>e.scrollWidth<=e.clientWidth+1')
   if width==390:page.screenshot(path=str(a.evidence/f'prematch-{dry}-390.png'),animations='disabled')
  assert not errors,errors;page.close();print('PASS',dry,phase_labels,actual,flush=True);return {'overs':dry,'phases':phase_labels,'actual':actual,'geometryChecks':18}
 results=[run(n) for n in (5,10,13,19,20)];(a.evidence/'report.json').write_text(json.dumps(results,indent=2));b.close()

"""Exercise a completed season, archive records, and real scorebook navigation."""
import argparse,json
from pathlib import Path
from hashlib import sha256
from playwright.sync_api import sync_playwright
from check_responsive_layout import resize_viewport
p=argparse.ArgumentParser();p.add_argument('playable',type=Path);p.add_argument('--sha256',required=True);p.add_argument('--browser',default='chromium');p.add_argument('--evidence',type=Path,required=True);a=p.parse_args();a.evidence.mkdir(parents=True,exist_ok=True)
assert sha256(a.playable.read_bytes()).hexdigest()==a.sha256
rows=[]
with sync_playwright() as w:
 b=getattr(w,a.browser).launch()
 page=b.new_page(viewport={'width':1440,'height':900},reduced_motion='reduce');page.set_default_timeout(8000);errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
 page.set_content(a.playable.read_text(),wait_until='domcontentloaded');page.wait_for_function('GCC8.read.storageReady()===true');page.evaluate('document.fonts.ready')
 def go(action,*args):assert page.evaluate('([a,args])=>GCC8.dispatch(a,args)',[action,list(args)]),(action,page.locator('#g8feedback').text_content())
 stage=page.locator('#g8stage')
 for action in ('play','world','revealAll','clubs'):go(action)
 stage.locator('[data-action=club]').first.click()
 for action in ('confirmClub','signingSkip','draftDraw','revealAll','beginDraft'):go(action)
 for _ in range(15):
  go('skipPick');go('draftPlayer',json.loads(stage.locator('[data-action=draftPlayer]:enabled').first.get_attribute('data-args'))[0])
  if page.locator('#g8dialog[open]').count():page.keyboard.press('Escape')
 go('team')
 for i in range(11):
  available=stage.locator('[data-action=select]:enabled');idx=available.evaluate_all('bs=>bs.findIndex(b=>GCC8.R.isKeeper(GCC8.G.byId(JSON.parse(b.dataset.args)[0])))') if i==0 else 0
  go('select',json.loads(available.nth(max(0,idx)).get_attribute('data-args'))[0])
 go('lodge')
 for i in range(14):
  go('watchNext')
  if page.locator('#g8dialog [data-action=tossBat]:visible').count():go('tossBat')
  go('matchSkip');go('matchday')
  if stage.get_attribute('data-view')=='team':go('lodge')
 go('postSeason')
 if stage.get_attribute('data-view')=='team':go('lodge');go('postSeason')
 if stage.get_attribute('data-view')=='finals':
  for i in range(2):
   go('simulateFinals')
   if page.locator('#g8dialog [data-action=tossBat]:visible').count():go('tossBat')
   go('matchSkip')
   if stage.get_attribute('data-view')=='result':go('finalsReturn')
   go('advanceFinals' if i==0 else 'review')
 assert stage.get_attribute('data-view')=='review'
 go('archive');archive=stage.locator('[data-v9-history=react]');assert archive.is_visible()
 assert archive.locator('.gccHistorySeason').count()==1
 archive.get_by_text('League records & club legends',exact=True).click()
 for name in ('More league records','Club legends','League honours'):
  loc=archive.get_by_text(name,exact=True)
  if loc.count():loc.click()
 records=archive.locator('[data-v9-history-records=react]')
 assert sorted(records.locator('.gccHistoryRecord b').all_text_contents())==sorted(page.evaluate('GCC8.historyData().records.map(r=>r.name)'))
 for width in (320,390,600,768,1024,1440):
  resize_viewport(page,{'width':width,'height':900});page.evaluate('scrollTo(0,0)')
  g=archive.evaluate('''e=>({overflow:e.scrollWidth-e.clientWidth,pageOverflow:document.documentElement.scrollWidth-innerWidth,metrics:[...e.querySelectorAll('.gccHistoryMetrics>div')].map(n=>({border:getComputedStyle(n).borderTopWidth,overflow:n.scrollWidth-n.clientWidth})),cards:[...e.querySelectorAll('.gccHistorySeason,.gccHistoryRecord')].map(n=>({border:getComputedStyle(n).borderBottomWidth,overflow:n.scrollWidth-n.clientWidth})),buttons:[...e.querySelectorAll('button,summary')].map(n=>({height:n.getBoundingClientRect().height,overflow:n.scrollWidth-n.clientWidth}))})''')
  assert g['overflow']<=1 and g['pageOverflow']<=1 and all(n['overflow']<=1 for n in g['cards']+g['metrics']+g['buttons']),(width,g)
  assert all(n['border']=='2px' for n in g['cards']+g['metrics']) and all(n['height']>=44 for n in g['buttons']),(width,g)
  page.screenshot(path=str(a.evidence/f'archive-{width}.png'),full_page=True,animations='disabled')
  archive.get_by_role('button',name='Open 2008 season').click();season=page.locator('#g8dialog [data-v9-archive-season=react]');assert season.is_visible()
  assert season.locator('tbody th').all_text_contents()==page.evaluate('GCC8.archiveSeasonData(GCC8.G.state.dynasty.history[0]).stats.map(r=>r.name)')
  assert season.locator('tbody td').all_text_contents()==page.evaluate('GCC8.archiveSeasonData(GCC8.G.state.dynasty.history[0]).stats.flatMap(r=>[r.matches,r.runs,r.wickets].map(String))')
  assert page.locator('#g8dialog').evaluate('e=>e.scrollWidth<=e.clientWidth+1')
  page.screenshot(path=str(a.evidence/f'book-{width}.png'),animations='disabled');page.keyboard.press('Escape');page.locator('#g8dialog[open]').wait_for(state='hidden')
  rows.append({'width':width,'archive':g,'book':True});print('PASS archive and scorebook',width,flush=True)
 archive.get_by_role('button',name='Return to career').click();assert stage.get_attribute('data-view')=='review'
 assert not errors,errors;b.close()
(a.evidence/'geometry.json').write_text(json.dumps(rows,indent=2));print('PASS',len(rows)*2,'archive and scorebook layouts',flush=True)

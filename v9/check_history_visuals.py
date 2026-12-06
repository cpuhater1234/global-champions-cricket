"""Verify career archive and Legacy on seeded React fixtures at five widths."""
import hashlib,json,sys
from pathlib import Path
from playwright.sync_api import sync_playwright
path=Path(sys.argv[1]);assert hashlib.sha256(path.read_bytes()).hexdigest()==sys.argv[2]
shots=Path('history-visuals');shots.mkdir(exist_ok=True)
with sync_playwright() as w:
 b=w.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox']);p=b.new_page(viewport={'width':1440,'height':900},reduced_motion='reduce');p.set_default_timeout(5000);errors=[];p.on('pageerror',lambda e:errors.append(str(e)))
 p.set_content(path.read_text(),wait_until='domcontentloaded');p.wait_for_function('GCC8.read.storageReady()===true')
 p.evaluate('''()=>{const stage=document.querySelector('#g8stage'); const records={records:[{label:'Career runs',name:'Muttiah Muralitharan & Co',value:12345},{label:'Career wickets',name:'Glenn McGrath',value:234},{label:'Highest score',name:'No record yet',value:0},{label:'Best bowling',name:'Dale Steyn',value:'6/15'},{label:'Career sixes',name:'Chris Gayle',value:175},{label:'Most matches',name:'Kumar Sangakkara',value:266},{label:'Most runs in a season',name:'Virat Kohli',value:752},{label:'Most wickets in a season',name:'Dale Steyn',value:30}],legends:[{name:'Muttiah Muralitharan',detail:'19 seasons · 1200 runs · 231 wickets'}],honours:[{name:'Yorkshire',detail:'6 titles · 184 wins'}]};const seasons=Array.from({length:19},(_,i)=>({year:2026-i,title:i%3===0?'Champions':i%3===1?'Semi-finalists':'8th in the league',record:i%3===0?'10-4 · 1st in the league':i%3===1?'8-6 · 3rd in the league':'2-12',champion:i%3===0?null:'A very long opposing club name'}));window.historyFixtures={archive:{club:'Yorkshire',seasons,metrics:[['Titles',7],['League wins',184],['Finals campaigns',13]],records},empty:{club:'Yorkshire',seasons:[],metrics:[['Titles',0],['League wins',0],['Finals campaigns',0]],records:{records:[],legends:[],honours:[]}},legacy:{club:'Yorkshire',metrics:[['Titles',7],['League record','184-82'],['Finals campaigns',13]],losses:82,rating:873,stadium:stage.querySelector('.g8heroart')?.innerHTML||''}};window.showHistory=key=>{stage.dataset.view=key==='legacy'?'legacy':'archive';GCCV9.renderStage(stage,key==='legacy'?'legacy':'archive',historyFixtures[key])};}''')
 rows=[]
 for state in ('archive','empty','legacy'):
  p.evaluate('key=>showHistory(key)',state)
  root=p.locator('[data-v9-legacy]' if state=='legacy' else '[data-v9-history]');root.wait_for()
  if state=='archive':
   assert root.locator('.gccHistorySeason').count()==19
   assert root.locator('.is-champion').count()==7
   assert root.get_by_role('button',name='Open 2026 season').get_attribute('data-args')=='[2026]'
   root.get_by_text('League records & club legends',exact=True).click()
   assert root.locator('.gccHistoryRecord:visible').count()==4
   assert root.locator('.gccHistoryRecord:visible strong').all_text_contents()==['12345','234','–','6/15']
   root.get_by_text('More league records',exact=True).click();assert root.locator('.gccHistoryRecord:visible').count()==8
   root.get_by_text('Club legends',exact=True).click();root.get_by_text('League honours',exact=True).click()
   assert root.locator('.gccHistoryList li:visible').count()==2
   assert root.locator('.gccHistoryRecord b').first.inner_text()=='Muttiah Muralitharan & Co'
  elif state=='empty':
   assert 'The archive opens when your first season is complete.' in root.inner_text()
   root.get_by_text('League records & club legends',exact=True).click();assert 'No league records yet.' in root.inner_text()
  else:
   assert root.locator('.gccHistoryMetrics dd').all_text_contents()==['7','184-82','13'];assert root.locator('.gccLegacyRating strong').inner_text()=='873 / 1000'
   assert root.get_by_role('button',name='Read your history').get_attribute('data-action')=='archive'
  for width in (320,390,768,1024,1440):
   p.set_viewport_size({'width':width,'height':900});p.wait_for_timeout(80)
   d=root.evaluate('''e=>{const vis=n=>n.getClientRects().length&&getComputedStyle(n).visibility!=='hidden';const nodes=[...e.querySelectorAll('.gccHistorySummary,.gccHistoryMetrics,.gccHistoryMetrics>div,.gccHistoryMetrics dd,.gccHistorySeason,.gccHistorySeason header,.gccHistoryRecord,.gccHistoryRecordGrid,.gccHistoryList li,.gccLegacyRating,.gccHistoryLegacyBody')].filter(vis);return {bad:nodes.filter(n=>n.scrollWidth-n.clientWidth>1).map(n=>[n.className,n.textContent,n.scrollWidth,n.clientWidth]),root:e.scrollWidth-e.clientWidth,page:document.documentElement.scrollWidth-innerWidth,metricTops:[...e.querySelectorAll('.gccHistoryMetrics dd')].map(n=>n.getBoundingClientRect().top),controls:[...e.querySelectorAll('.gccHistorySeason button')].filter(vis).map(n=>n.getBoundingClientRect().height),grid:e.querySelector('.gccHistorySeasonGrid')?getComputedStyle(e.querySelector('.gccHistorySeasonGrid')).gridTemplateColumns:null}}''')
   assert not d['bad'] and d['root']<=1 and d['page']<=1 and all(x>=43 for x in d['controls']) and max(d['metricTops'])-min(d['metricTops'])<=1,(state,width,d)
   rows.append({'state':state,'width':width,**d});print('PASS',state,width,'grid',d['grid'],flush=True)
   if width in (390,1440):
    p.screenshot(path=str(shots/f'{state}-{width}.png'));p.evaluate('window.scrollTo(0,0)');p.screenshot(path=str(shots/f'{state}-top-{width}.png'))
  if state=='archive':
   root.get_by_text('League records & club legends',exact=True).click();assert root.locator('.gccHistoryRecord:visible').count()==0
 assert not errors,errors
 Path('history-geometry.json').write_text(json.dumps(rows,indent=2));b.close()

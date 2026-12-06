import sys, hashlib, json
from pathlib import Path
from playwright.sync_api import sync_playwright
path=Path(sys.argv[1]); assert hashlib.sha256(path.read_bytes()).hexdigest()==sys.argv[2]
with sync_playwright() as w:
 b=w.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox']); p=b.new_page(viewport={'width':1440,'height':900},reduced_motion='reduce');p.set_default_timeout(5000)
 errors=[];p.on('pageerror',lambda e:errors.append(str(e)))
 p.set_content(path.read_text(),wait_until='domcontentloaded');p.wait_for_function('GCC8.read.storageReady()===true')
 p.evaluate('''()=>{const h=document.querySelector('#g8stage');h.dataset.view='result';const team=(name,abbr,colour)=>({name,abbr,colour,ink:'#fff',badge:'',score:'160/5',overs:'20.0 overs',note:'Innings complete'});const a=team('Yorkshire','YOR','#375a85'),b=team('Melbourne Stars','MEL','#225533');GCCV9.renderStage(h,'result',{top:{year:2008,nextAction:'matchday',nextLabel:'Continue'},body:{score:{outcome:'',status:'WIN',glyph:'',context:'Round 1',winner:a.name,margin:'by 10 runs',sides:[a,{...b,score:'150/7'}]},worm:{maxRun:200,maxBall:120,series:[{...a,points:[{balls:0,runs:0},{balls:120,runs:160}]},{...b,points:[{balls:0,runs:0},{balls:120,runs:150}]}]},awards:{awards:['Man of the Match','Best batting','Best bowling'].map(label=>({label,icon:'',name:'Test Player',figures:[{value:'82',detail:'(51)'}]}))},analysis:{own:a,opponent:b,phases:['Powerplay','Middle overs','Death'].map(label=>({label,yours:56,theirs:50,balls:36,opponentBalls:36,note:'Six runs ahead'}))}}});}''')
 root=p.locator('#g8stage .gccuiResult');root.wait_for(); d=root.locator('.gccuiResultDetails');assert d.count()==1;assert d.get_attribute('open') is None;assert not d.locator('[data-v9-result-analysis]').is_visible();assert d.locator('.g8phasecontest').count()==3
 assert root.locator('[data-v9-result-score]').is_visible() and root.locator('[data-v9-worm]').is_visible() and root.locator('[data-v9-awards] article').count()==3
 rows=[]; shots=Path('result-visuals');shots.mkdir(exist_ok=True)
 for width in (320,390,768,1024,1440):
  p.set_viewport_size({'width':width,'height':900});p.wait_for_timeout(70)
  for expanded in (False,True):
   if expanded:d.locator('summary').first.click();assert d.locator('[data-v9-result-analysis]').is_visible()
   else:assert not d.locator('[data-v9-result-analysis]').is_visible()
   x=root.evaluate('''e=>{const vis=n=>n.getClientRects().length;return {overflow:document.documentElement.scrollWidth-innerWidth,root:e.scrollWidth-e.clientWidth,bad:[...e.querySelectorAll('.gccuiScorecard,.gccuiScoreSide,.gcc-worm,.gcc-award,.gccuiResultDetails,.g8phasecontest,.g8phasescore')].filter(n=>vis(n)&&n.scrollWidth-n.clientWidth>1).map(n=>n.className)}}''')
   rows.append({'width':width,'expanded':expanded,**x});print(width,expanded,x,flush=True)
   if width in (390,1440):
    if expanded:d.screenshot(path=str(shots/f'analysis-{width}.png'))
    else:p.evaluate('window.scrollTo(0,0)');p.screenshot(path=str(shots/f'result-{width}.png'))
   if expanded:d.locator('summary').first.click()
 assert not errors,errors
 Path('result-geometry.json').write_text(json.dumps(rows,indent=2));b.close()
 assert all(not r['bad'] and r['overflow']<=1 and r['root']<=1 for r in rows),rows

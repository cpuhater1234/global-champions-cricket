"""Reproduce draft-report closing and reopening without modifying game code."""
import argparse, hashlib, json
from pathlib import Path
from playwright.sync_api import sync_playwright
p=argparse.ArgumentParser();p.add_argument('playable',type=Path);p.add_argument('--sha256',required=True);p.add_argument('--browser',default='chromium',choices=['chromium','firefox','webkit']);p.add_argument('--executable');p.add_argument('--output',type=Path,required=True);p.add_argument('--seed',type=int,default=101);a=p.parse_args()
assert hashlib.sha256(a.playable.read_bytes()).hexdigest()==a.sha256
rows=[]
a.output.parent.mkdir(parents=True,exist_ok=True)
with sync_playwright() as w:
 b=getattr(w,a.browser).launch(executable_path=a.executable)
 page=b.new_page(viewport={'width':390,'height':850},reduced_motion='reduce');page.set_default_timeout(8000)
 errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
 page.evaluate('(seed)=>{Math.random=()=>((seed=(1664525*seed+1013904223)>>>0)/4294967296)}',a.seed)
 page.set_content(a.playable.read_text(),wait_until='domcontentloaded');page.wait_for_function('GCC8.read.storageReady()===true')
 def go(action,*v):
  assert page.evaluate('([a,args])=>GCC8.dispatch(a,args)',[action,list(v)]),(action,page.locator('#g8dialogFeedback').all_text_contents(),page.locator('#g8feedback').all_text_contents())
 go('play');assert page.evaluate('(seed)=>{const clock=Date.now;try{Date.now=()=>seed;return GCC8.dispatch("world",[])}finally{Date.now=clock}}',a.seed)
 go('revealAll');go('clubs');page.locator('#g8stage [data-action=club]').first.click();go('confirmClub');go('signingSkip');go('draftDraw');go('revealAll');go('beginDraft')
 page.evaluate('''()=>{window.__dialogEvents=[];const d=document.querySelector('#g8dialog');for(const type of ['cancel','close','keydown'])d.addEventListener(type,e=>{if(type==='keydown'&&e.key!=='Escape')return;window.__dialogEvents.push({type,open:d.open,modal:GCC8.ui.modal,key:e.key,when:performance.now()})});}''')
 def capture():
  return dict(rows=rows,events=page.evaluate('window.__dialogEvents'),errors=errors,sha256=a.sha256,browser=a.browser,seed=a.seed)
 try:
  for i in range(11):
   go('skipPick');page.locator('#g8stage [data-action=draftPlayer]:enabled').first.click()
   if page.locator('#g8dialog[open]').count():page.keyboard.press('Escape');page.wait_for_function('!document.querySelector("#g8dialog").open&&!GCC8.ui.modal')
   if i not in (0,10):continue
   for j in range(12):
    width=[320,390,600,768][j%4]
    page.set_viewport_size({'width':width,'height':850});page.wait_for_function('(w)=>innerWidth===w',arg=width)
    go('draftSquad');page.locator('#g8dialog').get_by_role('button',name='League picks',exact=True).click()
    assert page.locator('#g8dialog [data-v9-recent-picks] article').count()>0
    page.keyboard.press('Escape')
    immediate=page.evaluate('()=>({open:document.querySelector("#g8dialog").open,modal:GCC8.ui.modal})')
    rows.append(dict(picks=i+1,cycle=j+1,width=width,immediate=immediate))
    print('Escape immediate state',rows[-1],flush=True)
    page.wait_for_function('!document.querySelector("#g8dialog").open&&!GCC8.ui.modal')
    go('draftSquad');page.locator('#g8dialog').get_by_role('button',name='Analysis',exact=True).click()
    assert page.locator('#g8dialog .gccTeamAnalysis').is_visible()
    page.keyboard.press('Escape');page.wait_for_function('!document.querySelector("#g8dialog").open&&!GCC8.ui.modal')
    rows[-1]['reopened']=True
    print('PASS',i+1,j+1,immediate,flush=True)
  assert not errors,errors
 except Exception:
  page.screenshot(path=str(a.output.with_suffix('.png')))
  raise
 finally:
  a.output.write_text(json.dumps(capture(),indent=2))
  b.close()
print('PASS',len(rows),'draft reopen cycles')

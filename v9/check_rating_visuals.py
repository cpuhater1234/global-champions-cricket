"""Capture and check the live scouting and squad analysis panels at representative widths."""
import argparse, hashlib
from pathlib import Path
from playwright.sync_api import sync_playwright
p=argparse.ArgumentParser();p.add_argument('playable',type=Path);p.add_argument('--sha256',required=True);p.add_argument('--executable',default='/usr/bin/chromium');p.add_argument('--screenshots',type=Path,required=True);a=p.parse_args()
assert hashlib.sha256(a.playable.read_bytes()).hexdigest()==a.sha256
with sync_playwright() as w:
 b=w.chromium.launch(executable_path=a.executable);page=b.new_page(viewport={'width':1440,'height':900},reduced_motion='reduce');errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
 page.evaluate('''()=>{delete window.indexedDB; const m=new Map();Object.defineProperty(window,'localStorage',{value:{getItem:k=>m.get(k)??null,setItem:(k,v)=>m.set(k,String(v)),removeItem:k=>m.delete(k),clear:()=>m.clear(),key:i=>[...m.keys()][i]??null,get length(){return m.size}}});}''')
 page.set_content(a.playable.read_text(),wait_until='domcontentloaded');page.wait_for_function('GCC8?.read?.storageReady?.()===true');page.evaluate('document.fonts.ready')
 def go(action,*args):assert page.evaluate('([a,args])=>GCC8.dispatch(a,args)',[action,list(args)]),action
 for action in ('play','world','revealAll','clubs'):go(action)
 page.locator('#g8stage [data-action=club]').first.click();go('confirmClub')
 for action in ('signingSkip','draftDraw','revealAll','beginDraft','skipPick'):go(action)
 page.locator('.gccuiPlayerScout').first.click()
 a.screenshots.mkdir(parents=True,exist_ok=True)
 def inspect(kind,summary):
  for width in (320,390,768,1440):
   page.set_viewport_size({'width':width,'height':900});details=page.locator('#g8dialog details').filter(has=page.get_by_text(summary,exact=True));details.locator('summary').focus();page.keyboard.press('Enter')
   lists=page.locator('#g8dialog .gccSkillMeters:visible');assert lists.count()==2
   geometry=lists.evaluate_all('''ls=>ls.map(l=>{const m=l.querySelector('.gccAbilityMeter'),t=m.querySelector('.gccAbilityTrack'),s=m.querySelector('span'),v=m.querySelector('b'),r=e=>e.getBoundingClientRect();return {width:r(l).width,trackX:r(t).x,trackWidth:r(t).width,trackY:r(t).y,labelY:r(s).y,valueY:r(v).y,columns:getComputedStyle(m).gridTemplateColumns,overflow:m.scrollWidth-m.clientWidth}})''')
   assert abs(geometry[0]['trackX']-geometry[1]['trackX'])<1 and abs(geometry[0]['trackWidth']-geometry[1]['trackWidth'])<1,(kind,width,geometry)
   assert all(g['overflow']<=1 for g in geometry)
   page.locator('#g8dialog').screenshot(path=str(a.screenshots/f'{kind}-{width}.png'))
   page.keyboard.press('Enter');print(kind,width,geometry,flush=True)
 inspect('scout','Detailed attributes');page.keyboard.press('Escape')
 go('skipPick');page.locator('#g8stage [data-action=draftPlayer]:enabled').first.click();go('draftSquad');page.locator('#g8dialog').get_by_role('button',name='Analysis',exact=True).click();inspect('squad','More squad ratings')
 assert not errors,errors
 b.close()

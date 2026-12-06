"""Live, targeted heading geometry checks on the exact offline build."""
import argparse, hashlib, json
from pathlib import Path
from playwright.sync_api import sync_playwright
from check_responsive_layout import measure, write_report
p=argparse.ArgumentParser();p.add_argument('playable',type=Path);p.add_argument('--sha256',required=True);p.add_argument('--executable',default='/usr/bin/chromium');p.add_argument('--screenshots',type=Path,required=True);a=p.parse_args()
assert hashlib.sha256(a.playable.read_bytes()).hexdigest()==a.sha256
with sync_playwright() as w:
 b=w.chromium.launch(executable_path=a.executable);page=b.new_page(viewport={'width':1440,'height':900},reduced_motion='reduce');errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
 page.evaluate('''()=>{delete window.indexedDB;const m=new Map();Object.defineProperty(window,'localStorage',{value:{getItem:k=>m.get(k)??null,setItem:(k,v)=>m.set(k,String(v)),removeItem:k=>m.delete(k),clear:()=>m.clear(),key:i=>[...m.keys()][i]??null,get length(){return m.size}}});let seed=101;Math.random=()=>((seed=(1664525*seed+1013904223)>>>0)/4294967296)}''')
 page.set_content(a.playable.read_text(),wait_until='domcontentloaded');page.wait_for_function('GCC8?.read?.storageReady?.()===true');page.evaluate('document.fonts.ready')
 def go(action,*args):assert page.evaluate('([a,args])=>GCC8.dispatch(a,args)',[action,list(args)]),action
 a.screenshots.mkdir(parents=True,exist_ok=True);rows=[];measurements=[]
 def audit(kind):
  rows.extend(measure(page,kind))
  for width in (320,390,768,1024,1440):
   page.set_viewport_size({'width':width,'height':900})
   panels=page.locator('#g8stage .gccuiPanelHead:visible').evaluate_all('''es=>es.map(e=>{const h=e.querySelector('h2'),r=n=>n.getBoundingClientRect(),s=getComputedStyle(e),m=e.querySelector(':scope > span'),p=e.parentElement;return {title:h.textContent, left:r(h).left-r(e).left,right:r(e).right-r(h).right, border:s.borderBottomWidth, headingOverflow:h.scrollWidth-h.clientWidth, metaOverlap:!!m&&r(m).top<r(h).bottom&&r(m).bottom>r(h).top&&r(m).left<r(h).right-1, panelInset:parseFloat(s.paddingLeft), bodyInset:parseFloat(getComputedStyle(p.querySelector(':scope > div')||p).paddingLeft),body:!!p.matches('.gccuiMatchdayInfo,.gccuiLatestMatch')}})''')
   for x in panels:
    assert x['headingOverflow']<=1 and not x['metaOverlap'] and x['left']>=9 and x['right']>=5,(kind,width,x)
    assert x['border']=='0px',(kind,width,x)
    if x['body']:assert abs(x['panelInset']-x['bodyInset'])<1,(kind,width,x)
   measurements.append({'screen':kind,'width':width,'panels':panels})
   if width in (390,1440):page.locator('#g8stage').screenshot(path=str(a.screenshots/f'{kind}-{width}.png'))
   print(kind,width,panels,flush=True)
 for action in ('play','world','revealAll','clubs'):go(action)
 page.locator('#g8stage [data-action=club]').first.click();go('confirmClub')
 for action in ('signingSkip','draftDraw','revealAll','beginDraft','skipPick'):go(action)
 audit('Draft')
 for i in range(15):
  go('skipPick');button=page.locator('#g8stage [data-action=draftPlayer]:enabled').first
  assert button.count();go('draftPlayer',json.loads(button.get_attribute('data-args'))[0])
  if page.locator('#g8dialog[open]').count():page.keyboard.press('Escape')
 go('team');audit('XI-bench')
 for i in range(11):
  available=page.locator('#g8stage [data-action=select]:enabled');idx=available.evaluate_all('bs=>bs.findIndex(b=>GCC8.R.isKeeper(GCC8.G.byId(JSON.parse(b.dataset.args)[0])))') if i==0 else 0
  go('select',json.loads(available.nth(max(0,idx)).get_attribute('data-args'))[0])
 go('teamPane','xi');audit('XI-selected')
 go('lodge');audit('Matchday')
 go('seasonTab','fixtures');audit('Fixtures')
 go('seasonTab','ladder');audit('Ladder')
 assert not errors,errors
 write_report(a.screenshots.parent/'panel-responsive.json',rows)
 (a.screenshots.parent/'panel-geometry.json').write_text(json.dumps(measurements,indent=2))
 assert not [r for r in rows if r['overflow']>1 or r['surfaceOverflow']>1 or r['controls'] or r['headings'] or r['tightPanels']]
 b.close()

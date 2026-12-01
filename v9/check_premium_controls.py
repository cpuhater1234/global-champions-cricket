"""Inspect live menu, disclosure and draft-control geometry, and actual choices."""
import argparse, hashlib, json
from pathlib import Path
from playwright.sync_api import sync_playwright
from check_responsive_layout import resize_viewport
parser=argparse.ArgumentParser();parser.add_argument('playable',type=Path);parser.add_argument('--sha256',required=True);parser.add_argument('--browser',choices=('chromium','firefox','webkit'),default='chromium');parser.add_argument('--executable');parser.add_argument('--evidence',type=Path,required=True);args=parser.parse_args()
assert hashlib.sha256(args.playable.read_bytes()).hexdigest()==args.sha256
args.evidence.mkdir(parents=True,exist_ok=True)
rows=[];errors=[]
with sync_playwright() as w:
 b=getattr(w,args.browser).launch(executable_path=args.executable);p=b.new_page(viewport={'width':1440,'height':900},reduced_motion='reduce');p.set_default_timeout(8000);p.on('pageerror',lambda e:errors.append(str(e)))
 # Seed both browser sessions before the game scripts execute. The on-disk hash remains verified.
 html=args.playable.read_text()
 seed='<script>(()=>{let s=101;Math.random=()=>((s=(1664525*s+1013904223)>>>0)/4294967296)})()</script>'
 import re
 html,count=re.subn(r'(<head(?:\s[^>]*)?>)',lambda m:m.group(1)+seed,html,count=1,flags=re.I)
 assert count==1,'Missing document head'
 p.set_content(html,wait_until='domcontentloaded');p.wait_for_function('GCC8.read.storageReady()===true');p.evaluate('document.fonts.ready')
 menu=p.locator('nav[aria-label="Game menu"]');summary=menu.locator('summary');summary.click()
 for width in (320,390,768,1440):
  resize_viewport(p,{'width':width,'height':900})
  data=menu.evaluate('''e=>{const r=n=>n.getBoundingClientRect(),panel=e.querySelector('.gccUtilityMenu>div'),m=r(panel),buttons=[...panel.querySelectorAll('button')];return {left:m.left,right:m.right,overflow:panel.scrollWidth-panel.clientWidth,items:buttons.map(n=>({label:n.textContent, x:r(n.lastElementChild).left, height:r(n).height, border:getComputedStyle(n).borderTopWidth, overflow:n.scrollWidth-n.clientWidth}))}}''')
  assert data['left']>=-1 and data['right']<=width+1 and data['overflow']<=1 and all(v['height']>=48 and v['overflow']<=1 and v['border']=='0px' for v in data['items']),data
  assert max(v['x'] for v in data['items'])-min(v['x'] for v in data['items'])<=1,data
  rows.append({'screen':'menu','width':width,**data});print('MENU',width,data,flush=True)
  if width in (390,1440):p.screenshot(path=str(args.evidence/f'menu-{width}.png'))
 menu.get_by_role('button',name='How to play',exact=True).click()
 d=p.locator('[data-v9-dialog-body="how"] details').first
 d.locator('summary').click();d.locator('.g8guidecard').first.wait_for(state='visible')
 for width in (320,390,768,1440):
  resize_viewport(p,{'width':width,'height':900})
  data=d.evaluate('''e=>{const s=e.querySelector('summary'),b=e.querySelector('.gccGuideDisclosureBody'),r=n=>n.getBoundingClientRect(),a=getComputedStyle(s),c=getComputedStyle(b);return {height:r(s).height,headerInset:parseFloat(a.paddingLeft),bodyInset:parseFloat(c.paddingLeft),overflow:e.scrollWidth-e.clientWidth,open:e.open}}''')
  assert data['height']>=48 and data['open'] and data['overflow']<=1 and abs(data['headerInset']-data['bodyInset'])<=1,data
  rows.append({'screen':'disclosure','width':width,**data});print('GUIDE',width,data,flush=True)
  if width in (390,1440):d.scroll_into_view_if_needed();p.screenshot(path=str(args.evidence/f'guide-{width}.png'))
 p.keyboard.press('Escape');assert not p.locator('#g8dialog').evaluate('e=>e.open')
 p.get_by_role('button',name='Start new career').click();p.get_by_role('button',name='Reveal the eight clubs').click()
 def go(a):assert p.evaluate('a=>GCC8.dispatch(a,[])',a),a
 go('revealAll');go('clubs');p.locator('#g8stage [data-action=club]').first.click();go('confirmClub');go('signingSkip');go('draftDraw');go('revealAll');p.locator('#gccuiRevealNext').click()
 f=p.locator('.gccuiFilters');assert f.is_visible()
 for width in (320,390,768,1440):
  resize_viewport(p,{'width':width,'height':900})
  data=f.evaluate('''e=>{const r=n=>n.getBoundingClientRect(),items=[...e.querySelectorAll('input,select')];return {overflow:e.scrollWidth-e.clientWidth,items:items.map(n=>({id:n.id,height:r(n).height,bottom:r(n).bottom,width:r(n).width,overflow:n.scrollWidth-n.clientWidth}))}}''')
  assert data['overflow']<=1 and all(n['height']>=44 and n['overflow']<=1 for n in data['items']),data
  rows.append({'screen':'draft','width':width,**data});print('DRAFT',width,data,flush=True)
  if width in (390,1440):p.screenshot(path=str(args.evidence/f'draft-{width}.png'))
 role=f.locator('select').first;opts=role.locator('option').evaluate_all('es=>es.map(e=>e.value)');role.select_option(opts[1]);assert role.input_value()==opts[1];role.select_option(opts[0]);assert role.input_value()==opts[0]
 assert not errors,errors
 b.close()
(args.evidence/'geometry.json').write_text(json.dumps(rows,indent=2));print('PASS',len(rows),'layout checks and native selection',flush=True)

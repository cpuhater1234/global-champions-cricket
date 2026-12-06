"""Audit live foundation reveal and club selection card geometry and keyboard access."""
import argparse,json
from pathlib import Path
from playwright.sync_api import sync_playwright
p=argparse.ArgumentParser();p.add_argument('playable',type=Path);p.add_argument('--browser',required=True);p.add_argument('--evidence',type=Path,required=True);a=p.parse_args();a.evidence.mkdir(parents=True,exist_ok=True)
rows=[]
with sync_playwright() as w:
 browser=getattr(w,a.browser).launch()
 for width in (320,390,600,768,1024,1440):
  page=browser.new_page(viewport={'width':width,'height':900},reduced_motion='reduce')
  errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
  try:
   page.set_content(a.playable.read_text(),wait_until='domcontentloaded')
   page.wait_for_function('GCC8.read.storageReady()===true')
   page.evaluate('document.fonts.ready')
   def go(action):assert page.evaluate('a=>GCC8.dispatch(a,[])',action),action
   go('play');go('world');go('revealAll')
   for view in ('reveal','selection'):
    if view=='selection':go('clubs')
    root=page.locator('[data-v9-foundation="'+view+'"]')
    root.wait_for()
    data=root.evaluate("""e=>{const r=n=>n.getBoundingClientRect(),s=n=>getComputedStyle(n);return {overflow:e.scrollWidth-e.clientWidth,pageOverflow:document.documentElement.scrollWidth-innerWidth,cards:[...e.querySelectorAll('.g8franchise')].map(n=>{const body=n.querySelector('.g8clubbody'),cover=n.querySelector('.g8clubcover'),badge=cover.querySelector('.g8badge'),ticket=cover.querySelector('.g8clubticket'),action=n.querySelector('.g8clubcardaction').firstElementChild;return {name:body.querySelector('h3').textContent,top:r(n).top,height:r(n).height,width:r(n).width,left:r(n).left,right:r(n).right,cover:s(cover).backgroundColor,body:s(body).backgroundColor,border:s(n).borderTopWidth,badgeWidth:r(badge).width,badgeRight:r(badge).right,ticketLeft:r(ticket).left,actionHeight:r(action).height,actionWidth:r(action).width,actionOverflow:action.scrollWidth-action.clientWidth,bodyOverflow:body.scrollWidth-body.clientWidth,coverOverflow:cover.scrollWidth-cover.clientWidth}})}}""")
    assert len(data['cards'])==8 and data['overflow']<=1 and data['pageOverflow']<=1,(view,width,data)
    assert len({c['cover'] for c in data['cards']})>=6,(view,width,'club colours lost',data)
    for c in data['cards']:
     assert c['left']>=-1 and c['right']<=width+1 and c['bodyOverflow']<=1 and c['coverOverflow']<=1,(view,width,c)
     assert c['border']=='2px' and c['actionHeight']>=48 and c['actionOverflow']<=1 and c['badgeRight']<=c['ticketLeft']+1,(view,width,c)
     peers=[x for x in data['cards'] if abs(x['top']-c['top'])<=1]
     assert all(abs(x['height']-c['height'])<=1 and abs(x['width']-c['width'])<=1 for x in peers),(view,width,c,peers)
    assert not errors,errors
    page.screenshot(path=str(a.evidence/f'{view}-{width}.png'),full_page=True)
    rows.append({'view':view,'width':width,**data});print('PASS club identity',view,width,flush=True)
   first=root.locator('[data-action=club]').first
   first.focus();first.press('Enter')
   page.locator('#g8dialog[open]').wait_for()
   assert page.locator('#g8dialog [data-action=confirmClub]').count()==1
   page.keyboard.press('Escape')
   page.locator('#g8dialog[open]').wait_for(state='hidden')
   assert not errors,errors
  finally:page.close()
 browser.close()
(a.evidence/'geometry.json').write_text(json.dumps(rows,indent=2))
assert len(rows)==12

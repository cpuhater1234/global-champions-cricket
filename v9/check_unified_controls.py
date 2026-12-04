"""Inspect actual native draft inputs at independently initialised breakpoints."""
import argparse,json
from pathlib import Path
from playwright.sync_api import sync_playwright
p=argparse.ArgumentParser();p.add_argument('playable',type=Path);p.add_argument('--browser',required=True);p.add_argument('--evidence',type=Path,required=True);a=p.parse_args()
a.evidence.mkdir(parents=True,exist_ok=True)
rows=[]
with sync_playwright() as w:
 b=getattr(w,a.browser).launch()
 for width in (320,390,480,600,768,1024,1440):
  page=b.new_page(viewport={'width':width,'height':900},reduced_motion='reduce')
  errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
  try:
   page.set_content(a.playable.read_text(),wait_until='domcontentloaded')
   page.wait_for_function('GCC8.read.storageReady()===true')
   page.evaluate('document.fonts.ready')
   def go(action):assert page.evaluate('a=>GCC8.dispatch(a,[])',action),action
   for action in ('play','world','revealAll','clubs'):go(action)
   page.locator('#g8stage [data-action=club]').first.click()
   for action in ('confirmClub','signingSkip','draftDraw','revealAll','beginDraft'):go(action)
   root=page.locator('.gccDraftFilters')
   data=root.evaluate("""e=>{const b=n=>n.getBoundingClientRect(),s=n=>getComputedStyle(n);return {overflow:e.scrollWidth-e.clientWidth,pageOverflow:document.documentElement.scrollWidth-innerWidth,items:[...e.querySelectorAll('input,select')].map(n=>({id:n.id,height:b(n).height,width:b(n).width,left:b(n).left,right:b(n).right,top:b(n).top,bottom:b(n).bottom,font:s(n).fontSize,border:s(n).borderTopColor,radius:s(n).borderTopLeftRadius,background:s(n).backgroundColor,paddingLeft:s(n).paddingLeft,labelLeft:b(n.parentElement).left,appearance:s(n).appearance}))}}""")
   assert data['overflow']<=1 and data['pageOverflow']<=1,(width,data)
   assert len(data['items'])==2
   assert all(x['height']>=44 and x['left']>=-1 and x['right']<=width+1 and abs(x['left']-x['labelLeft'])<=1 and x['radius']=='6px' and x['font']=='16px' for x in data['items']),(width,data)
   assert len({x['border'] for x in data['items']})==1 and len({x['background'] for x in data['items']})==1,(width,data)
   role=root.get_by_role('group',name='Role')
   keeper=role.get_by_role('button',name='Wicketkeepers')
   keeper.press('Enter')
   assert keeper.get_attribute('aria-pressed')=='true'
   assert keeper.evaluate('element=>element===document.activeElement')
   role.get_by_role('button',name='All players').press('Enter')
   root.locator('#g8sort').select_option('keeping');assert root.locator('#g8sort').input_value()=='keeping'
   root.locator('#g8sort').select_option('overall')
   root.locator('#g8search').fill('zzzzzz');assert 'No players match' in page.locator('.gccDraftScroll').inner_text()
   root.locator('#g8search').fill('')
   root.screenshot(path=str(a.evidence/f'controls-{width}.png'))
   assert not errors,errors
   rows.append(dict(width=width,**data));print('PASS unified draft controls',width,flush=True)
  finally:page.close()
 b.close()
(a.evidence/'geometry.json').write_text(json.dumps(rows,indent=2))

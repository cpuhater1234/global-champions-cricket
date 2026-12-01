"""Prove a CSS deletion on the same live DOM, at independently initialised widths."""
import argparse, json, re
from pathlib import Path
from playwright.sync_api import sync_playwright

p=argparse.ArgumentParser()
p.add_argument('baseline',type=Path)
p.add_argument('--browser',required=True,choices=('chromium','firefox','webkit'))
p.add_argument('--evidence',required=True,type=Path)
a=p.parse_args()
a.evidence.mkdir(parents=True,exist_ok=True)
html=a.baseline.read_text()
seed='<script>(()=>{let s=101;Math.random=()=>((s=(1664525*s+1013904223)>>>0)/4294967296)})()</script>'
html,n=re.subn(r'(<head(?:\s[^>]*)?>)',lambda m:m.group(1)+seed,html,count=1,flags=re.I)
assert n==1
measure="""() => {
 const el=document.querySelector('.gccuiFilters'), root=el.getBoundingClientRect();
 const fields=['display','gridTemplateColumns','gridColumn','gap','padding','border','alignItems','width','height','font','color','backgroundColor','boxSizing'];
 return [el,...el.querySelectorAll('label,input,select')].map(e=>{
  const b=e.getBoundingClientRect(),s=getComputedStyle(e);
  return {tag:e.tagName,id:e.id,rect:[b.x-root.x,b.y-root.y,b.width,b.height],style:Object.fromEntries(fields.map(k=>[k,s[k]])),overflow:e.scrollWidth-e.clientWidth};
 });
}"""
remove="""() => {
 const matches=[];
 function visit(rules){for(const r of rules){if(r.selectorText==='#g8app .gccuiDraft .gccuiFilters' && r.style.padding==='12px 14px' && r.style.gap==='12px' && r.style.alignItems==='end')matches.push(r);if(r.cssRules)visit(r.cssRules)}}
 for(const sheet of document.styleSheets)visit(sheet.cssRules);
 if(matches.length!==1)throw Error('Expected one exact CSS rule, found '+matches.length);
 const r=matches[0];r.style.removeProperty('padding');r.style.removeProperty('gap');
}"""
rows=[];failures=[]
with sync_playwright() as w:
 browser=getattr(w,a.browser).launch()
 for width in (320,390,480,481,600,768,1000,1001,1024,1440):
  page=browser.new_page(viewport={'width':width,'height':900},reduced_motion='reduce')
  errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
  try:
   page.set_content(html,wait_until='domcontentloaded')
   page.wait_for_function('GCC8.read.storageReady()===true')
   page.evaluate('document.fonts.ready')
   menu=page.locator('nav[aria-label="Game menu"]')
   menu.locator('summary').click()
   bounds=menu.locator('.gccUtilityMenu>div').bounding_box()
   menu_ok=bounds is not None and bounds['x']>=-1 and bounds['x']+bounds['width']<=width+1
   if not menu_ok: page.screenshot(path=str(a.evidence/f'menu-{width}.png'))
   menu.locator('summary').click()
   def go(action):assert page.evaluate('a=>GCC8.dispatch(a,[])',action),action
   for action in ('play','world','revealAll','clubs'):go(action)
   page.locator('#g8stage [data-action=club]').first.click()
   for action in ('confirmClub','signingSkip','draftDraw','revealAll','beginDraft'):go(action)
   filters=page.locator('.gccuiFilters')
   filters.wait_for(state='visible')
   before=page.evaluate(measure)
   page.evaluate(remove)
   after=page.evaluate(measure)
   same=before==after
   if not same:failures.append(f'Cascade differs at {width}px')
   if errors:failures.append(f'Browser errors at {width}px: {errors}')
   rows.append({'width':width,'menu_ok':menu_ok,'menu_bounds':bounds,'equivalent':same,'before':before,'after':after,'errors':errors})
   print('FIXED_VIEWPORT',width,'cascade',same,'menu',menu_ok,flush=True)
   if width in (390,1440) or not same:filters.screenshot(path=str(a.evidence/f'filters-{width}.png'))
  finally:
   page.close()
 browser.close()
(a.evidence/'fixed-geometry.json').write_text(json.dumps(rows,indent=2))
assert not failures,failures
print('PASS same-DOM cascade equivalence at all ten widths',flush=True)

"""Compare independently loaded builds at fixed widths with matched draft turns."""
import argparse,json,re
from pathlib import Path
from playwright.sync_api import sync_playwright
p=argparse.ArgumentParser()
p.add_argument('baseline',type=Path);p.add_argument('candidate',type=Path)
p.add_argument('--browser',required=True);p.add_argument('--evidence',type=Path,required=True)
a=p.parse_args();a.evidence.mkdir(parents=True,exist_ok=True)
seed='<script>(()=>{let s=101;Math.random=()=>((s=(1664525*s+1013904223)>>>0)/4294967296)})()</script>'
def seeded(path):
 html,n=re.subn(r'(<head(?:\s[^>]*)?>)',lambda m:m.group(1)+seed,path.read_text(),count=1,flags=re.I)
 assert n==1
 return html
measure="""() => {
 const el=document.querySelector('.gccuiFilters'), root=el.getBoundingClientRect();
 const fields=['display','gridTemplateColumns','gridColumn','gap','padding','border','alignItems','width','height','font','color','backgroundColor','boxSizing'];
 return [el,...el.querySelectorAll('label,input,select')].map(e=>{
  const b=e.getBoundingClientRect(),s=getComputedStyle(e);
  return {tag:e.tagName,id:e.id,rect:[b.x-root.x,b.y-root.y,b.width,b.height],style:Object.fromEntries(fields.map(k=>[k,s[k]])),overflow:e.scrollWidth-e.clientWidth};
 });
}"""
rows=[]
with sync_playwright() as w:
 browser=getattr(w,a.browser).launch()
 for width in (320,390,480,481,600,768,1000,1001,1024,1440):
  values=[]
  for version,path in [('baseline',a.baseline),('candidate',a.candidate)]:
   page=browser.new_page(viewport={'width':width,'height':900},reduced_motion='reduce')
   errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
   try:
    page.set_content(seeded(path),wait_until='domcontentloaded')
    page.wait_for_function('GCC8.read.storageReady()===true')
    page.evaluate('document.fonts.ready')
    def go(action):assert page.evaluate('a=>GCC8.dispatch(a,[])',action),action
    for action in ('play','world','revealAll','clubs'):go(action)
    page.locator('#g8stage [data-action=club]').first.click()
    for action in ('confirmClub','signingSkip','draftDraw','revealAll','beginDraft'):go(action)
    if page.locator('.gccuiTurn').get_attribute('data-v9-turn')!='user':go('skipPick')
    page.locator('.gccuiTurn[data-v9-turn=user]').wait_for()
    filters=page.locator('.gccuiFilters');filters.wait_for()
    page.evaluate('async()=>{for(let i=0;i<4;i++)await new Promise(requestAnimationFrame)}')
    values.append({'turn':page.locator('.gccuiTurn').inner_text(),'filterBounds':filters.bounding_box(),'controls':page.evaluate(measure),'errors':errors})
    if width in (320,390,1440):filters.screenshot(path=str(a.evidence/f'{version}-{width}.png'))
   finally:page.close()
  passed=values[0]==values[1] and not any(v['errors'] for v in values)
  row={'width':width,'passed':passed,'baseline':values[0],'candidate':values[1]}
  rows.append(row);print('INDEPENDENT_FIXED',width,passed,flush=True)
 browser.close()
(a.evidence/'independent-fixed.json').write_text(json.dumps(rows,indent=2))
assert len(rows)==10 and all(row['passed'] for row in rows),[row['width'] for row in rows if not row['passed']]
print('PASS 10 independent fixed-viewport comparisons',flush=True)

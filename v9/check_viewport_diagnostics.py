"""Distinguish browser viewport invalidation from live GCC layout regressions."""
import argparse,json,time
from pathlib import Path
from playwright.sync_api import sync_playwright

p=argparse.ArgumentParser()
p.add_argument('playable',type=Path)
p.add_argument('--browser',required=True)
p.add_argument('--evidence',type=Path,required=True)
a=p.parse_args();a.evidence.mkdir(parents=True,exist_ok=True)
widths=(1440,320,390,480,481,600,601,768,1440,320,1440)
probe_css="""#gccViewportProbe{position:fixed;pointer-events:none;visibility:hidden;width:17px;height:1px}
@media(max-width:480px){#gccViewportProbe{width:31px}}
@media(min-width:481px) and (max-width:600px){#gccViewportProbe{width:47px}}"""
snapshot="""() => {
 const e=document.getElementById('gccViewportProbe'),m=document.querySelector('.gccUtilityMenu[open]>div');
 const b=m?.getBoundingClientRect(),s=m&&getComputedStyle(m),root=document.documentElement;
 return {inner:[innerWidth,innerHeight],client:[root.clientWidth,root.clientHeight],
 visual:[visualViewport?.width,visualViewport?.height],mq:[matchMedia('(max-width:480px)').matches,matchMedia('(max-width:600px)').matches],
 probe:parseFloat(getComputedStyle(e).width),menu:b?{left:b.left,right:b.right,position:s.position,top:b.top}:null};
}"""
def good(s,width):
 expected=31 if width<=480 else 47 if width<=600 else 17
 return (s['inner']==[width,900] and s['mq']==[width<=480,width<=600]
         and s['probe']==expected and (not s['menu'] or
         (s['menu']['left']>=-1 and s['menu']['right']<=width+1)))

rows=[]
with sync_playwright() as w:
 browser=getattr(w,a.browser).launch()
 for mode in ('minimal-content','game-content','game-file'):
  page=browser.new_page(viewport={'width':1440,'height':900},reduced_motion='reduce')
  errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
  try:
   if mode=='game-file':
    page.goto(a.playable.resolve().as_uri(),wait_until='domcontentloaded')
   else:
    page.set_content('<!doctype html><meta name="viewport" content="width=device-width,initial-scale=1"><body></body>' if mode=='minimal-content' else a.playable.read_text(),wait_until='domcontentloaded')
   if mode!='minimal-content':
    page.wait_for_function('GCC8.read.storageReady()===true')
    page.evaluate('document.fonts.ready')
    page.locator('nav[aria-label="Game menu"] summary').click()
   page.add_style_tag(content=probe_css)
   page.evaluate("()=>{const e=document.createElement('div');e.id='gccViewportProbe';document.body.append(e)}")
   for index,width in enumerate(widths):
    page.set_viewport_size({'width':width,'height':900})
    samples=[]
    started=time.monotonic()
    for delay in (0,50,100,200,400,800,1600):
     if delay:page.wait_for_timeout(delay)
     state=page.evaluate(snapshot)
     samples.append({'elapsed_ms':round((time.monotonic()-started)*1000),**state})
     if len(samples)>=2 and good(samples[-1],width) and good(samples[-2],width):break
    passed=len(samples)>=2 and good(samples[-1],width) and good(samples[-2],width)
    row={'mode':mode,'index':index,'width':width,'passed':passed,'samples':samples}
    rows.append(row);print('VIEWPORT',json.dumps(row),flush=True)
    if not passed:page.screenshot(path=str(a.evidence/f'{mode}-{index}-{width}.png'))
   rows.append({'mode':mode,'errors':errors,'passed':not errors})
  except Exception as exc:
   rows.append({'mode':mode,'exception':str(exc),'passed':False})
   print('MODE_EXCEPTION',mode,str(exc),flush=True)
  finally:page.close()
 browser.close()
(a.evidence/'viewport.json').write_text(json.dumps(rows,indent=2))
print('VIEWPORT SUMMARY',sum(r['passed'] for r in rows if 'width' in r),'/',sum('width' in r for r in rows),flush=True)
assert len([r for r in rows if 'width' in r])==len(widths)*3 and all(r['passed'] for r in rows), 'Viewport or runtime failure; inspect evidence'

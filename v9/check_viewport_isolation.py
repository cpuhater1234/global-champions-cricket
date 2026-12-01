"""Isolate stale media-rule invalidation without changing the shipped game."""
import argparse,json
from pathlib import Path
from playwright.sync_api import sync_playwright
p=argparse.ArgumentParser()
p.add_argument('playable',type=Path);p.add_argument('--browser',required=True);p.add_argument('--evidence',type=Path,required=True)
a=p.parse_args();a.evidence.mkdir(parents=True,exist_ok=True)
html=a.playable.read_text()
widths=(1440,320,390,480,481,600,601,768,1440,320,1440)
probe_css="""#gccViewportProbe{position:fixed;pointer-events:none;visibility:hidden;width:17px;height:1px}
@media(max-width:480px){#gccViewportProbe{width:31px}}
@media(min-width:481px) and (max-width:600px){#gccViewportProbe{width:47px}}"""
observe="""<script>
window.__gccRO=[];
const NativeRO=window.ResizeObserver;
if(NativeRO) window.ResizeObserver=class extends NativeRO{
 constructor(callback){const stack=new Error().stack;super((entries,observer)=>{
 window.__gccRO.push({stack,targets:entries.map(e=>({id:e.target.id,cls:String(e.target.className),width:e.contentRect.width,height:e.contentRect.height})),width:innerWidth});
 if(window.__gccRO.length>80)window.__gccRO.shift();
 if(!window.__gccDisableRO)callback(entries,observer);
 });}
};
</script>"""
import re
def inject(source,markup):
 out,n=re.subn(r'(<head(?:\s[^>]*)?>)',lambda m:m.group(1)+markup,source,count=1,flags=re.I)
 assert n==1
 return out
snapshot="""() => {
 const e=document.getElementById('gccViewportProbe'),m=document.querySelector('.gccUtilityMenu[open]>div');
 const b=m?.getBoundingClientRect(),s=m&&getComputedStyle(m);
 return {inner:innerWidth,client:document.documentElement.clientWidth,mq:[matchMedia('(max-width:480px)').matches,matchMedia('(max-width:600px)').matches],
 probe:parseFloat(getComputedStyle(e).width),menu:b?{left:b.left,right:b.right,top:b.top}:null,
 rootStyle:document.documentElement.getAttribute('style'),hudStyle:document.querySelector('#g8hud')?.getAttribute('style')||null};
}"""
def good(s,width):
 expected=31 if width<=480 else 47 if width<=600 else 17
 return s['inner']==width and s['mq']==[width<=480,width<=600] and s['probe']==expected and (not s['menu'] or (s['menu']['left']>=-1 and s['menu']['right']<=width+1))
rows=[]
with sync_playwright() as w:
 browser=getattr(w,a.browser).launch()
 def page():return browser.new_page(viewport={'width':1440,'height':900},reduced_motion='reduce')
 def open_game(p,source=html):
  p.set_content(source,wait_until='domcontentloaded')
  p.wait_for_function('GCC8.read.storageReady()===true')
  p.evaluate('document.fonts.ready')
  p.locator('nav[aria-label="Game menu"] summary').click()
 source=page();open_game(source)
 # Retain exactly the rendered markup and authored CSS, but remove executable scripts and inline handlers.
 static=source.evaluate("""()=>{const root=document.documentElement.cloneNode(true);root.querySelectorAll('script').forEach(n=>n.remove());for(const n of root.querySelectorAll('*'))for(const a of [...n.attributes])if(/^on/i.test(a.name))n.removeAttribute(a.name);return '<!doctype html>'+root.outerHTML}""")
 styles=source.evaluate("""()=>[...document.querySelectorAll('style')].map(n=>n.outerHTML).join('')""")
 source.close()
 for mode in ('css-only','static-game','live-observed','live-observer-paused','live-css-invalidation'):
  pg=page();errors=[];pg.on('pageerror',lambda e:errors.append(str(e)))
  try:
   if mode=='css-only':pg.set_content('<!doctype html><html><head>'+styles+'</head><body></body></html>')
   elif mode=='static-game':pg.set_content(static,wait_until='domcontentloaded')
   else:
    open_game(pg,inject(html,observe))
    if mode=='live-observer-paused':pg.evaluate('window.__gccDisableRO=true')
   pg.add_style_tag(content=probe_css)
   pg.evaluate("()=>{const e=document.createElement('div');e.id='gccViewportProbe';document.body.append(e)}")
   for index,width in enumerate(widths):
    pg.set_viewport_size({'width':width,'height':900})
    pg.wait_for_timeout(100)
    before=pg.evaluate(snapshot)
    if mode=='live-css-invalidation':
     # Diagnostic only: test if a harmless stylesheet mutation forces the stalled cascade to recalculate.
     pg.evaluate("""()=>{const sheet=document.getElementById('gccViewportProbe').ownerDocument.styleSheets;const s=sheet[sheet.length-1];const i=s.insertRule(':root{--gcc-diagnostic-invalidation:1}',s.cssRules.length);s.deleteRule(i)}""")
     pg.wait_for_timeout(100)
    after=pg.evaluate(snapshot)
    row={'mode':mode,'index':index,'width':width,'before':before,'after':after,'passed':good(after,width)}
    rows.append(row);print('ISOLATION',json.dumps(row),flush=True)
   traces=pg.evaluate('window.__gccRO||[]')
   (a.evidence/f'{mode}-observer.json').write_text(json.dumps(traces,indent=2))
   print('OBSERVER_TRACES',mode,json.dumps(traces[-8:]),flush=True)
   print('RUNTIME_ERRORS',mode,json.dumps(errors),flush=True)
  except Exception as exc:
   rows.append({'mode':mode,'exception':str(exc),'passed':False});print('ISOLATION_EXCEPTION',mode,str(exc),flush=True)
  finally:pg.close()
 browser.close()
(a.evidence/'isolation.json').write_text(json.dumps(rows,indent=2))
for mode in ('css-only','static-game','live-observed','live-observer-paused','live-css-invalidation'):
 subset=[r for r in rows if r['mode']==mode]
 print('ISOLATION_SUMMARY',mode,sum(r['passed'] for r in subset),'/',len(subset),flush=True)
# Failure is expected in diagnostic variants. Require complete evidence rather than calling a failed game layout a pass.
assert len(rows)==len(widths)*5 and all('before' in r for r in rows),'Incomplete diagnostic evidence'

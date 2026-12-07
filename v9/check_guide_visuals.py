"""Live menu/guide layout and keyboard regression, exact pinned candidate."""
import hashlib,json,sys,os
from pathlib import Path
from playwright.sync_api import sync_playwright

def resolve_executable():
    """Return an explicit Chromium path if configured; otherwise let Playwright find its own."""
    return os.environ.get('GCC_CHROMIUM') or os.environ.get('CHROMIUM_EXECUTABLE') or None
path=Path(sys.argv[1]); assert hashlib.sha256(path.read_bytes()).hexdigest()==sys.argv[2]
shots=Path(sys.argv[3]);shots.mkdir(exist_ok=True)
with sync_playwright() as w:
 b=w.chromium.launch(executable_path=resolve_executable(),args=['--no-sandbox']);p=b.new_page(viewport={'width':1440,'height':900},reduced_motion='reduce');p.set_default_timeout(5000);errors=[];p.on('pageerror',lambda e:errors.append(str(e)))
 p.set_content(path.read_text(),wait_until='domcontentloaded');p.wait_for_function('GCC8.read.storageReady()===true')
 menu=p.locator('#g8hud .gccUtilityMenu');dialog=p.locator('#g8dialog');rows=[]
 for label in ('Profile','How to play','How it works','The breakaway story','Stuff for nerds'):
  p.set_viewport_size({'width':1440,'height':900});menu.locator('summary').click();menu.get_by_role('button',name=label,exact=True).click();assert dialog.evaluate('e=>e.open'),label
  assert dialog.locator('[data-v9-dialog-body]').count()==1
  for width in (320,390,768,1024,1440):
   p.set_viewport_size({'width':width,'height':900});p.wait_for_timeout(60)
   data=dialog.evaluate('''e=>{const r=n=>n.getBoundingClientRect(),visible=n=>n.getClientRects().length>0&&getComputedStyle(n).visibility!=='hidden',els=[...e.querySelectorAll('.g8guideintro,.g8guidecard,.g8guidecardhead,.g8guidecard h3,.g8guidecard p,.g8guidefooter,.gccGuideNav,.g8modalhead,.g8modalbody')].filter(visible),head=e.querySelector('#g8dialogTitle'),close=e.querySelector('.g8dialogclose'),card=e.querySelector('.g8guidecard');return {overflow:els.filter(n=>n.scrollWidth-n.clientWidth>2).map(n=>[n.className,n.scrollWidth,n.clientWidth]),page:document.documentElement.scrollWidth-innerWidth,modal:e.scrollWidth-e.clientWidth,headOverlap:r(head).right-r(close).left,close:[r(close).width,r(close).height],card:card?getComputedStyle(card).backgroundColor:null,nav:[...e.querySelectorAll('.gccGuideNav')].map(n=>r(n).height)}}''')
   assert not data['overflow'] and data['page']<=1 and data['modal']<=1 and data['headOverlap']<=0 and min(data['close'])>=44 and all(h>=44 for h in data['nav']), (label,width,data)
   if data['card'] is not None: assert data['card']=='rgb(38, 58, 46)'
   rows.append({'label':label,'width':width,**data}); print('CHECK',label,width,data,flush=True)
   if width in (390,1440):p.screenshot(path=str(shots/f'{label.replace(" ","-")}-{width}.png'))
  # Nested guides remain operable; check one disclosure per guide if present.
  detail=dialog.locator('.g8guiderules details').first
  if detail.count():detail.locator('summary').click();assert detail.evaluate('e=>e.open')
  p.keyboard.press('Escape');assert not dialog.evaluate('e=>e.open');assert p.evaluate("document.activeElement.matches('.gccUtilityMenu > summary')")
 assert not errors,errors
 (shots/'geometry.json').write_text(json.dumps(rows,indent=2));b.close()

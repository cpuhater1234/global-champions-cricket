"""Exercise the actual draft, squad report, XI and rating geometry at four widths."""
import argparse, hashlib, json
from pathlib import Path
from playwright.sync_api import sync_playwright
parser=argparse.ArgumentParser();parser.add_argument('playable',type=Path);parser.add_argument('--sha256',required=True);parser.add_argument('--browser',choices=('chromium','firefox','webkit'),default='chromium');parser.add_argument('--executable');parser.add_argument('--evidence',type=Path,required=True);args=parser.parse_args()
assert hashlib.sha256(args.playable.read_bytes()).hexdigest()==args.sha256
args.evidence.mkdir(exist_ok=True,parents=True)
rows=[];errors=[]
with sync_playwright() as w:
 b=getattr(w,args.browser).launch(executable_path=args.executable);p=b.new_page(viewport={'width':1440,'height':900},reduced_motion='reduce');p.set_default_timeout(8000);p.on('pageerror',lambda e:errors.append(str(e)))
 p.set_content(args.playable.read_text(),wait_until='domcontentloaded');p.wait_for_function('GCC8.read.storageReady()===true');p.evaluate('document.fonts.ready')
 def go(a,*args):assert p.evaluate('([a,args])=>GCC8.dispatch(a,args)',[a,list(args)]),a
 def resize(width):
  p.set_viewport_size({'width':width,'height':900});p.wait_for_function('(w)=>innerWidth===w&&matchMedia(`(width: ${w}px)`).matches',arg=width);p.evaluate('async()=>{for(let i=0;i<4;i++)await new Promise(requestAnimationFrame)}')
 def audit(label,root):
  for width in (320,390,768,1440):
   resize(width)
   data=root.evaluate('''e=>{const r=n=>n.getBoundingClientRect(),s=n=>getComputedStyle(n),coverage=[...e.querySelectorAll('.gccuiCoverageItem')],groups=[...e.querySelectorAll('.gccuiDraftGroup')],ratings=[...e.querySelectorAll('.gccAbilityTrack')].filter(n=>r(n).height>0&&n.closest('details:not([open])')===null);return {overflow:e.scrollWidth-e.clientWidth,pageOverflow:document.documentElement.scrollWidth-innerWidth,coverage:coverage.map(n=>({border:s(n).borderTopWidth,overflow:n.scrollWidth-n.clientWidth,h:r(n).height})),groups:groups.map(n=>({border:s(n).borderTopWidth,overflow:n.scrollWidth-n.clientWidth})),tracks:ratings.map(n=>({height:r(n).height,x:r(n).x,width:r(n).width,fill:s(n.firstElementChild).backgroundColor,bg:s(n).backgroundColor}))}}''')
   assert data['overflow']<=1 and data['pageOverflow']<=1,(label,width,data)
   assert all(n['border']=='0px' and n['overflow']<=1 for n in data['coverage']+data['groups']),(label,width,data)
   assert all(n['height']==7 for n in data['tracks']),(label,width,data)
   rows.append({'screen':label,'width':width,**data});print('PASS',label,width,flush=True)
   if width in (390,1440):p.evaluate('window.scrollTo(0,0);document.querySelector("#g8dialog[open]")?.scrollTo(0,0)');p.screenshot(path=str(args.evidence/f'{label}-{width}.png'),animations='disabled')
 go('play');go('world');go('revealAll');go('clubs');p.locator('#g8stage [data-action=club]').first.click();go('confirmClub');go('signingSkip');go('draftDraw');go('revealAll');go('beginDraft')
 for i in range(15):
  go('skipPick');btn=p.locator('#g8stage [data-action=draftPlayer]:enabled').first;go('draftPlayer',json.loads(btn.get_attribute('data-args'))[0]);
  if p.locator('#g8dialog[open]').count():p.keyboard.press('Escape')
  if i==3:
   audit('draft',p.locator('[data-v9-draft-room]'))
   resize(390);go('draftSquad');audit('draft-squad',p.locator('#g8dialog'));p.keyboard.press('Escape');resize(1440)
 go('team')
 for i in range(11):
  available=p.locator('#g8stage [data-action=select]:enabled');idx=available.evaluate_all('bs=>bs.findIndex(b=>GCC8.R.isKeeper(GCC8.G.byId(JSON.parse(b.dataset.args)[0])))') if i==0 else 0;go('select',json.loads(available.nth(max(0,idx)).get_attribute('data-args'))[0])
 audit('xi',p.locator('[data-v9-team]'))
 # Icon-only controls still need a visible, comprehensible affordance.
 go('teamPane','xi')
 for width in (320,360,390,480,600,760,768,900,1024,1440):
  resize(width)
  controls=p.locator('#g8stage .gccuiOrderRow [data-action=swapSelected]:visible')
  assert controls.count()==11,(width,controls.count())
  geometry=controls.evaluate_all("""es=>es.map(e=>{const s=e.querySelector('span'),r=e.getBoundingClientRect(),q=s.getBoundingClientRect(),c=getComputedStyle(s);return {text:s.textContent,width:r.width,height:r.height,textWidth:q.width,textHeight:q.height,display:c.display,overflow:e.scrollWidth-e.clientWidth,contained:q.left>=r.left-1&&q.right<=r.right+1&&q.top>=r.top-1&&q.bottom<=r.bottom+1}})""")
  assert all(x['text']=='Swap' and x['height']>=44 and x['width']>=44 and x['textWidth']>0 and x['textHeight']>0 and x['display']!='none' and x['overflow']<=1 and x['contained'] for x in geometry),(width,geometry)
  assert p.evaluate('document.documentElement.scrollWidth<=innerWidth+1'),width
  rows.append({'screen':'xi-swap-labels','width':width,'controls':geometry})
  print('PASS visible XI replacement labels',width,len(geometry),flush=True)
  if width in (320,390,1440):p.evaluate('scrollTo(0,0)');p.screenshot(path=str(args.evidence/f'xi-actions-{width}.png'),animations='disabled')

 # Slice 3: native disabled and pressed semantics, real modal and bench swap journey.
 for width in (1280,390,320):
  resize(width);go('teamPane','xi')
  controls=p.locator('.gccXIControl:visible')
  assert controls.evaluate_all('es=>es.every(e=>{const r=e.getBoundingClientRect();return r.width>=44&&r.height>=44})'),width
  assert p.locator('.gccuiArrows:visible').first.evaluate('e=>getComputedStyle(e).gap')=='8px',width
  analysis=p.locator('.gccuiAnalysis')
  assert analysis.get_attribute('aria-haspopup')=='dialog' and analysis.get_attribute('aria-expanded')=='false'
  analysis.press('Enter')
  assert p.locator('#g8dialog[open]').count()==1 and analysis.get_attribute('aria-expanded')=='true'
  p.keyboard.press('Escape')
  assert analysis.get_attribute('aria-expanded')=='false' and analysis.evaluate('e=>e===document.activeElement')
  assert analysis.evaluate("""e=>e.matches(':focus-visible')&&getComputedStyle(e).outlineWidth==='3px'&&getComputedStyle(e).outlineColor==='rgb(241, 192, 107)'&&getComputedStyle(e).outlineOffset==='2px'""")
  move=p.locator('.gccXIMove:enabled:visible').first
  action_args=move.get_attribute('data-args');move.press('Enter')
  assert p.evaluate('a=>document.activeElement.dataset.action==="move"&&document.activeElement.dataset.args===a',action_args)
  go('teamPane','squad')
  swap=p.locator('[data-action=swapIn]:enabled:visible').first
  incoming=json.loads(swap.get_attribute('data-args'))[0];swap.press('Enter')
  assert p.locator('.gccuiSwapIncoming').count()==1
  assert p.locator('.gccuiSwapIncoming').get_attribute('data-key')==f'xi-player-{incoming}'
  assert p.locator('.gccuiSwapIncoming [data-action=swapIn]').get_attribute('aria-pressed')=='true'
  assert p.locator('.gccuiSwapCandidate').count()==11 and p.locator('[data-action=swapIn][aria-pressed=true]').count()==1
  assert p.locator('[data-action=lodge]').is_disabled() and analysis.is_disabled()
  assert p.locator('.gccuiSwapIncoming .gccXISwapBadge').inner_text()=='SWAPPING'
  assert p.locator('.gccuiSwapCandidate .gccXISwapBadge').count()==11
  go('cancelSwap')
  assert p.locator('.gccuiSwapIncoming,.gccuiSwapCandidate').count()==0
  assert p.locator('[data-action=swapIn][aria-pressed=true]').count()==0
  go('teamPane','xi')
  assert p.evaluate('document.documentElement.scrollWidth<=innerWidth+1')
  print('PASS Slice 3 XI controls and swap identity',width,flush=True)
 p.locator('#g8stage .gccuiOrderRow [data-action=swapSelected]:enabled').first.click()
 assert p.locator('[data-v9-xi-swap=react]').is_visible()
 p.keyboard.press('Escape')
 assert p.locator('#g8stage .gccuiOrderRow').count()==11
 go('teamAnalysis');d=p.locator('#g8dialog .gccTeamAnalysis details').first;d.locator('summary').click();audit('analysis',p.locator('#g8dialog'))
 for width in (320,390,768,1440):
  resize(width);tracks=p.locator('#g8dialog .gccTeamAnalysis .gccAbilityTrack:visible');a=tracks.first.bounding_box();z=tracks.last.bounding_box();assert abs(a['x']-z['x'])<1 and abs(a['width']-z['width'])<1,(width,a,z)
 p.keyboard.press('Escape');go('lodge');assert p.locator('[data-v9-matchday=react]').count() or p.locator('#g8stage').get_attribute('data-view')=='matchday'
 assert not errors,errors
 b.close()
(args.evidence/'geometry.json').write_text(json.dumps(rows,indent=2));print('PASS',len(rows),'responsive checks, aligned tracks and live selection',flush=True)

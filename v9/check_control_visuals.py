"""Live filter controls, keyboard access and XI geometry, exact candidate hash."""
import argparse,hashlib,json
from pathlib import Path
from playwright.sync_api import sync_playwright
from check_responsive_layout import measure,write_report
p=argparse.ArgumentParser();p.add_argument('playable',type=Path);p.add_argument('--sha256',required=True);p.add_argument('--screenshots',type=Path,required=True);p.add_argument('--executable',default='/usr/bin/chromium');a=p.parse_args()
assert hashlib.sha256(a.playable.read_bytes()).hexdigest()==a.sha256
a.screenshots.mkdir(parents=True,exist_ok=True)
with sync_playwright() as w:
 b=w.chromium.launch(executable_path=a.executable);page=b.new_page(viewport={'width':1440,'height':900},reduced_motion='reduce');errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
 page.evaluate('''()=>{delete window.indexedDB;const m=new Map();Object.defineProperty(window,'localStorage',{value:{getItem:k=>m.get(k)??null,setItem:(k,v)=>m.set(k,String(v)),removeItem:k=>m.delete(k),clear:()=>m.clear(),key:i=>[...m.keys()][i]??null,get length(){return m.size}}});let seed=101;Math.random=()=>((seed=(1664525*seed+1013904223)>>>0)/4294967296)}''')
 page.set_content(a.playable.read_text(),wait_until='domcontentloaded');page.wait_for_function('GCC8?.read?.storageReady?.()===true');page.evaluate('document.fonts.ready')
 def go(action,*args):assert page.evaluate('([a,args])=>GCC8.dispatch(a,args)',[action,list(args)]),action
 for action in ('play','world','revealAll','clubs'):go(action)
 page.locator('#g8stage [data-action=club]').first.click();go('confirmClub')
 for action in ('signingSkip','draftDraw','revealAll','beginDraft','skipPick'):go(action)
 metrics=[];responsive=measure(page,'Draft')
 for width in (320,390,768,1024,1440):
  page.set_viewport_size({'width':width,'height':900})
  controls=page.locator('.gccuiFilters :is(input,select)').evaluate_all('''es=>es.map(e=>{const s=getComputedStyle(e),r=e.getBoundingClientRect();return {id:e.id,width:r.width,height:r.height,paddingRight:s.paddingRight,backgroundImage:s.backgroundImage,appearance:s.appearance,top:r.top}})''')
  print('Draft',width,controls,flush=True)
  assert all(c['height']>=44 for c in controls),controls
  assert all('data:image/svg+xml' in c['backgroundImage'] and float(c['paddingRight'].replace('px',''))>=30 for c in controls if c['id']!='g8search'),controls
  metrics.append({'state':'Draft','width':width,'controls':controls})
  if width in (390,1440):page.screenshot(path=str(a.screenshots/f'Draft-{width}.png'))
 page.locator('#g8filter').select_option('WK-BAT');assert page.locator('.gccDraftScroll article').count()>0;assert page.locator('.gccDraftScroll article:not(.g8role-WK-BAT)').count()==0
 page.locator('#g8filter').select_option('ALL');page.locator('#g8sort').select_option('keeping');assert 'Keeping' in page.locator('.gccuiDraftHint').inner_text();page.locator('#g8sort').select_option('overall')
 page.locator('#g8search').fill('zzzzzz');assert 'No players match' in page.locator('.gccDraftScroll').inner_text();page.locator('#g8search').fill('')
 for i in range(15):
  go('skipPick');button=page.locator('#g8stage [data-action=draftPlayer]:enabled').first
  assert button.count();go('draftPlayer',json.loads(button.get_attribute('data-args'))[0])
  if page.locator('#g8dialog[open]').count():page.keyboard.press('Escape')
 go('team')
 for i in range(11):
  available=page.locator('#g8stage [data-action=select]:enabled');idx=available.evaluate_all('bs=>bs.findIndex(b=>GCC8.R.isKeeper(GCC8.G.byId(JSON.parse(b.dataset.args)[0])))') if i==0 else 0
  go('select',json.loads(available.nth(max(0,idx)).get_attribute('data-args'))[0])
 go('teamPane','xi');responsive+=measure(page,'XI')
 for width in (320,390,768,1024,1440):
  page.set_viewport_size({'width':width,'height':900})
  rows=page.locator('.gccuiOrderRow:visible').evaluate_all('''es=>es.map(e=>({height:e.getBoundingClientRect().height,buttons:[...e.querySelectorAll('.gccuiRosterActions button')].map(b=>({width:b.getBoundingClientRect().width,height:b.getBoundingClientRect().height}))}))''')
  print('XI',width,rows[0],flush=True)
  assert len(rows)==11 and all(b['width']>=44 and b['height']>=44 for r in rows for b in r['buttons']),rows
  if width==1440:assert max(r['height'] for r in rows)<=72,rows
  metrics.append({'state':'XI','width':width,'rows':rows})
  if width in (390,1440):page.screenshot(path=str(a.screenshots/f'XI-{width}.png'))
 assert not errors,errors
 write_report(a.screenshots.parent/'control-responsive.json',responsive)
 (a.screenshots.parent/'control-geometry.json').write_text(json.dumps(metrics,indent=2))
 assert not [r for r in responsive if r['overflow']>1 or r['surfaceOverflow']>1 or r['controls'] or r['headings'] or r['tightPanels']],responsive
 print('PASS filters, 15 draft selections, XI, 10 responsive states',flush=True);b.close()

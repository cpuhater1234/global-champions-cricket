"""Live matchday, preview and broadcast checks on the exact candidate."""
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
 def check_hud(label,width):
  p.wait_for_function("""()=>{const h=document.getElementById('g8hud');return h&&document.documentElement.style.getPropertyValue('--gcc-hud-height')===Math.ceil(h.getBoundingClientRect().height)+'px'}""",timeout=5000)
  p.evaluate('async()=>{for(let i=0;i<4;i++)await new Promise(requestAnimationFrame)}')
  assert p.evaluate("""()=>document.documentElement.style.getPropertyValue('--gcc-hud-height')===Math.ceil(document.getElementById('g8hud').getBoundingClientRect().height)+'px'"""),(label,width,'stale HUD clearance')
  assert not errors,(label,width,errors)
 def audit(label,root):
  for width in ((320,390,620,768,1440) if label=='preview' else (320,390,768,1440)):
   resize(width)
   check_hud(label,width)
   if label=='live':
    broadcast=p.locator('.gcc-livegrid')
    surfaces=broadcast.evaluate("""e=>({overflow:e.scrollWidth-e.clientWidth,panels:[...e.children].map(n=>({bg:getComputedStyle(n).backgroundColor,border:getComputedStyle(n).borderTopWidth,overflow:n.scrollWidth-n.clientWidth})),align:getComputedStyle(e).alignItems,gap:getComputedStyle(e).gap})""")
    assert surfaces['overflow']<=1 and surfaces['align']=='start' and surfaces['gap']=='12px',(width,surfaces)
    assert len(surfaces['panels'])==2 and all(x['overflow']<=1 and x['border']=='2px' and x['bg']=='rgb(32, 43, 36)' for x in surfaces['panels']),(width,surfaces)
    print('PASS independent broadcast panels',width,flush=True)
   if label=='result':
    result=p.locator('[data-v9-result-score=react]')
    surfaces=result.evaluate("""e=>({overflow:e.scrollWidth-e.clientWidth,page:document.documentElement.scrollWidth-innerWidth,bg:getComputedStyle(e).backgroundColor,border:getComputedStyle(e).borderLeftWidth,sides:[...e.querySelectorAll('.gccuiScoreSide')].map(n=>({overflow:n.scrollWidth-n.clientWidth,bg:getComputedStyle(n).backgroundColor,h:n.getBoundingClientRect().height,header:n.querySelector('header').getBoundingClientRect().height})),worm:getComputedStyle(document.querySelector('.gcc-worm')).backgroundColor})""")
    assert surfaces['overflow']<=1 and surfaces['page']<=1 and surfaces['bg']=='rgb(32, 43, 36)' and surfaces['border']=='2px' and surfaces['worm']=='rgb(32, 43, 36)',(width,surfaces)
    assert len(surfaces['sides'])==2 and all(x['overflow']<=1 and x['bg']=='rgb(24, 35, 28)' for x in surfaces['sides']),(width,surfaces)
    if width<=760:assert all(x['header']<=100 for x in surfaces['sides']),(width,surfaces)
    print('PASS result surface and mobile geometry',width,flush=True)
   if label=='preview':
    tactics=p.locator('#g8dialog .gccMatchTactics')
    phase_geometry=tactics.evaluate("""e=>({overflow:e.scrollWidth-e.clientWidth,border:getComputedStyle(e).borderLeftWidth,panels:[...e.querySelectorAll('.gccTacticsGrid>label')].map(n=>{const r=n.getBoundingClientRect(),s=n.querySelector('select'),sr=s.getBoundingClientRect(),phase=n.querySelector('.gccTacticsPhase');return {width:r.width,height:r.height,top:r.top,selectHeight:sr.height,selectWidth:sr.width,overflow:n.scrollWidth-n.clientWidth,selectOverflow:s.scrollWidth-s.clientWidth,phaseOverflow:phase.scrollWidth-phase.clientWidth,bg:getComputedStyle(n).backgroundColor}})})""")
    assert phase_geometry['overflow']<=1 and phase_geometry['border']=='2px' and len(phase_geometry['panels'])==3 and all(x['overflow']<=1 and x['phaseOverflow']<=1 and x['selectOverflow']<=1 and x['selectHeight']>=44 and x['bg']=='rgb(38, 56, 45)' for x in phase_geometry['panels']),(width,phase_geometry)
    for control in tactics.locator('select').all():
     assert control.evaluate("""e=>{const c=getComputedStyle(e),ctx=document.createElement('canvas').getContext('2d');ctx.font=c.font;return [...e.options].every(o=>ctx.measureText(o.text).width<=e.clientWidth-parseFloat(c.paddingLeft)-parseFloat(c.paddingRight)+1)}"""),width
     for value in ('attack','control','matchup'):
      control.select_option(value);assert control.input_value()==value
    tactics.screenshot(path=str(args.evidence/f'tactics-{width}.png'),animations='disabled')
    print('PASS phase panels and all tactic options',width,flush=True)
   data=root.evaluate('''e=>{const r=n=>n.getBoundingClientRect(),visible=n=>r(n).width>0&&r(n).height>0&&!n.closest('details:not([open])'),badges=[...e.querySelectorAll('.g8previewside,.gccuiLiveSide')].map(n=>{const mark=n.querySelector('.gccV9PreviewBadge'),name=n.querySelector('h2,h3');return {name:name.textContent,visible:visible(mark),gap:r(name).left-r(mark).right,overflow:name.scrollWidth-name.clientWidth}}),controls=[...e.querySelectorAll('button,select')].filter(visible).map(n=>({label:n.textContent,height:r(n).height,overflow:n.scrollWidth-n.clientWidth}));return {overflow:e.scrollWidth-e.clientWidth,pageOverflow:document.documentElement.scrollWidth-innerWidth,badges,controls,scoreSides:[...e.querySelectorAll('.gccuiLiveSide>div>strong')].map(n=>({score:n.textContent,overflow:n.scrollWidth-n.clientWidth})),tactics:[...e.querySelectorAll('.gccTacticsGrid select')].map(n=>({height:r(n).height,width:r(n).width,y:r(n).top}))}}''')
   assert data['overflow']<=1 and data['pageOverflow']<=1,(label,width,data)
   assert all(n['overflow']<=1 and (not n['visible'] or n['gap']>=4) for n in data['badges']),(label,width,data)
   assert all(n['overflow']<=1 for n in data['scoreSides']),(label,width,data)
   assert all(n['height']>=44 for n in data['tactics']),(label,width,data)
   if width>=768 and data['tactics']:assert max(n['y'] for n in data['tactics'])-min(n['y'] for n in data['tactics'])<=1,(label,width,data)
   rows.append({'screen':label,'width':width,**data});print('PASS',label,width,flush=True)
   if width in (390,1440):p.evaluate('window.scrollTo(0,0);document.querySelector("#g8dialog[open]")?.scrollTo(0,0)');p.screenshot(path=str(args.evidence/f'{label}-{width}.png'),animations='disabled')
 go('play');go('world');go('revealAll');go('clubs');p.locator('#g8stage [data-action=club]').first.click();go('confirmClub');go('signingSkip');go('draftDraw');go('revealAll');go('beginDraft')
 for i in range(15):
  go('skipPick');btn=p.locator('#g8stage [data-action=draftPlayer]:enabled').first;go('draftPlayer',json.loads(btn.get_attribute('data-args'))[0]);
  if p.locator('#g8dialog[open]').count():p.keyboard.press('Escape')
 go('team')
 for i in range(11):
  available=p.locator('#g8stage [data-action=select]:enabled');idx=available.evaluate_all('bs=>bs.findIndex(b=>GCC8.R.isKeeper(GCC8.G.byId(JSON.parse(b.dataset.args)[0])))') if i==0 else 0;go('select',json.loads(available.nth(max(0,idx)).get_attribute('data-args'))[0])
 go('lodge');audit('matchday',p.locator('[data-v9-matchday=react]'));go('prepare');audit('preview',p.locator('#g8dialog'))
 controls=p.locator('.gccTacticsGrid select');assert controls.count()==3
 for control in controls.all():control.select_option('attack');assert control.input_value()=='attack';control.select_option('matchup')
 p.get_by_role('button',name='Play match',exact=True).click()
 if p.locator('#g8dialog [data-action=tossBat]:visible').count():go('tossBat')
 audit('prematch',p.locator('[data-v9-prematch=react]'))
 p.get_by_role('button',name='Start match',exact=True).click();p.locator('[data-v9-scoreboard=react]').wait_for();audit('live',p.locator('[data-v9-scoreboard=react]'))
 go('matchSkip');assert p.locator('.gccuiScorecard').is_visible();audit('result',p.locator('#g8stage'))
 assert not errors,errors
 b.close()
(args.evidence/'geometry.json').write_text(json.dumps(rows,indent=2));print('PASS',len(rows),'live match layout checks and tactics',flush=True)

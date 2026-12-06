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
  for width in (320,390,768,1440):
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
 go('lodge');audit('matchday',p.locator('[data-v9-matchday=react]'))
 # Exercise the real two-panel matchday state, rather than a fabricated DOM fixture.
 go('editXI')
 pid=p.evaluate('GCC8.roster().find(p=>GCC8.managementPlayerData(p)?.choices)?.id')
 assert pid is not None,'No eligible player for match preparation regression'
 go('manageInspect',pid)
 management=p.locator('#g8dialog [data-v9-player-management]')
 management.locator('.g8commitmentoptions summary').click()
 management.get_by_role('button',name='Commit to a three-match run').click()
 assert p.evaluate('(id)=>GCC8.managementState().players[id].promise?.status',pid)=='active'
 p.keyboard.press('Escape')
 go('lodge')
 matchday=p.locator('[data-v9-matchday=react]')
 decisions=matchday.locator('.gccuiMatchDecisions')
 assert decisions.is_visible(),'Expected live squad decision panel'
 grid=matchday.locator('.gccuiMatchGrid')
 assert grid.locator(':scope > *').count()==2
 for index,width in enumerate((1440,390,320,480,600,768,1024,1440,390,320)):
  resize(width);check_hud('matchday-decisions',width)
  p.evaluate('window.scrollTo(0,0)')
  data=grid.evaluate("""e=>{
   const bounds=n=>{const r=n.getBoundingClientRect();return {left:r.left,right:r.right,top:r.top,bottom:r.bottom,width:r.width,height:r.height,overflow:n.scrollWidth-n.clientWidth}};
   const root=bounds(e),panels=[...e.children].map(bounds);
   const controls=[...e.querySelectorAll('button,summary')].filter(n=>n.getClientRects().length&&n.getBoundingClientRect().width>0&&n.getBoundingClientRect().height>0).map(n=>({label:n.textContent.trim(),...bounds(n)}));
   const a=panels[0],b=panels[1];
   return {root,panels,controls,viewport:document.documentElement.clientWidth,overlap:Math.min(a.right,b.right)-Math.max(a.left,b.left)>1&&Math.min(a.bottom,b.bottom)-Math.max(a.top,b.top)>1};
  }""")
  rows.append({'screen':'matchday-decisions','width':width,'iteration':index,**data})
  p.screenshot(path=str(args.evidence/f'matchday-decisions-{index}-{width}.png'),animations='disabled',full_page=True)
  print('MATCHDAY DECISIONS',width,json.dumps(data),flush=True)
  root=data['root'];viewport=data['viewport']
  assert root['left']>=-1 and root['right']<=viewport+1 and root['overflow']<=1,(width,data)
  assert not data['overlap'] and all(n['left']>=root['left']-1 and n['right']<=root['right']+1 and n['overflow']<=1 for n in data['panels']),(width,data)
  assert all(n['left']>=root['left']-1 and n['right']<=root['right']+1 for n in data['controls']),(width,data)
  print('PASS live two-panel matchday containment',width,flush=True)
 weather=p.evaluate("""()=>GCC_DATA.clubs.flatMap(c=>Array.from({length:19},(_,i)=>2008+i).flatMap(year=>Array.from({length:16},(_,i)=>({club:c.abbr,...GCC8.G.matchWeather(c,i+1,year)}))))""")
 assert len(weather)==36*19*16
 assert all(x['label']!='Settled' for x in weather)
 assert all(x['label']=='Under the roof' and x['newBallPace']==x['middleSpin']==x['boundary']==0 for x in weather if x['club']=='REN')
 print('PASS weather wording over',len(weather),'club/year/round combinations',flush=True)
 go('prepare');audit('preview',p.locator('#g8dialog'))
 assert 'Settled' not in p.locator('[data-v9-preview=react]').inner_text()
 controls=p.locator('.gccTacticsGrid select');assert controls.count()==3
 plans={'powerplay':'attack','middle':'control','death':'matchup'}
 hints={'attack':'Push for runs and wickets; accept risk.','control':'Limit risk and contain runs.','matchup':'Balance scoring and wicket pressure.'}
 for phase,plan in plans.items():
  control=p.locator('#gccCaptaincy-'+phase);control.select_option(plan)
  assert control.input_value()==plan
  assert p.locator('#gccTacticsHint-'+phase).inner_text()==hints[plan]
  assert control.evaluate('e=>e.closest("label").dataset.approach')==plan
 for width in (320,390,768,1440):
  resize(width)
  assert {k:p.locator('#gccCaptaincy-'+k).input_value() for k in plans}==plans
  assert p.locator('.gccTacticsHint').evaluate_all('ns=>ns.every(n=>n.scrollWidth<=n.clientWidth+1)')
  p.locator('#g8dialog').evaluate('e=>e.scrollTop=0')
  p.screenshot(path=str(args.evidence/f'tactics-selected-{width}.png'),animations='disabled')
  print('PASS tactical descriptions, selections and containment',width,flush=True)
 p.get_by_role('button',name='Play match',exact=True).click()
 if p.locator('#g8dialog [data-action=tossBat]:visible').count():go('tossBat')
 assert p.evaluate('GCC8.G.state.results[0].captaincy')==plans
 print('PASS selected tactics passed to simulation',flush=True)
 audit('prematch',p.locator('[data-v9-prematch=react]'))
 p.get_by_role('button',name='Start match',exact=True).click();p.locator('[data-v9-scoreboard=react]').wait_for();audit('live',p.locator('[data-v9-scoreboard=react]'))
 go('matchSkip');assert p.locator('.gccuiScorecard').is_visible();audit('result',p.locator('#g8stage'))
 assert not errors,errors
 b.close()
(args.evidence/'geometry.json').write_text(json.dumps(rows,indent=2));print('PASS',len(rows),'live match layout checks and tactics',flush=True)

"""Check shared development component, no duplicate players, exact data and geometry."""
import hashlib,sys,json
from pathlib import Path
from playwright.sync_api import sync_playwright
path=Path(sys.argv[1]);assert hashlib.sha256(path.read_bytes()).hexdigest()==sys.argv[2]
shots=Path('development-visuals');shots.mkdir(exist_ok=True)
with sync_playwright() as w:
 b=w.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox']);p=b.new_page(viewport={'width':1440,'height':900},reduced_motion='reduce');p.set_default_timeout(5000);errors=[];p.on('pageerror',lambda e:errors.append(str(e)))
 p.set_content(path.read_text(),wait_until='domcontentloaded');p.wait_for_function('GCC8.read.storageReady()===true');p.evaluate('document.fonts.ready')
 p.evaluate('''()=>{const rows=[{id:1,name:'Muttiah Muralitharan',delta:3,from:87,to:90,recorded:true,changes:[{label:'Bowling accuracy',delta:3,from:87,to:90},{label:'Fielding',delta:-1,from:60,to:59}]},{id:2,name:'Long Player Name',delta:-4,from:83,to:79,recorded:true,changes:[{label:'Batting',delta:-4,from:83,to:79}]},{id:3,name:'Returning Player',delta:0,from:77,to:77,recorded:true,changes:[{label:'Power',delta:1,from:76,to:77}]},{id:4,name:'Older Save Player',delta:0,from:70,to:70,recorded:false,changes:[]},{id:5,name:'Young Player',delta:1,from:65,to:66,recorded:true,changes:[]}];window.devFixture={year:2009,top:rows.slice(0,2),rows};const h=document.createElement('div');h.id='dev-market';document.querySelector('#g8stage').append(h);GCCV9.renderStage(h,'dynasty',{phase:'market',market:{heading:{title:'Prepare your squad'},managing:false,steps:{active:0,steps:[['Squad update','Review your players'],['Draft room','Fill vacant places'],['Opening XI','Name your side']]},overview:{club:'Club',year:2009,vacancies:4,staying:11,retired:['Retired Player'],need:'Fill vacancies'},scouting:{unavailable:true},development:devFixture,rules:{retired:4,remaining:0,releases:0,trades:2,vacancies:4},movements:[],analysis:{heading:'11 of 15 selected',detail:'Review your squad'},arrivals:{count:0,players:[]}}});}''')
 def audit(host,kind):
  panel=host.locator('[data-v9-development]');assert panel.evaluate("e=>Object.keys(e).some(k=>k.startsWith('__reactFiber$'))")
  assert panel.locator('dd').all_text_contents()==['2','2','1'];assert panel.locator('dd').evaluate_all("ns=>ns.map(n=>getComputedStyle(n).color)")==['rgb(168, 223, 169)','rgb(228, 234, 228)','rgb(255, 181, 165)'];assert panel.locator('[data-v9-development-row]:visible').count()==2
  panel.locator('.gccDevAll > summary').click();assert panel.locator('[data-v9-development-row]:visible').count()==5
  assert panel.locator('.gccDevName').all_text_contents()==['Muttiah Muralitharan','Long Player Name','Returning Player','Older Save Player','Young Player']
  assert panel.locator('.gccDevDelta').all_text_contents()==['+3','-4','0','0','+1']
  panel.locator('.gccDevDetail summary').first.click();assert panel.locator('.gccDevSkills:visible li').all_text_contents()==['Bowling accuracy87 → 90+3','Fielding60 → 59-1']
  assert panel.get_by_text('Skill history unavailable.',exact=True).is_visible()
  for width in (320,390,768,1024,1440):
   p.set_viewport_size({'width':width,'height':900})
   data=panel.evaluate('''e=>{const r=n=>n.getBoundingClientRect(),s=n=>getComputedStyle(n);return {width:r(e).width,overflow:e.scrollWidth-e.clientWidth,ink:s(e.querySelector('h3')).color,rows:[...e.querySelectorAll('.gccDevRow')].map(n=>({overflow:n.scrollWidth-n.clientWidth,children:[...n.querySelector('header').children].map(c=>({x:r(c).x,right:r(c).right,overflow:c.scrollWidth-c.clientWidth}))})),summary:[...e.querySelectorAll('dt,dd')].map(n=>n.scrollWidth-n.clientWidth),skill:[...e.querySelectorAll('.gccDevSkills li')].filter(n=>n.getClientRects().length).map(n=>n.scrollWidth-n.clientWidth)}}''')
   assert data['overflow']<=1 and data['ink']=='rgb(237, 243, 237)' and max(data['summary'])<=1,(kind,width,data)
   assert all(row['overflow']<=1 and all(c['overflow']<=1 for c in row['children']) for row in data['rows']) and max(data['skill'])<=1,(kind,width,data)
   print('PASS',kind,width,round(data['width']),flush=True)
   if width in (390,1440):
    p.set_viewport_size({'width':width,'height':1800});panel.screenshot(path=str(shots/f'{kind}-{width}.png'));p.set_viewport_size({'width':width,'height':900})
  panel.locator('.gccDevAll > summary').click()
 audit(p.locator('#dev-market'),'Offseason')
 # Render the same data in the real dialog container (controlled fixture).
 p.evaluate('''()=>{const d=document.querySelector('#g8dialog');if(!d.open)d.showModal();GCCV9.renderDialog(d,{title:'Team analysis',body:{kind:'teamAnalysis',analysis:{heading:'Squad analysis',detail:'Review squad'},development:devFixture}})}''')
 audit(p.locator('#g8dialog'),'Dialog')
 assert not errors,errors;b.close()

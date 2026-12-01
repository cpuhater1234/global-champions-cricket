"""Controlled React trade and release fixtures: exact values, actions, layout and colors."""
import hashlib,sys,json
from pathlib import Path
from playwright.sync_api import sync_playwright
path=Path(sys.argv[1]);assert hashlib.sha256(path.read_bytes()).hexdigest()==sys.argv[2]
shots=Path('trade-visuals');shots.mkdir(exist_ok=True)
with sync_playwright() as w:
 b=w.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox']);p=b.new_page(viewport={'width':1440,'height':900},reduced_motion='reduce');p.set_default_timeout(5000);errors=[];p.on('pageerror',lambda e:errors.append(str(e)))
 p.set_content(path.read_text(),wait_until='domcontentloaded');p.wait_for_function('GCC8.read.storageReady()===true')
 p.evaluate('''()=>{const rating=(label,value)=>({label,value,tone:'#a8dfa9'});const card=(id,name,keeping)=>({id,name,overall:80,role:keeping?'Wicketkeeper':'Bowler',bat:rating('Batting',82),bowl:rating('Bowling',83),keeping:keeping?rating('Keeping',91):null,age:28,form:'Good',fitness:'Available'});const field=(input,label,selected,card)=>({input,label,selected,options:[{value:'',text:'Choose player'},{value:selected,text:card?card.name:'Round 1 pick'}],card});const impact={problem:'',keeper:false,picks:['round 1'],before:15,after:14,departures:2,rows:[{label:'Batting',a:75,b:78,delta:3},{label:'Bowling',a:76,b:73,delta:-3},{label:'Keeping',a:70,b:70,delta:0}]};window.tradeFixtures={trade:{kind:'tradeBuilder',context:'Preseason window · 2 of 2 trades left',rules:'Up to two players per club.',partner:{input:'tradeClub',label:'Other club',selected:'ABC',options:[{value:'ABC',text:'Other cricket club'}]},status:'Ready',sides:[{kind:'give',label:'You give',icon:'',fields:[field('tradeOffer','Your player',1,card(1,'Muttiah Muralitharan',false)),field('tradePick','Your draft pick (optional)','R1',null)]},{kind:'receive',label:'You receive',icon:'',fields:[field('tradeTarget','Their player',2,card(2,'Kumar Sangakkara',true))]}],impact,blocked:false},tradeReview:{kind:'tradeReview',give:{players:[{id:1,name:'Muttiah Muralitharan',role:'Bowler',age:36,overall:90},{id:3,name:'Glenn McGrath',role:'Bowler',age:38,overall:89}],picks:['1']},take:{players:[{id:2,name:'Kumar Sangakkara',role:'Wicketkeeper',age:30,overall:91}],picks:[]},impact,mid:false,blocked:false},release:{kind:'releaseReview',id:1,name:'Muttiah Muralitharan',before:15,after:14,vacancies:0,nextVacancies:1,warning:'Review squad balance',remaining:1}};window.showTradeFixture=key=>{const d=document.querySelector('#g8dialog');if(!d.open)d.showModal();d.dataset.prompt=key;GCCV9.renderDialog(d,{title:key==='trade'?'Build a trade':key==='tradeReview'?'Review your trade':'Release player?',body:tradeFixtures[key]})};}''')
 results=[]
 for kind in ('trade','tradeReview','release'):
  p.evaluate('key=>showTradeFixture(key)',kind)
  root=p.locator('#g8dialog');root.locator('.g8modalbody').wait_for()
  if kind!='release':
   assert root.locator('.gccTradeRestrictions strong').all_text_contents()==['14 players','1 trade','2 voluntary departures']
   assert root.locator('.gccTradeEffects,.g8tradeeffects,.gccTradeBudget').count()==0
   assert 'Estimated XI' not in root.inner_text()
   assert 'last recognised wicketkeeper' not in root.inner_text()
  if kind=='trade':
   assert root.locator('.gccTradePlayer .gccAbilityMeter').count()==0
   assert root.locator('.gccTradePlayer .g8rowrating').all_text_contents()==['80','80']
   assert root.locator('.gccTradePlayer p').all_text_contents()==['Bowler · Age 28','Wicketkeeper · Age 28']
   assert root.locator('[data-trade-scout]').evaluate_all('ns=>ns.map(n=>n.dataset.args)')==['[1]','[2]'];assert root.locator('[data-action=propose]').is_enabled()
  elif kind=='tradeReview':
   assert root.locator('[data-action=confirmTrade]').is_enabled()
   assert root.locator('.gccTradeAssetList .g8rowrating').all_text_contents()==['90','89','91']
  else:assert root.locator('[data-action=confirmRelease]').get_attribute('data-args')=='[1]'
  for width in (320,390,768,1024,1440):
   p.set_viewport_size({'width':width,'height':900})
   data=root.evaluate('''e=>{const visible=n=>n.getClientRects().length&&getComputedStyle(n).visibility!=='hidden';const nodes=[...e.querySelectorAll('.gccTradePackage,.gccTradeSide,.gccTradePlayer,.gccTradeField,.gccTradeRestrictions,.gccTradeRestrictions p,.gccTradeAssetList header,.gccTradeAssetList,.g8consequences,.g8consequences strong')].filter(visible);return {bad:nodes.filter(n=>n.scrollWidth-n.clientWidth>1).map(n=>[n.className,n.textContent,n.scrollWidth,n.clientWidth]),overflow:Math.max(0,...nodes.map(n=>n.scrollWidth-n.clientWidth)),dialog:e.scrollWidth-e.clientWidth,cols:e.querySelector('.gccTradePackage')?getComputedStyle(e.querySelector('.gccTradePackage')).gridTemplateColumns:null,controls:[...e.querySelectorAll('.gccTradeField select,.gccTradePlayer button')].filter(visible).map(n=>n.getBoundingClientRect().height),buttonStyle:[...e.querySelectorAll(".gccTradePlayer button")].map(n=>[getComputedStyle(n).minHeight,getComputedStyle(n).height,getComputedStyle(n).maxHeight])}}''')
   assert data['overflow']<=1 and data['dialog']<=1 and all(x>=43 for x in data['controls']),(kind,width,data)
   results.append({'kind':kind,'width':width,**data});print('PASS',kind,width,data,flush=True)
   if width in (390,1440):p.screenshot(path=str(shots/f'{kind}-{width}.png'))
 p.evaluate("()=>{tradeFixtures.trade.impact.keeper=true;showTradeFixture('trade')}")
 assert 'last recognised wicketkeeper' in root.inner_text()
 assert not errors,errors
 Path('trade-geometry.json').write_text(json.dumps(results,indent=2));b.close()

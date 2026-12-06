"""Focused ownership and data checks for supporting dialog components."""
import hashlib,sys,os
from pathlib import Path
from playwright.sync_api import sync_playwright
path=Path(sys.argv[1]); assert hashlib.sha256(path.read_bytes()).hexdigest()==sys.argv[2]
with sync_playwright() as w:
 b=w.chromium.launch(executable_path=os.environ.get('GCC_CHROMIUM','/usr/bin/chromium'))
 p=b.new_page(viewport={'width':390,'height':844}); errors=[];p.on('pageerror',lambda e:errors.append(str(e)))
 p.set_content(path.read_text(),wait_until='domcontentloaded');p.wait_for_function('!!window.GCCV9')
 p.evaluate("()=>{const h=document.createElement('div');h.id='fixture';document.body.append(h);window.testBody=body=>GCCV9.renderDialog(h,{title:'Test',body});}")
 def show(body,selector):
  p.evaluate('body=>testBody(body)',body);loc=p.locator('#fixture '+selector);assert loc.count()==1;assert loc.evaluate("e=>Object.keys(e).some(k=>k.startsWith('__reactFiber$'))");return loc
 for resume in (True,False):
  loc=show({'kind':'careerChoice','resume':resume},'[data-v9-career-choice]');assert loc.locator('[data-action=fresh]').count()==1;assert loc.locator('[data-action='+('continueSaved' if resume else 'close')+']').count()==1
  for width in (320,390,768,1440):
   p.set_viewport_size({'width':width,'height':844})
   assert loc.locator('p').evaluate_all("items=>items.every(p=>getComputedStyle(p).textAlign==='center')"),width
  p.set_viewport_size({'width':390,'height':844})
 print('PASS centered restart and resume alternatives across four widths',flush=True)
 club={'kind':'clubConfirm','name':'Club & Co','colour':'#ff0000','ink':'#000','badge':'','meta':['City','Country','League'],'identity':'Club identity','ground':'Ground','trait':'Pace','groundRead':'Ground read','plan':{'title':'Plan','priorities':[['First','Note'],['Second','Note']]},'bands':[{'label':'Spin','band':'Grips','position':70,'ends':['Skids on','Neutral','Grips']}]}
 loc=show(club,'[data-v9-club-confirm]');assert loc.locator('[role=img]').get_attribute('aria-label')=='Spin: Grips';assert loc.locator('[data-action=confirmClub]').count();assert loc.locator('.g8clubpriorities li').count()==2
 print('PASS club identity, condition gauge and selection action',flush=True)
 loc=show({'kind':'ratingDetail','value':83,'explanation':'Role fit','overall':81,'roles':79,'keeping':90,'options':{'squad':False,'options':[{'id':4,'name':'Player & Co','ability':{'label':'Ability','value':88,'tone':'#aaa'}}]}},'[data-v9-rating-detail]');assert '83/99' in loc.inner_text();assert loc.locator('[role=img]').get_attribute('aria-label')=='Ability 88 out of 99'
 print('PASS rating explanation, XI and leading options',flush=True)
 player={'id':4,'name':'Player & Co','country':'Australia','role':'BAT','roleLabel':'Batter','age':24,'overall':80,'detail':'Opener','fitness':'Available'}
 for current in (None,'Prior cover'):
  loc=show({'kind':'injuryCover','name':'Injured player','current':current,'options':[player]},'[data-v9-injury-cover]');assert loc.locator('[data-action=signCover]').get_attribute('data-args')=='[4]';assert 'Injured player' in loc.inner_text();assert ('Prior cover' in loc.inner_text())==bool(current)
 print('PASS injury cover and replacement variants',flush=True)
 loc=show({'kind':'drawReview','staying':13,'retired':2,'released':0,'vacancies':2,'rule':{'title':'Fresh annual draw','copy':'Snake order'}},'[data-v9-draw-review]');assert loc.locator('.g8rulenote').evaluate("e=>Object.keys(e).some(k=>k.startsWith('__reactFiber$'))");assert 'Snake order' in loc.inner_text()
 print('PASS draft draw rule note ownership',flush=True)
 club={'name':'Club','colour':'#123456','ink':'#fff','badge':'','label':'HOME'}
 loc=show({'kind':'matchPreview','year':2008,'round':1,'home':club,'away':{**club,'name':'Away'},'ground':'Ground','trait':'Pace','weather':'Fine','lineup':[{'id':1,'name':'Player','role':'Batter'}],'pitch':{'description':'Fast','signals':[{'label':'Pace','value':'High'}],'weather':None},'comparison':{'rows':[{'label':'Your death batting','edge':'you','verdict':'Your edge','bars':[{'abbr':'ABC','colour':'#123456','ink':'#fff','rating':90,'tone':'#fff','strength':90}]}]},'playIcon':'','editIcon':''},'[data-v9-preview]');
 for selector in ('[data-v9-pitch]','[data-v9-matchup]'):
  target=p.locator('#fixture '+selector);assert target.evaluate("e=>Object.keys(e).some(k=>k.startsWith('__reactFiber$'))")
 assert not errors,errors
 print('PASS match preview pitch and matchup native ownership',flush=True);b.close()

import argparse,hashlib,json
from pathlib import Path
from playwright.sync_api import sync_playwright
parser=argparse.ArgumentParser();parser.add_argument('playable',type=Path);parser.add_argument('--sha256',required=True);parser.add_argument('--browser',default='chromium',choices=['chromium','firefox','webkit']);parser.add_argument('--executable');parser.add_argument('--evidence',type=Path,required=True);a=parser.parse_args();assert hashlib.sha256(a.playable.read_bytes()).hexdigest()==a.sha256;a.evidence.mkdir(parents=True,exist_ok=True)
with sync_playwright() as w:
 b=getattr(w,a.browser).launch(executable_path=a.executable);p=b.new_page(viewport={'width':1440,'height':900},reduced_motion='reduce');p.set_default_timeout(8000);errors=[];p.on('pageerror',lambda e:errors.append(str(e)))
 p.evaluate('()=>{let seed=101;Math.random=()=>((seed=(1664525*seed+1013904223)>>>0)/4294967296)}');p.set_content(a.playable.read_text(),wait_until='domcontentloaded');p.wait_for_function('GCC8.read.storageReady()===true');p.evaluate('document.fonts.ready')
 def go(action,*v):assert p.evaluate('([a,args])=>GCC8.dispatch(a,args)',[action,list(v)]),action
 def resize(width):
  p.set_viewport_size({'width':width,'height':900});p.wait_for_function('(w)=>innerWidth===w',arg=width);p.evaluate('async()=>{for(let i=0;i<4;i++)await new Promise(requestAnimationFrame)}')
 go('play');assert p.evaluate('()=>{const d=Date.now;try{Date.now=()=>101;return GCC8.dispatch("world",[])}finally{Date.now=d}}');go('revealAll');go('clubs');p.locator('#g8stage [data-action=club]').first.click();go('confirmClub');go('signingSkip');go('draftDraw');go('revealAll');go('beginDraft')
 for i in range(15):
  go('skipPick');available=p.locator('#g8stage [data-action=draftPlayer]:enabled');idx=available.evaluate_all('bs=>bs.findIndex(b=>GCC8.R.isKeeper(GCC8.G.byId(JSON.parse(b.dataset.args)[0])))') if i==0 else 0;go('draftPlayer',json.loads(available.nth(max(0,idx)).get_attribute('data-args'))[0]);
  if p.locator('#g8dialog[open]').count():p.keyboard.press('Escape');p.wait_for_function('!document.querySelector("#g8dialog").open&&!GCC8.ui.modal')
 go('team');
 for i in range(11):
  available=p.locator('#g8stage [data-action=select]:enabled');idx=available.evaluate_all('bs=>bs.findIndex(b=>GCC8.R.isKeeper(GCC8.G.byId(JSON.parse(b.dataset.args)[0])))') if i==0 else 0;go('select',json.loads(available.nth(max(0,idx)).get_attribute('data-args'))[0])
 go('lodge');go('prepare')
 weather=p.evaluate('()=>{const g=GCC8.G.matchGroundForFixture(GCC8.G.nextUserFixture());return g.weather}')
 condition=p.locator('#g8dialog .g8previewvenue .gccWeatherCondition');assert condition.is_visible();assert condition.locator('strong').inner_text()==weather['label']
 print('actual preview',weather,condition.get_attribute('data-weather-kind'),flush=True)
 for width in [320,390,600,768,1024,1440]:
  resize(width);assert condition.evaluate('e=>e.scrollWidth<=e.clientWidth+1&&e.getBoundingClientRect().right<=innerWidth+1');assert p.locator('#g8dialog').evaluate('e=>e.scrollWidth<=e.clientWidth+1');p.locator('#g8dialog').evaluate('e=>e.scrollTop=0');p.screenshot(path=str(a.evidence/f'preview-{width}.png'),animations='disabled')
 icons=p.evaluate('''()=>{const seen={};for(const home of GCC_DATA.clubs)for(let round=1;round<=16;round++){const weather=GCC8.G.matchWeather(home,round,2008);const key=home.ground==='Docklands Stadium'?'roof':weather.code;if(seen[key])continue;const props=GCC8.groundDetailData({...home,weather});const div=document.createElement('div');div.innerHTML=GCCV9.pitch(props);const c=div.querySelector('.gccWeatherCondition');seen[key]={label:c.querySelector('strong').textContent,icons:[...c.querySelectorAll('svg')].map(s=>s.dataset.weatherIcon),source:weather.label};}return seen;}''');assert len(icons)==5,icons
 for key,types in {'SETTLED':['normal'],'HOT_DRY':['sun','temperature'],'OVERCAST':['cloud'],'COOL_DAMP':['humidity','temperature'],'roof':['roof']}.items():assert icons[key]['icons']==types and icons[key]['label']==icons[key]['source'],icons
 print('weather icon coverage',json.dumps(icons),flush=True)
 # The existing scripted research fixture is independent of ordinary rain.
 p.evaluate('()=>{GCC8_LIVE_RAIN.plan=()=>null;GCC8_LIVE_RAIN.equalAllocation=()=>20}')
 # Capture real match inputs, independently simulate an interrupted chase; only
 # the test playback result is replaced, never the persisted career result.
 p.evaluate('''()=>{window.__inningsArgs=[];const orig=GCC8_DELIVERY.play;GCC8_DELIVERY.play=function(args){window.__inningsArgs.push(args);return orig(args)};window.__restoreDelivery=()=>GCC8_DELIVERY.play=orig;}''')
 p.get_by_role('button',name='Play match',exact=True).click();
 if p.locator('#g8dialog [data-action=tossBat]:visible').count():go('tossBat')
 p.evaluate('()=>{window.__restoreDelivery();}');p.get_by_role('button',name='Start match',exact=True).click();p.locator('[data-v9-scoreboard=react]').wait_for();
 data=p.evaluate('''()=>{const X=GCC8;const r=X.ui.result;const chase=window.__inningsArgs.find(a=>a.batClub.abbr===r.battingSecond.abbr&&a.bowlClub.abbr===r.battingFirst.abbr&&a.context.chasing);if(!chase)throw Error('no real chase inputs');const initial=chase.context.target;let seed=177;const random=()=>((seed=(Math.imul(seed,1664525)+1013904223)>>>0)/4294967296);const target=initial-12;const changed=GCC8_DELIVERY.play({...chase,random,context:{...chase.context,rainEvents:[{atBall:7,action:'reduce',minutes:23,overs:12,target},{atBall:18,action:'resume',minutes:10},{atBall:29,action:'stop',minutes:45}]}});const copy=structuredClone(r),key=r.battingSecond.abbr===r.home.abbr?'homeInnings':'awayInnings';copy[key]=changed;const card=copy.scorecard.innings[1];Object.assign(card,changed.card,{total:changed.total,wickets:changed.wickets,balls:changed.balls});X.ui.result=copy;X.ui.match={...X.ui.match,running:false,presentationVersion:3};const frames=X.deliveryFrames(copy);window.__weatherFrames=frames;const indexes=frames.flatMap((f,i)=>f.rain?[{index:i,kind:f.rain.kind,target:f.target,allocation:f.allocation,after:f.after,total:f.total,balls:f.balls,wickets:f.wickets}]:[]);return {initial,target,indexes};}''')
 print('rain frames',json.dumps(data),flush=True);assert [r['kind'] for r in data['indexes']]==['delay','reduce','delay','resume','delay','stop'],data;assert data['indexes'][0]['target']==data['initial'] and data['indexes'][0]['allocation']==20 and data['indexes'][1]['target']==data['target'] and data['indexes'][1]['allocation']==12
 for r in data['indexes']:
  props=p.evaluate('''index=>{const X=GCC8;X.ui.match.count=index+1;const props=X.ballReveal();GCCV9.renderStage(document.querySelector('#g8stage'),'matchReveal',props);return props;}''',r['index']);loc=p.locator('[data-v9-rain]');assert loc.get_attribute('data-v9-rain')==r['kind'];assert loc.locator('[data-weather-icon=rain]').count()==1;assert f"{r['total']}/{r['wickets']}" in [s['score'] for s in props['scoreboard']['sides']]
  if r['kind']=='reduce':assert loc.get_by_text(str(data['target']),exact=True).is_visible();assert f"from {12*6-r['balls']} balls" in props['scoreboard']['context']
  if r['kind']=='delay':assert loc.get_by_text('Revised target',exact=True).count()==0
  if r['kind']=='stop':assert props['scoreboard']['context']=='No further play.'
  for width in [320,390,600,768,1024,1440]:
   resize(width);assert loc.evaluate('e=>e.scrollWidth<=e.clientWidth+1&&e.getBoundingClientRect().right<=innerWidth+1');assert p.locator('[data-v9-match-stage]').evaluate('e=>e.scrollWidth<=e.clientWidth+1');p.evaluate('window.scrollTo(0,0)');
   if width in [390,1440] and r['kind'] in ['delay','reduce','stop']:p.screenshot(path=str(a.evidence/f"rain-{r['kind']}-{r['index']}-{width}.png"),animations='disabled',full_page=True)
 # Check before the reduction, on the exact frame, and on actual subsequent balls.
 reduction=data['indexes'][1]['index'];stop=data['indexes'][-1]['index']
 checks=0
 for index in [reduction-1,reduction,reduction+1,reduction+3,stop]:
  props=p.evaluate("""index=>{const X=GCC8;X.ui.match.count=index+1;const props=X.ballReveal();GCCV9.renderStage(document.querySelector('#g8stage'),'matchReveal',props);return props;}""",index)
  rail=p.locator('[data-v9-reduced-score]')
  if index<reduction:
   assert rail.count()==0 and 'reduced' not in props['scoreboard']
  else:
   assert rail.is_visible() and props['scoreboard']['reduced']=={'allocation':12,'target':data['target'],'revised':True}
   assert rail.locator('dd').all_inner_texts()==['12',str(data['target'])]
   assert rail.get_by_text('Revised target',exact=True).is_visible()
  for width in (320,390,600,768,1024,1440):
   resize(width)
   if index>=reduction:
    assert rail.evaluate('e=>e.scrollWidth<=e.clientWidth+1&&e.getBoundingClientRect().right<=innerWidth+1')
   assert p.locator('[data-v9-scoreboard]').evaluate('e=>e.scrollWidth<=e.clientWidth+1')
   checks+=1
   if index in [reduction-1,reduction+1] and width in [390,1440]:
    p.evaluate('window.scrollTo(0,0)');p.screenshot(path=str(a.evidence/f'continuity-{index}-{width}.png'),animations='disabled',full_page=True)
 for r in data['indexes']:
  delays=p.evaluate("""index=>{const X=GCC8;return [0,1,2,3].map(speedIndex=>X.matchDelay({...X.ui.match,count:index,speedIndex,presentationVersion:3},X.ui.result))}""",r['index'])
  expectedWeight=4 if r['kind']=='reduce' else 3.4
  assert delays==[int(n*expectedWeight+0.5) for n in [700,350,175,88]],(r,delays)
 print('PASS',checks,'persistent scoreboard checks; six notice timing checks at four speeds',flush=True)
 print('PASS',len(data['indexes'])*6,'rain frame viewport checks',flush=True);assert not errors,errors
 (a.evidence/'weather-visuals.json').write_text(json.dumps(dict(icons=icons,previewWidths=6,rainFrames=data,geometryChecks=len(data['indexes'])*6,errors=errors),indent=2));b.close()

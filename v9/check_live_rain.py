import argparse,hashlib,json
from pathlib import Path
from playwright.sync_api import sync_playwright
p=argparse.ArgumentParser();p.add_argument('playable',type=Path);p.add_argument('--sha256',required=True);p.add_argument('--browser',default='chromium',choices=['chromium','firefox','webkit']);p.add_argument('--executable');p.add_argument('--evidence',type=Path,required=True);a=p.parse_args();assert hashlib.sha256(a.playable.read_bytes()).hexdigest()==a.sha256;a.evidence.mkdir(exist_ok=True,parents=True)
with sync_playwright() as w:
 b=getattr(w,a.browser).launch(executable_path=a.executable)
 def run(dry):
  page=b.new_page(viewport={'width':1440,'height':900},reduced_motion='reduce');page.set_default_timeout(12000);errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
  page.evaluate('()=>{let seed=101;Math.random=()=>((seed=(1664525*seed+1013904223)>>>0)/4294967296)}');page.set_content(a.playable.read_text(),wait_until='domcontentloaded');page.wait_for_function('GCC8.read.storageReady()===true');page.evaluate('document.fonts.ready')
  def go(action,*v):assert page.evaluate('([a,args])=>GCC8.dispatch(a,args)',[action,list(v)]),action
  go('play');assert page.evaluate('()=>{const d=Date.now;try{Date.now=()=>101;return GCC8.dispatch("world",[])}finally{Date.now=d}}');go('revealAll');go('clubs');page.locator('#g8stage [data-action=club]').first.click();go('confirmClub');go('signingSkip');go('draftDraw');go('revealAll');go('beginDraft')
  for i in range(15):
   go('skipPick');available=page.locator('#g8stage [data-action=draftPlayer]:enabled');idx=available.evaluate_all('bs=>bs.findIndex(b=>GCC8.R.isKeeper(GCC8.G.byId(JSON.parse(b.dataset.args)[0])))') if i==0 else 0;go('draftPlayer',json.loads(available.nth(max(0,idx)).get_attribute('data-args'))[0]);
   if page.locator('#g8dialog[open]').count():page.keyboard.press('Escape');page.wait_for_function('!document.querySelector("#g8dialog").open&&!GCC8.ui.modal')
  go('team')
  for i in range(11):
   available=page.locator('#g8stage [data-action=select]:enabled');idx=available.evaluate_all('bs=>bs.findIndex(b=>GCC8.R.isKeeper(GCC8.G.byId(JSON.parse(b.dataset.args)[0])))') if i==0 else 0;go('select',json.loads(available.nth(max(0,idx)).get_attribute('data-args'))[0])
  go('lodge');fixture=page.evaluate('''()=>{const X=GCC8,G=X.G,s=G.state,fx=G.nextUserFixture();for(let seed=1;seed<20000;seed++){s.weatherSeed=seed;const plan=GCC8_LIVE_RAIN.plan(seed,s.year,fx.round,fx.home,fx.away,G.matchWeather(fx.home,fx.round,s.year));if(plan?.innings===1&&plan.event.atBall<=36)return {seed,plan,home:fx.home.abbr,away:fx.away.abbr};}throw Error('No planned rain');}''')
  if dry:page.evaluate('()=>{GCC8_LIVE_RAIN.plan=()=>null}')
  go('prepare');page.get_by_role('button',name='Play match',exact=True).click()
  if page.locator('#g8dialog [data-action=tossBat]:visible').count():go('tossBat')
  data=page.evaluate('''()=>{const X=GCC8,s=X.G.state,r=s.results[0],ids=new Set(s.pool.map(p=>p.id));if(!r)throw Error('Missing result');const copy=structuredClone(r),events=[r.homeInnings,r.awayInnings].flatMap(i=>i.rain?.events||[]);const frames=X.deliveryFrames(r).flatMap((f,index)=>f.rain?[{index,kind:f.rain.kind,total:f.total,wickets:f.wickets}]:[]);const valid=GCC8_DELIVERY.validResult(r,ids),roundTrip=GCC8_DELIVERY.validResult(JSON.parse(JSON.stringify(r)),ids);let bad=[];if(events.length){for(const mutate of [i=>i.rain.events[0].total++,i=>i.rain.events[0].minutes=100,i=>i.rain.events[0].after++,i=>i.rain.events[0].action='stop',i=>delete i.rain]){const x=structuredClone(r);mutate(x.homeInnings.rain?x.homeInnings:x.awayInnings);bad.push(!GCC8_DELIVERY.validResult(x,ids));}}for(const i of [copy.homeInnings,copy.awayInnings]){delete i.rain;i.notices=i.notices.filter(n=>!['rainDelay','rainResume'].includes(n.type));}return {events,frames,valid,roundTrip,bad,comparison:{result:copy,table:s.table,stats:s.playerSeasonStats,seed:s.seed,teamGames:s.teamGames},resultText:X.designResultCardData(r).context};}''')
  assert data['valid'] and data['roundTrip'];assert all(data['bad']),data['bad'];assert (len(data['events'])==0 if dry else len(data['events'])==1),(dry,fixture,data['events'])
  if not dry:
   assert data['events'][0]['atBall']==fixture['plan']['event']['atBall'];assert data['events'][0]['minutes']==fixture['plan']['event']['minutes'];assert [f['kind'] for f in data['frames']]==['delay','resume'];assert 'no overs lost' in data['resultText'];page.get_by_role('button',name='Start match',exact=True).click();page.locator('[data-v9-scoreboard=react]').wait_for()
   for frame in data['frames']:
    props=page.evaluate('''index=>{const X=GCC8;X.ui.match.running=false;X.ui.match.count=index+1;const props=X.ballReveal();GCCV9.renderStage(document.querySelector('#g8stage'),'matchReveal',props);return props;}''',frame['index']);loc=page.locator('[data-v9-rain]');assert loc.get_attribute('data-v9-rain')==frame['kind'];assert f"{frame['total']}/{frame['wickets']}" in [s['score'] for s in props['scoreboard']['sides']]
    for width in (320,390,600,768,1024,1440):
     page.set_viewport_size({'width':width,'height':900});page.wait_for_function('(w)=>innerWidth===w',arg=width);page.evaluate('async()=>{for(let i=0;i<4;i++)await new Promise(requestAnimationFrame)}');assert loc.evaluate('e=>e.scrollWidth<=e.clientWidth+1&&e.getBoundingClientRect().right<=innerWidth+1')
     if width in (390,1440):page.screenshot(path=str(a.evidence/f"live-{frame['kind']}-{width}.png"),animations='disabled')
   page.evaluate('()=>{GCC8.ui.match.running=false}');go('matchSkip');assert page.locator('[data-v9-result-score]').get_by_text('no overs lost',exact=False).is_visible()
  assert not errors,errors;page.close();print('PASS', 'dry control' if dry else 'naturally scheduled rain',fixture,data['events'],flush=True);return fixture,data
 f,wet=run(False);f2,dry=run(True);assert f==f2;assert wet['comparison']==dry['comparison'],'Rain changed cricket outcomes, RNG, table or stats';print('PASS identical result, RNG, points, NRR and player statistics',flush=True);(a.evidence/'report.json').write_text(json.dumps(dict(fixture=f,events=wet['events'],validatorRejections=wet['bad'],viewportChecks=12,cricketOutcomesIdentical=True),indent=2));b.close()

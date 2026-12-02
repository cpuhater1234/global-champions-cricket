import argparse,hashlib,json
from pathlib import Path
from playwright.sync_api import sync_playwright
p=argparse.ArgumentParser();p.add_argument('playable',type=Path);p.add_argument('--sha256',required=True);p.add_argument('--browser',default='chromium',choices=['chromium','firefox','webkit']);p.add_argument('--executable');p.add_argument('--evidence',type=Path,required=True);a=p.parse_args();assert hashlib.sha256(a.playable.read_bytes()).hexdigest()==a.sha256;a.evidence.mkdir(exist_ok=True,parents=True)
with sync_playwright() as w:
 b=getattr(w,a.browser).launch(executable_path=a.executable)
 def run():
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
  go('lodge')
  data=page.evaluate("""()=>{const X=GCC8,s=X.G.state,fx=X.G.nextUserFixture(),api=GCC8_WASHOUT;const before=JSON.stringify({seed:s.seed,stats:s.playerSeasonStats,table:s.table,results:s.results,round:s.round});const r=api.create(fx);const mutations=[x=>x.winner=x.home,x=>x.toss={winner:x.home.abbr,decision:'bat'},x=>x.homeInnings={total:0,wickets:0},x=>x.awayInnings={},x=>x.scorecard={innings:[]},x=>x.battingFirst=x.home,x=>x.round=15,x=>x.home={...x.home,ground:'Docklands Stadium'},x=>x.reason='rainAfterToss',x=>x.away=x.home,x=>delete x.toss,x=>x.ladderAfter=0,x=>x.extra='unexpected'];const invalid=mutations.map(fn=>{const c=structuredClone(r);fn(c);return !api.valid(c,fx)});const fixtureMismatch=!api.valid({...r,round:r.round+1},fx);X.ui.result=r;const props=X.views.result();const stage=document.querySelector('#g8stage');stage.dataset.view='result';GCCV9.renderStage(stage,'result',props);return {valid:api.valid(r,fx),roundtrip:api.valid(JSON.parse(JSON.stringify(r)),fx),invalid,fixtureMismatch,unchanged:before===JSON.stringify({seed:s.seed,stats:s.playerSeasonStats,table:s.table,results:s.results,round:s.round}),props};}""")
  assert data['valid'] and data['roundtrip'] and all(data['invalid']) and data['fixtureMismatch'] and data['unchanged'],data
  assert data['props']['top']['noScorebook'] and not data['props']['body'].get('worm') and not data['props']['body'].get('awards')
  card=page.locator('[data-v9-abandoned=react]');card.wait_for(state='visible')
  assert card.locator('.gccAbandonedPoints strong').all_inner_texts()==['+1','+1']
  assert card.locator('[data-weather-icon=rain]').count()==1
  assert card.evaluate('e=>getComputedStyle(e).borderTopColor')=='rgb(157, 199, 221)'
  assert card.locator('.gccuiScoreContext strong').evaluate('e=>getComputedStyle(e).color')=='rgb(197, 222, 236)'
  assert page.locator('#g8stage [data-action=resultScorecard]').count()==0
  assert card.locator('.gccInningsRead').count()==0
  checks=[]
  for width in (320,390,600,768,1024,1440):
   page.set_viewport_size({'width':width,'height':900});page.wait_for_function('(w)=>innerWidth===w',arg=width);page.evaluate('async()=>{for(let i=0;i<4;i++)await new Promise(requestAnimationFrame)}')
   result=card.evaluate("""e=>({overflow:e.scrollWidth-e.clientWidth,pageOverflow:document.documentElement.scrollWidth-innerWidth,points:[...e.querySelectorAll('.gccAbandonedPoints')].map(x=>x.scrollWidth-x.clientWidth),right:e.getBoundingClientRect().right})""")
   assert result['overflow']<=1 and result['pageOverflow']<=1 and max(result['points'])<=1 and result['right']<=width+1,(width,result)
   checks.append(dict(width=width,**result))
   if width in (390,1440):page.screenshot(path=str(a.evidence/f'washout-{width}.png'),animations='disabled',full_page=True)
  assert not errors,errors;page.close();return dict(record=data,checks=checks,errors=errors)
 result=run();(a.evidence/'report.json').write_text(json.dumps(result,indent=2));b.close();print('PASS',len(result['checks']),'washout layouts;',len(result['record']['invalid'])+1,'malformed or mismatched records rejected; career state unchanged',flush=True)

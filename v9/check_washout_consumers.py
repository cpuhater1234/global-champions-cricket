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
  # Play a real regulation match first; insert a controlled NR at round two.
  page.evaluate("()=>{GCC8_LIVE_RAIN.plan=()=>null;GCC8_LIVE_RAIN.equalAllocation=()=>20}")
  go('prepare');page.get_by_role('button',name='Play match',exact=True).click()
  if page.locator('#g8dialog [data-action=tossBat]:visible').count():go('tossBat')
  go('matchSkip');go('matchday')
  data=page.evaluate("""()=>{const X=GCC8,G=X.G,s=G.state,fx=G.nextUserFixture(),r=GCC8_WASHOUT.create(fx),before=X.seasonAnalysisData(),stats=JSON.stringify(s.playerSeasonStats);if(!GCC8_WASHOUT.valid(r,fx))throw Error('Invalid fixture');GCC8_MATCH_OUTCOME.update(s.table,s.teamGames,r.home.abbr,r.away.abbr,{status:'noResult',winner:null,nrr:null});s.results.push(r);s.round=r.round;const after=X.seasonAnalysisData();return {round:r.round,statsUnchanged:stats===JSON.stringify(s.playerSeasonStats),before,after,overview:X.campaignOverview(),fixture:fx.home.name+' v '+fx.away.name};}""")
  assert data['statsUnchanged'] and data['before']['matches']==data['after']['matches']==1,data
  assert data['before']['rows'][:2]==data['after']['rows'][:2],data
  assert data['overview']['noResults']==1 and data['overview']['played']==2 and data['overview']['recent'][-1]['noResult'],data
  checks=[]
  for tab in ['fixtures','matchday']:
   go('seasonTab',tab)
   if tab=='fixtures':
    target=page.locator('.gccuiScheduleCard').nth(data['round']-1);target.wait_for();assert target.locator('.is-no-result').inner_text()=='No result · Rain';assert target.locator('.gccFixtureScore').count()==0;assert target.locator('[data-action=result]').inner_text()=='View result';assert target.locator('[data-action=scorecard]').count()==0;assert page.locator('.gccuiScheduleCard').first.locator('[data-action=scorecard]').count()==1
   else:
    target=page.locator('[data-v9-matchday]');target.wait_for();assert target.locator('.gccuiCampaignForm .is-no-result').inner_text()=='NR';assert target.locator('.gccuiCampaignForm .is-no-result').get_attribute('aria-label')=='Round 2: no result';assert '1 NR' in target.locator('.gccuiCampaignRibbon').inner_text();assert target.locator('.gccuiLatestMatch .is-no-result').inner_text()=='No result · Rain';assert target.locator('.gccuiLatestMatch .gccuiLatestScores').count()==0
   for width in (320,390,600,768,1024,1440):
    page.set_viewport_size({'width':width,'height':900});page.wait_for_function('(w)=>innerWidth===w',arg=width);page.evaluate('async()=>{for(let i=0;i<4;i++)await new Promise(requestAnimationFrame)}')
    result=target.evaluate('e=>({overflow:e.scrollWidth-e.clientWidth,pageOverflow:document.documentElement.scrollWidth-innerWidth,right:e.getBoundingClientRect().right})');assert result['overflow']<=1 and result['pageOverflow']<=1 and result['right']<=width+1,(tab,width,result);checks.append(dict(tab=tab,width=width,**result))
    if width in (390,1440):page.evaluate('window.scrollTo(0,0)');page.screenshot(path=str(a.evidence/f'{tab}-{width}.png'),animations='disabled',full_page=True)
  page.locator('.gccuiLatestMatch [data-action=result]').click();assert page.locator('[data-v9-abandoned]').is_visible();assert page.locator('[data-action=resultScorecard]').count()==0
  assert not errors,errors;page.close();return dict(data=data,checks=checks,errors=errors)
 result=run();(a.evidence/'report.json').write_text(json.dumps(result,indent=2));b.close();print('PASS',len(result['checks']),'layouts, actual result navigation, unchanged batting and bowling averages',flush=True)

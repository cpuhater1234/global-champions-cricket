"""Verify a stored pre-Super Over tie through native career views and storage."""
import argparse,hashlib,json
from pathlib import Path
from playwright.sync_api import sync_playwright
p=argparse.ArgumentParser();p.add_argument('playable',type=Path);p.add_argument('--sha256',required=True);p.add_argument('--browser',default='chromium',choices=['chromium','firefox','webkit']);p.add_argument('--executable');p.add_argument('--evidence',type=Path,required=True);a=p.parse_args();assert hashlib.sha256(a.playable.read_bytes()).hexdigest()==a.sha256;a.evidence.mkdir(exist_ok=True,parents=True)
with sync_playwright() as w:
 b=getattr(w,a.browser).launch(executable_path=a.executable)
 def run():
  page=b.new_page(viewport={'width':1440,'height':900},reduced_motion='reduce');page.set_default_timeout(12000);errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
  page.add_init_script('()=>{let seed=101;Math.random=()=>((seed=(1664525*seed+1013904223)>>>0)/4294967296)}');page.goto(a.playable.resolve().as_uri(),wait_until='domcontentloaded');page.wait_for_function('GCC8.read.storageReady()===true');page.evaluate('document.fonts.ready')
  def go(action,*v):assert page.evaluate('([a,args])=>GCC8.dispatch(a,args)',[action,list(v)]),(action,page.locator('#g8feedback').text_content(),page.locator('#g8stage').get_attribute('data-view'))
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
  if page.evaluate('GCC8.G.state.pendingToss?.winner===GCC8.G.state.userClub.abbr'):go('tossBat')
  go('matchSkip');go('matchday')
  stage=page.locator('#g8stage')
  # Use old innings records without the delivery schema or a Super Over winner.
  fixture=page.evaluate("""()=>{
   const {G}=GCC8,s=G.state,r=s.results[0],clubs=[r.home.abbr,r.away.abbr],total=r.homeInnings.total;
   for(const innings of [r.homeInnings,r.awayInnings]){
    delete innings.deliveryVersion;
    delete innings.deliveries;
    innings.total=total;
   }
   r.scorecard.innings.forEach(i=>{i.total=total;});
   for(const key of ['superOver','tieBreak','status','margin','marginText'])delete r[key];
   r.winner=null;
   const nrr=Object.fromEntries(clubs.map(c=>[c,{runs:total,balls:120}]));
   for(const club of clubs){
    Object.assign(s.table[club],{p:0,w:0,l:0,t:0,nr:0,pts:0,runsFor:0,runsAgainst:0,ballsFor:0,ballsAgainst:0,nrr:0});
    s.teamGames[club]=0;
   }
   GCC8_MATCH_OUTCOME.update(s.table,s.teamGames,...clubs,{status:'tie',winner:null,nrr});
   // Older tables can carry the shared point without a dedicated tie column.
   for(const club of clubs)delete s.table[club].t;
   return clubs;
  }""")
  def check_views():
   go('seasonTab','matchday')
   assert stage.locator('.gccuiLatestMatch strong').inner_text()=='Tied'
   assert stage.locator('.gccuiCampaignForm [aria-label="Round 1: Tied"]').count()==1
   stage.get_by_role('button',name='View result',exact=True).click()
   assert stage.locator('.gccuiResultHeadline').text_content()=='Match tied'
   go('matchday')
   go('seasonTab','fixtures')
   first=stage.locator('.gccuiScheduleCard').first
   assert first.locator('footer > span').inner_text()=='Tied'
   first.get_by_role('button',name='Scorebook').click()
   assert page.locator('[data-v9-scorebook=react]').is_visible()
   page.keyboard.press('Escape')
   go('seasonTab','ladder')
   assert page.evaluate("""clubs=>clubs.every(c=>{
    const r=GCC8.G.state.table[c];return r.pts===1&&r.nrr===0&&GCC8_MATCH_OUTCOME.numTies(r)===1;
   })""",fixture)
   assert stage.locator('th').get_by_text('T',exact=True).count()>=1
  check_views()
  page.wait_for_function('!GCC8.read.savePending() && GCC8.read.saveSucceeded()')
  page.reload(wait_until='domcontentloaded')
  page.wait_for_function('GCC8.read.storageReady()===true')
  go('continue')
  assert page.evaluate('GCC8.G.state.results[0].winner===null')
  check_views()
  go('seasonTab','matchday')
  page.evaluate("()=>{GCC8_WASHOUT={...GCC8_WASHOUT,scheduled:()=>false};GCC8_LIVE_RAIN.plan=()=>null;GCC8_LIVE_RAIN.equalAllocation=()=>20}")
  for _ in range(13):
   go('watchNext')
   if page.locator('#g8dialog [data-action=tossBat]:visible').count():go('tossBat')
   if stage.locator('[data-action=matchSkip]:visible').count():go('matchSkip')
   go('matchday')
   if stage.get_attribute('data-view')=='team':go('lodge')
  go('postSeason')
  if stage.get_attribute('data-view')=='team':go('lodge');go('postSeason')
  if stage.get_attribute('data-view')=='finals':
   for i in range(2):
    go('simulateFinals')
    if page.locator('#g8dialog [data-action=tossBat]:visible').count():go('tossBat')
    if stage.locator('[data-action=matchSkip]:visible').count():go('matchSkip')
    if stage.get_attribute('data-view')=='result':go('finalsReturn')
    go('advanceFinals' if i==0 else 'review')
  assert page.evaluate('GCC8.G.state.dynasty.history[0].ties')==1
  go('archive')
  card=stage.locator('.gccHistorySeason').first
  assert '1 T' in card.inner_text()
  card.get_by_role('button',name='Open 2008 season').click()
  assert '1 T' in page.locator('[data-v9-archive-season=react]').inner_text()
  assert not errors,errors
  print('PASS legacy tie across Matchday, Fixtures, Scorebook, Ladder, native reload and Club History',flush=True)
  page.close()
 run();b.close()

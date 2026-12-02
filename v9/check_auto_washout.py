"""Exercise deterministic pre-toss washouts and native career resume."""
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
  candidate=page.evaluate("""()=>{const X=GCC8,G=X.G,s=G.state, own=s.userClub.abbr, policy=GCC8_WASHOUT;
    const fixtures=s.fullSchedule.map(fs=>fs.find(f=>[f.home.abbr,f.away.abbr].includes(own)));
    const eligible=f=>policy.scheduled(s.weatherSeed,s.year,f,G.matchWeather(f.home,f.round,s.year));
    for(let seed=1;seed<=100000;seed++){
      s.weatherSeed=seed;
      if(!eligible(fixtures[1])||!eligible(fixtures[13])||fixtures.slice(2,13).some(eligible))continue;
      const protectedFixture={...fixtures[1],home:{...fixtures[1].home,ground:'Docklands Stadium'}};
      if(policy.scheduled(seed,s.year,protectedFixture,{code:'COOL_DAMP'})||policy.scheduled(seed,s.year,{...fixtures[1],round:15},{code:'COOL_DAMP'}))throw Error('Ineligible fixture');
      return seed;
    }
    throw Error('No qualifying seed');
  }""")
  def washout(action,round_number):
   before=page.evaluate("""()=>{const G=GCC8.G,s=G.state,f=G.nextUserFixture();return {
     toss:s.pendingToss, games:{...s.teamGames},
     rows:[f.home,f.away].map(c=>{const r=s.table[c.abbr];return [r.pts,r.nrr,r.runsFor,r.runsAgainst,r.ballsFor,r.ballsAgainst,r.nr||0];}),
     stats:JSON.stringify([f.home,f.away].flatMap(c=>s.teams[c.abbr]).map(id=>s.playerSeasonStats[id])),
   };}""")
   assert not before['toss']
   go(action)
   assert stage.locator('[data-v9-abandoned]').is_visible()
   assert stage.locator('[data-action=resultScorecard]').count()==0
   after=page.evaluate("""()=>{const s=GCC8.G.state,r=s.results.at(-1);return {
     valid:GCC8_WASHOUT.valid(r,s.fullSchedule[r.round-1].find(f=>f.home.abbr===r.home.abbr)),
     round:s.round, toss:s.pendingToss, games:{...s.teamGames},
     rows:[r.home,r.away].map(c=>{const t=s.table[c.abbr];return [t.pts,t.nrr,t.runsFor,t.runsAgainst,t.ballsFor,t.ballsAgainst,t.nr||0];}),
     stats:JSON.stringify([r.home,r.away].flatMap(c=>s.teams[c.abbr]).map(id=>s.playerSeasonStats[id])),
   };}""")
   assert after['round']==round_number and after['valid'] and not after['toss'],after
   assert after['games']=={club:games+1 for club,games in before['games'].items()}
   for old,new in zip(before['rows'],after['rows']):
    assert new[0]==old[0]+1 and new[1:-1]==old[1:-1] and new[-1]==old[-1]+1,(old,new)
   assert before['stats']==after['stats']
  washout('prepare',2)
  page.wait_for_function('!GCC8.read.savePending() && GCC8.read.saveSucceeded()')
  page.reload(wait_until='domcontentloaded');page.wait_for_function('GCC8.read.storageReady()===true')
  go('continue')
  assert page.evaluate("GCC8.G.state.results.at(-1).status")=='noResult'
  assert stage.locator('[data-v9-abandoned]').is_visible()
  go('matchday')
  page.evaluate("()=>{GCC8_LIVE_RAIN.plan=()=>null;GCC8_LIVE_RAIN.equalAllocation=()=>20}")
  for _ in range(11):
   go('watchNext')
   if page.evaluate('GCC8.G.state.pendingToss?.winner===GCC8.G.state.userClub.abbr'):go('tossBat')
   go('matchSkip');go('matchday')
   if stage.get_attribute('data-view')=='team':go('lodge')
  washout('watchNext',14)
  go('matchday')
  go('postSeason')
  if stage.get_attribute('data-view')=='team':go('lodge');go('postSeason')
  if stage.get_attribute('data-view')=='finals':
   for i in range(2):
    go('simulateFinals')
    if page.evaluate('GCC8.G.state.pendingToss?.winner===GCC8.G.state.userClub.abbr'):go('tossBat')
    go('matchSkip')
    if stage.get_attribute('data-view')=='result':go('finalsReturn')
    go('advanceFinals' if i==0 else 'review')
  assert stage.get_attribute('data-view')=='review'
  expected=page.evaluate("""()=>{const h=GCC8.G.state.dynasty.history[0];if(h.noResults!==2||h.played!==14)throw Error(JSON.stringify(h));return GCC8.leagueRecord(h.wins,h.losses,h.ties,h.noResults)}""")
  assert expected in stage.locator('.g8reviewsummary').inner_text()
  def archive():
   go('archive')
   card=stage.locator('.gccHistorySeason')
   assert expected in card.inner_text()
   card.get_by_role('button',name='Open 2008 season').click()
   assert expected in page.locator('#g8dialog [data-v9-archive-season=react]').inner_text()
  archive()
  page.wait_for_function('!GCC8.read.savePending() && GCC8.read.saveSucceeded()')
  page.reload(wait_until='domcontentloaded');page.wait_for_function('GCC8.read.storageReady()===true')
  go('continue')
  assert page.evaluate('GCC8.G.state.dynasty.history[0].noResults')==2
  archive()
  assert not errors,errors
  (a.evidence/'report.json').write_text(json.dumps({'weatherSeed':candidate,'washoutRounds':[2,14],'seasonRecord':expected,'pageErrors':errors},indent=2)+'\n')
  page.close();print('PASS automatic washouts, season review, archive and scorebook after native resume',candidate,expected,flush=True)
 run();b.close()

"""Exercise player management on a live career and explicit development/consequence fixtures."""
import hashlib, os, sys
from pathlib import Path
from playwright.sync_api import sync_playwright
path=Path(sys.argv[1]); assert hashlib.sha256(path.read_bytes()).hexdigest()==sys.argv[2]
with sync_playwright() as w:
    b=w.chromium.launch(executable_path=os.environ.get('GCC_CHROMIUM','/usr/bin/chromium'),args=['--no-sandbox'])
    p=b.new_page(viewport={'width':1280,'height':850},reduced_motion='reduce')
    p.set_default_timeout(5000)
    errors=[];p.on('pageerror',lambda e:errors.append(str(e)))
    p.set_content(path.read_text(),wait_until='domcontentloaded')
    p.wait_for_function('GCC8.read.storageReady()===true')
    def go(action,*args):
        assert p.evaluate('([a,args])=>GCC8.dispatch(a,args)',[action,list(args)]),(action,p.locator('#g8feedback').text_content())
    go('play');p.get_by_role('button',name='Reveal the eight clubs').click();go('revealAll');go('clubs')
    p.locator('#g8stage [data-action=club]').first.click();go('confirmClub');go('signingSkip');go('draftDraw');go('revealAll');go('beginDraft')
    for _ in range(15):
        go('skipPick');p.locator('#g8stage [data-action=draftPlayer]:enabled').first.click()
    go('team')
    pid=p.evaluate('GCC8.roster().find(p=>GCC8.managementPlayerData(p)?.choices)?.id');assert pid
    go('manageInspect',pid)
    m=p.locator('#g8dialog [data-v9-player-management]')
    assert m.evaluate("e=>Object.keys(e).some(k=>k.startsWith('__reactFiber$'))")
    m.locator('.gccuiManagementContext summary').click()
    assert m.locator('.g8playercontext dd').count()==3
    m.locator('.g8commitmentoptions summary').click()
    btn=m.get_by_role('button',name='Commit to a three-match run')
    assert btn.is_enabled() and m.locator('#'+btn.get_attribute('aria-describedby')).is_visible()
    btn.click()
    assert p.evaluate('(id)=>GCC8.managementState().players[id].promise?.status',pid)=='active'
    assert m.locator('.g8commitment.active').is_visible()
    assert m.locator('.g8commitmentoptions').count()==0
    p.keyboard.press('Escape')
    brief=p.locator('#g8stage [data-v9-management]')
    assert brief.evaluate("e=>Object.keys(e).some(k=>k.startsWith('__reactFiber$'))")
    assert brief.get_by_role('button',name='Review '+p.evaluate('(id)=>GCC8.G.byId(id).name',pid)+' management').is_visible()
    print('PASS live management action, commitment state, context and XI decision ownership',flush=True)
    # Build development rows with the actual engine helper. Restore the fixture immediately.
    p.evaluate('''()=>{const x=GCC8,s=x.G.state,D=GCC8_DEVELOPMENT,players=x.roster(),before=D.captureBefore(players,s.year-1,s.teams),old=s.dynasty.developmentByYear;
      const player=players[0],prior=before[player.id];prior.overall=player.overall-2;
      for(const k of Object.keys(prior.skills))prior.skills[k]=Math.max(0,prior.skills[k]-3);
      s.dynasty.developmentByYear={...old,[s.year]:D.rows(before,players,s.year)};
      const data=x.developmentData();s.dynasty.developmentByYear=old;
      const host=document.createElement('div');host.id='development-fixture';document.body.append(host);
      GCCV9.renderDialog(host,{title:'Development fixture',body:{kind:'teamAnalysis',analysis:x.teamAnalysisData(),development:data}});
      window.developmentExpected=data;
    }''')
    d=p.locator('#development-fixture [data-v9-development]')
    assert d.evaluate("e=>Object.keys(e).some(k=>k.startsWith('__reactFiber$'))")
    if d.locator('.gccDevAll > summary').count(): d.locator('.gccDevAll > summary').click()
    assert d.locator('[data-v9-development-row]').count()==p.evaluate('developmentExpected.rows.length')
    assert d.locator('[data-v9-development-row=improved]').count()>=1
    more=d.locator('.gccDevDetail summary').first
    more.click();assert d.locator('.gccDevDetail[open] li').count()>0
    print('PASS engine-produced development fixture, all returning players and skill disclosures',flush=True)
    p.evaluate('''()=>{const host=document.createElement('div');host.id='consequence-fixture';document.body.append(host);
      GCCV9.renderStage(host,'finals',{outcome:'',header:{year:2009,name:'Finalists decided',actions:[],consequences:{urgent:1,concerns:1,positive:1,events:[{label:'Commitment not met',text:'A commitment was not met.',player:{id:12,name:'Player 12'}},{label:'Selection concern',text:'A player wants a chance.',player:null},{label:'Commitment kept',text:'A commitment was kept.',player:null}]}},bracket:{stage:'semis',fixtures:[],scores:[]},footer:{played:2,note:'Fixture'}});
    }''')
    c=p.locator('#consequence-fixture [data-v9-consequences]')
    assert c.evaluate("e=>Object.keys(e).some(k=>k.startsWith('__reactFiber$'))")
    assert '3 management consequences · 1 urgent · 1 role or selection concern · 1 positive' in c.inner_text()
    c.locator('summary').click();assert c.locator('li:visible').count()==3
    assert c.get_by_role('button',name='Review Player 12').get_attribute('data-args')=='[12]'
    print('PASS native consequence summary, urgency, disclosure and player action fixture',flush=True)
    assert not errors,errors
    b.close()

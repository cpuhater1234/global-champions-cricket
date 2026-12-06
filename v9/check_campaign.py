"""Check native campaign UI on a live career, planning and trade via explicit fixtures."""
import hashlib,os,sys
from pathlib import Path
from playwright.sync_api import sync_playwright
path=Path(sys.argv[1]); assert hashlib.sha256(path.read_bytes()).hexdigest()==sys.argv[2]
with sync_playwright() as w:
    b=w.chromium.launch(executable_path=os.environ.get('GCC_CHROMIUM','/usr/bin/chromium'),args=['--no-sandbox'])
    p=b.new_page(viewport={'width':1280,'height':850},reduced_motion='reduce');p.set_default_timeout(5000)
    errors=[];p.on('pageerror',lambda e:errors.append(str(e)))
    p.set_content(path.read_text(),wait_until='domcontentloaded');p.wait_for_function('GCC8.read.storageReady()===true')
    def go(action,*args):
        assert p.evaluate('([a,args])=>GCC8.dispatch(a,args)',[action,list(args)]),(action,p.locator('#g8feedback').text_content())
    def native(loc):
        assert loc.count()==1 and loc.evaluate("e=>Object.keys(e).some(k=>k.startsWith('__reactFiber$'))"),loc
    go('play');p.get_by_role('button',name='Reveal the eight clubs').click();go('revealAll');go('clubs');p.locator('#g8stage [data-action=club]').first.click();go('confirmClub');go('signingSkip');go('draftDraw');go('revealAll');go('beginDraft')
    for _ in range(15):
        go('skipPick');p.locator('#g8stage [data-action=draftPlayer]:enabled').first.click()
    go('team');available=p.locator('#g8stage [data-action=select]:enabled');idx=available.evaluate_all('bs=>bs.findIndex(b=>GCC8.R.isKeeper(GCC8.G.byId(JSON.parse(b.dataset.args)[0])))');available.nth(max(0,idx)).click()
    for _ in range(10):available.first.click()
    go('lodge');ribbon=p.locator('#g8stage [data-v9-campaign]');fixture=p.locator('#g8stage [data-v9-next-fixture]');native(ribbon);native(fixture)
    assert ribbon.locator('strong').all_text_contents()==['–','0-0','–'];assert fixture.locator('.gccuiFixtureClub b').all_text_contents()==p.evaluate('()=>{const f=GCC8.G.nextUserFixture();return [f.home.name,f.away.name]}')
    for width in (320,768,1440):
        p.set_viewport_size({'width':width,'height':850});assert p.evaluate('document.documentElement.scrollWidth<=innerWidth')
    ground=p.locator('.gccuiMatchdayInfo summary').filter(has_text='Ground & conditions');ground.click();native(p.locator('.gccuiMatchdayInfo [data-v9-pitch]'));ground.click();p.locator('.gccuiMatchdayInfo summary').filter(has_text='Season format').click();native(p.locator('.gccuiMatchdayInfo [data-v9-season-format]'))
    print('PASS live campaign, match fixture, ground and format native ownership, engine data, 320/768/1440px layout',flush=True)
    go('prepare');assert p.locator('#g8dialog [data-v9-match-preview], #g8dialog .gccuiPreview').count() or p.locator('#g8dialog [data-action=watchNext]').count() or p.get_by_role('button',name='Play match').count();p.keyboard.press('Escape')
    print('PASS live match-preview action from native fixture',flush=True)
    # Render both active planning and complete campaign on separate React roots.
    p.evaluate('''()=>{const h=document.createElement('div');h.id='campaign-fixture';document.body.append(h);GCCV9.renderStage(h,'season',{tab:'complete',year:2008,club:'Club',qualified:true,overview:{played:14,position:'1st',race:'Finals clinched',wins:10,losses:4,nrr:'1.25',recent:[{round:14,won:true,margin:'5 wickets'}]},latest:{round:14,result:'Won 5 wickets'},format:true,icon:''});}''')
    c=p.locator('#campaign-fixture');native(c.locator('[data-v9-campaign]'));native(c.locator('[data-v9-season-format]'));assert c.locator('.gccuiCampaignForm span').inner_text()=='W';assert c.get_by_role('button',name='Enter finals').count()
    print('PASS completed campaign fixture and finals continuation',flush=True)
    p.evaluate('''()=>{const h=document.createElement('div');h.id='plan-fixture';document.body.append(h);GCCV9.renderStage(h,'review',{year:2026,title:'Review',club:{name:'Club',badge:''},champion:'Club',won:true,finish:'1st',record:'10-4',contributors:'',analysis:{matches:0,rows:[]},planning:{final:true,note:'Final season note',rows:[{label:'death overs',scored:'8.10',conceded:'7.90'}]}})}''')
    plan=p.locator('#plan-fixture [data-v9-season-plan]');native(plan);assert plan.locator('.g8compare b').all_text_contents()==['8.10','7.90'];assert 'no further season' in plan.text_content()
    print('PASS season phase planning fixture including terminal-year copy and numeric rates',flush=True)
    p.evaluate('''()=>{const h=document.createElement('div');h.id='trade-fixture';document.body.append(h);const card={id:123,name:'Player',overall:80,role:'Batter',bat:{label:'Batting',value:82,tone:'#fff'},bowl:{label:'Bowling',value:14,tone:'#fff'},age:28,form:'Good',fitness:'Available'};const impact={status:'Both clubs can consider this package',keeper:true,picks:['round 1'],before:15,after:15,departures:1,rows:[{label:'Batting',a:75,b:78,delta:3},{label:'Bowling',a:76,b:73,delta:-3},{label:'Keeping',a:70,b:70,delta:0}]};const field={input:'tradeOffer',label:'Your player',selected:123,options:[{value:123,text:'Player'}],card};GCCV9.renderDialog(h,{title:'Trade',body:{kind:'tradeBuilder',context:'Context',rules:'Rules',partner:{input:'tradeClub',label:'Other club',options:[]},status:'Ready',sides:[{kind:'give',label:'You give',fields:[field],icon:''}],impact,blocked:false}});}''')
    t=p.locator('#trade-fixture');native(t.locator('[data-v9-trade-card]'));assert t.locator('.gccTradeRestrictions').count()==1;assert t.locator('.gccTradeEffects,.g8tradeeffects,.gccTradeBudget').count()==0;assert t.locator('.gccTradeRestrictions strong').all_text_contents()==['15 players','1 trade','1 voluntary departure'];assert t.locator('[data-trade-scout]').get_attribute('data-args')=='[123]';assert t.locator('.g8decisionwarning').count()==1
    print('PASS trade card and restrictions fixture, warning, no projected ratings and scouting action',flush=True)
    assert not errors,errors;b.close()

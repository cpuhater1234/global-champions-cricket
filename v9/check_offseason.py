"""Test native offseason guidance and preserved action descriptors using controlled state fixtures."""
import hashlib,os,sys
from pathlib import Path
from playwright.sync_api import sync_playwright
path=Path(sys.argv[1]); assert hashlib.sha256(path.read_bytes()).hexdigest()==sys.argv[2]
with sync_playwright() as w:
    b=w.chromium.launch(executable_path=os.environ.get('GCC_CHROMIUM','/usr/bin/chromium'),args=['--no-sandbox'])
    p=b.new_page(viewport={'width':1280,'height':850},reduced_motion='reduce');p.set_default_timeout(5000)
    errors=[];p.on('pageerror',lambda e:errors.append(str(e)))
    p.set_content(path.read_text(),wait_until='domcontentloaded');p.wait_for_function('GCC8.read.storageReady()===true')
    def native(loc):
        assert loc.count()==1 and loc.evaluate("e=>Object.keys(e).some(k=>k.startsWith('__reactFiber$'))"),loc
    p.evaluate('''()=>{const h=document.createElement('div');h.id='market-fixture';document.body.append(h);const allowance={retired:4,remaining:0,releases:0,trades:2,vacancies:4};const brief={year:2008,market:true,phases:[{key:'pp',label:'Field-restriction overs',scored:6.5,conceded:8.25,batBalls:48,bowlBalls:48}]};const player={id:9,name:'Player & Co',age:22,role:'BAT',roleLabel:'Opener',roleIcon:'',searchIcon:'',country:'Australia',code:'AUS',monogram:'PC',rating:{value:80,band:'elite',tone:'#aaffbb'},skills:[{label:'Batting',rating:{value:82,band:'elite',tone:'#aaffbb'}}]};window.marketFixture={heading:{title:'Prepare your squad'},managing:false,steps:{active:0,steps:[['Squad update','Review your players'],['Draft room','Fill vacant places'],['Opening XI','Name your side']]},overview:{club:'Club',year:2009,vacancies:4,staying:11,retired:['Retired Player'],need:'Fill vacancies'},scouting:brief,rules:allowance,movements:[{title:'Retired',empty:'',players:[{id:7,name:'Retired Player',role:'Batter'}]}],analysis:{heading:'11 of 15 selected',detail:'Review your squad'},arrivals:{count:13,players:Array.from({length:13},(_,i)=>({...player,id:i+9,name:i===0?'Player & Co':'Player '+i}))}};GCCV9.renderStage(h,'dynasty',{phase:'market',market:marketFixture})}''')
    a=p.locator('#market-fixture');native(a.locator('[data-v9-offseason-steps]'));assert a.locator('[aria-current=step]').inner_text().find('Squad update')>=0
    a.get_by_text('2008 scouting brief',exact=True).click();native(a.locator('[data-v9-scouting-brief]'));assert '6.50 scored and 8.25 conceded' in a.inner_text();a.get_by_text('Review 2008 phase evidence',exact=True).click();assert '48 batting / 48 bowling balls' in a.inner_text();assert a.get_by_role('button',name='Review squad').get_attribute('data-args')=='["players"]'
    print('PASS native offseason steps, sampled scouting evidence, disclosure and action',flush=True)
    a.get_by_text('Squad rules & departure allowance',exact=True).click();native(a.locator('[data-v9-departure-guide]'));assert 'No further voluntary departures are available' in a.inner_text()
    a.get_by_text('Squad changes',exact=True).click();native(a.locator('[data-v9-movement]'));assert 'Retired Player' in a.inner_text();a.get_by_text('Squad analysis',exact=True).click();native(a.locator('[data-v9-analysis]'))
    a.get_by_text('New arrivals · 13',exact=True).click();native(a.locator('[data-v9-arrival]').first);assert a.locator('[data-v9-arrival]:visible').count()==12;assert a.get_by_role('button',name='Scout Player & Co').get_attribute('data-args')=='[9]';a.get_by_text('View remaining arrivals',exact=True).click();assert a.locator('[data-v9-arrival]:visible').count()==13
    print('PASS native departure rules, movements, squad analysis and expanded arrival cards',flush=True)
    p.evaluate('''()=>GCCV9.renderStage(document.querySelector('#market-fixture'),'dynasty',{phase:'market',market:{...marketFixture,managing:true,players:11,remaining:0,allowance:marketFixture.rules,filters:'BOWL',managed:[],continueAction:'reviewList',continueLabel:'Continue to draft draw'}})''')
    native(a.locator('[data-v9-allowance]'));native(a.locator('[data-v9-squad-filter]'));assert a.locator('[data-action=squadFilter][aria-pressed=true]').get_attribute('data-args')=='["BOWL"]';assert 'No players in this role.' in a.inner_text();a.get_by_text('Releases, trades & replacement picks',exact=True).click();assert 'Replacement selections' in a.inner_text();assert a.get_by_role('button',name='Continue to draft draw').get_attribute('data-action')=='reviewList'
    print('PASS native management allowance, selected role and release rules',flush=True)
    assert not errors,errors;b.close()

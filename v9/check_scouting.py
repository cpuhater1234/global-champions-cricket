"""Exercise native scouting component data and record rendering on the exact playable."""
import hashlib, os, sys
from pathlib import Path
from playwright.sync_api import sync_playwright
path=Path(sys.argv[1]); expected=sys.argv[2]
assert hashlib.sha256(path.read_bytes()).hexdigest()==expected
with sync_playwright() as w:
    browser=w.chromium.launch(executable_path=os.environ.get('GCC_CHROMIUM','/usr/bin/chromium'))
    p=browser.new_page(viewport={'width':390,'height':850})
    errors=[]
    p.on('pageerror',lambda e:errors.append(str(e)))
    p.set_content(path.read_text(),wait_until='domcontentloaded')
    p.wait_for_function('!!window.GCC8?.playerRecordData')
    p.evaluate('''()=>{
      const x=GCC8,s=x.G.state,player=x.G.byId(1)||s.players?.[0];
      // Explicit rendering fixture: do not count as a real career save.
      const host=document.createElement('div');host.id='scout-fixture';document.body.append(host);
      window.scoutHost=host;
      window.renderScout=(body)=>GCCV9.renderDialog(host,{title:body.name,body,player:true});
    }''')
    body={'kind':'playerReport','name':'Record fixture','identity':{'role':'WK-BAT','roleLabel':'Keeper, Batter','metadata':['IND','Age 27','Best years','Available'],'rating':{'value':85,'band':'elite','tone':'#ffffff'}},'actions':[],'tab':'overview','views':[['overview','Skills'],['management','Management']], 'order':None,'skills':{'core':[{'label':'Wicketkeeping','value':96,'tone':'#fff'}],'details':[{'label':'Temperament','value':88,'tone':'#fff'}]},'phases':[{'title':'Batting','icon':'','values':[{'label':'Powerplay','value':82,'tone':'#fff'}]}],'record':{'icon':'','latest':2009,'current':2010,'span':'2008–2009','season':[['Matches',14],['Runs',420],['Wickets',0]],'career':[['Matches',28],['Runs',800],['Wickets',0]],'rates':[['Batting average','40.00'],['Strike rate','130.0'],['Economy','–']]},'management':{'id':1,'title':'Settled in the squad','medical':None,'reasons':'Three fit omissions adding selection pressure.','commitment':None,'actions':[],'moveNote':None,'rotation':{'explained':False,'grace':0,'problem':'Rotation already explained'},'blocked':False,'context':{'description':'Competing for opportunities in the squad.','form':'Good','fitness':'Fully available','trust':'Stable','batting':'','bowling':''},'choices':[{'kind':'run','label':'Commit to a three-match run','terms':'Select for the next three fully fit matches.'}]}}
    p.evaluate('body=>renderScout(body)',body)
    for selector in ('[data-v9-player-header]','[data-v9-player-report]','[data-v9-player-skills] .gccAbilityMeter','[data-v9-player-phases]','[data-v9-player-record] .g8recordstats'):
        assert p.locator('#scout-fixture '+selector).first.evaluate("e=>Object.keys(e).some(k=>k.startsWith('__reactFiber$'))"),selector
    assert p.locator('#scout-fixture .gccAbilityMeter').first.inner_text().split()==['Wicketkeeping','96']
    assert '2009 season · most recent' in p.locator('#scout-fixture [data-v9-player-record]').inner_text()
    assert '800' in p.locator('#scout-fixture [data-v9-player-record]').inner_text()
    p.locator('#scout-fixture .gccuiCareerRates summary').click()
    assert p.locator('#scout-fixture .gccuiCareerRates').get_by_text('40.00',exact=True).is_visible()
    print('PASS native scouting identity, keeping rating, phases and career record fixture',flush=True)
    body['tab']='management'
    p.evaluate('body=>renderScout(body)',body)
    assert p.locator('#scout-fixture #gccuiProfileView-management').get_attribute('aria-pressed')=='true'
    m=p.locator('#scout-fixture [data-v9-player-management]')
    assert m.evaluate("e=>Object.keys(e).some(k=>k.startsWith('__reactFiber$'))")
    assert m.get_by_role('heading',name='Settled in the squad').is_visible()
    assert m.get_by_role('button',name='Explain squad rotation').is_disabled()
    m.locator('.g8commitmentoptions summary').click()
    btn=m.get_by_role('button',name='Commit to a three-match run')
    assert btn.is_visible() and btn.get_attribute('data-args')=='[1,"run"]'
    assert m.locator('#'+btn.get_attribute('aria-describedby')).is_visible()
    assert p.locator('#scout-fixture [data-v9-player-skills]').count()==0
    print('PASS native tab selection renders management and accessible commitment controls',flush=True)
    assert not errors,errors
    browser.close()

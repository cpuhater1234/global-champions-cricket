"""Exercise native archive and review views on explicitly seeded historical records."""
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
    p.evaluate('''()=>{const h=document.createElement('div');h.id='archive-fixture';document.body.append(h);GCCV9.renderStage(h,'archive',{club:'Test Club',seasons:[{year:2009,title:'Champions',record:'10-4'}],metrics:[['Titles',1]],records:{records:[{label:'Career runs',name:'Player & Co',value:752}],legends:[{name:'Club Player',detail:'2 seasons · 100 runs · 5 wickets'}],honours:[{name:'Test Club',detail:'1 title · 10 wins'}]}})}''')
    a=p.locator('#archive-fixture');a.get_by_text('League records & club legends',exact=True).click();native(a.locator('[data-v9-history-records]'));a.get_by_text('Club legends',exact=True).click();a.get_by_text('League honours',exact=True).click();assert a.locator('.gccHistoryRecord b,.gccHistoryList li b').all_text_contents()==['Player & Co','Club Player','Test Club'];assert a.locator('.gccHistoryRecord strong').inner_text().strip()=='752';assert a.get_by_role('button',name='Open 2009 season').get_attribute('data-args')=='[2009]'
    print('PASS league records, legends, honours, escaped player text and archive action',flush=True)
    p.evaluate('''()=>{const h=document.createElement('div');h.id='season-fixture';document.body.append(h);const d=GCC8.archiveSeasonData({year:2009,wins:10,losses:4,userPosition:1,userPlayerStats:{999999:{matches:14,runs:250,wickets:9},999998:{matches:12,runs:600,wickets:0}}});GCCV9.renderDialog(h,{title:'2009 · The club scorebook',body:{kind:'archiveSeason',...d}})}''')
    a=p.locator('#season-fixture');native(a.locator('[data-v9-archive-season]'));assert a.locator('tbody td').all_text_contents()==['12','600','0','14','250','9'];assert '10-4 · 1st in the league' in a.inner_text()
    print('PASS season archive sorted statistics, native table, ordinal and preserved totals',flush=True)
    p.evaluate('''()=>{const h=document.createElement('div');h.id='empty-fixture';document.body.append(h);GCCV9.renderDialog(h,{title:'Archive',body:{kind:'archiveSeason',...GCC8.archiveSeasonData({year:2008,wins:0,losses:0,userPosition:8})}})}''')
    a=p.locator('#empty-fixture');native(a.locator('[data-v9-archive-season]'));assert 'No player records were saved' in a.inner_text()
    print('PASS empty historical record fallback',flush=True)
    p.evaluate('''()=>{const h=document.createElement('div');h.id='review-fixture';document.body.append(h);GCCV9.renderStage(h,'review',{year:2009,title:'Review',club:{name:'Club',badge:''},champion:'Club',won:true,finish:'1st',record:'10-4',contributors:{bat:[{name:'Batter',detail:'600 runs · SR 150.0'}],bowl:[{name:'Bowler',detail:'20 wickets · Econ 6.00'}]},progress:{heading:'2 more league wins than 2008.',detail:'8 then · 10 now. League matches only.'},analysis:{matches:0,rows:[]}})}''')
    a=p.locator('#review-fixture');native(a.locator('[data-v9-season-progress]'));native(a.locator('[data-v9-season-contributors]'));assert a.locator('.g8statrow b').all_text_contents()[:2]==['600 runs · SR 150.0','20 wickets · Econ 6.00'];assert '2 more league wins than 2008.' in a.inner_text()
    print('PASS season-review contributors and multi-season progress fixture',flush=True)
    p.evaluate('''()=>{const h=document.createElement('div');h.id='classic-fixture';document.body.append(h);const p={name:'Fixture batter'};const i={batting:[{player:p,runs:90,balls:45,fours:8,sixes:4,dismissal:'not out'}],bowling:[]};const card={club:'Club',badge:'',score:'120/4',detail:'20 overs',phases:[],status:'Complete',spotlight:true,performances:GCC8.inningsSpotlightData(i)};GCCV9.renderStage(h,'matchReveal',{classic:{heading:{title:'Highlights'},context:'FIRST INNINGS',progress:'4 of 8',beat:'Complete',running:false,speed:1,innings:[card,{...card,spotlight:false}]}})}''')
    a=p.locator('#classic-fixture');assert a.locator('[data-v9-innings-spotlight]').count()==2;native(a.locator('[data-v9-innings-spotlight]').first);assert '90*' in a.locator('.g8batspot').first.inner_text();assert a.locator('.g8spotlightghost').get_attribute('aria-hidden')=='true';assert a.locator('.g8spotlightghost').get_attribute('inert') is not None
    print('PASS older match highlights, not-out marker and inaccessible unrevealed content',flush=True)
    assert not errors,errors;b.close()

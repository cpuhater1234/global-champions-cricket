"""Check real React season analysis on explicitly seeded campaign and review fixtures."""
import sys,hashlib,json
from pathlib import Path
from playwright.sync_api import sync_playwright
path=Path(sys.argv[1]);assert hashlib.sha256(path.read_bytes()).hexdigest()==sys.argv[2]
shots=Path('analysis-visuals');shots.mkdir(exist_ok=True)
with sync_playwright() as w:
 b=w.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox']);p=b.new_page(viewport={'width':1440,'height':900},reduced_motion='reduce');errors=[];p.on('pageerror',lambda e:errors.append(str(e)))
 p.set_content(path.read_text(),wait_until='domcontentloaded');p.wait_for_function('GCC8.read.storageReady()===true');p.evaluate('document.fonts.ready')
 p.evaluate('''()=>{window.analysisFixture={matches:14,rows:[{label:'Batting',metrics:[{label:'Runs per over',value:'8.21'},{label:'Wickets lost / match',value:'5.2'}]},{label:'Bowling',metrics:[{label:'Economy rate',value:'7.98'},{label:'Wickets taken / match',value:'6.7'}]},{label:'Performance',metrics:[{label:'Net run rate',value:'+0.23'},{label:'Win percentage',value:'71.4%'}]}]};const h=document.createElement('div');h.id='campaign-fixture';document.querySelector('#g8stage').append(h);GCCV9.renderStage(h,'season',{tab:'complete',year:2008,club:'Club',qualified:true,overview:{played:14,position:'1st',race:'Finals clinched',wins:10,losses:4,nrr:'1.25',recent:[{round:14,won:true,margin:'5 wickets'}]},format:true,analysis:analysisFixture,icon:''});}''')
 measurements=[]
 def audit(kind,host,expected=None):
  loc=host.locator('[data-v9-season-analysis]');assert loc.evaluate("e=>Object.keys(e).some(k=>k.startsWith('__reactFiber$'))")
  assert loc.locator('dd').all_text_contents()==(expected or ['8.21','5.2','7.98','6.7','+0.23','71.4%'])
  assert loc.locator('h3').all_text_contents()==['Batting','Bowling','Performance']
  assert loc.locator('dt').all_text_contents()==['Runs per over','Wickets lost / match','Economy rate','Wickets taken / match','Net run rate','Win percentage']
  for width in (320,390,768,1024,1440):
   p.set_viewport_size({'width':width,'height':900})
   data=loc.evaluate('''e=>{const r=n=>n.getBoundingClientRect(),s=n=>getComputedStyle(n);return {width:r(e).width,cols:s(e.querySelector('.gccSeasonMetrics')).gridTemplateColumns,outerBorder:s(e).borderTopWidth,overflow:e.scrollWidth-e.clientWidth,rows:[...e.querySelectorAll('.gccSeasonMetric')].map(m=>({x:r(m).x,y:r(m).y,width:r(m).width,border:s(m).borderTopWidth,bg:s(m).backgroundColor,overflow:m.scrollWidth-m.clientWidth,values:[...m.querySelectorAll('dd')].map(d=>({x:r(d).x,y:r(d).y,overflow:d.scrollWidth-d.clientWidth,ink:s(d).color,labelInk:s(d.previousElementSibling).color}))}))}}''')
   assert data['outerBorder']=='0px' and data['overflow']<=1,(kind,width,data)
   for row in data['rows']:
    assert row['border']=='0px' and row['overflow']<=1 and all(v['overflow']<=1 for v in row['values']),(kind,width,row)
    assert row['values'][0]['x']<row['values'][1]['x'] and abs(row['values'][0]['y']-row['values'][1]['y'])<1,(kind,width,row)
    assert row['bg']=='rgb(38, 58, 46)' and all(v['ink']=='rgb(255, 255, 255)' for v in row['values']),(kind,width,row)
   if data['width']>=672:
    assert max(r['y'] for r in data['rows'])-min(r['y'] for r in data['rows'])<1 and max(r['width'] for r in data['rows'])-min(r['width'] for r in data['rows'])<1,(kind,width,data)
   else:assert all(data['rows'][i]['y']<data['rows'][i+1]['y'] for i in range(2)),(kind,width,data)
   measurements.append({'state':kind,'viewport':width,**data});print('PASS',kind,width,round(data['width']),data['cols'],flush=True)
   if width in (390,1440):loc.screenshot(path=str(shots/f'{kind}-{width}.png'))
 a=p.locator('#campaign-fixture');a.get_by_text('Season analysis',exact=True).click();audit('Campaign',a)
 p.evaluate('''()=>{const h=document.createElement('div');h.id='review-fixture';document.querySelector('#g8stage').append(h);GCCV9.renderStage(h,'review',{year:2008,title:'Season review',club:{name:'Club',badge:''},champion:'Club',won:true,finish:'1st',record:'10-4',contributors:{bat:[],bowl:[]},analysis:analysisFixture});}''')
 a=p.locator('#review-fixture');a.get_by_text('What to take into next season',exact=True).click();audit('Review',a)
 p.close();p=b.new_page(viewport={'width':1440,'height':900},reduced_motion='reduce');p.set_default_timeout(6000);p.on('pageerror',lambda e:errors.append(str(e)))
 p.evaluate('''()=>{delete window.indexedDB;const m=new Map();Object.defineProperty(window,'localStorage',{value:{getItem:k=>m.get(k)??null,setItem:(k,v)=>m.set(k,String(v)),removeItem:k=>m.delete(k),clear:()=>m.clear(),key:i=>[...m.keys()][i]??null,get length(){return m.size}}});let seed=101;Math.random=()=>((seed=(1664525*seed+1013904223)>>>0)/4294967296)}''')
 p.set_content(path.read_text(),wait_until='domcontentloaded');p.wait_for_function('GCC8.read.storageReady()===true');p.evaluate('document.fonts.ready')
 def go(action,*args):assert p.evaluate('([a,args])=>GCC8.dispatch(a,args)',[action,list(args)]),action
 for action in ('play','world','revealAll','clubs'):go(action)
 p.locator('#g8stage [data-action=club]').first.click();go('confirmClub')
 for action in ('signingSkip','draftDraw','revealAll','beginDraft','skipPick'):go(action)
 for i in range(15):
  go('skipPick');button=p.locator('#g8stage [data-action=draftPlayer]:enabled').first
  assert button.count();go('draftPlayer',json.loads(button.get_attribute('data-args'))[0])
  if p.locator('#g8dialog[open]').count():p.keyboard.press('Escape')
 go('team')
 for i in range(11):
  available=p.locator('#g8stage [data-action=select]:enabled');idx=available.evaluate_all('bs=>bs.findIndex(b=>GCC8.R.isKeeper(GCC8.G.byId(JSON.parse(b.dataset.args)[0])))') if i==0 else 0
  go('select',json.loads(available.nth(max(0,idx)).get_attribute('data-args'))[0])
 go('lodge');go('prepare');p.get_by_role('button',name='Play match',exact=True).click()
 if p.locator('#g8dialog [data-action=tossBat]:visible').count():go('tossBat')
 p.locator('#g8stage [data-action=matchSkip]:visible').first.wait_for();go('matchSkip');assert p.evaluate('GCC8.G.state.results.length')==1
 go('matchday');d=p.locator('.gccuiCommandCentre > details').filter(has=p.locator('.gccSeasonAnalysis'));d.locator('summary').click();expected=p.evaluate('''()=>{const s=GCC8.G.state, own=s.userClub.abbr; let rf=0,ra=0,bf=0,ba=0,wf=0,wa=0,nf=0,na=0,wins=0;const matches=s.results.filter(r=>[r.home.abbr,r.away.abbr].includes(own));for(const r of matches){const [a,b]=r.home.abbr===own?[r.homeInnings,r.awayInnings]:[r.awayInnings,r.homeInnings];rf+=a.total;ra+=b.total;bf+=a.balls||120;ba+=b.balls||120;wf+=a.wickets;wa+=b.wickets;nf+=a.wickets===10?120:Math.max(1,a.balls??120);na+=b.wickets===10?120:Math.max(1,b.balls??120);wins+=r.winner.abbr===own?1:0;}const n=Number((6*rf/nf-6*ra/na).toFixed(2));return [(6*rf/bf).toFixed(2),(wf/matches.length).toFixed(1),(6*ra/ba).toFixed(2),(wa/matches.length).toFixed(1),(n>0?'+':'')+n.toFixed(2),(100*wins/matches.length).toFixed(1)+'%'];}''');audit('Matchday',d,expected)
 print('PASS live values independently recomputed from scorebooks',expected,flush=True)
 fixture=p.evaluate('''()=>{const s=GCC8.G.state;const own=s.userClub,opp=s.league.find(c=>c.abbr!==own.abbr);const saved=s.results, table=s.table[own.abbr];try{s.results=[{home:own,away:opp,homeInnings:{total:100,wickets:10,balls:90},awayInnings:{total:101,wickets:2,balls:102},winner:opp}];s.table[own.abbr]={...table,p:1,w:0,l:1,nrr:100/20-101/17};return GCC8.seasonAnalysisData().rows.flatMap(r=>r.metrics.map(m=>m.value));}finally{s.results=saved;s.table[own.abbr]=table;}}''')
 assert fixture==['6.67','10.0','5.94','2.0','-0.94','0.0%'],fixture
 print('PASS all-out NRR distinction',fixture,flush=True)
 assert not errors,errors
 Path('season-analysis-geometry.json').write_text(json.dumps(measurements,indent=2));b.close()

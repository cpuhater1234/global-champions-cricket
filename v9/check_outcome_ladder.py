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
  go('lodge');go('seasonTab','ladder')
  table=page.locator('.gccuiLadderTable');table.wait_for(state='visible')
  visible_headers=lambda: table.locator('thead th:visible').all_inner_texts()
  assert visible_headers()==['Pos','Team','P','W','L','NR','Pts','NRR']
  assert table.locator('tbody tr').count()>0
  assert all(row.locator('td[data-ladder-layout=full]').all_inner_texts()==['0','0','0'] for row in table.locator('tbody tr').all())
  data=page.evaluate("""()=>{const s=GCC8.G.state,f=s.fullSchedule[0][0],h=f.home.abbr,a=f.away.abbr,initial=JSON.stringify({stats:s.playerSeasonStats,seed:s.seed,rosters:s.teams}),before=[h,a].map(c=>({...s.table[c]}));GCC8_MATCH_OUTCOME.update(s.table,s.teamGames,h,a,{status:'noResult',winner:null,nrr:null});const after=[h,a].map(c=>({...s.table[c]}));const v=GCC8_MATCH_OUTCOME.validLadderRow;return {before,after,unchanged:initial===JSON.stringify({stats:s.playerSeasonStats,seed:s.seed,rosters:s.teams}),valid:after.every(v),invalid:[{...after[0],nr:-1},{...after[0],nr:null},{...after[0],t:0.5},{...after[0],pts:2},{...after[0],p:2}].map(x=>!v(x))};}""")
  assert data['unchanged'] and data['valid'] and all(data['invalid']),data
  for before,after in zip(data['before'],data['after']):
   assert after['p']==before['p']+1 and after['pts']==before['pts']+1 and after['nr']==1
   assert all(before[k]==after[k] for k in ('w','l','runsFor','runsAgainst','ballsFor','ballsAgainst','nrr'))
  checks=[]
  for variant in ['no-result','both']:
   if variant=='both':page.evaluate("""()=>{const s=GCC8.G.state,f=s.fullSchedule[0][1],h=f.home.abbr,a=f.away.abbr;GCC8_MATCH_OUTCOME.update(s.table,s.teamGames,h,a,{status:'tie',winner:null,nrr:{[h]:{runs:140,balls:120},[a]:{runs:140,balls:120}}})}""")
   go('seasonTab','ladder')
   ties=variant=='both'
   headers=['Pos','Team','P','W','L',*(['T'] if ties else []),'NR','Pts','NRR']
   compact='W-L-T-NR' if ties else 'W-L-NR'
   expected=page.evaluate("""ties=>Object.fromEntries(Object.entries(GCC8.G.state.table).map(([code,r])=>[code,{full:[r.w,r.l,...(ties?[r.t??0]:[]),r.nr??0].map(String),record:[r.w,r.l,...(ties?[r.t??0]:[]),r.nr??0].join('-'),p:String(r.p),pts:String(r.pts),nrr:r.nrr.toFixed(3)}]))""",ties)
   for width in (320,390,600,768,1024,1440):
    page.set_viewport_size({'width':width,'height':900});page.wait_for_function('(w)=>innerWidth===w',arg=width);page.evaluate('async()=>{for(let i=0;i<4;i++)await new Promise(requestAnimationFrame)}')
    result=table.evaluate("""e=>({overflow:e.scrollWidth-e.clientWidth,tableOverflow:e.querySelector('table').scrollWidth-e.querySelector('table').clientWidth,pageOverflow:document.documentElement.scrollWidth-innerWidth,headers:[...e.querySelectorAll('thead th')].filter(n=>getComputedStyle(n).display!=='none').map(n=>n.textContent),rows:[...e.querySelectorAll('tbody tr')].map(row=>{const code=row.querySelector('.gccLadderTeamCode'),name=row.querySelector('.gccLadderTeamName'),cell=k=>row.querySelector('td[data-ladder-column='+k+']').textContent;return {code:code?.textContent,name:name?.textContent,accessibleName:code?.getAttribute('aria-label'),codeVisible:!!code&&getComputedStyle(code).display!=='none',nameVisible:!!name&&getComputedStyle(name).display!=='none',full:[...row.querySelectorAll('td[data-ladder-layout=full]')].map(n=>n.textContent),record:cell('Record'),p:cell('P'),pts:cell('Pts'),nrr:cell('NRR')}})})""")
    assert max(result['overflow'],result['tableOverflow'],result['pageOverflow'])<=1,(width,result)
    assert result['headers']==(['Pos','Team','P',compact,'Pts','NRR'] if width<=600 else headers),(width,result)
    assert len(result['rows'])==len(expected)
    assert {row['code'] for row in result['rows']}==set(expected)
    for row in result['rows']:
     assert {k:row[k] for k in ('full','record','p','pts','nrr')}==expected[row['code']],(width,row)
     assert row['accessibleName']==row['name'] and row['codeVisible']==(width<=420) and row['nameVisible']==(width>420),(width,row)
    assert sum(int(row['full'][-1]) for row in result['rows'])==2
    if ties:assert sum(int(row['full'][-2]) for row in result['rows'])==2
    checks.append(dict(variant=variant,width=width,**result))
    if width in (390,1440):page.screenshot(path=str(a.evidence/f'{variant}-{width}.png'),animations='disabled',full_page=True)
  assert not errors,errors;page.close();return dict(accounting=data,checks=checks,errors=errors)
 result=run();(a.evidence/'report.json').write_text(json.dumps(result,indent=2));b.close();print('PASS',len(result['checks']),'ladder layouts; 5 malformed records rejected, no-result accounting unchanged',flush=True)

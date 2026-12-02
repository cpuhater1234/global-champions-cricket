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
  assert table.locator('thead th').all_text_contents()==['Pos','Club','P','W','L','Pts','NRR']
  data=page.evaluate("""()=>{const s=GCC8.G.state,f=s.fullSchedule[0][0],h=f.home.abbr,a=f.away.abbr,initial=JSON.stringify({stats:s.playerSeasonStats,seed:s.seed,rosters:s.teams}),before=[h,a].map(c=>({...s.table[c]}));GCC8_MATCH_OUTCOME.update(s.table,s.teamGames,h,a,{status:'noResult',winner:null,nrr:null});const after=[h,a].map(c=>({...s.table[c]}));const v=GCC8_MATCH_OUTCOME.validLadderRow;return {before,after,unchanged:initial===JSON.stringify({stats:s.playerSeasonStats,seed:s.seed,rosters:s.teams}),valid:after.every(v),invalid:[{...after[0],nr:-1},{...after[0],nr:null},{...after[0],t:0.5},{...after[0],pts:2},{...after[0],p:2}].map(x=>!v(x))};}""")
  assert data['unchanged'] and data['valid'] and all(data['invalid']),data
  for before,after in zip(data['before'],data['after']):
   assert after['p']==before['p']+1 and after['pts']==before['pts']+1 and after['nr']==1
   assert all(before[k]==after[k] for k in ('w','l','runsFor','runsAgainst','ballsFor','ballsAgainst','nrr'))
  checks=[]
  for variant in ['no-result','both']:
   if variant=='both':page.evaluate("""()=>{const s=GCC8.G.state,f=s.fullSchedule[0][1],h=f.home.abbr,a=f.away.abbr;GCC8_MATCH_OUTCOME.update(s.table,s.teamGames,h,a,{status:'tie',winner:null,nrr:{[h]:{runs:140,balls:120},[a]:{runs:140,balls:120}}})}""")
   go('seasonTab','ladder')
   assert table.get_attribute('data-v9-outcome-ladder')=='true'
   headers=table.locator('thead th').all_text_contents();assert headers==(['Pos','Club','P','W','L','NR','Pts','NRR'] if variant=='no-result' else ['Pos','Club','P','W','L','T','NR','Pts','NRR']),headers
   assert sum(int(x) for x in table.locator('tbody td[data-ladder-column=NR]').all_inner_texts())==2
   if variant=='both':assert sum(int(x) for x in table.locator('tbody td[data-ladder-column=T]').all_inner_texts())==2
   for width in (320,390,600,768,1024,1440):
    page.set_viewport_size({'width':width,'height':900});page.wait_for_function('(w)=>innerWidth===w',arg=width);page.evaluate('async()=>{for(let i=0;i<4;i++)await new Promise(requestAnimationFrame)}')
    result=table.evaluate("""e=>({overflow:e.scrollWidth-e.clientWidth,pageOverflow:document.documentElement.scrollWidth-innerWidth,headers:[...e.querySelectorAll('thead th')].filter(n=>getComputedStyle(n).display!=='none').map(n=>n.textContent),mobile:[...e.querySelectorAll('.gccuiLadderRecord')].filter(n=>getComputedStyle(n).display!=='none').map(n=>n.textContent)})""")
    assert result['overflow']<=1 and result['pageOverflow']<=1,(width,result)
    assert result['headers']==(['Pos','Club','Pts','NRR'] if width<=600 else headers),(width,result)
    if width<=600:assert sum('1 NR' in x for x in result['mobile'])==2,(width,result)
    checks.append(dict(variant=variant,width=width,**result))
    if width in (390,1440):page.screenshot(path=str(a.evidence/f'{variant}-{width}.png'),animations='disabled',full_page=True)
  assert not errors,errors;page.close();return dict(accounting=data,checks=checks,errors=errors)
 result=run();(a.evidence/'report.json').write_text(json.dumps(result,indent=2));b.close();print('PASS',len(result['checks']),'ladder layouts; 5 malformed records rejected, no-result accounting unchanged',flush=True)

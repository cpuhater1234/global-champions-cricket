"""Verify real offseason and trade navigation at six widths."""
import argparse,json
from pathlib import Path
from hashlib import sha256
from playwright.sync_api import sync_playwright
from check_responsive_layout import assert_review_squad_control, resize_viewport
p=argparse.ArgumentParser();p.add_argument('playable',type=Path);p.add_argument('--sha256',required=True);p.add_argument('--browser',default='chromium');p.add_argument('--executable');p.add_argument('--evidence',type=Path,required=True);a=p.parse_args();a.evidence.mkdir(parents=True,exist_ok=True)
assert sha256(a.playable.read_bytes()).hexdigest()==a.sha256
rows=[]
with sync_playwright() as w:
 b=getattr(w,a.browser).launch(executable_path=a.executable)
 page=b.new_page(viewport={'width':1440,'height':900},reduced_motion='reduce');page.set_default_timeout(8000);errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
 page.set_content(a.playable.read_text(),wait_until='domcontentloaded');page.wait_for_function('GCC8.read.storageReady()===true');page.evaluate('document.fonts.ready')
 def go(action,*args):assert page.evaluate('([a,args])=>GCC8.dispatch(a,args)',[action,list(args)]),(action,page.locator('#g8feedback').text_content())
 stage=page.locator('#g8stage')
 for action in ('play','world','revealAll','clubs'):go(action)
 stage.locator('[data-action=club]').first.click()
 for action in ('confirmClub','signingSkip','draftDraw','revealAll','beginDraft'):go(action)
 for _ in range(15):
  go('skipPick');go('draftPlayer',json.loads(stage.locator('[data-action=draftPlayer]:enabled').first.get_attribute('data-args'))[0])
  if page.locator('#g8dialog[open]').count():page.keyboard.press('Escape')
 go('team')
 for i in range(11):
  available=stage.locator('[data-action=select]:enabled');idx=available.evaluate_all('bs=>bs.findIndex(b=>GCC8.R.isKeeper(GCC8.G.byId(JSON.parse(b.dataset.args)[0])))') if i==0 else 0
  go('select',json.loads(available.nth(max(0,idx)).get_attribute('data-args'))[0])
 go('lodge')
 for i in range(14):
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
   go('matchSkip')
   if stage.get_attribute('data-view')=='result':go('finalsReturn')
   go('advanceFinals' if i==0 else 'review')
 assert stage.get_attribute('data-view')=='review'
 go('offseason')
 def audit(label,root):
  for width in (320,390,600,768,1024,1440):
   resize_viewport(page,{'width':width,'height':900});page.evaluate('scrollTo(0,0)');page.locator('#g8dialog').evaluate('e=>e.scrollTop=0')
   g=root.evaluate("""e=>({overflow:e.scrollWidth-e.clientWidth,pageOverflow:document.documentElement.scrollWidth-innerWidth,panels:[...e.querySelectorAll('.g8annualhero,.g8annualbrief .g8metrics>div,.gccuiAllowance,.g8manageworkspace,.g8managerow,.gccTradeSide')].map(n=>({class:n.className,bg:getComputedStyle(n).backgroundColor,border:getComputedStyle(n).borderBottomWidth,overflow:n.scrollWidth-n.clientWidth})),controls:[...e.querySelectorAll('button,select,summary')].filter(n=>n.getBoundingClientRect().height>0&&!n.closest('details:not([open]) .g8disclosurebody')).map(n=>({label:n.textContent.trim().slice(0,65),height:n.getBoundingClientRect().height,overflow:n.scrollWidth-n.clientWidth}))})""")
   assert g['overflow']<=1 and g['pageOverflow']<=1 and all(n['overflow']<=1 for n in g['panels']),(label,width,g)
   assert all(n['border']=='2px' for n in g['panels']),(label,width,g['panels'])
   assert all(n['overflow']<=1 for n in g['controls']),(label,width,g['controls'])
   print('PASS',label,width,flush=True);rows.append({'label':label,'width':width,**g})
   if width in (320,390,1440):page.screenshot(path=str(a.evidence/f'{label}-{width}.png'),full_page=label not in ('trade','review'),animations='disabled')
 audit('overview',stage)
 assert_review_squad_control(page,stage)
 go('offseasonPane','players');managed=stage.locator('[data-v9-managed-players]');count=managed.locator('.g8managerow').count();assert count>0
 audit('players',stage)
 assert_review_squad_control(page,stage)
 release=managed.locator('[data-action=release]:enabled').first;release.click();page.locator('[data-v9-release=react]').get_by_role('button',name='Keep player').click();assert managed.locator('.g8managerow').count()==count
 managed.locator('[data-action=trade]').first.click();dialog=page.locator('#g8dialog');builder=dialog.locator('[data-v9-trade-builder=react]');assert builder.is_visible();assert builder.locator('[data-action=propose]').is_disabled()
 target=builder.locator('[data-input=tradeTarget]');incoming=target.locator('option[value]:not([value=""]):not([disabled])').first.get_attribute('value');target.select_option(incoming);assert builder.locator('[data-action=propose]').is_enabled()
 audit('trade',dialog)
 builder.locator('[data-action=propose]').click();assert dialog.locator('[data-v9-trade-review=react]').is_visible();audit('review',dialog)
 dialog.locator('[data-action=editTrade]').click();assert builder.is_visible();assert builder.locator('[data-input=tradeTarget]').input_value()==incoming;page.keyboard.press('Escape');assert managed.locator('.g8managerow').count()==count
 assert not errors,errors;b.close()
(a.evidence/'geometry.json').write_text(json.dumps(rows,indent=2));print('PASS',len(rows),'offseason layouts, release cancel, trade review and edit',flush=True)

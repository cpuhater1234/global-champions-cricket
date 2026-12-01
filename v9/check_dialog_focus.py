"""Exercise real draft modal focus for pointer and keyboard activation."""
import argparse,json
from pathlib import Path
from playwright.sync_api import sync_playwright
p=argparse.ArgumentParser()
p.add_argument('playable',type=Path);p.add_argument('--browser',required=True)
p.add_argument('--evidence',type=Path,required=True)
a=p.parse_args();a.evidence.mkdir(parents=True,exist_ok=True)
rows=[]
with sync_playwright() as w:
 browser=getattr(w,a.browser).launch()
 for width in (320,390,600):
  for activation in ('pointer','keyboard'):
   page=browser.new_page(viewport={'width':width,'height':850},reduced_motion='reduce')
   errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
   try:
    page.set_content(a.playable.read_text(),wait_until='domcontentloaded')
    page.wait_for_function('GCC8.read.storageReady()===true')
    def go(action):assert page.evaluate('a=>GCC8.dispatch(a,[])',action),action
    for action in ('play','world','revealAll','clubs'):go(action)
    page.locator('#g8stage [data-action=club]').first.click()
    for action in ('confirmClub','signingSkip','draftDraw','revealAll','beginDraft','skipPick'):go(action)
    trigger=page.locator('#g8stage [data-action=draftSquad]')
    assert trigger.is_visible()
    for cycle in range(5):
     for name,title in [('Analysis','Squad analysis'),('League picks','Recent picks')]:
      if activation=='pointer':
       trigger.click()
      else:
       trigger.focus();trigger.press('Enter')
      page.locator('#g8dialog').get_by_role('button',name=name,exact=True).click()
      page.locator('#g8dialog').get_by_role('heading',name=title,exact=True).wait_for()
      page.keyboard.press('Escape')
      page.locator('#g8dialog[open]').wait_for(state='hidden')
      page.wait_for_function("document.activeElement?.dataset?.action==='draftSquad'",timeout=1000)
      focus=page.evaluate('()=>({tag:document.activeElement.tagName,action:document.activeElement.dataset.action||null})')
      passed=focus['action']=='draftSquad'
      rows.append(dict(width=width,activation=activation,cycle=cycle,tab=name,focus=focus,passed=passed))
      print('FOCUS',width,activation,cycle,name,focus,passed,flush=True)
      if not passed:page.screenshot(path=str(a.evidence/f'{width}-{activation}-{name}.png'))
    if errors:rows.append(dict(width=width,activation=activation,errors=errors,passed=False))
   finally:
    page.close()
 browser.close()
(a.evidence/'focus.json').write_text(json.dumps(rows,indent=2))
assert len(rows)==60 and all(r['passed'] for r in rows),rows
print('PASS 60 native focus restoration checks',flush=True)

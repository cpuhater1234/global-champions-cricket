"""Check draft geometry and companion controls at four stages of an actual foundation draft."""
import argparse, hashlib, json
from pathlib import Path
from playwright.sync_api import sync_playwright
ap=argparse.ArgumentParser(description=__doc__)
ap.add_argument('playable',type=Path);ap.add_argument('--sha256',required=True);ap.add_argument('--executable');ap.add_argument('--embedded-render',action='store_true');ap.add_argument('--screenshots',type=Path)
a=ap.parse_args();assert hashlib.sha256(a.playable.read_bytes()).hexdigest()==a.sha256.lower()
with sync_playwright() as w:
 b=w.chromium.launch(executable_path=a.executable);p=b.new_page(reduced_motion='reduce',viewport={'width':1280,'height':900});errors=[];p.on('pageerror',lambda e:errors.append(str(e)))
 if a.embedded_render:p.set_content(a.playable.read_text(),wait_until='domcontentloaded')
 else:p.goto(a.playable.resolve().as_uri())
 p.wait_for_function('window.GCC8?.read?.storageReady?.()===true');p.evaluate('document.fonts.ready')
 def go(action,*args):assert p.evaluate('([a,args])=>GCC8.dispatch(a,args)',[action,list(args)]),action
 def shot(name):
  if a.screenshots:a.screenshots.mkdir(parents=True,exist_ok=True);p.screenshot(path=str(a.screenshots/name),full_page=True)
 for action in ('play','world','revealAll','clubs'):go(action)
 p.locator('#g8stage [data-action=club]').first.click();go('confirmClub')
 for action in ('signingSkip','draftDraw','revealAll','beginDraft','skipPick'):go(action)
 for i in range(15):
  go('skipPick')
  if i in (0,4,9,14):
   for width in (320,390,768,1280):
    p.set_viewport_size({'width':width,'height':900});p.wait_for_timeout(80)
    r=p.evaluate('''()=>{const q=s=>document.querySelector(s),r=e=>e.getBoundingClientRect(),roster=q('.gccuiDraftSelected'),tools=q('.gccuiDraftTools'),body=q('.gccuiCompanionBody'),sc=q('.gccDraftScroll'),hint=q('.gccuiDraftHint'),filters=q('.gccDraftFilters');const items=[...roster.querySelectorAll('.gccuiPickedPlayer')];let endReachable=true;if(items.length&&roster.scrollHeight>roster.clientHeight){roster.scrollTop=roster.scrollHeight;endReachable=r(items.at(-1)).bottom<=r(roster).bottom+1;roster.scrollTop=0;}return {viewport:document.documentElement.scrollWidth,count:items.length,overflow:[...document.querySelectorAll('.gccuiPlayer,.gccuiPickedPlayer,.gccuiCoverageItem')].filter(e=>e.scrollWidth>e.clientWidth+1).length,alignedNote:Math.abs(r(hint).left-r(filters).left)<1,actionsSeparate:r(tools).top>=r(roster).bottom-1,endReachable,body:[body.clientHeight,body.scrollHeight],list:[sc.clientWidth,sc.scrollWidth]};}''')
    assert r['viewport']==width and r['count']==i and not r['overflow'] and r['alignedNote'] and r['actionsSeparate'] and r['endReachable'] and r['list'][0]==r['list'][1],(i,width,r)
    print('pick',i+1,width,json.dumps(r),flush=True);shot(f'pick{i+1}-{width}.png')
   if i==9:
    p.set_viewport_size({'width':320,'height':900});go('draftSquad');p.locator('#g8dialog[open]').wait_for();dialog=p.locator('#g8dialog');assert dialog.locator('.gccuiPickedPlayer').count()==i
    assert dialog.evaluate('e=>e.scrollWidth<=e.clientWidth+1');dialog.locator('.gccuiPickedPlayer').first.click();p.locator('#g8dialog[data-prompt=player]').wait_for();p.keyboard.press('Escape');p.locator('#g8dialog[data-prompt=mobileSquad]').wait_for();assert dialog.locator('.gccuiPickedPlayer').count()==i;assert dialog.evaluate('e=>e.contains(document.activeElement)');p.keyboard.press('Escape');assert not dialog.evaluate('e=>e.open');print('PASS mobile squad, scout and return',flush=True)
   p.set_viewport_size({'width':1280,'height':900})
  p.locator('.gccuiPlayer [data-action=draftPlayer]:enabled').first.click()
 if p.locator('#g8stage [data-action=skipPick]:enabled').count():go('skipPick')
 assert p.locator('#g8stage').get_attribute('data-view')=='team';assert not errors,errors;print('PASS full 15-player draft to team room; no uncaught page errors',flush=True);b.close()

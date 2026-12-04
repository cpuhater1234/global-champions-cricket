"""Focused draft regression, with optional isolated rendering (no save persistence)."""
import argparse, hashlib, json
from pathlib import Path
from playwright.sync_api import sync_playwright
parser=argparse.ArgumentParser(description=__doc__)
parser.add_argument('playable',type=Path);parser.add_argument('--sha256',required=True)
parser.add_argument('--browser', choices=('chromium','firefox','webkit'), default='chromium')
parser.add_argument('--executable');parser.add_argument('--embedded-render',action='store_true')
parser.add_argument('--screenshots',type=Path)
a=parser.parse_args();assert hashlib.sha256(a.playable.read_bytes()).hexdigest()==a.sha256.lower()
with sync_playwright() as w:
    b=getattr(w,a.browser).launch(executable_path=a.executable);p=b.new_page(viewport={'width':1440,'height':900});errors=[];p.on('pageerror',lambda e:errors.append(str(e)))
    p.add_init_script('let seed=101;Math.random=()=>((seed=(1664525*seed+1013904223)>>>0)/4294967296);')
    if a.embedded_render:p.set_content(a.playable.read_text(),wait_until='domcontentloaded')
    else:p.goto(a.playable.resolve().as_uri())
    p.wait_for_function('window.GCC8?.read?.storageReady?.()===true');p.evaluate('document.fonts.ready')
    def go(action,*args):
        assert p.evaluate('([a,args])=>GCC8.dispatch(a,args)',[action,list(args)]),action
    for action in ('play','world','revealAll','clubs'):go(action)
    p.locator('#g8stage [data-action=club]').first.click();go('confirmClub')
    for action in ('signingSkip','draftDraw','revealAll','beginDraft','skipPick'):go(action)
    sc=p.locator('.gccDraftScroll')
    assert sc.get_attribute("data-v9-draft") == "react"
    header=p.locator('.gccV9Desk > [data-v9-primitive="screen-header"]')
    assert header.evaluate("""e=>{
        const css=getComputedStyle(e);
        return css.backgroundColor==='rgb(29, 38, 64)' && css.borderLeftWidth==='4px';
    }""")
    for width in (320,390,768,1024,1280,1440):
        p.set_viewport_size({'width':width,'height':900})
        result=sc.evaluate('''sc=>{const r=e=>e.getBoundingClientRect(),row=sc.querySelector('article'),head=sc.querySelector('.gccDraftColumns'),labels=[...head.querySelectorAll('.gccDraftColumnLabels>span')].filter(e=>e.offsetWidth),cells=[row.querySelector('.gccuiPlayerIdentity>b'),...(labels.length===3?[row.querySelector('.gccuiPlayerRole')]:[]),row.querySelector('.gccuiPlayerOverall')];let aligned=labels.every((e,i)=>Math.abs(r(e).left-r(cells[i]).left)<1&&Math.abs(r(e).right-r(cells[i]).right)<1);sc.scrollTop=sc.scrollHeight;let last=sc.querySelector('article:last-child [data-action=draftPlayer]');return {aligned,viewport:document.documentElement.scrollWidth,scrollWidth:sc.scrollWidth,clientWidth:sc.clientWidth,sticky:Math.abs(r(head).top-r(sc).top-1)<1,lastVisible:r(last).bottom<=r(sc).bottom+1&&r(last).top>=r(head).bottom,animation:getComputedStyle(row).animationName};}''')
        assert result['aligned'] and result['viewport']==width and result['scrollWidth']==result['clientWidth'] and result['sticky'] and result['lastVisible'] and result['animation']=='none',(width,result)
        sc.evaluate('e=>e.scrollTop=0');print(width,json.dumps(result),flush=True)
        if a.screenshots:a.screenshots.mkdir(parents=True,exist_ok=True);p.screenshot(path=str(a.screenshots/f'draft-{width}.png'),full_page=True)
    p.set_viewport_size({'width':1280,'height':900});sc.evaluate('e=>e.scrollTop=600');p.locator('.gccuiPlayerScout').nth(10).click();p.locator('#g8dialog[open] [data-v9-scout=react]').wait_for();p.keyboard.press('Escape');assert sc.evaluate('e=>e.scrollTop')>0
    p.locator('#g8search').fill('zzzzzz');assert 'No players match' in sc.inner_text();p.locator('#g8search').fill('');assert sc.evaluate('e=>e.scrollTop')==0
    p.locator('#g8filter').select_option('WK-BAT');assert sc.locator('article').count()>0;assert sc.locator('article:not(.g8role-WK-BAT)').count()==0;p.locator('#g8filter').select_option('ALL')
    p.locator('#g8sort').select_option('keeping');assert 'Keeping' in p.locator('.gccuiDraftHint').inner_text();p.locator('#g8sort').select_option('overall')
    for i in range(3):
        go('skipPick')
        sc.evaluate('e=>e.scrollTop=300')
        p.locator('.gccuiPlayer [data-action=draftPlayer]:enabled').nth(6).click()
        assert sc.evaluate('e=>e.scrollTop')==300, ('user pick', i)
        go('skipPick')
        sc.evaluate('async()=>{await new Promise(requestAnimationFrame);await new Promise(requestAnimationFrame)}')
        offset=sc.evaluate('e=>e.scrollTop')
        assert offset==300, ('CPU turns', i, offset)
    print('PASS three picks, CPU turns, search, role, sort and scouting',flush=True)
    for i in range(12):
        go('skipPick');p.locator('.gccuiPlayer [data-action=draftPlayer]:enabled').first.click()
    # After the final user pick, CPU selections can still be pending.
    if p.locator('#g8stage [data-action=skipPick]:enabled').count():go('skipPick')
    print('Final draft state:',p.locator('#g8stage').get_attribute('data-view'),p.locator('.gccuiClubHead p').all_text_contents(),flush=True)
    assert not errors,errors
    b.close()

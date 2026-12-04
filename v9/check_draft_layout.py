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
    controls=p.locator('[data-v9-draft-controls]')
    speeds=controls.get_by_role('group',name='Draft speed').get_by_role('button')
    skip=controls.get_by_role('button',name='Skip to my pick')
    for width,height in ((1280,800),(390,844)):
        p.set_viewport_size({'width':width,'height':height})
        assert speeds.count()==3 and skip.is_visible() and skip.is_disabled()
        for amplitude in (1,2,4,4,1):
            speed=speeds.filter(has_text=f'{amplitude}×')
            speed.press('Enter')
            assert speed.get_attribute('aria-pressed')=='true' and speed.evaluate('e=>e===document.activeElement')
            assert controls.locator('[aria-pressed="true"]').count()==1
        p.keyboard.press('Shift+Tab')
        p.keyboard.press('Tab')
        assert speeds.first.evaluate("""e=>e.matches(':focus-visible')&&getComputedStyle(e).outlineWidth==='3px'&&getComputedStyle(e).outlineColor==='rgb(241, 192, 107)'&&getComputedStyle(e).outlineOffset==='2px'""")
        bounds=controls.locator('.gccDraftControl').evaluate_all(
            'buttons=>buttons.map(button=>{const r=button.getBoundingClientRect();return [r.x,r.y,r.width,r.height]})')
        assert all(w>=44 and h>=44 for _,_,w,h in bounds), bounds
        for index,(x,y,w,h) in enumerate(bounds):
            for nx,ny,nw,nh in bounds[index+1:]:
                separation=max(nx-x-w,x-nx-nw,ny-y-h,y-ny-nh)
                assert separation>=7.99,(width,bounds)
        fields=p.locator('.gccDraftField')
        assert fields.evaluate_all("fields=>fields.every(e=>e.offsetHeight>=44&&parseFloat(getComputedStyle(e).fontSize)>=16)")
        roles=p.get_by_role('group',name='Role')
        keepers=roles.get_by_role('button',name='Wicketkeepers')
        sc.evaluate('e=>e.scrollTop=300')
        keepers.press('Space')
        assert keepers.get_attribute('aria-pressed')=='true'
        assert keepers.evaluate('e=>e===document.activeElement&&getComputedStyle(e).textDecorationLine.includes("underline")')
        assert roles.locator('[aria-pressed="true"]').count()==1 and sc.evaluate('e=>e.scrollTop')==0
        assert roles.evaluate("""e=>getComputedStyle(e).gap==='8px'&&
            [...e.children].every(button=>button.offsetWidth>=44&&button.offsetHeight>=44)""")
        roles.get_by_role('button',name='All players').press('Enter')
        search=p.get_by_role('searchbox',name='Find player')
        search.fill('zzzzzz')
        assert search.evaluate('e=>e===document.activeElement') and sc.locator('.gccuiEmpty').is_visible()
        p.get_by_role('button',name='Clear player search').press('Enter')
        assert search.input_value()=='' and search.evaluate('e=>e===document.activeElement')
        assert sc.evaluate('e=>e.scrollTop')==0
        if a.screenshots:
            a.screenshots.mkdir(parents=True,exist_ok=True)
            speeds.first.press('Enter')
            p.screenshot(path=str(a.screenshots/f'draft-controls-focus-{width}.png'))
            p.evaluate('document.activeElement.blur()')
            p.screenshot(path=str(a.screenshots/f'draft-controls-rest-{width}.png'))
    print('PASS named speed group, selected state, focus, disabled Skip, targets and gaps',flush=True)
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
    p.get_by_role('button',name='Wicketkeepers',exact=True).click();assert sc.locator('article').count()>0;assert sc.locator('article:not(.g8role-WK-BAT)').count()==0;p.get_by_role('button',name='All players',exact=True).click()
    p.locator('#g8sort').select_option('keeping');assert 'Keeping' in p.locator('.gccuiDraftHint').inner_text();p.locator('#g8sort').select_option('overall')
    for i in range(3):
        go('skipPick')
        sc.evaluate('e=>e.scrollTop=300')
        p.locator('.gccuiPlayer [data-action=draftPlayer]:enabled').nth(6).click()
        assert sc.evaluate('e=>e.scrollTop')==300, ('user pick', i)
        assert p.evaluate("document.activeElement.id==='gccuiDraftTurnTitle'"), ('pick focus', i)
        if skip.is_enabled():
            skip.press('Enter')
            assert p.evaluate("""()=>document.activeElement.matches(
                '[data-action="draftPlayer"]:enabled, [data-action="setDraftSpeed"][aria-pressed="true"]')""")
        else:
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

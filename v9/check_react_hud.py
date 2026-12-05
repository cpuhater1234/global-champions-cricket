import argparse, hashlib, os
from pathlib import Path
from playwright.sync_api import sync_playwright

parser=argparse.ArgumentParser(description="Verify the React shell on the exact canonical build.")
parser.add_argument('html',type=Path)
parser.add_argument('sha256')
parser.add_argument('--browser',choices=('chromium','firefox','webkit'),default='chromium')
parser.add_argument('--executable')
args=parser.parse_args()
html=args.html
expected=args.sha256.lower()
actual=hashlib.sha256(html.read_bytes()).hexdigest()
assert actual==expected,(actual,expected)
widths=(320,390,768,1280)

with sync_playwright() as p:
    executable=args.executable or (os.environ.get('GCC_CHROMIUM') if args.browser=='chromium' else None)
    browser=getattr(p,args.browser).launch(executable_path=executable,headless=True)
    page=browser.new_page(viewport={'width':1280,'height':850},reduced_motion='reduce')
    page.add_init_script("""
      (()=>{const m=new Map();Object.defineProperty(window,'localStorage',{value:{getItem:k=>m.get(k)||null,setItem:(k,v)=>m.set(k,String(v)),removeItem:k=>m.delete(k),clear:()=>m.clear()}});})();
      Math.random=(()=>{let n=0x13579bdf;return()=>((n=(1664525*n+1013904223)>>>0)/4294967296)})();
    """)
    page.set_content(html.read_text(),wait_until='domcontentloaded')
    page.wait_for_function("window.GCC8 && GCC8_ENGINE_READ.storageReady?.() !== false")
    page.evaluate('document.fonts.ready')
    dialog=page.locator('#g8dialog')
    stage=page.locator('#g8stage')
    errors=[]
    page.on('pageerror',lambda e:errors.append(str(e)))

    def audit_controls(root,width):
        sizes=root.locator('.gccShellControl:visible').evaluate_all("""nodes=>nodes.map(e=>{
            const r=e.getBoundingClientRect();
            return [e.textContent.trim(),r.width,r.height];
        })""")
        assert sizes and all(w>=43.99 and h>=43.99 for _,w,h in sizes),(width,sizes)
        assert page.evaluate('document.documentElement.scrollWidth<=innerWidth'),width
        for rail in root.locator('.g8welcomeactions,.gccV9CareerChoice .g8actions,.g8guidefooter>nav,.gccUtilityMenu[open]>div,.g8careernav').all():
            assert rail.evaluate("""rail=>{
                const bounds=[...rail.querySelectorAll('.gccShellControl')].map(e=>e.getBoundingClientRect());
                return bounds.every((a,i)=>bounds.slice(i+1).every(b=>
                    Math.max(a.left-b.right,b.left-a.right,a.top-b.bottom,b.top-a.bottom)>=7.99));
            }"""),(width,rail)

    def restored(control,offset):
        assert control.evaluate("""e=>e===document.activeElement&&e.matches(':focus-visible')&&
            getComputedStyle(e).outlineWidth==='3px'&&getComputedStyle(e).outlineColor==='rgb(241, 192, 107)'"""),(
            control.evaluate("e=>[e===document.activeElement,e.matches(':focus-visible'),getComputedStyle(e).outline]"))
        assert abs(page.evaluate('scrollY')-offset)<=1

    def key_activate(control):
        control.focus()
        offset=page.evaluate('scrollY')
        page.keyboard.press('Enter')
        return offset
    hud=page.locator('#g8hud')
    assert hud.get_attribute('data-v9-shell')=='react-root'
    page.evaluate("""() => {
        window.hudHomeButton=document.querySelector('#g8hud .g8brand');
        window.hudMenuSummary=document.querySelector('#g8hud .gccUtilityMenu summary');
        const patch=GCC8.patch;
        GCC8.patch=(target,...args)=>{
            if(target===document.querySelector('#g8hud'))throw Error('Legacy patch used on React HUD');
            return patch(target,...args);
        };
    }""")
    assert hud.locator('.g8hudclub').count()==1
    assert hud.locator('nav[aria-label="Game menu"] .gccMenuItem').count()==5
    assert hud.locator('.g8brand[data-action=home]').count()==1
    print('PASS React-rendered HUD, home action and five utility destinations',flush=True)

    for width in (320,390,768,1024,1280,1440):
        page.set_viewport_size({'width':width,'height':850})
        assert page.evaluate('document.documentElement.scrollWidth<=innerWidth'),width
        assert hud.evaluate('e=>e.scrollWidth<=e.clientWidth+1'),width
        assert hud.locator('.g8hudclub').count()==1,width
    print('PASS HUD and document geometry at six viewport widths',flush=True)

    menu=hud.locator('.gccUtilityMenu')
    menu.locator('summary').click()
    menu.get_by_role('button',name='Profile',exact=True).click()
    assert page.locator('#g8dialog[open]').count()==1
    assert page.locator('#g8dialog').get_by_role('heading',name='Profile').count()==1
    page.locator('#g8dialog .g8dialogclose').click()
    assert page.evaluate("document.activeElement.matches('.gccUtilityMenu > summary')")
    page.evaluate("window.dialogHeading=document.querySelector('#g8dialogTitle')")
    menu.locator('summary').click()
    menu.get_by_role('button',name='How to play',exact=True).click()
    assert page.evaluate("window.dialogHeading===document.querySelector('#g8dialogTitle')")
    assert page.locator('#g8dialogTitle').inner_text().lower() == 'how to play'
    page.keyboard.press('Escape')
    assert page.evaluate("document.activeElement.matches('.gccUtilityMenu > summary')")
    print('PASS React menu dispatch, profile dialog and keyboard focus restoration',flush=True)

    page.locator('#g8stage [data-action=play]').first.click()
    page.get_by_role('button',name='Reveal the eight clubs',exact=True).click()
    for action in ('revealAll','clubs'):
        page.evaluate("a=>GCC8.dispatch(a,[])",action)
    summary=menu.locator('summary')
    for width in widths:
        page.set_viewport_size({'width':width,'height':850})
        club=stage.locator('[data-action=club]').last
        club.scroll_into_view_if_needed()
        pressed=club.get_attribute('aria-pressed')
        selected_before=page.evaluate('GCC8.G.state.selectedClub')
        assert club.get_attribute('aria-haspopup')=='dialog'
        assert club.get_attribute('aria-expanded')=='false'
        offset=key_activate(club)
        assert dialog.is_visible() and club.get_attribute('aria-expanded')=='true'
        assert club.get_attribute('aria-pressed')==pressed
        assert page.evaluate('GCC8.G.state.selectedClub')==selected_before
        audit_controls(dialog,width)
        page.keyboard.press('Escape')
        assert not dialog.is_visible() and club.get_attribute('aria-expanded')=='false'
        assert club.get_attribute('aria-pressed')==pressed
        restored(club,offset)

        offset=key_activate(summary)
        assert menu.get_attribute('open') is not None
        audit_controls(hud,width)
        page.keyboard.press('Escape')
        assert menu.get_attribute('open') is None
        restored(summary,offset)
        offset=key_activate(summary)
        menu.get_by_role('button',name='How to play',exact=True).press('Enter')
        assert dialog.is_visible()
        audit_controls(dialog,width)
        current=dialog.locator('.gccGuideNav[aria-current=page]')
        assert current.count()==1 and current.is_disabled()
        close=dialog.get_by_role('button',name='Close How to play')
        close.focus()
        assert close.evaluate("""e=>e.matches(':focus-visible')&&
            getComputedStyle(e).outlineWidth==='3px'&&getComputedStyle(e).outlineColor==='rgb(241, 192, 107)'""")
        page.keyboard.press('Escape')
        assert not dialog.is_visible()
        restored(summary,offset)
        print('PASS shell menu and club return focus at',width,flush=True)

    stage.locator('[data-action=club]').first.click()
    dialog.get_by_role('button',name='Select club',exact=True).press('Enter')
    assert hud.locator('.g8hudclub strong').count()==1
    selected=hud.locator('.g8hudclub strong').inner_text()
    assert selected
    assert hud.locator('.g8hudclub small').inner_text().startswith('2008')
    assert hud.get_attribute('data-v9-shell')=='react-root'
    assert page.evaluate("""() => window.hudHomeButton===document.querySelector('#g8hud .g8brand')
        && window.hudMenuSummary===document.querySelector('#g8hud .gccUtilityMenu summary')""")
    print('PASS React HUD tracks selected club and foundation status',flush=True)

    def go(action,*args):
        assert page.evaluate('([a,args])=>GCC8.dispatch(a,args)',[action,list(args)]),(action,page.locator('#g8feedback').text_content())
    go('signingSkip')
    go('draftDraw')
    go('revealAll')
    go('beginDraft')
    assert page.locator('#g8stage [data-v9-draft=react]').count()==1
    for _ in range(15):
        page.evaluate("()=>GCC8.dispatch('skipPick',[])")
        page.locator('#g8stage [data-action=draftPlayer]:enabled').first.click()
    page.evaluate("()=>GCC8.dispatch('team',[])")
    available=page.locator('#g8stage [data-action=select]:enabled')
    keeper_index=available.evaluate_all("bs=>bs.findIndex(b=>GCC8.R.isKeeper(GCC8.G.byId(JSON.parse(b.dataset.args)[0])))")
    available.nth(max(0,keeper_index)).click()
    for _ in range(10):
        page.locator('#g8stage [data-action=select]:enabled').first.click()
    page.evaluate("()=>GCC8.dispatch('lodge',[])")
    season_nav=hud.locator('nav[aria-label="Season navigation"]')
    assert season_nav.count()==1
    assert season_nav.locator('[aria-current=page]').inner_text()=='Matchday'
    assert season_nav.locator('[data-action=careerSection]').count()==5
    season_nav.get_by_role('button',name='Ladder',exact=True).click()
    assert season_nav.locator('[aria-current=page]').inner_text()=='Ladder'
    print('PASS React season navigation follows game state and existing dispatcher',flush=True)

    for width in (320,390,768,1024,1280,1440):
        page.set_viewport_size({'width':width,'height':850})
        assert page.evaluate('document.documentElement.scrollWidth<=innerWidth'),width
        assert hud.evaluate('e=>e.scrollWidth<=e.clientWidth+1'),width
        if width in widths:audit_controls(hud,width)
        assert season_nav.evaluate("""e=>{
            const origin=[window.scrollX,window.scrollY];
            const max=e.scrollWidth-e.clientWidth;
            e.scrollLeft=0;
            if(max>1)e.scrollLeft=max;
            const last=e.lastElementChild.getBoundingClientRect(), box=e.getBoundingClientRect();
            return last.left>=box.left-1 && last.right<=box.right+1 &&
                (max<=1 || e.scrollLeft>0) && window.scrollX===origin[0] && window.scrollY===origin[1];
        }"""),width
        assert season_nav.locator('button').evaluate_all('ns=>ns.every(n=>n.getBoundingClientRect().height>=44&&n.scrollWidth<=n.clientWidth+1)'),width
    print('PASS live season HUD and navigation at six viewport widths',flush=True)

    # Route changes must reveal the selected tab without a user click scrolling it first.
    page.set_viewport_size({'width':390,'height':844})
    for key in ('stats','matchday','fixtures','ladder'):
        go('careerSection',key)
        active=season_nav.locator('[aria-current=page]')
        assert active.count()==1,key
        assert active.evaluate("""e=>{const n=e.closest('nav'),a=e.getBoundingClientRect(),b=n.getBoundingClientRect();return a.left>=b.left-1&&a.right<=b.right+1}"""),key
    print('PASS active career route revealed at 390px',flush=True)
    heading=page.locator('#g8stage h1:visible,#g8stage h2:visible').first
    assert heading.count()==1
    page.evaluate('document.fonts.ready')
    font=heading.evaluate('e=>getComputedStyle(e).fontFamily')
    assert any(name in font.lower() for name in ('barlow condensed','inter','system-ui','oswald','roboto condensed','arial','sans-serif')),font
    print('PASS stage heading font stack:',font,flush=True)
    page.evaluate("()=>window.dispatchEvent(new Event('gcc-save-status'))")
    assert hud.locator('.g8hudclub').count()==1
    assert page.locator('#g8stage [data-v9-draft=react]').count()==0
    print('PASS asynchronous save-status refresh leaves active season view intact',flush=True)
    go('home')
    start=stage.get_by_role('button',name='Start new career',exact=False)
    assert stage.get_by_role('button',name='Continue career',exact=False).is_visible()
    for width in widths:
        page.set_viewport_size({'width':width,'height':850})
        audit_controls(stage,width)
        offset=key_activate(start)
        assert dialog.locator('[data-v9-career-choice]').is_visible()
        assert start.get_attribute('aria-expanded')=='true'
        audit_controls(dialog,width)
        dialog.get_by_role('button',name='Keep career',exact=True).press('Enter')
        assert not dialog.is_visible() and start.get_attribute('aria-expanded')=='false'
        restored(start,offset)
        print('PASS restart cancellation and title geometry at',width,flush=True)
    assert not errors,errors
    browser.close()

import json
from pathlib import Path
from playwright.sync_api import sync_playwright
from captaincy_layer_v116 import temporary_release_server

build = Path('qa/candidates/v116-authenticity-candidate.html').read_bytes()
fixtures = Path('qa/results/v117-checkpoints')
with temporary_release_server(build) as url, sync_playwright() as pw:
    browser = pw.chromium.launch()
    for width in (320,390,1150):
        for scene in ('draft','xi'):
            ctx = browser.new_context(viewport={'width': width, 'height': 900})
            page = ctx.new_page()
            errors = []
            page.on('pageerror', lambda error: errors.append(str(error)))
            page.goto(url)
            page.evaluate("(raw) => localStorage.setItem('gcc_dynasty_v8',raw)", (fixtures / f'{scene}.json').read_text())
            page.reload()
            page.get_by_role('button', name='Continue career').click()
            if scene == 'draft':
                turn = page.get_by_role('region', name='Current draft turn')
                turn.wait_for()
                assert turn.evaluate("""el => {
                    const s=getComputedStyle(el);
                    return getComputedStyle(el,'::after').content==='none'
                        && s.backgroundImage==='none' && s.clipPath==='none';
                }"""), width
                player = page.locator('#g8pool [data-action=inspect]:visible').first
                player.click()
                dialog = page.locator('#g8dialog[open]')
                dialog.wait_for()
                assert dialog.locator('.g8skillgrid:visible').count()>0
                assert dialog.locator('.g8scoutoutlook:visible').count()==1
                dialog.get_by_role('button',name='Attributes',exact=True).click()
                grid = dialog.locator('.g8scoutcategories:visible')
                grid.wait_for()
                assert grid.locator('.g8skillcategory:visible').count()>=3
                measurements = grid.evaluate("""el => {
                    const box=el.getBoundingClientRect();
                    return {width:box.width, scroll:el.scrollWidth, right:box.right,
                        cols:getComputedStyle(el).gridTemplateColumns};
                }""")
                assert measurements['scroll']<=measurements['width']+2, (width,measurements)
                print(f'{width}px attributes: {measurements}',flush=True)
            else:
                page.get_by_role('button',name='Review XI',exact=True).click()
                page.get_by_role('heading',name='Name your XI').wait_for()
                assert page.get_by_role('region',name='XI selection progress and confirmation').is_visible()
            assert page.evaluate('document.documentElement.scrollWidth<=innerWidth'), (width,scene)
            assert not errors,errors
            print(f'PASS {scene} at {width}px',flush=True)
            ctx.close()

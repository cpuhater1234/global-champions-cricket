"""Independent React scorebook and real guide interaction checks, on the exact build."""
import argparse, hashlib, json
from pathlib import Path
from playwright.sync_api import sync_playwright
from check_responsive_layout import resize_viewport

parser = argparse.ArgumentParser()
parser.add_argument('playable', type=Path)
parser.add_argument('--sha256', required=True)
parser.add_argument('--browser', choices=('chromium','firefox','webkit'), default='chromium')
parser.add_argument('--executable')
parser.add_argument('--evidence', type=Path, required=True)
args = parser.parse_args()
assert hashlib.sha256(args.playable.read_bytes()).hexdigest() == args.sha256.lower()
args.evidence.mkdir(parents=True, exist_ok=True)
html = args.playable.read_text()
widths = (320,390,480,481,768,1440)
failures = []
with sync_playwright() as w:
    browser = getattr(w,args.browser).launch(executable_path=args.executable)
    def page():
        p = browser.new_page(viewport={'width':1440,'height':850}, reduced_motion='reduce')
        p.set_default_timeout(5000)
        p.on('pageerror', lambda e: failures.append(str(e)))
        p.set_content(html, wait_until='domcontentloaded')
        p.wait_for_function('GCC8.read.storageReady()===true')
        p.evaluate('document.fonts.ready')
        return p
    p = page()
    try:
        p.evaluate('''() => {
            const dialog=document.getElementById('g8dialog');
            dialog.dataset.prompt='scorecard'; dialog.dataset.layout='detail';
            const clubs=[{name:'Melbourne Stars',abbr:'MEL',c:'#235b36'},{name:'Yorkshire',abbr:'YOR',c:'#315b91'}];
            const innings=clubs.map((club,i)=>({club,ink:'#fff',display:{score:'165/4',overs:'20.0'},extras:12,
                batting:[{player:{name:'Test batter'},dismissal:'not out',runs:80,balls:60,fours:8,sixes:2}],
                dnb:i?[]:['A very long player name','Muttiah Muralitharan','UnbrokenLongFixturePlayerName'],
                bowling:[{player:{name:'Test bowler'},overs:'4.0',runs:20,wickets:2,balls:24}],
                opposition:clubs[1-i].name,fall:[{wicket:1,runs:30,overs:'4.1'}]}));
            GCCV9.renderDialog(document.getElementById('g8dialogContent'),{title:'Match scorecard',body:{kind:'scorebook',innings,tieBreak:{}}});
            dialog.showModal();
        }''')
        for width in widths:
            resize_viewport(p, {'width':width,'height':850})
            rows=p.locator('#g8dialog .gcc-extras').evaluate_all('''(rows,narrow)=>rows.map(row=>{
                const inspect=e=>{if(!e)return null;const r=e.getBoundingClientRect(),s=getComputedStyle(e);return {top:r.top,bottom:r.bottom,left:r.left,right:r.right,width:r.width,height:r.height,scrollWidth:e.scrollWidth,clientWidth:e.clientWidth,display:s.display,whiteSpace:s.whiteSpace,overflowWrap:s.overflowWrap,padding:s.padding,flexDirection:s.flexDirection,text:e.textContent}};
                const box=inspect(row),total=inspect(row.querySelector('.gcc-extras-total')),unused=inspect(row.querySelector('.gcc-extras-dnb'));
                return {box,total,unused,pass:!!total&&box.scrollWidth<=box.clientWidth+1&&total.whiteSpace==='nowrap'&&(!unused||(narrow?unused.top>=total.bottom:unused.left>total.right))};
            })''',width<=480)
            ok=len(rows)==2 and all(r['pass'] for r in rows)
            print('SCOREBOOK_EDGE',width,json.dumps(rows,ensure_ascii=True),flush=True)
            if not ok:
                failures.append(f'Scorebook extras at {width}px')
                p.screenshot(path=str(args.evidence/f'scorebook-{width}.png'))
    except Exception as exc:
        failures.append(f'Scorebook fixture: {exc}')
    finally:
        p.close()
    p=page()
    try:
        menu=p.locator('nav[aria-label="Game menu"]')
        menu.locator('summary').click()
        menu.get_by_role('button',name='How to play',exact=True).click()
        guide=p.locator('[data-v9-dialog-body="how"]')
        assert guide.locator('details').count()==3
        for width in widths:
            resize_viewport(p, {'width':width,'height':850})
        for item in guide.locator('details').all():
            summary=item.locator('summary')
            card=item.locator('.g8guidecard').first
            summary.scroll_into_view_if_needed()
            summary.click()
            card.wait_for(state='visible')
            assert item.evaluate('e=>e.open') and summary.evaluate('e=>e===document.activeElement')
            summary.press('Enter')
            card.wait_for(state='hidden')
            assert not item.evaluate('e=>e.open')
            summary.press('Space')
            card.wait_for(state='visible')
            assert item.evaluate('e=>e.open')
            print('GUIDE_EDGE',summary.text_content(),flush=True)
        p.keyboard.press('Escape')
        assert not p.locator('#g8dialog').evaluate('e=>e.open')
    except Exception as exc:
        failures.append(f'Guide interaction: {exc}')
        p.screenshot(path=str(args.evidence/'guide-failure.png'))
    finally:
        p.close()
        browser.close()
assert not failures, failures
print('PASS independent scorebook and guide checks',flush=True)

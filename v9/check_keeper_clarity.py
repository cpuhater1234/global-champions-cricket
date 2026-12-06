"""Verify the actual match selection rules and emergency keeper messaging."""
import argparse, hashlib, json
from pathlib import Path
from playwright.sync_api import sync_playwright

parser=argparse.ArgumentParser()
parser.add_argument('playable',type=Path)
parser.add_argument('--sha256',required=True)
parser.add_argument('--browser',choices=('chromium','firefox','webkit'),required=True)
parser.add_argument('--executable')
parser.add_argument('--evidence',type=Path,required=True)
args=parser.parse_args()
assert hashlib.sha256(args.playable.read_bytes()).hexdigest()==args.sha256
args.evidence.mkdir(exist_ok=True,parents=True)
rows=[]
with sync_playwright() as w:
    b=getattr(w,args.browser).launch(executable_path=args.executable)
    for specialist in (False,True):
        p=b.new_page(viewport={'width':390,'height':900},reduced_motion='reduce')
        p.set_default_timeout(8000)
        errors=[]
        p.on('pageerror',lambda e:errors.append(str(e)))
        p.set_content(args.playable.read_text(),wait_until='domcontentloaded')
        p.wait_for_function('GCC8.read.storageReady()===true')
        p.evaluate('document.fonts.ready')
        def go(action,*values):
            assert p.evaluate('([a,args])=>GCC8.dispatch(a,args)',[action,list(values)]),action
        go('play');go('world');go('revealAll');go('clubs')
        p.locator('#g8stage [data-action=club]').first.click()
        go('confirmClub');go('signingSkip');go('draftDraw');go('revealAll');go('beginDraft')
        for i in range(15):
            go('skipPick')
            available=p.locator('#g8stage [data-action=draftPlayer]:enabled')
            idx=available.evaluate_all('(bs,want)=>bs.findIndex(b=>GCC8.R.isKeeper(GCC8.G.byId(JSON.parse(b.dataset.args)[0]))===want)',specialist and i==0)
            assert idx>=0,(specialist,i)
            go('draftPlayer',available.nth(idx).evaluate('b=>JSON.parse(b.dataset.args)[0]'))
            if p.locator('#g8dialog[open]').count():p.keyboard.press('Escape')
        go('team')
        assert p.evaluate('GCC8.roster().filter(GCC8.R.isKeeper).length')==int(specialist)
        for i in range(11):
            available=p.locator('#g8stage [data-action=select]:enabled')
            idx=available.evaluate_all('bs=>bs.findIndex(b=>!GCC8.R.isKeeper(GCC8.G.byId(JSON.parse(b.dataset.args)[0])))')
            assert idx>=0,(specialist,i)
            go('select',available.nth(idx).evaluate('b=>JSON.parse(b.dataset.args)[0]'))
        if specialist:
            assert p.evaluate('GCC8.read.xiProblem()')=='Select a recognised wicketkeeper before the next match.'
            ids=p.evaluate('GCC8.G.state.xi.slice()')
            keeper=p.evaluate('GCC8.roster().find(GCC8.R.isKeeper).id')
            p.evaluate('(id)=>GCC8.G.toggleXI(id)',ids[-1])
            go('select',keeper)
            print('PASS specialist required when available',flush=True)
        assert not p.evaluate('GCC8.read.xiProblem()')
        expected=p.evaluate("()=>{const xi=GCC8.G.state.xi.map(GCC8.G.byId);const q=xi.slice().sort((a,b)=>(b.keeping||0)-(a.keeping||0))[0];return 'Emergency keeper: '+q.name+' (keeping '+Number(q.keeping||0)+'). No specialist in squad.'}")
        go('lodge')
        root=p.locator('[data-v9-matchday=react]')
        root.wait_for()
        if specialist:
            assert not root.locator('.gccuiXIReady').count()
        else:
            assert root.locator('.gccuiXIReady').inner_text()==expected
        for width in (320,390,600,768,1440):
            p.set_viewport_size({'width':width,'height':900})
            p.wait_for_function('(w)=>innerWidth===w&&matchMedia(`(width: ${w}px)`).matches',arg=width)
            p.evaluate('async()=>{for(let i=0;i<4;i++)await new Promise(requestAnimationFrame)}')
            assert p.evaluate('document.documentElement.scrollWidth<=innerWidth+1')
            if not specialist:
                info=root.locator('.gccuiXIReady')
                assert info.is_visible()
                assert info.evaluate('e=>{const r=e.getBoundingClientRect(),a=e.closest(".gccuiFixtureActions").getBoundingClientRect();return r.width>0&&r.left>=a.left-1&&r.right<=a.right+1&&e.scrollWidth<=e.clientWidth+1}')
            rows.append({'specialist':specialist,'width':width,'message':root.locator('.gccuiFixtureActions').inner_text()})
            p.evaluate('window.scrollTo(0,0)')
            p.screenshot(path=str(args.evidence/f'keeper-{int(specialist)}-{width}.png'),animations='disabled',full_page=True)
            print('PASS keeper clarity',specialist,width,flush=True)
        assert not errors,errors
        p.close()
    b.close()
(args.evidence/'keeper.json').write_text(json.dumps(rows,indent=2))

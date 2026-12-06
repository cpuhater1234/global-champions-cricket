"""Actual draft and trade UI, with an isolated 2009 trade-window fixture."""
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
    p=b.new_page(viewport={'width':1440,'height':900},reduced_motion='reduce')
    p.set_default_timeout(8000)
    errors=[]
    p.on('pageerror',lambda e:errors.append(str(e)))
    p.set_content(args.playable.read_text(),wait_until='domcontentloaded')
    p.wait_for_function('GCC8.read.storageReady()===true')
    def go(action,*values):
        assert p.evaluate('([a,args])=>GCC8.dispatch(a,args)',[action,list(values)]),action
    go('play')
    assert p.evaluate('()=>{const clock=Date.now;try{Date.now=()=>101;return GCC8.dispatch("world",[])}finally{Date.now=clock}}')
    go('revealAll');go('clubs');p.locator('#g8stage [data-action=club]').first.click()
    go('confirmClub');go('signingSkip');go('draftDraw');go('revealAll');go('beginDraft')
    for i in range(15):
        go('skipPick')
        available=p.locator('#g8stage [data-action=draftPlayer]:enabled')
        idx=available.evaluate_all('(bs,want)=>bs.findIndex(b=>GCC8.R.isKeeper(GCC8.G.byId(JSON.parse(b.dataset.args)[0]))===want)',i==0)
        assert idx>=0
        go('draftPlayer',available.nth(idx).evaluate('b=>JSON.parse(b.dataset.args)[0]'))
        if p.locator('#g8dialog[open]').count():p.keyboard.press('Escape')
    go('team');p.evaluate('GCC8.G.selectRecommendedXI()');go('lodge')
    assert p.evaluate('GCC8.roster().filter(GCC8.R.isKeeper).length')==1
    # Advance only the test state's year to open trading; this is not an actual offseason.
    p.evaluate('()=>{GCC8.G.state.year=2009;GCC8.render(false)}')
    cases=p.evaluate("""()=>{const X=GCC8,s=X.G.state,own=s.userClub.abbr,keeper=X.roster().find(X.R.isKeeper),cases=[];for(const [club,ids] of Object.entries(s.teams)){if(club===own)continue;for(const id of ids){const player=X.G.byId(id),deal={club,give:[keeper.id],take:[id],givePicks:[],takePicks:[],mid:true};cases.push({deal,player:player.name,keeper:X.R.isKeeper(player),problem:X.read.packageProblem(deal)})}}return {own,keeper:keeper.name,blocked:cases.find(c=>!c.keeper&&c.problem.includes('retain a recognised wicketkeeper')),valid:cases.find(c=>c.keeper&&!c.problem)}}""")
    assert cases['blocked'] and cases['valid'],cases
    for case in ('blocked','valid'):
        data=cases[case];d=data['deal']
        go('trade',True,d['give'][0])
        p.locator('#g8dialog [data-input=tradeClub]').select_option(d['club'])
        p.locator('#g8dialog [data-input=tradeTarget]').select_option(str(d['take'][0]))
        builder=p.locator('[data-v9-trade-builder=react]')
        for stage,root in [('builder',builder),('review',p.locator('[data-v9-trade-review=react]'))]:
            if stage=='review':builder.locator('[data-action=propose]').click()
            assert root.is_visible()
            warnings=root.locator('.g8decisionwarning')
            assert warnings.count()==(1 if case=='blocked' else 0)
            if case=='blocked':assert warnings.inner_text()==data['problem']
            if stage=='review':
                assert root.locator('[data-action=confirmTrade]').is_disabled()==(case=='blocked')
            for width in (320,390,768,1440):
                p.set_viewport_size({'width':width,'height':900})
                p.wait_for_function('(w)=>innerWidth===w&&matchMedia(`(width: ${w}px)`).matches',arg=width)
                p.evaluate('async()=>{for(let i=0;i<4;i++)await new Promise(requestAnimationFrame)}')
                if case=='blocked':
                    assert warnings.is_visible()
                    assert warnings.evaluate('e=>e.scrollWidth<=e.clientWidth+1')
                p.locator('#g8dialog').evaluate('e=>e.scrollTop=0')
                p.screenshot(path=str(args.evidence/f'{case}-{stage}-{width}.png'),animations='disabled')
                rows.append({'case':case,'stage':stage,'width':width,'warnings':warnings.all_text_contents()})
                print('PASS trade warning and confirmation',case,stage,width,flush=True)
        p.keyboard.press('Escape')
    assert not errors,errors
    b.close()
(args.evidence/'trade.json').write_text(json.dumps({'cases':cases,'rows':rows},indent=2))

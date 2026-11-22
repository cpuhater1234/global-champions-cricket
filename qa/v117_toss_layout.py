from pathlib import Path
from playwright.sync_api import sync_playwright
from captaincy_layer_v116 import temporary_release_server

build=Path('qa/candidates/v116-authenticity-candidate.html').read_bytes()
assert b'gccuiCoinStage' not in build and b'gccuiPreMatchNote' not in build
save=Path('qa/results/v117-checkpoints/xi.json').read_text()
with temporary_release_server(build) as url, sync_playwright() as pw:
    browser=pw.chromium.launch()
    for width in (320,390,1150):
        context=browser.new_context(viewport={'width':width,'height':900},reduced_motion='reduce')
        page=context.new_page()
        errors=[]
        page.on('pageerror',lambda error:errors.append(str(error)))
        def click(name):
            page.get_by_role('button',name=name,exact=True).click(timeout=8000)
        page.goto(url)
        page.evaluate("(raw) => localStorage.setItem('gcc_dynasty_v8',raw)",save)
        page.reload()
        page.get_by_role('button',name='Continue career').click(timeout=12000)
        page.get_by_role('button',name='Match preview',exact=True).wait_for()
        assert page.get_by_text('A new campaign',exact=True).count()==0
        page.evaluate("() => { GCC8.storyPanel = () => ''; GCC8.dispatch('matchday', []); }")
        grid=page.locator('.gccuiMatchGridSingle')
        assert grid.count()==1 and grid.locator('aside').count()==0
        assert grid.evaluate("(e) => Math.abs(e.clientWidth-e.firstElementChild.clientWidth)<=4")
        click('Match preview')
        assert page.get_by_role('heading',name='Captaincy',exact=True).count()==1
        assert page.get_by_text('MATCH VENUE',exact=True).count()==0
        preview_buttons=page.locator('.g8preflightactions').evaluate("""row => {
            const [a,b]=[...row.children].map(btn=>btn.getBoundingClientRect());
            return [a.toJSON(),b.toJSON(),getComputedStyle(row).gridTemplateColumns];
        }""")
        first,second,columns=preview_buttons
        assert abs(first['y']-second['y'])<1 and abs(first['width']-second['width'])<2 and min(first['height'],second['height'])>=43.9, (width,preview_buttons)
        assert page.get_by_role('combobox',name='Opening powerplay · overs 1–4').count()==1
        page.evaluate("() => { GCC.drawToss = () => GCC.state.userClub.abbr; }")
        click('Play the match')
        page.get_by_role('dialog',name='You won the toss').wait_for()
        for a,b in [('Bat','Field')]:
            ra,rb=page.evaluate("""([a,b]) => [a,b].map(name => {
                const button=[...document.querySelectorAll('button')].find(x=>x.offsetWidth && x.textContent.trim()===name);
                return button.getBoundingClientRect().toJSON();
            })""",[a,b])
            assert abs(ra['y']-rb['y'])<1 and abs(ra['width']-rb['width'])<2, (width,ra,rb)
        click('Field')
        panel=page.locator('.gccuiPreMatchPanel')
        panel.wait_for()
        title,actions=panel.evaluate("node => ['.gccuiTossVenue','footer'].map(s => node.querySelector(s).getBoundingClientRect().toJSON())")
        assert 0<=title['x']-panel.bounding_box()['x']<=30, (width,title)
        assert 0<=actions['y']-title['y']-title['height']<35, (width,actions,title)
        assert panel.locator('h1').count()==1
        assert page.locator('.gccuiPreMatch .gccuiHeading').count()==0
        assert panel.bounding_box()['height']<220 and panel.bounding_box()['width']<=620.1, (width,panel.bounding_box())
        assert abs(actions['width']-title['width'])<2, (width,actions,title)
        assert page.evaluate('document.documentElement.scrollWidth<=innerWidth')
        for a,b in [('Start match','Show result')]:
            ra,rb=page.evaluate("""([a,b]) => [a,b].map(name => {
                const button=[...document.querySelectorAll('button')].find(x=>x.offsetWidth && x.textContent.trim()===name);
                return button.getBoundingClientRect().toJSON();
            })""",[a,b])
            assert abs(ra['y']-rb['y'])<1 and abs(ra['width']-rb['width'])<2, (width,ra,rb)
        click('Start match')
        assert page.get_by_text('LIVE',exact=True).count()==0
        assert page.locator('.gcc-moment').bounding_box()['height']<145
        live=page.locator('.gcc-broadcast')
        scoreboard=live.locator('.gccuiLiveScoreboard')
        assert scoreboard.bounding_box()['height']<(245 if width<700 else 215), (width,scoreboard.bounding_box(),scoreboard.evaluate("e=>[...e.children].map(x=>[x.className,x.getBoundingClientRect().height,getComputedStyle(x).padding,getComputedStyle(x).margin])"))
        print(f'Live scoreboard at {width}px: {scoreboard.bounding_box()["height"]:.1f}px',flush=True)
        assert scoreboard.locator('.gccuiLiveSide').count()==2
        assert scoreboard.locator('.gccuiLiveEquation').is_visible()
        toolbar=live.get_by_role('group',name='Playback')
        assert toolbar.get_by_role('button').count()==3
        assert toolbar.bounding_box()['height']<=96, (width,toolbar.bounding_box())
        assert live.locator('[data-key="live-score-status"]').count()==1
        assert page.evaluate('document.documentElement.scrollWidth<=innerWidth')
        assert live.evaluate("""root => {
            const x=s=>root.querySelector(s).getBoundingClientRect().left;
            return Math.abs(x('.gccuiLivePhase')-x('.g8playbackcontrols button'))<2;
        }"""), f'Playback inset at {width}px'
        if width==1150:
            assert scoreboard.evaluate("""root => {
                const [a,b]=root.querySelectorAll('.gccuiLiveSide>div>span');
                const [first,second]=root.querySelectorAll('.gccuiLiveSide>header>.g8badge');
                const box=e=>e.getBoundingClientRect();
                return Math.abs(box(a).top-box(b).top)<1 &&
                    [first,second].every(e=>Math.abs(box(e).width-box(e).height)<1 && box(e).width<=39);
            }"""), 'Score captions and desktop badges'
            assert live.locator('.gcc-currentover').evaluate("(e) => e.getBoundingClientRect().bottom<=722")
        click('Skip to result')
        page.get_by_role('heading',name='Match result').wait_for()
        assert not errors,errors
        print(f'PASS toss selection, compact toss result, live card and result at {width}px',flush=True)
        context.close()

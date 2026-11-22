import hashlib
from pathlib import Path
from playwright.sync_api import sync_playwright
from captaincy_layer_v116 import temporary_release_server
build=Path('qa/candidates/v116-authenticity-candidate.html').read_bytes()
assert hashlib.sha256(build).hexdigest()=='5367b4620e8d691fdd47b2960f2d544be3c5b1f2193e85a4a9fd95f3296488d3'
raw=Path('qa/results/v117-checkpoints/xi.json').read_text()
with temporary_release_server(build) as url, sync_playwright() as pw:
    browser=pw.chromium.launch()
    context=browser.new_context(viewport={'width':1150,'height':844},reduced_motion='reduce')
    page=context.new_page()
    errors=[]
    page.on('pageerror',lambda error:errors.append(str(error)))
    def button(name):
        return page.get_by_role('button',name=name,exact=True)
    def resume():
        page.get_by_role('button',name='Continue career').click()
        button('Match preview').wait_for()
    page.goto(url)
    page.evaluate("(raw) => localStorage.setItem('gcc_dynasty_v8',raw)",raw)
    page.reload()
    resume()
    button('Match preview').click()
    page.evaluate("() => { GCC.drawToss = () => GCC.state.userClub.abbr; }")
    button('Play the match').click()
    button('Field').wait_for()
    before=page.evaluate("() => ({round:GCC.state.round,toss:GCC.state.pendingToss.winner})")
    assert before['round']==0
    assert page.evaluate("async () => await GCC8_ENGINE_READ.flushSave()")
    page.reload()
    resume()
    assert page.evaluate("() => GCC.state.pendingToss.winner")==before['toss']
    button('Match preview').click()
    button('Play the match').click()
    button('Field').click()
    assert page.evaluate("() => GCC.state.results.at(-1).toss.decision === 'bowl'")
    button('Start match').click()
    button('Skip to result').click()
    page.get_by_role('heading',name='Match result',exact=True).wait_for()
    if button('Name the side').count():
        button('Name the side').click()
    identity="""() => {const s=GCC.state;return [s.year,s.round,s.userClub.abbr,s.xi,s.battingOrder,s.results.map(r=>[r.round,r.toss,r.winner.abbr,r.scorecard.innings.map(i=>i.total)]),s.dynasty.v8Stories??null];}"""
    saved=page.evaluate(identity)
    assert saved[1]==1 and len(saved[5])==1
    assert page.evaluate("async () => await GCC8_ENGINE_READ.flushSave()")
    page.reload()
    page.get_by_role('button',name='Continue career').click()
    page.wait_for_function("() => GCC8.ui.view !== 'home'")
    assert page.evaluate(identity)==saved
    assert not errors,errors
    print('PASS pending toss survived reload, Field set innings order, match and career survived reload')

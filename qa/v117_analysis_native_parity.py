"""Verify real generated team-analysis screens, not just static mockups."""
import hashlib
import json
from pathlib import Path
from playwright.sync_api import sync_playwright

root = Path("qa/results/cascade")
raw = (root / "baseline/checkpoint-2009.json").read_text()
files = [Path("PLAY_v117.html"), Path("PLAY_v117.html"), root / "PLAY_css_candidate.html"]
def call(page, action, *args):
    result = page.evaluate("([action,args])=>({ok:GCC8.dispatch(action,args),feedback:document.querySelector('#g8feedback')?.textContent})", [action, list(args)])
    assert result["ok"], (action, result)
def prepare(page):
    for action in ("continue","offseason","cpuMarket","annualDraw","revealAll","annualDraft"):
        call(page, action)
    for _ in range(30):
        if not page.evaluate("GCC8.G.state.dynasty.offseason?.phase==='draft'"): break
        call(page,"skipPick")
        if not page.evaluate("GCC8.G.state.dynasty.offseason?.phase==='draft'"): break
        player = page.evaluate("""()=>{const rs=GCC8.roster(),pool=GCC8.pool(true);return (pool.find(p=>p.keeping>=65&&!rs.some(q=>q.keeping>=65))||pool.find(p=>p.maxOvers>=4&&rs.filter(q=>q.maxOvers>=4).length<6)||pool[0])?.id;}""")
        assert player is not None
        call(page,"draftPlayer",player)
    call(page,"lodgeList")
    call(page,"annualTeam")
    ids = page.evaluate("""()=>{const rs=GCC8.roster().filter(p=>GCC8.G.state.dynasty.injuries?.[p.id]?.status!=='OUT'),best=GCC8.G.bestXI(rs),keeper=rs.find(p=>p.keeping>=65);if(keeper&&!best.some(p=>p.keeping>=65))best[best.map((p,i)=>({p,i})).sort((a,b)=>a.p.overall-b.p.overall)[0].i]=keeper;return best.map(p=>p.id);}""")
    assert len(ids)==11
    call(page,"clearXI")
    for player in ids: call(page,"select",player)
    call(page,"teamPane","xi")
    call(page,"teamAnalysis")
    assert page.locator("#g8dialog[open] .gccTeamAnalysis").count()==1
    assert page.locator("#g8dialog[open] .gccAnalysisSection .gccAnalysisRow").count()==3
    assert page.locator("#g8dialog[open] .gccAnalysisRow[data-matchup]").count()>=3
snapshot = """async()=>{await document.fonts.ready;for(const a of document.getAnimations()){a.pause();a.currentTime=0;}const dialog=document.querySelector('#g8dialog[open]');const elements=[dialog,...dialog.querySelectorAll('*')];return {rows:dialog.querySelectorAll('.gccAnalysisRow').length,xi:GCC8.G.state.xi.slice(),markup:dialog.innerHTML,geometry:elements.map(e=>{const r=e.getBoundingClientRect(),s=getComputedStyle(e);return [r.x,r.y,r.width,r.height,e.scrollWidth,e.scrollHeight,Array.from(s).sort().map(p=>[p,s.getPropertyValue(p)])];})};}"""
report=[]
with sync_playwright() as pw:
    browser=pw.chromium.launch(args=["--disable-gpu","--force-color-profile=srgb","--disable-lcd-text"])
    pages=[]
    errors=[]
    for file in files:
        page=browser.new_page(viewport={"width":1440,"height":900},reduced_motion="reduce",device_scale_factor=1)
        page.on("pageerror",lambda e:errors.append(str(e)))
        def serve_game(body):
            def handle(route):
                if route.request.url=="https://gcc.test/play.html":
                    route.fulfill(body=body,content_type="text/html; charset=utf-8")
                else:
                    route.abort()
            return handle
        page.route("**/*",serve_game(file.read_bytes()))
        page.add_init_script("Date.now=()=>1794484800000;let seed=101;Math.random=()=>{seed=(Math.imul(1664525,seed)+1013904223)>>>0;return seed/4294967296;};localStorage.setItem('gcc_dynasty_v8',"+json.dumps(raw)+");")
        page.goto("https://gcc.test/play.html")
        page.wait_for_function("!!window.GCC8?.dispatch")
        prepare(page)
        pages.append(page)
    for width in (320,390,768,1024,1440):
        for page in pages:
            page.set_viewport_size({"width":width,"height":900})
            page.evaluate("()=>{scrollTo(0,0);for(const e of document.querySelectorAll('#g8dialog,#g8dialog *')){e.scrollTop=0;e.scrollLeft=0;}}")
        for page in pages:
            page.evaluate("""async()=>{await document.fonts.ready;await Promise.all([...document.images].map(i=>i.decode().catch(()=>{})));for(const a of document.getAnimations()){a.pause();a.currentTime=0;}await new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(r)));}""")
            page.locator("#g8dialog").screenshot(animations="disabled",caret="hide")
        first, control, second = [page.evaluate(snapshot) for page in pages]
        pixels = [hashlib.sha256(page.locator("#g8dialog").screenshot(animations="disabled",caret="hide")).hexdigest() for page in pages]
        result={"width":width,"rows":first["rows"],"baselineControl":first==control,"baselinePixelControl":pixels[0]==pixels[1],"exactComputedStylesGeometryAndMarkup":first==second,"pixelExact":pixels[0]==pixels[2]}
        report.append(result)
        (root/"analysis-native.json").write_text(json.dumps({"checks":report,"errors":errors},indent=2)+"\n")
        if first!=control or first!=second or not pixels[0]==pixels[1]==pixels[2]:
            for label,page in zip(("baseline","control","candidate"),pages):
                page.screenshot(path=str(root/f"analysis-{width}-{label}.png"),animations="disabled",caret="hide")
            raise AssertionError(result)
    assert not errors, errors
    browser.close()

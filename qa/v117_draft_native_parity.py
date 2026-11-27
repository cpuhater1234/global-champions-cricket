"""Real foundation draft journey and pixel/computed-style parity."""
import hashlib,json
from pathlib import Path
from playwright.sync_api import sync_playwright
root=Path("qa/results/cascade")
def call(p,action,*args):
    r=p.evaluate("([a,b])=>({ok:GCC8.dispatch(a,b),feedback:document.querySelector('#g8feedback')?.textContent,view:GCC8.ui.view})",[action,list(args)])
    assert r["ok"],(action,r)
def prepare(p):
    for a in ("play","world"): call(p,a)
    for _ in range(8): call(p,"revealClub")
    if p.evaluate("GCC8.ui.view")=="leagueDraw": call(p,"clubs")
    call(p,"club",0);call(p,"confirmClub")
    for a in ("signingSkip","draftDraw","revealAll","beginDraft","skipPick"): call(p,a)
    assert p.evaluate("GCC8.ui.view")=="draft",p.evaluate("GCC8.ui.view")
    for selector in (".gccuiDraftGrid", ".gccuiCompanion", "#g8pool", '[aria-label="Current draft turn"]'):
        assert p.locator(selector).count()==1,(selector,p.evaluate("GCC8.ui.view"))
    assert p.evaluate("GCC8.draftCurrent(false)?.club.abbr===GCC8.G.state.userClub.abbr"),"Expected genuine user draft turn"
snap="""async()=>{await document.fonts.ready;for(const a of document.getAnimations()){a.pause();a.currentTime=0;}const els=[...document.querySelectorAll('#g8app,#g8app *,#g8dialog,#g8dialog *')];const values=els.map(e=>{const r=e.getBoundingClientRect();const s=[null,'::before','::after'].map(p=>{const c=getComputedStyle(e,p);return Array.from(c).map(k=>[k,c.getPropertyValue(k)]);});return [e.tagName,e.id,r.x,r.y,r.width,r.height,e.scrollWidth,e.scrollHeight,s]});const hash=await crypto.subtle.digest('SHA-256',new TextEncoder().encode(JSON.stringify(values)));return {n:els.length,sha:Array.from(new Uint8Array(hash),b=>b.toString(16).padStart(2,'0')).join(''),picks:GCC8.G.state.pickIndex,roster:GCC8.roster().map(p=>p.id),view:GCC8.ui.view};}"""
report=[];errors=[]
with sync_playwright() as pw:
    b=pw.chromium.launch()
    pages=[]
    for f in (Path("PLAY_v117.html"),root/"PLAY_css_candidate.html"):
        p=b.new_page(viewport={"width":1440,"height":900},reduced_motion="reduce",device_scale_factor=1)
        p.on("pageerror",lambda e:errors.append(str(e)))
        p.route("http**",lambda r:r.abort())
        p.add_init_script("Date.now=()=>1794484800000;let seed=101;Math.random=()=>{seed=(Math.imul(1664525,seed)+1013904223)>>>0;return seed/4294967296;};")
        p.goto(f.resolve().as_uri());p.wait_for_function("!!window.GCC8?.dispatch");prepare(p);pages.append(p)
    for stage in ("initial","selected","inspect"):
        if stage=="selected":
            for p in pages:
                call(p,"draftPlayer",p.evaluate("GCC8.pool()[0].id"));call(p,"skipPick")
        if stage=="inspect":
            for p in pages:
                call(p,"inspect",p.evaluate("GCC8.pool()[0].id"))
                assert p.locator("#g8dialog[open]").count()==1,"Player inspection must actually open"
        for width in (320,390,768,1024,1440):
            for p in pages:
                p.set_viewport_size({"width":width,"height":900})
                p.evaluate("()=>{scrollTo(0,0);for(const e of document.querySelectorAll('#g8app *,#g8dialog,#g8dialog *')){e.scrollTop=0;e.scrollLeft=0;}}")
            a,c=[p.evaluate(snap) for p in pages]
            pixels=[hashlib.sha256(p.screenshot(animations="disabled",caret="hide")).hexdigest() for p in pages]
            row={"stage":stage,"width":width,"styleGeometryAndRoster":a==c,"pixelExact":pixels[0]==pixels[1],"elements":a["n"]}
            report.append(row);print(row,flush=True)
            (root/"draft-native.json").write_text(json.dumps({"checks":report,"errors":errors},indent=2)+"\n")
            if not (a==c and pixels[0]==pixels[1]):
                for label,p in zip(("baseline","candidate"),pages):p.screenshot(path=str(root/f"draft-{stage}-{width}-{label}.png"),animations="disabled",caret="hide")
                raise AssertionError((row,a,c))
    assert not errors,errors
    b.close()

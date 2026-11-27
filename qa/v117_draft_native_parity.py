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
# Hash each element independently; retain exact property values on demand.
snap="""async()=>{await document.fonts.ready;for(const a of document.getAnimations()){a.pause();a.currentTime=0;}const els=[...document.querySelectorAll('#g8app,#g8app *,#g8dialog,#g8dialog *')];const row=e=>{const r=e.getBoundingClientRect();const s=[null,'::before','::after'].map(p=>{const c=getComputedStyle(e,p);return Array.from(c).sort().map(k=>[k,c.getPropertyValue(k)]);});return [e.tagName,e.id,e.getAttribute('class'),r.x,r.y,r.width,r.height,e.scrollWidth,e.scrollHeight,s]};window.__qaDraftRows=els.map(row);const hash=async v=>Array.from(new Uint8Array(await crypto.subtle.digest('SHA-256',new TextEncoder().encode(JSON.stringify(v)))),b=>b.toString(16).padStart(2,'0')).join('');const hashes=await Promise.all(window.__qaDraftRows.map(hash));return {n:els.length,hashes,picks:GCC8.G.state.pickIndex,roster:GCC8.roster().map(p=>p.id),view:GCC8.ui.view};}"""
def explain(p,q,a,c):
    diffs=[]
    indices=[i for i,(x,y) in enumerate(zip(a["hashes"],c["hashes"])) if x!=y]
    for i in indices[:12]:
        x,y=[page.evaluate("(i)=>window.__qaDraftRows[i]",i) for page in (p,q)]
        differences=[]
        for n,(v,w) in enumerate(zip(x[:-1],y[:-1])):
            if v!=w: differences.append({"field":("tag","id","class","x","y","width","height","scrollWidth","scrollHeight")[n],"before":v,"after":w})
        for pseudo,ls,rs in zip(("element","before","after"),x[-1],y[-1]):
            ld,rd=dict(ls),dict(rs)
            for key in sorted(ld.keys()|rd.keys()):
                if ld.get(key)!=rd.get(key):
                    differences.append({"pseudo":pseudo,"property":key,"before":ld.get(key),"after":rd.get(key)})
        diffs.append({"index":i,"element":x[:3],"differences":differences[:30]})
    return {"differentElements":len(indices),"elementCounts":[a["n"],c["n"]],"state":[{k:v for k,v in x.items() if k!="hashes"} for x in (a,c)],"samples":diffs}

report=[];errors=[];failures=[]
with sync_playwright() as pw:
    b=pw.chromium.launch(args=["--disable-gpu","--force-color-profile=srgb","--disable-lcd-text"])
    pages=[]
    for f in (Path("PLAY_v117.html"),Path("PLAY_v117.html"),root/"PLAY_css_candidate.html"):
        p=b.new_page(viewport={"width":1440,"height":900},reduced_motion="reduce",device_scale_factor=1)
        p.on("pageerror",lambda e:errors.append(str(e)))
        # Same origin and URL for each isolated browser context; no relative-URL differences.
        def serve_game(body):
            def handle(route):
                if route.request.url=="https://gcc.test/play.html":
                    route.fulfill(body=body,content_type="text/html; charset=utf-8")
                else:
                    route.abort()
            return handle
        p.route("**/*",serve_game(f.read_bytes()))
        p.add_init_script("Date.now=()=>1794484800000;let seed=101;Math.random=()=>{seed=(Math.imul(1664525,seed)+1013904223)>>>0;return seed/4294967296;};")
        p.goto("https://gcc.test/play.html");p.wait_for_function("!!window.GCC8?.dispatch");prepare(p);pages.append(p)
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
            # Settle SVG/image decoding and layout before measuring. Do not mask any pixels.
            for p in pages:
                p.evaluate("""async()=>{await document.fonts.ready;await Promise.all([...document.images].map(i=>i.decode().catch(()=>{})));for(const a of document.getAnimations()){a.pause();a.currentTime=0;}await new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(r)));}""")
            a,control,c=[p.evaluate(snap) for p in pages]
            # Warm rasterization before the measured capture; require exact parity including logo.
            for p in pages: p.screenshot(animations="disabled",caret="hide")
            pixels=[hashlib.sha256(p.screenshot(animations="disabled",caret="hide")).hexdigest() for p in pages]
            row={"stage":stage,"width":width,"baselineControl":a==control,"baselinePixelControl":pixels[0]==pixels[1],"styleGeometryAndRoster":a==c,"pixelExact":pixels[0]==pixels[2],"elements":a["n"]}
            if a!=control: row["controlDiff"]=explain(pages[0],pages[1],a,control)
            if a!=c: row["candidateDiff"]=explain(pages[0],pages[2],a,c)
            report.append(row);print(json.dumps(row),flush=True)
            (root/"draft-native.json").write_text(json.dumps({"checks":report,"errors":errors},indent=2)+"\n")
            if not (a==control and a==c and pixels[0]==pixels[1]==pixels[2]):
                for label,p in zip(("baseline","control","candidate"),pages):p.screenshot(path=str(root/f"draft-{stage}-{width}-{label}.png"),animations="disabled",caret="hide")
                failures.append({"stage":stage,"width":width,"baselineControl":row["baselineControl"],"baselinePixelControl":row["baselinePixelControl"],"styleGeometryAndRoster":row["styleGeometryAndRoster"],"pixelExact":row["pixelExact"]})
    b.close()
    assert not errors,errors
    assert not failures,failures

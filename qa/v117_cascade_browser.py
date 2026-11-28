"""Compare actual browser computed styles, geometry and key screen pixels against the pinned baseline."""
import hashlib
import json
from pathlib import Path
from playwright.sync_api import sync_playwright

root=Path('qa/results/cascade')
fixtures=json.loads((root/'baseline/v8_markup_snapshot.json').read_text())
paths=[Path('PLAY_v117.html'),Path('PLAY_v117.html'),root/'PLAY_css_candidate.html']
core=('home','recruit','draft','team','season-prepare','dynasty-market')
assert all(state in fixtures for state in core)
apply="""fixture => {
 const stage=document.querySelector('#g8stage'), dialog=document.querySelector('#g8dialog');
 if(dialog.open) dialog.close();
 document.querySelector('#g8hud').innerHTML=fixture.hud;
 stage.innerHTML=fixture.stage;
 if(fixture.dialog){
   dialog.dataset.prompt=fixture.prompt||'prepare';
   document.querySelector('#g8dialogContent').innerHTML=fixture.dialog;
   dialog.showModal();
 }
 window.scrollTo(0,0);
 for(const el of document.querySelectorAll('#g8app *, #g8dialog *')){el.scrollTop=0;el.scrollLeft=0;}
}"""
snapshot="""async () => {
 await document.fonts.ready;
 await Promise.all([...document.images].map(i=>i.decode().catch(()=>{})));
 for(const a of document.getAnimations()){a.pause();a.currentTime=0;}
 const elements=[document.documentElement,document.body,...document.querySelectorAll('#g8app, #g8app *, #g8dialog, #g8dialog *')];
 const out=[];
 for(const el of elements){
   const rect=el.getBoundingClientRect();
   const styles=[];
   for(const pseudo of [null,'::before','::after']){
     const cs=getComputedStyle(el,pseudo);
     if(pseudo&&['none','normal'].includes(cs.content))continue;
     styles.push([pseudo,Array.from(cs).sort().map(p=>[p,cs.getPropertyValue(p)])]);
   }
   out.push([el.tagName,el.id,rect.x,rect.y,rect.width,rect.height,el.scrollWidth,el.scrollHeight,el.clientWidth,el.clientHeight,styles]);
 }
 window.__gccParityRows=out;
 const hash=await crypto.subtle.digest('SHA-256',new TextEncoder().encode(JSON.stringify(out)));
 return {elements:elements.length,sha256:Array.from(new Uint8Array(hash),b=>b.toString(16).padStart(2,'0')).join('')};
}"""
def differences(p,q):
    a,b=(page.evaluate("window.__gccParityRows") for page in (p,q))
    result=[]
    for index,(x,y) in enumerate(zip(a,b)):
        if x==y: continue
        row={"index":index,"elementBefore":x[:2],"elementAfter":y[:2],"geometry":[],"styles":[]}
        for field,left,right in zip(("tag","id","x","y","width","height","scrollWidth","scrollHeight","clientWidth","clientHeight"),x[:-1],y[:-1]):
            if left!=right: row["geometry"].append({"field":field,"before":left,"after":right})
        left={str(pseudo):dict(values) for pseudo,values in x[-1]}
        right={str(pseudo):dict(values) for pseudo,values in y[-1]}
        for pseudo in sorted(left.keys()|right.keys()):
            ls,rs=left.get(pseudo,{}),right.get(pseudo,{})
            for prop in sorted(ls.keys()|rs.keys()):
                if ls.get(prop)!=rs.get(prop):
                    row["styles"].append({"pseudo":pseudo,"property":prop,"before":ls.get(prop),"after":rs.get(prop)})
        result.append(row)
    return {"beforeElements":len(a),"afterElements":len(b),"differentRows":len(result),"rows":result}

report=[]
failures=[]
with sync_playwright() as pw:
    browser=pw.chromium.launch(args=["--disable-gpu","--force-color-profile=srgb","--disable-lcd-text"])
    for width in (320,390,768,1024,1440):
        pages=[]
        for file in paths:
            page=browser.new_page(viewport={'width':width,'height':900},reduced_motion='reduce',device_scale_factor=1)
            page.add_init_script("""Math.random=(()=>{let s=101;return()=>((s=Math.imul(1664525,s)+1013904223|0)>>>0)/4294967296;})();""")
            def serve_game(body):
                def handle(route):
                    if route.request.url=="https://gcc.test/play.html":
                        route.fulfill(body=body,content_type="text/html; charset=utf-8")
                    else:
                        route.abort()
                return handle
            page.route("**/*",serve_game(file.read_bytes()))
            page.goto("https://gcc.test/play.html")
            pages.append(page)
        for state,fixture in fixtures.items():
            for page in pages:
                page.evaluate(apply,fixture)
            before,control,after=[p.evaluate(snapshot) for p in pages]
            rec={'width':width,'state':state,'baselineControl':before==control,'computedStyleAndGeometry':before==after,'elements':before['elements']}
            if state in core:
                for p in pages: p.screenshot(animations='disabled',caret='hide')
                hashes=[hashlib.sha256(p.screenshot(animations='disabled',caret='hide')).hexdigest() for p in pages]
                rec['baselinePixelControl']=hashes[0]==hashes[1]
                rec['pixelExact']=hashes[0]==hashes[2]
                if not rec['pixelExact'] or not rec['baselinePixelControl']:
                    for name,p in zip(('baseline','control','candidate'),pages):
                        p.screenshot(path=str(root/f'{width}-{state}-{name}.png'),animations='disabled',caret='hide')
            if before!=control: rec["controlDifferences"]=differences(pages[0],pages[1])
            if before!=after: rec["candidateDifferences"]=differences(pages[0],pages[2])
            report.append(rec)
            (root/'browser-parity.json').write_text(json.dumps(report,indent=2)+'\n')
            if not (rec['baselineControl'] and rec.get('baselinePixelControl',True) and rec['computedStyleAndGeometry'] and rec.get('pixelExact',True)):
                failures.append({"width":width,"state":state,"control":rec["baselineControl"],"computed":rec["computedStyleAndGeometry"],"pixel":rec.get("pixelExact")})
                for name,p in zip(('baseline','control','candidate'),pages):
                    p.screenshot(path=str(root/f'{width}-{state}-{name}.png'),animations='disabled',caret='hide')
                print("FAIL",json.dumps(failures[-1]),flush=True)
        for page in pages: page.close()
        print(f'PASS {width}px: {len(fixtures)} states, {len(core)} pixel comparisons',flush=True)
    browser.close()
assert not failures,failures

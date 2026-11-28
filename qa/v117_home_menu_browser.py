"""Native menu and seamless ticker checks on the generated review candidate."""
import json
import sys
from pathlib import Path
from playwright.sync_api import sync_playwright

build=Path(sys.argv[1]).resolve()
out=Path(sys.argv[2])
out.mkdir(parents=True,exist_ok=True)
with sync_playwright() as pw:
    browser=pw.chromium.launch()
    for width in (320,390,768,1024,1440):
        page=browser.new_page(viewport={"width":width,"height":900},reduced_motion="no-preference")
        errors=[]
        page.on("pageerror",lambda e:errors.append(str(e)))
        page.goto(build.as_uri())
        page.evaluate("async()=>{await document.fonts.ready}")
        track=page.locator(".g8formattrack")
        assert track.count()==1
        assert track.locator(".gccFormatRun").count()==2
        assert track.locator(".gccFormatRun").all_text_contents()[0]==track.locator(".gccFormatRun").all_text_contents()[1]
        a=track.evaluate("""el=>{const cs=getComputedStyle(el),r=el.querySelectorAll('.gccFormatRun');return {iteration:cs.animationIterationCount,timing:cs.animationTimingFunction,width:el.getBoundingClientRect().width,run:r[0].getBoundingClientRect().width,run2:r[1].getBoundingClientRect().width,view:el.parentElement.clientWidth,x:new DOMMatrix(cs.transform).m41}}""")
        assert a["iteration"]=="infinite" and a["timing"]=="linear",a
        assert abs(a["run"]-a["run2"])<1 and abs(a["width"]-2*a["run"])<1 and a["run"]>=a["view"]-1,a
        track.evaluate("el=>{el.getAnimations()[0].currentTime=2000}")
        page.wait_for_timeout(120)
        x1=track.evaluate("el=>new DOMMatrix(getComputedStyle(el).transform).m41")
        page.wait_for_timeout(220)
        x2=track.evaluate("el=>new DOMMatrix(getComputedStyle(el).transform).m41")
        assert x2>x1+1,(width,x1,x2)
        assert page.locator(".gccFormatSwitch,.gccFormatPause").count()==0
        geometry=track.evaluate("""el=>{
            const nodes=[...el.querySelectorAll('.gccFormatRun>span')];
            const bounds=nodes.map(n=>{const range=document.createRange();range.selectNodeContents(n);return n.matches('.gccFormatDot')?n.getBoundingClientRect():range.getBoundingClientRect()});
            const [a,b,c]=nodes.slice(0,6).filter(n=>!n.matches('.gccFormatDot')).map(n=>{const r=n.getBoundingClientRect();return (r.left+r.right)/2});
            return {duration:getComputedStyle(el).animationDuration,clearance:Math.min(...bounds.slice(1).map((r,i)=>r.left-bounds[i].right)),uneven:Math.abs((b-a)-(c-b))};
        }""")
        assert geometry["duration"]=="20s" and geometry["clearance"]>=4 and geometry["uneven"]<1.5,(width,geometry)
        page.screenshot(path=str(out/f"home-{width}.png"),animations="allow")
        menu=page.locator(".gccUtilityMenu")
        summary=menu.locator("summary")
        panel=menu.locator(":scope>div")
        assert not panel.is_visible()
        summary.click()
        assert panel.is_visible()
        rect=panel.bounding_box()
        assert rect and rect["x"]>=0 and rect["x"]+rect["width"]<=width+1,(width,rect)
        assert panel.locator("button").count()>=3
        assert panel.locator("button").first.evaluate("el=>el.getBoundingClientRect().height>=44")
        assert panel.locator("button").first.evaluate("el=>{const r=el.getBoundingClientRect();return el.contains(document.elementFromPoint(r.x+r.width/2,r.y+r.height/2))}")
        page.screenshot(path=str(out/f"menu-{width}.png"),animations="allow")
        page.keyboard.press("Escape")
        assert not panel.is_visible() and summary.evaluate("el=>el===document.activeElement")
        page.keyboard.press("Enter")
        assert panel.is_visible()
        panel.get_by_role("button",name="How to play",exact=True).click()
        assert page.locator("#g8dialog[open]").count()==1
        assert not panel.is_visible()
        page.locator("#g8dialog .g8dialogclose").click()
        assert not page.locator("#g8dialog[open]").count()
        summary.click()
        assert panel.is_visible()
        page.locator(".g8leagueformat").click(position={"x":8,"y":8})
        assert not panel.is_visible()
        assert not errors,errors
        page.close()
        reduced=browser.new_page(viewport={"width":width,"height":900},reduced_motion="reduce")
        reduced.goto(build.as_uri())
        assert reduced.locator(".gccFormatRead").is_visible() and not reduced.locator(".g8formatviewport").is_visible()
        reduced.close()
        print(f"PASS {width}px: continuous evenly spaced ticker, clear separators, reduced motion, menu bounds, keyboard, action and outside dismissal",flush=True)
    browser.close()

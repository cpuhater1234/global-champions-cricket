"""Actual menu guide dialogs, disclosures, navigation, and contrast."""
import sys
from pathlib import Path
from playwright.sync_api import sync_playwright

build=Path(sys.argv[1]).resolve()
out=Path(sys.argv[2])
out.mkdir(parents=True,exist_ok=True)
contrast=r"""el=>{const rgb=s=>s.match(/[\d.]+/g).map(Number),chain=[];for(let n=el;n;n=n.parentElement)chain.unshift(n);const blend=(f,b)=>b.map((v,i)=>f[i]*(f[3]??1)+v*(1-(f[3]??1)));const bg=chain.reduce((b,n)=>blend(rgb(getComputedStyle(n).backgroundColor),b),[255,255,255]);const fg=blend(rgb(getComputedStyle(el).color),bg);const lum=c=>c.map(x=>x/255).map(x=>x<=.04045?x/12.92:((x+.055)/1.055)**2.4).reduce((a,x,i)=>a+x*[.2126,.7152,.0722][i],0);const a=lum(bg),b=lum(fg);return (Math.max(a,b)+.05)/(Math.min(a,b)+.05)}"""
with sync_playwright() as pw:
    browser=pw.chromium.launch()
    for width in (320,390,768,1024,1440):
        page=browser.new_page(viewport={"width":width,"height":900},reduced_motion="reduce")
        errors=[]
        page.on("pageerror",lambda e:errors.append(str(e)))
        page.goto(build.as_uri())
        menu=page.locator(".gccUtilityMenu")
        for prompt,label,count in (("how","How to play",6),("howItWorks","How it works",6),("breakawayStory","The breakaway story",3)):
            menu.locator("summary").click()
            menu.get_by_role("button",name=label,exact=True).click()
            dialog=page.locator("#g8dialog[open]")
            assert dialog.get_attribute("data-prompt")==prompt
            assert dialog.locator(".g8guidegrid>.g8guidecard,.g8storychapters>.g8guidecard").count()==count
            assert dialog.locator(".g8guidefooter .gccGuideNav").count()==3
            assert dialog.locator(".gccGuideNav[aria-current=page]").count()==1
            assert dialog.locator(".g8guiderules .g8disclosure").count()==0
            page.evaluate("async()=>{await document.fonts.ready}")
            page.screenshot(path=str(out/f"{prompt}-{width}.png"))
            for el in dialog.locator(".g8guideintro h3,.g8guideintro p,.g8guidecardhead h3,.g8guidecard>p,.g8guidenumber,.gccGuideNav,.gccGuideDisclosure>summary,.g8guidenote,.g8guideclosing").all():
                if el.is_visible():
                    assert el.evaluate(contrast)>=4.5,(width,prompt,el.inner_text(),el.evaluate(contrast),el.evaluate("el=>({color:getComputedStyle(el).color,parent:getComputedStyle(el.parentElement).backgroundColor,outer:el.outerHTML.slice(0,250)})"))
            assert dialog.evaluate("el=>el.scrollWidth<=el.clientWidth+1"),(width,prompt,"dialog overflow")
            for card in dialog.locator(".g8guidecard").all():
                if card.is_visible():assert card.evaluate("el=>el.scrollWidth<=el.clientWidth+1"),(width,prompt,"card overflow")
            page.screenshot(path=str(out/f"{prompt}-{width}.png"))
            if prompt=="how":
                controls=dialog.locator(".gccGuideDisclosure>summary")
                assert controls.count()==3
                for n,control in enumerate(controls.all()):
                    assert control.evaluate("el=>getComputedStyle(el).backgroundImage==='none' && el.getBoundingClientRect().height>=44")
                    control.focus()
                    page.keyboard.press("Enter")
                    assert control.evaluate("el=>el.parentElement.open")
                    for item in control.locator("xpath=following-sibling::*").locator("h3,p").all():
                        assert item.evaluate(contrast)>=4.5
                    page.screenshot(path=str(out/f"how-expanded-{n}-{width}.png"))
                    page.keyboard.press("Enter")
                    assert not control.evaluate("el=>el.parentElement.open")
                dialog.locator(".gccGuideNav[data-action=howItWorks]").click()
                assert dialog.get_attribute("data-prompt")=="howItWorks"
                dialog.locator(".gccGuideNav[data-action=breakawayStory]").click()
                assert dialog.get_attribute("data-prompt")=="breakawayStory"
            dialog.locator(".g8guidefooter>.g8primary").click()
            assert not dialog.count()
        assert not errors,errors
        page.close()
        print(f"PASS {width}px: all three guides, disclosure controls, contrast, footer navigation and close",flush=True)
    browser.close()

"""Five-width rendered heading audit; no artifact uploads.
Only confirmed deterministic failures block publication; other flags are diagnostic."""
import json,sys
from pathlib import Path
from playwright.sync_api import sync_playwright
build,fixtures=map(Path,sys.argv[1:])
states=json.loads(fixtures.read_text())
assert len(states)>=30,len(states)
findings=[]
scans=0
errors=[]
with sync_playwright() as pw:
    browser=pw.chromium.launch()
    for width in (320,390,768,1024,1440):
        page=browser.new_page(viewport={"width":width,"height":900},reduced_motion="reduce")
        page.on("pageerror",lambda e:errors.append(str(e)))
        page.goto(build.resolve().as_uri())
        page.evaluate("async()=>await document.fonts.ready")
        page.locator(".gccUtilityMenu summary").click()
        data=page.locator(".gccMenuItem").evaluate_all("""es=>es.map(e=>({label:e.innerText,left:e.querySelector('span').getBoundingClientRect().left,height:e.getBoundingClientRect().height,icon:!!e.querySelector('svg')}))""")
        assert len(data)==5 and all(x["height"]>=44 and x["icon"] for x in data),(width,data)
        assert max(x["left"] for x in data)-min(x["left"] for x in data)<1,(width,data)
        page.close()
        for state,f in states.items():
            page=browser.new_page(viewport={"width":width,"height":900},reduced_motion="reduce")
            page.on("pageerror",lambda e:errors.append(str(e)))
            page.goto(build.resolve().as_uri())
            page.evaluate("""([key,f])=>{
                const stage=document.getElementById('g8stage'),hud=document.getElementById('g8hud'),dialog=document.getElementById('g8dialog');
                if(dialog.open)dialog.close();
                stage.dataset.view=key==='tossChoice'?'season':key==='matchPlayback'?'matchReveal':key.split('-')[0];
                stage.innerHTML=f.stage;hud.innerHTML=f.hud;
                document.getElementById('g8dialogContent').innerHTML=f.dialog;
                dialog.dataset.prompt=f.prompt||'';
                if(f.dialog)dialog.showModal();
            }""",[state,f])
            page.evaluate("async()=>await document.fonts.ready")
            result=page.evaluate("""()=>{
                const root=document.querySelector('#g8dialog[open]')||document.querySelector('#g8stage'),out=[];
                for(const el of root.querySelectorAll('h1,h2,h3,h4,summary,button[data-action]')){
                    if(!el.checkVisibility({checkOpacity:true,checkVisibilityCSS:true})||!el.textContent.trim())continue;
                    const box=el.getBoundingClientRect(),cs=getComputedStyle(el);
                    if(box.width<1||box.height<1)continue;
                    const range=document.createRange();range.selectNodeContents(el);
                    const rects=[...range.getClientRects()].filter(r=>r.width>0&&r.height>0);
                    const lines=new Set(rects.map(r=>Math.round(r.top))).size;
                    if(!/^H[1-4]$/.test(el.tagName))continue;
                    const parent=el.parentElement,pr=parent.getBoundingClientRect(),pc=getComputedStyle(parent);
                    const available=pr.width-parseFloat(pc.paddingLeft)-parseFloat(pc.paddingRight);
                    if(lines>1&&available-box.width>80&&cs.maxWidth!=='none')out.push({text:el.textContent.trim().slice(0,140),tag:el.tagName,classes:el.className,parent:parent.className,lines,width:Math.round(box.width),available:Math.round(available),maxWidth:cs.maxWidth});
                    if(el.matches('.gccuiPreMatchPanel>h1,.g8annualhero h2,.gccuiScorecard>h2,.gccuiHeading h1')&&cs.maxWidth!=='none'&&cs.maxWidth!=='100%')out.push({targetCap:true,text:el.textContent.trim(),maxWidth:cs.maxWidth,classes:el.className});
                }
                return {flags:out,pageOverflow:document.documentElement.scrollWidth-innerWidth};
            }""")
            assert result["pageOverflow"]<=1,(state,width,result)
            findings.extend(dict(flag,state=state,viewport=width) for flag in result["flags"])
            scans+=1
            page.close()
        print("PASS viewport",width,"states",len(states),flush=True)
    browser.close()
assert not errors,errors
assert not [f for f in findings if f.get("targetCap")],findings
print(json.dumps({"scans":scans,"errors":errors,"diagnosticEarlyWrapCandidates":findings},indent=2))

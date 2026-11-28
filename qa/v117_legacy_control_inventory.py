"""Read-only rendered legacy-control inventory. No game or fixture changes."""
import hashlib
import json
import sys
from collections import Counter, defaultdict
from pathlib import Path
from playwright.sync_api import sync_playwright

build, fixtures, out = map(Path, sys.argv[1:])
out.mkdir(parents=True, exist_ok=True)
states=json.loads(fixtures.read_text())
assert len(states)>=30, "Unexpected fixture coverage"
SCAN=r"""() => {
 const rows=[],seen=new Set();
 const rgb=s=>{const m=s.match(/[\d.]+/g);return m?m.map(Number):[0,0,0,0]};
 const blend=(f,b)=>b.map((v,i)=>f[i]*(f[3]??1)+v*(1-(f[3]??1)));
 const lum=c=>c.map(x=>x/255).map(x=>x<=.04045?x/12.92:((x+.055)/1.055)**2.4).reduce((a,x,i)=>a+x*[.2126,.7152,.0722][i],0);
 for(const el of document.querySelectorAll('#g8stage button,#g8stage summary,#g8stage select,#g8hud button,#g8hud summary,#g8dialog[open] button,#g8dialog[open] summary,#g8dialog[open] select')){
   const r=el.getBoundingClientRect(),cs=getComputedStyle(el);
   if(!el.checkVisibility({checkOpacity:true,checkVisibilityCSS:true})||r.width<2||r.height<2||el.matches(':disabled')||el.closest('[aria-hidden=true]'))continue;
   const label=(el.getAttribute('aria-label')||el.innerText||el.textContent||el.id||'').trim().replace(/\s+/g,' ').slice(0,100);
   const chain=[];for(let n=el;n;n=n.parentElement)chain.unshift(n);
   const bg=chain.reduce((b,n)=>blend(rgb(getComputedStyle(n).backgroundColor),b),[255,255,255]);
   const fg=blend(rgb(cs.color),bg),a=lum(bg),b=lum(fg),ratio=(Math.max(a,b)+.05)/(Math.min(a,b)+.05);
   const gradient=/gradient\(/i.test(cs.backgroundImage),summary=el.tagName==='SUMMARY',select=el.tagName==='SELECT';
   const flags=[];
   if(summary&&gradient)flags.push('gradient-disclosure');
   if(cs.clipPath!=='none')flags.push('clipped-control');
   if(select&&r.height<44)flags.push('short-select');
   if(summary&&r.height<44)flags.push('short-disclosure');
   if(el.scrollWidth>el.clientWidth+2)flags.push('control-overflow');
   if(!gradient&&ratio<4.5&&label)flags.push('flat-contrast');
   if(cs.transform!=='none'&&cs.transform!=='matrix(1, 0, 0, 1, 0, 0)')flags.push('transformed-control');
   if(!flags.length)continue;
   const row={tag:el.tagName,label,classes:el.className,container:el.parentElement?.className,flags,background:cs.backgroundColor,image:cs.backgroundImage,color:cs.color,ratio:+ratio.toFixed(2),height:Math.round(r.height),width:Math.round(r.width)};
   const key=JSON.stringify(row);if(!seen.has(key)){seen.add(key);rows.push(row)}
 }
 return rows;
}"""
def report(page,state,width,mode):
    for row in page.evaluate(SCAN):
        row.update(state=state,width=width,mode=mode)
        findings.append(row)
    counts[(state,width,mode)]+=1

findings=[];counts=Counter(); errors=[]
with sync_playwright() as pw:
    browser=pw.chromium.launch()
    for width in (320,390,768,1024,1440):
        context=browser.new_context(viewport={"width":width,"height":900},reduced_motion="reduce")
        for state,f in states.items():
            page=context.new_page()
            page.on("pageerror",lambda e:errors.append(str(e)))
            page.goto(build.resolve().as_uri())
            page.evaluate("""([key,f])=>{
              const stage=document.getElementById('g8stage'),dialog=document.getElementById('g8dialog');
              stage.dataset.view=key==='tossChoice'?'season':key==='matchPlayback'?'matchReveal':key.split('-')[0];
              stage.innerHTML=f.stage;document.getElementById('g8hud').innerHTML=f.hud;
              document.getElementById('g8dialogContent').innerHTML=f.dialog;
              dialog.dataset.prompt=f.prompt||'';
              if(f.dialog)dialog.showModal();
            }""",[state,f])
            page.evaluate("async()=>{await document.fonts.ready}")
            start=len(findings)
            report(page,state,width,"default")
            page.evaluate("""()=>{for(const d of document.querySelectorAll('#g8stage details:not(.gccUtilityMenu),#g8dialog[open] details'))d.open=true;}""")
            report(page,state,width,"expanded")
            if len(findings)>start and width in (390,1440):
                page.screenshot(path=str(out/f"{state}-{width}-expanded.png"),full_page=True)
            page.close()
        page=context.new_page()
        page.on("pageerror",lambda e:errors.append(str(e)))
        page.goto(build.resolve().as_uri())
        for prompt,label in (("how","How to play"),("howItWorks","How it works"),("breakawayStory","The breakaway story")):
            menu=page.locator(".gccUtilityMenu")
            menu.locator("summary").click()
            menu.get_by_role("button",name=label,exact=True).click()
            report(page,prompt,width,"live-guide")
            page.evaluate("()=>{for(const d of document.querySelectorAll('#g8dialog[open] details'))d.open=true}")
            report(page,prompt,width,"live-guide-expanded")
            if width in (390,1440):page.screenshot(path=str(out/f"{prompt}-{width}-live.png"))
            page.locator("#g8dialog .g8dialogclose").click()
        page.close();context.close()
    browser.close()
groups=defaultdict(lambda:{"count":0,"states":set(),"labels":set(),"flags":set()})
for row in findings:
    key=(row["tag"],str(row["classes"]),str(row["container"]),row["image"],row["color"],row["background"])
    g=groups[key];g["count"]+=1;g["states"].add(row["state"]);g["labels"].add(row["label"]);g["flags"].update(row["flags"])
summary=[{"tag":k[0],"classes":k[1],"container":k[2],"image":k[3],"color":k[4],"background":k[5],**{p:sorted(v) if isinstance(v,set) else v for p,v in g.items()}} for k,g in groups.items()]
summary.sort(key=lambda x:('gradient-disclosure' not in x["flags"],-x["count"]))
result={"sha256":hashlib.sha256(build.read_bytes()).hexdigest(),"scope":"candidate fixture and native guide inventory; expanded fixtures are not live transitions; flags require review, not automatic defects","scans":len(counts),"states":len(states),"widths":[320,390,768,1024,1440],"errors":errors,"flagCounts":dict(Counter(flag for row in findings for flag in row["flags"])),"groups":summary}
(out/"inventory.json").write_text(json.dumps(result,indent=2))
(out/"findings.json").write_text(json.dumps(findings,indent=2))
print(json.dumps({k:v for k,v in result.items() if k!="groups"},indent=2))
for group in summary[:30]:print(json.dumps(group))
assert not errors,errors
# The user explicitly rejects the legacy gradient disclosure style. All other
# flagged controls in the previous scan were confirmed as contrast or height defects.
for flag in ("gradient-disclosure","short-disclosure","flat-contrast"):
    assert result["flagCounts"].get(flag,0)==0,(flag,result["flagCounts"].get(flag,0))


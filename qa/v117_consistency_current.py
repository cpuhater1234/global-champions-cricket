"""Current-pin rendered consistency audit.
Diagnostics are candidates, not automatic defects; only live rating-context contract gates publication.
No screenshots or large artifacts are uploaded.
"""
import json,sys
from collections import Counter,defaultdict
from pathlib import Path
from playwright.sync_api import sync_playwright
build,fixtures,out=map(Path,sys.argv[1:])
url=build.resolve().as_uri()
states=json.loads(fixtures.read_text())
assert len(states)>=30,len(states)
out.mkdir(parents=True,exist_ok=True)
widths=(320,390,768,1024,1440)
scan=r"""()=>{
 const root=document.querySelector('#g8dialog[open]')||document.querySelector('#g8app');
 const results=[],seen=new Set();
 const rgb=s=>{const m=s.match(/^rgba?\(([^)]+)\)$/);return m?m[1].split(/\s*,\s*/).map(Number):null};
 const blend=(f,b)=>b.map((v,i)=>f[i]*(f[3]??1)+v*(1-(f[3]??1)));
 const lum=c=>c.map(x=>x/255).map(x=>x<=.04045?x/12.92:((x+.055)/1.055)**2.4).reduce((a,x,i)=>a+x*[.2126,.7152,.0722][i],0);
 const show=e=>e.checkVisibility({checkOpacity:true,checkVisibilityCSS:true})&&!e.closest('[aria-hidden=true],button:disabled,[disabled],.gccuiAccessibleTitle,.gccFormatRead,.gccFormatPause')&&e.getBoundingClientRect().width>1;
 const selector=e=>e.tagName.toLowerCase()+[...e.classList].filter(x=>!/^g8role-|^selected$|^active$/.test(x)).map(x=>'.'+x).join('');
 const owner=(e,props)=>{
    const found=[];let index=0;
    function visit(rules,id){for(const rule of rules){if(rule instanceof CSSMediaRule&&!matchMedia(rule.conditionText).matches)continue;
      if(rule instanceof CSSSupportsRule&&!CSS.supports(rule.conditionText))continue;
      if(rule.selectorText){try{if(e.matches(rule.selectorText)){const entries=props.filter(p=>rule.style.getPropertyValue(p)).map(p=>p+':'+rule.style.getPropertyValue(p)+(rule.style.getPropertyPriority(p)?' !important':''));if(entries.length)found.push({sheet:id,selector:rule.selectorText.slice(0,240),decl:entries});}}catch{}}
      else if(rule.cssRules)visit(rule.cssRules,id);
    }}
    for(const sheet of document.styleSheets){try{visit(sheet.cssRules,sheet.ownerNode?.id||'style-'+index)}catch{}index++}
    return found.slice(-8);
 };
 const report=(kind,e,text,extra,props)=>{const key=kind+'|'+selector(e)+'|'+text.slice(0,55);if(seen.has(key))return;seen.add(key);
  results.push({kind,element:selector(e),parent:selector(e.parentElement),text:text.slice(0,110),...extra,owners:owner(e,props)});};
 const bg=e=>{const layers=[];for(let n=e;n;n=n.parentElement){const c=getComputedStyle(n),v=rgb(c.backgroundColor);
   if(parseFloat(c.opacity)<.99||c.backgroundImage!=='none'||c.filter!=='none'||!v)return null;
   if((v[3]??1)>0)layers.push(v);
   if((v[3]??1)>=.99)return layers.reverse().reduce((b,f)=>blend(f,b),[255,255,255]);
  }return null;};
 const walker=document.createTreeWalker(root,NodeFilter.SHOW_TEXT);
 while(walker.nextNode()){
   const node=walker.currentNode,e=node.parentElement,text=node.nodeValue.trim().replace(/\s+/g,' ');
   if(!e||text.length<2||!show(e))continue;
   if(e.closest('script,style,option,textarea,svg'))continue;
   const c=getComputedStyle(e),box=e.getBoundingClientRect();
   if(box.width<=1&&box.height<=1)continue;
   const range=document.createRange();range.selectNodeContents(node);
   const rects=[...range.getClientRects()].filter(r=>r.width>0&&r.height>0);
   if(!rects.length)continue;
   // Flat opaque surfaces only; photographic and gradient backgrounds require visual inspection.
   const background=bg(e),foreground=rgb(c.color);
   if(background&&foreground){
     const a=lum(blend(foreground,background)),b=lum(background),ratio=(Math.max(a,b)+.05)/(Math.min(a,b)+.05);
     const size=parseFloat(c.fontSize),need=(size>=24||size>=18.67&&parseInt(c.fontWeight)>=700)?3:4.5;
     if(ratio+.05<need)report('flat-text-contrast',e,text,{ratio:+ratio.toFixed(2),need,color:c.color,bg:background},['color','background','background-color','font-size','opacity']);
   }
   // Scroll containers intentionally reveal their content; only hidden/clip axes are candidates.
   for(let n=e;n&&n!==root;n=n.parentElement){const k=getComputedStyle(n);
     if(!['hidden','clip'].includes(k.overflowX)||n.matches('.gccuiAccessibleTitle,.gccFormatRead,.g8formatviewport'))continue;
     if(n.scrollWidth<=n.clientWidth+2)continue;
     const b=n.getBoundingClientRect(),left=b.left+n.clientLeft,right=left+n.clientWidth;
     if(rects.some(r=>r.left<left-2||r.right>right+2)){report('clipped-text',e,text,{clip:selector(n),scroll:n.scrollWidth,client:n.clientWidth},['white-space','overflow','text-overflow','min-width','max-width','width']);break}
   }
 }
 for(const e of root.querySelectorAll('h1,h2,h3,h4')){
   if(!show(e)||!e.textContent.trim())continue;
   const c=getComputedStyle(e),b=e.getBoundingClientRect(),p=e.parentElement,pr=p.getBoundingClientRect(),pc=getComputedStyle(p);
   const range=document.createRange();range.selectNodeContents(e);
   const rows=new Set([...range.getClientRects()].filter(r=>r.width>1&&r.height>1).map(r=>Math.round(r.top/3)));
   const space=pr.width-parseFloat(pc.paddingLeft)-parseFloat(pc.paddingRight);
   if(rows.size>1&&space-b.width>75&&c.maxWidth!=='none')report('heading-width-cap',e,e.textContent.trim(),{lines:rows.size,box:Math.round(b.width),parentContent:Math.round(space),maxWidth:c.maxWidth},['width','max-width','min-width','text-wrap','flex','white-space']);
 }
 for(const e of root.querySelectorAll('summary,select,button[data-action]')){
   if(!show(e))continue;const c=getComputedStyle(e),b=e.getBoundingClientRect(),text=e.innerText||e.getAttribute('aria-label')||e.id;
   if(e.tagName==='SUMMARY'&&/gradient\(/.test(c.backgroundImage))report('gradient-disclosure',e,text,{image:c.backgroundImage},['background','background-image']);
   if((e.tagName==='SUMMARY'||e.tagName==='SELECT')&&b.height<43.5)report('short-control',e,text,{height:+b.height.toFixed(1)},['height','min-height','padding','font-size']);
 }
 return {findings:results,overflow:document.documentElement.scrollWidth-innerWidth};
}"""
findings=[];errors=[];counts=Counter();live=[]
def scan_page(page,state,width,mode):
    r=page.evaluate(scan)
    for x in r["findings"]:findings.append(dict(x,state=state,width=width,mode=mode))
    if r["overflow"]>1:findings.append(dict(kind="page-overflow",element="html",state=state,width=width,mode=mode,pixels=r["overflow"]))
    counts[mode]+=1
def act(page,name,args=None):
    result=page.evaluate("([n,a])=>({ok:GCC8.dispatch(n,a),view:GCC8.ui.view,note:document.getElementById('g8feedback')?.textContent})",[name,args or []])
    assert result["ok"],(name,result)
def start_draft(page):
    act(page,"play");act(page,"world");act(page,"revealAll")
    if page.evaluate("GCC8.ui.view")=="leagueDraw":act(page,"clubs")
    act(page,"club",[0]);act(page,"confirmClub");act(page,"signingSkip");act(page,"draftDraw");act(page,"revealAll");act(page,"beginDraft");act(page,"skipPick")
with sync_playwright() as pw:
    browser=pw.chromium.launch()
    for width in widths:
        context=browser.new_context(viewport={"width":width,"height":900},reduced_motion="reduce")
        page=context.new_page();page.on("pageerror",lambda e:errors.append(str(e)))
        page.goto(url);page.evaluate("async()=>await document.fonts.ready")
        # Live menu and all currently present guidance/profile surfaces.
        menu=page.locator(".gccUtilityMenu")
        menu.locator("summary").click()
        buttons=menu.locator("button")
        actions=buttons.evaluate_all("es=>es.map(e=>e.dataset.action)")
        for _ in range(len(actions)+2):
            page.keyboard.press("Tab")
            if menu.evaluate("e=>e.open") and not menu.evaluate("e=>e.contains(document.activeElement)"):
                live.append({"kind":"menu-focus-escape","width":width});break
        if menu.evaluate("e=>e.open"):page.keyboard.press("Escape")
        if menu.evaluate("e=>e.open"):menu.locator("summary").click()
        for action in actions:
            menu.locator("summary").click()
            menu.locator(f'[data-action="{action}"]').click()
            dialog=page.locator("#g8dialog[open]")
            if dialog.count():
                scan_page(page,action,width,"live-menu")
                page.evaluate("()=>{for(const d of document.querySelectorAll('#g8dialog[open] details'))d.open=true}")
                scan_page(page,action,width,"live-menu-expanded")
                dialog.locator(".g8dialogclose").click()
            elif page.evaluate("GCC8.ui.view")!="home":
                scan_page(page,action,width,"live-menu-view");act(page,"home")
        start_draft(page)
        sort=page.locator("#g8sort")
        for option in sort.locator("option").evaluate_all("es=>es.map(e=>({key:e.value,label:e.textContent.trim()}))"):
            sort.select_option(option["key"])
            hint=page.locator("#g8pool .gccuiDraftHint")
            assert hint.count()==1 and hint.is_visible(),(width,option)
            assert option["label"] in hint.inner_text(),(width,option,hint.inner_text())
            assert hint.evaluate("e=>e.scrollWidth<=e.clientWidth+2"),(width,option)
            cards=page.locator("#g8pool .gccuiPlayerScout")
            assert cards.count()>0,(width,option)
            assert all(option["label"] in (e.get_attribute("aria-description") or "") for e in cards.all()),(width,option)
            scan_page(page,"draft-sort-"+option["key"],width,"live-sort")
        print("PASS live sort context at",width,"px",flush=True)
        page.close()
        for state,f in states.items():
            page=context.new_page();page.on("pageerror",lambda e:errors.append(str(e)))
            page.goto(url)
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
            scan_page(page,state,width,"fixture")
            page.evaluate("()=>{for(const d of document.querySelectorAll('#g8stage details:not(.gccUtilityMenu),#g8dialog[open] details'))d.open=true}")
            scan_page(page,state,width,"fixture-expanded")
            page.close()
        context.close()
        print("Scanned",len(states),"fixture states at",width,"px",flush=True)
    browser.close()
groups=defaultdict(list)
for f in findings:groups[(f["kind"],f["element"],f.get("parent",""))].append(f)
summary=[]
for key,items in sorted(groups.items(),key=lambda x:-len(x[1])):
    sample=min(items,key=lambda f:f.get("ratio",99))
    summary.append({"kind":key[0],"element":key[1],"parent":key[2],"count":len(items),"states":sorted(set(f["state"] for f in items)),"widths":sorted(set(f["width"] for f in items)),"sample":sample})
report={"scope":"rendered fixture and native menu/sort diagnostics; not human visual signoff","widths":widths,"fixtureStates":len(states),"scans":dict(counts),"flagCounts":dict(Counter(f["kind"] for f in findings)),"liveDiagnostics":live,"browserErrors":errors,"groups":summary}
(out/"consistency.json").write_text(json.dumps(report,indent=2))
print(json.dumps({k:v for k,v in report.items() if k!="groups"},indent=2))
for g in summary[:45]:print("DIAGNOSTIC "+json.dumps(g),flush=True)
assert not errors,errors

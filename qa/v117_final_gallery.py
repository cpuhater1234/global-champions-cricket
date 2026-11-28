"""Produce a pinned, offline review gallery from deterministic career screen fixtures."""
import hashlib
import html
import json
import sys
from pathlib import Path
from playwright.sync_api import sync_playwright

PIN="d488974b564f5667e7b66916f283c00868f9f15a8635eb7d80f336f4cdf90161"
build,fixtures,out=map(Path,sys.argv[1:])
assert hashlib.sha256(build.read_bytes()).hexdigest()==PIN
states=json.loads(fixtures.read_text())
assert len(states)==30, f"Unexpected coverage: {len(states)} states"
out.mkdir(parents=True,exist_ok=False)
records=[]
with sync_playwright() as pw:
    browser=pw.chromium.launch(args=["--disable-gpu","--force-color-profile=srgb"])
    for width in (320,390,1440):
        context=browser.new_context(viewport={"width":width,"height":900},device_scale_factor=1,reduced_motion="reduce")
        for state,f in states.items():
            page=context.new_page()
            page_errors=[]
            page.on("pageerror",lambda error:page_errors.append(str(error)))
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
            page.evaluate("async()=>{await document.fonts.ready;await Promise.all([...document.images].map(i=>i.decode().catch(()=>{})));}")
            name=f"{state}-{width}.png"
            page.screenshot(path=str(out/name),animations="disabled",caret="hide",full_page=True)
            records.append({"state":state,"width":width,"file":name,"pageErrors":page_errors})
            page.close()
        context.close()
    browser.close()
assert len(records)==90
(out/"index.json").write_text(json.dumps({"sha256":PIN,"scope":"fixture-based review, not live playthrough","screens":records},indent=2)+"\n")
cards=[]
for state in states:
    images=[]
    for rec in records:
        if rec["state"]!=state:continue
        name=html.escape(rec["file"])
        images.append(f'<figure><figcaption>{rec["width"]} px</figcaption><a href="{name}"><img loading="lazy" src="{name}" alt="{html.escape(state)} {rec["width"]} px"></a></figure>')
    cards.append(f'<section><h2>{html.escape(state)}</h2><div class="row">{"".join(images)}</div></section>')
(out/"index.html").write_text('<!doctype html><meta charset="utf-8"><title>GCC final visual review</title><style>body{font:16px system-ui;margin:24px;background:#171f1b;color:#f2efe4}section{margin:30px 0;border-top:1px solid #68756a}.row{display:grid;grid-template-columns:1fr 1fr 3fr;gap:12px;align-items:start}figure{margin:0}img{width:100%;height:auto}figcaption{margin:8px 0}a{color:inherit}</style><h1>GCC final visual review</h1><p>90 fixture renders at 320, 390 and 1440 px. Click to inspect original resolution. Not live playthrough evidence.</p><p>'+PIN+'</p>'+''.join(cards),encoding="utf-8")
print(f"Rendered {len(records)} fixture screenshots")
assert not any(r["pageErrors"] for r in records), "Review gallery captured browser errors; see index.json"

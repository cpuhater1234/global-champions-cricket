"""Exercise a genuine keeperless draft with the visible warning at narrow and wide widths."""
import sys
from pathlib import Path
from playwright.sync_api import sync_playwright
url=Path(sys.argv[1]).resolve().as_uri()
def act(page,n,a=None):
    result=page.evaluate("([n,a])=>({ok:GCC8.dispatch(n,a),view:GCC8.ui.view,note:document.getElementById('g8feedback')?.textContent})",[n,a or []])
    assert result["ok"],(n,result)
def start(page):
    act(page,"play");act(page,"world");act(page,"revealAll")
    if page.evaluate("GCC8.ui.view")=="leagueDraw":act(page,"clubs")
    act(page,"club",[0]);act(page,"confirmClub");act(page,"signingSkip");act(page,"draftDraw");act(page,"revealAll");act(page,"beginDraft");act(page,"skipPick")
with sync_playwright() as pw:
    browser=pw.chromium.launch()
    for width in (320,390,768,1024,1440):
        context=browser.new_context(viewport={"width":width,"height":900},reduced_motion="reduce")
        page=context.new_page();errors=[]
        page.on("pageerror",lambda e:errors.append(str(e)))
        page.goto(url);start(page)
        warning=page.locator("#g8pool [role=status]").filter(has_text="No specialist keeper selected.")
        assert warning.count()==0
        for i in range(12):
            act(page,"skipPick")
            player=page.evaluate("""()=>{const ps=GCC8.roster(),R=GCC_RATINGS,free=GCC8.pool();return (free.find(p=>!R.isKeeper(p)&&p.maxOvers>=4&&ps.filter(q=>q.maxOvers>=4).length<6)||free.find(p=>!R.isKeeper(p)))?.id}""")
            assert player is not None
            act(page,"draftPlayer",[player])
        act(page,"skipPick")
        assert page.evaluate("GCC8.roster().length")==12
        assert warning.count()==1 and warning.is_visible(),width
        assert warning.evaluate("e=>e.scrollWidth<=e.clientWidth+2"),width
        for key in ("keeping","overall"):
            page.locator("#g8sort").select_option(key)
            assert warning.count()==1 and warning.is_visible(),(width,key)
        page.locator("#g8filter").select_option("WK-BAT")
        assert warning.count()==1 and warning.is_visible(),width
        keeper=page.evaluate("GCC8.pool().find(GCC_RATINGS.isKeeper)?.id")
        assert keeper is not None,"specialist available to select"
        act(page,"draftPlayer",[keeper]);act(page,"skipPick")
        assert page.evaluate("GCC8.roster().some(GCC_RATINGS.isKeeper)")
        assert warning.count()==0,width
        assert page.evaluate("document.documentElement.scrollWidth<=innerWidth+1"),width
        assert not errors,errors
        print(f"PASS {width}px: warning visible at pick 13, survives sort/filter, clears on keeper selection",flush=True)
        context.close()
    browser.close()

import json
from argparse import ArgumentParser
from functools import partial
from hashlib import sha256
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from threading import Thread
from urllib.parse import quote
from pathlib import Path
from playwright.sync_api import sync_playwright
from check_responsive_layout import measure, write_report, resize_viewport
parser = ArgumentParser(description="Run the GCC release browser journey.")
parser.add_argument("playable", type=Path)
parser.add_argument("--sha256", required=True)
parser.add_argument("--browser", choices=("chromium", "firefox", "webkit"), default="chromium")
parser.add_argument("--executable")
parser.add_argument("--seed", type=int, default=101)
parser.add_argument("--require-annual-draft", action="store_true")
parser.add_argument("--full-career", action="store_true")
parser.add_argument("--native-storage", action="store_true", help="Use real browser storage on loopback HTTP.")
parser.add_argument("--layout-report", type=Path)
options = parser.parse_args()
assert sha256(options.playable.read_bytes()).hexdigest() == options.sha256.lower(), "Wrong playable"
print(f"Build {options.sha256.upper()} in {options.browser}", flush=True)
with sync_playwright() as w:
    b=getattr(w, options.browser).launch(executable_path=options.executable)
    p=b.new_page(viewport={'width':320,'height':850},reduced_motion='reduce')
    errors=[]
    p.on('pageerror',lambda e:errors.append(str(e)))
    p.add_init_script("""let seed = SEED;
    Math.random = () => ((seed = (1664525 * seed + 1013904223) >>> 0) / 4294967296);""".replace("SEED", str(options.seed)))
    if options.native_storage:
        handler = partial(SimpleHTTPRequestHandler, directory=options.playable.resolve().parent)
        server = ThreadingHTTPServer(("127.0.0.1", 0), handler)
        Thread(target=server.serve_forever, daemon=True).start()
        url = f"http://127.0.0.1:{server.server_port}/{quote(options.playable.name)}"
        p.goto(url, wait_until="domcontentloaded")
        assert p.evaluate("!!window.indexedDB")
    else:
        # Browser policy blocks navigation to local files. Render the exact verified bytes
        # in an isolated document and disable IndexedDB so the game enters its documented
        # non-persistent fallback; this certifies UI/gameplay, not durable save behaviour.
        p.evaluate("""() => {
            delete window.indexedDB;
            const data = new Map();
            Object.defineProperty(window, 'localStorage', { configurable: true, value: {
                getItem: key => data.has(String(key)) ? data.get(String(key)) : null,
                setItem: (key, value) => data.set(String(key), String(value)),
                removeItem: key => data.delete(String(key)),
                clear: () => data.clear(),
                key: index => [...data.keys()][index] ?? null,
                get length() { return data.size; }
            }});
        }""")
        p.set_content(options.playable.read_text(), wait_until="domcontentloaded")
    p.wait_for_function("window.GCC8?.read?.storageReady?.() === true")
    p.evaluate("document.fonts.ready")
    layout_rows = []
    layout_problems = []
    def audit(label):
        if options.layout_report:
            rows = measure(p, label)
            layout_rows.extend(rows)
            # Preserve completed measurements even when a long journey is interrupted.
            write_report(options.layout_report, layout_rows)
            # Layout (overflow/controls/headings), contrast and hit-target regressions fail the
            # release, but are recorded here and asserted once at the end so a single run reports
            # every offending screen rather than stopping at the first.
            layout_problems.extend(
                {'screen': row['screen'], 'width': row['width'], **item}
                for row in rows
                for item in [*row.get('contrast', []), *row.get('hitTargets', [])]
            )
            layout_problems.extend(
                {'screen': row['screen'], 'width': row['width'],
                 'kind': 'layout', 'overflow': row['overflow'], 'surfaceOverflow': row['surfaceOverflow'],
                 'controls': row['controls'], 'headings': row['headings']}
                for row in rows
                if row['overflow'] > 1 or row['surfaceOverflow'] > 1 or row['controls'] or row['headings']
            )
    def go(action,*args):
        assert p.evaluate('([a,args])=>GCC8.dispatch(a,args)',[action,list(args)]), (action,p.locator('#g8feedback').text_content())
    title = p.locator('[data-v9-title=react]')
    assert title.locator('.gccFormatRun').count() == 2
    assert p.locator('#g8stage').get_attribute('data-v9-owner') == 'react'
    assert p.evaluate("""() => {
        const stage=document.querySelector('#g8stage');
        const title=stage.querySelector('[data-v9-title]');
        const patch=GCC8.patch;
        GCC8.patch=(target,...args)=>{
            if (target===stage && stage.dataset.v9Owner==='react') throw Error('Legacy patch on React stage');
            return patch(target,...args);
        };
        GCC8.render(false);
        return title===stage.querySelector('[data-v9-title]');
    }""")
    audit('Title')
    title.get_by_role('button', name='Start new career').click()
    intro = p.locator('[data-v9-intro=react]')
    assert intro.locator('.g8careersteps li').count() == 3
    intro_viewport = p.viewport_size
    for width in (320, 390, 768, 1440):
        resize_viewport(p, {**intro_viewport, "width": width})
        assert intro.locator(".g8introcopy > p").evaluate("""element => {
            const parent = element.parentElement.getBoundingClientRect();
            const body = element.getBoundingClientRect();
            return getComputedStyle(element).textAlign === 'center' &&
                Math.abs((parent.left + parent.right) - (body.left + body.right)) < 2;
        }"""), width
    resize_viewport(p, intro_viewport)
    audit('Career introduction')
    intro.get_by_role('button', name='Reveal the eight clubs').click()
    assert p.locator('#g8stage').get_attribute('data-v9-owner') == 'react'
    assert intro.count() == 0
    reveal = p.locator('[data-v9-foundation=reveal]')
    assert reveal.locator('.g8sealed [inert]').count() > 0
    go('revealAll')
    assert reveal.locator('.g8sealed').count() == 0
    assert reveal.locator('.g8club h3').count() == 8
    assert reveal.locator('.g8clubcover > .g8badge').count() == 8
    p.evaluate("window.firstFoundationCard=document.querySelector('[data-v9-foundation] .g8club')")
    audit('League reveal')
    go('clubs')
    assert p.locator('[data-v9-foundation=selection] [data-action=club]').count() == 8
    assert p.evaluate("window.firstFoundationCard===document.querySelector('[data-v9-foundation] .g8club')")
    print('PASS React league reveal and club selection', flush=True)
    print('PASS React title and career introduction', flush=True)
    audit('Club selection')
    club=p.locator('#g8stage [data-action=club]').first
    club.click()
    assert p.locator('.g8briefhead').count()>=2
    resize_viewport(p, {'width':1440,'height':850})
    heads=p.locator('.g8clubbrief .g8briefhead>.g8eyebrow').evaluate_all('es=>es.map(e=>e.getBoundingClientRect().top)')
    assert len(heads)==2 and abs(heads[0]-heads[1])<2,heads
    audit('Club confirmation')
    go('confirmClub')
    guide_bodies = {'Profile':'profile','How to play':'how','How it works':'howItWorks',
                    'The breakaway story':'breakawayStory','Stuff for nerds':'nerdGuide'}
    for label, key in guide_bodies.items():
        menu = p.locator('nav[aria-label="Game menu"]')
        menu.locator('summary').click()
        if key == 'profile':
            audit('Game menu')
        menu.get_by_role('button', name=label, exact=True).click()
        audit(label)
        body = p.locator(f'[data-v9-dialog-body="{key}"]')
        assert body.is_visible(), label
        if key != 'profile':
            current = p.locator('nav[aria-label="Game guides"] [aria-current="page"]')
            assert current.get_attribute('data-action') == key and current.is_disabled()
        if key == 'how':
            disclosures = body.locator('details')
            assert disclosures.count() == 3
            for item in disclosures.all():
                summary = item.locator('summary')
                card = item.locator('.g8guidecard').first
                # Record actual pointer delivery and native toggle state; do not
                # force open the element or skip the user's interaction.
                item.evaluate("""e => {
                    window.gccGuideTrace = [];
                    window.gccGuideTraceAbort?.abort();
                    window.gccGuideTraceAbort = new AbortController();
                    const signal = window.gccGuideTraceAbort.signal;
                    const record = ev => window.gccGuideTrace.push({
                        type: ev.type, target: ev.target.tagName, cls: ev.target.className,
                        prevented: ev.defaultPrevented, open: e.open,
                        x: ev.clientX, y: ev.clientY
                    });
                    for (const name of ['pointerdown','pointerup','click'])
                        document.addEventListener(name, record, {capture:true, once:true, signal});
                    e.addEventListener('toggle', record, {once:true, signal});
                }""")
                try:
                    # The preceding responsive audit resizes the modal repeatedly.
                    # Scroll as a player would, then let native scroll/layout settle
                    # before sending the real pointer click. Never force it open.
                    assert summary.evaluate("""async e => {
                        e.scrollIntoView({block:'center',inline:'nearest',behavior:'instant'});
                        let previous='', stable=0;
                        for(let frame=0;frame<60;frame++) {
                            await new Promise(requestAnimationFrame);
                            const r=e.getBoundingClientRect(), key=[r.x,r.y,r.width,r.height].map(n=>Math.round(n*10)).join(',');
                            stable=key===previous?stable+1:0;previous=key;
                            if(stable>=4)return true;
                        }
                        return false;
                    }"""), (label, summary.text_content(), 'unstable geometry before click')
                    summary.click()
                    card.wait_for(state='visible', timeout=5000)
                    assert item.get_attribute('open') is not None, (label, summary.text_content())
                    assert card.is_visible()
                except Exception:
                    print('GUIDE_DISCLOSURE_DIAGNOSTIC', json.dumps(item.evaluate("""e => {
                        const s=e.querySelector('summary'), c=e.querySelector('.g8guidecard'),
                              box=s.getBoundingClientRect(), hit=document.elementFromPoint(box.x+box.width/2,box.y+box.height/2);
                        const info=n=>({tag:n.tagName,cls:n.className,rect:n.getBoundingClientRect().toJSON(),
                            display:getComputedStyle(n).display,visibility:getComputedStyle(n).visibility,
                            overflow:getComputedStyle(n).overflow,pointerEvents:getComputedStyle(n).pointerEvents});
                        return {open:e.open, summary:s.textContent, details:info(e), control:info(s), card:info(c),
                            hit:hit?info(hit):null, active:document.activeElement?.tagName,
                            viewport:[innerWidth,innerHeight], trace:window.gccGuideTrace};
                    }"""), ensure_ascii=True), flush=True)
                    if options.layout_report:
                        p.screenshot(path=str(options.layout_report.with_name('guide-disclosure-failure.png')))
                    raise
                finally:
                    item.evaluate("""e => {
                        window.gccGuideTraceAbort?.abort();
                    }""")
        p.keyboard.press('Escape')
    print('PASS React profile and all four game guides, including rule disclosures')

    assert p.locator('.g8signingfocus').count()==0
    resize_viewport(p, {"width": 320, "height": 850})
    assert p.locator(".g8days > span").evaluate_all("""days => days.length === 5 && days.every(day => {
        const range = document.createRange();
        range.selectNodeContents(day);
        return range.getClientRects().length === 1 && range.getBoundingClientRect().width <= day.clientWidth;
    })"""), "Signing Week labels should stay on one line at 320 px"
    signing = p.locator('[data-v9-signing=react]')
    assert signing.is_visible()
    p.evaluate("window.gccV9TestWire=document.querySelector('#g8wire')")
    before = p.evaluate('GCC8.G.state.recruit.feedSeq')
    signing.locator('[data-action=signingRun]').click()
    p.wait_for_function("seq=>GCC8.G.state.recruit.feedSeq>seq && document.querySelector('#g8wire .g8wireline')", arg=before)
    assert p.evaluate("window.gccV9TestWire===document.querySelector('#g8wire')"), p.evaluate("() => [!!window.gccV9TestWire, window.gccV9TestWire?.isConnected, document.querySelector('#g8stage')?.dataset.view, document.querySelectorAll('#g8wire').length]")
    if signing.get_by_role('button',name='Pause signing').count():
        signing.get_by_role('button',name='Pause signing').click()
        assert signing.get_by_role('button',name='Resume signing').is_visible()
    audit('Signing Week')
    print('PASS persistent React Signing Week controls and live wire', flush=True)
    go('signingSkip')
    go('draftDraw')
    controls = p.locator('[data-v9-reveal-controls=react]')
    assert p.locator('#g8stage').get_attribute('data-v9-owner') == 'react'
    assert controls.locator('#gccuiRevealNext').is_disabled()
    controls.locator('[data-action=revealAll]').click()
    assert controls.locator('#gccuiRevealNext').is_enabled()
    assert controls.locator('#gccuiRevealNext').evaluate('e=>e===document.activeElement')
    audit('Foundation draw')
    controls.locator('#gccuiRevealNext').click()
    print('PASS persistent React foundation draw, reveal actions and focus', flush=True)
    assert p.locator('#g8stage').get_attribute('data-v9-owner') == 'react'
    assert p.locator('[data-v9-draft-room=react]').is_visible()
    assert p.locator('[data-v9-draft-room] [data-v9-draft-companion=react]').count() == 1
    p.evaluate("window.gccDraftSearch=document.querySelector('#g8search')")
    p.locator('#g8search').fill('no matching player 987')
    assert p.locator('.gccDraftScroll .gccuiEmpty').is_visible()
    p.locator('#g8search').fill('')
    assert p.evaluate("window.gccDraftSearch===document.querySelector('#g8search')")
    control_viewport = p.viewport_size
    for width in (320, 390, 480, 600):
        resize_viewport(p, {**control_viewport, "width": width})
        assert p.locator(".gccuiTurnActions").evaluate("""group => {
            const buttons = [...group.querySelectorAll('button')].filter(button => button.offsetWidth);
            return buttons.length >= 2 && group.scrollWidth <= group.clientWidth + 1 &&
                buttons.every(button => button.offsetHeight >= 44 && button.scrollWidth <= button.clientWidth + 1);
        }"""), width
        if width <= 480:
            assert p.locator(".gccuiFilters").evaluate("""filters => {
                const labels = [...filters.querySelectorAll('label')];
                return labels.length >= 3 && labels.every(label =>
                    Math.abs(label.getBoundingClientRect().width - filters.clientWidth) <= 1
                );
            }"""), width
            assert p.locator(".gccuiTurnActions").evaluate("""group => {
                const skip = group.querySelector('[data-action=skipPick]');
                if (!skip) return false;
                if (skip.disabled) return true;
                if (!skip.getClientRects().length) return false;
                const label = skip.lastElementChild;
                return Math.abs(skip.getBoundingClientRect().width - group.clientWidth) <= 1 &&
                    label.scrollWidth <= label.clientWidth + 1;
            }"""), width
    resize_viewport(p, control_viewport)
    audit('Draft room')
    print('PASS persistent React draft room and filter input identity', flush=True)
    disabled = p.locator(".gccuiDraft [data-action=draftPlayer]:disabled")
    if disabled.count():
        p.wait_for_function("""()=>{
            const pick=document.querySelector('.gccuiDraft [data-action=draftPlayer]:disabled');
            return !pick || (getComputedStyle(pick).backgroundColor === 'rgba(0, 0, 0, 0)' && getComputedStyle(pick).borderLeftWidth === '1px');
        }""")
    go('skipPick')
    assert p.locator(".gccuiDraft [data-action=draftPlayer]:enabled").first.evaluate("(e)=>getComputedStyle(e).backgroundColor") != "rgba(0, 0, 0, 0)"
    print("PASS active Pick remains visible")
    resize_viewport(p, {'width':390,'height':850})
    for button,title in [('Analysis','Squad analysis'),('League picks','Recent picks')]:
        p.locator('#g8stage [data-action=draftSquad]').click()
        p.locator('#g8dialog').get_by_role('button',name=button,exact=True).click()
        p.locator('#g8dialog').get_by_role('heading',name=title,exact=True).wait_for()
        p.keyboard.press('Escape')
        assert p.evaluate('document.activeElement.dataset.action')=='draftSquad'
    for width in (320,390,768,1024,1440):
        resize_viewport(p, {"width":width,"height":850})
        note=p.locator(".gccuiDraftHint")
        assert note.evaluate("""element => {
            const css = getComputedStyle(element);
            return css.marginBlockStart === '0px' && css.marginBlockEnd === '0px' &&
                css.paddingBlockStart === css.paddingBlockEnd;
        }"""), width
        x=note.evaluate("(e)=>e.getBoundingClientRect().left+parseFloat(getComputedStyle(e).paddingLeft)")
        row=p.locator(".gccuiDraft .gccuiFilters label").first.evaluate("e=>e.getBoundingClientRect().left")
        assert abs(x-row) <= 1.5,(width,x,row)
    print("PASS ratings note and filter-label alignment across five widths",flush=True)
    scroller = p.get_by_role("region",name="Draft player list")
    assert scroller.locator("article").count() > 12
    assert not p.locator('#g8pool [data-action=more]').count()
    assert scroller.evaluate("(e)=>e.scrollHeight>e.clientHeight")
    assert scroller.evaluate("""e=>{
        const c=getComputedStyle(e);
        return [c.borderTopWidth,c.borderRightWidth,c.borderBottomWidth,c.borderLeftWidth].every(x=>x==="1px")
            && c.borderRadius==="9px";
    }""")

    rows = scroller.locator("article")
    for selector in (".gccuiPlayerRole", ".gccuiPlayerOverall", "[data-action=draftPlayer]"):
        assert rows.locator(selector).evaluate_all("(es)=>new Set(es.map(e=>Math.round(e.getBoundingClientRect().left))).size===1")
    assert rows.first.evaluate("""row => {
        const middle = element => {
            const rect = element.getBoundingClientRect();
            return rect.top + rect.height / 2;
        };
        return ['.gccuiPlayerIdentity > b', '.gccuiPlayerOverall', '[data-action=draftPlayer]']
            .every(selector => Math.abs(middle(row.querySelector(selector)) - middle(row)) <= 1);
    }"""), "Name, rating and Pick should share the draft row midpoint"
    assert rows.first.evaluate("(e)=>getComputedStyle(e).borderTopWidth==='0px'")
    assert rows.nth(1).evaluate("(e)=>getComputedStyle(e).borderTopWidth==='0px'")
    assert rows.first.evaluate("""row => ['.gccuiPlayerRole', '.gccuiPlayerOverall', 'footer'].every(
        selector => getComputedStyle(row.querySelector(selector)).borderLeftWidth === '0px')""")
    assert rows.first.evaluate("""row => getComputedStyle(row).backgroundColor !==
        getComputedStyle(row.nextElementSibling).backgroundColor""")
    columns = scroller.locator(".gccDraftColumns")
    assert columns.inner_text().split() == ["Player", "Role", "Rating"]
    for header, cell, edge in ((".gccDraftColumnLabels>span:first-child",".gccuiPlayerIdentity>b","left"),
        (".gccDraftColumnLabels>span:nth-child(2)",".gccuiPlayerRole","left"),
        (".gccDraftColumnLabels>span:last-child",".gccuiPlayerOverall","center")):
        x=columns.locator(header).evaluate("(e,k)=>{const r=e.getBoundingClientRect();return k==='center' ? r.left+r.width/2 : r[k]}",edge)
        y=rows.first.locator(cell).evaluate("(e,k)=>{const r=e.getBoundingClientRect();return k==='center' ? r.left+r.width/2 : r[k]}",edge)
        assert abs(x-y)<1.5,(header,x,y)
    assert columns.evaluate("e=>getComputedStyle(e).backgroundImage==='none'")
    assert rows.first.evaluate("e=>getComputedStyle(e).backgroundImage==='none' && getComputedStyle(e).animationName==='none'")
    for width in (320,390,768,1024,1280,1440):
        resize_viewport(p, {"width":width,"height":850})
        assert scroller.evaluate("""e=>{
            const header=e.querySelector('.gccDraftColumns');
            const row=e.querySelector('.gccuiPlayer');
            const labels=[...header.querySelectorAll('.gccDraftColumnLabels>span')].filter(x=>x.offsetWidth);
            const cells=[row.querySelector('.gccuiPlayerIdentity>b'),...(labels.length===3?[row.querySelector('.gccuiPlayerRole')]:[]),row.querySelector('.gccuiPlayerOverall')];
            const rect=x=>x.getBoundingClientRect();
            return labels.every((x,i)=>Math.abs(rect(x).left-rect(cells[i]).left)<1 && Math.abs(rect(x).right-rect(cells[i]).right)<1) && e.scrollWidth===e.clientWidth;
        }"""), width
    resize_viewport(p, {"width":1440,"height":850})
    for width in (320, 390, 768, 1024, 1440):
        resize_viewport(p, {"width":width,"height":850})
        assert scroller.evaluate("""e=>{
            e.scrollTop = e.scrollHeight;
            const frame=e.getBoundingClientRect();
            const header=e.querySelector('.gccDraftColumns').getBoundingClientRect();
            const last=e.querySelector('article:last-child button[data-action=draftPlayer]').getBoundingClientRect();
            return Math.abs(header.top-frame.top-1)<1 && last.top>=header.bottom
                && last.bottom<=frame.bottom && e.scrollWidth<=e.clientWidth;
        }"""), width
        assert rows.evaluate_all("""entries=>entries.every(row=>{
            const box = selector => row.querySelector(selector).getBoundingClientRect();
            const identity=box('.gccuiPlayerIdentity');
            const rating=box('.gccuiPlayerOverall');
            const pick=box('[data-action=draftPlayer]');
            return identity.right<=rating.left && rating.right<=pick.left
                && pick.height>=44 && pick.width>=44;
        })"""), width
    scroller.evaluate("(e)=>e.scrollTop=0")
    print("PASS sticky header, fully visible last pick and clear hit targets across five widths")
    scroller.focus()
    p.keyboard.press("End")
    p.wait_for_function("document.querySelector('.gccDraftScroll').scrollTop>0")
    rows.last.locator(".gccuiPlayerScout").click()
    p.locator("#g8dialog[open]").wait_for()
    p.keyboard.press("Escape")
    assert scroller.evaluate("(e)=>e.scrollTop>0")
    p.locator("#g8search").fill("qqq no such player")
    assert not rows.count()
    assert scroller.get_by_text("No players match.",exact=False).count()==1
    p.locator("#g8search").fill("")
    assert rows.count()>12 and scroller.evaluate("(e)=>e.scrollTop===0")
    print("PASS shared draft columns, alternating rows, keyboard scrolling, Scout and filter reset",flush=True)

    resize_viewport(p, {"width":390,"height":850})
    p.locator(".gccuiPlayerScout").first.click()
    for selector in ('[data-v9-player-header]','[data-v9-player-report]','[data-v9-player-skills] .gccAbilityMeter','[data-v9-player-phases]'):
        assert p.locator('#g8dialog '+selector).first.evaluate("e=>Object.keys(e).some(k=>k.startsWith('__reactFiber$'))"),selector
    assert p.evaluate("""()=>{const p=GCC8.G.byId(GCC8.ui.selectedPlayer);return [...document.querySelectorAll('#g8dialog .g8playerdetail > .gccSkillMeters .gccAbilityMeter')].every((e,i)=>{const data=GCC8.playerSkillsData(p).core[i];return e.querySelector('span').textContent===data.label&&Number(e.querySelector('b').textContent)===data.value;});}""")
    assert "·" not in p.locator("#g8dialog .gccuiIdentityText h3").inner_text()
    assert p.locator("#g8dialog .gccuiProfilePanel").evaluate("(e)=>getComputedStyle(e).backgroundColor")=="rgba(0, 0, 0, 0)"

    assert p.locator(".gccuiDraft .gccuiPool").evaluate("(e)=>getComputedStyle(e).backgroundImage==='none'")
    assert p.locator(".gccuiDraft .gccuiHeadingIcon:visible").count()==0
    detail = p.locator("#g8dialog details").filter(has=p.get_by_text("Detailed attributes",exact=True))
    assert detail.count()==1
    for width in (320, 768, 1440):
        resize_viewport(p, {"width":width,"height":850})
        assert 3 <= p.locator("#g8dialog .gccSkillMeters .gccAbilityMeter:visible").count() <= 4
        detail.locator("summary").focus()
        p.keyboard.press("Enter")
        assert detail.locator(".gccAbilityMeter:visible").count() >= 8
        assert p.locator('#g8dialog .gccSkillMeters').evaluate_all("""lists=>lists.every(list=>{
          if(!list.offsetWidth)return true;
          const tracks=[...list.querySelectorAll('.gccAbilityTrack')];
          const rect=e=>e.getBoundingClientRect();
          return tracks.every(e=>Math.abs(rect(e).x-rect(tracks[0]).x)<1&&Math.abs(rect(e).width-rect(tracks[0]).width)<1&&rect(e).height===7)&&
            [...list.querySelectorAll('.gccAbilityMeter')].every(e=>getComputedStyle(e).borderTopWidth==='0px'&&e.scrollWidth<=e.clientWidth+1);
        })""")
        assert p.locator("#g8dialog").evaluate("(e)=>e.scrollWidth<=e.clientWidth+1")
        p.keyboard.press("Enter")
    resize_viewport(p, {"width":390,"height":850})
    audit('Player scouting')
    print("PASS scout core skills, optional details and flat draft panel")

    p.keyboard.press("Escape")
    def check_analysis_meters():
        section = p.locator("#g8dialog .gccTeamAnalysis")
        assert section.get_attribute("data-v9-analysis") == "react"
        assert section.evaluate("e=>Object.keys(e).some(k=>k.startsWith('__reactFiber$'))")
        meters = section.locator(".gccAnalysisSection .gccAbilityMeter")
        assert meters.count() == 3
        assert meters.locator(".gccAbilityTrack").count() == 3
        details = section.get_by_text("More squad ratings", exact=True)
        for width in (320, 768, 1440):
            resize_viewport(p, {"width": width, "height": 850})
            assert section.locator(".gccAbilityMeter:visible").count() == 3
            details.focus()
            p.keyboard.press("Enter")
            assert section.locator(".gccAbilityMeter:visible").count() > 3
            first_track = meters.locator(".gccAbilityTrack").first
            extra_track = section.locator("details .gccAbilityTrack").first
            assert abs(first_track.bounding_box()["x"]-extra_track.bounding_box()["x"]) < 1
            assert section.locator("details").evaluate("(e)=>getComputedStyle(e).marginBlockStart")== "0px"
            assert abs(first_track.bounding_box()["width"]-extra_track.bounding_box()["width"]) < 1
            assert section.locator("details summary").bounding_box()["height"] >= 44
            if width == 320:
                figures = p.locator("#g8dialog .gccSquadFigures > div")
                if figures.count():
                    assert figures.evaluate_all("(es)=>new Set(es.map(e=>e.getBoundingClientRect().top)).size===1")
            assert first_track.evaluate("""e=>{
                const lum = node => {
                    const channels = getComputedStyle(node).backgroundColor.match(/[0-9]+/g).slice(0,3).map(n=>Number(n)/255);
                    return channels.map(n=>n<=.04045?n/12.92:((n+.055)/1.055)**2.4)
                        .reduce((a,n,i)=>a+n*[.2126,.7152,.0722][i],0);
                };
                const colors=[lum(e),lum(e.firstElementChild)].sort((a,b)=>a-b);
                return (colors[1]+.05)/(colors[0]+.05)>=3;
            }""")
            if width == 320:
                p.emulate_media(forced_colors="active")
                assert first_track.evaluate("(e)=>getComputedStyle(e).backgroundColor!==getComputedStyle(e.firstElementChild).backgroundColor")
                p.emulate_media(forced_colors="none")


            assert section.evaluate("(e)=>e.scrollWidth<=e.clientWidth+1")
            p.keyboard.press("Enter")
    for i in range(15):
        go('skipPick')
        p.locator('#g8stage [data-action=draftPlayer]:enabled').first.click()
        if p.locator('#g8dialog[open]').count():p.keyboard.press('Escape')
        if i in (0, 10):
            resize_viewport(p, {"width":390,"height":850})
            go("draftSquad")
            assert p.locator('#g8dialog [data-v9-draft-companion]').evaluate("e=>Object.keys(e).some(k=>k.startsWith('__reactFiber$'))")
            if i==10:
                assert p.locator('#g8dialog [data-v9-draft-summary]').evaluate("e=>Object.keys(e).some(k=>k.startsWith('__reactFiber$'))")
            p.locator("#g8dialog").get_by_role("button", name="League picks", exact=True).click()
            assert p.locator('#g8dialog [data-v9-recent-picks] article').first.evaluate("e=>Object.keys(e).some(k=>k.startsWith('__reactFiber$'))")
            p.keyboard.press('Escape')
            go('draftSquad')
            p.locator("#g8dialog").get_by_role("button", name="Analysis", exact=True).click()
            check_analysis_meters()
            assert p.locator("#g8dialog .gccAnalysisOverall").count() == 1
            p.keyboard.press("Escape")
            resize_viewport(p, {"width":390,"height":850})

    go('team')
    for width in [320,390,768,1024,1440]:
        resize_viewport(p, {'width':width,'height':850})
        g=p.locator('.gccuiSelectionHeader h1').bounding_box()
        assert g['width']>110 and g['height']<84,(width,g)
        assert p.evaluate('document.documentElement.scrollWidth<=innerWidth')
    venue = p.locator('.gccuiSelectionVenue')
    venue.locator('summary').click()
    ground = venue.locator('[data-v9-venue=react]')
    assert ground.evaluate("e=>Object.keys(e).some(k=>k.startsWith('__reactFiber$'))")
    assert ground.is_visible() and ground.locator('strong').inner_text().strip()
    venue.locator('summary').click()
    available = p.locator('#g8stage [data-action=select]:enabled')
    keeper_index = available.evaluate_all('buttons=>buttons.findIndex(b=>GCC8.R.isKeeper(GCC8.G.byId(JSON.parse(b.dataset.args)[0])))')
    candidate = available.nth(max(0, keeper_index))
    candidate.click()
    go('teamAnalysis')
    assert '1 of 11 selected' in p.locator('#g8dialog').inner_text().lower(),p.locator('#g8dialog').inner_text()
    assert not p.locator('#g8dialog .gccAnalysisOverall').count()
    p.keyboard.press('Escape')
    for _ in range(10):p.locator('#g8stage [data-action=select]:enabled').first.click()
    go("teamAnalysis")
    check_analysis_meters()
    print("PASS ratings bars in partial squad, projected XI and selected XI", flush=True)
    label = p.locator("#g8dialog .gccAnalysisHeader > .g8eyebrow")
    ratio = label.evaluate("""element => {
        const canvas = document.createElement("canvas");
        canvas.width = canvas.height = 1;
        const context = canvas.getContext("2d");
        const luminance = color => {
            context.clearRect(0, 0, 1, 1);
            context.fillStyle = color;
            context.fillRect(0, 0, 1, 1);
            const [r, g, b] = [...context.getImageData(0, 0, 1, 1).data]
                .slice(0, 3).map(channel => channel / 255)
                .map(value => value <= 0.04045 ? value / 12.92 : ((value + 0.055) / 1.055) ** 2.4);
            return 0.2126 * r + 0.7152 * g + 0.0722 * b;
        };
        const text = luminance(getComputedStyle(element).color);
        const card = luminance(getComputedStyle(element.closest(".gccTeamAnalysis")).backgroundColor);
        return (Math.max(text, card) + 0.05) / (Math.min(text, card) + 0.05);
    }""")
    assert ratio >= 4.5, f"XI analysis label contrast {ratio:.2f}:1"
    print(f"PASS XI analysis label contrast {ratio:.2f}:1", flush=True)
    p.keyboard.press("Escape")
    resize_viewport(p, {"width":1280,"height":850})
    batting = p.locator('.gccuiOrderRow .gccuiRosterName')
    original_order = batting.evaluate_all('rows=>rows.map(row=>row.id)')
    assert len(original_order) == 11
    first = p.locator('.gccuiOrderRow').first
    assert p.locator('#g8stage').get_attribute('data-v9-owner') == 'react'
    p.evaluate("window.gccXiFirst=document.querySelector('.gccuiOrderRow')")
    first.locator('[data-action=move]:enabled').click()
    assert batting.nth(1).get_attribute('id') == original_order[0]
    assert p.evaluate("window.gccXiFirst===document.querySelectorAll('.gccuiOrderRow')[1]")
    p.locator('.gccuiOrderRow').nth(1).locator('[data-action=move]:enabled').first.click()
    assert batting.evaluate_all('rows=>rows.map(row=>row.id)') == original_order
    first.locator('[data-action=swapSelected]:enabled').click()
    choices = p.locator('#g8dialog [data-v9-xi-swap=react] [data-action=swapSelectedWith]:enabled')
    assert choices.first.evaluate("e=>Object.keys(e).some(k=>k.startsWith('__reactFiber$'))")
    outgoing, incoming = json.loads(choices.first.get_attribute('data-args'))
    choices.first.click()
    assert batting.first.get_attribute('id') == f'g8xi-{incoming}'
    assert p.evaluate('document.activeElement.id') == f'g8xi-{incoming}'
    first.locator('[data-action=swapSelected]:enabled').click()
    choices.locator(f'xpath=self::button[@data-args="[{incoming},{outgoing}]"]').click()
    assert batting.evaluate_all('rows=>rows.map(row=>row.id)') == original_order
    audit('Starting XI')
    print("PASS React lineup batting order, swaps and focus", flush=True)
    tools = p.locator('[data-v9-xi-tools=react]')
    tools.locator('summary').click()
    tools.get_by_role('button', name='Natural order').click()
    assert set(batting.evaluate_all('rows=>rows.map(row=>row.id)')) == set(original_order)
    if not tools.locator('details').evaluate('e=>e.open'):
        tools.locator('summary').click()
    tools.get_by_role('button', name='Clear XI').click()
    assert batting.count() == 0
    assert p.locator('[data-action=lodge]').is_disabled()
    for player in original_order:
        go('select', int(player.split('-')[-1]))
    assert batting.evaluate_all('rows=>rows.map(row=>row.id)') == original_order
    print("PASS React order tools, clear XI and reselection", flush=True)
    go('lodge')
    for section in ('ladder','fixtures','players','leaguePlayers'):
        go('seasonTab',section)
        if section in ("ladder","leaguePlayers"):
            resize_viewport(p, {"width":320,"height":850})
            if section=="leaguePlayers":
                labels=p.locator("th[aria-label=Wickets],th[aria-label=Economy]")
                assert labels.all_text_contents()==["Wkts","Econ"]
                assert labels.evaluate_all("""es=>es.every(e=>{
                    const r=document.createRange();r.selectNodeContents(e);
                    return r.getBoundingClientRect().width+2<=e.clientWidth;
                })""")
            else:
                long_name=p.locator(".gccuiLadderTable .g8teamlabel").filter(has_text="Royal Challengers Bengaluru")
                if long_name.count():
                    assert long_name.evaluate("""e=>{
                        const code=e.querySelector('.gccLadderTeamCode');
                        const name=e.querySelector('.gccLadderTeamName');
                        if (code && getComputedStyle(code).display !== 'none') {
                            return code.textContent.trim() === 'RCB' &&
                                code.getAttribute('aria-label') === name?.textContent &&
                                getComputedStyle(name).display === 'none' &&
                                e.scrollWidth <= e.clientWidth + 1;
                        }
                        const n=name?.firstChild || e.firstChild;
                        const text=n.textContent, start=text.indexOf("Challengers");
                        if(n.nodeType!==Node.TEXT_NODE||start<0)return false;
                        const r=document.createRange();r.setStart(n,start);r.setEnd(n,start+"Challengers".length);
                        return r.getClientRects().length===1;
                    }""")
            resize_viewport(p, {"width":1440,"height":850})

    go('seasonTab','matchday')

    assert p.locator('.gccuiFixtureActions [data-action=prepare]').count()==1
    assert p.locator('#g8stage').get_attribute('data-v9-owner') == 'react'
    assert p.locator('[data-v9-matchday=react]').is_visible()
    p.evaluate("window.gccMatchday=document.querySelector('[data-v9-matchday]'); GCC8.render(false)")
    assert p.evaluate("window.gccMatchday===document.querySelector('[data-v9-matchday]')")
    matchday_viewport = p.viewport_size
    for width in (320, 390, 600):
        resize_viewport(p, {**matchday_viewport, "width": width})
        assert p.get_by_role("navigation", name="Season navigation").evaluate("""nav => {
            const bounds = nav.getBoundingClientRect();
            const tabs = [...nav.querySelectorAll('button')];
            return tabs.length === 5 && nav.scrollWidth <= nav.clientWidth + 1 && tabs.every(tab => {
                const box = tab.getBoundingClientRect();
                return box.left >= bounds.left - 1 && box.right <= bounds.right + 1 &&
                    box.height >= 44 && tab.scrollWidth <= tab.clientWidth + 1;
            });
        }"""), width
        assert p.locator(".gccuiFixtureActions > div").evaluate("""group => {
            const [review, preview, watch] = [...group.querySelectorAll('button')].map(button => button.getBoundingClientRect());
            const bounds = group.getBoundingClientRect();
            return Math.abs(review.top-preview.top) <= 1 && Math.abs(review.width-preview.width) <= 1 &&
                watch.top >= Math.max(review.bottom,preview.bottom)+7 &&
                Math.abs(watch.left-bounds.left) <= 1 && Math.abs(watch.right-bounds.right) <= 1;
        }"""), width
    resize_viewport(p, matchday_viewport)
    print('PASS five season tabs visible at narrow widths', flush=True)
    audit('Matchday')
    print('PASS persistent React Matchday hub and fixture entry', flush=True)
    go('seasonTab','ladder')
    ladder = p.locator('[data-v9-season-table=ladder]')
    audit('Ladder')
    assert ladder.locator('tbody tr').count() == 8
    assert ladder.locator('tbody tr.mine').count() == 1
    go('seasonTab','players')
    stats = p.locator('[data-v9-season-table=players]')
    stats.get_by_role('button',name='League leaders').click()
    leaders = p.locator('[data-v9-season-table=leaguePlayers]')
    audit('League leaders')
    assert leaders.locator('[data-v9-player-stats=react]').count() == 2
    assert leaders.locator('.gccuiTableEmpty').count() == 2
    leaders.get_by_role('button',name='My players').click()
    assert stats.locator('[data-v9-player-stats=react]').count() == 2
    audit('My players')
    stats.get_by_role('button',name='player report',exact=False).first.click()
    assert p.locator('#g8dialog[open]').is_visible()
    p.keyboard.press('Escape')
    assert p.locator('#g8stage').get_attribute('data-v9-owner') == 'react'
    print('PASS React ladder and player-stat tabs', flush=True)
    go('seasonTab','fixtures')
    fixtures = p.locator('[data-v9-fixtures=react]')
    assert fixtures.is_visible() and fixtures.locator('.gccuiScheduleCard').count() == 14
    fixtures.get_by_role('button',name='Jump to Round 1').click()
    assert fixtures.locator('#gccuiNextFixture').evaluate('e=>e===document.activeElement')
    audit('Fixtures')
    fixtures.get_by_role('button',name='Prepare match').click()
    assert p.locator('[data-v9-matchday=react]').is_visible()
    print('PASS React fixtures navigation, next-match jump and focus', flush=True)
    # The opening fixture exercises live play. Later rounds use the same weather
    # seed and can still be washed out.
    p.evaluate("""seed => {
        const scheduled = window.GCC8_WASHOUT?.scheduled;
        if (!scheduled) return;
        const {G} = GCC8, s = G.state, fixture = G.nextUserFixture();
        for (let offset = 0; offset < 1000; offset++) {
            s.weatherSeed = seed + offset;
            if (!scheduled(s.weatherSeed, s.year, fixture,
                           G.matchWeather(fixture.home, fixture.round, s.year))) return;
        }
        throw Error('Could not select an opening fixture with play');
    }""", options.seed)
    go('prepare')
    assert p.locator('.gccPreviewSection, #g8dialog [data-action=playMatch]').count()
    trigger = p.locator("#g8dialog .gccPreviewSection summary").filter(has_text="Ground & conditions")
    for width in (320,768,1440):
        resize_viewport(p, {"width":width,"height":850})
        trigger.click()
        brief=p.locator("#g8dialog .gccPitchBrief[data-v9-pitch=react]")
        assert brief.is_visible() and brief.locator("dd").count()==3
        x=trigger.evaluate("(e)=>e.getBoundingClientRect().left+parseFloat(getComputedStyle(e).paddingLeft)")
        assert abs(x-brief.locator("h3").first.bounding_box()["x"])<1
        trigger.click()
    audit('Match preview')
    print("PASS Match Preview pitch brief and alignment")
    preview = p.locator('#g8dialog [data-v9-preview=react]')
    assert preview.evaluate("e=>Object.keys(e).some(k=>k.startsWith('__reactFiber$'))")
    assert preview.locator('.g8previewside').count() == 2
    lineup = p.locator('#g8dialog summary').filter(has_text='Your starting XI')
    lineup.click()
    assert p.locator('#g8dialog .g8previewxi li:visible').count() == 11
    lineup.click()
    comparison = p.locator('#g8dialog summary').filter(has_text='Compare the two XIs')
    comparison.click()
    edges = p.locator('#g8dialog [data-v9-matchup=react] .g8duel')
    assert edges.count() == 6 and edges.locator('[data-rating]').count() == 12
    for width in (320, 768, 1440):
        resize_viewport(p, {"width":width,"height":850})
        assert edges.evaluate_all("rows=>rows.every(row=>row.scrollWidth<=row.clientWidth+1)")
    comparison.click()
    for width in (320, 390, 768, 1440):
        resize_viewport(p, {"width": width, "height": 850})
        assert preview.locator('.g8preflightactions').evaluate("""group => {
            const buttons = [...group.querySelectorAll('button')];
            const bounds = buttons.map(button => button.getBoundingClientRect());
            return buttons.length === 2 && Math.abs(bounds[0].width - bounds[1].width) <= 1 &&
                Math.abs(bounds[0].top - bounds[1].top) <= 1 && buttons.every(button => {
                    const label = button.lastElementChild;
                    const range = document.createRange();
                    range.selectNodeContents(label);
                    return button.offsetHeight >= 44 && button.scrollWidth <= button.clientWidth + 1 &&
                        range.getClientRects().length === 1;
                });
        }"""), width
    preview.locator('#gccCaptaincy-powerplay').select_option('attack')
    preview.locator('#gccCaptaincy-middle').select_option('control')
    preview.get_by_role('button', name='Play match').click()
    assert p.locator('#g8dialog [data-action=tossBat]:visible, #g8stage [data-action=matchSkip]:visible').count()
    print('PASS React Match Preview lineup, tactics controls and match start', flush=True)
    for i in range(14):
        if i:
            go('watchNext')
        toss = p.locator('#g8dialog [data-v9-toss=react]:visible')
        if p.locator('#g8dialog [data-action=tossBat]:visible').count():
            assert toss.evaluate("e=>Object.keys(e).some(k=>k.startsWith('__reactFiber$'))")
            assert toss.get_by_role('button', name='Field').is_visible()
            toss.get_by_role('button', name='Bat').click()
        if i == 0:
            prematch = p.locator('[data-v9-prematch=react]')
            assert prematch.locator('h1').inner_text().strip()
            prematch.get_by_role('button', name='Start match').click()
            scoreboard = p.locator('[data-v9-scoreboard=react]')
            scoreboard.wait_for()
            assert p.locator('[data-v9-match-stage=react]').is_visible()
            assert p.locator('#g8stage').get_attribute('data-v9-owner') == 'react'
            assert scoreboard.locator('.gccuiLiveSide').count() == 2
            assert scoreboard.locator('.is-batting').count() == 1
            assert scoreboard.locator('.gccuiLiveSide').first.get_attribute('aria-label').startswith('Home')
            controls = p.locator('[data-v9-playback=react]')
            playback_viewport = p.viewport_size
            for width in (320, 390, 600):
                resize_viewport(p, {**playback_viewport, "width": width})
                assert controls.evaluate("""strip => {
                    const buttons = [...strip.querySelectorAll('button')];
                    const first = buttons[0].getBoundingClientRect();
                    const bounds = strip.getBoundingClientRect();
                    const last = buttons.at(-1).getBoundingClientRect();
                    return buttons.length === 3 &&
                        Math.abs(first.left-bounds.left) <= 1 && Math.abs(last.right-bounds.right) <= 1 &&
                        buttons.every(button => {
                            const box = button.getBoundingClientRect();
                            return Math.abs(box.top-first.top) <= 1 && box.height >= 44 &&
                                button.scrollWidth <= button.clientWidth+1;
                        });
                }"""), width
            resize_viewport(p, playback_viewport)
            controls.get_by_role('button', name='Pause', exact=True).click()
            assert controls.get_by_role('button', name='Resume', exact=True).evaluate("e=>e===document.activeElement")
            controls.get_by_role('button', name='Speed 1×', exact=True).click()
            assert controls.get_by_role('button', name='Speed 2×', exact=True).evaluate("e=>e===document.activeElement")
            assert scoreboard.is_visible()
            delivery = p.locator('[data-v9-delivery=react]')
            crease = p.locator('[data-v9-crease=react]')
            moment = delivery.locator('.gcc-moment')
            frame = moment.get_attribute('data-key')
            assert delivery.get_by_role('status').get_attribute('aria-atomic') == 'true'
            assert crease.get_by_role('table').is_visible()
            controls.get_by_role('button', name='Resume', exact=True).click()
            p.wait_for_function("""key => document.querySelector('[data-v9-delivery] .gcc-moment')?.dataset.key !== key""", arg=frame)
            assert delivery.locator('.gcc-currentover h3').is_visible()
            assert delivery.get_by_role('status').inner_text().strip()
            print('PASS React delivery updates, over markers and crease table', flush=True)
            controls.get_by_role('button', name='Speed 2×', exact=True).click()
            controls.get_by_role('button', name='Speed 4×', exact=True).click()
            history = p.locator('[data-v9-over-history=react]')
            history.wait_for()
            assert history.locator('.g8overrow').count() >= 1
            assert history.locator('.g8overdeliveries span[aria-label]').count() >= 6
            for width in (320, 390, 768, 1440):
                resize_viewport(p, {"width": width, "height": 850})
                assert history.evaluate("""panel => {
                    const bounds = panel.getBoundingClientRect();
                    const heading = panel.querySelector('h2').getBoundingClientRect();
                    const first = panel.querySelector('.g8overrow').getBoundingClientRect();
                    const left = heading.left - bounds.left;
                    const right = bounds.right - heading.right;
                    return left >= 12 && right >= 12 && heading.top - bounds.top >= 12 &&
                        Math.abs(left-right) < 1 && Math.abs(heading.left-first.left) < 1 &&
                        first.top-heading.bottom >= 10;
                }"""), width
            assert p.locator('[data-v9-scoreboard] .g8badge[style*="--clubtext"]').evaluate_all("""badges => {
                const probe = document.createElement('span');
                document.body.append(probe);
                try {
                    return badges.length === 2 && badges.every(badge => {
                        const computed = getComputedStyle(badge);
                        probe.style.color = computed.getPropertyValue('--clubtext').trim();
                        return computed.color === getComputedStyle(probe).color;
                    });
                } finally { probe.remove(); }
            }""")
            print('PASS live history panel insets and club badge ink', flush=True)
            print('PASS React over history displays completed deliveries', flush=True)
            audit('Live match')
            controls.get_by_role('button', name='Skip to result', exact=True).click()
            print('PASS React toss and playback controls', flush=True)
            print('PASS React XI comparison and live scoreboard', flush=True)
        if p.locator('#g8stage [data-action=matchSkip]:visible').count():go('matchSkip')
        if i == 0:
            assert p.locator('#g8stage').get_attribute('data-v9-owner') == 'react'
            result = p.locator('[data-v9-result=react]')
            assert result.get_by_role('heading', name='Match result').is_visible()
            score = p.locator('[data-v9-result-score=react]')
            assert score.locator('.gccuiScoreSide').count() == 2
            sides = score.locator('.gccuiScoreSide h3').all_text_contents()
            assert sides == p.evaluate('() => [GCC8.G.state.results[0].home.name,GCC8.G.state.results[0].away.name]')
            worm = p.locator('[data-v9-worm=react]')
            assert worm.get_by_role('img', name='Cumulative runs', exact=False).is_visible()
            assert worm.locator('polyline.gcc-wormline').count() == 2
            assert worm.locator('polyline.gcc-wormline[stroke-dasharray]').count() == 1
            assert p.locator('[data-v9-awards=react] .gcc-award').count() == 3
            for marker in ('result-score','worm','awards'):
                assert p.locator(f'[data-v9-{marker}=react]').first.evaluate("e=>Object.keys(e).some(k=>k.startsWith('__reactFiber$'))"),marker
            assert p.locator('.g8nextstep').evaluate("e=>Object.keys(e).some(k=>k.startsWith('__reactFiber$'))")
            audit('Result')
            print('PASS persistent React match result components',flush=True)
            assert p.evaluate("GCC8.matchWorm({}).includes('data-v9-worm=\"legacy\"')")
            result.get_by_role('button', name='Scorebook').click()
            assert p.locator('#g8dialog [data-v9-scorebook=react]').is_visible()
            p.keyboard.press('Escape')
            assert p.evaluate("""() => {
                const {home,away}=GCC8.G.state.results[0];
                const fixture=new DOMParser().parseFromString(GCC8.knockoutFixture(home,away),'text/html');
                const names=[...fixture.querySelectorAll('[data-v9-knockout] h2')].map(e=>e.textContent);
                return names[0]===home.name && names[1]===away.name;
            }""")
            if result.get_by_role('button', name='Next match').count():
                result.get_by_role('button', name='Next match').click()
            else:
                go('matchday')
            print('PASS React result controls and knockout fixture', flush=True)
        else:
            go('matchday')
        if i == 0:
            season_disclosure = p.locator(".gccuiCommandCentre > details").filter(
                has=p.locator(".gccSeasonAnalysis")
            )
            assert season_disclosure.evaluate('(e)=>e.matches(".gccGuideDisclosure")')
            for name in ("Ground & conditions", "Season format", "Season analysis"):
                trigger = p.locator(".gccuiCommandCentre .gccGuideDisclosure > summary").filter(has_text=name)
                assert trigger.count()==1
                resize_viewport(p, {"width":320,"height":850})
                trigger.focus()
                p.keyboard.press("Enter")
                assert trigger.evaluate("(e)=>e.parentElement.open && !e.querySelector('span') && getComputedStyle(e,'::after').width==='8px'")
                p.keyboard.press("Enter")
                assert trigger.evaluate("(e)=>!e.parentElement.open")
            ground = p.locator(".gccuiMatchdayInfo summary").filter(has_text="Ground & conditions")
            for width in (320, 768, 1440):
                resize_viewport(p, {"width": width, "height": 850})
                before = ground.bounding_box()
                ground.click()
                after = ground.bounding_box()
                assert all(abs(before[key]-after[key]) < 1 for key in ("x","width")), (before,after)
                brief = p.locator(".gccuiMatchdayInfo .gccPitchBrief")
                assert brief.locator("dt").all_text_contents() == ["Pace & carry","Spin & grip","Boundary"]
                p0 = ground.evaluate("(e)=>e.getBoundingClientRect().left+parseFloat(getComputedStyle(e).paddingLeft)")
                assert abs(p0-brief.locator("h3").first.bounding_box()["x"]) < 1
                assert brief.evaluate("(e)=>e.scrollWidth<=e.clientWidth+1")
                ground.click()
            print("PASS grounded heading, content alignment and stable geometry")
            latest = p.locator(".gccuiLatestMatch")
            assert latest.locator("dl > div").count()==2
            assert latest.locator("dd").evaluate_all("(es)=>es.every(e=>parseFloat(getComputedStyle(e).fontSize)>=20)")
            assert latest.evaluate("(e)=>e.scrollWidth<=e.clientWidth+1")
            season_disclosure.locator("summary").click()
            panel = season_disclosure.locator(".gccSeasonAnalysis")
            assert panel.locator(".gccSeasonMetric h3").all_text_contents() == [
                "Batting", "Bowling", "Performance"
            ]
            assert panel.locator("dd:visible").count() == 6
            assert panel.get_attribute('data-v9-season-analysis') == 'react'
            assert panel.evaluate("e => Object.keys(e).some(k=>k.startsWith('__reactFiber$'))")
            assert panel.locator('dd').all_text_contents() == p.evaluate("GCC8.seasonAnalysisData().rows.flatMap(r=>r.metrics.map(m=>m.value))")
            for width in (320, 1440):
                resize_viewport(p, {"width": width, "height": 850})
                assert panel.evaluate("(e) => e.scrollWidth <= e.clientWidth + 1")
                if width == 1440:
                    assert panel.bounding_box()["width"] > p.locator(".gccuiMatchdayInfo").bounding_box()["width"]
            audit('Season analysis')
            print("PASS live Season Analysis layout", flush=True)
    go('seasonTab','fixtures')
    fixtures.locator('.gccuiScheduleCard').first.get_by_role('button',name='Scorebook').click()
    assert p.locator('#g8dialog [data-v9-scorebook=react]').is_visible()
    p.keyboard.press('Escape')
    go('seasonTab','matchday')
    print('PASS completed fixture opens its scorebook', flush=True)
    assert p.evaluate('GCC8.G.state.round') == 14
    complete = p.locator('[data-v9-league-complete=react]')
    assert complete.is_visible()
    assert complete.locator('[data-v9-season-analysis=react]').evaluate("e => Object.keys(e).some(k=>k.startsWith('__reactFiber$'))")
    played = p.evaluate("GCC8.G.state.results.filter(result => result.status !== 'noResult').length")
    assert complete.locator('.gccSeasonSample').text_content() == f'{played} league match{"es" if played != 1 else ""} played'
    assert p.locator('#g8stage').get_attribute('data-v9-owner') == 'react'
    complete.get_by_role('button',name='View result').click()
    if p.evaluate("GCC8.G.state.results.at(-1).status === 'noResult'"):
        assert p.locator('[data-v9-abandoned]').is_visible()
        assert p.locator('[data-action=resultScorecard]').count() == 0
        completed_round = p.evaluate("GCC8.G.state.results.findLast(result => result.status !== 'noResult').round")
        go('matchday')
        go('result', completed_round)
    assert p.evaluate("""() => {
        const match=GCC8.G.state.results.find(r=>[r.home.abbr,r.away.abbr].includes(GCC8.G.state.userClub.abbr));
        const parse=html=>new DOMParser().parseFromString(html,'text/html');
        const summary=parse(GCC8.resultSummary(match));
        const analysis=parse(GCC8.resultRead(match));
        const inning=club=>({club,total:7,wickets:1,balls:6,bowler:{name:'Test bowler'},deliveries:[{wicket:true},{runs:4}]});
        const tied={...match,superOver:{rounds:[{innings:[inning(match.home),inning(match.away)]},{innings:[inning(match.home),inning(match.away)]}]}};
        const book=parse(GCC8.matchScorecard(tied));
        const legacy=parse(GCC8.superOverRead({tieBreak:true}));
        return summary.querySelector('[data-v9-result-summary=react] h2')
            && analysis.querySelectorAll('[data-v9-result-analysis=react] .g8phasecontest').length===3
            && book.querySelectorAll('[data-v9-super-over=react] .g8tieblock').length===2
            && book.querySelector('[data-v9-super-over=react]').textContent.includes('W · 4')
            && !!legacy.querySelector('[data-v9-super-over=legacy]');
    }""")
    assert p.evaluate("""() => {
        const X=GCC8,previous=X.ui.match;
        try {
            X.ui.match={presentationVersion:2,count:3,running:false,speedIndex:0};
            const props=X.views.matchReveal().classic;
            const markup=GCCV9.classicPlayback(props);
            const root=new DOMParser().parseFromString(markup,'text/html');
            return props.innings.length===2 && root.querySelector('[data-v9-classic-playback] [data-action=matchSkip]');
        } finally { X.ui.match=previous; }
    }""")
    print('PASS older match highlight playback React fixture', flush=True)
    print('PASS React result summaries, repeated Super Overs and legacy ties', flush=True)
    go('resultScorecard')
    assert p.locator('#g8dialog .gcc-scoreinnings').count()==2
    assert p.locator('#g8dialog .gcc-scoreinnings').first.evaluate("e=>Object.keys(e).some(k=>k.startsWith('__reactFiber$'))")
    assert p.locator('#g8dialog [data-v9-scorebook=react]').evaluate("e=>Object.keys(e).some(k=>k.startsWith('__reactFiber$'))")
    for width in (320, 390, 768, 1440):
        resize_viewport(p, {"width": width, "height": 850})
        assert p.locator('#g8dialog .gcc-scoreinnings > header').evaluate_all("""headers =>
            headers.length === 2 && headers.every(header => {
                const title = header.querySelector('h2');
                const total = header.querySelector('strong');
                const name = title.getBoundingClientRect();
                const score = total.getBoundingClientRect();
                return name.right + 8 <= score.left &&
                    getComputedStyle(total).whiteSpace === 'nowrap' &&
                    total.scrollWidth <= total.clientWidth + 1;
            })"""), width
        assert p.locator('#g8dialog .gccScorebookJump').evaluate("""nav => {
            const groups = [...nav.children];
            if (groups.length !== 2) return false;
            const boxes = groups.map(group => group.getBoundingClientRect());
            const controls = groups.map(group => [...group.querySelectorAll('button')]);
            return controls.every(buttons => {
                const [bat, bowl] = buttons.map(button => button.getBoundingClientRect());
                return Math.abs(bat.width - bowl.width) <= 1 &&
                    buttons.every(button => button.offsetHeight >= 44 && button.scrollWidth <= button.clientWidth + 1);
            }) && (Math.abs(boxes[0].top - boxes[1].top) > 1 ||
                Math.abs(controls[0][0].getBoundingClientRect().bottom -
                    controls[1][0].getBoundingClientRect().bottom) <= 1);
        }"""), width
        assert p.locator('#g8dialog .gcc-fow > p > span').evaluate_all("""entries =>
            entries.length > 0 && entries.every(entry => {
                const over = entry.querySelector('small').getBoundingClientRect();
                const box = entry.getBoundingClientRect();
                const line = document.createRange();
                line.selectNode(entry.firstChild);
                const score = line.getBoundingClientRect();
                return getComputedStyle(entry).whiteSpace === 'nowrap' && over.right <= box.right + 1 &&
                    over.left >= score.right - 1 && entry.scrollWidth <= entry.clientWidth + 1;
            })"""), width
        extras_geometry = p.locator('#g8dialog .gcc-extras').evaluate_all("""(rows, narrow) =>
            rows.map(row => {
                const total = row.querySelector('.gcc-extras-total');
                const unused = row.querySelector('.gcc-extras-dnb');
                const measure = el => {
                    if (!el) return null;
                    const rect = el.getBoundingClientRect();
                    const style = getComputedStyle(el);
                    return {rect:{x:rect.x,y:rect.y,width:rect.width,height:rect.height,
                        top:rect.top,bottom:rect.bottom,left:rect.left,right:rect.right},
                        scrollWidth:el.scrollWidth,clientWidth:el.clientWidth,
                        display:style.display,whiteSpace:style.whiteSpace,
                        alignItems:style.alignItems,flexDirection:style.flexDirection,
                        gap:style.gap,padding:style.padding,maxWidth:style.maxWidth,
                        overflowWrap:style.overflowWrap,text:el.textContent};
                };
                const a = measure(total), b = measure(unused), box = measure(row);
                const failures = [];
                if (!a) failures.push('missing extras total');
                if (box.scrollWidth > box.clientWidth + 1) failures.push('row overflows horizontally');
                if (a && a.whiteSpace !== 'nowrap') failures.push('extras total wraps');
                if (a && b && !(narrow ? b.rect.top >= a.rect.bottom : b.rect.left > a.rect.right))
                    failures.push('incorrect child placement');
                return {box,total:a,unused:b,narrow,failures};
            })""", width <= 480)
        if len(extras_geometry) != 2 or any(row['failures'] for row in extras_geometry):
            print('SCOREBOOK_EXTRAS_DIAGNOSTIC', json.dumps({
                'width': width, 'rows': extras_geometry
            }, ensure_ascii=True), flush=True)
            if options.layout_report:
                p.screenshot(path=str(options.layout_report.with_name('scorebook-extras-failure.png')))
        assert len(extras_geometry) == 2 and not any(row['failures'] for row in extras_geometry), (width, extras_geometry)
        scorebook_tables = p.locator('#g8dialog .gcc-scoreinnings table')
        scorebook_probe = scorebook_tables.evaluate_all("""tables => tables.map(table => {
            const columns = [...table.querySelectorAll('thead th')].slice(1);
            return {
                columns: columns.map(column => ({tab: getComputedStyle(column).fontVariantNumeric, overflow: column.scrollWidth - column.clientWidth})),
                cells: [...table.querySelectorAll('tbody td:not(:first-child)')].map(cell => cell.scrollWidth - cell.clientWidth).filter(value => value > 1)
            };
        })""")
        if len(scorebook_probe) != 4 or any(
            column['tab'] != 'tabular-nums' or column['overflow'] > 1
            for table in scorebook_probe for column in table['columns']
        ) or any(table['cells'] for table in scorebook_probe):
            print('SCOREBOOK_TABLE_DIAGNOSTIC', width, json.dumps(scorebook_probe, ensure_ascii=True), flush=True)
        assert len(scorebook_probe) == 4 and all(
            column['tab'] == 'tabular-nums' and column['overflow'] <= 1
            for table in scorebook_probe for column in table['columns']
        ) and not any(table['cells'] for table in scorebook_probe), width
    audit('Scorebook')
    print('PASS persistent React scorebook ownership',flush=True)
    resize_viewport(p, {'width':320,'height':850})
    assert p.locator('.gccDismissalRow:visible').count()>0
    assert p.locator('.gccDismissalRow[aria-hidden=true]').count()==p.locator('.gccDismissalRow').count()
    assert p.locator('.gccDismissalInline').first.evaluate("(e)=>getComputedStyle(e).clipPath")=='inset(50%)'
    ax=p.locator('.gcc-batting tbody tr:not(.gccDismissalRow)').first.aria_snapshot()
    first=p.locator('.gccDismissalInline').first.text_content()
    assert first and first in ax,(first,ax)
    jump = p.locator('[data-v9-scorebook=react] [data-action=scorebookJump]').last
    jump.focus()
    p.keyboard.press('Enter')
    assert p.evaluate("document.activeElement.id")=='gcc-book-1-bowling'
    assert p.locator('#g8dialog').evaluate('(e)=>e.scrollWidth <= e.clientWidth + 1')
    assert p.locator('#gcc-book-1-bowling').evaluate('e=>e.getBoundingClientRect().top < innerHeight')
    assert p.evaluate('document.documentElement.scrollWidth<=innerWidth')
    resize_viewport(p, {'width':1440,'height':850})
    assert p.locator('.gccDismissalRow:visible').count()==0
    assert p.locator('.gccDismissalInline').first.evaluate("(e)=>getComputedStyle(e).clipPath")=='none'
    print('PASS scorebook jump, focus and dismissals at phone and desktop widths')
    p.keyboard.press('Escape')
    assert p.evaluate("""() => {
        const match=GCC8.G.state.results[0];
        const parse=html=>new DOMParser().parseFromString(html,'text/html');
        const score=parse(GCC8.designResultCard({...match,round:null}));
        const header=parse(GCCV9.finalsHeader({year:2008,name:'The Grand Final',actions:[
            {label:'Final scorebook',action:'finalScorecard',args:['gf',0]},
            {label:'Close the season',action:'review',args:[],primary:true}
        ]}));
        return score.querySelector('[data-v9-result-score] .gccuiScoreContext').textContent.includes('Finals')
            && header.querySelector('[data-v9-finals-header] h1').textContent==='The Grand Final'
            && header.querySelector('[data-action=finalScorecard]').dataset.args==='["gf",0]';
    }""")
    print('PASS React result scorecard and finals header fixtures', flush=True)
    go('matchday')
    assert complete.locator(".g8seasoncomplete h2").evaluate("""title => {
        const rgb = colour => colour.match(/[0-9]+/g).slice(0,3).map(value => Number(value)/255);
        const luminance = colour => rgb(colour).map(value =>
            value <= 0.04045 ? value/12.92 : ((value+0.055)/1.055)**2.4)
            .reduce((sum, value, index) => sum + value*[0.2126,0.7152,0.0722][index], 0);
        const panel = title.closest('.g8seasoncomplete');
        const background = luminance(getComputedStyle(panel).backgroundColor);
        const foreground = luminance(getComputedStyle(title).webkitTextFillColor);
        return (Math.max(background, foreground)+0.05)/(Math.min(background, foreground)+0.05) >= 4.5;
    }"""), "League Complete headline contrast"
    audit('League Complete')
    complete.locator('[data-action=postSeason]').click()
    print('PASS React League Complete result and postseason actions', flush=True)
    stage = p.locator('#g8stage')
    if stage.get_attribute('data-view') == 'team':
        go('lodge')
        if stage.get_attribute('data-view') == 'season':
            go('postSeason')
    if stage.get_attribute('data-view') == 'finals':
        assert p.locator('#g8stage').get_attribute('data-v9-owner') == 'react'
        bracket = stage.locator('[data-v9-finals-bracket=react]')
        assert bracket.locator('[data-v9-knockout=react]').count() == 2
        review_player = stage.locator('[data-v9-management=react] [data-action=manageInspect]:visible')
        if review_player.count():
            review_player.first.click()
            assert p.locator('#g8dialog[open]').is_visible()
            p.keyboard.press('Escape')
        def play_final():
            stage.locator('[data-v9-finals-header] [data-action=simulateFinals]').click()
            toss = p.locator('#g8dialog [data-action=tossBat]:visible')
            if toss.count():
                toss.click()
            stage.locator('[data-v9-prematch] [data-action=matchSkip]').click()
        audit('Finals')
        play_final()
        assert bracket.locator('[data-v9-result-score=react]').count() == 2
        assert bracket.locator('[data-v9-result-score=react]').evaluate_all("es=>es.every(e=>Object.keys(e).some(k=>k.startsWith('__reactFiber$')))")
        stage.locator('[data-v9-finals-header] [data-action=advanceFinals]').click()
        assert bracket.locator('[data-v9-knockout=react]').count() == 1
        play_final()
        assert stage.locator('[data-v9-result-score=react]').count() == 1
        assert stage.locator('[data-v9-result-score=react]').evaluate("e=>Object.keys(e).some(k=>k.startsWith('__reactFiber$'))")
        stage.locator('[data-v9-finals-header] [data-action=finalScorecard]').click()
        assert p.locator('#g8dialog [data-v9-scorebook=react]').is_visible()
        p.keyboard.press('Escape')
        stage.locator('[data-v9-finals-header] [data-action=review]').click()
        assert stage.get_attribute('data-view') == 'review'
        print('PASS live React finals bracket, Grand Final scorebook and season review', flush=True)
    else:
        assert stage.get_attribute('data-view') == 'review'
        print('PASS eliminated-club transition to season review', flush=True)
    assert p.locator('#g8stage').get_attribute('data-v9-owner') == 'react'
    review = stage.locator('[data-v9-season-review=react]')
    assert review.get_by_role('heading').is_visible()
    assert stage.locator('.g8reviewsummary .g8metrics > div').count() == 2
    review_analysis = stage.locator('[data-v9-season-analysis=react]')
    assert review_analysis.evaluate("e => Object.keys(e).some(k=>k.startsWith('__reactFiber$'))")
    assert review_analysis.locator('dd').all_text_contents() == p.evaluate("GCC8.seasonAnalysisData().rows.flatMap(r=>r.metrics.map(m=>m.value))")
    stage.get_by_text('What to take into next season', exact=True).click()
    assert review_analysis.is_visible()
    audit('Season review')
    compare_cards = stage.locator('[data-v9-season-plan=react] .g8compare')
    assert compare_cards.count() > 0
    assert compare_cards.evaluate_all("""cards => cards.every(card => {
        const css = getComputedStyle(card);
        return parseFloat(css.paddingInlineStart) >= 8 && parseFloat(css.paddingInlineEnd) >= 8;
    })""")
    assert not any(
        panel["panel"].split().count("g8compare")
        for row in layout_rows if row["screen"] == "Season review"
        for panel in row["tightPanels"]
    )
    print('PASS persistent React Season Analysis in review', flush=True)
    contributors=stage.locator('[data-v9-season-contributors=react]')
    assert contributors.evaluate("e=>Object.keys(e).some(k=>k.startsWith('__reactFiber$'))")
    assert contributors.locator('.g8statrow span').all_text_contents()==p.evaluate("()=>{const d=GCC8.seasonContributorsData();return [...d.bat,...d.bowl].map(r=>r.name)}")
    stage.get_by_role('button',name='Full player stats').click()
    assert p.locator('#g8dialog[open]').is_visible()
    assert p.locator('#g8dialog [data-v9-player-stats=react]').first.evaluate("e=>Object.keys(e).some(k=>k.startsWith('__reactFiber$'))")
    p.keyboard.press('Escape')
    stage.get_by_role('button',name='Club archive').click()
    assert p.locator('#g8stage').get_attribute('data-v9-owner') == 'react'
    archive = stage.locator('[data-v9-history=react]')
    assert archive.locator('.gccHistorySeason').count() == 1
    audit('Club history')
    archive.get_by_text('League records & club legends',exact=True).click()
    records=archive.locator('[data-v9-history-records=react]')
    assert records.evaluate("e=>Object.keys(e).some(k=>k.startsWith('__reactFiber$'))")
    assert sorted(records.locator('.gccHistoryRecord b').all_text_contents()) == sorted(p.evaluate("GCC8.historyData().records.map(r=>r.name)"))
    archive.get_by_role('button',name='Open 2008 season').click()
    assert p.locator('#g8dialog[open]').is_visible()
    audit('Archived season')
    season=p.locator('#g8dialog [data-v9-archive-season=react]')
    assert season.evaluate("e=>Object.keys(e).some(k=>k.startsWith('__reactFiber$'))")
    assert season.locator('tbody th').all_text_contents()==p.evaluate("GCC8.archiveSeasonData(GCC8.G.state.dynasty.history[0]).stats.map(r=>r.name)")
    assert season.locator('tbody td').all_text_contents()==p.evaluate("GCC8.archiveSeasonData(GCC8.G.state.dynasty.history[0]).stats.flatMap(r=>[r.matches,r.runs,r.wickets].map(String))")
    p.keyboard.press('Escape')
    archive.get_by_role('button',name='Return to career').click()
    assert review.is_visible()
    assert p.evaluate("""() => {
        const markup=GCCV9.legacy({metrics:[['Titles',2]],losses:20,rating:500,stadium:''});
        const legacy=new DOMParser().parseFromString(markup,'text/html').querySelector('[data-v9-legacy=react]');
        return legacy.querySelector('[data-action=archive]') && legacy.textContent.replace(/\\s/g,'').includes('500/1000');
    }""")
    print('PASS live React archive and Legacy render fixture', flush=True)
    review.get_by_role('button',name='Build your 2009 squad').click()
    assert stage.get_attribute('data-view') == 'dynasty'
    print('PASS React season review, player stats and offseason handoff', flush=True)
    offseason_development = stage.locator('.g8annualdevelopment [data-v9-development]')
    if offseason_development.count():
        assert offseason_development.evaluate("""panel => {
            const box = panel.getBoundingClientRect();
            const heading = panel.querySelector('h3').getBoundingClientRect();
            return heading.left - box.left >= 12 && box.right - heading.right >= 12;
        }""")
    audit('Offseason overview')
    overview = stage.locator('[data-v9-offseason=react]')
    assert overview.locator('.g8metrics > div').count() == 3
    assert stage.locator('[data-v9-offseason-steps] [aria-current=step]').count() == 1
    overview.get_by_role('button',name='Manage players').click()
    assert stage.locator('.g8manageworkspace').is_visible()
    assert stage.get_attribute('data-v9-owner') == 'react'
    audit('Manage players')
    managed = stage.locator('[data-v9-managed-players=react]')
    count = managed.locator('.g8managerow').count()
    assert count > 0
    release = managed.locator('[data-action=release]:enabled').first
    assert release.count()
    release.click()
    dialog = p.locator('#g8dialog [data-v9-release=react]')
    assert dialog.evaluate("e=>Object.keys(e).some(k=>k.startsWith('__reactFiber$'))")
    audit('Release review')
    assert dialog.locator('.g8consequences strong').count() == 2
    dialog.get_by_role('button',name='Keep player').click()
    assert managed.locator('.g8managerow').count() == count
    assert release.evaluate('element=>element===document.activeElement')
    print('PASS React offseason release review, cancel and roster focus', flush=True)
    managed.locator('[data-action=trade]').first.click()
    audit('Trade offer')
    trade = p.locator('#g8dialog')
    builder = trade.locator('[data-v9-trade-builder=react]')
    assert builder.evaluate("e=>Object.keys(e).some(k=>k.startsWith('__reactFiber$'))")
    assert builder.locator('[data-action=propose]').is_disabled()
    target = builder.locator('[data-input=tradeTarget]')
    incoming = target.locator('option[value]:not([value=""]):not([disabled])').first.get_attribute('value')
    target.select_option(incoming)
    assert target.evaluate('element=>element===document.activeElement')
    assert builder.locator('[data-action=propose]').is_enabled()
    offer = trade.locator('[data-input=tradeOffer]').input_value()
    trade.locator('[data-action=propose]').click()
    exchange = trade.locator('[data-v9-trade-review=react]')
    assert exchange.evaluate("e=>Object.keys(e).some(k=>k.startsWith('__reactFiber$'))")
    audit('Trade review')
    assert exchange.locator('.g8exchangereview > section > .g8eyebrow').all_text_contents() == ['You give', 'You receive']
    assert exchange.locator('.gccTradeEffects,.g8tradeeffects,.gccTradeBudget').count() == 0
    exchange.get_by_role('button',name='Edit trade').click()
    assert target.input_value() == incoming and trade.locator('[data-input=tradeOffer]').input_value() == offer
    assert p.evaluate("""() => {
        const parse=html=>new DOMParser().parseFromString(html,'text/html');
        const accepted=parse(GCCV9.tradeOutcome({accepted:true,message:'The club accepted.',
            incoming:['Incoming player'],outgoing:['Outgoing player'],picksGiven:['R2'],
            picksReceived:['R1'],partner:'Other club',tradesRemaining:1,departuresRemaining:2}));
        const declined=parse(GCCV9.tradeOutcome({accepted:false,message:'The club declined.'}));
        return accepted.querySelector('[data-v9-trade-outcome=accepted] .g8consequences').textContent.includes('Incoming player')
            && accepted.body.textContent.includes('Round 1 pick')
            && accepted.querySelector('[role=status]').textContent==='The club accepted.'
            && declined.querySelector('[data-v9-trade-outcome=declined] [data-action=editTrade]');
    }""")
    builder.locator('[data-action=propose]').click()
    confirmation = exchange.locator('[data-action=confirmTrade]')
    if confirmation.is_enabled():
        confirmation.click()
        outcome = trade.locator('[data-v9-trade-outcome]')
        assert outcome.evaluate("e=>Object.keys(e).some(k=>k.startsWith('__reactFiber$'))")
        assert outcome.get_by_role('status').is_visible()
        print('PASS live React trade outcome: ' + outcome.get_attribute('data-v9-trade-outcome'), flush=True)
    else:
        print('PASS React trade outcome fixtures; live offer blocked by existing rules', flush=True)
    p.keyboard.press('Escape')
    assert managed.locator('.g8managerow').count() == count
    print('PASS React trade review and editing preserves the offer and roster', flush=True)
    if options.require_annual_draft and count == 15:
        if options.full_career:
            release = managed.locator('[data-action=release]:enabled').filter(visible=True)
            safe_id = release.evaluate_all("""buttons => buttons.map(button => JSON.parse(button.dataset.args)[0])
                .find(id => !GCC8.R.isKeeper(GCC8.G.byId(id)))""")
            assert safe_id, "Release a non-keeper for the endurance career"
            release = managed.locator(f'[data-action=release][data-args="[{safe_id}]"]')
        release.click()
        p.locator('#g8dialog [data-v9-release] [data-action=confirmRelease]').click()
        assert managed.locator('.g8managerow').count() == 14
    stage.get_by_role('button',name='Back to overview').click()
    if overview.get_by_role('button',name='Continue to draft draw').count():
        overview.get_by_role('button',name='Continue to draft draw').click()
        confirm_draw = p.locator('#g8dialog [data-v9-draw-review=react]')
        assert confirm_draw.evaluate("e=>Object.keys(e).some(k=>k.startsWith('__reactFiber$'))")
        assert confirm_draw.get_by_role('button',name='Confirm list · reveal order').is_visible()
        confirm_draw.get_by_role('button',name='Confirm list · reveal order').click()
        assert stage.get_attribute('data-v9-owner') == 'react'
        draw = stage.locator('[data-v9-draw=react]')
        assert draw.locator('.g8orderhidden').count() == 8
        assert draw.locator('h3').count() == 0
        go('revealAll')
        assert draw.locator('.g8orderhidden').count() == 0
        assert draw.locator('.g8orderrank b').all_text_contents() == [str(rank) for rank in range(1,9)]
        expected = p.evaluate("""() => {
            const state=GCC8.G.state;
            return state.dynasty.offseason.lottery.map(abbr=>state.league.find(club=>club.abbr===abbr).name);
        }""")
        assert draw.locator('.g8orderidentity h3').all_text_contents() == expected
        assert draw.locator('.g8ordermine').count() == 1
        assert stage.get_by_role('button',name='Trade after the draw').is_visible()
        assert stage.locator('[data-v9-offseason-steps] [aria-current=step]').inner_text().find('Draft room') >= 0
        audit('Annual draft draw')
        print('PASS React offseason overview to annual draft draw', flush=True)
    else:
        assert overview.get_by_role('button',name='Keep squad · review XI').is_enabled()
        print('PASS React offseason full-squad overview', flush=True)
    assert p.evaluate("""() => {
        const players=Array.from({length:16},(_,id)=>({id,name:'Player '+id,overall:80,role:'Batter'}));
        const parse=html=>new DOMParser().parseFromString(html,'text/html');
        const overfull=parse(GCCV9.finalSquad({players,ready:false}));
        const full=parse(GCCV9.finalSquad({players:players.slice(0,15),ready:false}));
        const lodged=parse(GCCV9.finalSquad({players:players.slice(0,15),ready:true}));
        const cut=parse(GCCV9.finalCut({id:4,count:16}));
        return overfull.querySelectorAll('[data-action=finalCut]').length===16
            && overfull.querySelector('[data-action=lodgeList]').disabled
            && !full.querySelector('[data-action=lodgeList]').disabled
            && lodged.querySelector('[data-action=annualTeam]')
            && cut.querySelector('[data-action=confirmFinalCut]').dataset.args==='[4]';
    }""")
    annual_draft = stage.locator('[data-action=annualDraft]:enabled:visible')
    if options.require_annual_draft:
        assert annual_draft.count(), 'Expected an annual draft after creating a vacancy'
    if annual_draft.count():
        annual_draft.click()
        audit('Annual draft room')
        assert stage.get_attribute('data-v9-owner') == 'react'
        picks = 0
        for _ in range(15):
            if stage.get_attribute('data-view') == 'team':
                break
            go('skipPick')
            if stage.get_attribute('data-view') == 'team':
                break
            if options.full_career and not p.evaluate("GCC8.roster().some(GCC8.R.isKeeper)"):
                keeper = p.evaluate("GCC8.read.freeAgents().map(GCC8.G.byId).find(GCC8.R.isKeeper)?.id")
                assert keeper, "A keeper must be available to fill the vacancy"
                go('draftPlayer', keeper)
            else:
                stage.locator('[data-action=draftPlayer]:enabled').first.click()
            picks += 1
        assert picks > 0
        assert p.evaluate('GCC8.G.state.teams[GCC8.G.state.userClub.abbr].length') == 15
        print(f'PASS live annual draft: {picks} user picks and a 15-player squad', flush=True)
    else:
        overview.get_by_role('button',name='Keep squad · review XI').click()
    assert stage.get_attribute('data-view') == 'team'
    assert stage.locator('[data-v9-selection=react] h1').text_content() == 'Name your XI'
    print('PASS final-squad render states and live second-season XI handoff', flush=True)
    # Verify development from live season transition, then dispatch a real commitment.
    go('teamAnalysis')
    development=p.locator('#g8dialog [data-v9-development]')
    expected=p.evaluate('GCC8.developmentData()')
    assert expected and development.evaluate("e=>Object.keys(e).some(k=>k.startsWith('__reactFiber$'))")
    if development.locator('.gccDevAll > summary').count(): development.locator('.gccDevAll > summary').click()
    assert development.locator('[data-v9-development-row]').count()==len(expected['rows'])
    p.keyboard.press('Escape')
    pid=p.evaluate('GCC8.roster().find(p=>GCC8.managementPlayerData(p)?.choices)?.id')
    assert pid
    go('manageInspect',pid)
    management=p.locator('#g8dialog [data-v9-player-management]')
    assert management.evaluate("e=>Object.keys(e).some(k=>k.startsWith('__reactFiber$'))")
    management.locator('.g8commitmentoptions summary').click()
    commitment=management.get_by_role('button',name='Commit to a three-match run')
    assert commitment.is_enabled()
    commitment.click()
    assert p.evaluate('(id)=>GCC8.managementState().players[id].promise?.status',pid)=='active'
    assert management.locator('.g8commitment.active').is_visible()
    assert management.locator('.g8commitmentoptions').count()==0
    p.keyboard.press('Escape')
    print('PASS live returning-player development and management commitment dispatch',flush=True)

    if options.full_career:
        endurance = Path(__file__).with_name("career_endurance.js").read_text()
        for year in range(2009, 2027):
            p.evaluate(endurance, year)
            assert not errors, errors
            print(f"PASS {year} regular season, postseason and career transition", flush=True)
            if options.native_storage and year in (2012, 2019, 2026):
                p.wait_for_function("!GCC8.read.savePending() && GCC8.hasStoredSave()")
                snapshot = "() => [GCC8.G.state.userClub.abbr,GCC8.G.state.year,GCC8.G.state.dynasty.history.map(row=>row.year)]"
                expected = p.evaluate(snapshot)
                p.reload(wait_until="domcontentloaded")
                p.wait_for_function("GCC8.read.storageReady()")
                go("continue")
                assert p.evaluate(snapshot) == expected
                assert stage.get_attribute("data-view") == ("legacy" if year == 2026 else "team")
                print(f"PASS native career reload after {year}", flush=True)
        audit("Legacy")
        legacy=stage.locator('[data-v9-legacy=react]')
        for width in (320,390,420,480,600,620,621,700,768,850,960,1024,1280,1440):
            resize_viewport(p,{'width':width,'height':850})
            geometry=legacy.evaluate("""e=>({overflow:e.scrollWidth-e.clientWidth,page:document.documentElement.scrollWidth-innerWidth,panels:[...e.querySelectorAll('.gccHistoryLegacyBody,.gccHistorySummary,.gccHistoryMetrics>div,.gccLegacyRating')].map(n=>({class:n.className,text:n.textContent.trim().slice(0,100),width:n.clientWidth,overflow:n.scrollWidth-n.clientWidth,border:getComputedStyle(n).borderBottomWidth})),buttons:[...e.querySelectorAll('button')].map(n=>({height:n.getBoundingClientRect().height,overflow:n.scrollWidth-n.clientWidth}))})""")
            assert geometry['overflow']<=1 and geometry['page']<=1 and all(n['overflow']<=1 and n['border']=='2px' for n in geometry['panels']) and all(n['height']>=48 and n['overflow']<=1 for n in geometry['buttons']),(width,geometry)
            print('PASS live completed career presentation',width,flush=True)
        legacy.get_by_role('button',name='Read your history').click()
        history=stage.locator('[data-v9-history=react]')
        assert history.locator('.gccHistorySeason').count()==19
        assert sorted(history.locator('.gccHistorySeason>header>strong').all_text_contents())==[str(year) for year in range(2008,2027)]
        for width in (320,390,600,768,1024,1440):
            resize_viewport(p,{'width':width,'height':850})
            assert history.evaluate("e=>e.scrollWidth<=e.clientWidth+1&&document.documentElement.scrollWidth<=innerWidth"),width
            print('PASS populated nineteen-season archive',width,flush=True)
        history.get_by_role('button',name='Open 2026 season').click()
        season=p.locator('#g8dialog [data-v9-archive-season=react]')
        assert season.locator('tbody th').all_text_contents()==p.evaluate("GCC8.archiveSeasonData(GCC8.G.state.dynasty.history.find(row=>row.year===2026)).stats.map(r=>r.name)")
        assert season.locator('tbody td').all_text_contents()==p.evaluate("GCC8.archiveSeasonData(GCC8.G.state.dynasty.history.find(row=>row.year===2026)).stats.flatMap(r=>[r.matches,r.runs,r.wickets].map(String))")
        p.keyboard.press('Escape')
        history.get_by_role('button',name='Return to career').click()
        assert legacy.is_visible()
        assert not errors,errors
        print('PASS completed career archive, last season scorebook and return navigation',flush=True)
        if options.layout_report:
            write_report(options.layout_report, layout_rows)
            assert not layout_problems, layout_problems
        b.close()
        raise SystemExit(0)

    # Reproduce the captured finals decision state after the live journey.
    fixture = Path(__file__).with_name("finals-ui.html.part").read_text()
    p.evaluate("""markup => {
        const stage = document.querySelector("#g8stage");
        stage.dataset.view = "finals";
        stage.innerHTML = markup;
        stage.querySelectorAll(".g8dressingroom details").forEach(details => details.open = true);
    }""", fixture)
    p.evaluate("""() => {
        const room=document.querySelector('#g8stage .g8dressingroom');
        const player=GCC8.G.byId((GCC8.G.state.dynasty.previousXI?.ids||GCC8.G.state.teams[GCC8.G.state.userClub.abbr])[0]);
        const decisions=Array.from({length:4},(_,i)=>({
            id:player.id+i,name:i?'Player '+i:player.name,text:'Fitness review',detail:'Check availability',
        }));
        room.outerHTML=GCCV9.managementBrief({decisions,conditions:'Check the pitch.'});
    }""")
    room = p.locator('[data-v9-management=react]')
    room.locator('summary').click()
    assert room.locator('[data-action=manageInspect]:visible').count() == 4
    assert room.locator('.g8conditionbrief').inner_text() == 'Check the pitch.'
    for width, direction in ((320, "column"), (390, "column"), (768, "row"), (1440, "row")):
        resize_viewport(p, {"width": width, "height": 850})
        buttons = p.locator(".gccuiFinals .g8dressingroom .g8decisionline > button:visible")
        assert buttons.count() >= 4
        assert buttons.evaluate_all("""(buttons, direction) => buttons.every(button => {
            const label = document.createRange();
            label.selectNodeContents(button.querySelector("span"));
            return getComputedStyle(button.parentElement).flexDirection === direction
                && label.getClientRects().length === 1 && button.getBoundingClientRect().height >= 44;
        })""", direction), f"Finals squad decisions at {width}px"
    print("PASS finals squad decisions across four widths")
    assert not errors,errors
    print('PASS club heading alignment, Signing Week, mobile draft controls, XI geometry and focus')

    if options.layout_report:
        write_report(options.layout_report, layout_rows)
        assert not layout_problems, layout_problems
    b.close()

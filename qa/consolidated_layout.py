from pathlib import Path
import argparse
import json
from playwright.sync_api import sync_playwright

parser = argparse.ArgumentParser(description="Check responsive layouts against career fixtures without changing the playable")
parser.add_argument("--build", type=Path, default=Path("qa/candidates/v116-authenticity-candidate.html"))
parser.add_argument("--fixtures", type=Path, default=Path("qa/consolidated-checks/v8_markup_snapshot.json"))
args = parser.parse_args()
if not args.build.is_file() or not args.fixtures.is_file():
    parser.error("Build and fixture files must exist")
fixtures = json.loads(args.fixtures.read_text())
build = args.build.resolve().as_uri()
contrast = r"""el => {
    const rgb = css => css.match(/[\d.]+/g).map(Number);
    const chain = [];
    for (let node = el; node; node = node.parentElement) chain.unshift(node);
    const blend = (fg, bg) => bg.map((v, i) => fg[i]*(fg[3]??1)+v*(1-(fg[3]??1)));
    const bg = chain.reduce((c, node) => blend(rgb(getComputedStyle(node).backgroundColor), c), [255,255,255]);
    const fg = blend(rgb(getComputedStyle(el).color), bg);
    const luminance = color => color.map(v=>v/255).map(v=>v<=.04045?v/12.92:((v+.055)/1.055)**2.4)
        .reduce((sum,v,i)=>sum+v*[.2126,.7152,.0722][i],0);
    const sorted = [luminance(bg),luminance(fg)].sort((a,b)=>b-a);
    return (sorted[0]+.05)/(sorted[1]+.05);
}"""

with sync_playwright() as pw:
    browser = pw.chromium.launch()
    for width in (320, 390, 768, 1024, 1440):
        page = browser.new_page(viewport={'width': width, 'height': 900}, reduced_motion='reduce')
        page.goto(build)
        for state in ('home', 'clubs-club', 'recruit', 'draft', 'team', 'season-prepare', 'finals', 'dynasty-market'):
            fixture = fixtures[state]
            page.evaluate("""([state,fixture]) => {
              const stage = document.querySelector('#g8stage');
              const dialog = document.querySelector('#g8dialog');
              if (dialog.open) dialog.close();
              stage.dataset.view = state.split('-')[0];
              document.querySelector('#g8hud').innerHTML = fixture.hud;
              stage.innerHTML = fixture.stage;
              if (fixture.dialog) {
                dialog.dataset.prompt = fixture.prompt || '';
                document.querySelector('#g8dialogContent').innerHTML = fixture.dialog;
                dialog.showModal();
              }
            }""", [state,fixture])
            page.evaluate("async()=>{await document.fonts.ready;await new Promise(requestAnimationFrame);await new Promise(requestAnimationFrame);}")
            assert page.evaluate('document.documentElement.scrollWidth <= innerWidth + 1'), (width, state)
            if state == 'home' and 561 <= width <= 1099:
                assert page.locator('.gccBrandTitle').evaluate(
                    "el => getComputedStyle(el).gridTemplateColumns.split(' ').length") == 1
            if state == 'clubs-club':
                heads = page.locator('.g8clubbrief > .g8sheet > .g8briefhead')
                assert heads.count() == 2, (width, 'club guide headers')
                assert heads.locator('.g8eyebrow').all_text_contents() == ['HOME GROUND','BUILD YOUR SIDE']
                a,b = [h.bounding_box() for h in heads.all()]
                assert a and b, (width, 'visible club guide headers')
                if b['x'] >= a['x'] + a['width'] - 1:
                    assert abs(a['y']-b['y']) <= 1, (width, 'misaligned guide headers',a,b)
                else:
                    assert b['y'] >= a['y']+a['height']-1, (width, 'overlapping guide headers',a,b)
            if state == 'recruit':
                wire = page.locator('.gccQuietWire')
                wire.wait_for()
                for label in wire.locator('strong, span, em').all():
                    assert label.evaluate(contrast) >= 4.5, (width, label.inner_text())
                days = page.locator('.g8days')
                assert days.locator('span').count() == 5
                assert days.evaluate("el => el.scrollWidth <= el.clientWidth + 1")
                assert days.locator('span').last.evaluate(
                    'el => el.getBoundingClientRect().right <= innerWidth')
            if state == 'draft':
                companion = page.locator('.gccuiDraftGrid > .gccuiCompanion')
                header = companion.locator(':scope > .gccuiClubHead')
                body = companion.locator(':scope > .gccuiCompanionBody')
                assert header.count() == body.count() == 1, (width, 'draft panel structure')
                assert header.evaluate("el => Math.abs(el.getBoundingClientRect().width - el.parentElement.clientWidth) <= 1"), (width, 'club header gap')
                assert body.evaluate("el => el.scrollWidth <= el.clientWidth + 1"), (width, 'draft roster overflow')
                assert header.evaluate("el => el.scrollWidth <= el.clientWidth + 1"), (width, 'club header overflow')
                if width >= 1100:
                    assert body.evaluate("el => getComputedStyle(el).overflowY === 'auto'"), (width, 'roster scroll')
            if state == 'dynasty-market' and width <= 520:
                actions = page.locator('.gccuiOffseasonActions .g8actions')
                if actions.count():
                    assert actions.first.evaluate(
                        "el => getComputedStyle(el).gridTemplateColumns.split(' ').length") == 1
            if state == 'finals':
                summary = page.locator('.g8dressingroom > .g8disclosure > summary')
                assert summary.count() == 1 and summary.is_visible()
                assert summary.evaluate("el => getComputedStyle(el).backgroundImage === 'none'")
                assert summary.evaluate(contrast) >= 4.5, (width,'finals disclosure contrast')
                assert summary.locator('span').evaluate(contrast) >= 4.5, (width,'finals disclosure icon contrast')
                assert page.locator('.g8dressingroom > header > .g8eyebrow').evaluate(contrast) >= 4.5, (width,'finals section label contrast')
            if state == 'season-prepare':
                assert page.locator('.g8modalbody').is_visible()
                tactics = page.locator('#g8dialog .gccMatchTactics')
                assert tactics.count() == 1 and tactics.is_visible(), (width, 'missing tactics')
                assert tactics.locator('h3').text_content().strip() == 'Match tactics'
                selects = tactics.locator('select')
                assert selects.count() == 3
                for control in selects.all():
                    assert control.evaluate("el => el.getBoundingClientRect().height >= 44 && el.scrollWidth <= el.clientWidth + 1"), (width, 'tactics control geometry',control.get_attribute('id'))
                    assert control.locator('option').all_text_contents() == ['Match-ups','Hold the rate','Hunt wickets']
                for label in page.locator('#g8dialog .g8previewvenue h3, #g8dialog .gccPreviewSection > summary, #g8dialog .gccTacticsGrid label').all():
                    assert label.evaluate(contrast) >= 4.5, (width, label.inner_text())
                assert page.locator('.g8modalbody').evaluate("el => el.scrollWidth <= el.clientWidth + 1")
        print(f'PASS {width}px: Home, club guide, signings, draft, XI, Match Preview, finals and offseason')
        page.close()

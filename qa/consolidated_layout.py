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
        for state in ('home', 'recruit', 'draft', 'team', 'season-prepare', 'dynasty-market'):
            fixture = fixtures[state]
            page.evaluate("""fixture => {
              const stage = document.querySelector('#g8stage');
              const dialog = document.querySelector('#g8dialog');
              if (dialog.open) dialog.close();
              document.querySelector('#g8hud').innerHTML = fixture.hud;
              stage.innerHTML = fixture.stage;
              if (fixture.dialog) {
                dialog.dataset.prompt = 'prepare';
                document.querySelector('#g8dialogContent').innerHTML = fixture.dialog;
                dialog.showModal();
              }
            }""", fixture)
            assert page.evaluate('document.documentElement.scrollWidth <= innerWidth + 1'), (width, state)
            if state == 'home' and 561 <= width <= 1099:
                assert page.locator('.gccBrandTitle').evaluate(
                    "el => getComputedStyle(el).gridTemplateColumns.split(' ').length") == 1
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
            if state == 'season-prepare':
                assert page.locator('.g8modalbody').is_visible()
                for label in page.locator('#g8dialog .g8previewvenue h3, #g8dialog .gccPreviewSection > summary, #g8dialog .gccuiCaptaincyGrid label').all():
                    assert label.evaluate(contrast) >= 4.5, (width, label.inner_text())
                assert page.locator('.g8modalbody').evaluate("el => el.scrollWidth <= el.clientWidth + 1")
        print(f'PASS {width}px: Home, signings, draft, XI, Match Preview and offseason')
        page.close()

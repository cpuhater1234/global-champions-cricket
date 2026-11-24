from pathlib import Path
import json
from playwright.sync_api import sync_playwright

fixtures = json.loads(Path('qa/consolidated-checks/v8_markup_snapshot.json').read_text())
build = Path('qa/candidates/v116-authenticity-candidate.html').resolve().as_uri()
with sync_playwright() as pw:
    browser = pw.chromium.launch()
    for width in (320, 390, 768, 1024, 1440):
        page = browser.new_page(viewport={'width': width, 'height': 900}, reduced_motion='reduce')
        page.goto(build)
        for state in ('home', 'recruit', 'team', 'season-prepare', 'dynasty-market'):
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
                days = page.locator('.g8days')
                assert days.locator('span').count() == 5
                assert days.evaluate("el => el.scrollWidth <= el.clientWidth + 1")
                assert days.locator('span').last.evaluate(
                    'el => el.getBoundingClientRect().right <= innerWidth')
            if state == 'dynasty-market' and width <= 520:
                actions = page.locator('.gccuiOffseasonActions .g8actions')
                if actions.count():
                    assert actions.first.evaluate(
                        "el => getComputedStyle(el).gridTemplateColumns.split(' ').length") == 1
            if state == 'season-prepare':
                assert page.locator('.g8modalbody').is_visible()
                assert page.locator('.g8modalbody').evaluate("el => el.scrollWidth <= el.clientWidth + 1")
        print(f'PASS {width}px: Home, signings, XI, Match Preview and offseason')
        page.close()

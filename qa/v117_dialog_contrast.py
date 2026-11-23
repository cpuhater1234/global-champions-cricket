from pathlib import Path
from captaincy_layer_v116 import temporary_release_server
from playwright.sync_api import sync_playwright

html = Path('qa/candidates/v116-authenticity-candidate.html').read_bytes()
save = Path('qa/results/v117-checkpoints/xi.json').read_text()
effective_contrast = r"""element => {
    const toChannels = value => value.match(/[\d.]+/g).map(Number);
    let rgb = [255, 255, 255];
    const chain = [];
    for (let node = element; node; node = node.parentElement) chain.unshift(node);
    for (const node of chain) {
        const style = getComputedStyle(node);
        const [r,g,b,a=1] = toChannels(style.backgroundColor);
        rgb = [r,g,b].map((channel,i) => channel*a + rgb[i]*(1-a));
    }
    const [r,g,b,a=1] = toChannels(getComputedStyle(element).color);
    const text = [r,g,b].map((channel,i) => channel*a + rgb[i]*(1-a));
    const light = values => values.map(c=>c/255)
        .map(c=>c<=.04045?c/12.92:((c+.055)/1.055)**2.4)
        .reduce((sum,c,i)=>sum+c*[.2126,.7152,.0722][i],0);
    const levels = [light(text),light(rgb)].sort((a,b)=>b-a);
    return (levels[0]+.05)/(levels[1]+.05);
}"""

with temporary_release_server(html) as url, sync_playwright() as playwright:
    browser = playwright.chromium.launch()
    for width in (320, 390, 1440):
        page = browser.new_page(viewport={'width':width, 'height':900}, reduced_motion='reduce')
        errors = []
        page.on('pageerror', lambda error: errors.append(str(error)))
        page.goto(url)
        page.evaluate("raw => localStorage.setItem('gcc_dynasty_v8',raw)",save)
        page.reload()
        page.get_by_role('button',name='Continue career').click()
        lodge = page.locator('#g8stage [data-action="lodge"]')
        if lodge.is_visible():
            lodge.click()
        guide = page.locator('.gccuiMatchdayInfo')
        day_summary = guide.locator('summary').filter(has_text='Ground & conditions')
        assert day_summary.evaluate(effective_contrast) >= 4.5
        day_summary.press('Enter')
        assert guide.locator('.g8conditionread').first.is_visible()
        page.locator('#g8stage [data-action="prepare"]').first.click()
        preview = page.get_by_role('dialog',name='Match preview')
        preview.wait_for()
        assert preview.locator('.g8modalbody').evaluate(
            "el => getComputedStyle(el).backgroundColor") == 'rgb(238, 233, 239)'
        assert preview.locator('.g8previewround').evaluate(effective_contrast) >= 4.5
        assert preview.get_by_role('button',name='Change XI').evaluate(effective_contrast) >= 4.5
        for summary in preview.locator('.g8disclosure>summary').all():
            assert summary.evaluate(effective_contrast) >= 4.5
            summary.press('Enter')
            assert summary.evaluate("el => el.parentElement.open")
            assert summary.evaluate(effective_contrast) >= 4.5
            summary.press('Enter')
        assert not errors,errors
        print(f'PASS {width}px: native Matchday and Match Preview disclosure contrast')
        page.close()

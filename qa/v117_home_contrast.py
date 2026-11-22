from pathlib import Path
from playwright.sync_api import sync_playwright
from captaincy_layer_v116 import temporary_release_server

build = Path('qa/candidates/v116-authenticity-candidate.html').read_bytes()
raw = Path('qa/results/v117-checkpoints/xi.json').read_text()
with temporary_release_server(build) as url, sync_playwright() as pw:
    browser = pw.chromium.launch()
    for width in (1440, 390, 320):
        context = browser.new_context(viewport={'width': width, 'height': 900}, reduced_motion='reduce')
        page = context.new_page()
        errors = []
        page.on('pageerror', lambda error: errors.append(str(error)))
        page.goto(url)
        page.evaluate("(raw) => localStorage.setItem('gcc_dynasty_v8',raw)", raw)
        page.reload()
        button = page.get_by_role('button', name='Continue career')
        button.wait_for()
        def contrast(state):
            result = button.evaluate("""button => {
                const cs=getComputedStyle(button), bg=cs.backgroundColor.match(/[\\d.]+/g).slice(0,3).map(Number);
                const lum=rgb=>rgb.map(v=>v/255).map(v=>v<=.04045?v/12.92:((v+.055)/1.055)**2.4)
                    .reduce((sum,v,i)=>sum+v*[.2126,.7152,.0722][i],0);
                return [...button.querySelectorAll('span')].map(span=>{
                    const s=getComputedStyle(span), opacity=Number(s.opacity)*Number(cs.opacity);
                    const text=s.color.match(/[\\d.]+/g).slice(0,3).map(Number);
                    const fg=text.map((x,i)=>x*opacity+bg[i]*(1-opacity));
                    const l=[lum(fg),lum(bg)].sort((a,b)=>b-a);
                    return {text:span.textContent,ratio:(l[0]+.05)/(l[1]+.05),fg:bg,fill:s.color};
                });
            }""")
            assert result and all(item['ratio']>=4.5 for item in result), (width,state,result)
            print(f'PASS {width}px {state}: {result}',flush=True)
        contrast('normal')
        button.hover()
        contrast('hover')
        assert page.evaluate('document.documentElement.scrollWidth<=innerWidth')
        button.click()
        assert page.evaluate("() => GCC8.ui.view !== 'home'")
        assert not errors,errors
        context.close()

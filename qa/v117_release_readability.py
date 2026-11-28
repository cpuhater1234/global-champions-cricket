"""P0 readability: contrast, live keyboard, empty states.

The layout audit already covers geometry and modal focus. This checks the
three remaining items on PLAY_v117.html.
"""
from pathlib import Path
import json
import os
from playwright.sync_api import sync_playwright

root = Path.cwd()
build = root / os.getenv('GCC_LAYOUT_BUILD', 'PLAY_v117.html')
fixtures_path = Path(os.getenv('GCC_LAYOUT_FIXTURES', ''))
failures = []

INSTALL = r"""() => {
  const parse = c => {
    const m = String(c).match(/rgba?\(([\d.]+),\s*([\d.]+),\s*([\d.]+)(?:,\s*([\d.]+))?\)/);
    return m ? {r:+m[1], g:+m[2], b:+m[3], a:m[4] === undefined ? 1 : +m[4]} : null;
  };
  const mix = (fg, bg) => {
    const a = fg.a + bg.a * (1 - fg.a);
    if (a <= 0) return bg;
    return {
      r: (fg.r * fg.a + bg.r * bg.a * (1 - fg.a)) / a,
      g: (fg.g * fg.a + bg.g * bg.a * (1 - fg.a)) / a,
      b: (fg.b * fg.a + bg.b * bg.a * (1 - fg.a)) / a,
      a
    };
  };
  const lum = c => {
    const f = v => { v /= 255; return v <= 0.04045 ? v / 12.92 : ((v + 0.055) / 1.055) ** 2.4; };
    return 0.2126 * f(c.r) + 0.7152 * f(c.g) + 0.0722 * f(c.b);
  };
  const ratio = (a, b) => {
    const x = lum(a), y = lum(b);
    return (Math.max(x, y) + 0.05) / (Math.min(x, y) + 0.05);
  };
  const behind = el => {
    const near = [];
    for (let n = el; n && n !== document.documentElement; n = n.parentElement) {
      const style = getComputedStyle(n);
      const bg = parse(style.backgroundColor);
      const image = style.backgroundImage && style.backgroundImage !== 'none';
      if (bg && bg.a >= 0.99) { near.push(bg); break; }
      if (image) return null;
      if (bg && bg.a > 0.01) near.push(bg);
    }
    near.push({r:13, g:19, b:15, a:1});
    return near.reduceRight((bg, layer) => mix(layer, bg));
  };
  const shown = el => {
    if (!el || !el.checkVisibility({opacityProperty:true, visibilityProperty:true, contentVisibilityAuto:true})) return false;
    for (let n = el; n; n = n.parentElement) if (n.getAttribute && n.getAttribute('aria-hidden') === 'true') return false;
    const r = el.getBoundingClientRect();
    // Exclude only the deliberately clipped accessible heading, not visible club names.
    // Its accessibility semantics are retained and checked separately.
    const a = el.closest('.gccuiAccessibleTitle');
    if (a) {
      const c = getComputedStyle(a), ar = a.getBoundingClientRect();
      if (c.position === 'absolute' && c.overflow === 'hidden' && c.clipPath === 'inset(50%)' && ar.width <= 1 && ar.height <= 1) return false;
    }
    return r.width >= 1 && r.height >= 1 && r.bottom > 0 && r.right > 0 && r.top < innerHeight && r.left < innerWidth;
  };
  window.__gccRead = root => {
    const problems = [];
    const seen = new Set();
    const view = document.getElementById('g8stage')?.dataset.view || 'home';
    const screen = (document.getElementById('g8dialog')?.open ? 'dialog:' : '') + view;
    const scope = root || document.getElementById('g8app');
    const walker = document.createTreeWalker(scope, NodeFilter.SHOW_TEXT);
    while (walker.nextNode()) {
      const node = walker.currentNode;
      const text = node.nodeValue.replace(/\s+/g, ' ').trim();
      if (text.length < 2) continue;
      const el = node.parentElement;
      if (!shown(el) || el.closest('button:disabled, [disabled]')) continue;
      const style = getComputedStyle(el);
      const fg0 = parse(style.color);
      const bg = behind(el);
      if (!fg0 || !bg) continue;
      const fg = fg0.a >= 0.99 ? fg0 : mix(fg0, bg);
      const size = parseFloat(style.fontSize);
      const bold = parseInt(style.fontWeight, 10) >= 700;
      const need = size >= 24 || (bold && size >= 18.67) ? 3 : 4.5;
      const got = ratio(fg, bg);
      if (got + 0.05 >= need) continue;
      const key = screen + '|' + text.slice(0, 42) + '|' + need;
      if (seen.has(key)) continue;
      seen.add(key);
      problems.push({kind:'text', screen, text:text.slice(0, 42), ratio:+got.toFixed(2), need, size, tag:el.tagName, classes:el.className, foreground:fg, background:bg, parent:el.parentElement?.className});
    }
    if (!root) {
      for (const el of document.querySelectorAll('#g8app button')) {
        if (!shown(el) || el.disabled) continue;
        const style = getComputedStyle(el);
        const fg0 = parse(style.color);
        const bg = behind(el);
        if (!fg0 || !bg) continue;
        const fg = fg0.a >= 0.99 ? fg0 : mix(fg0, bg);
        const got = ratio(fg, bg);
        const label = (el.innerText || el.getAttribute('aria-label') || '').trim().replace(/\s+/g, ' ').slice(0, 42);
        if (!label || got + 0.05 >= 4.5) continue;
        const key = 'btn|' + screen + '|' + label;
        if (seen.has(key)) continue;
        seen.add(key);
        problems.push({kind:'control', screen, text:label, ratio:+got.toFixed(2), need:4.5, tag:el.tagName, classes:el.className, foreground:fg, background:bg, parent:el.parentElement?.className});
      }
    }
    return problems;
  };
}"""

LAYOUT = r"""() => {
  const w = document.documentElement.clientWidth;
  const problems = [];
  if (document.documentElement.scrollWidth > w + 1) problems.push('page scroll ' + document.documentElement.scrollWidth);
  const root = document.getElementById('g8dialog')?.open ? document.getElementById('g8dialog') : document.getElementById('g8stage');
  for (const el of root.querySelectorAll('button')) {
    const r = el.getBoundingClientRect();
    if (!r.width || !r.height) continue;
    if (r.right > w + 2 || r.left < -2) problems.push('offscreen ' + el.innerText.trim().slice(0, 40));
  }
  return problems;
}"""


def open_build(page):
    page.goto(build.as_uri())
    page.wait_for_selector('[data-action=play]')
    page.evaluate(INSTALL)


def scan(page, where):
    for item in page.evaluate("() => window.__gccRead(null)"):
        failures.append((where, item))


def hover_primaries(page, where):
    dialog = page.locator('#g8dialog[open]')
    scope = '#g8dialog[open] .g8primary' if dialog.count() else '#g8stage .g8primary'
    buttons = page.locator(scope)
    seen = 0
    for i in range(buttons.count()):
        if seen >= 4:
            break
        button = buttons.nth(i)
        try:
            if not button.is_visible():
                continue
            button.hover(timeout=1500)
        except Exception:
            continue
        seen += 1
        for item in page.evaluate("(el) => window.__gccRead(el)", button.element_handle()):
            item['kind'] = 'hover'
            failures.append((where, item))


def act(page, name, args=None):
    ok = page.evaluate(
        "([name, args]) => { const fine = GCC8.dispatch(name, args); return {fine, view: GCC8.ui.view, note: document.getElementById('g8feedback')?.textContent || ''}; }",
        [name, args or []],
    )
    if not ok['fine']:
        raise AssertionError(f"{name} refused on {ok['view']}: {ok['note']}")
    return ok['view']


def tab_to(page, action):
    for _ in range(60):
        info = page.evaluate("""() => {
          const el = document.activeElement;
          if (!el || el === document.body) return null;
          const r = el.getBoundingClientRect();
          const s = getComputedStyle(el);
          const w = document.documentElement.clientWidth;
          return {
            action: el.dataset?.action || '',
            inApp: !!el.closest?.('#g8app'),
            outline: s.outlineStyle !== 'none' && parseFloat(s.outlineWidth) >= 2,
            clipped: r.left < -1 || r.right > w + 1 || r.width < 2,
            label: (el.innerText || '').trim().slice(0, 40)
          };
        }""")
        if info and info['action'] == action:
            if not info['inApp'] or not info['outline'] or info['clipped']:
                raise AssertionError(f"focus on {action} is not usable: {info}")
            return info
        page.keyboard.press('Tab')
    raise AssertionError(f"Tab never reached {action}")


def keyboard_match(page, width):
    if page.evaluate("() => !!document.querySelector('[data-action=tossBat]')"):
        hover_primaries(page, f'toss-{width}')
        tab_to(page, 'tossBat')
        page.keyboard.press('Enter')
        page.wait_for_function("() => GCC8.ui.view === 'matchReveal'")
    view = page.evaluate("() => GCC8.ui.view")
    if view != 'matchReveal':
        raise AssertionError(f'expected the live match, got {view}')
    hover_primaries(page, f'prematch-{width}')
    tab_to(page, 'startPlayback')
    page.keyboard.press('Enter')
    page.wait_for_selector('[data-action=matchRun]')
    tab_to(page, 'matchRun')
    page.keyboard.press('Enter')
    page.wait_for_function("() => document.querySelector('[data-action=matchRun]')?.innerText.includes('Resume')")
    held = page.evaluate("() => document.activeElement?.dataset?.action")
    if held != 'matchRun':
        raise AssertionError(f'Pause did not keep focus ({held})')
    page.keyboard.press('Enter')
    page.wait_for_timeout(900)
    held = page.evaluate("() => document.activeElement?.dataset?.action")
    if held != 'matchRun':
        raise AssertionError(f'focus left Pause while the balls were played ({held})')
    tab_to(page, 'matchSpeed')
    before = page.evaluate("() => document.querySelector('[data-action=matchSpeed]').innerText")
    page.keyboard.press('Enter')
    page.wait_for_function("([before]) => document.querySelector('[data-action=matchSpeed]')?.innerText !== before", arg=before)
    tab_to(page, 'matchSkip')
    page.keyboard.press('Enter')
    page.wait_for_function("() => GCC8.ui.view === 'result'")
    tab_to(page, 'nameSide')
    scan(page, f'live-result-{width}')
    hover_primaries(page, f'result-hover-{width}')
    print(f'Keyboard passed at {width}px', flush=True)


def empty_states(page):
    act(page, 'inspect', [page.evaluate("() => GCC8.roster()[0].id")])
    essay = page.evaluate("() => document.getElementById('g8dialogContent').innerText")
    if 'No GCC appearances' in essay or page.locator('.g8recordempty').count():
        failures.append(('empty-record', 'empty player record still renders an essay'))
    layout = page.evaluate(LAYOUT)
    if layout:
        failures.append(('empty-record', layout))
    scan(page, 'empty-player')
    act(page, 'close')
    act(page, 'teamAnalysis')
    analysis = page.evaluate("() => document.getElementById('g8dialogContent').innerText")
    if 'No development' in analysis or page.locator('.g8annualdevelopment').count():
        failures.append(('empty-development', 'empty development year still renders a panel'))
    layout = page.evaluate(LAYOUT)
    if layout:
        failures.append(('empty-development', layout))
    scan(page, 'empty-development')
    act(page, 'close')
    print('Empty states checked', flush=True)


def reach_match(page):
    open_build(page)
    scan(page, 'home')
    hover_primaries(page, 'home-hover')
    act(page, 'play')
    act(page, 'world')
    act(page, 'revealAll')
    act(page, 'clubs')
    scan(page, 'clubs')
    act(page, 'club', [0])
    act(page, 'confirmClub')
    act(page, 'signingSkip')
    act(page, 'draftDraw')
    act(page, 'revealAll')
    act(page, 'beginDraft')
    for _ in range(40):
        if page.evaluate("() => GCC.state.pickIndex >= 120 || GCC8.ui.view === 'team'"):
            break
        act(page, 'skipPick')
        if page.evaluate("() => GCC.state.pickIndex >= 120 || GCC8.ui.view === 'team'"):
            break
        picked = page.evaluate("""() => {
          const free = GCC8.pool(), roster = GCC8.roster();
          const keeper = free.find(p => p.keeping >= 65 && !roster.some(q => q.keeping >= 65));
          const bowler = free.find(p => p.maxOvers >= 4 && roster.filter(q => q.maxOvers >= 4).length < 6);
          return (keeper || bowler || free[0]).id;
        }""")
        act(page, 'draftPlayer', [picked])
    if page.evaluate("() => GCC8.ui.view") != 'team':
        act(page, 'team')
    scan(page, 'team')
    empty_states(page)
    ready = page.evaluate("""() => {
      const roster = GCC8.roster().filter(p => GCC.state.dynasty.injuries?.[p.id]?.status !== 'OUT');
      const best = GCC.bestXI(roster);
      GCC8.dispatch('clearXI', []);
      for (const p of best) GCC8.dispatch('select', [p.id]);
      return GCC.state.xi.length;
    }""")
    if ready != 11:
        raise AssertionError(f'XI has {ready}')
    act(page, 'lodge')
    act(page, 'prepare')
    act(page, 'playMatch', [1])
    page.wait_for_function("() => GCC8.ui.view === 'matchReveal' || !!document.querySelector('[data-action=tossBat]')")


def paint_fixtures(page):
    if not fixtures_path.is_file():
        print('No markup fixtures; live screens only', flush=True)
        return
    fixtures = json.loads(fixtures_path.read_text())
    for width in (1440, 390, 320):
        page.set_viewport_size({'width': width, 'height': 900})
        for key, fixture in fixtures.items():
            page.evaluate("""([key,f]) => {
              const el = id => document.getElementById(id);
              const d = el('g8dialog');
              if (d.open) d.close();
              const view = key === 'tossChoice' ? 'season' : key === 'matchPlayback' ? 'matchReveal' : key.split('-')[0];
              el('g8stage').dataset.view = view;
              for (const part of ['stage', 'hud', 'dialog']) {
                el({stage:'g8stage', hud:'g8hud', dialog:'g8dialogContent'}[part]).innerHTML = f[part];
              }
              if (f.dialog) { d.dataset.prompt = f.prompt || (key === 'tossChoice' ? 'prepare' : ''); d.showModal(); }
            }""", [key,fixture])
            scan(page, f'fixture:{key}:{width}')
            hover_primaries(page, f'fixture-hover:{key}:{width}')
        print(f'Contrast checked on {len(fixtures)} captured screens at {width}px', flush=True)


def write_report():
    path = os.getenv('GCC_READABILITY_REPORT')
    if path:
        report = Path(path)
        report.parent.mkdir(parents=True, exist_ok=True)
        report.write_text(json.dumps({'failureCount':len(failures),'failures':failures},indent=2)+'\n')

def main():
    with sync_playwright() as p:
        browser = p.chromium.launch(executable_path=os.getenv('GCC_CHROMIUM') or None, args=['--no-sandbox'])
        page = browser.new_page(viewport={'width': 320, 'height': 900})
        if os.getenv('GCC_FIXTURES_ONLY'):
            open_build(page)
            paint_fixtures(page)
            browser.close()
            write_report()
            if failures:
                for item in failures[:40]:
                    print(item, flush=True)
                raise SystemExit(f'{len(failures)} readability failures')
            print('Fixture contrast passed', flush=True)
            return
        reach_match(page)
        scan(page, 'live-320')
        saved = page.evaluate("() => localStorage.getItem('gcc_dynasty_v8')")
        keyboard_match(page, 320)
        for width in (390, 1440):
            again = browser.new_page(viewport={'width': width, 'height': 900})
            open_build(again)
            again.evaluate("(raw) => localStorage.setItem('gcc_dynasty_v8', raw)", saved)
            again.reload()
            again.wait_for_selector('[data-action=play], [data-action=continue]')
            again.evaluate(INSTALL)
            again.get_by_role('button', name='Continue career').click()
            again.wait_for_function("() => GCC8.ui.view !== 'home'")
            if again.evaluate("() => GCC8.ui.view === 'season' && !document.querySelector('[data-action=startPlayback]')"):
                act(again, 'prepare')
                act(again, 'playMatch', [1])
                again.wait_for_function("() => !!document.querySelector('[data-action=tossBat], [data-action=startPlayback]')")
            scan(again, f'live-{width}')
            keyboard_match(again, width)
            again.close()
        paint_fixtures(page)
        browser.close()
    write_report()
    if failures:
        for item in failures[:40]:
            print(item, flush=True)
        raise SystemExit(f'{len(failures)} readability failures')
    print('Readability passed', flush=True)

if __name__ == '__main__':
    main()

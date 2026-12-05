"""Measure live game screens without changing their interaction state."""
from pathlib import Path
import json

WIDTHS = (320, 390, 768, 1024, 1440)
MEASURE = """() => {
    const stage = document.querySelector('#g8stage');
    const dialog = document.querySelector('#g8dialog[open]');
    const menu = document.querySelector('nav[aria-label="Game menu"]:has(details[open])');
    const root = dialog || menu || stage;
    const width = document.documentElement.clientWidth;
    const overflow = document.documentElement.scrollWidth - width;
    const controls = [...root.querySelectorAll('button, select, input, summary, a[href]')].flatMap(node => {
        const rect = node.getBoundingClientRect();
        if (!rect.width || !rect.height || getComputedStyle(node).visibility !== 'visible') return [];
        // A deliberately scrollable or clipped region owns its descendants' horizontal bounds.
        for (let parent = node.parentElement; parent && parent !== document.body; parent = parent.parentElement) {
            const style = getComputedStyle(parent);
            if (['auto', 'scroll', 'hidden', 'clip'].includes(style.overflowX) &&
                parent.scrollWidth > parent.clientWidth + 1) return [];
        }
        return rect.left < -1 || rect.right > width + 1
            ? [{text: (node.getAttribute('aria-label') || node.textContent).trim(),
                left: Math.round(rect.left), right: Math.round(rect.right)}] : [];
    });
    const headings = [...root.querySelectorAll('h1, h2, h3, caption')].flatMap(node => {
        if (!node.clientWidth || !node.clientHeight || node.scrollWidth <= node.clientWidth + 1) return [];
        const style = getComputedStyle(node);
        if (style.position === 'absolute' && node.clientWidth <= 1 && node.clientHeight <= 1 &&
            (style.clip !== 'auto' || style.clipPath !== 'none')) return [];
        return [{text: node.textContent.trim(), overflow: node.scrollWidth - node.clientWidth}];
    });
    const tightPanels = [...root.querySelectorAll('section > :is(h2,h3), article > :is(h2,h3), header > :is(h2,h3)')].flatMap(node => {
        const panel = node.parentElement;
        const style = getComputedStyle(panel);
        const heading = node.getBoundingClientRect(), bounds = panel.getBoundingClientRect();
        if (!heading.width || !heading.height || style.visibility !== 'visible' ||
            parseFloat(style.borderLeftWidth) < 1 || parseFloat(style.borderRightWidth) < 1 ||
            parseFloat(style.borderTopWidth) < 1) return [];
        const left = heading.left - bounds.left;
        const right = bounds.right - heading.right;
        return Math.min(left, right) < 5 ? [{heading: node.textContent.trim(),
            panel: panel.className, left: Math.round(left), right: Math.round(right)}] : [];
    });
    const box = root.getBoundingClientRect();
    return {view: stage.dataset.view, dialog: dialog?.querySelector('h2')?.textContent || '',
        overflow, surfaceOverflow: Math.max(0, box.right-width, -box.left), controls, headings, tightPanels};
}"""


def resize_viewport(page, viewport):
    """Wait for actual browser media-query state and rendered frames after resize."""
    page.set_viewport_size(viewport)
    # WebKit can report the new innerWidth while retaining the preceding viewport's
    # media-query styles until the rendering update. Test the browser's actual
    # viewport, not the application-specific layout expected by an assertion.
    page.wait_for_function("""({width,height}) =>
        innerWidth === width && innerHeight === height &&
        matchMedia(`(width: ${width}px)`).matches &&
        matchMedia(`(height: ${height}px)`).matches &&
        matchMedia('(max-width: 480px)').matches === (width <= 480)
    """, arg=viewport, timeout=5000)
    assert page.evaluate("""async ({width,height}) => {
        for (let frame=0;frame<4;frame++) {
            await new Promise(requestAnimationFrame);
            // Flush layout on the root, without checking any game-specific outcome.
            document.documentElement.getBoundingClientRect();
        }
        return innerWidth === width && innerHeight === height &&
            matchMedia(`(width: ${width}px)`).matches &&
            matchMedia(`(height: ${height}px)`).matches &&
            matchMedia('(max-width: 480px)').matches === (width <= 480);
    }""", viewport), ('Viewport did not settle', viewport)


def measure(page, label):
    viewport = page.viewport_size
    rows = []
    try:
        for width in WIDTHS:
            resize_viewport(page, {**viewport, "width": width})
            result = page.evaluate(MEASURE)
            rows.append({"screen": label, "width": width, **result})
    finally:
        resize_viewport(page, viewport)
    return rows


def write_report(path, rows):
    failures = [row for row in rows
                if row["overflow"] > 1 or row["surfaceOverflow"] > 1 or row["controls"] or row["headings"]]
    spacing = [row for row in rows if row["tightPanels"]]
    Path(path).write_text(json.dumps({"measurements": len(rows), "issues": failures, "tight_panel_candidates": spacing, "rows": rows},
                                    ensure_ascii=False, indent=2) + "\n")
    print(f"Responsive audit: {len(rows)} measurements and {len(failures)} flagged", flush=True)


def assert_review_squad_control(page, stage):
    """Check the real control inside the offseason scouting disclosure."""
    viewport = page.viewport_size
    brief = stage.locator('details.gccuiScoutingBrief')
    summary = brief.locator(':scope > summary')
    review = brief.get_by_role('button', name='Review squad', exact=True)
    was_open = brief.get_attribute('open') is not None
    if not was_open:
        summary.press('Enter')
    try:
        assert review.is_visible()
        for width in (320, 390, 768, 1280):
            resize_viewport(page, {**viewport, 'width': width})
            summary.focus()
            page.keyboard.press('Tab')
            review.focus()
            bounds = review.bounding_box()
            # Subtracting fractional edges can leave floating-point noise in DOMRect.
            assert bounds and all(round(bounds[axis], 3) >= 44 for axis in ('width', 'height')), (width, bounds)
            focus = review.evaluate("""button => {
                const style = getComputedStyle(button);
                return [button.matches('.gccOffseasonControl:focus-visible'), style.outlineWidth,
                    style.outlineColor, document.documentElement.scrollWidth - innerWidth];
            }""")
            assert focus == [True, '3px', 'rgb(241, 192, 107)', 0], (width, focus)
            print('PASS Review squad target and keyboard focus', width, flush=True)
    finally:
        resize_viewport(page, viewport)
        if not was_open:
            summary.press('Enter')

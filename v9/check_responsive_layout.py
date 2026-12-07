"""Measure live game screens without changing their interaction state."""
from pathlib import Path
import json

WIDTHS = (320, 390, 768, 1024, 1440)

# Canvas-normalised WCAG contrast for every leaf text node (any colour space â†’ sRGB),
# plus undersized interactive hit targets. Both scan the same root the audit measures.
SCAN_CONTRAST = r"""(root) => {
    const canvas = document.createElement('canvas'); canvas.width = canvas.height = 1;
    const ctx = canvas.getContext('2d');
    const toRgba = colour => {
        ctx.clearRect(0, 0, 1, 1); ctx.fillStyle = '#000'; ctx.fillStyle = colour;
        ctx.fillRect(0, 0, 1, 1);
        const [r, g, b, a] = ctx.getImageData(0, 0, 1, 1).data;
        return [r, g, b, a / 255];
    };
    const channel = v => (v = v / 255) <= 0.04045 ? v / 12.92 : ((v + 0.055) / 1.055) ** 2.4;
    const lum = ([r, g, b]) => 0.2126 * channel(r) + 0.7152 * channel(g) + 0.0722 * channel(b);
    const ratio = (a, b) => { const x = lum(a), y = lum(b); return (Math.max(x, y) + 0.05) / (Math.min(x, y) + 0.05); };
    const over = (top, bottom) => {
        const a = top[3];
        return [0, 1, 2].map(i => Math.round(top[i] * a + bottom[i] * (1 - a)));
    };
    const background = node => {
        // Build the stack of opaque layers behind the text, in paint order.
        const layers = [];
        let gradient = null;
        for (let n = node; n; n = n.parentElement) {
            const cs = getComputedStyle(n);
            if (!gradient && cs.backgroundImage && cs.backgroundImage !== 'none' && cs.backgroundImage.includes('gradient')) {
                // Sample every colour stop so text must be legible against the whole fill.
                const stops = (cs.backgroundImage.match(/rgba?\([^)]*\)|color\([^)]*\)|#[0-9a-f]{3,8}/gi) || [])
                    .map(stop => toRgba(stop));
                if (stops.length) gradient = stops;
            }
            const rgba = toRgba(cs.backgroundColor);
            if (rgba[3] > 0) layers.push(rgba);
            if (rgba[3] >= 0.999) break;
        }
        let base = [24, 24, 24];
        for (let i = layers.length - 1; i >= 0; i--) base = over(layers[i], base);
        return gradient ? gradient.map(stop => over(stop, base)) : [base];
    };
    const visible = node => {
        const r = node.getBoundingClientRect();
        if (!r.width || !r.height) return false;
        const cs = getComputedStyle(node);
        return cs.visibility !== 'hidden' && cs.display !== 'none' && +cs.opacity > 0.01;
    };
    const out = [];
    for (const node of [root, ...root.querySelectorAll('*')]) {
        if (node.closest('script,style,noscript,[aria-hidden="true"]')) continue;
        const directText = [...node.childNodes]
            .filter(child => child.nodeType === Node.TEXT_NODE)
            .map(child => child.textContent).join('').trim();
        if (!directText || !visible(node)) continue;
        if (node.closest('details:not([open])') && !node.closest('summary')) continue;
        // Disabled controls are exempt from WCAG contrast requirements.
        if (node.disabled || node.closest('[disabled],[aria-disabled=true]')) continue;
        const cs = getComputedStyle(node);
        const bounds = node.getBoundingClientRect();
        if (bounds.width <= 1 && bounds.height <= 1 &&
            (cs.clip !== 'auto' || cs.clipPath !== 'none')) continue;
        // SVG text is painted with fill, not color.
        const isSvg = node instanceof SVGElement;
        const paint = isSvg && cs.fill && cs.fill !== 'none' ? cs.fill : cs.color;
        const fg = toRgba(paint);
        if (fg[3] < 0.05) continue;
        const bgs = background(node);
        // Text must be legible against every gradient stop; grade on the worst one.
        let bg = bgs[0], cr = Infinity;
        for (const candidate of bgs) {
            const value = ratio(over(fg, candidate), candidate);
            if (value < cr) { cr = value; bg = candidate; }
        }
        const ctm = isSvg && typeof node.getScreenCTM === 'function' ? node.getScreenCTM() : null;
        const scale = ctm ? Math.hypot(ctm.a, ctm.b) : 1;
        const size = parseFloat(cs.fontSize) * scale;
        const bold = +cs.fontWeight >= 700;
        const need = (size >= 24 || (size >= 18.66 && bold)) ? 3 : 4.5;
        if (cr < need) out.push({text: directText.replace(/\s+/g, ' ').slice(0, 40),
            cls: (node.className || '').toString().slice(0, 48), tag: node.tagName.toLowerCase(),
            cr: +cr.toFixed(2), need, size: +size.toFixed(1),
            fg: 'rgb(' + fg.slice(0, 3).join(',') + ')', bg: 'rgb(' + bg.join(',') + ')',
            side: (node.closest('[style*="--side-ink"]') || node).getAttribute?.('style') || '',
            parent: (node.parentElement?.className || '').toString().slice(0, 60),
            disabled: !!(node.disabled || node.closest('[disabled],[aria-disabled=true]'))});
    }
    return out;
}"""

SCAN_HIT_TARGETS = """(root) => {
    const out = [];
    // Inline text links inside prose are exempt from WCAG target-size; only flag
    // real interactive controls (buttons, summaries, inputs, selects, block links).
    for (const node of root.querySelectorAll('button,summary,input,select,a[href]')) {
        if (!node.getClientRects().length) continue;
        const cs = getComputedStyle(node);
        if (cs.visibility === 'hidden' || +cs.opacity === 0) continue;
        if (node.tagName === 'A' && cs.display === 'inline') continue;
        if (node.closest('details:not([open])') && !node.closest('summary')) continue;
        const r = node.getBoundingClientRect();
        if (!r.width || !r.height || node.closest('[inert]')) continue;
        if (r.height < 44 || r.width < 44) out.push({text: (node.getAttribute('aria-label') || node.textContent).trim().slice(0, 40),
            tag: node.tagName.toLowerCase(), targetWidth: Math.round(r.width), height: Math.round(r.height)});
    }
    return out;
}"""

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
        overflow, surfaceOverflow: Math.max(0, box.right-width, -box.left), controls, headings, tightPanels,
        contrast: CONTRAST_SCAN(root), hitTargets: HITTARGET_SCAN(root)};
}""".replace('CONTRAST_SCAN', '(' + SCAN_CONTRAST + ')').replace('HITTARGET_SCAN', '(' + SCAN_HIT_TARGETS + ')')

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
    contrast = [{"screen": row["screen"], "width": row["width"], "text": item["text"],
                 "cls": item.get("cls", ""), "tag": item.get("tag", ""),
                 "ratio": item["cr"], "need": item["need"],
                 "fg": item.get("fg"), "bg": item.get("bg"), "disabled": item.get("disabled")}
                for row in rows for item in row.get("contrast", [])]
    targets = [{"screen": row["screen"], "width": row["width"], "text": item["text"],
                "targetWidth": item.get("targetWidth"), "height": item["height"]}
               for row in rows for item in row.get("hitTargets", [])]
    Path(path).write_text(json.dumps({"measurements": len(rows), "issues": failures,
        "contrast_failures": contrast, "hit_target_failures": targets,
        "tight_panel_candidates": spacing, "rows": rows}, ensure_ascii=False, indent=2) + "\n")
    print(f"Responsive audit: {len(rows)} measurements, {len(failures)} layout, "
          f"{len(contrast)} contrast and {len(targets)} hit-target issues", flush=True)

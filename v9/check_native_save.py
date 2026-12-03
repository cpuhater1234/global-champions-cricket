"""Exercise native browser storage across reload and a fresh tab."""
import argparse
from functools import partial
from hashlib import sha256
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from threading import Thread
from urllib.parse import quote

from playwright.sync_api import sync_playwright

parser = argparse.ArgumentParser()
parser.add_argument("playable", type=Path)
parser.add_argument("--sha256", required=True)
parser.add_argument("--executable")
parser.add_argument("--browser", choices=("chromium", "firefox", "webkit"), default="chromium")
parser.add_argument("--save-key", default="gcc_dynasty_v8", help="Native career key for the selected build configuration.")
args = parser.parse_args()
assert sha256(args.playable.read_bytes()).hexdigest() == args.sha256.lower()

handler = partial(SimpleHTTPRequestHandler, directory=args.playable.resolve().parent)
with ThreadingHTTPServer(("127.0.0.1", 0), handler) as server, sync_playwright() as playwright:
    Thread(target=server.serve_forever, daemon=True).start()
    url = f"http://127.0.0.1:{server.server_port}/{quote(args.playable.name)}"
    browser = getattr(playwright, args.browser).launch(executable_path=args.executable)
    context = browser.new_context(reduced_motion="reduce")
    page = context.new_page()
    errors = []
    page.on("pageerror", lambda error: errors.append(str(error)))

    def dispatch(page, action, *values):
        assert page.evaluate("([action, values]) => GCC8.dispatch(action, values)", [action, values]), action

    def ready(page):
        page.wait_for_function("GCC8?.read?.storageReady?.() === true")

    page.goto(url, wait_until="domcontentloaded")
    ready(page)
    assert page.evaluate("!!window.indexedDB")
    page.get_by_role("button", name="Start new career").click()
    page.get_by_role("button", name="Reveal the eight clubs").click()
    dispatch(page, "revealAll")
    dispatch(page, "clubs")
    page.locator('[data-v9-foundation=selection] [data-action=club]').first.click()
    dispatch(page, "confirmClub")
    page.wait_for_function("!GCC8.read.savePending() && GCC8.hasStoredSave()")
    club = page.evaluate("GCC8.G.state.userClub.abbr")
    assert club
    page.reload(wait_until="domcontentloaded")
    ready(page)
    assert page.evaluate("GCC8.hasStoredSave()")
    page.get_by_role("button", name="Start new career").click()
    prompt = page.get_by_role("dialog", name="Start again?")
    warning = prompt.get_by_text("Starting again replaces your saved dynasty.", exact=True)
    assert warning.is_visible()
    for width in (320, 390, 768, 1440):
        page.set_viewport_size({"width": width, "height": 850})
        assert warning.evaluate("""text => {
            const range = document.createRange();
            range.selectNodeContents(text);
            const panel = text.closest('[data-v9-career-choice]').getBoundingClientRect();
            const middle = (panel.left + panel.right) / 2;
            return getComputedStyle(text).textAlign === 'center' &&
                [...range.getClientRects()].every(line =>
                    Math.abs((line.left + line.right) / 2 - middle) <= 2);
        }"""), width
    prompt.get_by_role("button", name="Keep career").click()
    assert not prompt.is_visible()
    assert page.evaluate("GCC8.hasStoredSave()")
    print("PASS live restart warning centered at four widths and Keep career preserves the save")
    dispatch(page, "continue")
    assert page.evaluate("GCC8.G.state.userClub.abbr") == club
    assert page.locator('[data-v9-signing=react]').is_visible()
    second = context.new_page()
    second.on("pageerror", lambda error: errors.append(str(error)))
    second.goto(url, wait_until="domcontentloaded")
    ready(second)
    dispatch(second, "continue")
    assert second.evaluate("GCC8.G.state.userClub.abbr") == club
    assert second.locator('[data-v9-signing=react]').is_visible()
    second.wait_for_function("!GCC8.read.savePending()")
    before = second.evaluate("(key) => localStorage.getItem(key)", args.save_key)
    dispatch(second, "signingSkip")
    second.wait_for_function("!GCC8.read.savePending() && !GCC8.read.saveConflict()", timeout=8000)
    committed = second.evaluate("(key) => localStorage.getItem(key)", args.save_key)
    assert committed and committed != before
    dispatch(page, "signingSkip")
    page.wait_for_function("!GCC8.read.savePending() && GCC8.read.saveConflict()", timeout=8000)
    assert page.evaluate("(key) => localStorage.getItem(key)", args.save_key) == committed
    print("PASS stale tab cannot overwrite newer progress")

    page.evaluate("(key) => localStorage.setItem(key, 'invalid test payload')", args.save_key)
    page.reload(wait_until="domcontentloaded")
    ready(page)
    assert page.evaluate("!!GCC8.read.recoveryInfo()")
    dispatch(page, "continue")
    page.wait_for_function("!GCC8.read.savePending()")
    assert page.evaluate("GCC8.G.state.userClub.abbr") == club
    assert page.locator('[data-v9-signing=react]').is_visible()
    assert page.evaluate("(key) => localStorage.getItem(key)", args.save_key) != "invalid test payload"
    print("PASS recovery from a corrupt browser copy using the native checkpoint")
    assert not errors, errors
    browser.close()
    print("PASS native foundation autosave, reload and fresh-tab resume")

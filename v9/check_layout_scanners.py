"""Regression checks for browser layout certification scanners."""
import json
from pathlib import Path
from tempfile import TemporaryDirectory

from playwright.sync_api import sync_playwright

from check_responsive_layout import MEASURE, write_report


def main():
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch()
        page = browser.new_page(viewport={"width": 320, "height": 480})
        page.set_content("""
            <main id="g8stage" data-view="fixture" style="background: white">
                <div style="color: #999">Direct text <span style="color: black">child</span></div>
                <style>
                    .gccDismissalRow { display: none; }
                    @media (max-width: 480px) { .gccDismissalRow { display: table-row; } }
                </style>
                <table><tbody><tr class="gccDismissalRow" aria-hidden="true">
                    <td style="color: #999">Phone dismissal</td>
                </tr></tbody></table>
                <div style="position: absolute; width: 1px; height: 1px;
                            clip-path: inset(50%); color: #999">Screen reader text</div>
                <svg width="100" height="50" viewBox="0 0 200 100">
                    <text x="0" y="30" font-size="30" fill="#888">SVG label</text>
                </svg>
                <button style="width: 32px; height: 44px; padding: 0">Go</button>
            </main>
        """)
        row = {"screen": "fixture", "width": 320, **page.evaluate(MEASURE)}
        failures = {item["text"]: item for item in row["contrast"]}
        assert set(failures) == {"Direct text", "SVG label", "Phone dismissal"}, failures
        svg = failures["SVG label"]
        assert svg["size"] == 15 and svg["need"] == 4.5 and 3 < svg["cr"] < 4.5, svg
        target, = row["hitTargets"]
        assert {**row, **target}["width"] == 320 and target["targetWidth"] == 32, target
        with TemporaryDirectory() as directory:
            report = Path(directory) / "layout.json"
            write_report(report, [row])
            saved, = json.loads(report.read_text())["hit_target_failures"]
            assert saved["width"] == 320 and saved["targetWidth"] == 32, saved
        page.set_viewport_size({"width": 481, "height": 480})
        assert "Phone dismissal" not in {item["text"] for item in page.evaluate(MEASURE)["contrast"]}
        browser.close()
    print("PASS layout scanner regressions")


if __name__ == "__main__":
    main()

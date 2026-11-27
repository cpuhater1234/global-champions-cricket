"""Target only twelve obsolete declarations in the analysis component."""
import json
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
from v117_module_build import build, require

root = Path("qa/results/cascade")
module = "003-anonymous.css"
standard = (root / "source/087-gcc-standard.css").read_text(encoding="utf-8")
for anchor in (
    ".g8analysissection{padding:12px!important}",
    ".g8analysisrow{display:flex!important;justify-content:space-between!important;align-items:center!important;padding:6px 0!important;border-bottom:1px solid var(--gcc-line)!important}",
    ".g8analysisrow>strong{font-size:13px!important}",
):
    require(standard.count(anchor) == 1, "Authoritative style anchor changed: " + anchor)
pairs = [
(".g8analysissection{min-width:0;border:1px solid #6c7766;padding:.7rem;background:#1b243d}", ".g8analysissection{min-width:0;border:1px solid #6c7766;background:#1b243d}"),
(".g8analysisrow{display:flex;justify-content:space-between;align-items:baseline;gap:.75rem;padding:.5rem 0;border-top:1px solid #37487a;font-size:.85rem;line-height:1.4;min-width:0}", ".g8analysisrow{gap:.75rem;border-top:1px solid #37487a;font-size:.85rem;line-height:1.4;min-width:0}"),
(".g8analysisrow>strong{color:var(--rating-color);font-size:1.05rem;font-variant-numeric:tabular-nums}", ".g8analysisrow>strong{color:var(--rating-color);font-variant-numeric:tabular-nums}"),
(".g8analysisrow{display:flex;flex-direction:column;align-items:center;justify-content:space-between;gap:.5rem;text-align:center;padding:.75rem .4rem;border:1px solid #535751;border-radius:7px;background:linear-gradient(145deg,#363934,#2d302c);min-width:0}", ".g8analysisrow{flex-direction:column;gap:.5rem;text-align:center;border:1px solid #535751;border-radius:7px;background:linear-gradient(145deg,#363934,#2d302c);min-width:0}"),
(".g8analysisrow>strong{font-size:1.9rem;line-height:1.1;border-bottom:3px solid var(--rating-color);padding:0 .3rem .25rem}", ".g8analysisrow>strong{line-height:1.1;border-bottom:3px solid var(--rating-color);padding:0 .3rem .25rem}"),
(".g8analysissection{background:#1d2641;border:1px solid #5970b5;border-radius:8px;padding:.85rem}", ".g8analysissection{background:#1d2641;border:1px solid #5970b5;border-radius:8px}"),
]
original = (root / "source" / module).read_bytes()
revised = original
for before, after in pairs:
    a, b = before.encode(), after.encode()
    require(revised.count(a) == 1, "Expected exact legacy rule once: " + before)
    revised = revised.replace(a, b)
require(len(original) - len(revised) == 227, "Unexpected byte change")
# Preserve the unrelated general CSS candidate; only test this isolated edit.
(root / "PLAY_css_candidate.html").rename(root / "PLAY_general_css_candidate.html")
report = build(root / "source", Path("PLAY_v117.html"), root / "PLAY_css_candidate.html", {module: revised})
report["removedDeclarations"] = 12
report["savedBytes"] = 227
(root / "analysis-build.json").write_text(json.dumps(report, indent=2) + "\n")

"""One-time migration from the staged acceptance pin to direct source.
Run only on the acceptance checkout, before creating the isolated review branch.
"""
import hashlib
import json
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path
from build_v117_modules import ROOT,load,require,sha

PIN="21BEA12A715B324FD788BA7BDA6C929792F5F9C0C228E467424DB71BA835F246"
SIZE=6594790
OLD_REVIEW="6f3dd166e231c2d9912dc5073bfa6b3b2481d80d"
DEST="build/v117-final-consolidated"
FONT_MODULE="069-embedded-font-styles.css"
require(len(sys.argv)==2,"Supply the independently stored review HTML")
independent=Path(sys.argv[1]).read_bytes()
require(len(independent)==SIZE and sha(independent)==PIN,"Independent review pin mismatch")
rows,baseline=load()
recipe=json.loads((ROOT/"qa/v117_home_menu_recipe.json").read_text())
original={s["file"]:data for s,data in rows}
parts=dict(original)
surface="089-surface-style.css"
anchor=b"#g8app .g8sheet :is(.g8statrow,.g8statrow span,.g8statrow b){color:#1d2a22}"
patch=(ROOT/"qa/v117_final_contrast.css").read_bytes()
require(parts[surface].count(anchor)==1,"Surface ownership anchor changed")
parts[surface]=parts[surface].replace(anchor,anchor+b"\n\n"+patch,1)
for edit in recipe["edits"]:
    name=edit["module"]
    require(name in parts and name.endswith((".css",".js")),"Invalid module target")
    old,new=edit["before"].encode(),edit["after"].encode()
    historical=patch if edit.get("anchorFile")=="qa/v117_final_contrast.css" else original[name]
    require(historical.count(old)==1 and parts[name].count(old)==1,"Unexpected edit anchor: "+name)
    require(b"\x00" not in new,"Invalid edit")
    parts[name]=parts[name].replace(old,new,1)

# One-time exact font optimisation. The result is then stored as direct source,
# so ordinary future builds do not invoke fonttools or the staged recipes.
from importlib.metadata import version
for pkg,v in (("fonttools","4.63.0"),("brotli","1.2.0")):
    require(version(pkg)==v,"Unexpected migration dependency version")
sys.path.insert(0,str(ROOT/"qa"))
from v117_optimize_fonts import optimize
assembled=b"".join(parts[s["file"]] for s,_ in rows)
optimized,records=optimize(assembled)
require(len(optimized)==SIZE and sha(optimized)==PIN and optimized==independent,"Consolidated output is not byte-identical to independent review")
offset=0
for s,_ in rows:
    name=s["file"]
    if name==FONT_MODULE:
        newlen=len(parts[name])+len(optimized)-len(assembled)
        require(newlen>0,"Invalid font module size")
        parts[name]=optimized[offset:offset+newlen]
        break
    offset+=len(parts[name])
require(b"".join(parts[s["file"]] for s,_ in rows)==independent,"Source-only join mismatch")
require(len(records)==5 and all(r["status"]=="converted exact tables" for r in records),"Font conversion not identical")
changed=[s["file"] for s,data in rows if parts[s["file"]]!=data]
require(set(changed)=={e["module"] for e in recipe["edits"]}|{FONT_MODULE,surface},"Unexpected changed module")
manifest={"schema":2,"reviewSha256":PIN,"reviewBytes":SIZE,"historicalBaselineSha256":sha(baseline),"segments":[]}
for s,data in rows:
    name=s["file"]
    new=parts[name]
    manifest["segments"].append({"kind":s["kind"],"file":name,"bytes":len(new),"sha256":sha(new)})
    if new!=data:(ROOT/"v117-source"/name).write_bytes(new)
(ROOT/"v117-source/manifest.json").write_text(json.dumps(manifest,indent=2)+"\n")
for p in ("PLAY_v117.html","qa/candidates/v116-authenticity-candidate.html"):
    (ROOT/p).write_bytes(independent)
(ROOT/"qa/candidates/CANDIDATE_SHA256.txt").write_text(PIN+"\n")
shutil.copyfile(ROOT/"tools/v117_direct_builder.py",ROOT/"tools/build_v117_modules.py")
command=[sys.executable,str(ROOT/"tools/build_v117_modules.py")]
with tempfile.TemporaryDirectory() as td:
    tmp=Path(td)
    subprocess.run(command+["--output",str(tmp/"normal.html")],check=True,cwd=ROOT)
    isolated=tmp/"source-only"
    shutil.copytree(ROOT/"v117-source",isolated/"v117-source")
    (isolated/"tools").mkdir()
    shutil.copyfile(ROOT/"tools/build_v117_modules.py",isolated/"tools/build_v117_modules.py")
    subprocess.run([sys.executable,str(isolated/"tools/build_v117_modules.py"),"--source-only","--output",str(tmp/"isolated.html")],check=True,cwd=isolated)
    require((tmp/"normal.html").read_bytes()==(tmp/"isolated.html").read_bytes()==independent,"Independent build parity failed")
report={"status":"PASS - byte-exact source migration; player sign-off open","reviewSha256":PIN,"bytes":SIZE,"sourceSegments":91,"changedModules":changed,"fontRecords":records,"independentReviewCommit":OLD_REVIEW,"normalAndSourceOnlyByteIdentical":True,"stagedRecipeNotNeeded":True}
(ROOT/"docs/release/V117_CONSOLIDATION_EVIDENCE.json").write_text(json.dumps(report,indent=2)+"\n")
print(json.dumps(report,indent=2))

register=ROOT/"docs/release/V117_FINAL_ACCEPTANCE.md"
history=register.read_text()
history=history[history.index("## Historical acceptance record"):]
register.write_text("""# GCC v117 consolidated final-review checkpoint

**Current pin:** `""" + PIN + """` (6,594,790 bytes).
**Authoritative review source branch:** `build/v117-final-consolidated`.

Build with Python 3 only, no third-party dependencies or staged replacements:

```bash
python tools/build_v117_modules.py --output qa/results/review/PLAY_GCC.html
```

The 91 ordered segments include the already losslessly converted fonts and all accepted visual changes. Every segment and the complete join are SHA-256 pinned. `PLAY_v117.html` is the single canonical playable on this branch; the historical QA filename is a byte-identical compatibility alias (one Git blob). The prior acceptance branch and original release refs are unchanged rollback history. Do not use the staged builders or historical scratch rebuild on this branch.

| Gate | Result |
|---|---|
| Original acceptance regression (paired 19-season careers, 34,074 checks total) | PASS |
| 330 legacy scans | PASS, zero flags |
| Native save recovery and responsive UI | PASS |
| Direct source + independent stored review + source-only build | PASS, byte-identical |
| Subjective visual and gameplay approval | OPEN |
| Release publication | OPEN |

Evidence: [original acceptance run](https://github.com/cpuhater1234/global-champions-cricket/actions/runs/46099846129), [legacy control audit](https://github.com/cpuhater1234/global-champions-cricket/actions/runs/46099846199), [independent review delivery](https://github.com/cpuhater1234/global-champions-cricket/actions/runs/46100864458), [consolidation evidence](V117_CONSOLIDATION_EVIDENCE.json). The original test jobs failed only on artifact upload quota, not on test assertions. No publication or protected release ref change is implied.

""" + history)
(ROOT/"NEXT_SESSION.md").write_text("""# GCC final review

The authoritative source on `build/v117-final-consolidated` is the 91-segment direct build. Follow [the current register](docs/release/V117_FINAL_ACCEPTANCE.md); build with `python tools/build_v117_modules.py --output qa/results/review/PLAY_GCC.html`. The tracked canonical playable is `PLAY_v117.html` and matches the source exactly. Earlier staged builders are historical, not a continuation path. Do not edit a generated playable directly, do not resume speculative optimisation. Explicit human acceptance and release freeze remain outstanding.
""")
p=ROOT/"AGENTS.md"
old=p.read_text()
p.write_text("""# Consolidated review branch override

On `build/v117-final-consolidated`, [the final acceptance register](docs/release/V117_FINAL_ACCEPTANCE.md) and direct module builder are authoritative. Do not use staged recipes, legacy scratch rebuilds, or the historical working-branch instructions below. Existing cricket, engine, save and design guardrails still apply. Any demonstrated release blocker must be addressed in its owning module, with a new explicit fingerprint and acceptance checks. Never change generated HTML independently or promote the protected release refs without approval.

"""+old)

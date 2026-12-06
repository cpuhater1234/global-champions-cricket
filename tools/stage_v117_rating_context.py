"""One-time, pinned draft readability change; update direct-source hashes."""
import json,shutil,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"tools"))
from build_v117_modules import load,require,sha
PIN="D3A87684AB67F31C939A86A011831AD48865A4A51546AAA3A1550921EECF7654"
require(sha(load())==PIN,"Unexpected review baseline")
source=ROOT/"v117-source"
manifest=json.loads((source/"manifest.json").read_text())
module=source/"065-mounted-controls.js"
data=module.read_bytes()
for e in json.loads((ROOT/"qa/v117_rating_context_edits.json").read_text()):
    old,new=e["before"].encode(),e["after"].encode()
    require(data.count(old)==1,"Non-unique anchor")
    data=data.replace(old,new,1)
module.write_bytes(data)
parts=[]
for row in manifest["segments"]:
    b=(source/row["file"]).read_bytes()
    if row["file"]!="065-mounted-controls.js":
        require(sha(b)==row["sha256"],"Unexpected unrelated module change")
    row.update(bytes=len(b),sha256=sha(b))
    parts.append(b)
html=b"".join(parts)
pin=sha(html)
manifest.update(reviewSha256=pin,reviewBytes=len(html))
(source/"manifest.json").write_text(json.dumps(manifest,indent=2)+"\n")
builder=ROOT/"tools/build_v117_modules.py"
s=builder.read_text()
require(s.count(PIN)==1 and s.count("SIZE=6602349")==1,"Unexpected builder")
builder.write_text(s.replace(PIN,pin).replace("SIZE=6602349","SIZE="+str(len(html))))
for name in ("PLAY_v117.html","qa/candidates/v116-authenticity-candidate.html"):
    (ROOT/name).write_bytes(html)
(ROOT/"qa/candidates/CANDIDATE_SHA256.txt").write_text(pin+"\n")
cache=ROOT/"tools"/"__pycache__"
if cache.exists():shutil.rmtree(cache)
print(json.dumps({"baseline":PIN,"candidate":pin,"bytes":len(html),"changedModules":[module.name]},indent=2))

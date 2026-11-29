"""Integrate the verified-source recovery change; refuse unexpected source anchors."""
import json,re,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"tools"))
from build_v117_modules import load,require,sha
PIN="B623486891387416F5D93B04415F38E9FAFEF67795D0FDEA353DE5921027DBF8"
original=load()
require(sha(original)==PIN,"Unexpected review base")
source=ROOT/"v117-source"
manifest=json.loads((source/"manifest.json").read_text())
edits=json.loads((ROOT/"qa/v117_keeper_recovery_edits.json").read_text())
parts={s["file"]:(source/s["file"]).read_bytes() for s in manifest["segments"]}
before=dict(parts)
for e in edits:
    old,new=e["before"].encode(),e["after"].encode()
    name=e["module"]
    require(parts[name].count(old)==1,"Non-unique anchor "+name)
    parts[name]=parts[name].replace(old,new,1)
changed={name for name in parts if parts[name]!=before[name]}
require(changed=={e["module"] for e in edits},"Unexpected changed modules")
for s in manifest["segments"]:
    name=s["file"]
    s.update(bytes=len(parts[name]),sha256=sha(parts[name]))
    if name in changed:(source/name).write_bytes(parts[name])
html=b"".join(parts[s["file"]] for s in manifest["segments"])
pin=sha(html)
manifest.update(reviewSha256=pin,reviewBytes=len(html))
(source/"manifest.json").write_text(json.dumps(manifest,indent=2)+"\n")
builder=ROOT/"tools/build_v117_modules.py"
s=builder.read_text()
require(s.count('PIN="'+PIN+'"')==1 and s.count("SIZE=6601248")==1,"Builder pin mismatch")
builder.write_text(s.replace('PIN="'+PIN+'"','PIN="'+pin+'"').replace("SIZE=6601248","SIZE="+str(len(html))))
for name in ("PLAY_v117.html","qa/candidates/v116-authenticity-candidate.html"):
    (ROOT/name).write_bytes(html)
(ROOT/"qa/candidates/CANDIDATE_SHA256.txt").write_text(pin+"\n")
print(json.dumps({"baseline":PIN,"candidate":pin,"bytes":len(html),"changedModules":sorted(changed)},indent=2))

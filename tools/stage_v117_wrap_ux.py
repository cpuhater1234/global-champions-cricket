"""Integrate the bounded review fixes in source, updating all fingerprints."""
import hashlib,json,re,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"tools"))
from build_v117_modules import load,require,sha
original=load()
PIN="F5F45274F55317E95342B73DCC30145AAD658DAB5A4E3481BA284C75AD3C1DAE"
require(sha(original)==PIN,"Incorrect review baseline")
source=ROOT/"v117-source"
manifest=json.loads((source/"manifest.json").read_text())
edits=json.loads((ROOT/"qa/v117_wrap_ux_edits.json").read_text())
parts={s["file"]:(source/s["file"]).read_bytes() for s in manifest["segments"]}
before=dict(parts)
for edit in edits:
    module=edit["module"]
    old,new=edit["before"].encode(),edit["after"].encode()
    require(parts[module].count(old)==1,"Non-unique source anchor: "+module)
    parts[module]=parts[module].replace(old,new,1)
changed={name for name in parts if parts[name]!=before[name]}
require(changed=={e["module"] for e in edits},"Unexpected module changes")
for s in manifest["segments"]:
    name=s["file"]
    s.update(bytes=len(parts[name]),sha256=sha(parts[name]))
    if name in changed:(source/name).write_bytes(parts[name])
output=b"".join(parts[s["file"]] for s in manifest["segments"])
pin=sha(output)
manifest.update(reviewSha256=pin,reviewBytes=len(output))
(source/"manifest.json").write_text(json.dumps(manifest,indent=2)+"\n")
builder=ROOT/"tools/build_v117_modules.py"
s=builder.read_text()
require(s.count('PIN="'+PIN+'"')==1 and s.count("SIZE=6600477")==1,"Builder pin changed")
builder.write_text(s.replace('PIN="'+PIN+'"','PIN="'+pin+'"').replace("SIZE=6600477","SIZE="+str(len(output))))
for f in ("PLAY_v117.html","qa/candidates/v116-authenticity-candidate.html"):
    (ROOT/f).write_bytes(output)
(ROOT/"qa/candidates/CANDIDATE_SHA256.txt").write_text(pin+"\n")
print(json.dumps({"baseline":PIN,"sha256":pin,"bytes":len(output),"changedModules":sorted(changed)},indent=2))

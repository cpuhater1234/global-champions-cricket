"""Apply visible late-draft guidance after the exact rating-context migration."""
import json,shutil,sys,re
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
cache=ROOT/"tools"/"__pycache__"
if cache.exists():shutil.rmtree(cache)
sys.path.insert(0,str(ROOT/"tools"))
from build_v117_modules import load,require,sha
base=load()
source=ROOT/"v117-source"
manifest=json.loads((source/"manifest.json").read_text())
module=source/"065-mounted-controls.js"
data=module.read_bytes()
edits=[
("const notApplicable=ui.sort==='keeping'||['newBall','middleBowl','death'].includes(ui.sort);","const notApplicable=ui.sort==='keeping'||['newBall','middleBowl','death'].includes(ui.sort);\n  const picked=X.roster(),needKeeper=picked.length>=12&&picked.length<15&&!picked.some(R.isKeeper);"),
("Select a player’s name to scout.</p><div class=\"gccuiPlayers\">","Select a player’s name to scout.</p>${needKeeper?'<p class=\"gccuiDraftHint\" role=\"status\"><strong>No specialist keeper selected.</strong> Consider drafting one before the last pick.</p>':''}<div class=\"gccuiPlayers\">"),
("roster.length>=12&&roster.length<15&&!roster.some(R.isKeeper)?'No specialist keeper selected. Consider drafting one before the last pick.':'Fifteen places. Every pick changes your options.'","'Fifteen places. Every pick changes your options.'")
]
for before,after in edits:
    a,b=before.encode(),after.encode()
    require(data.count(a)==1,"Missing guidance anchor "+before[:70])
    data=data.replace(a,b,1)
module.write_bytes(data)
parts=[]
for row in manifest["segments"]:
    b=(source/row["file"]).read_bytes()
    if row["file"]!=module.name:require(sha(b)==row["sha256"],"Unexpected changed module")
    row.update(bytes=len(b),sha256=sha(b))
    parts.append(b)
html=b"".join(parts)
pin=sha(html)
builder=ROOT/"tools/build_v117_modules.py"
s=builder.read_text()
require(s.count(sha(base))==1,"Unexpected builder pin")
builder.write_text(re.sub(r'(?m)^SIZE=\d+$','SIZE='+str(len(html)),s.replace(sha(base),pin)))
manifest.update(reviewSha256=pin,reviewBytes=len(html))
(source/"manifest.json").write_text(json.dumps(manifest,indent=2)+"\n")
for name in ("PLAY_v117.html","qa/candidates/v116-authenticity-candidate.html"):
    (ROOT/name).write_bytes(html)
(ROOT/"qa/candidates/CANDIDATE_SHA256.txt").write_text(pin+"\n")
if cache.exists():shutil.rmtree(cache)
print(json.dumps({"candidate":pin,"bytes":len(html),"changedModule":module.name},indent=2))

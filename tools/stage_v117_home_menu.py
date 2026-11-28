"""Stage presentation-only home ticker and menu changes on exact final-review checkpoint."""
import hashlib
import json
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
recipe=json.loads((ROOT/"qa/v117_home_menu_recipe.json").read_text())
out=Path(sys.argv[1])
assert not out.exists()
def sha(data):return hashlib.sha256(data).hexdigest().upper()
with tempfile.TemporaryDirectory() as tmp:
    base=Path(tmp)/"base.html"
    subprocess.run([sys.executable,str(ROOT/"tools/stage_v117_final_contrast.py"),str(base)],check=True,cwd=ROOT)
    data=base.read_bytes()
    assert sha(data)==recipe["baseSha256"]
    for edit in recipe["edits"]:
        old,new=edit["before"].encode(),edit["after"].encode()
        anchor=edit.get("anchorFile","v117-source/"+edit["module"])
        assert anchor=="v117-source/"+edit["module"] or (anchor=="qa/v117_final_contrast.css" and edit["module"]=="089-surface-style.css"),anchor
        assert (ROOT/anchor).read_bytes().count(old)==1,anchor
        assert data.count(old)==1,edit["module"]
        data=data.replace(old,new,1)
    out.parent.mkdir(parents=True,exist_ok=True)
    with out.open("xb") as f:f.write(data)
    report={"status":"PROVISIONAL","baseline":recipe["baseSha256"],"sha256":sha(data),"bytes":len(data),"changedModules":[x["module"] for x in recipe["edits"]]}
    (out.parent/"contrast-build.json").write_text(json.dumps(report,indent=2)+"\n")
    print(json.dumps(report,indent=2))

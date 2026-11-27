"""Pinned draft-room CSS pilot: exact anchors and later owners."""
import json,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"tools"))
from v117_module_build import build,require
root=Path("qa/results/cascade")
module="003-anonymous.css"
pairs=json.loads((Path(__file__).with_name("v117_draft_cascade_pairs.json")).read_text())
original=(root/"source"/module).read_bytes()
revised=original
for before,after,owner,count in pairs:
    a,b,c=(x.encode() for x in (before,after,owner))
    require(revised.count(a)==1 and revised.count(c)==1 and revised.index(a)<revised.index(c),before)
    revised=revised.replace(a,b)
require(len(original)-len(revised)==126,"Unexpected delta")
(root/"PLAY_css_candidate.html").rename(root/"PLAY_general_css_candidate.html")
report=build(root/"source",Path("PLAY_v117.html"),root/"PLAY_css_candidate.html",{module:revised})
require(report["candidate"]=="0ECEA8EE87E68EF99F60EF64F925783075F282C76D32033E0C60405822B70024","Unexpected fingerprint")
report.update(removedDeclarations=sum(x[3] for x in pairs),savedBytes=126)
(root/"draft-build.json").write_text(json.dumps(report,indent=2)+"\n")

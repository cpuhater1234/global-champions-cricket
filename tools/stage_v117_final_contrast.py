"""Stage the four narrowly scoped contrast corrections from pinned source."""
import json
import sys
from importlib.metadata import version
from pathlib import Path
from build_v117_modules import ROOT, BASE, FONT, load, require, sha

def main():
    require(len(sys.argv)==2,"Usage: python tools/stage_v117_final_contrast.py NEW_HTML")
    out=Path(sys.argv[1])
    require(not out.exists(),"Refusing to overwrite output")
    rows,baseline=load()
    module="089-surface-style.css"
    original=next(b for s,b in rows if s["file"]==module)
    anchor=b"#g8app .g8sheet :is(.g8statrow,.g8statrow span,.g8statrow b){color:#1d2a22}"
    require(original.count(anchor)==1,"Surface ownership anchor changed")
    patch=(ROOT/"qa/v117_final_contrast.css").read_bytes()
    require(b"</style" not in patch.lower() and b"\x00" not in patch,"Unsafe replacement")
    revised=original.replace(anchor,anchor+b"\n\n"+patch,1)
    staged=b"".join(revised if s["file"]==module else b for s,b in rows)
    require(staged==baseline.replace(original,revised,1),"Non-surface source changed")
    for name,v in (("fonttools","4.63.0"),("brotli","1.2.0")):
        require(version(name)==v,"Unexpected "+name+" version")
    sys.path.insert(0,str(ROOT/"qa"))
    from v117_optimize_fonts import optimize
    font_only,_=optimize(baseline)
    require(sha(font_only)==FONT,"Certified baseline mismatch")
    candidate,_=optimize(staged)
    require(font_only.count(original)==1 and candidate==font_only.replace(original,revised,1),"Unexpected non-surface change")
    out.parent.mkdir(parents=True,exist_ok=True)
    with out.open("xb") as f:f.write(candidate)
    report={"status":"PROVISIONAL","baseline":BASE,"fontBaseline":FONT,"sha256":sha(candidate),"bytes":len(candidate),"changedModule":module,"cssDeltaBytes":len(revised)-len(original)}
    (out.parent/"contrast-build.json").write_text(json.dumps(report,indent=2)+"\n")
    print(json.dumps(report,indent=2))

if __name__=="__main__":
    main()

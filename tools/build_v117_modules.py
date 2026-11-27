"""Build GCC v117 directly from version-controlled ordered source segments.

No legacy patch-chain execution. The pinned workspace is immutable until a
candidate passes a fresh release gate. Staged replacements are never certified.
"""
import argparse
import hashlib
import json
import re
import sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
SOURCE=ROOT/"v117-source"
BASE="FB7A838D48CC6EB67FE21B33EF1660AFB045A172458C95ECA8764C1333EF66EC"
FONT="FF9546933A5D2151DA2CB999D7D0F17C537A3EB2C1DF69FE13396E4457E2A82E"
def require(condition,message):
    if not condition: raise RuntimeError(message)
def sha(b):return hashlib.sha256(b).hexdigest().upper()
def load(source_only=False):
    m=json.loads((SOURCE/"manifest.json").read_text())
    require(m["schema"]==1 and m["baselineSha256"]==BASE and m["certifiedFontSha256"]==FONT,"Unexpected manifest pin")
    segments=m["segments"]
    require(len(segments)==91,"Unexpected segment count")
    require(sum(s["kind"]=="style" for s in segments)==23 and sum(s["kind"]=="script" for s in segments)==22,"Unexpected module inventory")
    rows=[]
    for i,s in enumerate(segments):
        name=s["file"]
        require(re.fullmatch(r"[0-9]{3}-[a-z0-9-]+\.(?:js|css|html\.part)",name) and name.startswith(f"{i:03d}-"),"Invalid module path/order")
        require((i%2==0)==(s["kind"]=="shell"),"Incorrect shell/module boundary")
        path=SOURCE/name
        require(path.is_file() and not path.is_symlink(),"Missing or unsafe source segment: "+name)
        data=path.read_bytes()
        require(len(data)==s["bytes"],"Source size changed: "+name)
        rows.append((s,data))
    joined=b"".join(b for _,b in rows)
    require(sha(joined)==BASE,"Modular source does not match pinned review")
    references=(ROOT/"PLAY_v117.html",ROOT/"qa/candidates/v116-authenticity-candidate.html")
    if source_only:
        require(all(not p.exists() and not p.is_symlink() for p in references),"Source-only mode requires an isolated workspace without generated HTML")
    else:
        require(all(p.is_file() and not p.is_symlink() for p in references),"Tracked reference files missing or unsafe; use --source-only only in an isolated workspace")
        require(joined==references[0].read_bytes(),"Tracked playable differs from source")
        require(joined==references[1].read_bytes(),"Tracked candidate differs from source")
    return rows,joined
def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--output",type=Path,required=True)
    p.add_argument("--mode",choices=["baseline","certified","candidate"],default="baseline")
    p.add_argument("--replace",action="append",default=[],metavar="MODULE=PATH")
    p.add_argument("--source-only",action="store_true",help="Build pinned baseline or certified output in an isolated workspace without generated reference HTML")
    args=p.parse_args()
    require(not args.source_only or args.mode!="candidate","Staged edits require tracked reference verification")
    require(not args.output.exists(),"Refusing to overwrite existing output")
    rows,baseline=load(source_only=args.source_only)
    output=baseline
    changes=[]
    if args.mode=="certified":
        require(not args.replace,"Certified builds cannot accept replacements")
        from importlib.metadata import version
        for name,v in (("fonttools","4.63.0"),("brotli","1.2.0")): require(version(name)==v,"Unexpected "+name+" version")
        sys.path.insert(0,str(ROOT/"qa"))
        from v117_optimize_fonts import optimize
        output,records=optimize(baseline)
        require(sha(output)==FONT and len(output)==6591396,"Certified optimisation fingerprint mismatch")
    elif args.mode=="candidate":
        require(bool(args.replace),"Candidate must explicitly replace at least one module")
        replacements={}
        for pair in args.replace:
            require("=" in pair,"Use MODULE=PATH")
            name,path=pair.split("=",1)
            require(name not in replacements,"Duplicate replacement: "+name)
            replacements[name]=Path(path).read_bytes()
        known={s["file"]:s for s,_ in rows if s["kind"] in ("style","script")}
        require(set(replacements)<=set(known),"Unknown or non-editable segment")
        result=[]
        for s,data in rows:
            name=s["file"]
            if name in replacements:
                new=replacements[name]
                require(new!=data and bool(new) and b"\x00" not in new,"Empty, unchanged or invalid replacement: "+name)
                new.decode("utf-8",errors="strict")
                require(not re.search(rb"</"+s["kind"].encode()+rb"(?=[\s/>])",new,re.I),"Replacement closes its inline block")
                changes.append({"module":name,"before":sha(data),"after":sha(new),"deltaBytes":len(new)-len(data)})
                data=new
            result.append(data)
        output=b"".join(result)
        require(sha(output)!=BASE,"Candidate unchanged")
    else: require(not args.replace,"Use candidate mode for replacements")
    args.output.parent.mkdir(parents=True,exist_ok=True)
    with args.output.open("xb") as f:f.write(output)
    print(json.dumps({"mode":args.mode,"status":"STAGED - NOT CERTIFIED" if args.mode=="candidate" else "PIN VERIFIED","sha256":sha(output),"bytes":len(output),"sourceSegments":len(rows),"sourceOnly":args.source_only,"changes":changes},indent=2))
if __name__=="__main__":main()

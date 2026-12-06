"""Build the pinned GCC v117 review directly from its consolidated modules.
No font conversion, staged edits, external dependencies or legacy patch chain.
"""
import argparse
import hashlib
import json
import re
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
SOURCE=ROOT/"v117-source"
PIN="2EAFAF04692550C031ECFC8004AFED34AB44E29CFF4F809B80887787D5AFFF57"
SIZE=6602677
def require(ok,message):
    if not ok:raise RuntimeError(message)
def sha(data):return hashlib.sha256(data).hexdigest().upper()
def accepted():
    """Read the pin from this file. A same-size rewrite must not keep a previously imported constant."""
    text=Path(__file__).read_text(encoding="utf-8")
    pins=re.findall(r'(?m)^PIN="([0-9A-F]{64})"$', text)
    sizes=re.findall(r'(?m)^SIZE=(\d+)$', text)
    require(len(pins)==1 and len(sizes)==1,"Unexpected builder pin")
    return pins[0], int(sizes[0])
def load():
    pin,size=accepted()
    m=json.loads((SOURCE/"manifest.json").read_text(encoding="utf-8"))
    require(m["schema"]==2 and m["reviewSha256"]==pin and m["reviewBytes"]==size,"Unexpected review manifest")
    rows=m["segments"]
    require(len(rows)==91 and sum(s["kind"]=="style" for s in rows)==23 and sum(s["kind"]=="script" for s in rows)==22,"Unexpected source inventory")
    require(not SOURCE.is_symlink(),"Unsafe source directory")
    parts=[]
    for i,s in enumerate(rows):
        name=s["file"]
        kind=s["kind"]
        require(re.fullmatch(r"[0-9]{3}-[a-z0-9-]+\.(?:js|css|html\.part)",name) and name.startswith(f"{i:03d}-"),"Invalid segment name/order")
        require((i%2==0)==(kind=="shell"),"Invalid module boundary")
        require(name.endswith({"style":".css","script":".js","shell":".html.part"}[kind]),"Segment kind mismatch")
        p=SOURCE/name
        require(p.is_file() and not p.is_symlink(),"Missing/unsafe segment: "+name)
        data=p.read_bytes()
        require(len(data)==s["bytes"] and sha(data)==s["sha256"],"Changed segment: "+name)
        parts.append(data)
    out=b"".join(parts)
    require(len(out)==size and sha(out)==pin,"Combined source does not match accepted review")
    return out
def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--output",type=Path,required=True)
    p.add_argument("--source-only",action="store_true",help="Require an isolated source workspace without generated HTML")
    args=p.parse_args()
    pin,size=accepted()
    require(not args.output.exists() and not args.output.is_symlink(),"Refusing to overwrite existing output")
    data=load()
    refs=(ROOT/"PLAY_v117.html",ROOT/"qa/candidates/v116-authenticity-candidate.html")
    if args.source_only:
        require(all(not r.exists() and not r.is_symlink() for r in refs),"Source-only requires isolated source without generated HTML")
    else:
        require(all(r.is_file() and not r.is_symlink() and r.read_bytes()==data for r in refs),"Tracked playable/compatibility alias mismatch")
        require((ROOT/"qa/candidates/CANDIDATE_SHA256.txt").read_text().strip()==pin,"Tracked pin mismatch")
    args.output.parent.mkdir(parents=True,exist_ok=True)
    with args.output.open("xb") as f:f.write(data)
    print(json.dumps({"status":"PIN VERIFIED","sha256":pin,"bytes":size,"sourceSegments":91,"sourceOnly":args.source_only},indent=2))
if __name__=="__main__":main()

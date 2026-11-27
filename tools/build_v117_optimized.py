"""Reproduce the certified font-optimised v117 from maintained source.

The historical builder runs in a temporary workspace. No tracked file or existing
output is overwritten. A new source fingerprint requires fresh certification.
"""
import argparse
import hashlib
import json
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path
from importlib.metadata import version

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"qa"))
from v117_optimize_fonts import optimize
BASE="FB7A838D48CC6EB67FE21B33EF1660AFB045A172458C95ECA8764C1333EF66EC"
CERTIFIED="FF9546933A5D2151DA2CB999D7D0F17C537A3EB2C1DF69FE13396E4457E2A82E"
def require(test,message):
    if not test: raise RuntimeError(message)
def sha(data):return hashlib.sha256(data).hexdigest().upper()
def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--output",type=Path,required=True)
    args=p.parse_args()
    output=args.output.resolve()
    require(not output.exists(),"Refusing to overwrite existing output")
    for name,expected in (("fonttools","4.63.0"),("brotli","1.2.0")):
        require(version(name)==expected,"Unexpected dependency version: "+name)
    with tempfile.TemporaryDirectory(prefix="gcc-v117-build-") as tmp:
        work=Path(tmp)
        for rel in ("GCC_v116_release (1).html","qa/scratch_build_final.mjs","qa/final-review-edits.json"):
            target=work/rel
            target.parent.mkdir(parents=True,exist_ok=True)
            shutil.copyfile(ROOT/rel,target)
        for folder in ("qa/results","qa/candidates"):
            (work/folder).mkdir()
        subprocess.run(["node",str(work/"qa/scratch_build_final.mjs")],cwd=work,check=True)
        rebuilt=(work/"qa/candidates/v116-authenticity-candidate.html").read_bytes()
        require(sha(rebuilt)==BASE,"Source changed; recertification required")
        require((work/"qa/candidates/CANDIDATE_SHA256.txt").read_text().strip().upper()==BASE,"Rebuilt pin mismatch")
        require(rebuilt==(ROOT/"PLAY_v117.html").read_bytes(),"Rebuild differs from review playable")
        require(rebuilt==(ROOT/"qa/candidates/v116-authenticity-candidate.html").read_bytes(),"Rebuild differs from review candidate")
        require((ROOT/"qa/candidates/CANDIDATE_SHA256.txt").read_text().strip().upper()==BASE,"Tracked baseline pin mismatch")
    result,records=optimize(rebuilt)
    require(sha(result)==CERTIFIED and len(result)==6591396,"Optimised output differs from certified candidate")
    require(len(records)==5 and all(x["status"]=="converted exact tables" for x in records),"Unexpected font conversion")
    output.parent.mkdir(parents=True,exist_ok=True)
    with output.open("xb") as f:f.write(result)
    print(json.dumps({"output":str(output),"baseline":BASE,"sha256":sha(result),"bytes":len(result),"savedBytes":len(rebuilt)-len(result),"certificationRun":45964913410},indent=2))
if __name__=="__main__":main()

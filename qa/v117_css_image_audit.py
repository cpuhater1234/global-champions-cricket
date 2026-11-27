"""Read-only CSS cascade inventory and pixel-exact WebP compression experiment."""
import base64
import hashlib
import io
import json
import re
from collections import defaultdict
from pathlib import Path

import tinycss2
from PIL import Image

SOURCE = Path("PLAY_v117.html")
PIN = "FB7A838D48CC6EB67FE21B33EF1660AFB045A172458C95ECA8764C1333EF66EC"
OUT = Path("qa/results/css-image-audit")
STYLE = re.compile(rb"<style\b([^>]*)>(.*?)</style\s*>", re.I | re.S)
WEBP = re.compile(rb"data:image/webp;base64,([A-Za-z0-9+/=]+)", re.I)
sha = lambda b: hashlib.sha256(b).hexdigest().upper()

def css_inventory(source):
    groups = defaultdict(list)
    parse_errors = []
    adjacent = []
    blocks = []
    def visit(rules, context, block):
        previous = None
        for rule in rules:
            if rule.type == "error":
                parse_errors.append({"block": block, "line": rule.source_line, "message": rule.message})
                previous = None
                continue
            if rule.type == "at-rule":
                name = rule.lower_at_keyword
                if rule.content is not None and name in {"media", "supports", "layer", "container", "scope", "starting-style", "document"}:
                    visit(tinycss2.parse_rule_list(rule.content, skip_comments=True, skip_whitespace=True),
                          context + [name + " " + tinycss2.serialize(rule.prelude).strip()], block)
                previous = None
                continue
            if rule.type != "qualified-rule":
                previous = None
                continue
            selector = tinycss2.serialize(rule.prelude).strip()
            body = tinycss2.serialize(rule.content)
            declarations = tinycss2.parse_declaration_list(rule.content, skip_comments=True, skip_whitespace=True)
            props = [{"property": d.name if d.name.startswith("--") else d.lower_name,
                      "value": tinycss2.serialize(d.value).strip(), "important": d.important}
                     for d in declarations if d.type == "declaration"]
            key = (tuple(context), selector)
            entry = {"block": block, "line": rule.source_line, "bodyHash": sha(body.encode()), "declarations": props}
            groups[key].append(entry)
            identity = (selector, body)
            if previous == identity:
                adjacent.append({"block": block, "line": rule.source_line, "selector": selector[:250],
                                 "context": context, "approxBytes": len(tinycss2.serialize([rule]).encode())})
            previous = identity
    for index, m in enumerate(STYLE.finditer(source), 1):
        attrs = m[1].decode("utf8")
        css = m[2].decode("utf8")
        blocks.append({"block": index, "attributes": attrs[:250], "bytes": len(m[2])})
        visit(tinycss2.parse_stylesheet(css, skip_comments=True, skip_whitespace=True), ["style attributes:" + attrs], index)
    repeated = []
    for (context, selector), entries in groups.items():
        if len(entries) < 2:
            continue
        values = defaultdict(set)
        for entry in entries:
            for d in entry["declarations"]:
                values[d["property"]].add((d["value"], d["important"]))
        conflicts = sorted(k for k,v in values.items() if len(v)>1)
        repeated.append({"context": list(context), "selector": selector[:250], "occurrences": len(entries),
                         "locations": [{"block": e["block"], "line": e["line"]} for e in entries],
                         "distinctBodies": len({e["bodyHash"] for e in entries}), "changedProperties": conflicts})
    # Same selector under different style IDs is also relevant; report it without implying equal cascade conditions.
    cross = defaultdict(list)
    for (context, selector), entries in groups.items():
        cross[(tuple(context[1:]), selector)].extend(entries)
    cross_block = []
    for (context, selector), entries in cross.items():
        blocks_seen = sorted({e["block"] for e in entries})
        if len(blocks_seen)<2:
            continue
        values=defaultdict(set)
        for entry in entries:
            for d in entry["declarations"]:
                values[d["property"]].add((d["value"],d["important"]))
        cross_block.append({"context":list(context),"selector":selector[:250],"blocks":blocks_seen,
                            "occurrences":len(entries),"changedProperties":sorted(k for k,v in values.items() if len(v)>1)})
    return {"styleBlocks": blocks, "parseErrors": parse_errors, "adjacentExactRuleCandidates": adjacent,
            "repeatedSelectors": sorted(repeated, key=lambda x: (-len(x["changedProperties"]),-x["occurrences"])),
            "crossBlockSelectors": sorted(cross_block,key=lambda x:(-len(x["changedProperties"]),-x["occurrences"])),
            "note": "Inventory only. Repetition can be intentional; selector, specificity, shorthand, media, layers, CSSOM and dynamic state must be checked before any removal."}

def optimize_images(source):
    records = []
    def replace(m):
        original = base64.b64decode(m[1], validate=True)
        with Image.open(io.BytesIO(original)) as im:
            im.load()
            rec = {"index": len(records)+1, "originalBytes":len(original),"size":list(im.size),"mode":im.mode}
            records.append(rec)
            if getattr(im,"n_frames",1) != 1 or any(k in im.info for k in ("icc_profile","exif","xmp")):
                rec["status"]="kept animation or metadata"
                return m[0]
            rgba = im.convert("RGBA").tobytes()
            best = m[0]
            for method in (4,6):
                buf = io.BytesIO()
                im.save(buf,format="WEBP",lossless=True,method=method,exact=True)
                payload=buf.getvalue()
                proposed=b"data:image/webp;base64,"+base64.b64encode(payload)
                if len(proposed)>=len(best):
                    continue
                with Image.open(io.BytesIO(payload)) as check:
                    if check.size!=im.size or check.convert("RGBA").tobytes()!=rgba:
                        continue
                best=proposed
            rec["savedHtmlBytes"]=len(m[0])-len(best)
            rec["status"]="pixel-identical smaller" if best!=m[0] else "kept original"
            return best
    candidate=WEBP.sub(replace,source)
    assert WEBP.sub(b"<WEBP>",source)==WEBP.sub(b"<WEBP>",candidate)
    assert len(list(WEBP.finditer(source)))==len(list(WEBP.finditer(candidate)))
    assert len(source)-len(candidate)==sum(r.get("savedHtmlBytes",0) for r in records)
    return candidate,records

def selftest():
    out=io.BytesIO()
    Image.new("RGB",(32,32),(12,34,56)).save(out,format="WEBP",quality=90)
    example=b'<style id="a">.x{color:red}.x{color:red}</style><style id="b">.x{color:blue}</style>'+b"data:image/webp;base64,"+base64.b64encode(out.getvalue())
    report=css_inventory(example)
    assert len(report["adjacentExactRuleCandidates"])==1
    assert report["crossBlockSelectors"][0]["changedProperties"]==["color"]
    candidate,records=optimize_images(example)
    assert len(records)==1 and len(candidate)<=len(example)

def main():
    selftest()
    source=SOURCE.read_bytes()
    assert sha(source)==PIN,"Unexpected baseline"
    assert source==Path("qa/candidates/v116-authenticity-candidate.html").read_bytes()
    css=css_inventory(source)
    candidate,records=optimize_images(source)
    OUT.mkdir(parents=True,exist_ok=True)
    (OUT/"css.json").write_text(json.dumps(css,indent=2)+"\n")
    report={"sourceSha256":PIN,"candidateSha256":sha(candidate),"originalBytes":len(source),
            "candidateBytes":len(candidate),"savedBytes":len(source)-len(candidate),"images":records,
            "cssBlocks":len(css["styleBlocks"]),"cssParseErrors":len(css["parseErrors"]),
            "crossBlockSelectors":len(css["crossBlockSelectors"]),
            "adjacentExactRuleCandidates":len(css["adjacentExactRuleCandidates"]),
            "outsideWebpUrlsByteIdentical":True,"promotionStatus":"NOT CERTIFIED"}
    (OUT/"summary.json").write_text(json.dumps(report,indent=2)+"\n")
    if len(candidate)<len(source):
        (OUT/"PLAY_image_experiment.html").write_bytes(candidate)
    print(json.dumps(report,indent=2))

if __name__=="__main__":
    main()

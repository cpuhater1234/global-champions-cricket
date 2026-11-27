"""Build provisional combined draft/analysis CSS plus certified fonts; never promote."""
import json
import sys
from importlib.metadata import version
from pathlib import Path
from build_v117_modules import ROOT, BASE, FONT, load, require, sha

def main():
    require(len(sys.argv)==2,"Usage: python tools/stage_v117_css_font.py NEW_OUTPUT_DIR")
    out=Path(sys.argv[1])
    require(not out.exists(),"Output directory must not exist")
    recipe=json.loads((ROOT/"qa/v117_combined_css_recipe.json").read_text())
    require(recipe["baseline"]==BASE,"Recipe baseline mismatch")
    rows,baseline=load()
    parts={s["file"]:b for s,b in rows}
    module=recipe["module"]
    original=parts[module]
    def apply(data, group):
        spec=recipe[group]
        for pair in spec["pairs"]:
            before,after=(x.encode("utf-8") for x in pair[:2])
            require(data.count(before)==1,"Missing or ambiguous anchor: "+pair[0])
            if group=="draft":
                owner=pair[2].encode("utf-8")
                require(data.count(owner)==1 and data.index(before)<data.index(owner),"Draft owner mismatch")
            data=data.replace(before,after,1)
        return data
    standard=parts["087-standard-style.css"]
    require(all(standard.count(x.encode())==1 for x in recipe["analysis"]["owners"]),"Analysis owner mismatch")
    draft=apply(original,"draft")
    analysis=apply(original,"analysis")
    combined=apply(draft,"analysis")
    require(combined==apply(analysis,"draft"),"Targeted edits overlap")
    require(len(original)-len(draft)==126 and len(original)-len(analysis)==227,"Individual byte delta mismatch")
    require(len(original)-len(combined)==353,"Combined byte delta mismatch")
    def assemble(body):
        return b"".join(body if s["file"]==module else b for s,b in rows)
    draft_html=assemble(draft)
    analysis_html=assemble(analysis)
    css_html=assemble(combined)
    require(sha(draft_html)==recipe["draft"]["expectedSha256"],"Draft candidate identity mismatch")
    for name,v in (("fonttools","4.63.0"),("brotli","1.2.0")):
        require(version(name)==v,"Unexpected "+name+" version")
    sys.path.insert(0,str(ROOT/"qa"))
    from v117_optimize_fonts import optimize
    font_only,_=optimize(baseline)
    require(sha(font_only)==FONT and len(font_only)==6591396,"Font reference mismatch")
    integrated,records=optimize(css_html)
    require(len(css_html)-len(integrated)==66106 and len(integrated)==6591043,"Unexpected integrated savings")
    # Independently combine the certified font bytes with the same exact CSS change.
    require(font_only.count(original)==1 and font_only.replace(original,combined,1)==integrated,"CSS and font changes do not commute")
    out.mkdir(parents=True,exist_ok=False)
    outputs={"draft":draft_html,"analysis":analysis_html,"combined-css":css_html,"combined-css-font":integrated}
    report={"status":"STAGED - NOT CERTIFIED","baseline":BASE,"changedCssModule":module,"cssSavedBytes":353,"fontSavedBytes":66106,"totalSavedBytes":66459,"outputs":{}}
    for name,data in outputs.items():
        (out/(name+".html")).write_bytes(data)
        report["outputs"][name]={"sha256":sha(data),"bytes":len(data)}
    (out/"foundation-candidate.css").write_bytes(combined)
    (out/"report.json").write_text(json.dumps(report,indent=2)+"\n")
    print(json.dumps(report,indent=2))

if __name__=="__main__":
    main()

"""Refine existing CSS owners: aligned rating grid, more editorial presentation."""
def refine_player_design(surface, decision):
    def edit(sheet, old, new):
        old,new=old.encode(),new.encode()
        assert sheet.count(old)==1,old[:100]
        return sheet.replace(old,new,1)
    decision=edit(decision,'--gcc-disclosure-body-padding:12px 12px 4px;\n  --gcc-disclosure-min-height:48px;\n  --gcc-disclosure-summary-padding:10px 12px;', '--gcc-disclosure-body-padding:12px 0 4px;\n  --gcc-disclosure-min-height:48px;\n  --gcc-disclosure-summary-padding:10px 12px;')
    surface=edit(surface,'font:600 13px/1.35 var(--vx-body, Arial, sans-serif);','font:600 14px/1.4 var(--vx-body, Arial, sans-serif);')
    surface=edit(surface,'font-size:15px; font-variant-numeric:tabular-nums; color:var(--rating-color,inherit);','font-size:17px; font-weight:800; font-variant-numeric:tabular-nums; color:var(--rating-color,inherit);')
    surface=edit(surface,'height:7px; border-radius:4px; background:#35483b; overflow:hidden;', 'height:6px; border-radius:2px; background:#3b5143; overflow:hidden;')
    surface=edit(surface,'background:#79b989;','background:var(--rating-color,#a7ce90);')
    surface=edit(surface,'--gcc-analysis-inset:var(--gcc-v9-panel-inset,14px); display:grid; gap:12px; padding:var(--gcc-analysis-inset); background:#1b261f; border:1px solid #647568; border-radius:6px;', '--gcc-analysis-inset:var(--gcc-v9-panel-inset,14px); display:grid; gap:16px; padding:var(--gcc-analysis-inset); background:#203028; border:0; border-radius:8px;')
    surface=edit(surface,'.gccSkillMeters{display:grid;grid-template-columns:minmax(0,1fr);gap:4px;margin:0;container-type:inline-size}', '.gccSkillMeters{display:grid;grid-template-columns:minmax(0,1fr);gap:8px;margin:0;container-type:inline-size}')
    surface=edit(surface,'gap:12px; min-height:32px;', 'gap:14px; min-height:36px;')
    surface=edit(surface,'gap:8px; }\n#g8dialog .gccSquadFigures>div {','gap:4px; padding:12px 0; background:#1d2c24; border-radius:8px; }\n#g8dialog .gccSquadFigures>div {')
    surface=edit(surface,'border:1px solid #647568; border-radius:5px; background:#243229; color:#f2efe4;','border:0; border-radius:0; background:transparent; color:#f2efe4;')
    surface=edit(surface,'#g8dialog .gccSquadFigures strong { font-size:22px;', '#g8dialog .gccSquadFigures strong { font-size:26px;')
    surface=edit(surface,'.gccAnalysisHeader { display:flex; align-items:center; flex-wrap:wrap; gap:8px 14px; padding-bottom:0; }','.gccAnalysisHeader { display:grid; grid-template-columns:minmax(0,1fr) auto; align-items:center; gap:4px 16px; padding-bottom:0; }')
    surface=edit(surface,'.gccAnalysisOverall { display:flex; align-items:baseline; gap:8px; }','.gccAnalysisOverall { display:flex; align-items:baseline; gap:8px; grid-column:2; grid-row:1 / span 2; }')
    surface=edit(surface,'.gccAnalysisOverall strong { font-size:26px;', '.gccAnalysisOverall strong { font-size:34px;')
    surface=edit(surface,'.gccAnalysisCover { margin-inline-start:auto; font-size:13px; }\n@media(max-width:390px){.gccAnalysisCover{flex-basis:100%;margin-inline-start:0}}','.gccAnalysisCover { grid-column:1; grid-row:2; font-size:12px; font-weight:600; color:#c1d2c4; min-width:0; overflow-wrap:break-word; }\n@media(max-width:390px){.gccAnalysisOverall{flex-direction:column;align-items:flex-end;gap:2px}.gccAnalysisOverall strong{font-size:30px}}')
    # The mobile menu should anchor to the viewport-wide HUD, not to an individual trigger.
    surface=edit(surface,'#g8hud .gccUtilityMenu>div{\n  position:absolute;', '#g8hud .gccUtilityMenu>div{\n  position:absolute;')
    marker='#g8hud .gccMenuItem{\n'
    surface=edit(surface, marker, '@media(max-width:600px){\n  #g8hud#g8hud>nav[aria-label="Game menu"],#g8hud .gccUtilityMenu{position:static}\n  #g8hud .gccUtilityMenu>div{inset:calc(100% + 8px) 12px auto auto}\n}\n'+marker)
    return surface,decision

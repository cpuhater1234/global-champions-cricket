"""Interaction geometry. Replace the original CSS owners; no cascade overlay."""
def refine_controls(surface, decision):
    def edit(sheet, old, new):
        old, new = old.encode(), new.encode()
        assert sheet.count(old) == 1, old[:100]
        return sheet.replace(old, new, 1)
    # Utility menu: one popover surface, aligned icon and label columns, no nested frames.
    surface = edit(surface, 'gap:5px;width:min(17rem,calc(100vw - 24px));max-height:65vh;overflow:auto;padding:7px;', 'gap:2px;width:min(18rem,calc(100vw - 24px));max-height:65vh;overflow:auto;padding:8px;')
    surface = edit(surface, 'background:#111b15;border:1px solid #69776a;border-top:3px solid #c66a2e;border-radius:5px;box-shadow:0 8px 18px #0008;', 'background:#202c25;border:1px solid #6a7f70;border-radius:10px;box-shadow:0 12px 28px #0009;')
    surface = edit(surface, 'display:flex;align-items:center;gap:11px;width:100%;min-height:46px;padding:10px 12px;margin:0;', 'display:grid;grid-template-columns:24px minmax(0,1fr);align-items:center;gap:12px;width:100%;min-height:48px;padding:10px 12px;margin:0;')
    surface = edit(surface, 'text-align:left;white-space:normal;overflow-wrap:anywhere;background:#25372b;\n  border:1px solid #526357;border-radius:4px;color:#f2efe4;font:700 14px/1.35', 'text-align:left;white-space:normal;overflow-wrap:break-word;background:transparent;\n  border:0;border-radius:5px;color:#f2efe4;font:600 15px/1.4')
    surface = edit(surface, '#g8hud .gccMenuItem>span{color:inherit}\n#g8hud .gccMenuItem:hover:enabled{background:#1d7a46;border-color:#a5c6ad;color:#fff;cursor:pointer}', '#g8hud .gccMenuItem>span{color:inherit;min-width:0}\n#g8hud .gccMenuItem>span:first-child{display:grid;place-items:center;color:#e6c17b}\n#g8hud .gccMenuItem[data-action=careerProfile]{margin-bottom:6px}\n#g8hud .gccMenuItem:hover:enabled{background:#34483b;color:#fff;cursor:pointer}\n#g8hud .gccMenuItem:active:enabled{background:#42604b}')
    surface = edit(surface, 'flex:none;width:18px;height:18px;color:inherit}', 'flex:none;width:20px;height:20px;color:inherit}')
    # Native choice controls: retain system keyboard and mobile picker behaviour.
    surface = edit(surface, 'appearance:none; box-sizing:border-box; width:100%; min-width:0; min-height:44px;\n  padding:9px 38px 9px 12px; border:1px solid #627469; border-radius:8px;', 'appearance:none; box-sizing:border-box; width:100%; min-width:0; min-height:48px;\n  padding:10px 40px 10px 14px; border:1px solid #708276; border-radius:6px;')
    surface = edit(surface, 'right 13px center/16px 16px no-repeat;\n  color:#f2efe4; color-scheme:dark; cursor:pointer;\n  font:600 14px/1.35 var(--vx-body, Arial, sans-serif);', 'right 14px center/16px 16px no-repeat;\n  color:#f2efe4; color-scheme:dark; cursor:pointer;\n  font:600 15px/1.4 var(--vx-body, Arial, sans-serif);')
    # Expandable content: same inset for summary and body, no internal separator.
    decision = edit(decision, '--gcc-disclosure-gutter:var(--gcc-disclosure-local-gutter,clamp(14px,2vw,18px))', '--gcc-disclosure-gutter:var(--gcc-disclosure-local-gutter,16px)')
    decision = edit(decision, 'background:#1b261f!important;border:1px solid #647568!important;border-radius:5px!important;padding:0!important', 'background:#202e25!important;border:1px solid #465e4e!important;border-radius:8px!important;padding:0!important')
    decision = edit(decision, 'padding:var(--gcc-disclosure-body-padding,14px var(--gcc-disclosure-gutter) 16px)!important;', 'padding:var(--gcc-disclosure-body-padding,12px var(--gcc-disclosure-gutter) 16px)!important;')
    decision = edit(decision, 'gap:14px!important;list-style:none!important;min-height:var(--gcc-disclosure-min-height,50px)!important;padding:var(--gcc-disclosure-summary-padding,11px var(--gcc-disclosure-gutter))!important;', 'gap:12px!important;list-style:none!important;min-height:var(--gcc-disclosure-min-height,48px)!important;padding:var(--gcc-disclosure-summary-padding,12px var(--gcc-disclosure-gutter))!important;')
    decision = edit(decision, 'border-radius:4px;background:#243229!important;color:#f2efe4!important;font:700 15px/1.35', 'border-radius:7px;background:#2b3b30!important;color:#f2efe4!important;font:650 15px/1.4')
    decision = edit(decision, 'details:where(:not(.gccUtilityMenu)):is([open],:hover) > summary{background:#34483a!important}', 'details:where(:not(.gccUtilityMenu)):is([open],:hover) > summary{background:#34483b!important}')
    decision = edit(decision, '--gcc-disclosure-body-padding:8px 0 0;\n  --gcc-disclosure-min-height:44px;\n  --gcc-disclosure-summary-padding:8px 10px;', '--gcc-disclosure-body-padding:12px 12px 4px;\n  --gcc-disclosure-min-height:48px;\n  --gcc-disclosure-summary-padding:10px 12px;')
    # Draft filters: align search and choice fields on a single baseline and inset.
    decision = edit(decision, '.gccuiDraft .gccuiFilters{padding:10px 14px;gap:10px}', '.gccuiDraft .gccuiFilters{padding:12px 14px;gap:12px;align-items:end}')
    decision = edit(decision, '.gccuiDraft .gccuiFilters label{gap:4px}', '.gccuiDraft .gccuiFilters label{gap:8px}')
    return surface, decision

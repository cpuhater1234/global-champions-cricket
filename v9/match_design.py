"""Broadcast geometry: edit the existing declaration owners, never append a cascade."""
def refine_match_design(ordered):
    def edit(old, new):
        old, new = old.encode(), new.encode()
        owners = [i for i, part in enumerate(ordered) if old in part]
        assert len(owners) == 1 and ordered[owners[0]].count(old) == 1, (old[:120], owners)
        i = owners[0]
        ordered[i] = ordered[i].replace(old, new, 1)
    # Quiet secondary statistics; put the match itself in the visual foreground.
    edit('background:linear-gradient(180deg,#25382e,#192920)!important;\n  border:1px solid var(--gcc-line)!important;border-radius:12px!important;overflow:hidden;\n  box-shadow:0 18px 40px -28px #000', 'background:#203027!important;\n  border:0!important;border-radius:8px!important;overflow:hidden;\n  box-shadow:none')
    edit('padding:var(--gcc-v9-panel-inset);gap:var(--gcc-v9-label-gap);border-right:1px solid var(--gcc-line)!important;', 'padding:12px var(--gcc-v9-panel-inset);gap:4px;border-right:0!important;')
    edit('font-size:2.4rem!important;\n  font-weight:800;line-height:1.05;color:#fff;', 'font-size:2.1rem!important;\n  font-weight:800;line-height:1.05;color:#fff;')
    edit('border-radius:10px!important;padding:1rem 1.1rem!important;\n  position:relative;overflow:hidden;box-shadow:0 14px 30px -18px var(--side)', 'border-radius:6px!important;padding:1.4rem 1.2rem!important;\n  position:relative;overflow:hidden;box-shadow:none')
    edit('width:46px;height:46px;border-radius:50%;\n  background:#050d16;border:2px solid var(--vx-glow);font-family:var(--vx-display)!important;font-weight:800;\n  text-transform:uppercase;font-size:1.05rem;color:var(--vx-ink);box-shadow:0 0 22px -6px var(--vx-glow)', 'width:46px;height:46px;border-radius:4px;\n  background:#202c25;border:0;font-family:var(--vx-display)!important;font-weight:800;\n  text-transform:uppercase;font-size:1.05rem;color:#f4f1e3;box-shadow:none')
    edit('#g8app#g8app #g8stage .gccuiFixtureActions{background:#f4f1e3!important;color:#1d2a22!important;border-bottom:1px solid #b9b4a0!important}', '#g8app#g8app #g8stage .gccuiFixtureActions{background:#f4f1e3!important;color:#1d2a22!important;border-bottom:0!important}')
    edit('border-top:1px solid #b9b4a0!important;\n  border-left:4px solid #c66a2e!important}', 'border-top:0!important;\n  border-left:0!important}')
    # The preview's ClubMark is a wrapper. The former selector missed it.
    edit('#g8dialog[data-prompt=prepare] .g8previewside{display:grid!important;grid-template-columns:48px minmax(0,1fr)!important;grid-template-rows:auto auto!important;gap:4px 10px!important;align-items:center;text-align:left!important;padding:10px 12px!important}', '#g8dialog[data-prompt=prepare] .g8previewside{display:grid!important;grid-template-columns:48px minmax(0,1fr)!important;grid-template-rows:auto auto!important;gap:4px 14px!important;align-items:center;text-align:left!important;padding:16px!important}')
    edit('#g8dialog[data-prompt=prepare] .g8previewside>.g8badge{grid-row:1/3!important;width:46px!important;height:46px!important;min-width:46px!important;margin:0!important;font-size:13px!important}', '#g8dialog[data-prompt=prepare] .g8previewside>.gccV9PreviewBadge{grid-column:1;grid-row:1/3;display:grid;place-items:center;min-width:0;width:48px}\n#g8dialog[data-prompt=prepare] .g8previewside>.gccV9PreviewBadge>.g8badge{width:46px!important;height:50px!important;min-width:46px!important;margin:0!important;font-size:13px!important}')
    edit('#g8dialog[data-prompt=prepare] .g8previewside h3{font-size:19px!important;line-height:1.25!important;margin:0!important}', '#g8dialog[data-prompt=prepare] .g8previewside h3{grid-column:2;grid-row:1;align-self:end;font-size:clamp(1rem,2vw,1.35rem)!important;line-height:1.2!important;margin:0!important;min-width:0;overflow-wrap:break-word}')
    edit('#g8dialog[data-prompt=prepare] .g8previewside>span:last-child{grid-column:2!important;font-size:12px!important;margin:0!important}', '#g8dialog[data-prompt=prepare] .g8previewside>span:last-child{grid-column:2!important;grid-row:2;align-self:start;font-size:12px!important;margin:0!important}')
    edit('padding:0 0 12px!important;border:0!important;border-bottom:1px solid #68747a!important;font-size:12px!important', 'padding:0 0 12px!important;border:0!important;font-size:13px!important')
    edit('margin-top:16px; padding:14px; border:1px solid #52655a; border-radius:8px;\n  background:#1b261f; color:#f2efe4;', 'margin-top:16px; padding:16px; border:0; border-radius:6px;\n  background:#24362b; color:#f2efe4;')
    edit('.gccTacticsGrid>label { display:grid; gap:6px; min-width:0; }', '.gccTacticsGrid>label { display:grid; gap:10px; min-width:0; align-content:start; }')
    edit('#g8dialog .gccPreviewSection { margin:0 0 6px; border-bottom:1px solid #52655a; }', '#g8dialog .gccPreviewSection { margin:0 0 8px; border-bottom:0; }')
    # Broadcast scoreboard: recognisable active innings and correctly sized badge wrappers.
    edit('#g8app .gccuiLiveScoreboard { padding:12px; background:var(--gcc-panel); border-radius:8px; }', '#g8app .gccuiLiveScoreboard { padding:16px; background:#1d2c25; border-radius:8px; }')
    edit('min-width:0; padding:10px; background:var(--gcc-inset); border-left:3px solid transparent;', 'min-width:0; padding:14px; background:#15221c; border-left:4px solid transparent; border-radius:4px;')
    edit('#g8app .gccuiLiveSide.is-batting { background:var(--gcc-raised); border-left-color:var(--side); }', '#g8app .gccuiLiveSide.is-batting { background:#2c4033; border-left-color:var(--side); }')
    edit('#g8app#g8app#g8app .gccuiLiveScoreboard .gccuiLiveSide>header>.g8badge {', '#g8app#g8app#g8app .gccuiLiveScoreboard .gccuiLiveSide>header>.gccV9PreviewBadge {display:grid;place-items:center;flex:0 0 38px;min-width:0}\n#g8app#g8app#g8app .gccuiLiveScoreboard .gccuiLiveSide>header>.gccV9PreviewBadge>.g8badge {')
    edit('font-size:clamp(.9rem,1.65vw,1.2rem)!important;', 'font-size:clamp(.95rem,1.65vw,1.3rem)!important;')
    edit('grid-template-rows:clamp(1.6rem,4vw,2.7rem) auto;', 'grid-template-rows:clamp(1.6rem,4vw,3.1rem) auto;')
    edit('font:800 clamp(1.6rem,4vw,2.7rem)/1 var(--vx-display,Arial,sans-serif)!important;', 'font:800 clamp(1.6rem,4vw,3.1rem)/1 var(--vx-display,Arial,sans-serif)!important;')
    edit('#g8app .gccuiLiveSide>header>.g8badge { display:none!important; }', '#g8app#g8app#g8app .gccuiLiveScoreboard .gccuiLiveSide>header>.gccV9PreviewBadge { display:none!important; }')
    # Pre-match is a career moment rather than a tiny text notification.
    edit('width:min(100%,620px); max-width:none; margin-inline:auto;', 'width:min(100%,760px); max-width:none; margin-inline:auto;')
    edit('padding:clamp(14px,3vw,22px); text-align:left;', 'padding:clamp(24px,4vw,44px); text-align:left;')
    edit('margin:4px 0!important; font-size:clamp(1.25rem,2.5vw,1.75rem)!important;', 'margin:12px 0!important; font-size:clamp(1.5rem,3vw,2.5rem)!important;')
    edit('gap:8px; margin-top:12px;\n}\n#g8app .gccuiPreMatch .gccuiPreMatchActions button', 'gap:12px; margin-top:24px;\n}\n#g8app .gccuiPreMatch .gccuiPreMatchActions button')

"""Selection workspace styling: replace the existing owners, not the cascade."""
def refine_selection_design(surface, perfection):
    def edit(sheet, old, new):
        old, new = old.encode(), new.encode()
        assert sheet.count(old) == 1, (old[:120], sheet.count(old))
        return sheet.replace(old, new, 1)
    # Keep the proven track height and a consistent, high-contrast fill.
    surface = edit(surface, 'height:6px; border-radius:2px; background:#3b5143;', 'height:7px; border-radius:2px; background:#35483b;')
    surface = edit(surface, 'background:var(--rating-color,#a7ce90);', 'background:#a7ce90;')
    # Group coverage as one inset, not eight individually framed counters.
    # Remove the obsolete generic rule that out-ranked the squad dialog's owner.
    perfection = edit(perfection, '#g8app#g8app#g8app .gccuiCoverageItem{display:inline-flex!important;align-items:baseline!important;gap:5px!important;width:auto!important;padding:4px 8px!important;border:1px solid var(--gcc-line)!important;border-radius:999px!important}\n', '')
    perfection = edit(perfection, '#g8app#g8app#g8app .gccuiRoleCoverage>div{display:flex!important;flex-wrap:wrap!important;gap:6px!important}\n', '')
    perfection = edit(perfection, 'grid-template-columns:repeat(2,minmax(0,1fr)); gap:5px 8px!important;', 'grid-template-columns:repeat(2,minmax(0,1fr)); gap:2px 16px!important; background:#1d2c24; padding:8px 12px; border-radius:6px;')
    perfection = edit(perfection, 'gap:6px!important; min-width:0; min-height:32px; padding:5px 8px!important; width:auto!important;\n  background:#1e2b23; border:1px solid #435247!important; border-radius:4px!important;\n  color:#d8ded1; font-size:12px; line-height:1.25;', 'gap:8px!important; min-width:0; min-height:34px; padding:4px 0!important; width:auto!important;\n  background:transparent; border:0!important; border-radius:0!important;\n  color:#d8ded1; font-size:13px; line-height:1.35;')
    perfection = edit(perfection, 'text-align:right; color:#f2efe4; font-size:15px; font-variant-numeric:tabular-nums;', 'text-align:right; color:#e6c17b; font-size:18px; font-weight:800; font-variant-numeric:tabular-nums;')
    # Clear roster hierarchy using role headers, spacing and a quiet row rhythm.
    perfection = edit(perfection, 'margin:8px 0 0!important; padding:0!important; border:1px solid #435247!important; border-radius:5px!important; overflow:hidden; background:#19231c;', 'margin:12px 0 0!important; padding:0!important; border:0!important; border-radius:6px!important; overflow:hidden; background:#19231c;')
    perfection = edit(perfection, 'background:#26362c!important; border-bottom:1px solid #435247; font-size:13px!important;', 'background:#2b4033!important; border-bottom:0; font-size:13px!important;')
    perfection = edit(perfection, '{ border-top:1px solid #35463b!important; }', '{ border-top:0!important; }')
    perfection = edit(perfection, 'align-self:stretch; border-left:1px solid #35463b; font-size:20px!important;', 'align-self:stretch; border-left:0; font-size:20px!important;')
    perfection = edit(perfection, 'padding:12px; gap:12px; }\n#g8app#g8app#g8app .gccuiDraft .gccuiRoleCoverage>div,', 'padding:14px; gap:16px; }\n#g8app#g8app#g8app .gccuiDraft .gccuiRoleCoverage>div,')
    # Compact editorial desk: the current turn / selection state has more space.
    perfection = edit(perfection, 'grid-template-columns: minmax(0, 1fr) minmax(0, 1.25fr);\n  margin-block-end: 16px;', 'grid-template-columns: minmax(0, .8fr) minmax(0, 1.4fr);\n  margin-block-end: 16px;')
    perfection = edit(perfection, 'grid-template-columns: minmax(0, 1fr) minmax(0, 1.25fr);\n  align-items: stretch;', 'grid-template-columns: minmax(0, .8fr) minmax(0, 1.4fr);\n  align-items: stretch;')
    perfection = edit(perfection, 'padding: clamp(16px, 2.6vw, 34px);\n  background: var(--draft-paper);', 'padding: clamp(16px, 2vw, 28px);\n  background: var(--draft-paper);')
    perfection = edit(perfection, 'padding: clamp(16px, 2.4vw, 30px);\n  align-content: center;', 'padding: clamp(16px, 2vw, 28px);\n  align-content: center;')
    return surface, perfection

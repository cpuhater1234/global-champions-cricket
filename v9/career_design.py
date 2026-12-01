"""Career milestones: refine existing CSS declaration owners, without adding a stylesheet."""
def refine_career_design(ordered):
    def edit(old, new):
        old, new = old.encode(), new.encode()
        owners = [i for i, part in enumerate(ordered) if old in part]
        assert len(owners) == 1 and ordered[owners[0]].count(old) == 1, (old[:120], owners)
        i = owners[0]
        ordered[i] = ordered[i].replace(old, new, 1)
    # Recruitment counters share one surface rather than separately framed cards.
    edit('#g8app .g8signingcounts>div{padding:12px!important;min-width:0}', '#g8app .g8signingcounts>div{padding:16px!important;min-width:0;border:0!important;border-radius:0!important;background:transparent!important;box-shadow:none!important}')
    edit('#g8app .g8signingcounts{grid-template-columns:repeat(2,minmax(0,1fr))!important;gap:12px!important;margin:0 0 16px!important}', '#g8app .g8signingcounts{grid-template-columns:repeat(2,minmax(0,1fr))!important;gap:0!important;margin:0 0 20px!important;background:#203329;border-radius:6px}')
    edit('#g8app .g8signingcounts strong{font-size:28px!important;line-height:1.1!important}', '#g8app .g8signingcounts strong{font-size:clamp(1.75rem,3vw,2.5rem)!important;line-height:1.1!important;color:#e6c17b!important}')
    # Give season conclusion its own editorial hierarchy, retaining the paper surface.
    edit('#g8app .gccuiReview .g8reviewsummary{gap:12px!important;padding:18px!important}', '#g8app .gccuiReview .g8reviewsummary{gap:16px!important;padding:clamp(16px,2.5vw,32px)!important}')
    edit('#g8app .gccuiReview .g8reviewsummary .g8metrics>div{min-width:0;padding:8px 4px!important;text-align:center}', '#g8app .gccuiReview .g8reviewsummary .g8metrics>div{min-width:0;padding:12px 4px!important;text-align:center;border:0!important;background:transparent!important;box-shadow:none!important}')
    edit('#g8app .gccuiReview .g8reviewsummary .g8metrics strong{font-size:26px!important;line-height:1.2!important}', '#g8app .gccuiReview .g8reviewsummary .g8metrics strong{font-size:clamp(1.75rem,3vw,2.5rem)!important;line-height:1.1!important;font-variant-numeric:tabular-nums}')
    edit('#g8app .gccuiReview .g8reviewsummary .g8metrics span{font-size:12px!important;line-height:1.4!important;display:block;min-height:2.8em}', '#g8app .gccuiReview .g8reviewsummary .g8metrics span{font-size:13px!important;line-height:1.4!important;display:block;min-height:2.8em}')
    edit('background:linear-gradient(160deg,#4a3a12,#14243a 60%)!important;border:1px solid #b8923a!important;\n  border-top:4px solid #ffd24a!important;box-shadow:0 0 90px -30px rgba(255,210,74,.6)!important', 'background:linear-gradient(125deg,#4c3d22,#25352a 70%)!important;border:1px solid #b8923a!important;\n  border-top:4px solid #e6c17b!important;box-shadow:none!important')
    # A single offseason narrative, with the next action separated by space instead of a rule.
    edit('#g8app .gccuiCareer .gccuiOffseasonSummary>h2{max-width:none!important;font-size:24px!important;line-height:1.25!important;margin:0 0 14px!important;', '#g8app .gccuiCareer .gccuiOffseasonSummary>h2{max-width:none!important;font-size:clamp(1.5rem,3vw,2.125rem)!important;line-height:1.2!important;margin:0 0 16px!important;')
    edit('#g8app .gccuiCareer .gccuiOffseasonActions{grid-column:1/-1;border-top:1px solid var(--gcc-line);padding-top:16px}', '#g8app .gccuiCareer .gccuiOffseasonActions{grid-column:1/-1;border-top:0;padding-top:20px}')
    edit('margin:12px 0 0!important;padding:12px 0 0!important;border-top:1px solid #555;font-size:14px!important;line-height:1.5!important', 'margin:16px 0 0!important;padding:0!important;border-top:0;font-size:14px!important;line-height:1.5!important')
    # History: prestigious record book with one metrics surface and a gold championship accent.
    edit('.gccHistorySummary{background:#1d2b23;border:1px solid var(--gcc-line);border-radius:8px;padding:var(--gcc-v9-panel-inset,14px);display:grid;gap:10px;min-width:0}', '.gccHistorySummary{background:#24382c;border:0;border-radius:8px;padding:clamp(16px,2.5vw,28px);display:grid;gap:16px;min-width:0}')
    edit('.gccHistoryMetrics{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:8px;margin:0;min-width:0}', '.gccHistoryMetrics{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:8px;margin:0;min-width:0;background:#17271e;border-radius:6px;padding:8px}')
    edit('min-width:0;background:#263a2e;border-radius:6px;padding:12px 6px;text-align:center}', 'min-width:0;background:transparent;border-radius:0;padding:12px 6px;text-align:center}')
    edit('font-size:clamp(1.15rem,2.2vw,1.75rem);line-height:1.15;margin:0;overflow-wrap:break-word;max-width:100%}', 'font-size:clamp(1.15rem,3vw,2.25rem);line-height:1.15;margin:0;overflow-wrap:break-word;max-width:100%}')
    edit('.gccHistorySeason{display:grid;grid-template-rows:auto auto 1fr auto;gap:6px;min-width:0;padding:14px;background:#1d2b23;border:1px solid var(--gcc-line);border-radius:8px}', '.gccHistorySeason{display:grid;grid-template-rows:auto auto 1fr auto;gap:10px;min-width:0;padding:18px;background:#203128;border:0;border-radius:6px;box-shadow:inset 3px 0 #466151}')
    edit('.gccHistorySeason.is-champion{background:#293b2b;border-color:#a08c54}', '.gccHistorySeason.is-champion{background:#383728;box-shadow:inset 3px 0 #e6c17b}')
    edit('.gccHistorySeason>header>strong{color:#e0c58a;font-size:1.35rem;', '.gccHistorySeason>header>strong{color:#e0c58a;font-size:1.65rem;')
    edit('.gccLegacyRating{display:flex;align-items:baseline;justify-content:space-between;gap:8px;flex-wrap:wrap;color:#c0d1c2;padding:4px 0 0}', '.gccLegacyRating{display:flex;align-items:baseline;justify-content:space-between;gap:12px;flex-wrap:wrap;color:#dce8dc;padding:16px 0 4px}')
    edit('.gccLegacyRating>strong{color:#e0c58a;font-size:1.375rem;', '.gccLegacyRating>strong{color:#e0c58a;font-size:clamp(1.5rem,3vw,2.5rem);')

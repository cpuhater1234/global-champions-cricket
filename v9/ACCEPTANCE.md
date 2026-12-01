# GCC v9 consolidated acceptance checkpoint

Exact playable: GCC_v9_React_Guide_Refinement.html
SHA-256: 463c0ab6cb0e750e7e341e54c237d6de83d596149f83828b0df3855aa6bdbb0f

No gameplay, visual, or player data changes. Source rebuilt byte-for-byte and matched the standalone playable. No GitHub writes.

Current evidence:
- career.log: 22 passed live Chromium checkpoints, through delivery updates, over markers and crease table. Run terminated at the 180s execution limit. No complete layout report was written by this original run; this is not a full-career pass.
- history-current.log/history-geometry.json/history-visuals: 15 controlled archive, empty archive and Legacy checks across 320, 390, 768, 1024, 1440px.
- trade-current.log/trade-geometry.json/trade-visuals: 15 controlled builder, review and release checks across the same five widths. No predictive trade metrics.
- development-current.log/development-visuals: 10 controlled offseason and team-analysis layout checks across the same widths.
- native.log: native storage attempt blocked by browser policy at loopback HTTP navigation, before any storage assertions. Native saves unverified.
- No Firefox or WebKit execution in this pass.

Test maintenance: updated stale archive/trade selectors and expectations in check_v117_browser_cert.py and check_campaign.py; syntax checked. Added incremental responsive-report writing to the long journey so interrupted runs retain measured evidence. The modified long journey and campaign test have not yet been rerun end-to-end; do not treat these edits as certified.

Guide verification from the immediately preceding checkpoint applies to the unchanged exact hash. Other historical README entries refer to their own earlier builds.

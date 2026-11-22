# GCC v117 release playtest

Use the [pinned playable build](https://github.com/cpuhater1234/global-champions-cricket/blob/c0daf733e64a21be94f9214d019dcee41dab8a8d/PLAY_v117.html) for this review. Download the HTML and open it in a browser. Start a fresh career in a separate browser profile if you have a career in progress.

SHA-256 `2bcb3a9609f1a945fa2c1844a51dd51361836707b36d5dc9c24a05dcc64e1c00`

## Player review

Allow about 20 minutes. Record the club, season and round for any issue.

- [ ] Choose a club and complete the first draft. Check that the draft pace works and the squad needs display helps you find keepers, openers, pace and spin.
- [ ] Lodge a manual XI and change the batting order. Check that the selection and order are clear before confirming.
- [ ] Set captaincy plans, play three or four league matches and review each scorecard. Look for clear consequences from your choices, readable ball-by-ball updates and believable changes of pace through the innings.
- [ ] Try a noticeably weaker XI against a strong opponent. Record whether the difference shows through in the innings and decisions available to you. Repeat with a stronger XI if time allows.
- [ ] Reload after a match and choose Continue Career. Check the round, XI, batting order, captaincy plans and latest result.
- [ ] Record whether the draft, team selection and matchday screens feel coherent. Note any layout or cricket wording that gets in the way.

Use the short match sample to judge presentation and the feel of individual matches. Use the [gameplay audit in the release handoff](https://github.com/cpuhater1234/global-champions-cricket/blob/v117/docs/release/V117_HANDOFF.md) for chase rates, all-outs and other distribution checks.

## Browser playthrough on v117-rc1

The [published build check](https://github.com/cpuhater1234/global-champions-cricket/actions/runs/44993243930) resumed a disposable Mumbai save, played one league match, checked the result and scorebook at 1,150, 390 and 320 px, and reopened the game to confirm the result, ladder and next fixture persisted. It also opened an archived Season Book using a completed-season save.

## Earlier build verification

The checks below record the preceding playable build. See the handoff for the exact v117-rc1 regression runs.

| Check | Result |
| --- | --- |
| Career from 2008 through 2026 | 17,036 checks passed over 19 seasons. [Full career regression](https://github.com/cpuhater1234/global-champions-cricket/actions/runs/44918414963) |
| Chromium save, reload and stale-tab recovery | Passed on the pinned checksum. [Browser recovery](https://github.com/cpuhater1234/global-champions-cricket/actions/runs/44971201190) |
| Upgrade from an earlier v117 save at the same browser origin | Round 1 restored and the old tab could not overwrite Round 2. [Upgrade test](https://github.com/cpuhater1234/global-champions-cricket/actions/runs/44972774781) |
| Career history and legacy | On the pinned build, the offline runner restored the final checkpoint, opened all 19 Season Books and rendered League Honours, the League Record Book, Club Legends and the legacy view. |

## Release decision

Player review is pending. Record a verdict for each concern before deciding whether to replace v116 as the stable build.

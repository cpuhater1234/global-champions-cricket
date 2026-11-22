# GCC v117 release playtest

Use the [pinned playable build](https://github.com/cpuhater1234/global-champions-cricket/blob/1ea4a4cba2cdad9b366f540d4ed97ffb8a956271/PLAY_v117.html) for this review. Download the HTML and open it in a browser. Start a fresh career in a separate browser profile if you have a career in progress.

SHA-256 `326f3dabac9d337544b3b40bfd8b250dacca9025e755a89716a862c5f353da6d`

## Player review

Allow about 20 minutes. Record the club, season and round for any issue.

- [ ] Choose a club and complete the first draft. Check that the draft pace works and the squad needs display helps you find keepers, openers, pace and spin.
- [ ] Lodge a manual XI and change the batting order. Check that the selection and order are clear before confirming.
- [ ] Set captaincy plans, play three or four league matches and review each scorecard. Look for clear consequences from your choices, readable ball-by-ball updates and believable changes of pace through the innings.
- [ ] Try a noticeably weaker XI against a strong opponent. Record whether the difference shows through in the innings and decisions available to you. Repeat with a stronger XI if time allows.
- [ ] Reload after a match and choose Continue Career. Check the round, XI, batting order, captaincy plans and latest result.
- [ ] Record whether the draft, team selection and matchday screens feel coherent. Note any layout or cricket wording that gets in the way.

Use the short match sample to judge presentation and the feel of individual matches. Use the [gameplay audit in the release handoff](https://github.com/cpuhater1234/global-champions-cricket/blob/v117/docs/release/V117_HANDOFF.md) for chase rates, all-outs and other distribution checks.

## Completed verification

| Check | Result |
| --- | --- |
| Career from 2008 through 2026 | 17,036 checks passed over 19 seasons. [Full career regression](https://github.com/cpuhater1234/global-champions-cricket/actions/runs/44918414963) |
| Chromium save, reload and stale-tab recovery | Passed on the pinned checksum. [Browser recovery](https://github.com/cpuhater1234/global-champions-cricket/actions/runs/44971201190) |
| Upgrade from an earlier v117 save at the same browser origin | Round 1 restored and the old tab could not overwrite Round 2. [Upgrade test](https://github.com/cpuhater1234/global-champions-cricket/actions/runs/44972774781) |
| Career history and legacy | On the pinned build, the offline runner restored the final checkpoint, opened all 19 Season Books and rendered League Honours, the League Record Book, Club Legends and the legacy view. |

## Release decision

Player review is pending. Record a verdict for each concern before deciding whether to replace v116 as the stable build.

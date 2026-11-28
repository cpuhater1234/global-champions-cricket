# GCC home, menu and draft review

This review branch starts from `build/v117-final-consolidated`. The direct module builder assembles the 91 source segments in `v117-source/`. Run `python tools/build_v117_modules.py --output /tmp/GCC-review.html` to verify the tracked playable and compatibility copy.

Review playable: [PLAY_v117.html](https://github.com/cpuhater1234/global-champions-cricket/blob/review/v117-home-menu-draft/PLAY_v117.html)

- SHA-256 `F5F45274F55317E95342B73DCC30145AAD658DAB5A4E3481BA284C75AD3C1DAE`
- 6,600,477 bytes
- [Career regression and byte-exact rebuild](https://github.com/cpuhater1234/global-champions-cricket/actions/runs/46111060396) passed all 19 seasons and 17,036 checks with no errors. The run uploaded no artifacts.
- Local Chromium checks covered home and menu at 320, 390, 768, 1024 and 1440 pixels. A native browser run completed the foundation draft, played Round 1 and restored the same career after reload.

Profile displays stats from the browser save. Email sign-in and shared leaderboards are future product work. This branch is a review candidate. The authoritative build branch and published release remain separate.

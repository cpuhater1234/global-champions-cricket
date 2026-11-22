# GCC v1.0 ship list

Work on P0 findings and release verification first. P1 polish and new gameplay wait until every P0 is checked off. Ship v1.0 only when the P0 list is clear and the release checks pass.

## P0

- [x] Continue Career subtitle: fixed pale text on a cyan fill in the saved-career state. Normal and hover pass at 1440, 390 and 320 px. [Chromium evidence](https://github.com/cpuhater1234/global-champions-cricket/actions/runs/45027036117).
- [ ] Complete the release audit for clipped or overlapping text, unreachable controls, unreadable contrast and overflow. Cover Home, club selection, draft, XI, toss, live match and scorecard. Start with short and long team names, 0/0 and 287/2, empty panels and the keyboard path. Use disposable saved checkpoints for each screen.
- [ ] Verify that the final release files reproduce from the builder and pass save recovery and match ledger checks.

## P1

- Rolling arcade headline bar on Home.
- Minor spacing refinements in player Outlook and Selection essentials.

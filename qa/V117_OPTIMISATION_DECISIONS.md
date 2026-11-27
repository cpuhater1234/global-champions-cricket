# GCC v117 optimisation decision record

Baseline: 141ba6b975f1658ecf7fb6ab4fefadaa00032b37. Playable SHA-256 FB7A838D48CC6EB67FE21B33EF1660AFB045A172458C95ECA8764C1333EF66EC (6,657,502 bytes). No release files changed.

- Font conversion: 6,591,396 bytes, saving 66,106 (0.99%). Candidate SHA-256 FF9546933A5D2151DA2CB999D7D0F17C537A3EB2C1DF69FE13396E4457E2A82E. [Passed full career, scorebook, observations, font metrics and responsive gate](https://github.com/cpuhater1234/global-champions-cricket/actions/runs/45955013139). The integration gate additionally requires exact markup and two-way checkpoint loading. No promotion until these pass.
- JavaScript printer: 15,514 bytes saved (0.23%), but [markup parity failed](https://github.com/cpuhater1234/global-champions-cricket/actions/runs/45956032698). Reject from production; do not waive the gate. Both career simulations completed and scorebooks/observations compared equal. Exact mismatch cause unknown. No further blanket printing for this marginal saving.
- [Pixel-exact WebP audit](https://github.com/cpuhater1234/global-champions-cricket/actions/runs/45956032640): zero savings. Preserve imagery.
- CSS: 53 repeated selectors across sheets are audit leads, not proof of redundancy. Whitespace savings negligible. Prefer targeted cascade ownership and rendered parity; no blind deletion.
- Source modularisation is a separate maintainability project: byte-exact reconstruction first, no runtime format or gameplay changes. The existing extraction script verifies each persisted segment and full fingerprint; it is not yet the authoritative editable build source.

The current playable, review branch, and protected release branches remain unchanged. Integration outputs are CI artifacts only. If the stronger gate fails, retain the baseline and investigate without relaxing assertions.

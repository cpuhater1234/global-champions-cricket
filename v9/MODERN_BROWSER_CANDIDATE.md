# Modern browser candidate

The exact previously consolidated playable passed 15 native picks at a fixed viewport and 15 with repeated resizing using Playwright 1.57.0 (run 46768067506). Both corresponding Playwright 1.51.0 runs failed (after 8 and 5 picks respectively). This establishes a version-sensitive reproduction, not a guarantee for all Safari versions.

This branch retains the existing viewport and HUD safeguards and includes the live broadcast design (Chromium and Firefox passed; older WebKit job was cancelled during installation). It does not include the unproven draft memoization experiment. The new acceptance workflow pins Playwright 1.57.0 across all engines, certifies the exact canonical source/build, and runs two complete independent WebKit careers in addition to Chromium and Firefox. No existing acceptance test is removed.

Do not promote before the complete matrix passes and the visual evidence is reviewed. Support for older WebKit remains a separately documented limitation.

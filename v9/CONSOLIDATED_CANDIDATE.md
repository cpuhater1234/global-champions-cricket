# Consolidated GCC v9 candidate

This candidate combines the tested WebKit viewport and HUD clearance repairs, the draft dialog focus candidate, the draft controls, scorebook navigation and club identity redesign.

Targeted evidence before consolidation:

- HUD clearance and dynamic viewport: all three browser jobs passed, run 46762436339.
- Club identity: all three browser jobs passed, run 46762901216.
- Draft control and scorebook fixed-width checks: all three engines passed; earlier dynamic regression failures predate the HUD repair.
- Earlier integrated build: Chromium and Firefox completed full careers and native save recovery, run 46762062235. Do not transfer those results to this exact candidate without retesting.

The consolidated workflow compiles the editable source, pins the generated offline bundle and playable hash in a single candidate commit, publishes the standalone HTML, and checks the exact resulting commit in all three engines. It also retains screenshots and native storage evidence. A green targeted run alone is not a release certification.

Do not promote this branch until the consolidated certification succeeds and the visual evidence has been reviewed. The primary work branch and frozen releases are not modified by this workflow.

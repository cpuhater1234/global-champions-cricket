# First component-level CSS consolidation

Based on completed ownership audit run 45962851003. 23 style blocks, 22 scripts, 1,069 repeated selector/context/property combinations and 109 across style blocks. The generic candidate removes 91 declarations, saves 2,087 bytes, and is still under certification.

This separate trial removes 12 normal-priority declarations from six exact legacy rules in 003-anonymous.css. The existing unconditional later important declarations in gcc-standard (padding, display, alignment, justification, font size) already own those properties. No new overrides; no changes to the later values, media rules, borders, backgrounds, scripts or other modules. Only 227 bytes saved. The objective is removing historical competing ownership, not a meaningful size claim.

Build uses verified modules and exact anchored edits; test full careers, scorebooks, generated markup, bidirectional saves and browser parity, including the actual generated 2009 career team-analysis dialog across five widths. Baseline and current release unchanged. Do not adopt the pilot as authoritative until all evidence passes and the existing builder is reconciled.

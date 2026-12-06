# v9 stylesheet ownership

This directory holds the resolved CSS owners, in the original pinned segment order. During the final ownership migration, the dedicated resolve-styles job first builds and verifies the last known candidate, extracts the remaining six owners with fixed byte fingerprints, and compares the new direct builder's full output byte for byte. Only after both comparisons pass does it commit the resolved sources and replace the builder. Browser jobs use the resulting verified commit and do not have write permission.

The manifest is authoritative. Until the migration job succeeds, 17 of 23 owners are committed; after success the manifest lists all 23. The 083 perfection owner and separately editable draft.css fragment concatenate exactly as extracted. No new style block is appended.

Once migrated, edit the owning CSS file directly, preserve segment order, and verify the playable fingerprint and browser tests. Historical transformation modules may remain as evidence but are no longer executed by the resolved builder. Do not rewrite embedded assets or fonts during presentation changes.

Ownership migration is not a claim that conflicting or redundant selectors have been eliminated. Follow with measured cascade auditing and screenshot-backed consolidation. Preserve the game engine, randomisation, data and save codec.

# v9 stylesheet ownership

These 17 stylesheets are resolved, directly editable v9 source. The builder substitutes each into its existing position in the pinned segment manifest. It does not append a style block or alter ordering. The pinned historical archive remains untouched for reproducible game logic and the unmigrated styles.

At migration, every file was verified byte-for-byte against the corresponding style block in the 007f75e9 career-design playable. Six historical repository copies differed from those exact bytes and were reconciled before import. The four pre-match transformations are now retired; edit 029-match-preparation.css directly. The build rejects any later compatibility transformation that mutates a direct owner.

The other six pinned CSS owners (003, 021, 069, 071, 083 and 089) and the additional generated style block still use the existing build process. This is an incremental ownership migration, not a declaration that the cascade is free of conflicting selectors. Embedded asset/font owners require particular care.

For further design work, edit the owning file, run the existing build, inspect the resulting playable, and update playable.sha256 only after validation. Do not add another stylesheet or bypass the existing browser tests.

# v117 cascade and source ownership pilot

Pinned baseline: 141ba6b975f1658ecf7fb6ab4fefadaa00032b37. No protected playable changes. Separate from font integration so its ongoing tests are not interrupted.

The extraction produces individual ordered CSS and JavaScript source modules plus exact HTML shell fragments; a manifest checks every module and reconstructs the original file byte-for-byte. These are CI artifacts, not yet the authoritative development source. The existing builder remains authoritative until a later migration proves that it can produce the same output from maintained modules.

The cascade ownership report identifies selector/property/context occurrences, their stylesheet and line, and differing values. It does not treat conflicting values as automatic removals. The first reduction is limited to earlier identical declarations in the same top-level selector and same stylesheet with a later exact value/priority, keeping at least one declaration in every rule. No cross-block removal, new override, media-query change or selector rewrite. Any detected CSSOM access disables pruning. All script bodies, tags, assets outside CSS and markup stay byte-identical. Full career, save and real browser parity required before promotion. A zero-change result is valid. Pixel mismatch fails the gate and preserves evidence.

Next: use ownership report to review high-risk selector families (draft companion and roster, XI controls, match preview, club layout) before assigning one maintained owner per component. Do not discard historical patches until their behavior is proven redundant. Do not promote the CSS candidate while checks are incomplete.

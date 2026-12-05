# Tier 4 career baseline

Baseline `79b924e218a3a1ebec75ab436acee2f53313dfca` (`v9-tier3-certified`). Canonical SHA-256 `acbcba737ed7eb7836c04bd3b6990ed216bb25905bd47d881ba6d78032d9d736`.

## Playthrough

The Chromium browser harness used the real career dispatcher and rendered controls, with native browser storage. It selected the weather seed before Round 1 using the game's own fixture predicates. The browser harness exercised the flow automatically.

- **Royal Challengers Bengaluru, 2008 → 2009.** The club recorded nine wins, four losses and one no-result for 19 regular-season points. Round 9 went to a second Super Over, Round 10 allocated nine overs per side, and Round 14 was washed out at Sunrisers Hyderabad. Both clubs received one point and the abandoned result showed no scorebook. The season entered the live finals bracket and advanced through both finals rounds to season review. The club sent a live offer to Sunrisers Hyderabad, which declined with a visible reason and confirmed that no assets moved. The user released Mike Hussey, entered the annual draft and reached **Name your XI** for 2009. Native reload and Continue returned to that screen.
- **Surrey, 2008 → 2009.** A second live offseason covered the accepted-trade path. Surrey sent Nathan Bracken for Denesh Ramdin. The game accepted the offer and the annual draft subsequently returned the club to a 15-player squad and the 2009 XI screen. Surrey finished its league season 2–11 with one no-result and went directly to season review.
- **Independent weather checks.** The existing automatic washout test awarded one point to each club, preserved player stats and NRR, and carried the no-result count through season review, archive and native reload. The automatic shortened-match test agreed across preview, toss, prematch and match record for the 13-over fixture.

## Friction recorded

| Screen | Trigger | Expected feedback | Actual behaviour |
|---|---|---|---|
| Offseason trade builder and review | Offer a full-squad swap that would leave no recognised wicketkeeper. | The builder distinguishes an offer that can be inspected from one that can be sent and tells the player how to unblock it. | The builder said “Deal ready for review” while showing the keeper restriction. Review opened with “Confirm and send offer” disabled. The reason was present on both screens, but the builder status gave no indication that sending was blocked. |
| Annual draft → opening XI | Make the final pick that brings the squad back to 15. | Confirm the new arrival and the final roster before asking the player to name the opening XI. | Both live annual drafts went straight to **Name your XI**. The final-list renderer has test fixtures, but the tested exact-15 route did not present a live final-list recap. |
| Matchday and fixtures source audit | Read a stored tied result with no winning club. | Display a neutral tie label in recent form, latest match and fixtures, consistent with the ladder and archive. | The JSX branches use won/lost for non-washouts. The live Super Over produced a decisive winner, so this is a source-level concern pending reproduction with a legacy tied result. |

## Coverage to close

Record reload behaviour at each offseason boundary individually. Exercise an overfull final list and an explicitly blocked lodge action through live controls. Complete a human playthrough, iPhone Safari, desktop VoiceOver and NVDA sign-off. These checks and exact-release-candidate certification belong to later Tier 4 passes.

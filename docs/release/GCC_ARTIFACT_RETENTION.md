# GCC artifact retention and housekeeping

Approved scope: repository-local Actions artifact storage. Never delete workflow runs, source, commits, branches, releases, or certified standalone builds. Preserve the latest significant review evidence and all unique release/checkpoint evidence; remove only verified superseded temporary artifacts.

Initial deletion set: older pinned visual gallery 15242643862 (replacement 15243957489); superseded ticker-only screen evidence 15244267482 (replacement 15244842099). Expected reclaim 23,049,151 bytes. The one-time workflow inventories all unexpired repository artifacts, verifies exact ID/name/size/run and replacement before deletion, logs individual deletions, and does not upload its own artifact. Further cleanup must be based on inventory and explicit conservative classification. Billing storage can take 6–12 hours to recalculate per the quota error; do not repeatedly rerun uploads in the meantime.

Future routine uploads: retention 7 days; significant QA 30 days; preserve release/certified playables outside Actions artifact storage. Prefer compact JSON reports, exact hashes and logs over repeating the entire HTML. Keep the isolated current review playable at the verified review-download branch. Upload failures are infrastructure evidence issues, not a reason to waive gameplay tests.

## Applied policy

On the final acceptance branch, nine v117 test workflows now explicitly retain routine reports for 7 days and significant QA for 30 days. Routine final screen jobs upload compact JSON reports instead of the full results directory; screenshots are retained for 30 days on manual runs or test failures, if present. Certified standalone build workflows are untouched. Historical experiment uploads no longer duplicate the reproducible playable or source directory. No gameplay source, regression assertions, protected branch, or historical release changes. The configuration-only commit intentionally skips redundant career runs; current candidate checks are unchanged. Future applicable workflow triggers continue normally.

## Inventory and bounded historical pruning

First cleanup [46101269576](https://github.com/cpuhater1234/global-champions-cricket/actions/runs/46101269576) succeeded: 2,039 artifacts and 11,377,354,042 bytes inventoried, two exact superseded artifacts deleted (23,049,151 bytes). Fourteen repeated v7.2 test families from 6–7 October account for most storage. Their original archived workflow definitions explicitly rebuild candidates and package temporary QA output, and all corresponding rebuild scripts remain on preserved branch work/v7.2-structural-rebuild (d2e11d159203324a03cb172e6bd5043a86673325). No recent v117, release or certified artifact is eligible for this batch. The new bounded workflow verifies exact artifact family names, date, branch, repository, completed run membership and archived workflow identity. Retains ten newest and two oldest artifacts per family, largest sample, four-hour representative samples, latest successful and unsuccessful evidence, tag and documented references. Removes at most 600 of the largest eligible older routine archives, logs every deletion, respects rate limits and does not automatically retry failures. Repeat only if necessary after reviewing actual results. No game changes.

## 28 November 2026 follow-up

The initial inventory held 2,039 active archives and 11,377,354,042 bytes. The two verified deletions in [the initial run](https://github.com/cpuhater1234/global-champions-cricket/actions/runs/46101269576) reclaimed 23,049,151 bytes. [The first historical batch](https://github.com/cpuhater1234/global-champions-cricket/actions/runs/46101429502) deleted 600 additional archives and reclaimed 5,446,672,373 bytes. Together these runs deleted 602 archives and reclaimed 5,469,721,524 bytes.

[The follow-up run](https://github.com/cpuhater1234/global-champions-cricket/actions/runs/46106535797) reconciles all 602 prior deletion IDs against the live inventory, reclassifies eligibility before each bounded batch and verifies the inventory and retained historical samples afterwards. The previous inventory had 824 potential candidates. Live revalidation found 812 before the first batch and 206 after it. The family-size floor protected small remaining sets as those inventories changed. The final dry run found zero eligible archives.

| Stage | Active artifacts | Active bytes | Deleted in stage | Bytes reclaimed in stage |
| --- | ---: | ---: | ---: | ---: |
| Original inventory | 2,039 | 11,377,354,042 | 0 | 0 |
| Before follow-up | 1,437 | 5,907,632,518 | 602 | 5,469,721,524 |
| After follow-up batch 1 | 837 | 3,868,236,465 | 600 | 2,039,396,053 |
| After follow-up batch 2 and final verification | 631 | 3,440,870,472 | 206 | 427,365,993 |

The follow-up verified 806 unique deletion IDs in its job log. Across all runs, 1,408 artifacts were deleted and 7,936,483,570 bytes reclaimed, a 69.76% reduction by bytes. The follow-up verified 133 retained sample IDs after the first batch and 82 after the second, with overlap across batches. The largest remaining families include retained Year Shell, Match Day and Offseason Transition evidence. The follow-up produced no artifact uploads.

The larger remaining families were checked against workflow definitions, run commits, outcomes and available archive digests. Rendered screens, consolidated review, draft cascade, accessibility, dynasty and transition audits, Golden Dynasty, and Core Game Experience bundles were preserved. Two matching digest pairs in historical visual identity and dynasty continuity came from different failed source commits. Both members of each pair retain their original run association.

Seven-day routine retention and thirty-day significant QA retention remain appropriate. Routine checks can be regenerated, while manual or failed visual runs and acceptance reports need a longer review window. Keep certified builds and their durable evidence in their existing release or source locations. The authoritative playable was independently verified in [the direct-source integrity run](https://github.com/cpuhater1234/global-champions-cricket/actions/runs/46102253015) at 6,594,790 bytes with SHA-256 `21BEA12A715B324FD788BA7BDA6C929792F5F9C0C228E467424DB71BA835F246`.

Future runs of the bounded workflow require manual dispatch and default to a read-only inventory. The repository inventory counts currently active artifact bytes. The [billing meter](https://github.com/settings/billing) showed the account at 0.5 GB used of 0.5 GB included during the follow-up. GitHub reports a 6–12 hour refresh window, and previously accrued storage remains in the billing cycle. No verification upload or purchase is needed.

A post-cleanup billing check still showed 0.5 GB used of 0.5 GB included. GitHub listed no workflow runs after the cleanup at the time of the check, so upload availability and the backend recalculation remain unverified.

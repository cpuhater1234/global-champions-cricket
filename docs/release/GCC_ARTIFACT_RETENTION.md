# GCC artifact retention and housekeeping

Approved scope: repository-local Actions artifact storage. Never delete workflow runs, source, commits, branches, releases, or certified standalone builds. Preserve the latest significant review evidence and all unique release/checkpoint evidence; remove only verified superseded temporary artifacts.

Initial deletion set: older pinned visual gallery 15242643862 (replacement 15243957489); superseded ticker-only screen evidence 15244267482 (replacement 15244842099). Expected reclaim 23,049,151 bytes. The one-time workflow inventories all unexpired repository artifacts, verifies exact ID/name/size/run and replacement before deletion, logs individual deletions, and does not upload its own artifact. Further cleanup must be based on inventory and explicit conservative classification. Billing storage can take 6–12 hours to recalculate per the quota error; do not repeatedly rerun uploads in the meantime.

Future routine uploads: retention 7 days; significant QA 30 days; preserve release/certified playables outside Actions artifact storage. Prefer compact JSON reports, exact hashes and logs over repeating the entire HTML. Keep the isolated current review playable at the verified review-download branch. Upload failures are infrastructure evidence issues, not a reason to waive gameplay tests.

## Applied policy

On the final acceptance branch, nine v117 test workflows now explicitly retain routine reports for 7 days and significant QA for 30 days. Routine final screen jobs upload compact JSON reports instead of the full results directory; screenshots are retained for 30 days on manual runs or test failures, if present. Certified standalone build workflows are untouched. Historical experiment uploads no longer duplicate the reproducible playable or source directory. No gameplay source, regression assertions, protected branch, or historical release changes. The configuration-only commit intentionally skips redundant career runs; current candidate checks are unchanged. Future applicable workflow triggers continue normally.

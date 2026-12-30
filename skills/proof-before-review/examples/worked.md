# Example: concurrent test runners (synthetic)

A change adds a database bootstrap helper. One isolated run passes 120 selected tests. The helper uses a fixed database name and drops it on exit.

Relevant scenario: start two independent runs simultaneously. Input: two processes, identical command, same database server. Expected: neither can destroy the other's database. Actual in a controlled fixture: one run terminates when the other drops the shared database.

Review statement: “120 selected tests passed in isolation. A concurrent-run reproduction failed: both processes share one database. Use a per-run database identity and test simultaneous startup and cleanup. Full application tests and production deployment were not run.”

Name the revisions in that statement. For this teaching scene they are baseline `aaa1111`, merge-base `aaa1111`, and tip `bbb2222`, all invented labels. The isolated unit run is a lower-level check. It is not proof of a running API. If the fixture also contained an unmerged parent change, say so and name that parent; do not present the result as isolated proof of this diff alone.

Do not say “all tests pass” or approve based on the single-run result. The fixture packet in this folder is synthetic bookkeeping, not a receipt for those 120 tests. Queued CI on a later commit would not make this review green.

The pull-request body labels the concurrent-run screenshot as a local run, links ticket PROJ-18 and the standalone stack position, and keeps an evidence gap list: live API check not yet run. After the tip moved from `bbb2222` to `ccc3333`, the concurrent-run check was rerun and the proof was stamped on `ccc3333`. Capture did not wait for merge. The worker reused the project's existing walkthrough, stored the new files in one folder for this pull request and commit, and marked the older screenshot replaced. The live development site could not show the helper until deploy, so the body recorded that post-merge live check and left it blocked. The orchestrator read the gap list, a worker captured the local run, a different model reviewed it, and only the lead published the evidence. Green CI on the tip was recorded as a check, not as live proof. The orchestrator reported what was captured and what was still blocked.

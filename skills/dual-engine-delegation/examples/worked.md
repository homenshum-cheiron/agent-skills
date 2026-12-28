# Worked example (synthetic): a slow export, two engines, one bounded sweep

The tool, the revisions and every number here are invented.

## The request

"The CSV export takes two minutes for large customers. Make it faster without changing the file. Stop by 18:00."

## The setup

- **Tracking tickets:** Both lanes share PROJ-124. The project authorizes the routine to update it, run live checks on the test site and mark verified drafts ready for review.
- **Done when:** the median export time drops by at least 10% on the sample file, and the output file is identical byte for byte.
- **May change:** `export/`, and pushes to branches named `perf/*` and `record/*`. **Ask first:** merging, or changing the file format.
- **Owner's limit:** stop by 18:00 UTC. The request names no zone, so the coordinator asked for it. **Coordinator's checkpoints:** two workers, and a new plan after two failed rounds.
- **Roles:** engine A plans and reviews. Engine B implements in two separate sessions. One fresh reviewer from each engine independently checks each revision before a push. Neither sees the plans or the other verdict.

## Profile and rank

| Candidate | Share of time | Risk | Order |
|---|---|---|---|
| Date formatting builds a new formatter for each row | 31% | Low | 1 |
| Rows are written one at a time | 22% | Medium: buffering changes what remains after a crash | 2 |
| Column lookup by name | 4% | Low | Not taken: it cannot save more than 4% |

## Two workers, two results

**Worker 1, formatter reuse.** Five alternating pairs, in seconds:

| Pair | Baseline | Candidate | Difference |
|---|---|---|---|
| 1 | 122 | 105 | -17 |
| 2 | 118 | 103 | -15 |
| 3 | 121 | 106 | -15 |
| 4 | 119 | 104 | -15 |
| 5 | 120 | 105 | -15 |

The median difference is -15 seconds, from a median baseline of 120: 12.5% faster. The output is identical for a single export.

Worker 1 adds a regression test that runs two exports at once in different time zones. The test fails when one export uses the other export’s zone. The worker freezes rev-7 with the failing test and records the output. No further edit occurs before review.

**Worker 2, buffered writes.** It is 19% faster. The parity check fails: the last 40 rows are missing when the export is cancelled and resumed.

## Review

Each reviewer gets the goal, both diffs and the raw results. Even when a check fails, both finish before either engine starts diagnosis.

- Worker 1: Both reviewers finish their independent reviews of rev-7. They find that the threads share a formatter. In fresh sessions, both engines diagnose the failure independently. Both recommend one formatter per export. The worker makes that fix in rev-8 and repeats every check. The two exports now keep their own time zones. The five new pairs show a median difference of -14 seconds, or 11.7%. All checks pass. Two fresh reviewers independently accept rev-8.
- Worker 2: "Revise. Rows are lost on resume." Both engines diagnose it separately after both reviews, and the worker makes the fix they recommend: write the buffer out more often. All checks run again. Rows are still missing. Both fresh reviewers reject that revision. Two new diagnoses say why that did not hold: the gain comes from holding rows back, and those are the rows that a cancel loses. This candidate is optional, and worker 1 already meets the goal. The engines drop it and write the reason on a decision card. Nobody asks the maintainer to choose.

## The end, at 17:20

Worker 1's branch is pushed to its draft pull request as a fast-forward. An older, approved pull request in the same folder is not touched. Worker 2's work goes to `record/buffered-writes`, marked rejected and with no pull request, before its worktree is removed.

On the live test site, the routine runs both exports together on rev-8 and verifies both time zones. It records the result in the pull request body and [run artifacts](https://example.org/runs/8/live). It confirms that rev-8 is still the head, both engines accepted it and all required checks passed. The routine automatically marks the draft ready for review, verifies the transition and updates PROJ-124 to In review. Its synthetic comment reads:

> 2030-03-04 17:20 UTC | Antecedent: The export took 120 seconds. -> Action: Marked [pull request 18](https://example.org/pulls/18) at [rev-8](https://example.org/commits/rev-8) ready for review. -> Advancement: [Five pairs](https://example.org/runs/8/pairs) show an 11.7% gain with identical output. Maintainer review remains.

The handoff records PROJ-124, In review and the [last comment](https://example.org/issues/PROJ-124/comments/1). A repeat run with that same evidence would add no comment. The routine ends 40 minutes early because every acceptance check passes.

> Pull request 18, ready for review. Antecedent: Exports built a date formatter for every row. -> Action: Reuse one formatter per export. -> Advancement: The export is about 12% faster on the sample file, and the file is identical. A test now catches mixed time zones before users download simultaneous exports. Buffered writes were faster still but lost rows after a cancel, so they are not included. Exports above one million rows were not measured. Next: a maintainer reviews pull request 18.

**What this shows:** the concurrent test caught a fault that the single-export benchmark missed, and the handoff files held enough for either engine to continue.

**What it does not show:** that two engines beat one. No comparison was run.

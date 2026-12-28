# Bounded routines

A routine is a loop that somebody else can predict: it has a trigger, checkpoints, the owner's limits, and an end. The example below is a performance sweep. The same shape works for flaky tests, dependency updates, or documentation gaps.

## On every run

Read the ticket IDs in the brief or checklist. Compare each lane's evidence with its last [ticket update](coordination-protocol.md#ticket-updates), including on the final run. If the routine owns updates and has permission, sync the status and add a dated Antecedent -> Action -> Advancement comment with links for each new milestone. Leave no comment on a no-op or a milestone the coordinator already reported. Hand off the last confirmed update and any pending draft when the timer stops.

For each engineering pull request (PR), apply the [ready for review rule](coordination-protocol.md#ready-for-review), even on a run with no new push. Once delegated multi-engine pre-review, live quality assurance and all required checks pass, verify live evidence for the latest PR or stack heads in the PR body and artifacts. Authorized routines automatically mark the draft ready for review and confirm the transition. Keep missing, stale or failing cases in draft and resume the closed loop. Respect human-only reviewer fields and all approval and merge gates.

Include [visual evidence](coordination-protocol.md#evidence-in-the-pr-body) where helpful. Sanitize it before public attachment. For approved, unheld PRs with green required checks, default to [automatic merge](coordination-protocol.md#automatic-merge) only when the owner explicitly authorizes that merge and repository rules permit it.

## The sweep

```text
1. Profile the real workload (flame graph)
2. Rank the candidates by gain and risk
3. Parallel work, one worktree and one branch each
     3a. Worker A: candidate 1        3b. Worker B: candidate 2
4. Five alternating pairs + identical output
5. Adversarial review of the exact revision (recommended)
6. Fast-forward push to a draft you own
7. Mark eligible drafts ready for review, clean up, report, end the timer
     Reference: any failed check goes to the engine cluster, until the outcome passes
```

### 1. Profile

Record the workload, the machine, the revision, and the warm-up. A flame graph shows where the processor time goes: wide frames cost the most. It does not show waiting on a network or a disk unless the profiler records that, so also compare it with wall-clock time.

### 2. Rank

| Candidate | Share of total time | Best possible gain | Risk if wrong | Order |
|---|---|---|---|---|

The best possible gain is the share itself. Removing all of a frame that takes 4% of the time cannot save more than 4%. Take high gain and low risk first. Leave a high-risk candidate for a person unless it is already authorized.

### 3. Work in parallel

- Start another worker only for a candidate that touches different files.
- Set the worker limit from the machine, not from the number of ideas.
- Do not benchmark while other workers load the same machine.

### 4. Compare

| Pair | First | Second |
|---|---|---|
| 1 | Baseline | Candidate |
| 2 | Candidate | Baseline |
| 3 | Baseline | Candidate |
| 4 | Candidate | Baseline |
| 5 | Baseline | Candidate |

Alternating the order spreads out warm caches and drift. Report every observation, the median of the paired differences, and the spread. If the differences point in both directions, call it inconclusive. Five pairs are a cheap screen, not a statistical guarantee. Use more when the gain is close to the noise.

Then check parity: same input, same output, same errors. A faster result with a different output has failed.

### 5 and 6. Review and push

**Before a draft push.** Follow the project's review gates. If the project leaves the timing open, we recommend an independent [adversarial review](adversarial-review.md) that accepts the exact revision before you push. If you push first, say so in the summary.

**Before the closed loop finishes.** Each revision requires two independent reviews, even if a check fails. A draft push changes only the timing. Finish the loop only when all checks pass and both reviewers accept the same final revision.

Keep these safe-push conditions in every case:

- you own the branch, and its pull request is still a draft;
- the remote has not moved since you last read it, so the push is a fast-forward;
- the project's own required checks are respected.

Skip approved pull requests when pushing changes. Never force a push to get past a difference.

One exception: a dropped lane may be pushed to a separate `record/*` branch so that its work is not lost. Mark the last commit message as rejected, open no pull request, and push only if pushing is authorized. Otherwise keep the worktree.

### 7. Finish

Before cleanup, confirm the live state. Give each PR its own [plain-English explanation](coordination-protocol.md#engineering-lane-summaries). Include Antecedent -> Action -> Advancement and what the change prevents or detects earlier.

Clean up with [resource hygiene](resource-hygiene.md). Write one summary: what improved and by how much, what was rejected and why, what was not measured, and the next action.

## End, replan, or continue

**End the routine at the first of these:**

- every acceptance check passes and eligible drafts are ready for review: deliver the verified result;
- the owner's deadline, spend cap or round limit is reached;
- every step that is left is behind a true gate, such as a merge or a send;
- the work was an optional search for improvements, and no candidate is left: deliver the verified finding that nothing helped.

**Replan and continue at any of these.** None of them is a reason to ask the owner:

- a check or a review fails: the engine cluster takes it at once, from the first failure;
- two rounds in a row bring no accepted improvement;
- the same command fails twice in the same way: the diagnosis was wrong, so get new ones before a third run;
- your own round count or expiry is reached;
- a second writer appears on a branch: pause your writes there, and continue in your own worktree.

An optional candidate, or one approach to the outcome, may be dropped when the required outcome passes without it or another approach to it is still being worked on. Keep required outcomes. On failure, finish both reviews before two separate diagnoses. One writer makes one fix. Repeat all checks and both reviews on the new revision. See [the closed loop](coordination-protocol.md#part-4-the-closed-loop).

If a scheduler starts the routine, put an expiry in the schedule as well as in `CHECKLIST.md`. A timer that forgets to end keeps spending after its purpose is gone, so a timer never renews itself. If the outcome does not pass yet, the coordinator reads the state, writes the reason and starts the next period. Only the owner extends the owner's own deadline or cap. An expiry that the coordinator chose never needs a person to extend it.

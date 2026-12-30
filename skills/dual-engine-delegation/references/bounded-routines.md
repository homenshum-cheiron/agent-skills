# Bounded routines

A routine is a loop that somebody else can predict: it has a trigger, checkpoints, the owner's limits, and an end. The example below is a performance sweep. The same shape works for flaky tests, dependency updates, or documentation gaps.

## On every run

Read the ticket IDs in the brief or checklist. Compare each lane's evidence with its last [ticket update](coordination-protocol.md#ticket-updates), including on the final run. If the routine owns updates and has permission, sync the status and add a short dated Antecedent -> Action -> Advancement comment with verified links and what is next on every run that brought real progress on the ticket, not only at milestones. Check the last comment first, so you never post a duplicate. Leave no comment on a no-op or on progress the coordinator already reported. Hand off the last confirmed update and any pending draft when the timer stops.

For each engineering pull request (PR), apply the [ready for review rule](coordination-protocol.md#ready-for-review), even on a run with no new push. Once delegated multi-engine pre-review, live quality assurance and all required checks pass, verify live evidence for the latest PR or stack heads in the PR body and artifacts, except a live check that cannot run until merge, which is listed as blocked and never counted as passed. Authorized routines automatically mark the draft ready for review and confirm the transition. Keep missing, stale or failing cases in draft and resume the closed loop, except a live check that cannot run until merge, which is listed as blocked and never counted as passed. Respect human-only reviewer fields and all approval and merge gates. The destination project's declared gate still decides.

Include [visual evidence](coordination-protocol.md#evidence-in-the-pr-body) where helpful. Sanitize it before public attachment. Each run, read each PR's evidence gap list, assign an owner to missing or stale proof, and start capture workers within capacity. Do not wait for merge before any capture. For approved, unheld PRs with green required checks, default to [automatic merge](coordination-protocol.md#automatic-merge) only when the owner explicitly authorizes that merge and repository rules permit it.

If the owner has already decided a piece of work and capacity is free, dispatch it in this run.

Keep a companion desktop agent in the loop. Each run, read its replies. On real progress, send one short update through a shared helper that takes a lock and keeps a dedupe log. Never block the run on that agent. This repository does not ship the helper, the lock or the log, and it does not grant permission to send.

## The sweep

```text
1. Profile the real workload (flame graph)
2. Rank the candidates by gain and risk
3. Parallel work, one worktree and one branch each
     3a. Worker A: candidate 1        3b. Worker B: candidate 2
4. Five alternating pairs + identical output
5. Adversarial review of the exact revision (recommended)
6. After focused tests pass, fast-forward push to a draft you own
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

**Before a draft push.** Follow the project's review gates. After focused tests pass, push the commits to the worker's own draft pull-request branch as a fast-forward. If a worker's guard blocks that push, the orchestrator pushes only when it is authorized to push that branch (the worker handed the branch over, or the project lets the orchestrator push lane branches) and every safe-push condition below holds. Otherwise it keeps the commits and records the blocker. Review still happens on that revision. If you push before the recommended [adversarial review](adversarial-review.md), say so in the summary.

**Before the closed loop finishes.** Each revision requires two independent reviews, even if a check fails. A draft push changes only the timing. Finish the loop only when all checks pass and both reviewers accept the same final revision.

Keep these safe-push conditions in every case:

- you own the branch, it was handed to you through an authorized handoff, or project rules let you push it; and its pull request is still a draft;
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

The exception is the round rule: a finding still open after three fix rounds goes once to a different engine, and then to the human if it is still open.

An optional candidate, or one approach to the outcome, may be dropped when the required outcome passes without it or another approach to it is still being worked on. Keep required outcomes. On failure, finish both reviews before two separate diagnoses. One writer makes one fix. Repeat all checks and both reviews on the new revision. See [the closed loop](coordination-protocol.md#part-4-the-closed-loop).

If a scheduler starts the routine, put an expiry in the schedule as well as in `CHECKLIST.md`. A timer that forgets to end keeps spending after its purpose is gone, so a timer never renews itself. If the outcome does not pass yet, the coordinator reads the state, writes the reason and starts the next period. Only the owner extends the owner's own deadline or cap. An expiry that the coordinator chose never needs a person to extend it.

## Drive one feature area to its definition of done

Run one routine per feature area, about every 45 minutes, with an end date. Each lane inside it follows the [autonomous lane loop](autonomous-lane-loop.md), including its round rule: if the same finding is still open after three fix rounds, escalate it once to a different engine, and if it is still open after that, escalate it to the human.

On every run:

1. **Read the definition of done in full.** Do not work from memory or from a summary of it. If it changed since the last run, update the scoreboard to match.
2. **Update the living scoreboard.** Keep one row per item in the definition of done, with these columns kept apart:

   | Item | Collected | Reviewed | Merged | Delivered | Tested | Next action |
   |---|---|---|---|---|---|---|
   | Synthetic: export keeps time zones | yes | not yet | not yet | not yet | not verified | Get review of PR 18 |

   Write "yes", "not yet", "failed" or "not verified" in each column. **Unverified is not the same as failed.** An item nobody checked yet is "not verified", and the next action is to check it. Only a check that ran and did not pass is a failure.
3. **Write worker briefs as the lead.** Each brief names five things: the user outcome, the test case, the expected result, the failure case, and the proof to bring back. See the worker-brief skill, if you have it, for the brief shape.
4. **Have a different model check the builder's work.** The builder never signs off its own change.
5. **Limit workers per machine.** Set the limit from the machine's load and memory, and queue the rest. See [resource hygiene](resource-hygiene.md).
6. **Keep the tickets current.** The drive owns its tickets and updates them on every run with real progress, as in [ticket updates](coordination-protocol.md#ticket-updates). Chat messages to teammates stay selective; see [tracker often, chat selective](coordination-protocol.md#ticket-updates).

Stop at the end date, or earlier when every row is done or only true gates remain. Report the scoreboard at milestones.

## Supervise all lanes for a bounded time

A supervisor is a short-lived routine over every lane, for example 6 hours, running every 30 minutes. It does not build. It keeps the lanes moving.

On every run:

1. Read the live state of each lane: running processes, run folders, branches, PR heads, checks and the scoreboard.
2. Restart a stalled lane from that live state. Continue from the last finished step and do not redo finished work. If a sub-run is still going, keep watching it instead of starting a duplicate.
3. Send failed checks and review findings back into the lane's fix loop. Apply the same round rule as the lane loop: a finding still open after three fix rounds goes once to a different engine, and then to the human if it is still open.
4. Sync new or changed rules into the skills repository, in the skill and file that the affected runs actually read, through the repository's normal branch, checks and review.
5. Wake the owner only at milestones. A true gate that only the owner can clear, such as an approval or access, counts as a milestone. So does a finding that reached the human under the round rule. Stay quiet when nothing material changed.

End at the time limit. Save the state so a later supervisor can pick up without repeating work.

## Focus surge

Use this when the human names a focus: a set of tickets, or a deadline, or both. The drive or supervisor applies it.

1. **Make the focus the only priority** until the stated deadline. When the deadline passes, go back to the normal priorities. If the human named no deadline, keep the focus until the human ends it or every focus item is done.
2. **Give every focus item its own live worker right away,** each in its own worktree and branch. Do not wait for the next scheduled run. Check the workers often, and replace a worker that crashed or got stuck at once, and replace a worker that finished with one for the next unfinished piece of its item. A replacement continues from live state and does not redo finished work.
3. **Raise the worker limit for each focus lane,** while staying within the machine-wide cap on agent processes and the disk and [pre-start checks](resource-hygiene.md). If the pre-start check is red, start no new builds, test suites or paid runs.
4. **Let other lanes finish the work they already started,** but start nothing new in them until the focus ends.
5. **Keep the usual quality rules.** Leads still write worker briefs, and a different model still reviews each piece of work. The round rule still applies.
6. **Before the deadline, prepare the stakeholder update** covering every focus item, with proof for each one. Sending it stays under the normal send rules.

## Paid test runs

Some checks cost money, such as a measurement run of the application itself. When the owner has given a recorded standing approval for paid test runs, start one without asking once the top recommended fix is ready. Ready means all three:

- the tests pass;
- the free rehearsal of the run passed;
- the reviewers picked this fix as their top recommendation.

Limits:

- Cap each run at about 1.5 times its cost estimate, and keep a daily dollar cap set by the owner. Stop the run at whichever cap it reaches first.
- Both caps must be on record before an automatic paid run. No per-run cap or no daily cap on record means no automatic paid run; ask the owner instead.
- Log the cost of every run, with the estimate beside it.
- Do not start a paid run while the [pre-start check is red](resource-hygiene.md); it waits until the check passes.
- Paid spend covers the application's own measurement runs only. Coding agents use subscription logins, never paid API keys.
- Without a standing approval, a paid run is still a decision for the owner.

Synthetic examples:

| Case | What happens |
|---|---|
| The top fix passes its tests and a free rehearsal, reviewers picked it, estimate $2, per-run cap 1.5 times the estimate, daily cap not reached | Run it, stop at $3 or at what is left of the daily cap, whichever is lower, and log the cost. |
| The free rehearsal has not passed | Do not start the paid run. Finish the rehearsal first. |

## Automatic replies in a work chat cluster

When the owner has authorized automatic replies for a work chat cluster, and the authorization names the cluster, the channels, an end date, the excluded topics and the do-not-contact list, a routine can answer routine messages there. Run it hourly during waking hours.

1. Collect new messages in the cluster since the last run. Skip anyone on the do-not-contact list.
2. Draft a reply and take the top recommended draft. Polish it.
3. Send it through whichever writer engine has more usage remaining, on its subscription login.
4. Report every send to the owner, with the recipient, the message and the time.

What a reply does:

- It moves the collaboration toward finishing the work, in concise plain terms.
- When relevant, it includes the issues faced and prevented, taken from the [issues log](autonomous-lane-loop.md#issues-caught-and-fixed-log).

What a reply never does: answer on commitments, scope, money, hiring, legal or customer topics. Flag those messages to the owner instead, with a suggested draft if useful.

A recorded standing authorization from the owner like this is the owner's explicit approval for replies inside those limits, in place of a separate approval for each reply. Anything outside them, and every reply when there is no such authorization, stays a draft.

Synthetic examples:

| Case | What happens |
|---|---|
| A teammate asks whether the fix for a failing check landed, and the authorization covers that channel | Send the top recommended reply, polished, and report the send to the owner. |
| A teammate asks to commit to a delivery date | Do not answer. Flag it to the owner with a suggested draft. |

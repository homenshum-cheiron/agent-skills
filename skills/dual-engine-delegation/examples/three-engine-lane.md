# Worked example (synthetic): three engines, one slow page build

The site, the people, the revisions and every number here are invented. The engine names are illustrations.

## The request

A volunteer group publishes tide tables for 40 small harbors. The owner writes: "The nightly page build takes too long. Get it under five minutes. Tests are yours to change, the published numbers are not."

The coordinator looks for overlap first. A second session is already changing the site's colors on another branch. The brief says so, and the new lane gets its own folder, terminal session and worktree.

## Stage 1: the brief

```markdown
# The nightly tide-page build finishes in under five minutes

## Job
Make the nightly build of all 40 harbor pages finish in under five minutes, with the same published numbers.
Owner's words: "Get it under five minutes. Tests are yours to change, the published numbers are not."
Lane folder: work/page-build, outside the worktree. Branch: perf/page-build. Starting revision: rev-10.
Tracking tickets: PROJ-123. Updates by: coordinator.
Work already in progress nearby: a color change on branch style/harbor.

## Why
The build now takes 14 minutes and sometimes ends after the first morning tide. Early readers then see yesterday's table.

## Guardrails
- Keep every published number identical, because boats use these tables. Source: owner.
- Only the coordinator may comment on PROJ-123 and change its status, because two writers could report the same milestone twice. Source: project.
- Ask before you publish or merge, because readers see the site at once. Source: owner.
- Change only files in `render/`, because the color change touches the templates. Source: coordinator, may be reassessed.

## Done means
- [ ] Run `make pages`; it must exit 0 in under five minutes on the build machine.
- [ ] Run `make compare`; it must report 0 changed numbers.
- [ ] Two reviewers who did not write the change accept the exact revision.

Decision rule: use the measured time saved. If tied, choose the smaller reversible change. The executor applies the rule without voting.
On any failed check or rejection, freeze the revision and finish both reviews. Then two planners diagnose the failure separately. The executor reads both plans and makes one fix. Repeat all checks and both reviews until all pass on the same revision.
Change the approach after: 2 failed rounds. Source: coordinator, a checkpoint and not an end.
Owner's hard limits: none given. Only the owner can: publish or merge.
```

## Stage 2: the facts

The executor (Opus) profiles one build and writes `CONTEXT.md`. Reading the harbor file again for every page takes 9 of the 14 minutes. Drawing the charts takes 4. It freezes the file at 09:20.

## Stage 3: two plans that do not see each other

Both planners start at 09:21. At 09:24 the coordinator polls:

```text
lane: page-build
  completed plan-astra  started 2030-03-04T09:21:00+0000  finished 2030-03-04T09:23:40+0000
  running   plan-fable  started 2030-03-04T09:21:01+0000
```

The file of the second planner is still empty. The run record is missing, so it is `running`, not failed. The coordinator waits. It ends at 09:27.

| Planner | Top recommendation | Strongest argument against it |
|---|---|---|
| Astra | Read the harbor file once and share it | A shared table could be changed by one page and break the next |
| Fable | Draw the charts in parallel | The gain is at most 4 of 14 minutes |

## Stage 4: the decision

The rule says that a measurement decides. The profile gives 9 minutes to the file and 4 to the charts, so the executor chooses the shared read. `DECISION.md` keeps two open gaps: Astra's warning about shared data, and Fable's idea, to reopen if the build stays above five minutes.

## Stage 5: a limit that nobody asked for

The shared read needs a new test file in `tests/`. The brief allows only `render/`. The executor stops that step and writes:

```text
- 2030-03-04 10:05 UTC | execute | BLOCKED: add tests/test_shared_read.py. Limit: "Change only files in render/". Source: coordinator. Recommendation: allow tests/.
```

The coordinator compares this with the owner's words: "Tests are yours to change". Its own sentence was stricter. It opens a small lane, `work/page-build-reassess`. The brief there carries PROJ-123, quotes both sentences, keeps the two owner guardrails and asks one question: may this lane change `tests/`? The owner's words answer it, so no vote is needed. The new decision names the old limit that it replaces, and the executor continues.

At 11:10 `RESULT-1.md` reports revision rev-11: 4 minutes 30 seconds, 0 changed numbers.

## Stage 6: the loop runs until everything passes

**Round 1, rev-11.**

| Reviewer | Verdict | Finding |
|---|---|---|
| Astra, new session | Revise | A page for a harbor with no data empties the shared table. The next page is blank. |
| Fable, new session | Accept | None. It did not test a harbor with no data. |

One reviewer accepted, but the finding names an input and a wrong result. This is the first failure, and it goes to the whole cluster at once:

1. Astra and Fable diagnose it separately, in new sessions. `plan-astra-2.md` says: the page for an empty harbor clears the table. `plan-fable-2.md` says the same. Both recommend skipping empty harbors.
2. The executor reads both plans and traces the empty input through the code. No check covers it. The executor records the choice in `DECISION.md` and adds the regression test and fix together. This is rev-12.
3. The verdicts covered rev-11, so every check and both reviews run again, in new sessions.

**Round 2, rev-12.**

| Reviewer | Verdict | Finding |
|---|---|---|
| Astra, new session | Revise | A harbor whose data arrives late still empties the shared table. |
| Fable, new session | Accept | None. It tested a harbor with no data, and no late one. |

Neither reviewer saw the other's verdict. Two rounds have failed, so the coordinator's checkpoint is reached.

This is the point where a coordinator is tempted to write: "Two rounds are used. A: publish anyway. B: leave out the small harbors. C: allow another round." The owner cannot judge that, and did not ask for it. The coordinator records the failure and changes the approach:

1. The cluster starts again. Astra and Fable diagnose the failure separately, in new sessions, and say why the last fix did not hold: it covered one kind of harbor, but any page can write to the shared table.
2. The executor records one choice in `DECISION.md`: give each page a read-only view. It drops the idea of skipping harbors one case at a time.
3. The result is rev-13.

**Round 3, rev-13.** `make pages` and `make compare` pass, also with an empty harbor and a late harbor. Two fresh reviewers accept rev-13.

### Synthetic ticket example (Jira)

The coordinator updates PROJ-123 at each milestone, including the move from Blocked to In progress when the test restriction clears. After both fresh reviewers accept rev-13, the coordinator verifies the checks, moves the ticket to Awaiting publication approval and adds this comment:

> 2030-03-04 12:20 UTC | Antecedent: A late arrival left a blank page in rev-12. -> Action: [rev-13](https://example.org/commits/rev-13) gives each page a read-only view. -> Advancement: [Build](https://example.org/runs/13/checks) took 4 minutes 35 seconds with 0 changed numbers. [Both reviews](https://example.org/runs/13/reviews) passed. Publication awaits approval.

The next routine run sees the same evidence and adds no comment.

## Stage 7: the handoff

The coordinator writes `HANDOFF.md` with links to `RESULT-3.md`, `review-checks-3.json` (including `checks-execute-3.txt` and `checks-3.txt`) and both reviews of rev-13. All three executor reports stay unchanged.

> **Antecedent:** the build took 14 minutes at rev-10.
> **Action:** the harbor file is now read once, and each page gets a read-only view. Two reviewers accepted rev-13.
> **Advancement:** this is what we're shipping: rev-13. The build takes 4 minutes 35 seconds with 0 changed numbers, and every check passes. Not covered by the agreed checks: a night with more than 40 harbors.
> **Ticket:** PROJ-123, Awaiting publication approval. [Last comment](https://example.org/issues/PROJ-123/comments/3). No pending tracker update.
> **One thing needs you:** approve the publication of rev-13.

The coordinator runs `make compare` once more on rev-13 before it sends this. It does not publish, because the owner kept that step. The failed rounds are in the lane folder for anyone who wants them. They are not questions for the owner.

**What this shows:** where each message goes, why an empty file is not a failure, how a brief can be stricter than its owner, why a verdict belongs to one revision, and how every failed check, from the first one, goes to the engine cluster until all pass.

**What it does not show:** that three engines beat one. No comparison was run.

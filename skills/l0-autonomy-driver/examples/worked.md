# Worked example (Synthetic)

*Synthetic example for a generic two-lane documentation and export-tool mission. All lane names, pull requests, commits, and numbers are invented.*

## Request

"Drive the docs refresh and the export-tool fix end to end. Keep both lanes moving until each meets its done criteria, and only bring me real decisions."

## L0 setup

| Lane | L1 owner | Done criteria | Budget |
|---|---|---|---|
| Docs refresh | Docs lane owner (reused; it already owns the docs pull-request stack) | Branch synced, checks green, reviewer screenshots attached | No paid runs |
| Export-tool fix | Export lane owner (new; no existing owner covers this stack) | Failing case fixed, adjacent cases rerun, held-out cases regraded | $4.00 cap |

A bounded push routine is created at `@every 5m` with an explicit `expiresAt` of the end of the working day.

## Push loop

| Run | Docs lane | Export lane | L0 action |
|---|---|---|---|
| 1 | Running | Running | Quiet |
| 2 | Paused after sync, checks not started | Running | Nudge docs lane: "Start the check suite and attach the result link." |
| 3 | Running | Paused: worker context exhausted | Clear the worker context, send `BRIEF-3.md` with the failing case only |
| 4 | Checks green, screenshots attached | Fix pushed, adjacent cases rerunning | Quiet |
| 5 | Done | Held-out regrade done; merge blocked on a required teammate review | Report milestone; record the review as a physical lock |

The routine is paused after run 5 because only the teammate review remains.

## Checkpoint posted at run 5

> Short answer: both lanes finished their autonomous work. The docs lane is green with screenshots attached. The export fix is pushed and regraded; merging it waits on one required teammate review.
>
> - Docs: pull request #12, commit `a1b2c3d`, checks green (synthetic).
> - Export: pull request #15, commit `e4f5a6b`, held-out cases 9 of 9 passed; measured spend $1.20 of the $4.00 cap (synthetic).
>
> **Needs you**
> - Ask a teammate to review pull request #15; the merge rule requires their approval.

## What this avoids

- Waiting for the owner to notice a paused lane at run 2 or 3.
- Posting "no change" at runs 1 and 4.
- Treating the required review as something the driver can bypass.
- Sending the teammate review request itself; that message stays a draft for the owner.

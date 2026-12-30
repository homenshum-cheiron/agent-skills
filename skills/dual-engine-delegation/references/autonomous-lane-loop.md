# Autonomous lane loop

Use this when one lane of work, such as a stack of pull requests (PRs) for one feature, should drive itself from the first look at the problem to the merge. It joins rules that already live in this skill into one loop. Where a step points to another section, that section has the full rule.

## The loop

```mermaid
flowchart TD
  subgraph ROLES["Roles"]
    direction LR
    D["Delegator / advisor<br/>frontier planner models"] <-.-> W["Executors, reviewer and second advisor<br/>the reviewer is never the builder"]
  end
  L([Lane of work]) --> P["Step 1: Gather context, research and plan"] --> S{"Which PRs in the stack<br/>run in sequence,<br/>and which in parallel?"}
  S --> I["Step 2: Implement"]
  I --> Q["Step 3: QA"]
  Q --> F{"Finding?"}
  F -->|Yes| X["Step 4: Fix, then QA again<br/>take the top recommendation"]
  X --> Q
  F -->|"3 rounds,<br/>same finding"| E["Escalate this finding once<br/>to a different engine"]
  E -->|"Still the same finding<br/>after that engine's attempt"| HU["Escalate this finding<br/>to the human (the owner)"]
  F -->|"Same finding still open after<br/>the different engine's attempt"| HU
  F -->|No| G{"QA passes?<br/>two different models approve the latest commit<br/>live QA executed, or listed blocked if unreachable until merge<br/>proof revalidated on the head SHA in the PR body<br/>feature PR: live clip, or listed blocked if unreachable until merge"}
  G -->|"Needs a fix"| X
  G -->|"Not yet: only an approval,<br/>the live test or proof is missing"| Q
  G -->|"Yes: checks passed,<br/>ready allowed"| U["Step 5: Undraft"]
  G -->|"Checks pending"| Q
  G -->|"No permission to<br/>mark ready"| K["Keep in draft and ask<br/>the owner for that permission"]
  U --> M["Step 6: Draft the stack review message<br/>take the top recommendation"]
  M --> H["Ask a human to review<br/>only after all runs and tests pass,<br/>except a live check that cannot run until merge,<br/>which is listed as blocked and never counted as passed"]
  H --> C{"Step 7: Review feedback<br/>Comments, questions<br/>or feedback?"}
  C -->|Yes| X
  C -->|"No: approved, checks green, no holds,<br/>owner authorized the merge,<br/>repository rules allow it"| MG["Step 8: Merge"]
  MG --> R(["Visual-rich report<br/>with a simple walkthrough"])
  E -.->|other findings continue| Q
  E -.->|new engine proposes a fix| X
  HU -.->|other findings continue| Q
  HU -.->|human decides| X
  ROLES -.- L
```

**In words:** A lane starts by gathering context, doing research and planning, including which PRs in its stack must run one after another and which can run side by side. Executors implement the plan. Quality assurance (QA) checks the result. Each finding goes back to a fix that follows the top recommendation, and QA runs again. If the same finding is still open after three fix rounds, the lane stops looping on it and escalates it once to a different engine. If that engine's attempt still leaves the same finding open, the lane escalates it to the human. QA passes only when two different models approve the latest commit, required live testing has been executed or is listed as blocked because the change cannot reach the live site until merge, and proof revalidated on the head commit is in the PR body. Required live QA is never counted as passed before it is executed. Then the draft is marked ready for review, and the lane drafts the stack review message from the top recommendation. A human is asked to review only after every run and test has passed, except a live check that cannot run until merge, which is listed as blocked and never counted as passed. Comments, questions and feedback from review go back to the fix step. The PR merges after approval and green checks, when the owner has authorized the merge, there are no holds, and the repository rules allow it. The lane ends with a report full of visuals and a simple walkthrough. Throughout, a delegator and advisor pair of frontier planner models works back and forth with the executors, the reviewer and a second advisor, and the reviewer is never the one who built the change.

## Step by step

1. **Gather context, research and plan.** Read the brief, the linked tickets, the live state of the branch and the open PRs. Research before building when the approach is not settled. In the plan, mark each PR in the stack as sequential (it builds on the PR before it) or parallel (it does not depend on another open PR). Give each parallel worker its own worktree and branch; see the parallel coding workers and merging rules in the `budget-aware-routing` skill, if you have it.
2. **Implement.** Executors build in their own worktrees and hand off only with passing tests.
3. **QA.** QA covers the repository checks, live testing on the development site, and review by models that did not build the change.
4. **Fix, then QA again.** When a check fails, the closed loop asks for two independent diagnoses before the fix; see [the closed loop](coordination-protocol.md#part-4-the-closed-loop). Each round takes the top recommendation from the reviewers. A fresh reviewer session, not the builder and not the session that recommended the fix, checks each new commit. Count rounds per finding. After three rounds on the same finding, stop repeating the same fix. This is a coordinator checkpoint, not an owner limit, and it leads to the escalation order below: mark the finding open in the [issues log](#issues-caught-and-fixed-log), and escalate it once to a different engine, with the evidence from each round. The finding resumes in the normal loop once that engine proposes a fix, and that fix is checked by fresh reviewers. If the same finding is still open after the different engine's attempt, whether that engine proposed no fix or its fix did not hold, escalate it to the human (the owner), with the evidence from every round, and wait for the human's decision on that finding. This step is a [true gate](coordination-protocol.md#42-what-returns-to-the-owner). After the human decides, the finding resumes in the fix step with that decision. Do not hand the same finding to a second different engine before the human decides. Routines and lanes use this same order: three rounds, then a different engine once, then the human. Other findings keep moving.

**QA passes** only when all three hold for the same, latest commit:
   - two different models approve that commit. Two is the minimum; if the project declares a stricter gate, such as three final reviewers, that gate wins;
   - required live testing on the development site has been executed. If that site cannot show the change until merge, capture the best pre-merge proof, list the live check as blocked or outstanding, and do not count that live check as passed;
   - proof revalidated or recaptured on the head commit is in the PR body.

   A feature PR also needs the [end-to-end clip](coordination-protocol.md#ready-for-review), unless that clip cannot exist until merge. In that case list the clip as blocked or outstanding. A change that cannot reach the live site until merge may be marked ready with the live check listed as blocked or outstanding, subject to the destination project's declared gate. Do not wait for merge before any capture.

5. **Undraft.** Mark the draft ready for review under the [ready for review rule](coordination-protocol.md#ready-for-review).
6. **Draft the stack review message.** Write the message that asks for review of the stack, and take the top recommendation for its content. Ask a human only after all runs and tests pass, except a live check that cannot run until merge, which is listed as blocked and never counted as passed.
7. **Review feedback.** Comments, questions and feedback go back to the fix step.
8. **Merge** after approval, green checks and the owner's authorization for the merge, under the [automatic merge rule](coordination-protocol.md#automatic-merge).

## Roles

| Role | Who | Job |
|---|---|---|
| Delegator / advisor | Frontier planner models | Plans the lane, splits the stack into sequential and parallel work, picks the top recommendation, and advises on fixes |
| Executor | Coding workers | Builds, fixes and reruns checks in its own worktree |
| Reviewer | A model that did not build the change | Checks the latest commit and recommends fixes. The reviewer is never the builder. |
| Second advisor | A second planning view | Challenges the plan and the fixes, and reviews clips and reports |

The delegator and advisor work back and forth with the executors, the reviewer and a second advisor. A blank or errored review is no vote.

## Output

End the lane with a visual-rich report and a simple walkthrough: screenshots or clips of the user path, a diagram of the flow, and short plain-English captions. Label every visual as a live signed-in app, a live API or data check, a local run, a test screen with fake data, a staged preview or a diagram. Include the "Issues caught and fixed before review" list from the log below. Define, capture and organize that proof with the evidence loop in the `proof-before-review` skill, if you have it. Reuse the project's existing walkthrough. Do not wait for merge before any capture.

**Proof that the lanes run together.** A status proof includes a lineage view: a list of every running worker or subagent, with its lane, its model and its elapsed time. It shows all the threads working at the same time, not only the final result.

## Issues caught and fixed log

Keep one append-only log per lane, for example `WHATS-BEEN-DONE.md` in the lane folder. Every issue that any reviewer model or QA check caught gets one entry, even if the fix took minutes. Also log each bottleneck and what unblocked it.

Each entry records:

| Field | What to write |
|---|---|
| Time | Date, time and time zone |
| Commit reviewed | The commit the reviewer or check looked at |
| Caught by | The reviewer model, check or live test that found it |
| Issue | What was wrong, in plain English |
| Fix | What changed, or "none yet" |
| Fix commit | The commit that fixed it, or "open" |
| Verified | How the fix was checked, or "still open" |

Never edit or delete an old entry. Add a new entry when an open issue is fixed or comes back.

Reuse the log as the **"Issues caught and fixed before review"** list in PR bodies and status reports. It shows how the work reached its final version and which problems were faced and prevented.

Synthetic example:

| Time | Commit reviewed | Caught by | Issue | Fix | Fix commit | Verified |
|---|---|---|---|---|---|---|
| 2026-01-05 14:10 PT | `a1b2c3d` | Reviewer B | Closing the editor turned off the unsaved-changes warning. | Keep the warning on until the page is saved or left. | `d4e5f6a` | Reviewer A and Reviewer B approved `d4e5f6a`; browser check passed. |
| 2026-01-05 15:02 PT | `d4e5f6a` | Live test | The test site sign-in had expired, so live testing waited. | Waited for a fresh sign-in; ran the live test right after. | n/a (bottleneck) | Live test passed on `d4e5f6a`. |

## Related rules from the same setup

These rules sit in the `budget-aware-routing` skill, in its tiered routing reference, if you have it:

- **Parallel coding workers and merging:** one worktree and branch per worker task, passing tests before handoff, failed checks bounced back with the exact error output, serial merges onto an integration branch with full combined tests, and `main` updated only after all checks pass and approval.
- **Taste and design decisions:** keep a running list of taste and design decisions that were not in the prompt, and report them at the end with the other options considered for each.
- **Plain status updates:** pull request one-liners and status updates in friendly plain English a fifth grader can follow, with the matching ticket ID on every item.
- **Finishing drafts:** one loop per pull request from fix to live check, proof revalidated on the latest commit and published by the lead, unanimous multi-model sign-off, then automatic undraft. Ask people only after all runs and tests pass, except a live check that cannot run until merge, which is listed as blocked and never counted as passed.

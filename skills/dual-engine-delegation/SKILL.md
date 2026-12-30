---
name: dual-engine-delegation
description: "Use when coordinating two or more coding engines, handing off work across hosts, or running recurring checks with independent review, owner limits and verified fixes."
---
# Dual-engine delegation

Share files across engines, accounts or hosts. This skill chooses no model and grants no permission.

## 1. Define one outcome and its limits

1. Outcome and proof command or file.
2. Allowed folders, branches and test environments.
3. Human decisions on merges, sends, deletions, production writes and paid runs, except standing-approved capped tests and chat replies.
4. Owner limits (spend, workers, rounds, deadlines with zones) or "none given".
5. Movable checkpoints, like replanning after two failures.

## 2. Assign roles from demonstrated strengths

Check recent results and availability. [Turn recurring fixes into tested skills](references/coordination-protocol.md#compounding-skill-loop).

| Role | Job |
|---|---|
| Planner and writer | Defines acceptance and explains results |
| Implementation worker | Makes one scoped change with evidence |
| Lane coordinator | Runs parallel lanes and finds conflicts |
| Independent reviewer (required in the closed loop) | Tests another writer's change |

## 3. Write the portable handoff

| File | Holds |
|---|---|
| `CHECKLIST.md` | Outcome, tickets by lane, acceptance checks, one owner per task, status, next action, owner limits, checkpoints |
| `DECISION_CARDS.md` | Choice, decision maker, options, evidence, reopening conditions |
| `results/<task-id>.json` | Revision, raw measurements, checks with verdicts, what remains |
| One Git worktree per writer | Isolated folder, named branch, known base |

[Handoff templates](references/roles-and-files.md)

### Keep linked tickets current

List linked issue tracker IDs in every lane or cluster brief. At each milestone and recurring run, the coordinator or designated routine [checks each ticket](references/coordination-protocol.md#ticket-updates). With permission, sync status and add one short dated **Antecedent -> Action -> Advancement** comment linking the pull request, commit or evidence. Never guess or comment on no-op runs. Hand off pending updates.

### Coordinated work

Use files only:

`BRIEF.md` -> `CONTEXT.md` -> separate plans -> `DECISION.md` -> one executor -> `RESULT-<round>.md` -> fresh final reviews -> on any failure: new plans, one fix, new reviews

Keep reports immutable. Coordinators log reviews and tickets in `HANDOFF.md`.

- Quote the owner. Label added limits in the brief.
- Use separate subscription logins. No API keys or cloud credentials. No paid fallback or overflow without the owner's explicit approval.
- Started with no run record means running, even with empty output.
- Write rules first. Launcher executors abstain. Votes cannot expand permissions.
- Reassess stricter coordinator limits. A majority hold stands until a valid replacement vote.

[Protocol](references/coordination-protocol.md) and [templates](references/lane-templates.md). [`run.sh`](scripts/run.sh) runs one stage, dry by default. [`progress.py`](scripts/progress.py) lists stages.

## 4. Run bounded parallel work

1. Profile before diagnosing.
2. Rank candidates by gain and risk.
3. Assign one candidate, worktree and branch per worker.
4. Alternate baseline and candidate. Verify identical output.
5. Review that revision, record results and clean up.

See [lane loop](references/autonomous-lane-loop.md) and [bounded routines](references/bounded-routines.md).

## 5. Verify, and close the loop

Freeze the revision on **every** failed check or rejection. Finish both independent reviews even if execution stopped. Repair without asking.

1. Two planners independently diagnose and recommend one fix each.
2. The executor reads both diagnoses, follows the rule and fixes once.
3. The executor and coordinator rerun **every** check. Two fresh independent reviewers must accept that same revision.
4. Repeat until every check passes. At your round count or expiry, change approach and continue, unless the round rule reached the human.

Retries never erase failures. Never weaken, skip or relabel checks. Return only with:

- **a verified deliverable:** what ships, with revision and evidence, or
- **a true gate:** an owner cap, deadline or round limit, an external send or paid run (standing approval covers only automatic chat replies and capped tests), a merge or approval, an irreversible step, owner-only access, a finding open after three fix rounds and one different engine, or conflicting owner requirements proven by a case and confirmed by a second engine. Request that action. If any check still fails, say "not ready".

### Review

Follow repository gates. [Review](references/adversarial-review.md) each revision. After focused tests pass, fast-forward push your draft; if a worker cannot, a branch-authorized orchestrator pushes ([safe-push](references/bounded-routines.md#5-and-6-review-and-push)). Never push to approved PRs or fill human-only fields.

Authorized routines [automatically mark drafts ready for review](references/coordination-protocol.md#ready-for-review) once delegated multi-engine pre-review, live quality assurance and all required checks pass, except a live check that cannot run until merge, which is listed as blocked and never counted as passed. Record live evidence for the latest heads. Missing or stale items keep drafts in repair.

Include helpful visuals. Map [feedback and design decisions](references/decision-lineage.md) as nodes. Sanitize public evidence. Merge through the repository queue or stack tool only for approved, unheld PRs with green required checks, owner authorization and repository permission.

Explain each PR plainly. Use **Antecedent -> Action -> Advancement** and show what it prevents or detects earlier.

## 6. Manage capacity and finish

- [Monitor provider policies](references/capacity-and-resets.md). Balance loads by reset cadence.
- Pause the lowest-ranked lane under disk or memory pressure.
- Preserve dropped work. Follow [resource hygiene](references/resource-hygiene.md) before removing worktrees.
- Stop and save at owner limits. Only owners extend them.

## Limits

- The launcher checks deadlines, round limits and `STOP` between stages. It cannot enforce ownership or budgets.
- Not tested: several engines against one.

Related: `worker-brief`, `one-writer-handoff`, `budget-aware-routing`, `proof-before-review`. Optional: [community monitoring](references/community-monitoring.md).

Examples: [two engines](examples/worked.md), [three coordinated engines](examples/three-engine-lane.md).

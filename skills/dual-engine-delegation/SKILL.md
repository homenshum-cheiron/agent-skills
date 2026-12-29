---
name: dual-engine-delegation
description: "Use when coordinating two or more coding engines, handing off work across hosts, or running recurring checks with independent review, owner limits and verified fixes."
---
# Dual-engine delegation

Share files across engines, accounts or hosts. This skill chooses no model and grants no permissions.

## 1. Define one outcome and its limits

1. Outcome and proof command or file.
2. Allowed folders, branches and test environments.
3. Human decisions on merges, sends, deletions, production writes and paid runs (except tests covered by recorded standing approval).
4. Owner limits (spend, workers, rounds, deadlines with zones) or "none given".
5. Movable checkpoints, like replanning after two failures.

## 2. Assign roles from demonstrated strengths

Check recent results and availability. [Turn recurring fixes into tested executable skills](references/coordination-protocol.md#compounding-skill-loop).

| Role | Job |
|---|---|
| Planner and writer | Defines acceptance and explains results |
| Implementation worker | Makes one scoped change with evidence |
| Lane coordinator | Runs parallel lanes and identifies conflicts |
| Independent reviewer (required in the closed loop) | Tests another writer's change |

## 3. Write the portable handoff

| File | Holds |
|---|---|
| `CHECKLIST.md` | Outcome, tracking tickets by lane, acceptance checks, one owner per task, status, next action, owner limits, checkpoints |
| `DECISION_CARDS.md` | Choice, decision maker, options, evidence, reopening conditions |
| `results/<task-id>.json` | Revision, raw measurements, checks with verdicts, what remains |
| One Git worktree per writer | Isolated folder, named branch, known base |

[Handoff templates](references/roles-and-files.md)

### Keep linked tickets current

List all linked issue tracker IDs (for example, Jira) in every lane or cluster brief. At each milestone and recurring run, the coordinator or designated routine [checks each ticket](references/coordination-protocol.md#ticket-updates). With permission, sync its status and add one short, dated **Antecedent -> Action -> Advancement** comment linking the exact pull request, commit or evidence. Never guess or comment on no-op runs. Hand off pending updates.

### Coordinated work

Use files only:

`BRIEF.md` -> `CONTEXT.md` -> separate plans -> `DECISION.md` -> one executor -> `RESULT-<round>.md` -> fresh final reviews -> on any failure: new plans, one fix, new reviews

Keep reports immutable. Coordinators log reviews and ticket updates in `HANDOFF.md`.

- Quote the owner. Label added limits in the brief.
- Use separate subscription logins. No API keys, cloud credentials or paid fallback.
- Started without a run record means running, even with empty output.
- Write rules first. Launcher executors abstain. Votes cannot expand permissions.
- Open a reassessment lane for stricter coordinator limits. A majority hold stands until a valid replacement vote.

[Protocol](references/coordination-protocol.md) and [templates](references/lane-templates.md). [`run.sh`](scripts/run.sh) runs one stage (default dry run). [`progress.py`](scripts/progress.py) lists stages.

## 4. Run bounded parallel work

1. Profile before diagnosing.
2. Rank candidates by gain and risk.
3. Assign one candidate, worktree and branch per worker.
4. Alternate baseline and candidate. Verify identical output.
5. Review that revision, record results and clean up.

See [autonomous lane loop](references/autonomous-lane-loop.md) and [bounded routines](references/bounded-routines.md).

## 5. Verify, and close the loop

Freeze the revision on **every** failed check or rejection. Finish both independent reviews even if execution stopped. Repair without asking.

1. Two planners independently diagnose and recommend one fix each.
2. The executor reads both diagnoses, follows the rule and fixes once.
3. The executor and coordinator rerun **every** check. Two fresh, independent reviewers must examine every attempt and accept that same revision.
4. Repeat until every check passes. At your own round count or expiry, change approach and continue.

Retries never erase failures. Never weaken, skip or relabel checks. Return only with:

- **a verified deliverable:** what ships, with revision and evidence, or
- **a true gate:** an owner-set cap, deadline or round limit, an external send or paid run (standing approval covers only automatic chat replies and capped tests), a merge or approval, an irreversible step, owner-only access, or conflicting owner requirements proven by a case and confirmed by a second engine. Request that action. If any check still fails, say "not ready".

### Review

Follow repository gates. [Review](references/adversarial-review.md) each revision. Push only fast-forward to your own drafts. Never push to approved pull requests (PRs) or fill human-only reviewer fields.

Authorized routines and workflows [automatically mark drafts ready for review](references/coordination-protocol.md#ready-for-review) once delegated multi-engine pre-review, live quality assurance and all required checks pass. Record live evidence for the latest PR or stack heads in PR bodies and artifacts. Missing, stale or failing prerequisites keep drafts in the repair loop. Approval and merge gates remain.

Include helpful visuals. Show [user feedback, preferences and design decisions](references/decision-lineage.md) as nodes in workflow maps. Sanitize public evidence before attachment. Default to automatic merge through the repository queue or stack tool only for approved, unheld PRs with green required checks, explicit owner authorization and repository permission.

Explain each PR plainly. Use **Antecedent -> Action -> Advancement** and show what it prevents or detects earlier.

## 6. Manage capacity and finish

- [Monitor provider policies](references/capacity-and-resets.md). Balance loads by reset cadence. Stretch tokens when resets are distant.
- Pause the lowest-ranked lane under disk or memory pressure.
- Preserve dropped work. Follow [resource hygiene](references/resource-hygiene.md) before removing worktrees.
- Stop and save at owner limits. Only owners extend them.

## Limits

- The launcher checks deadlines, round limits and `STOP` between stages. It cannot enforce ownership or budgets.
- Engines were not compared.

Related: `worker-brief`, `one-writer-handoff`, `budget-aware-routing`, `proof-before-review`. Optional: [community monitoring](references/community-monitoring.md).

Examples: [two engines](examples/worked.md), [three coordinated engines](examples/three-engine-lane.md).

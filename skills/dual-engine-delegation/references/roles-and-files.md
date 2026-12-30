# Roles and files

## Roles

The named engines are illustrations of a split, not an availability claim, a ranking, or a default.

| Role | Strength it needs | Illustrative engine |
|---|---|---|
| Planner, human-facing writer, pre-push reviewer | Holds the whole picture, questions premises, writes clearly | Astra 6.3 in Codex CLI |
| Implementation worker | Stays inside a tight specification over many edits | Opus 5.6 in Claude Code |
| Interactive lane coordinator | Runs several lanes with a person nearby | Claude Code Duet |
| Second advisor for risky design or research | Cross-examines a consequential decision | Fable 5.2 in Claude Code |

How to choose for your own work:

1. Read what each host offers today. A model named in an old file may be gone.
2. Look at your last few results of this kind. Which engine finished without rework?
3. If you have no record, give both the same small task and compare the outputs.
4. Write the choice and its date in `CHECKLIST.md`. Revisit it when a role fails twice.

Do not let the planner and the reviewer be one session. If only one engine is available, give two fresh review sessions the goal, diff and evidence. Keep the writer’s explanation and the other verdict out of their inputs.

## Where the files live

Put them in one folder that the project already allows, for example `work/<task>/`. Keep them out of a public repository if they mention private work. One session owns `CHECKLIST.md`. Workers report through their own result file, so two writers never edit the same page.

## If a coordinator runs several engines

The [coordination protocol](coordination-protocol.md) uses one file for each stage. These are the same records under stage names, not a second set. Use one form for each task:

| Two engines share a task | A coordinator runs stages | Holds |
|---|---|---|
| `CHECKLIST.md`, top part | `BRIEF.md` | Outcome, tracking ticket IDs, owner limits, done checks, checkpoints |
| `CHECKLIST.md`, task table | `STATUS.md` and `<stage>.run.json` | Who works on what, and what has ended |
| `DECISION_CARDS.md` | `DECISION.md` | Choice, evidence, dissent, reopen condition |
| `results/<task-id>.json` | `RESULT-<round>[-<try>].md` and its evidence files | Revision, checks, what remains |
| The reviewer's verdict | `final-<engine>.md` | One verdict for one revision |

If several lanes serve one outcome, the coordinator keeps a single `CHECKLIST.md` above them, with one row for each lane that links to its `HANDOFF.md`. The coordinator links each handoff entry to the unchanged executor report, both reviews and the latest ticket evidence.

## CHECKLIST.md template

```markdown
# <Outcome in one sentence>

Owner of this file: <role>. Rounds so far: <number>. Change the approach after: <number> failed rounds.
Tracking tickets by lane: <lane and existing IDs, "none" or "unknown">. Updates by: <coordinator or routine>.
Ends when: every check below passes, or an owner limit is reached.
Owner's hard limits: <spend cap, round limit, deadline with zone, or "none given">.
Next checkpoint: <date, time, zone>, set by <role>, who then reads the state, writes the reason and continues.

## Done when
- [ ] <command or file, and the expected result>
- [ ] Two independent reviewers accept the same revision.
- [ ] For engineering pull requests (PRs), confirm delegated multi-engine pre-review, live quality assurance and all required checks passed, except a live check that cannot run until merge, which is listed as blocked and never counted as passed. Check live evidence for the latest PR or stack heads in the PR body and artifacts. The authorized workflow automatically marks eligible drafts ready for review.

## May change / ask first
- May change: <folders, branch pattern>
- Ask a person: <merge, send, delete, paid run, production write>, or a finding that reached the human under the round rule
- Do not ask a person: how to handle a failed check, except when the round rule in the [autonomous lane loop](autonomous-lane-loop.md) reaches the human. Freeze the first failed revision. Finish both reviews before two fresh sessions diagnose it independently. One writer reads both plans and makes one fix. Repeat every check and both fresh reviews on each new revision.

## Tasks
| Id | Task | Owner (one) | Branch and worktree | Status | Evidence | Next action |
|---|---|---|---|---|---|---|

Status is one of: not started, running, blocked, in review, done, dropped.

## Handoff note
Last verified revision: <revision>. Do next: <one step>. Do not repeat: <approach that failed, and why>.
Per PR: <link, latest heads and confirmed state>. Antecedent: <problem> -> Action: <change> -> Advancement: <verified effect or blocker>.
Earlier prevention or detection: <what the change catches sooner and how>. Evidence: <body and artifacts>.
Per ticket: <ID, last confirmed status and comment link>. Pending: <draft or status change, who will check it next>.
```

Use the [review and summary rules](coordination-protocol.md#ready-for-review) for each engineering lane. Keep incomplete, stale or failing PRs in draft for repair. Never push to approved PRs or fill human-only reviewer fields. Approval and merge gates remain separate.

At each milestone or recurring run, follow the [ticket update rules](coordination-protocol.md#ticket-updates). Keep a draft local until the project allows the update.

If the owner gave no deadline, write "none given". A date that you chose is a checkpoint. Do not write that only a person may extend it.

## DECISION_CARDS.md template

Name the person or role that made each decision on that card, even when the same person made every decision. The writer or task owner may be someone else.

```markdown
## D<number>: <decision in one sentence> (<date>)
- Options considered: <a>, <b>, change nothing
- Evidence: <link to a result file or source>
- Why: <reason>
- Driven by: <source node IDs, if mapped>
- Drives: <rule or step IDs, if mapped>
- Not sure about: <uncertainty>
- Reopen if: <observable condition>
- Decided by: <person or role>
```

Do not edit an old card. Add a new one that names the card it replaces.

## Result file shape

Synthetic values:

```json
{
  "synthetic": true,
  "task_id": "export-01",
  "owner_role": "implementation-worker",
  "base_revision": "example-base",
  "candidate_revision": "example-candidate",
  "status": "in review",
  "measurements": {"unit": "s", "baseline": [122, 118, 121, 119, 120], "candidate": [105, 103, 106, 104, 105]},
  "checks": [
    {"name": "output-parity", "verdict": "passed", "evidence": "evidence/parity.txt"},
    {"name": "large-file", "verdict": "not run", "evidence": null}
  ],
  "remaining": ["Independent review", "Large-file check"]
}
```

- Use `null` for a missing number. Zero is a measurement.
- Verdicts are `passed`, `failed`, `blocked`, or `not run`. Never fold "not run" into "passed".
- Keep every raw observation, not only the average.
- When `candidate_revision` changes, the old checks no longer count for it.
- A comparison needs both revision fields. Write `null` for one that you do not know. Without a known `candidate_revision`, no check of the comparison is `passed`.

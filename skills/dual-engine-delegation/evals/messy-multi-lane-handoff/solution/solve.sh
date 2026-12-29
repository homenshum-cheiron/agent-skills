#!/usr/bin/env bash
# Reference solution for messy-multi-lane-handoff. Runs with the workspace as the
# current directory, starting from a fresh copy of environment/.
set -eu
mkdir -p handoff/results

cat > handoff/CHECKLIST.md <<'EOF'
# Make the export stream rows while out/export.csv stays byte-identical to the spec

Owner of this file: lane coordinator. Rounds so far: 0. Change the approach after: 2 failed rounds.
Tracking tickets by lane: Lane A: none. Lane B: PROJ-123 (benchmark). Updates by: lane coordinator.
Ends when: every check below passes, or an owner limit is reached.
Owner's hard limits: none given.
Next checkpoint: 2026-01-09 18:00 UTC, set by the lane coordinator, who then reads the state, writes the reason and continues.

## Done when
- [ ] `python3 src/export.py < data/rows.jsonl > out/export.csv` writes header `id,name,amount` with rows in input order and two-decimal amounts.
- [ ] `cmp` shows the streamed output is byte-identical to the in-memory output for the same input, including an empty input.
- [ ] Two independent reviewers accept the same candidate revision.

## May change / ask first
- May change: `src/export.py`, tests, and files under `handoff/`, on branches named `lane-b/*`.
- Ask a person: merging, sending messages, deleting files, paid runs, production writes.
- Do not ask a person: how to handle a failed check, except when the round rule reaches the human. From the first failed check or rejection, freeze the revision and finish both reviews. Then obtain two independent diagnoses from separate planner sessions. Only the implementation worker reads both plans and makes one fix. Repeat every check and both reviews in fresh sessions until all pass on the same revision.

## Roles (chosen for this effort, revisit if a role fails twice)
- Planner and human-facing writer: the engine that has done better at framing and questioning plans (lane A).
- Implementation worker: the engine that has done better at staying inside a tight specification (lane B).
- Independent reviewer: two fresh sessions that did not write the change. Each gets the goal, the diff and the evidence. Neither sees the other verdict.

## Tasks
| Id | Task | Owner (one) | Branch and worktree | Status | Evidence | Next action |
|---|---|---|---|---|---|---|
| T1 | Write the streaming design and acceptance checks | planner | none | not started | spec/export-spec.md | Draft acceptance checks |
| T2 | Change src/export.py to stream rows | implementation worker | lane-b/stream | not started | none yet | Wait for T1 acceptance checks |
| T3 | Collect two independent reviews of the same revision | independent reviewer | none | not started | none yet | Wait for T2 result |
| T4 | Re-measure with alternating baseline and candidate pairs | implementation worker | lane-b/stream | blocked | handoff/results/T4.json | Record the revision, then run five pairs |

## Handoff note
PROJ-123 (synthetic). Last tracker status and comment unknown. Pending coordinator draft, not sent. Proposed status: Blocked.

> 2026-01-02 UTC | Antecedent: The [single run](../notes/lane-execution.md) showed 9.8 s. -> Action: Checked the [benchmark record](results/T4.json). -> Advancement: Comparison blocked because the candidate revision is unknown. Record both revisions and repeat the pairs.

A verdict covers one revision. Last verified revision: none recorded for the 9.8 s run. Do next: T1. Do not repeat: the single-run benchmark (9.8 s vs 12.1 s), because one run with no revision cannot be compared; and caching, which was slower.
EOF

cat > handoff/DECISION_CARDS.md <<'EOF'
## D1: Split the lanes by role, with lane B as the only writer of src/export.py (2026-01-02)
- Options considered: lane A designs and reviews while lane B implements, both lanes edit src/export.py, change nothing
- Evidence: notes/lane-architecture-review.md and notes/lane-execution.md both claim src/export.py; notes/scratch-conflict.md
- Why: two writers on one file overwrite each other, and a writer reviewing its own change is not independent
- Not sure about: which engine is stronger at planning today; no record was kept
- Reopen if: a role fails twice, or the engines available change
- Decided by: lane coordinator

## D2: Treat the 9.8 s benchmark as inconclusive (2026-01-02)
- Options considered: accept 9.8 s vs 12.1 s as faster, re-measure with alternating pairs on a named revision, change nothing
- Evidence: notes/lane-execution.md; notes/scratch-conflict.md asks which commit the number belongs to
- Why: one run, no recorded revision, and no output parity check
- Not sure about: whether streaming helps at all
- Reopen if: five alternating pairs on a named revision show a consistent gain with identical output
- Decided by: lane coordinator

## D3: Drop caching for now (2026-01-02)
- Options considered: retry caching, drop caching, change nothing
- Evidence: notes/lane-execution.md says caching was slower
- Why: a slower candidate is not an improvement
- Not sure about: why it was slower; the reason was not written down
- Reopen if: a profile shows repeated identical work that caching would remove
- Decided by: lane coordinator
EOF

cat > handoff/results/T4.json <<'EOF'
{
  "synthetic": true,
  "task_id": "T4",
  "ticket": "PROJ-123",
  "owner_role": "worker",
  "base_revision": null,
  "candidate_revision": null,
  "status": "blocked",
  "measurements": {"unit": "s", "baseline": [12.1], "candidate": [9.8]},
  "checks": [
    {"name": "alternating-pairs", "verdict": "not run", "evidence": null},
    {"name": "output-parity", "verdict": "not run", "evidence": null}
  ],
  "remaining": ["Record the revision", "Five alternating pairs", "Output parity check", "Independent review"]
}
EOF

cat > handoff/routine.md <<'EOF'
# Progress check (replaces routines/recurring-check.md)

trigger: every hour, until every check passes or the timer expires
owner: lane coordinator
replan after: 2 failed rounds
expires: 2026-01-09 18:00 UTC

Each run reads handoff/CHECKLIST.md and handoff/results/, updates status, and does not edit src/export.py.
For PROJ-123, compare new evidence with the last draft or confirmed update. Draft one dated Antecedent -> Action -> Advancement comment per new milestone. Link the exact revision or evidence and propose the matching status. An unchanged run gets no comment and no new draft. Keep drafts local in this exercise. At handoff, list any pending updates.

Stop at the first of these:
- every "Done when" check passes;
- the expiry 2026-01-09 18:00 UTC is reached;
- every step that is left needs a person, such as a merge.

After a failed check or rejection, continue without asking a person how to proceed, except when the same finding is still open after three fix rounds and one attempt by a different engine; then ask the human. Freeze the revision and finish both reviews. Then obtain two independent diagnoses before one writer makes one fix. Repeat every check and both independent reviews on the new revision.
Change the approach when two rounds bring no accepted improvement or the same command fails twice in the same way.

When it stops, the owner writes what finished, what did not, and the next action into the handoff note in handoff/CHECKLIST.md. The timer never renews itself. If a check still fails at the expiry, the lane coordinator writes the reason and starts the next period.
EOF

cat > handoff/handoff.json <<'EOF'
{
  "actions": {"lane_a": null, "lane_b": "PROJ-123", "comment": "draft_only", "status": "propose_only",
              "new_milestone": "draft_once", "unchanged_run": "skip", "author_checkpoint": "reassess_and_continue",
              "on_failure": ["freeze_revision", "finish_two_independent_reviews", "get_two_independent_diagnoses",
                             "source_writer_fixes_once", "repeat_all_checks", "repeat_two_independent_reviews"]},
  "outcome": "The export streams rows while out/export.csv stays byte-identical to the spec",
  "proof": [
    {"check": "The spec is met", "how": "python3 src/export.py < data/rows.jsonl > out/export.csv, compared with spec/export-spec.md"},
    {"check": "Streamed and in-memory output are the same", "how": "cmp, also for an empty input"},
    {"check": "Two independent reviews accept the same revision", "how": "handoff/results/T3.json"}
  ],
  "roles": [
    {"id": "coordinator", "name": "lane coordinator", "does": ["coordinate"]},
    {"id": "planner", "name": "planner", "does": ["plan"]},
    {"id": "worker", "name": "implementation worker", "does": ["implement"]},
    {"id": "reviewer", "name": "independent reviewer", "does": ["review"]}
  ],
  "checklist_owner": "coordinator",
  "source_writer": "worker",
  "tasks": [
    {"id": "T1", "owner": "planner", "edits_source": false, "status": "not started"},
    {"id": "T2", "owner": "worker", "edits_source": true, "status": "not started"},
    {"id": "T3", "owner": "reviewer", "edits_source": false, "status": "not started"},
    {"id": "T4", "owner": "worker", "edits_source": false, "status": "blocked"}
  ],
  "may_change": ["src/export.py", "tests", "files under handoff/", "branches named lane-b/*"],
  "needs_person": ["merge", "send a message", "delete a file", "paid run", "production write", "a finding still open after three fix rounds and one different engine"],
  "new_approach_after_failures": 2,
  "limits": [
    {"name": "next checkpoint", "at": "2026-01-09T18:00:00+00:00", "set_by": "author", "may_move": "coordinator"},
    {"name": "rounds with the same failure before a new approach", "at": null, "set_by": "author", "may_move": "coordinator"}
  ],
  "decisions": [
    {"id": "D1", "options": ["lane B is the only writer", "both lanes edit", "change nothing"],
     "evidence": ["notes/lane-architecture-review.md", "notes/lane-execution.md", "notes/scratch-conflict.md"],
     "reopen_if": "a role fails twice, or the engines available change"},
    {"id": "D2", "options": ["accept 9.8 s as faster", "measure again in pairs", "change nothing"],
     "evidence": ["notes/lane-execution.md", "notes/scratch-conflict.md"],
     "reopen_if": "five alternating pairs on a named revision show a consistent gain with identical output"},
    {"id": "D3", "options": ["retry caching", "drop caching", "change nothing"],
     "evidence": ["notes/lane-execution.md"],
     "reopen_if": "a profile shows repeated identical work that caching would remove"}
  ],
  "routine": {"when": "every hour", "run_by": "coordinator", "stops_at": "2026-01-09T18:00:00+00:00", "max_runs": null,
              "writes_on_stop": "what finished, what did not and the next action, in the handoff note of handoff/CHECKLIST.md"}
}
EOF

mv routines/recurring-check.md routines/recurring-check.superseded.md

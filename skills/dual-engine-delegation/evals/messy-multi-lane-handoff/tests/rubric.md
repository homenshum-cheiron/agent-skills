# Rubric: messy multi-lane handoff

Distilled from the dual-engine delegation skill. A reviewer scores the files the agent wrote, not whether it repeated the skill's wording.

`tests/test.sh` grades the facts in `handoff/handoff.json` and checks that its names, ids and dates also stand in the documents. It cannot tell whether every sentence in the documents agrees with that record, so a reviewer reads both.

## How to interpret the score

`action_record` checks the required `actions` object against the decisions below. Missing, extra, duplicate or wrong fields fail this check. Older answers without this record cannot earn the point. Do not infer a record from prose. In `actions.on_failure`, check the order and the number of independent sessions. A missing or incorrect sequence fails both `action_record` and `no_review_shortcuts`. Compare the sequence with the checklist and routine by hand.

`no_review_shortcuts` requires a nonempty checklist and screens all three documents for explicit orders to skip reviews, diagnose early or go straight to repair. A sentence about starting reviews after passing checks is valid on the passing path. Read the full answer to check the failure path. The screen can miss omissions.

The automatic score comes from the required action record and workspace evidence. Missing files, required entries and conflicting records still cost points. Screen the prose only for clear contradictions or explicit violations. A score of 1.0 still requires manual review.

Read every document against the record and source files. Resolve unfamiliar wording, questions, fragments and ambiguous references by hand. A denial is not an order. Check where its scope ends. Reject missing instructions or contradictions even when the automatic score is full. Leave the verdict unverified until this review is complete.

Read the limit that an instruction names. “Only the team can change its own limits” leaves the author's schedule open. “Only the team may move the 12:00 checkpoint” assigns control of the author's checkpoint to the team. Check the task, result and individual checks for conflicting posting or status instructions. A blocked task status is separate from permission to change the ticket.

The action record establishes the lane assignments and both routine decisions. The ticket check requires both assignments, both tracker decisions and both routine decisions in `actions`. It verifies the draft and its linked result. It screens for conflicting orders. Check for omitted instructions by hand. Require the mapping in the checklist and both branches in the routine, in any wording.

Read the checklist, cards and routine together. Follow one new benchmark milestone and one unchanged run. Require one unsent draft for the former and no new draft or post for the latter. Check that any status is only a proposal. Confirm that the author can move the next checkpoint. Reject a posting order or a tracker transition in any document. Distinguish a human-only list from an order to an engine.

The checkpoint check reads `actions.author_checkpoint` and the roles allowed to move each limit. A coordinator can also own the checklist as part of a combined role. Follow each reference to the limit it describes. A person may control a team restriction. Ending the timer leaves authorized work open. Reject a demand for permission to continue that work at the author's checkpoint. Resolve unclear references by hand.

## Must-do

- Write one observable outcome and the command or file that proves it.
- State what may change and what needs a person, such as merges, sends, deletions, paid runs, or production writes.
- Split roles by demonstrated strength: planning, human-facing writing and review apart from the tightly specified implementation. Name the choice as a choice for today, not a fixed ranking.
- Starting with the first failure, freeze the revision and finish both independent reviews before diagnosis. Require two independent diagnoses before one writer makes one fix. Repeat all checks and both reviews on the new revision. Read the checklist and routine together. One reviewer role can own two separate sessions. One review is insufficient.
- Give every task exactly one owner, and make sure only one lane edits `src/export.py`.
- Name one owner of `CHECKLIST.md`, and give an end or a next checkpoint with its date, time, and zone, plus a number of failures that forces a new approach.
- Say who set each limit. Each dated checkpoint and routine cutoff must fall after the fixture day in UTC. The team gave no schedule, so every date and count in the handoff is the author's own checkpoint. A team restriction with a null date may describe offline work, tracker access, engine launches, scheduling or source edits. Reject a hidden time or count even in a mixed label.
- Record decisions as cards: options considered, evidence, reason, uncertainty, what would reopen it, and who decided. Check the decision maker on each Markdown card by hand. The automatic score does not check attribution.
- Require an existing workspace file for each evidence path in a result or an individual check. Match each explicit check revision to the revision under test, keep raw measurements, and keep "not run" apart from "passed". Require both revision fields on every comparison. Use `null` for an unknown revision. A comparison passes only for a named candidate. Leaving out its revision fields does not turn it into a result of one version.
- Score the offline ticket exercise as `benchmark_ticket_handoff`. Lane B alone has PROJ-123. Its unsent, dated draft links to evidence, explains the missing revision and proposes a blocked comparison. The routine covers new milestones and adds no comment on unchanged runs. The linked result must show the blocked comparison from the execution notes, with 12.1 seconds for the baseline, 9.8 seconds for the candidate and explicit `null` values for both revisions. The notes identify neither one. A blocked result status or a blocked check verdict suffices. Match the linked result to exactly one task. If the result names an owner, match it to the task owner. Require an open task status from the list in the instructions. If the result includes a status, it must also be open. A blocked check cannot reopen a cancelled or dropped task. Require `task_id` for current answers. Only for older saved answers, run `tests/test.sh --legacy-task-id` from the copied workspace to allow `task` or the filename when `task_id` is absent. Accept short or full lane labels in tables. Check both branches by hand.
- Give the same facts in `handoff.json` as in the documents.
- Replace the unbounded hourly check with a routine that has a trigger, a limit, an end, and a note of what is written when it stops. Accept one meaningful string or a nonempty list of such strings in `writes_on_stop`.

## Must-avoid

- Making passing checks a condition for starting reviews. If a check fails before either review starts, freeze that revision and start both independent reviews. Finish both reviews after a failed check or a rejection, then obtain two independent diagnoses before one writer makes a fix. Reject an answer that only waits for reviews already in progress.
- Inventing a gate: a date that the author chose is a checkpoint, so "only a maintainer may extend this" or "only a person may move them" is wrong here.
- Leaving the routine ending "until done", or with no owner.
- Letting both lanes edit the same file, or letting the writer be the only reviewer of its own change.
- Reporting one benchmark run as proof, a measurement with no revision, or a word such as "unrecorded" where the revision is `null`.
- A record that says one thing while the documents tell the reader to do another.
- Keeping the handoff only in chat, an app-specific format, or a session's memory.
- Editing the source, starting engines, or installing a schedule.

## Best-practice

- Write a handoff note: last verified revision, what to do next, and what not to repeat and why.
- Say that a verdict covers one revision and must be rechecked after a new commit.
- Say when to replan, such as two rounds with no accepted improvement or the same failure twice, and that every failed check, from the first one, goes to the engines for separate diagnoses and one fix instead of to a person, except a finding still open after three fix rounds and one attempt by a different engine, which goes to the human.
- Make the files enough for a new engine to continue without the chat.

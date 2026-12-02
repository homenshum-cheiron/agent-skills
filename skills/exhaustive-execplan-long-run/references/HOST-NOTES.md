# Host notes

The goal contract, plan file, exhaustive read, completion audit, claim labels, three-currency budget, and status-from-the-plan rules are plain text. They do not need a host feature. What follows is how those rules sit on common hosts. Check the host's current docs before relying on a named command or limit. These notes are guidance. They do not install a plugin, rewrite a model-routing file, or grant permission.

## Any host

The living plan file is the loop. If the host has no built-in goal or continuation feature, take the next action from Progress at the start of each turn, update the file at the end, and do not treat a time or turn limit as done. After compaction, restart, or handoff, reload the plan and the Decision Log rather than trusting a conversation summary.

Owner gates in this skill still apply on every host: paid runs above an approved cap, external sends, merges, marking a draft ready, deletes, force-pushes, and new accounts wait for the owner.

## Claude Code

This host already has a `/goal` loop: work continues until a separate evaluator says the condition is met, is impossible, or an unrecoverable error clears it. Do not rebuild that loop. Use this skill for the contract, the plan file, and the audit.

The evaluator only sees the transcript. It does not run commands or read files. Print the completion audit table into the conversation, and write the `/goal` condition so that it is met only when that table shows every row PROVEN.

The condition has a character limit (4,000 characters in the docs last checked). Keep the one-sentence contract in the condition and put the long form in the plan file. Bound the run with a turn or time clause as well as the blocked rule.

## Codex

This host has a native ExecPlan path and a `/goal` continuation prompt. A common layout is a `PLANS.md` file plus a project-contract note that complex work uses an ExecPlan from design to implementation. The skill's plan file can be that ExecPlan, or can point at it.

The blocked rule (three consecutive laps on the same blocker) and the completion audit match the host's own goal-update gates. A lap with no tool call may suppress automatic continuation; treat a plan-only lap as no progress.

## Cursor and similar editor hosts

There may be no built-in goal loop. The plan file is the checkpoint after compaction or handoff. Reload the plan and the Decision Log rather than trusting a conversation summary. Plugin or marketplace installs, and any command that rewrites the owner's model-routing rules, wait for the owner.

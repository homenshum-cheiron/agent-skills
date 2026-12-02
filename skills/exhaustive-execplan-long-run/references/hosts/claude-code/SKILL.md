---
name: exhaustive-execplan-long-run
description: Use for any task that will take more than one working session or produce more than one verified artifact, and for any status request about ongoing work. Writes the goal as a contract (outcome, proof, limits, stop rule), keeps one living plan file plus a JSON requirements file as state across context windows, reads each source in full and then rereads it against a claim list, keeps going on reversible work, stops only at a real gate or a proven blocker, and finishes only after a requirement-by-requirement completion audit printed in the transcript. Built for Claude Code's /goal, Stop hooks, subagents and compaction.
---

# Exhaustive long-run work (Claude Code variant)

Install at `~/.claude/skills/exhaustive-execplan-long-run/SKILL.md` (all projects) or `.claude/skills/exhaustive-execplan-long-run/SKILL.md` (one repo). [CC-skills] Put `references/TEMPLATES.md` beside it; the templates are named T1 to T7 below. Tags in brackets name the source in `SOURCES.md`; `DIFF.md` says what changed from the host-neutral base and why.

## 0. Rules that must hold after compaction (read these first)

After compaction Claude Code keeps only the start of an invoked skill, up to 5,000 tokens, so the load-bearing rules sit here. [CC-skills] [CC-ctx]

1. The plan file and `requirements.json` in the task folder are the state. The conversation is not. After a compaction, restart, or `/clear`, read both before acting. [CC-pbp] [CC-harness]
2. A turn that ends in text is a report, not proof of completion. Done means every requirement row is PROVEN in a table printed in the transcript. [CC-opus] [CC-goal]
3. Reversible work continues without asking. Irreversible or externally visible actions (send, post, spend past a given cap, delete, merge, force-push, change shared settings) wait for the user. A plan grants no permission. [CC-fable] [CC-bp]
4. Mark blocked only after the same blocker has repeated for three laps with a changed approach each time. Hard, slow, or uncertain is not blocked.
5. Do not invent a cap. Record the cap the user gave, or write "no cap given".
6. Anything that must hold every time goes in a hook or a permission rule, not in this prose. [CC-bp] [CC-skills]

## 1. When to use it, and when not to

Use it when work will not finish in one lap, needs more than one verified artifact, spends money or shared state, or when the user asks "where are we" on running work. Do not use it for a one-line edit, a simple explanation, or one-answer questions: answer directly. Several unrelated tasks become several plans. [CC-bea] Creating the plan folder is always allowed. If the user asked for "a plan", the plan file is the deliverable.

## 2. The goal contract

A goal is a contract: what becomes true, how anyone can tell, what must not break, when to stop. Write six parts before the first lap: Outcome, Verification surface (something other than your own say-so), Constraints, Boundaries (files, tools, accounts; gates), Iteration policy (how you pick the next action), Blocked stop condition. One objective, one stop rule. A duration is a bound, never a finish line. The objective does not shrink to fit a lap. A goal change is a Decision Log row plus the user's OK. Put the contract at the top of the plan and in every brief.

Claude Code's `/goal` condition has the same shape and is the loop driver: [CC-goal]

- One measurable end state, a stated check, and the constraints that matter. The condition may be up to 4,000 characters. [CC-goal]
- Add a turn or time clause to bound the run, such as "or stop after 20 turns". [CC-goal]
- The evaluator is a fresh small model that sees only the transcript and runs nothing. It cannot read your files, so surface proof in the conversation: print the audit table (T3) and paste check output every lap. [CC-goal]

Template for the `/goal` text:

```text
/goal Every row in <task-folder>/requirements.json has "passes": true, shown by running <check script> and printing the audit table, while <constraints>. Use only <allowed sources, tools, folders>. Between laps pick the riskiest unproven requirement. If blocked for three laps on one condition, print the attempted paths, the evidence, the blocker and the exact input needed, then stop. Or stop after <N> turns.
```

## 3. State: plan file, requirements file, progress, git

Create `<task-folder>/` (a folder named for the task, not a cache or build folder) with: [CC-harness] [CC-pbp]

- `PLAN.md` from T1: Glance (8 lines), Purpose, Goal contract, Progress (the only checklist), Surprises, Decision Log, Outcomes, Context and Orientation, Source ledger, Plan of Work, Validation and Acceptance, Budget, Gates, Open questions, Revision notes. A stranger with no memory can restart from only this file.
- `requirements.json` from T7: one row per requirement with `passes`. Edit only `passes` and `evidence`. Anthropic found JSON state is less likely to be overwritten than Markdown. [CC-harness]
- `progress.md`: freeform notes for the next window. Structured data goes in JSON, general progress in text. [CC-pbp]
- `run-log.tsv` (T4), append only.
- `check.sh`: a rerunnable script that prints PASS or FAIL per requirement and the count of work it did. [CC-harness]

Commit to git at the end of each milestone with a descriptive message. Git is the checkpoint log. [CC-pbp] [CC-harness]

First window versus later windows: the first window builds the framework (contract, requirements, `check.sh`, source ledger skeleton). Later windows pick one requirement, make incremental progress, and leave structured updates. [CC-pbp] [CC-harness] Each later window starts by reading `progress.md`, `git log`, and `requirements.json`, picking the highest-priority requirement not yet passing, and running the basic check before new work. [CC-harness] Work on one requirement at a time. [CC-harness]

Do not declare done because progress is visible. A later window that looks around and sees progress tends to declare the job finished; the audit decides. [CC-harness]

## 4. The lap

1. Classify the last lap: progress (changed state or produced evidence), verified wait (polled a live handle), or no progress (restated status, unexecuted plans). [CC-goal] A no-tool lap counts as no progress; Claude Code stops the loop after several turns with no tool use. [CC-goal]
2. Take the next concrete action from Progress.
3. Run the check. Keep or revert. One change, one measurement when optimizing a number.
4. Append one row to `run-log.tsv`; update Progress and `requirements.json`.
5. End the lap with a short receipt: requirement ids touched, check output, next action. Text that only promises the next step is an early stop; take the step. [CC-opus]

`/loop` repeats a prompt on a timer while the session stays open and ends after 30 days; it is a monitor, not the completion loop. [CC-sched]

If a subagent or background command is still running when the turn ends, `/goal` skips evaluation for that turn and checks in after 30 minutes. Poll or wait on the live handle, then continue. [CC-goal] [CC-opus]

## 5. Exhaustive read

Read each source in full, then reread against a claim list.

- Pass 1: read to the end. Fill the Source ledger (T2): location, retrieved date with time zone, size, read in full (yes, partial, no). A partial source cannot be cited as read.
- Pass 2: write the claim list (id, source, exact quote, qualifier). Reread each source with one job: does this claim hold in this wording and version. Mark CONFIRMED, CORRECTED, UNSUPPORTED. Run a script that tests each quote against the saved raw text. A quote that fails is wrong.
- Reread sources only at: a new task, after compaction or handoff, when evidence contradicts the plan, before a consequential action, before completion.
- Null results are findings: "No X found in: <places checked and what each returned>".

Read the cited sources yourself in the main thread; the quote check needs the raw text. Delegate only large mechanical reads, and ask each subagent for a short summary plus a report file. Running out of context is rarely the problem on current models, and a fresh subagent first has to gather the context you already hold. [CC-bp] [CC-ctxeng]

## 6. Autonomy and stopping

Claude Code's own guidance is to give a check, not to add "keep going" lines. Current models usually carry on through an agreed task, and lines like "loop until done, don't be lazy" are more likely to cause over-work. [CC-bp] So this skill does not say "don't stop". It gives a check and names the stops that are real.

- **Real stops:** nothing can move without the user, or the thing blocking is deliberately protected: a file marked off-limits, withheld access, a safety guardrail. Leave it alone, say plainly what you found, and look for another safe path. [CC-fable] [CC-opus]
- **Not real stops:** a timeout, a flaky tool, listing what is left, offering to continue. Wait and retry, fix the request, use another tool or source. [CC-fable]
- **Plateau is not a blocker.** Change approach. After two failures sharing a premise, write the premise down and test it.
- **Blocked write-up:** attempted paths, evidence, the blocker, the exact next input needed. Then stop. After a resume, count blocked laps again from one.
- **Loop limits:** after two or three automatic continuations on the same task with no change, end the run so a person can review it. [CC-opus] The Stop hook override fires after eight blocks in a row with no tool call between them. [CC-hooks] `/goal` pauses after three automatic retries on errors. [CC-goal]
- **Gates:** write them as scoped asks, "ask for approval before deleting files", not "never delete files". The model treats "never" as absolute and then holds back routine work. [CC-fable] Where the line matters, enforce it with a deny rule or a PreToolUse hook; CLAUDE.md and skills are context, not enforcement. [CC-mem] [CC-bp]
- **Remove stale stopping rules.** A line like "stop and review at the first error" blocks unattended work. Narrow or delete the ones you do not need. [CC-fable]

Model-specific notes:

| Model | What the vendor says | What to do |
|---|---|---|
| Claude Fable 5.2 | Stops early at low and medium effort; delegates readily; token budgets shown to it change spend; "never" is read as absolute. [CC-fable] | Start at high for long unattended runs; at low or medium add the vendor's "finish the whole task" text; do not show a token budget; state when delegation is worth it. [CC-fable] |
| Claude Opus 5.5 | Strong on multi-hour runs with subagents; a text-only end of turn is a report; responds to named early-stop kinds; responds to elapsed-time information. [CC-opus] | Start at medium; keep a checklist file; name the early stops to avoid; give a clock if the user set a time bound. [CC-opus] |

If effort is the lever, change effort before adding prompt text. [CC-opus] Keep your own confirmation step for risky or irreversible actions when you add "work through blockers" text. [CC-fable]

## 7. Completion audit (the only way to Done)

Print this in the transcript; the `/goal` evaluator reads the transcript, not your files. [CC-goal]

1. Restate the objective as deliverables from the contract. Keep the original scope.
2. Build the audit table (T3): one row per requirement, artifact, command, gate, and invariant.
3. For each row name the authoritative evidence and inspect the current state: file contents, command output, test results. Ask for the command and its output, or the screenshot. [CC-bp]
4. Verdict per row: PROVEN, NOT PROVEN, INCONCLUSIVE. Weak, indirect, or missing evidence is NOT PROVEN. A green check counts only after you confirm it covers the requirement.
5. Done only when every row is PROVEN. Then set every `passes` to true and report spend against each cap.

Independent check for consequential plans: run a fresh-context reviewer that never saw your reasoning. In Claude Code that is a subagent (`/code-review` for diffs) or the advisor tool, which consults a second, typically stronger model before declaring done. [CC-bp] [CC-adv] A fresh reviewer helps because it has not seen your reasoning; delegating the same task to a subagent does not improve the answer. [CC-bp] The reviewer reads the plan, run log and artifacts, re-runs the key checks, and reports what to distrust. It does not redo the work. End the final report with Attention: "reviewed by <model>", then flags or "No flags".

Label each claim MEASURED, DERIVED, ESTIMATE, or UNVERIFIED. Unknown never means zero or pass.

## 8. Subagents and parallelism

- One writer per mutable thing. Give parallel writers `isolation: worktree` in the subagent frontmatter, or separate worktrees. Agent teams do not isolate teammates, so partition files. [CC-sub] [CC-agents]
- Pin `model` in the subagent file or the brief (`haiku` for cheap read-only reads, `inherit` or a stronger tier for review). Set `maxTurns`. Use the three-layer nesting default as a ceiling, and prefer one layer. [CC-sub]
- Briefs stand alone because a subagent does not see your conversation: use T5. [CC-sub] [CC-skills]
- Subagents multiply token spend. Use them for verbose output, truly parallel work, and fresh review, and ask for short summaries back. [CC-bp] [CC-agents]
- A deterministic script beats fan-out. For scripted fan-out with cross-checks, a dynamic workflow runs many subagents and verifies their results. [CC-agents]
- You own every executor's output. Review it and write your own summary. A subagent report of PASS, ISSUES, or BLOCKED needs evidence. A missing report is a gap: respawn once, then record it.
- Auto memory of the main conversation is not loaded into subagents; the brief must carry what they need. [CC-mem]

## 9. Budget and caps

Track money, subscription usage, user hours, and tokens separately where reported. Mark UNKNOWN where not reported.

- Hard caps live in the harness, not the prompt: `--max-turns` and `--max-budget-usd` for `claude -p` runs (print mode only). `--max-budget-usd` checks a client-side estimate that can differ from the bill. [CC-cli] Put a turn clause in the `/goal` too. [CC-goal]
- Evaluation tokens for `/goal` are billed on top of main-turn spend. [CC-goal]
- Do not show the model a token budget on Fable 5.2: the number changes how much it spends. For a hard stop on Opus 5.5 keep your own timeout, since a stated budget is advisory. [CC-fable] [CC-opus]
- Order work by cost: read and offline analysis, one cheap live check, a narrow subset, then the full run. Write the decision and the noise floor before spending.
- At a cap: stop starting substantive work, summarize, leave one next step. A spent budget never means done.

Unattended run checklist: what done looks like, how it checks itself, what it may touch (permission rules, `dontAsk`, sandbox, worktree, the one branch it may push to), what stops it, and who signs off. [CC-bp] A goal does not change the permission mode; run `/goal` in auto mode for unattended turns, and use `--permission-prompts none` for scheduled print runs. [CC-goal] [CC-head]

## 10. Context hygiene in Claude Code

- Keep this skill's key rules at the top; skill bodies are re-attached after compaction at up to 5,000 tokens each and 25,000 total, oldest dropped first. [CC-ctx] [CC-skills]
- A skill body stays in the conversation and is not re-read later, so write standing instructions, not one-time steps. [CC-skills]
- Project-root CLAUDE.md and the plan Claude wrote in plan mode are re-injected from disk. Add one CLAUDE.md line pointing at the plan folder, under 200 lines total. [CC-ctx] [CC-mem]
- A SessionStart hook with the `compact` matcher can print "read PLAN.md and requirements.json" into the compacted context. Hook output added earlier is summarized away. [CC-ctx]
- Before a long new task run `/compact focus on <the goal and the next requirement>`. Run `/clear` between unrelated tasks. [CC-ctx]
- After a window clears, a fresh window that reads files often beats compaction on the latest models. [CC-pbp]
- Background commands and background subagents keep running through compaction. Record their handles in Progress. [CC-ctx]
- Do not stop a task early from token-budget worry; context is compacted automatically. [CC-pbp]

## 11. Answering status from the plan

Reread Glance, Progress, and the Budget ledger; recheck fast-changing facts against live state. Reply in this order, short: what waits on the user (each as a decision with your recommendation, or "nothing"); milestones against the goal and dates; budget burn with labels; top risk or next move. Never answer with a list of open items. If there is no plan file, say so and build one first. A final report must make sense to a reader who saw none of your tool calls: write for an intelligent, low-context reader. [CC-fable]

## 12. Close-out

- Outcomes and Retrospective: compare to the original Purpose.
- Report outcome first: what changed with paths, the check and its result, every small change (a closing summary tends to omit small changes, so review the diff against it), what was not done and why, decisions the user must make, spend against caps, then Attention. [CC-fable]
- Learn: propose skill edits only for findings that will still hold in six months. If a script or hook can enforce a lesson, add it as a check, not as more prose. [CC-bp] Wait for the user's approval before editing any skill.

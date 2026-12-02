---
name: exhaustive-execplan-long-run
description: Use for any task that will take more than one working session or produce more than one verified artifact, and for status requests about ongoing work. Writes the goal as a contract (outcome, verification, constraints, stop rule), keeps one living plan file as the state a fresh session can restart from, reads each source in full and rereads it against a claim list, continues authorized reversible work without asking, and finishes only after a requirement-by-requirement completion audit. Works with Codex /goal, codex exec, subagents and compaction.
---

# Exhaustive long-run work (Codex variant)

Install at `.agents/skills/exhaustive-execplan-long-run/SKILL.md` in the repository, or `$HOME/.agents/skills/exhaustive-execplan-long-run/SKILL.md` for all repositories. [CX-skills] Put `references/TEMPLATES.md` beside it (templates T1 to T6). Add the AGENTS.md section from `AGENTS-SNIPPET.md`. Tags in brackets name sources in `SOURCES.md`; `DIFF.md` says what changed from the host-neutral base.

This skill is thin on purpose. In Codex the runtime already injects a completion audit and a blocked audit into every `/goal` continuation turn, and the system prompt already tells the model to take end-to-end ownership, to avoid inventing blockers, and to put the user's instruction above any skill. [CX-goal] [CX-sys] The skill adds what the runtime does not: the contract, the plan file, the exhaustive read, the evidence labels, and the judge. Where this skill and the user's instruction disagree, the user's instruction wins. [CX-sys]

## 1. When to use it

Use it when work will not finish in one lap, needs more than one verified artifact, spends money or shared state, or when asked "where are we". Do not use it for a one-line edit, a simple question, or a goal whose finish line is vague. [CX-goalcb] For a vague finish line, run `/plan` first and turn the interview into a goal with measurable criteria. [CX-lrw] Several unrelated tasks become several plans. Creating the plan folder is always allowed. If asked for "a plan", the plan file is the deliverable. Never end with only a plan unless a plan was asked for. [CX-cb]

## 2. The goal contract

Write six parts before the first lap: Outcome (the result, not the activity), Verification surface (something other than your own say-so), Constraints, Boundaries, Iteration policy, Blocked stop condition. [CX-lrw] One objective, one stop rule. In Codex the goal text becomes both the first prompt and the completion criteria, so write it to be audited. [CX-lrw] A goal is persisted thread state, not project instructions, so keep the full contract in the plan file too. [CX-goalcb] A goal persists across turns, and ending a turn does not shrink the objective to what fits now. [CX-goal] Use `GOAL-PROMPT.md` as the text to paste after `/goal`. Starting a goal grants no wider access: same sandbox and approval policy, and it pauses when it needs a decision. [CX-lrw]

## 3. The plan file

One file, `<task-folder>/PLAN.md`, from T1, in a folder named for the task. Sections: Glance (8 lines), Purpose, Goal contract, Progress (the only checklist), Surprises, Decision Log, Outcomes, Context and Orientation, Source ledger, Plan of Work, Validation and Acceptance, Budget, Gates, Run log pointer, Open questions, Revision notes. A fresh session with only this file must be able to name the next action. [CX-plans]

- AGENTS.md carries one pointer to the plan, because the plan is repository guidance for later sessions and AGENTS.md is read before any work. [CX-agentsmd] [CX-plans] Keep the pointer short: the combined AGENTS.md chain stops at 32 KiB by default. [CX-agentsmd]
- Do not rely on memories for rules that must always apply; keep them in AGENTS.md or checked-in files. [CX-mem]
- The plan file is the notes tool. Codex's own notes and history tools for context-spanning tasks are disabled by default for this model, so keep the goal, decisions, progress, learnings and next steps in the plan. [CX-tb]
- When the plan and the `/goal` status disagree, the plan file's Progress wins for state, and the goal status wins only for the runtime's own accounting.

## 4. The lap

1. Classify the last lap. Progress changes state, completes work, or yields evidence that changes the next action. Status restatements and unexecuted plans are no progress. [CX-goal]
2. Take the next concrete action from Progress. If a continuation turn makes no tool call, Codex suppresses the next automatic continuation, so a lap with no action ends the loop. [CX-goalcb]
3. Run the check; keep or revert.
4. Append a run-log row; update Progress.
5. Before finishing a lap, reconcile every stated intention, TODO, and plan item: done, blocked with a reason, or cancelled with a reason. [CX-cb]

Avoid excessive looping: if you are re-reading or re-editing the same files without clear progress, change approach. [CX-cb]

## 5. Exhaustive read

Read each source in full, then reread it against a claim list.

- Pass 1: read to the end. Fill the Source ledger (T2) with location, retrieved date with time zone, size, read in full (yes, partial, no). A partial source cannot be cited as read.
- Pass 2: write the claim list (id, source, exact quote, qualifier). Reread each source with one job: does the claim hold in this wording and version. Mark CONFIRMED, CORRECTED, UNSUPPORTED. Run a script that checks every quote against the saved raw text.
- Reread sources only at: a new task, after compaction or handoff, when evidence contradicts the plan, before a consequential action, before completion.
- Null results are findings: "No X found in: <places checked>".
- Read-heavy work parallelizes well: use subagents for exploration, tests, triage, and summarization, and have each return a summary instead of raw output. [CX-sub]

## 6. Autonomy, gates, and stopping

- Continue authorized, in-scope reversible work: check progress, diagnose, retry safely, fix recoverable failures. Do not stop at an intermediate result or an unchanged state. [CX-sys]
- Make reasonable, reversible assumptions, and say what you assumed. Stop to ask only for a significant scope change, a concrete block, a decision only the user can make, or an irreversible or destructive action. [CX-gpt62]
- Do not invent requirements, rules or policies that delay work. A precaution you chose, an example you followed, or a rule from an earlier task is not mandatory unless the user's instructions, an applicable policy, or a real technical dependency requires it. [CX-sys]
- Complete everything already authorized before asking for permission as a final step. If you do stop for confirmation, say why you need it (a SKILL.md, AGENTS.md, memory, an approval review) and what exactly you need. [CX-sys]
- Gates that this skill adds are only the user's own list plus the usual few: sending messages to others without explicit authorization, spending beyond a given cap, destructive or irreversible actions. [CX-sys] A gate stops that line of work while the rest continues. Draft the thing that needs approval and stop before the irreversible step.
- Blocked: the runtime rule is three consecutive goal turns on the same blocking condition. Do not call a goal blocked for hard, slow, uncertain, or incomplete work. [CX-goal] A blocked write-up lists attempted paths, evidence, the blocker, and the exact next input. A plateau is not a blocker: change approach.
- Pause only when the user asks for a pause. [CX-goal]
- Commentary updates: on GPT-6.2 send short progress notes in the commentary channel, never questions to the user in commentary. [CX-sys] On GPT-5.x-era Codex models do not prompt for preambles or upfront plans; that can make the model stop before the rollout is done. [CX-cb]
- Final answer: self-contained, naming any flaws in your work and any decisions you made without explicit guidance. Disclosure in commentary alone is not enough. [CX-sys] [CX-gpt62]

## 7. Completion audit

Under `/goal`, the injected audit applies. Mirror it so the plan holds the evidence: [CX-goal]

1. Restate the objective as deliverables from the contract; keep the original scope.
2. Build the audit table (T3): one row per requirement, artifact, command, gate, and invariant.
3. Name authoritative evidence for each row and inspect the current state.
4. Verdict: PROVEN, NOT PROVEN, INCONCLUSIVE. Tests, manifests, verifiers and green checks are evidence only after you confirm they cover the requirement. [CX-goal]
5. Uncertain or indirect evidence is NOT PROVEN. The audit must prove completion, not merely fail to find obvious remaining work. [CX-goal]
6. Only when every row is PROVEN call `update_goal` to mark complete, and report spend against each cap.

Outside `/goal` (plain turns and `codex exec`) do the same audit yourself, and check each deliverable against the user's intended goal, outcome, and format. [CX-sys] For a hard audit, raise reasoning effort: higher effort helps the model persist through final checks on complex or long tasks. [CX-gpt62]

Independent check for consequential plans: define a read-only judge as a custom agent (`judge.toml` in this folder, installed under `.codex/agents/`). [CX-sub] It reads the plan, run log and artifacts, re-runs key checks, and reports what to distrust. Label each claim MEASURED, DERIVED, ESTIMATE, or UNVERIFIED.

## 8. Effort, model, and cost

- Start at medium reasoning effort. Use high or xhigh for the hardest tasks and for the audit. [CX-gpt62] [CX-cb]
- Do not change model or effort settings mid-conversation unless needed: on GPT-6.2 a prefix edit drops reasoning items and breaks cache eligibility. [CX-gpt62]
- Subagents inherit the parent's model and effort and its sandbox. With GPT-6.2 Astra or Sol as parent, start them on the same model and effort. [CX-sub]
- Subagent runs use more tokens than a single-agent run. Use them for read-heavy parallel work; be careful with write-heavy parallel work. [CX-sub]
- Budget: use the cap the user gave or "no cap given". A goal token budget exists in config (`goals.max_goal_token_budget`) and when hit, stop starting substantive work, summarize, and leave one next step; do not mark done. [CX-cfg] [CX-goalbl] Track money, subscription usage, user hours, and tokens separately; UNKNOWN where not reported.

## 9. Delegation, parallel work, and isolation

- One writer per mutable thing. Run parallel chats on separate worktrees and never let two chats change the same files. [CX-lrw] [CX-sub]
- Briefs stand alone (T5): goal, scope, fences, how to verify, model and effort, report format. A good brief says how to divide the work, whether to wait for all agents, and what summary to return. [CX-sub]
- Custom agent files define `name`, `description`, and `developer_instructions`; sandbox and approval settings in them do not override the parent. [CX-sub]
- In non-interactive flows an action that needs new approval fails and the error returns to the parent. Plan for that and keep the work inside the granted sandbox. [CX-sub]

## 10. Compaction, sessions, and headless runs

- Compaction runs automatically; tune with `model_auto_compact_token_limit` if needed. [CX-cfg] After compaction, reload PLAN.md and the Decision Log. A SessionStart hook with source `compact` runs before the next model request and can inject that reminder. [CX-hooks]
- A Stop hook can run a validation check when a turn stops. A blocking reason goes to stderr with exit code 2. [CX-hooks]
- `codex exec` runs read-only by default; set the least permissions the workflow needs. It prints only the final message to stdout. Continue a run with `codex exec resume`. [CX-exec]
- Wait or monitor loops: sleep between checks, generally 60 seconds, and poll a live handle. [CX-sys]

## 11. Status and close-out

Status: reread Glance, Progress and Budget; recheck fast-changing facts live. Reply in order: what waits on the user (decision plus recommendation, or "nothing"); milestones against the goal; budget burn with labels; top risk or next move. Never answer with a list of open items. If there is no plan file, say so and build one.

Close-out: Outcomes and Retrospective against the original Purpose. Report outcome first: what changed with paths, the check and its result, what was not done and why, decisions for the user, spend against caps. Propose skill edits only for findings that will hold in six months, and wait for approval before editing any skill.

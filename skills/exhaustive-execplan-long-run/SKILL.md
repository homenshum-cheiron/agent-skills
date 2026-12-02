---
name: exhaustive-execplan-long-run
description: "Use when a long task will not finish in one lap, spends money or shared state, or the owner asks where the work stands: write a goal contract, keep one living plan file, read sources in full then reread them against a claim list, and treat nothing as done until a completion audit proves it."
---

# Exhaustive ExecPlan for long-running work

This skill makes long work finish, and makes it checkable. It fixes the goal in a contract, keeps one living plan file as the only source of state, and refuses to call anything done without evidence.

Read [the rules](references/RULES.md) first. Copy [the skeleton](references/TEMPLATES.md). Source tags point at [SOURCES.md](references/SOURCES.md). See [host notes](references/HOST-NOTES.md) and the hypothetical [worked example](examples/worked.md). A general specification-and-milestones skill, if present, still applies. Variants for Claude Code, Codex, and the Grok Build CLI are in [references/hosts/README.md](references/hosts/README.md).

## When to use it

Use it when the work will not finish in one lap, needs more than one verified artifact, spends money or shared state, or when the owner asks where already-running work stands. Skip it for a one-line edit or a single-answer question. Split unrelated work into separate plans. Creating the plan file is always allowed. Do not invent a cap the owner did not set; record the cap they gave, or write "no cap given".

## The loop

1. **Frame.** Write the goal contract. If the finish line is vague, sharpen it first.
2. **Read.** Run the exhaustive read and fill the Source ledger.
3. **Plan.** Write milestones, each with a check that can fail.
4. **Lap.** Classify the last lap, take the next action from Progress, check it, keep or revert, log one row, and update the plan.
5. **Audit.** When every milestone looks done, run the completion audit.
6. **Close.** Write Outcomes and Retrospective, report, and propose skill edits.

A lap ends only when Progress, the log, and the ledgers match what is now true.

## Goal contract and plan file

A goal is a contract, not a topic. Write all six parts before the first lap: Outcome, Verification surface, Constraints, Boundaries, Iteration policy, and Blocked stop condition. The objective does not shrink to fit the lap. Changing the goal is a Decision Log row plus the owner's OK.

Keep one plan file in a folder named for the task. A reader with no memory must be able to continue from it. Required sections are in the rules and the skeleton. Glance is eight lines at most; every owner reply comes from there. Purpose first. Accept behavior, not internals. Riskiest unknown first.

## Exhaustive read and reread

If it is not in context, read the whole source, then reread it for accuracy.

- **Pass 0.** Lock the window, the topic, and where you will look. Never quietly turn "all" into "recent N".
- **Pass 1.** Read each source to the end, save the raw text, and quote exactly. A source not read in full is PARTIAL or NOT READ and may not be cited as if read. A null search is a finding: write what was checked, never "it does not exist".
- **Pass 2.** Build a claim list, reread each source, and mark every claim CONFIRMED, CORRECTED, or UNSUPPORTED. Chase every unknown. Where two sources disagree, show both and record the choice in the Decision Log.

Reread sources after a new task, compaction or handoff, contradicting evidence, a consequential action, or completion. Between events, reuse unchanged sources and keep a version or hash.

## Autonomy, proof, budget, and status

Reversible work proceeds without asking. Irreversible or externally visible actions need the owner: sending or posting, ticket writes, spending beyond an approved cap, merges, undrafting, deletes, force-pushes, shared or production settings, and new accounts. A plan never grants permission. While a gate waits, keep unblocked milestones moving.

Classify each prior lap as progress, a verified wait on a live handle, or no progress. A plan-only lap is no progress. Mark the goal blocked only when the same blocker has repeated for at least three consecutive laps, never because the work is hard, slow, or would benefit from clarification. Reaching a cap is not completion.

Each milestone ends in a check written before the work. Prefer a rerunnable script. Verify the real artifact, not a proxy. One change, one measurement, keep or revert. Treat completion as unproven until every audit row is PROVEN on current state. INCONCLUSIVE is not a pass. For consequential plans, a fresh executor on a different model family judges the evidence. Label every claim MEASURED, DERIVED, ESTIMATE, or UNVERIFIED. `unknown` never means zero or pass.

Track money, subscription usage, and owner hours separately, plus tokens where the host reports them. Subscription usage is never called free. Use the owner's caps, or write "no cap given" and keep to free and reversible work. Order work cheapest first. Write the decision before you spend.

When the owner asks for status, reread Glance, Progress, and the Budget ledger. Reply short, in this order: what waits on the owner (or "nothing"); milestones against the goal and dates; budget burn with labels; top risk or next move, one line. Never answer with a pile of open tickets. Report outcome first, then checks, decisions, and spend against caps. End with Attention. Propose skill edits and wait for approval before changing a skill.

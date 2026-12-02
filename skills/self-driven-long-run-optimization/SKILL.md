---
name: self-driven-long-run-optimization
description: "Use when a long task must decide whether a change (a model swap or addition, a prompt, a tool, a cost cut) is worth adopting: write one restartable plan file with a premise check, version stamp, free-first rung ladder with dollar caps and gates, and a keep or revert rule, then work it milestone by milestone."
---

# Self-driven long-run optimization

An optimization run ends in a decision (Build, Keep, Revert, Skip or Park), not a deliverable. Evidence costs money and goes stale when the system changes. So write one plan file, keep it current, and spend in the cheapest order. If the `spec-writing-and-milestones` skill is available, its general rules for skeletons, novice readers and decision logs apply here too.

## Start

1. Copy [the template](references/TEMPLATE.md) to `self_driven_long_run_optimization_for_{topic}.md`. Read [the rules](references/OPTIMIZATION-PLANS.md) first; they say what each section must hold.
2. If the system, data or prior decisions are not in context, plan an exhaustive reading session before writing. Fill the skeleton as you research.
3. Write for a reader with no memory and no context: define every term, name files in full, and state every assumption. A new agent must be able to restart from only this file.

## What the plan must contain

- **Premise check first.** Real volume per year (base and high, never invented), dollar change against the trusted baseline, risk direction (does the saving come from a component that is wrong more often?), harm in real units, significance, coverage, verdict. If the arithmetic is small, say so and rank the plan low.
- **Version stamp and baseline.** Commit, prompts, skills, tools, exact model IDs, grader, case list, price date. Compare only inside the same stamp. When any stamped item changes, mark earlier results stale and rerun the baseline first.
- **Research and predictions before any test.** Official docs, model cards, issue trackers, forums, papers; label each claim and count independent reports. Write predictions per measure (direction, mechanism, confidence), then score them.
- **Rung ladder.** Rung 0 free gates and offline analysis; rung 1 about one dollar of calibration; rung 2 a narrow replay screen; rung 3 targeted whole cases with repeats and a noise measurement; rung 4 a full evaluation only with a written decision value and 80 percent power. Each rung has an estimate, a hard cap, kill thresholds written before the run, a stop rule and a human gate. A prototype is a rung, never uncapped.
- **Identity classes for a swap.** Give each compared behavior one class (E exact, S same sequence, I invariant within a margin, A allowed to differ) before running. Never compare a bare model with a harness-wrapped one.
- **Grader calibration, signals, keep rule.** Pin and calibrate the judge. Each change names a fire signal (it ran) and an outcome signal it cannot force. A net change inside the flip floor is noise. Ties and losses revert.
- **Components, SLAs, failure IDs.** Attribute each failure to the first broken contract.
- **Budget ledger.** Paid per-token spend and subscription usage are separate, and subscription usage is never "free". Read cost from tracing and reconcile with the bill.
- **Phase-timing table** with an Unexplained gap row for any speed claim. A vendor speed figure is not evidence.
- **What we will not test, and why.**

## How to run it

Proceed milestone to milestone without asking what to do next. At every stopping point, update Progress (split done and remaining, add the next step), Surprises, and the Decision Log, and commit the plan file to a working branch. Every Decision Log entry carries its evidence and who authorized it. Correct wrong numbers in place, with a log entry naming old and new values.

## Autonomy boundary

Without asking: reading, research, free gates, offline analysis, editing the plan, drafting reports, running a rung already approved up to its cap. Stop that line and wait for the owner at: paid runs above an approved cap or on an unapproved rung, external sends, merges or marking a draft ready, deletes, force-pushes, changes to shared or production config, to gold data or the grader, and use of a new account. While a gate waits, keep doing every unblocked milestone. Record the pending gate in Progress as one question with a recommendation. A skill or a plan never grants permission to spend.

## Done

The plan holds a verdict with the numbers that decided it, predictions scored, spend against caps, and (for Park) the trigger that reopens it. See [a hypothetical worked example](examples/worked.md); it uses invented numbers and is not evidence about any real model.

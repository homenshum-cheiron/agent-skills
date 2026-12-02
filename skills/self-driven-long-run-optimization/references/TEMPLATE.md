# Decide whether {change} should {be adopted / replace / join} {baseline} for {workload}

<!-- How to use: copy this file to self_driven_long_run_optimization_for_{topic}.md. Replace every {placeholder} and every instruction paragraph (the italic text under each heading) with real content. Keep every heading. The finished file must contain no italic instructions and no unresolved placeholders, except values explicitly marked "not verified" or "unknown". Follow OPTIMIZATION-PLANS.md; the finished plan is one file and must be restartable from only that file. -->

This optimization plan is a living document. The sections Progress, Surprises and Discoveries, Decision Log, and Outcomes and Retrospective must be kept up to date as work proceeds. It is maintained in accordance with {repo-relative path to OPTIMIZATION-PLANS.md}. Status line: {one sentence: current verdict or "undecided", current rung, pending human gate, date and time zone}.

## Purpose and Big Picture

*Write two to four sentences of business outcome: what gets cheaper, faster or more accurate, for whom, and what someone can do afterwards that they could not do before. Then write the Premise Check in prose with real numbers: (1) real run volume per year at a base and a high scenario, never invented; if unknown, write "unknown" and say which measurement fixes it; (2) the dollar change against the trusted baseline at both volumes; (3) the risk direction, meaning whether any saving comes from dropping checks or from a component that is wrong more often; (4) the expected harm in real units, such as wrong outputs per year per accuracy point and how many would be confident-wrong; (5) the significance you will require; (6) the coverage, meaning what this evidence will not measure; (7) the verdict on whether the work is worth doing at today's volume. Say how a reader can see the outcome working: which report, which number, from which stored run.*

## Version Stamp and Baseline

*Give a table with one row per stamped item: source commit, prompts, skills, tool definitions, exact model identifiers, grader or judge version, case list, price list with lookup date, and date measured. For each, give the value or "not verified" with last known value and date. State where the baseline data lives, how it was measured, and the rule: results compare only inside the same stamp; if any stamped item changes, mark earlier results stale, rerun the baseline first, and log it in the Decision Log.*

## Context and Orientation

*Describe the system as if the reader knows nothing: the pipeline in one paragraph, the components that matter, where traces and cost records live, which accounts and credentials are involved (names only, never secrets), where stored cases live, and the key files by full path. Define every term of art at first use. Do not refer to other plans; copy in what you rely on.*

## Progress

*A checklist, the only checklist allowed. Each entry has a timestamp with its time zone and states done or remaining. Split partly finished work into done and remaining. Include the pending human gate as its own unchecked entry, with the exact question and your recommendation. Add or split entries at every stopping point to state progress and the next step.*

- [ ] {timestamp, zone} {first milestone step}

## Surprises and Discoveries

*List unexpected behaviors, corrections to earlier numbers and traps. Format: Observation, then Evidence (a number, link, path or quotation). Corrections also get a Decision Log entry.*

## Decision Log

*One entry per decision, newest last, never edited after the fact; supersede with a new entry. Format: Decision; Evidence; Rationale; Alternatives rejected; Date, author, authorized by. A reader must be able to tell exactly why every change to the plan was made.*

## Outcomes and Retrospective

*At each milestone and at the end: what was achieved against the Purpose, the verdict (Build, Keep, Revert, Skip or Park), what remains, which predictions hit or missed, and what the next plan should do differently. For Park, name the trigger that reopens it. For Skip, name the evidence that would change the verdict.*

## Research Record and Predictions

*Plan an exhaustive reading session and record it: official pages (model card, migration guide, prompting guide, per-endpoint feature table, pricing, lifecycle), field reports (SDK and gateway issue trackers, forums, social posts), and papers. Label each claim official, paper, issue or anecdote, with the count of independent reports. Fill a candidate card. Then, before any test, write predictions per graded measure: direction and size, mechanism, component, confidence, and which stored cases should show it. Score them hit or miss afterwards. Question both outcomes.*

## Identity Classes

*Required for a model, provider or tool swap; otherwise write "not applicable" and why. Give each compared behavior exactly one class before any run: E exact, S same sequence, I invariant (live choices compared as rates over repeats within a stated margin), A allowed to differ (recorded, never gated). Unclassified defaults to E; downgrading needs a one-line reason. State that bare and harness-wrapped arms are never compared with each other, and name any missing arm and the cheapest rung that fills it.*

## Rung Ladder

*A table, one row per rung: rung number, what it tests, estimate, hard cap, pass and kill thresholds written before the run, stop rule, human gate, and status. Standard rungs: 0 free gates, research and offline analysis; 1 about one dollar calibration of tracing and cost; 2 narrow screen by single-step replay; 3 targeted whole-case runs with repeats and a noise measurement; 4 full evaluation, only with decision value written and at least 80 percent power on the gap that matters. Label each prototype or spike with the rung it belongs to. State the hard total cap.*

## Grader and Judge Calibration

*Name the grader or judge and pin its version. State how it was or will be calibrated (labeled examples backed by stored evidence, never gold answers; required agreement and coverage), what makes the calibration stale, and that a judge verdict alone is never evidence. State that a failed judgment stays unscored, not zero.*

## Signals, Keep or Revert Rule, and Noise Guard

*For each change write the fire signal (proves it took effect; zero means it did not run) and an outcome signal it cannot force. Write the keep rule before the run, the revert rule (ties and losses revert), the noise floor (share of baseline rows that flip between identical runs, measured or marked unknown), and the held-out set rule for shared components.*

## Components, SLAs and Failure Modes

*A table: component, service-level target in measurable terms, baseline value, owner, failure-mode IDs. Give each failure mode a stable ID. Attribute each failed row to the first broken contract, one line per row: case, measure failed, failure-mode ID, evidence link, observed or inferred.*

## Budget Ledger

*A table: rung, estimate, hard cap, approved by and when, account, spent, remaining. Mark each line paid (per-token charges) or subscription usage (never called free). State the hard total cap, the stop rules (cap, first infrastructure failure, tracked versus billed spend off by more than 20 percent), and where cost is read from.*

## Phase-Timing Table

*Required for any speed claim; otherwise write "no speed claim" and why. A table of measured phases for at least two concrete runs, with sub-steps, tokens, tool calls, cost, accuracy on the same run, and a measured or estimated mark; include an Unexplained gap row and a totals row compared with user-perceived time. A vendor's speed figure is not evidence.*

## Autonomy Boundary

*State exactly what the agent does without asking (research, free gates, offline analysis, approved rungs up to cap, plan edits, commits to a working branch) and the hard gates where it stops that line of work and waits (paid runs above the approved cap, external sends, merges or un-drafting, deletes, force-pushes, production or gold or serving changes, new accounts). Say what continues while a gate waits, and who answers each gate.*

## Plan of Work

*Narrative milestones, each: a paragraph of goal, work, result and proof; its rung and cost; commands to run with working directories; and the acceptance expected. Each milestone must be independently verifiable. Do not abbreviate a milestone for brevity.*

## Concrete Steps

*Exact commands with working directories and short expected transcripts. Keep current as work proceeds.*

## Validation and Acceptance

*Pre-registered thresholds for every measure, written before the run and changed only through a Decision Log entry, each with the exact command or query that reproduces the number from stored evidence.*

## Idempotence and Recovery

*Which steps are safe to repeat; how to resume after a halfway failure; how outputs are named so reruns never overwrite evidence; how to roll back anything applied; how to leave the environment clean.*

## What We Will Not Test

*Each deliberately skipped test with its reason: too costly for the decision value, cannot change the verdict, blocked by a hard gate, or covered by a cheaper rung.*

## Artifacts and Notes

*Concise transcripts, diffs and numbers that prove each result, as indented blocks. No nested code fences.*

## Interfaces and Dependencies

*Exact names of libraries, gateways, accounts, endpoints and model identifiers to use, and why each.*

## Revision notes

*A dated line for each change to the plan, saying what changed and why, matching a Decision Log entry.*

# Optimization Plans (OPTIMIZATION-PLANS.md): how to write a self-driven long-run optimization plan

Version 1. This adapts the public Codex "ExecPlan" pattern (the PLANS.md living-document approach) to optimization runs; no text is copied. Use it whenever the work is "measure whether a change makes a system cheaper, faster or more accurate, and decide keep, revert, park or skip", for example swapping or adding a model, changing a prompt or a tool, or cutting cost. Each such plan lives in one file named `self_driven_long_run_optimization_for_{topic}.md`, built from TEMPLATE.md in this folder.

## What changed versus the Codex original (read this first; this table is not part of any plan)

| Section or rule | Status | What happened and why |
|---|---|---|
| Self-contained, novice reader, every term defined | KEPT | A restart from only the file must work. Optimization adds many terms (flip floor, rung, identity class), so the rule matters more. |
| Living document with Progress, Surprises and Discoveries, Decision Log, Outcomes and Retrospective | KEPT | Unchanged in purpose. |
| Milestones as a story, each independently verifiable | KEPT | Milestones now map onto the cost rungs, so a milestone is also a spending step. |
| Idempotence and recovery, observable acceptance | KEPT | Acceptance is now a pre-registered numeric threshold, not "it works". |
| Single md fence envelope, no nested fences, prose first | KEPT | Tables are allowed only in the named sections listed under Formatting, because rung ladders and ledgers are unreadable as prose. |
| Prototyping milestones | CHANGED | A prototype is now a rung: it has a dollar cap, a stop rule and a human gate. A prototype with no cap is not allowed. |
| Purpose / Big Picture | CHANGED | Becomes a business outcome plus a Premise Check (real volume, dollars against the trusted baseline, risk direction, harm in real units). A plan whose premise is small says so and ranks itself low. |
| "Do not prompt for next steps; proceed" | CHANGED | Kept for milestones, but bounded by a written Autonomy Boundary. Hard gates stop and wait. |
| Decision Log | CHANGED | Every entry must carry the evidence (a number, a link, a file path), not only a rationale. |
| Validation and Acceptance | CHANGED | Thresholds are written before the run. Results are compared only inside the same version stamp. |
| Version Stamp and Baseline | ADDED | A result goes stale when the pipeline changes. Rerun the baseline first. |
| Research Record and Predictions | ADDED | Research (official docs, model cards, field reports) and written predictions come before any paid test. |
| Rung Ladder | ADDED | Free gates, a cheap calibration, a narrow screen, targeted runs, and a full evaluation only with decision value and enough statistical power. |
| Identity classes E, S, I, A | ADDED | For a model swap, every compared behavior gets one class before any run. Never compare a bare model with a harness-wrapped one. |
| Grader and Judge Calibration; Signals; Keep or Revert Rule; Noise Guard | ADDED | Separates "the change ran" from "the change helped". |
| Components, SLAs and Failure-mode IDs | ADDED | Failures are attributed to the first broken contract, with a stable ID. |
| Budget Ledger | ADDED | Separates paid per-token spend from subscription usage; tracks every cap. |
| Phase-Timing Table | ADDED | Any speed claim needs a per-phase table with an "Unexplained gap" row. |
| What We Will Not Test | ADDED | Keeps the plan lean and records the reason for each skip. |
| Revision note at the bottom | KEPT | Plus a rule: the Decision Log gets an entry for the same change. |

## Purpose of this document

An optimization plan is a living specification that a stateless agent or a person can pick up cold and carry from "should we even try this?" to "keep, revert, park or skip, with proof", spending as little money and time as the evidence allows. The Codex ExecPlan rules were written for building a feature. An optimization run differs in four ways. The result is a decision, not a deliverable. Evidence costs money, so the order of tests matters. Evidence goes stale when the system changes. And the person who pays must stay in control while the agent keeps moving. Everything below serves those four differences.

## Non-negotiable requirements

Every plan must be fully self-contained: in its current form it holds all knowledge and instructions a novice needs, with every term of art defined in plain words at first use. Every plan is a living document, revised at every stopping point, and every revision keeps it self-contained. Every plan must be restartable from only that file: a new agent with no memory of prior work must be able to read it, see exactly what is done, what is next, what is approved to spend, and what is forbidden, and continue. Every plan must end in a demonstrable decision (Build, Keep, Revert, Skip or Park) backed by evidence written in the plan, not in a chat. Every number must be labeled as observed, calculated, judged or estimated, with its source and date. A number nobody checked this run is written "not verified" with its last known value and date.

## The autonomy boundary

The Codex rules say: do not prompt the user for next steps, proceed to the next milestone, keep all sections current, resolve ambiguities yourself, and commit often. Keep all of that. In an optimization run it has one limit, and the plan must state exactly where the limit sits in its Autonomy Boundary section.

Inside the boundary the agent proceeds without asking. That covers reading, research, free gates, offline analysis of stored data, writing and updating the plan, drafting reports, running any rung already approved up to its approved cap, and committing the plan file to a working branch.

At the boundary the agent stops that line of work and waits for the named human. Hard gates are: any paid run above the approved cap or any rung whose cap was not approved; any external send (message, email, comment, ticket); merges, un-drafting a review, and any change to shared or production configuration; deletes; force-pushes; changes to gold data, the grader, or serving config; spending against a new account or credential. Stopping a line of work is not stopping the plan: while one rung waits for approval, the agent continues every other unblocked milestone, and records the waiting gate in Progress with the exact question and a recommendation so the human can answer in one line. Do not end a turn with "what next?". End it with the state, the one pending gate if any, and the work that continues.

When a rule here and a human instruction collide, the human instruction wins, and the plan records the change in the Decision Log with the date and the words used.

## Formatting

A plan file contains only the plan and omits outer triple backticks. If a plan is pasted into chat, wrap it in one fenced block labeled md. Never nest triple-backtick fences inside; show commands and transcripts as indented blocks. Use # for the title and ## for sections, two newlines after every heading, and correct list syntax.

Write plain prose and prefer sentences. Checklists are allowed only in Progress. Tables are allowed only in these sections, where brevity would otherwise obscure meaning: Version Stamp and Baseline, Rung Ladder, Identity Classes, Components SLAs and Failure Modes, Budget Ledger, Phase-Timing Table, and the Decision Log index if you choose to keep one. All other sections stay prose. Name files with full repository-relative paths and show the working directory with every command.

## Section by section: what each section must hold

### Title and the living-document line

Use a short, action-oriented title that names the decision, such as "Decide whether model X should join or replace model Y". Immediately below it, say that the sections Progress, Surprises and Discoveries, Decision Log, and Outcomes and Retrospective must be kept current, and give the repository path of this rules file, noting that the plan is maintained in accordance with it.

### Purpose and Big Picture

Open with the business outcome in plain words: what gets cheaper, faster or more accurate, for whom, and what a person can do afterwards that they could not do before. Then include the Premise Check, which is mandatory and uses real numbers: the real run volume per year at a base and a high scenario (never an invented denominator); the dollar change against the trusted baseline at both volumes (for example $0.10 per run times 3,000 runs is $300 a year); the risk direction, meaning whether the saving comes from dropping checks or from a cheaper component that is wrong more often; the expected harm in real units (one accuracy point equals N wrong outputs a year, and how many of them are confident-wrong); the significance you will require; the coverage, meaning what the evidence will not measure; and a verdict. If the dollar or harm arithmetic is small at today's volume, say so and rank the plan low. Say how a reader will see the outcome working: which report, which number, from which stored run.

### Version Stamp and Baseline

Results go stale when the pipeline changes. Stamp every baseline and every result with the pipeline version: source commit, prompts, skills, tool definitions and descriptions, model identifiers (exact, not aliases), the grader or judge version, the case list, and the date. Put the stamp in a table. Before comparing anything, rerun or re-read the baseline on the same stamp. If any stamped item changes during the run, mark every earlier result stale, rerun the baseline first, and record the change in the Decision Log. Compare only against baselines of the same stamp. Say where the baseline data lives and how it was measured, and keep price lists with their lookup date. When a stamped item cannot be verified this run, write "not verified" next to its last known value and date.

### Context and Orientation

Describe the system as if the reader knows nothing: the pipeline in a paragraph, the components that matter, where the traces and cost records live, which accounts and credentials are involved (by name only, never the secret), and where the stored cases are. Name key files by full path. Define every term. Do not refer to other plans; copy in whatever you rely on.

### Research Record and Predictions

Before any test, plan a research session and write its results here. For a model or tool change, read the official pages (model card, migration guide, the model's own prompting guide, feature tables per endpoint, pricing and lifecycle) and the field reports (issue trackers of the SDKs, gateways and agent tools you use, developer forums, social posts, papers). Label each claim official, paper, issue or anecdote and count independent reports; a single anecdote counts only when it matches a mechanism in an official source. Record the candidate card. Then write predictions per graded measure before running anything: expected direction and size, the mechanism that causes it, the component it touches, your confidence, and which stored cases should show it. After tests, score each prediction hit or miss. Question both outcomes: if research says change, ask what evidence supports it, cheaper than what, and what it could break elsewhere; if research says do nothing, ask what that conclusion cannot see.

### Rung Ladder

This is the spine of the plan and replaces the Codex idea of a prototype with unbounded scope. Climb only as far as needed, and stop at the first rung that settles the decision. The standard rungs are listed below. Each rung in the plan states its cost estimate, its hard dollar cap, its pre-registered pass and kill thresholds, its stop rule, and its human gate. A rung never starts without the gate being recorded as approved in the Budget Ledger.

Rung 0 costs nothing. It holds the hard gates (availability and residency in every region the workload needs, request-format compatibility with your gateway and code, safety classifiers that can refuse legitimate work, price and lifecycle), desk research, written predictions, static audit of prompts and request builders against the candidate card, mining of existing traces (stop reasons, token-limit hits, refusals, tool-call errors, cache hit rate), local token counting, and a repricing of the stored token mix. A hard-gate failure ends the plan with Skip or Park.

Rung 1 is a calibration of about one dollar: a handful of real calls to confirm that your tracing records the fields you need (cache read and write tokens, reasoning tokens, first-token time, stop reason) and that the cost the tracing computes agrees with the provider's bill within 20 percent.

Rung 2 is a narrow screen: single-step replays of recorded decision points, with the conversation prefix held fixed, each sent once to the candidate and to the reference on identical inputs. It can kill an idea; it cannot prove one. It is for local decisions such as tool choice, structured output validity, refusals and citation use, not long-run robustness.

Rung 3 is targeted whole-case runs: only the cases the predictions point at, plus controls, with repeats, only the missing arm, and an explicit measurement of rerun noise. Rerun noise is the amount the same system's score moves between identical runs. A difference smaller than measured rerun noise does not count.

Rung 4 is a full evaluation. Run it only when all three hold: rungs 0 to 3 did not settle the question; you can write the decision value ("a gap of at least X points changes the choice and that is worth $Y a year"); and the evaluation is sized for at least 80 percent statistical power on gap X using measured rerun noise. State the case-runs per arm needed and the cost, and compare the cost with the yearly value. At small case counts a single-run evaluation misses even a ten-point gap most of the time, which is why the cheaper rungs come first.

Prototype milestones from the Codex rules map onto rungs. A toy implementation that validates feasibility belongs at Rung 0 or 1 if it is free or nearly free, and at Rung 2 or later if it spends. Say which rung a prototype is, name the pass and kill criteria, and describe how to promote or discard it.

### Identity Classes (required for any model, provider or tool swap)

Before any run, give every compared behavior exactly one identity class. E (exact) means byte-equal after normalization: tool names and valid argument structure on a fixed transcript, which tools are offered, error classes, ledger rows written, cache-breakpoint placement on the candidate's own request. S (same sequence) means the same ordered list of normalized events though payloads may differ. I (invariant) means a stated property holds on both arms though the mechanics differ: for live model output compare choice rates over repeats and require the candidate within the reference rate plus or minus a stated margin; citations match means the same source identifiers are cited for the same claims. A (allowed to differ) means recorded but never gated: token counts, cost, latency, first-token time, free-text wording. Anything not classified defaults to E, and downgrading needs a one-line reason. Never let an A field hide evidence for another row. Never compare a bare model on one side with a harness-wrapped model on the other; if an arm is missing, say so and name the cheapest rung that would fill it.

### Grader and Judge Calibration

Name the grader (or judge) and pin its version. A judge is itself a model and must be calibrated before it ranks anything: collect labeled examples backed by a stored row or trace (never the gold answers themselves), require a stated agreement and coverage, and mark the calibration stale whenever the judge, its prompt or the profile changes. A judge verdict alone is not evidence: read the stored output and the trace observation before ordering a fix. A judge that failed on a row leaves the row unscored, not scored zero. Keep observed, calculated, judged and estimated results separate in every table.

### Signals, Keep or Revert Rule, and Noise Guard

Every change names two signals before it runs. The fire signal is the stored field or log line that proves the change actually took effect; a count of zero means the change did not run and the score says nothing about it. The outcome signal is a measure the change cannot force by definition, such as verified answers, confident-wrong answers, or tokens per correct answer. Write the keep rule before the run: for example, keep only if the primary measure rises, no guarded measure falls, and tokens per correct answer do not double unless the net gain is beyond the noise floor. Ties and losses revert. Write the noise guard too: the flip floor is the share of baseline rows that change outcome between identical runs; a net change inside it is noise, not a gain or loss. Shared components additionally need a held-out set that is never mined. Do not start a second full evaluation while one run holds the budget or the machine.

### Components, SLAs and Failure Modes

List the components the change touches. For each give a service-level target in measurable terms (for example, valid tool-call structure at least 98 percent, cache hit rate within a stated margin of the reference, cost ratio no higher than a stated fraction of the reference), the baseline value, and the owner. Give each way a component can fail a stable failure-mode ID, and attribute each failed row to the first broken contract (the most upstream component whose output was wrong), never to the last component that touched it. One line per failed row: case, measure failed, failure-mode ID, evidence link, observed or inferred. If no ID fits, add one before writing the finding.

### Budget Ledger and the subscription distinction

Keep a ledger table: rung, estimate, hard cap, approved by whom and when, account used, spent so far, remaining. Distinguish paid runs (per-token charges on a provider account) from subscription usage (a flat plan that draws down an allowance with no per-token charge). Subscription usage is never described as free, and it does not need the same spend approval, but it still counts as work and still has a stop rule. Compute cost from the tracing system, not from a provider dashboard that may miss cache writes, and reconcile the two. Stop a paid run at its cap, at the first infrastructure failure, or when tracked and billed spend disagree by more than 20 percent. State a hard total cap for the whole plan.

### Phase-Timing Table

Any claim about speed needs a measured per-phase table on at least two concrete runs. Rows are phases in order (preparation, retrieval and tools, model call with first-token time separate from total, verification, writing, work after the user sees the answer), plus an explicit row named Unexplained gap for time between spans, plus a totals row compared with the time the user perceives. For each phase give sub-steps, tokens (input, cached, cache-write, output), tool calls, cost from tracing, accuracy on that same run, and a mark: measured with a link, or estimated. A speed or cost gain that changes the answer is a regression. A vendor's tokens-per-second claim is not evidence of end-to-end speed.

### Progress

A checklist, mandatory, with timestamps that state their time zone. Every stopping point is recorded, splitting partly finished work into done and remaining. Add or split entries at every stop to state progress and the next step affirmatively. Always list the pending human gate (question, recommendation) as its own entry.

### Surprises and Discoveries

Unexpected behaviors, corrections of earlier numbers, and traps, each with short evidence. Corrections of earlier claims go here and in the Decision Log.

### Decision Log

One entry per decision in this format: Decision; Evidence (the number, link, file path or quotation that supports it); Rationale; Alternatives rejected; Date, author and who authorized. The log must make it unambiguously clear why every change to the plan was made. Never edit an old entry; add a new one that supersedes it.

### Outcomes and Retrospective

At each milestone and at the end: what was achieved against the Purpose, the verdict, what remains, which predictions hit or missed, and what the next plan should do differently. If the result is Park, name the trigger that would reopen it. If Skip, say what evidence would change the verdict.

### Plan of Work, Milestones, Concrete Steps

Milestones are narrative: goal, work, result, proof. Introduce each with a paragraph naming its scope, what will exist after it, the commands to run, and the acceptance expected. Each milestone is independently verifiable and states its rung and its cost. Concrete Steps give exact commands, working directories and short expected transcripts, and are kept current as work proceeds.

### Validation and Acceptance

Acceptance is a set of pre-registered thresholds, written before the run and not changed after seeing data except through a logged decision. Phrase it as behavior a human can verify from stored evidence. State the exact command or query that reproduces each number.

### Idempotence and Recovery

Say which steps can be repeated safely. State how to resume after a failure halfway through a rung, how stored outputs are named so reruns do not overwrite earlier evidence, and how to roll back any change that was applied. Keep the environment clean afterwards.

### What We Will Not Test

A short, honest list of tests deliberately skipped, each with the reason (too costly for the decision value, cannot change the verdict, blocked by a hard gate, covered by a cheaper rung). This keeps the plan lean and stops later readers from repeating the debate.

### Artifacts and Notes, Interfaces and Dependencies

Keep concise transcripts, diffs and numbers that prove each result. Name the libraries, gateways, accounts and model identifiers with exact names, and say why each is used.

### Revision note

At the bottom, a dated note on every change to the plan saying what changed and why, matching an entry in the Decision Log.

## Rules for the agent that executes a plan

Read the whole plan before acting. Update Progress at every stop. Do not let a milestone's output exist only in chat; write it into the plan or an artifact the plan names. Commit the plan file frequently to a working branch. When two sections disagree, fix the plan and log why. When a number in the plan turns out wrong, correct it in place, add a Surprises entry, and add a Decision Log entry that names the old and new values.

Revision note, version 1: first version, adapted from the Codex ExecPlan rules to cover optimization runs (cost rungs, version stamps, calibration, autonomy boundary), because an optimization plan has to protect spend and evidence while the agent keeps working without prompting.

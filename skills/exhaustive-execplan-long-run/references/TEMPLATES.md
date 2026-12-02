# Templates

Copy these into the plan file or an executor brief. They belong with the rules in [RULES.md](RULES.md).


## 1 Plan skeleton

```text
# <Short, action-oriented title>

This plan is a living document. Progress, Surprises & Discoveries, Decision Log, and
Outcomes & Retrospective must be kept up to date. A reader with no memory of earlier
work can restart from only this file.

## Glance            (8 lines max; replies to the owner come from here)
Goal: ...
Now: <milestone> ... Next: ...
Budget burn: money $X of $cap (label) | subscription usage X% (label) | owner hours X
Waits on owner: <one question + recommendation> or nothing
Top risk: ...
As of: <date time zone>

## Purpose and Big Picture
## Goal contract
Outcome:
Verification surface:
Constraints:
Boundaries:
Iteration policy:
Blocked stop condition:
## Progress
- [x] (2026-01-01 13:00 PT) done item
- [ ] remaining item (done: X; remaining: Y)
## Surprises & Discoveries
- Observation: ...  Evidence: ...
## Decision Log
- Decision: ...  Rationale: ...  Evidence: ...  Date/Author/Authorized by: ...
## Outcomes & Retrospective
## Context and Orientation
## Source ledger
## Plan of Work
### Milestone 1: <name>   (goal, work, result, commands, acceptance, check script)
## Validation and Acceptance
### Completion audit
## Budget ledger
## Autonomy and gates
## Run log           (pointer to run-log.tsv)
## Open questions for the owner
## Revision notes
- <date>: what changed and why.
```

## 2 Source ledger row

```text
id | location (URL or path) | retrieved (date, time zone) | size/lines | read in full (yes/partial/no) | passes (pass 1, pass 2) | key passages (exact quotes + where) | notes
```

Rules: "partial" or "no" blocks citing the source as read. Pass 2 is marked only after the claim check.

## 3 Completion audit table

```text
# | requirement (exact words from the goal or plan) | authoritative evidence needed | evidence found (path, id, output) | covers the requirement? | verdict (PROVEN / NOT PROVEN / INCONCLUSIVE)
```

## 4 Run log (TSV, append-only, one row per lap or decision)

```text
ts	lap	prior-lap class	decision	why	evidence	result	spend
```

`prior-lap class` is progress, verified wait, or no progress. `evidence` is a pointer, never a paragraph. A wrong row gets a new row that supersedes it. [pstack show-me-your-work]

## 5 Executor brief

```text
Read <plan path> (or <worker rules path>) first.
Goal: <one sentence from the goal contract>.
Scope: <exact slice and files; your own output folder>.
Do not touch: <fences and owner gates>.
How to verify: <command or artifact that can fail>.
Model/effort: <pinned>.
Report: PASS | ISSUES | BLOCKED, with evidence paths; label each claim measured, derived, estimate, or unverified.
Write the report to <path>; return only a short summary.
```

## 6 Weak vs. strong goal

Weak: "Prepare a status of everything." Strong: "A one-page plan for <period> that names three bets, each with an owner, a dated milestone, and a budget in money, subscription usage, and owner hours, verified by every number carrying a source and a label and by a fresh judge finding no unsupported claim, while changing nothing outside the plan folder. Read only the named sources. Between laps, pick the riskiest unproven claim. If a source cannot be read, report what was tried and what input would unlock it."

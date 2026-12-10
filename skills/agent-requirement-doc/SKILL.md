---
name: agent-requirement-doc
description: "Use before building, changing, evaluating or shipping an agent pipeline that produces a visual artifact (a page, dashboard, board or diagram): write one Agent Requirement Document per pipeline in one fixed eleven-section shape, start it on day one with owned gaps, and run the staged shape check before a pull request or publication."
---

# Agent requirement document (ARD)

A pipeline that draws a page or a dashboard fails in quiet ways: a number with no source, a "missing" that looks like "none", a change that makes old evaluations stale. One requirement document per pipeline, in one shape, makes each of those a visible gap before the build.

The seven content sections follow the requirement-document outline in Anthropic's public playbook, [How Anthropic's engineers turn ideas into AI agents](https://claude.com/resources/articles/how-anthropics-engineers-turn-ideas-into-ai-agents) (published 2026-12-07). Sections 0 and 8 to 10 are additions for visual artifacts. The playbook's advice to open the document on day one, before most sections can be filled in, is the working rule here.

## Rules

1. **One ARD per pipeline**, at `ard/<pipeline>.md`. Build the artifact from it. Do not hand-edit the artifact.
2. **Exactly eleven sections**, same titles, same order (list below). Never rename, merge, reorder or skip. Extra detail goes in `###` subsections. Full guidance per section is in [the section guide](references/sections.md).
3. **Start on day one.** Write an unknown as `GAP(owner): name` or `TBD (owner: name)`. A bare `TBD`, `TODO` or `FIXME` fails at every gate. Never invent a baseline, a target or an approval. Label each number observed, derived or estimated.
4. **Outcome first.** Section 0 names the target reader and one top line: the outcome that would most satisfy that reader. Then changes made, pull request links, and measured before and after.
5. **Stamp the version.** Section 0 names the pipeline version. A pipeline change makes earlier evaluations stale until the baseline is rerun, and needs a decision-log entry.
6. **No secrets in the document.** The checker reports secret-like strings by line number and never prints the value.
7. **Shape is not truth.** A passing check means the document has the right parts. It does not authorize a send, post, merge, deploy or spend.

## The eleven sections

0. Header and outcome-first top line
1. Business problem and impact
2. Current-state workflow
3. Proposed agent scope
4. Guardrails and human review
5. Evaluation and success criteria
6. Security and governance
7. Roles, risks, and timeline
8. Visual artifact contract
9. Data sources and run provenance
10. Open questions and decision log

## Staged gates

Each gate includes the ones before it.

| Gate | When | Passes when |
|---|---|---|
| `discovery` | day one, before the first prototype | all eleven sections exist in order, header fields are filled, no bare placeholders, every open question has `Owner:` and `Blocks:` |
| `build` | before the production build | sections 1 to 4 and 7 have no placeholders, and section 5 records `Criteria agreed: <date>` |
| `go-live` | before the go or no-go call, and on every later change | no placeholder anywhere, `Bar locked: <date>` in section 5, and at least one provenance row in section 9 |

Run `python3 scripts/ard_check.py --gate discovery ard/<pipeline>.md`. Open a pull request or publish only on `RESULT: PASS`, and quote that line in the body.

## Checklist above the document

Put a short checklist above the ARD: prioritize, discover and design, build and evaluate and shadow, go live, sustain. One line per check, a status mark, a link to the section that proves it, and a marker for the next item to clear. A phase is cleared only when every line in it is ✅.

## Limits

The checker reads headings, labels and dates. It cannot tell whether a baseline is true or a criterion is fair. Tested only on the synthetic [example](examples/ard-discovery.md); see the [worked example](examples/worked.md).

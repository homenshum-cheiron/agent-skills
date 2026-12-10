# Section guide

Use these prompts under the fixed headings. Mark every number observed, derived or estimated.

## 0. Header and outcome-first top line

Fields the checker requires, each on its own line: `Pipeline:`, `ARD owner:`, `ARD version:`, `Pipeline version:`, `Status:` (draft, in-review, approved, live), `Target reader:` (who, and what they decide), `Outcome-first top line:` (one sentence). Then changes made, pull request links, measured before and after.

## 1. Business problem and impact

The user scenario (who, where they click, what they see, what goes wrong). The measurable outcome. Baseline metrics (volume, cycle time, error rate, a quality measure) with source and date.

## 2. Current-state workflow

The work as done today, step by step, with the systems and people. Edge cases. One real case traced end to end.

## 3. Proposed agent scope

In scope and out of scope. Trigger, inputs and "done", one sentence each. The target workflow: agent steps, human steps, and what happens to a case the agent cannot handle. Architecture, tools, escalation and runtime. Steps that should be plain code.

## 4. Guardrails and human review

Critical errors, tiered by risk, and the control that catches each. Human checkpoints. Entitlements: read, write, human only. Escalation, override and review depth.

## 5. Evaluation and success criteria

Acceptance criteria agreed with the approver, with `Criteria agreed: <date>`. Golden set and held-out set. Graders. Metrics per step and end to end. Pass bars, with `Bar locked: <date>` before go-live. A regression rule for every prompt, tool, model or view change. A shadow-mode plan.

## 6. Security and governance

Data classes and handling. Credentials by store name only, never values. Entitlements, tenant boundaries, audit trail, review path, spend caps.

## 7. Roles, risks, and timeline

Business owner who settles disputes, experts with allocated time, one engineering owner per mutable branch, sponsor, go or no-go owner. Risks with an owner and a date. Milestones.

## 8. Visual artifact contract

Per view: reader, entry point, decision, next action. An element table: element, what it shows, data source, freshness. Provenance for every number, claim, box and arrow. Loading, empty, partial, stale, failed and denied states, where missing evidence is shown differently from a verified negative. Full-denominator counts. A reference image of a good artifact and a known-bad one. A render check on a real run.

## 9. Data sources and run provenance

A table: data source, location or query, run ID or time, pipeline version, trace link. How each number in section 8 was gathered. Known caveats, and unverified figures that must never appear in a visual.

## 10. Open questions and decision log

Each open question is one line: `- Q: <question> Owner: <name> Blocks: discovery|build|go-live|none`. The decision log is dated lines: `YYYY-MM-DD | decision | why | by`.

## Profiles for common artifacts

These are starting points, not decided facts.

- **Drafting page and completeness board:** each field links to its source record. "Missing" and "not checked" are never shown as "ready".
- **Impact matrix:** each cell links to a claim with source and quote. A cell with no source read is "not assessed", never "no impact".
- **Feed dashboard:** distinguish publication date from crawl date. A failed crawl never shows as "no updates".

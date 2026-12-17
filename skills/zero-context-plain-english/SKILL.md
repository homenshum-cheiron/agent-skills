---
name: zero-context-plain-english
description: "Use whenever writing an explanation, mind map, nested tree, process flow, brief, spec, or update for a reader who may have no prior domain, regulatory, or project context."
---

# Zero-context plain English and sequential order labeling

Goal: a reader with zero background understands every item on first mention and never mistakes an unordered reference list for a sequence of steps.

## When to use it

Use this skill for any written explanation, mind map, nested tree, process flow, brief, specification, or status update that someone outside the immediate working context might read—including your future self.

## Rules

1. **Assume zero prior context.** Explain every form, field number, section number, acronym, and internal shorthand in plain English on first mention. State what it is and why it is there.
   - Do not write a bare label such as `The signature, field 12`.
   - Write `Vendor Form B2, Field 12 (authorized signer's signature) — the signature of the supplier's authorized official confirming the submission`.
2. **Label sequential order explicitly.** In nested trees, mind maps, and process flows, number sequential stages and sub-steps (`Stage 1`, `1.1`, `1.2`, ...) and add a short caption on each stage stating what enters and what leaves.
3. **Separate non-sequential branches.** Put scope boundaries, current status, and reference facts under clearly labeled non-sequential headings (for example, `Reference — Scope boundaries`) so order is never implied where none exists.

## Pre-send self-check

Before sending a reply or saving a document:

1. Scan for any acronym, form number, field number, section number, or internal code used without a plain-English explanation on first mention.
2. Scan any nested tree or process list to verify that sequential stages have explicit numbers and captions, and that non-sequential reference or boundary items sit outside the numbered sequence.
3. Optionally run the local lint helper on a Markdown file:

```bash
python3 skills/zero-context-plain-english/scripts/check_zero_context.py path/to/draft.md
```

The helper flags common structural patterns (bare `field N` mentions without an inline explanation and unnumbered `Stage` headings). It is a quick structural check, not semantic proof of clarity.

## Pair it with other skills

These are sibling skills in the same collection. Load them separately when you have them.

- `outcome-first-updates` governs status wording and evidence limits. This skill ensures every label in that update makes sense without prior context.
- `scan-long-answers` adds headings and visual resting points to long prose. Use this skill alongside it when the prose includes domain terms, form fields, or nested trees.
- `flow-cards` gives the boxed-card shape for ordered, branching processes. This skill ensures each box's terms are plain English and non-sequential notes stay outside the flow.

This skill does not decide what to build, prove a claim, or grant permission to send.

Use [the worked example](examples/worked.md).

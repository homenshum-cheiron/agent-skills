---
name: spec-writing-and-milestones
description: "Use when writing or updating a specification, or when a long task is moving through milestones: start from a skeleton, research until the picture is complete, write for a reader with no prior context, keep a decision log, and proceed to the next milestone without asking the user what to do next."
---

# Spec writing and milestones

## When it is missing from context

If the specification, the source material, or prior decisions are not in context, plan an exhaustive reading session before writing. Read and re-read the source material until the picture is complete enough to specify accurately. Do not invent requirements to fill gaps you have not checked.

## Write the spec from a skeleton

Start with a skeleton: title, scope, sections, and an empty decision log. Flesh out each section as research proceeds. Do not wait for a finished investigation to create the file.

Treat the reader as a complete beginner for every item in a nested list. They have no memory of prior plans and no external context. Each item must make sense on its own, with the parent context stated just above it.

## Keep the document current while you work

Do not prompt the user for "next steps". Proceed to the next milestone in the plan.

At every stopping point, update the document: mark progress, add or split list entries, and state what was completed and what comes next. Resolve ambiguities autonomously when the sources can settle them. Commit frequently so the record is recoverable.

## Decision log

Keep a decision log in the specification. Every change to the specification needs a short, unambiguous reason: what changed, why, and which source or constraint forced it. A later reader should be able to tell why the current text is the current text.

## Hard gates

Proceeding autonomously does not lift existing hard gates. Paid runs, external sends, merges, converting a draft to ready, deletes, and force-pushes still need the owner's explicit approval.

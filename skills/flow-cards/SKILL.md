---
name: flow-cards
description: "Use when the answer is a process: steps in order, work that splits into parallel branches, and a merge into one result (a plan, a decision package, a pipeline explanation, a status of linked tasks). Skip it for short answers, lists with no order, and plain prose."
---

# Flow cards

Goal: a reader sees the order of the work, where it splits, and where it merges, without reading a wall of text.

A flow card answer has one title line, then boxed steps joined by arrows. Each box holds a short step name and two to five bullets. One box can split into parallel boxes. The parallel boxes merge into one result box.

## When to use it

Use flow cards when all three are true:

1. The content has an order (step 2 needs step 1).
2. A reader gains from seeing the order, a split, or a merge.
3. The answer is longer than a short reply.

Do not use flow cards for a one-line answer, a list of unordered facts, or a table that compares options. A table is better for comparison. Prose is better for an argument.

## Shape

1. **Title line.** One line. It states the point, not the topic. A reader who reads only this line knows the outcome.
2. **Step box.** A name, then bullets. Each bullet is one fact, one number, or one action.
3. **Arrow.** One arrow between boxes that depend on each other. Write the word "then" if the surface cannot draw an arrow.
4. **Split.** One box leads to two to four parallel boxes. Name the rule that decides the split. Parallel boxes do not depend on each other.
5. **Merge.** The parallel boxes lead to one result box. The result box states what the branches add up to and what happens next.

Keep the whole flow to about six boxes. A longer flow needs a second flow, linked from the first.

## Rules

- The result box answers the title line. If it does not, the title is wrong.
- Every box must add something new. Delete a box that repeats the one before it.
- Put numbers in the bullets, with units and the date of the number. Label a missing value "not verified".
- A decision belongs in a box with its options and the default. Do not end with a bare yes-or-no question.
- Keep warnings and blockers in the box they affect, in a bold lead-in.
- Write short, active sentences. A descriptive sentence has 25 words or fewer. An instruction has 20 words or fewer and holds one action. Use one word for one meaning.
- Do not use flow cards to hide that a step failed or was not run. Show that step with its state.

## Render by surface

See [render rules](references/render-rules.md) for Markdown, a Mermaid flowchart, chat, a document tool, and an HTML page. In short:

| Surface | Form |
|---|---|
| Markdown | Numbered blockquote cards with an arrow line between them |
| Markdown that renders Mermaid | A flowchart plus the same bullets below it |
| Chat | One message or one block per card; no Mermaid |
| Document tool | A callout per card, with a toggle for detail |
| HTML page | Real cards with arrows, and a split row for parallel boxes |

## Pair it with other skills

These are sibling skills in the same collection. Load them separately when you have them.

- `bluf-notes` fixes the first screen: the bottom line, the owner, and the proof. Use it for the title line and the result box.
- `scan-long-answers` adds headings to a long text answer. Use flow cards instead when the content is a process.
- `outcome-first-updates` governs status wording. Flow cards change the shape, not the facts.
- `zero-context-plain-english` ensures every form, field number, and acronym inside a box is explained on first mention and non-sequential reference notes stay outside the flow.

This skill does not decide what to build, prove a claim, or grant permission to send. A flow card that reports an unrun check says "not run".

Use [the worked example](examples/worked.md).

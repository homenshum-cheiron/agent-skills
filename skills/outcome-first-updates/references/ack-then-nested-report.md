# Acknowledge, then a nested report

Use this shape for an acknowledgement, a status report or a digest when the reader scans many reports in a day, often on a small screen. It is one shape among several. When the destination project already names a reply shape, such as a four-line work reply, that contract governs. Pick one shape for one reader and do not mix them.

## The shape

**The first reply.** As soon as the request lands, send a short confirmation: one sentence, two at most. It says which work you are taking on, and it names anything you are leaving out or stopping. The work begins straight after it. If you could answer a question by looking, look; the confirmation is not the place to ask it.

**The report.** An indented bullet list, built like an outline:

| Rule | What it means |
|---|---|
| Short lines | No bullet runs past seven words. |
| Topic lines on top | A top-level bullet gives a subject and how it stands, for example "Export move: done, one failure open". The indented bullets under it hold the evidence. Use two levels or more. |
| A single fact per line | Do not drop the figure, the name, the day or the identifier to save words. |
| Choices stand apart | Anything the reader has to choose sits in a branch of its own, and that branch states the day an answer is needed. |
| Addresses last | Every link and path sits under a final top-level bullet called "Files". |

**Everything else.** Detail that will not fit belongs in a file. The report gives the address of that file and does not copy it. The word limit applies to report bullets alone. A code block, a command, a table, quoted material, a pull-request description or a message drafted for someone else follows the rules of its own format.

## Why seven words

A short bullet forces one fact, and a parent line lets the reader stop at the level they need. The cost is lost connecting words, so the nesting must carry the logic: a child explains or supports its parent, and never starts a new topic. If a bullet cannot be cut to seven words without losing the fact, split it in two or move the detail to the linked file.

## Example (synthetic)

Instruction: "Move the nightly export to the new bucket and tell me what broke."

The reply is stored raw in [the example file](../examples/nested-report.md), so that the checker can read it as printed. It opens with two sentences: "I will move the nightly export to the new bucket and list every failure. I will not delete the old bucket." The list follows:

```text
- Export move: done, one failure open
  - Job now writes to new bucket
  - Last night: 41 of 42 files written
  - One failure: orders file, schema mismatch
    - New bucket rejects unknown columns
    - Old bucket still holds that file
- Decision for you, by Fri 6 Mar
  - Allow the extra column, or drop it
  - Default if no answer: drop it
- Not done
  - Old bucket not deleted, as agreed
- Files
  - docs/export-move-2026-03-04.md
```

## Checker

```sh
python3 skills/outcome-first-updates/scripts/lint_nested_report.py skills/outcome-first-updates/examples/nested-report.md
```

It exits 1 when the text before the first bullet has more than two sentences, when a bullet has more than seven words, when the list has only one level, when a prose line follows the list, or when a link sits outside a last "Files" branch. Fenced code, tables, headings and quoted lines are skipped, so a reply that is pasted inside a code fence is not checked at all. A code span or a link counts as one word.

The checker counts words. It cannot tell whether the status is true, whether the nesting is logical, or whether the decision is the right one to ask.

# Render rules for flow cards

Keep the same content on every surface. Only the container changes.

## Markdown

Use a numbered blockquote for each box. Put an arrow line between boxes.

```markdown
**Title line that states the outcome**

> **1. Step name**
> - Bullet with one fact
> - Bullet with one number

↓ then

> **2. Next step**
> - Bullet
```

For a split, use a lettered group and say what decides the split:

```markdown
↓ then, in parallel (one box per region)

> **3a. Branch A**
> - Bullet

> **3b. Branch B**
> - Bullet

↓ merge

> **4. Result**
> - What the branches add up to
> - What happens next
```

## Mermaid

Use a flowchart only when the surface renders it. Keep box text to a few words. Put the full bullets below the chart, because a chart hides detail on a small screen.

```mermaid
flowchart TD
  a["1. Step"] --> b["2. Step"]
  b --> c1["3a. Branch A"]
  b --> c2["3b. Branch B"]
  b --> c3["3c. Branch C"]
  c1 --> d["4. Result"]
  c2 --> d
  c3 --> d
```

If the surface shows the chart as code, drop it and use the Markdown form.

## Chat

- Send one message for the title line and one message or one block for each box. Keep boxes in order.
- Use a bold name, then short bullets. Use "then" or a down arrow as a line between boxes.
- Do not use Mermaid. Do not use a table for the flow.
- If the chat tool limits message count, send the title and the result box first, then the middle boxes in one block.
- A human sends the message. Draft it and stop.

## Document tool

- One callout per box. Put the step name in the first line of the callout.
- Put long evidence in a toggle under the box. The box keeps the bullets that matter.
- For a split, use columns, one per branch, if the tool supports them. Otherwise stack the callouts.
- Keep the title line at the top of the page, above the first callout.

## HTML page

- Draw each box as a card with a border. Draw each arrow as a real arrow shape, not text.
- Lay a split out as a row of equal cards, with arrows from the parent box.
- Draw one arrow from each branch into the result card.
- Make the page readable without a mouse. Use headings in the document order, and give cards a text label.
- On a narrow screen, stack the split row in one column.

## Check the result

- The title line alone gives the point.
- The result box answers the title line.
- Every arrow means "needs the box before it".
- Parallel boxes do not depend on each other.
- The flow has about six boxes or fewer.

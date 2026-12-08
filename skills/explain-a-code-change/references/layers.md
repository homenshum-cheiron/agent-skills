# Layer rules

Each layer is one `<section data-layer="N">` with a heading. Use the names below in `data-name`. The checker reads both.

| N | `data-name` |
|---|---|
| 1 | `story` |
| 2 | `closer-look` |
| 3 | `system-view` |
| 4 | `evidence` |
| 5 | `code-change` |

## Which changes get which layers

- **A change that builds or fixes something:** all five layers.
- **A diagnosis** (where it goes wrong, no change of its own): the story and the evidence.
- **A map or an overview:** the story and one table.

## 1 Story

- Number the steps. Five or fewer. Each step is one `data-step="N"` on a list item.
- One flow per scene. Labels of one to three words.
- A stick figure is a circle, a line body, and four lines for limbs. A speech box holds the step label. Draw a figure only when it adds who does what.
- The idle frame shows the result, not the start.

## 2 Closer look

Pick one player for the point:

| Player | Use it for |
|---|---|
| Dot on a path | A request, a message, or a record that travels. |
| Growing quantity | A count, a queue, or a total that rises over time. Add a Today and Fixed toggle. |
| Stepper | A rule or a pipeline that a reader should follow one step at a time. |

For a dot on a path, keep the path in the SVG and place the dot with `path.getPointAtLength(length * progress)`. `progress` comes from `t`.

The caption says what is illustration. Example: "The dot moves at the speed of the clock, not at the speed of the real network."

## 3 System view

- Node color shows who acts. Human amber, code blue, model purple. Each node also has a text tag: `human`, `code`, `model`. Set `data-actor` on the node.
- Number the nodes with the same numbers as the story steps.
- A skipped step has a dashed arrow. Draw it from the step that decides to the step that runs next.
- A box for proposed or unbuilt work has `data-status="proposed"` and a dashed outline.
- Use one arrowhead `<marker>`. Give each SVG a role of `img` and an `aria-label` that is a full sentence.
- Check the picture against the code at the named commit. A box that is not true of the code is proposed.

### Dependency grid

Rows are callers. Columns are the things they call. A filled cell is a call that exists. A dashed cell is a call that is proposed. Put one sentence under the grid that says what to read from it.

### Mermaid explorer

A Mermaid flowchart is useful when a reader wants to click through a graph. Do not fetch it from a network in a self-contained file.

1. Write the Mermaid source in a `<pre>` so it is always visible as text.
2. Add a Steps and Diagram toggle with `aria-pressed`.
3. Draw the diagram only when `window.mermaid` exists. Otherwise show the step list.
4. Make each step a button that moves the clock to that step.

## 4 Evidence

- **Number tiles.** A big number, the unit, the denominator ("of 12"), and a tag.
- **Before and after table.** Real input, today's output, and the output after the change, side by side. Tint only the rows that changed.
- **Waterfall.** Bars that start where the last bar ended. Show the start, each part, and the total. The sum of the parts must equal the total.
- **Tags.** Use `measured`, `calculated`, `estimated`, `proposed`, or `not measured`. A tag has a source.
- **Not measured line.** List what you did not measure.

## 5 The change

- One `<pre>` for each step, with `data-step`, `data-file`, `data-lines` and `data-commit`. Mark removed lines with `class="del"` and added lines with `class="add"`.
- A status badge for each snippet: `built`, `proposed`, or `open`.
- When a step has no code change, say so on the step: `data-diff="none"` and a reason.
- The snippet for the current step lights up while the clock is in that step.
- Copy the lines from `git show <commit>:<path>`. Do not retype them.

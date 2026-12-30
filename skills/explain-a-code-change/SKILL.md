---
name: explain-a-code-change
description: "Use when a code change must be explained to reviewers or teammates who will not read the diff first: build one self-contained interactive HTML page in five layers (story, closer look, system view, evidence, the code change) with one animation clock, numbers tagged measured or calculated, actor-colored diagrams, and a checker script for the shape."
---

# Explain a code change

A reviewer opens a diff. The diff shows lines, not the problem, the flow, or the effect. A page that moves, with the code next to each step, helps.

Build one HTML file. It runs from a double-click or as a chat artifact. No network and no library. Use plain JavaScript and SVG.

Use it for a change with an order of events, a growing state, or a failure path. Skip a typo, rename, or one-line fix.

## The five layers

Put the layers on one page, in this order. Each layer answers one question that the layers above it did not.

| Layer | Question | Content |
|---|---|---|
| 1 Story | Who does what, to what? | Plain steps, with stick figures if they help. One flow. Labels of one to three words. |
| 2 Closer look | How does it happen, step by step? | One player: a moving dot on a path, a growing quantity, or a stepper. |
| 3 System view | Where in the system does it happen? | Boxes colored by actor. Dashed arrows for skipped steps. Dashed boxes for proposed work. |
| 4 Evidence | How big is the effect, and how sure are we? | Number tiles, a before and after table, a waterfall, a dependency grid. |
| 5 The change | Which lines change? | The diff, one snippet for each step of layer 1, with file and lines. |

Cut a layer that only repeats the one above it. Keep the layer numbers. A missing number then means a cut layer.

Read [the layer rules](references/layers.md) for each layer, and [the clock](references/clock.md) for the code of the player.

## One clock

One clock drives the whole page. A single `draw(t)` function sets every element from the time `t`. It keeps no other state.

- Play, pause, scrub, back, next and restart all move `t`. Nothing else moves the page.
- Use one `requestAnimationFrame` call site. Use no `setInterval` and no timer chains.
- Draw one still frame when `prefers-reduced-motion` is set. Scrub and step still work.
- Open the page paused, at the moment that shows the most.

## Honesty rules

1. **Tag every number.** Each number on screen is `measured`, `calculated`, or `estimated`. Each tag has a source: a command, a file, a formula, or "invented for this example".
2. **Say what you did not measure.** Add a visible line that starts with "Not measured".
3. **True as built, or marked proposed.** A box, an arrow or a snippet must match the code at the named commit. If it does not, mark it proposed with a dashed outline.
4. **Copy code, do not type it.** Paste snippets from `git show <commit>:<path>`. Name file, lines and commit.
5. **An animation is an illustration.** Say so in the caption. Move only what the code does, and do not invent timing.

## Visual rules

- Actor colors: human amber, code blue, model purple. Add a text tag as well, because color alone is not enough.
- Draw skipped steps with dashed arrows. Tint only the rows that changed in a before and after mockup.
- Use hand-written SVG with one arrowhead marker and a sentence for each `aria-label`.
- A Mermaid explorer is optional. Do not load it from the network. Show a step list that works without it.
- Tell the reader what to press, on the page.
- Interactive walkthrough: goal and one case, one stage map, one stage at a time, real screen beside a compact trace, human review and handoff, then return to the map. Keyboard, visible focus, reduced motion, return to the prior place. If `proof-before-review` is loaded, follow its evidence loop.

## Order of work

1. Name the change, the commit, and the one case the reader should remember.
2. Write layer 1 as a numbered list of five steps or fewer. Each step becomes one `data-step`.
3. Write the clock and one player. Then fill layers 3, 4 and 5 from the same steps.
4. Tag the numbers. Write the "Not measured" line.
5. Run the checker:

```sh
python3 skills/explain-a-code-change/scripts/check_artifact.py skills/explain-a-code-change/examples/retry-with-backoff.html
```

Exit 0 means the shape passed. Exit 1 prints one finding on each line with a rule name. Exit 2 means the file could not be read.

6. Open the page in a browser. Press play, drag the scrub bar, press next, and take one screenshot of layers 1, 3 and 5. Fix what looks broken.
7. Have a person who did not write the change follow the page, and note where they stopped.

See the [worked example](examples/worked.md) and the [example page](examples/retry-with-backoff.html).

## What the checker cannot check

- Whether a number is right, or whether "measured" was measured.
- Whether a box matches the code. Compare it with the commit.
- Whether the page looks right. Open it.
- Whether a reader understands it.

A clean exit is a shape check. It is not a review of the change.

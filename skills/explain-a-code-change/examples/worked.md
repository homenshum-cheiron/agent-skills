# Worked example (synthetic)

The app, the function, the file names, the commit and every person are invented. The finished page is [retry-with-backoff.html](retry-with-backoff.html). The program that produced its measured numbers is [stub-run.js](stub-run.js).

## The request

A teammate adds a retry to a function that fetches a summary from a model service. The diff is 14 lines. Reviewers ask: "When does this retry? How long can a person wait? Does it change any caller?" The diff does not answer those questions at a glance.

## The weak result

A pull request body says "Adds retry with exponential backoff." A reviewer must read the loop, work out the waits, and guess which statuses count. The body gives no order of events and no number.

## Steps

| Step | What the page does |
|---|---|
| Name the change | Add a retry with doubling waits to `fetchJson`. One case to remember: three 503 answers, then 200. |
| Layer 1 | Five steps: press, ask, check, wait, answer. A stick figure for the person. Each card is one `data-step`. |
| Clock | `END = 12`, `STEP_AT = [0, 2, 4, 7, 10]`. One `draw(t)`. One `requestAnimationFrame` call site. |
| Layer 2 | A dot travels on the call path. Wait bars grow in the ratio 200 : 400 : 800. The caption says the clock is not real time. |
| Layer 3 | Three lanes: person (amber), code (blue), model service (purple). A dashed arrow marks the skipped step "sees an error". A dashed box marks the proposed jitter. |
| Layer 4 | Four number tiles, a before and after table with one tinted row, a waterfall, a dependency grid, and a "Not measured" line. |
| Layer 5 | One snippet for each step with file, lines and commit. One proposed snippet is dashed. Step 1 says `data-diff="none"` with a reason. |

## Where each number came from

| On the page | Tag | Source |
|---|---|---|
| 4 calls and 1 call | measured | `stub-run.js`, statuses 503, 503, 503, 200 |
| 4 of 4 stub cases | measured | `stub-run.js` |
| 1,400 ms | calculated | 200 + 400 + 800 |
| about 50 fewer error screens per 1,000 | estimated | an invented 5 percent busy rate |

The stub run does not wait and does not use a network. It counts calls and the waits that the code asked for. The page says so, and it lists real latency and the real busy rate as not measured.

## The gate

```text
$ python3 skills/explain-a-code-change/scripts/check_artifact.py skills/explain-a-code-change/examples/retry-with-backoff.html
ok: shape checks passed; truth of the content and the look of the page were not checked
```

Four damaged copies of the same page, and what the gate said:

| Damage | Finding |
|---|---|
| The tag removed from one number | `number-tags: data-kind must be one of ['calculated', 'estimated', 'measured'], found None` |
| A second `requestAnimationFrame` call added | `clock: need exactly one requestAnimationFrame call site, found 2` |
| The snippet for step 4 removed | `diff-steps: story step 4 has no snippet in layer 5 and no data-diff="none"` |
| A script loaded from a CDN | `self-contained: <script src="https://..."> loads from the network` |

Each exits 1.

## What a person still checked

- The snippets match the function. The `stub-run.js` string `src_new` holds the same code, and the stub run used it.
- Each line number in layer 5 points to the right line of the new file.
- The page was opened in a browser. Play, scrub, back, next and restart moved the clock. With reduced motion set, the Play button is hidden.
- The screenshots were read. A first version drew every arrowhead before its line was reached. A second version reset the slider while it was dragged. Both were fixed.
- The page was tested in one desktop Chrome and one narrow window, not on a phone and not in other browsers. Narrow windows stack the cards in two columns.

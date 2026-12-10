# Worked example (synthetic)

The request path, its steps and every number are invented.

## Brief (stage 0)

- Viewer: a new teammate who has never seen the search path.
- The one question: "What happens between typing a question and seeing an answer?"
- Story in 25 words: a question goes to a planner, the planner fetches pages, the pages are read, and a cited answer comes back.
- Hook: a question mark leaves the person. Payoff: a check mark returns with quotes attached. Different pictures.
- Steps: 4. Left out: caching and retries, said in one line under the stage.

## Beat sheet (stage 2)

| Beat | Start (s) | Focus | The one flight | Figure | Caption (12 words or fewer) |
|---|---|---|---|---|---|
| intro | 0 | person | none | holds a card, looks at the planner | A question starts here. |
| 1 | 2 | planner | `?` person to planner | points at the token | The planner splits the question into searches. |
| 2 | 6 | fetcher | `≡` planner to fetcher | points at the token | The fetcher pulls the pages. |
| 3 | 10 | reader | `▤` fetcher to reader | thinks, hand near chin | The reader finds the quotes that matter. |
| 4 | 14 | answer | `✓` reader to person | receives with an open palm | The answer comes back with its quotes. |
| recap | 18 | all | return flight | celebrates, looks at the viewer | Four steps, one cited answer. |

Counter: `01 / 04` to `04 / 04`. Colors: person amber, model purple, code blue, each with a text tag. Footer: "Illustration only: the timings are made up, not measured."

## Block-out test (stage 3)

Turn color off and freeze at 7 s. A reader should still see: badge 2 filled, the dashed arrow from the planner to the fetcher with its head, the token halfway along it, and the figure's arm aimed at the token. If any of that needs color to read, a cue is missing.

## One probe failure and its fix (stage 5)

Probe: "Exactly one node at full opacity in each step." At 10.4 s the reader and the fetcher are both at full opacity, because the fetcher's fade-down starts when the beat starts, not when it ends. Fix: dim finished nodes to 80% at the beat boundary, and rerun. The report then shows zero failures.

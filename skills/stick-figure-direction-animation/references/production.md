# Production sequence and automated probes

Follow these stages in order, from idea to shipped animation. Each stage writes one small artifact, and the next stage reads it. Do not start drawing before stage 2 is written. The order follows how a short animated film is made: a hook-first script, rough blocks, many "build it, tear it apart" rounds, and automated frame checks.

| Stage | Input to output | Uses toolkit | Check before moving on |
|---|---|---|---|
| 0 Brief | Idea to one page: viewer, the one question, a story in 25 words or fewer, hook, payoff, 5 steps or fewer, what is left out | rules 1 to 9 | Story fits 25 words. Hook and payoff are different pictures. |
| 1 Direction sheet | Brief to a table of choices made once: reading direction, actors and colors, accent, figure spec, which toolkit cues are used or omitted, what to avoid | 1 to 19 | Every toolkit item is "used" or "omitted". The avoid list has 3 or more items. |
| 2 Beat sheet | Direction to one row per beat: start, length, the one thing in focus, the one flight (from, to, glyph), figure pose and gaze, caption, counter | 3, 6, 10, 13, 14 | One flight per beat. Captions 12 words or fewer. Every arrow has a source and a target. |
| 3 Block-out | Beat sheet to a plain page: boxes, arrowheads, token path, counter, clock and controls. No color, no styling, no captions polish | 1, 2, 3, 8, 11 | Turn color off. Still frames still show order and direction. |
| 4 Build | Block-out to the full page, in layers: arrows, token, spotlight and reticle, figure, captions, timeline, recap. Take a screenshot after each layer | 4 to 7, 9, 10, 12 to 18 | After each layer the previous beats still read. No layer needs a library. |
| 5 Render and check | Page to a frame sheet and a report: seek every 0.1 s, run automated probes, save the report | all | Report has zero failures (see "Automated probes"). |
| 6 Review | Report plus screenshots to review notes: every checklist line marked pass or fail, with evidence and a cause for each fail | checklist | You looked at every screenshot. Each fail has a cause and a fix. |
| 7 Iterate and ship | Fix, then repeat stages 5 and 6. Ship after two clean rounds, or stop at five rounds and list what is open | 19 for change stories | Last two rounds clean. MP4 and stills exported. Open items written down. |

**Rules for the stages.**
- Keep the artifacts: `01-brief.md`, `02-direction-sheet.md`, `03-beat-sheet.md` (and `beats.json`), screenshots, `05-automated-checks-roundN.md`, `06-review-notes.md`.
- The beat sheet is the source of truth. Make a probe compare the page data (start times, captions) with it, so they cannot drift apart.
- Build in layers and tear each one apart. A layer is done when you can name the one thing it adds and a screenshot proves it.
- The block-out test is the cheapest direction test: if the still frames fail with color off, color is hiding a missing cue.
- Counts of attempts are not a quality measure. Check frames, not effort.
- Do not trust a screenshot you have not opened. Look at each one, and check for stale files if a viewer caches by path.

**Automated probes (stage 5).** Seek the page every 0.1 s and assert these. They catch what the eye misses in a video.

| Probe | Failure it catches |
|---|---|
| No console errors, no network request | A broken or library-dependent page |
| Exactly one node at full opacity in each step | Two things competing for focus |
| Every arrow has a head, and current dashes move toward it | Wrong or missing direction |
| A one-beat arrow is gone after its beat | Clutter from earlier beats |
| Arm and hand points stay 16 units or more from the head center | Horn-like arms, hidden pointing |
| Token stays on stage and moves 40 units or less per 0.1 s | Teleporting, or a flight too fast to follow |
| One flight per beat, inside the beat | Overloaded beats |
| Captions 12 words or fewer, finished before the beat ends | Words arriving after the picture moved on |
| Page data equals the beat sheet | Drift between plan and page |
| State after playing equals state after scrubbing to the same `t` | Hidden state outside `draw(t)` |
| All stage text is 11 units or more and inside the stage | Unreadable or clipped labels |
| Reduced motion: Play off, static frames shown, Next works | Missing fallback |

Write the probes with a headless browser such as Playwright: load the page, seek by 0.1 s, assert, and write a markdown report. This repository ships no probe script, so treat the list as a specification.

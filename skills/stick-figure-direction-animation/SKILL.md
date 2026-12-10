---
name: stick-figure-direction-animation
description: "Use when an explainer animation or interactive diagram of a process (a pipeline, a request path, a handoff) must make direction obvious at a glance: which way data moves, what to look at now, what comes next. A stick-figure guide, a small cue toolkit, one shared clock, and an eight-stage build sequence with automated probes."
---

# Stick-figure direction animation

An animation that only moves is not yet an explanation. At every instant the viewer must know three things:

1. **Where am I?** Which step, out of how many.
2. **What is moving, and which way?** The arrow and the token.
3. **Where do I look next?** The focus, and the figure's eyes and arm.

A described animation moves things because the author said "show a flow". A directed one gives each moment one thing to look at, one direction of travel and one sentence. Everything else stays still or dim. Use hand-written SVG, CSS and JavaScript, and no animation library.

## When to use it

- A process with an order: a pipeline, a request path, a handoff between people, models and code.
- A page where a reader presses play once and must follow without help.
- A step that is easy to misread: a return path, a retry loop, a fan-out.

Skip it when a static diagram with numbered arrows is enough, or when the data is a chart. Use a chart, not a character.

## Rules in one minute

1. One reading direction, left to right or top to bottom. Never mix them.
2. One thing in focus per beat. Dim everything else to about 30%.
3. Every arrow has a head. Every moving dash travels toward the head.
4. A token travels along the arrow. The figure watches it and points at it.
5. One plain sentence of 12 words or fewer per beat, shown word by word as the beat starts.
6. Motion has three parts: anticipate, release, settle.
7. The camera never moves. The cues move, not the frame.
8. One clock. `draw(t)` sets everything from `t`. Play, scrub, back and next only change `t`.
9. Say what the colors mean on the page, and tag every invented number as an example.

## Build in eight stages

Each stage writes one small artifact and the next stage reads it. Do not draw before the beat sheet exists.

| Stage | Output | Check before moving on |
|---|---|---|
| 0 Brief | viewer, the one question, a story in 25 words, hook, payoff, at most 5 steps | story fits 25 words; hook and payoff differ |
| 1 Direction sheet | reading direction, actors and colors, which cues are used or omitted | every cue is "used" or "omitted"; the avoid list has 3 or more items |
| 2 Beat sheet | one row per beat: start, length, the one focus, the one flight, pose, gaze, caption | one flight per beat; every arrow has a source and a target |
| 3 Block-out | boxes, arrowheads, token path, counter, controls, no color | with color off, still frames still show order and direction |
| 4 Build | layers: arrows, token, spotlight, figure, captions, timeline, recap | after each layer the earlier beats still read |
| 5 Render and check | frame sheet and probe report, seeking every 0.1 s | zero probe failures |
| 6 Review | every checklist line marked pass or fail, with evidence | you opened every screenshot |
| 7 Iterate and ship | fixes, then stages 5 and 6 again | two clean rounds, or stop at five and list what is open |

The beat sheet is the source of truth. Add a probe that compares the page data with it. Details and the probe table are in [the production guide](references/production.md).

## The references

- [Toolkit](references/toolkit.md): 19 cues in four groups (which way, where to look, when, what it says), each with a rule, a reason and a snippet.
- [Figure and clock](references/figure-and-clock.md): stick-figure proportions, poses as five numbers, pointing, gaze, walking, and the single-clock pattern.
- [Ship checklist](references/ship-checklist.md): reduced-motion fallback, honesty rules, the pre-ship checklist and common mistakes.

## Limits

This repository ships no animation page and no probe script. The snippets are untested in a browser here. Check any built page against the probe list in the production guide before relying on it. Timings and numbers in an animation are illustrations unless measured, and the page must say so.

See the [worked example](examples/worked.md).

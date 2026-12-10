# Accessibility, honesty, checklist, common mistakes

## Accessibility

- `prefers-reduced-motion: reduce`: disable Play. Keep Back, Next and the scrub bar. Show numbered static frames: one small picture per beat, drawn by calling `draw` at the settled time of each beat, each with its caption. The arrows still show direction without moving, because they have heads and numbers.
- Offer the same static frames to everyone with a "Show static frames" button.
- Give the SVG `role="img"` and an `aria-label` that tells the story in one sentence. Add a text version (an `<ol>`) under the stage.
- Make the caption `aria-live="polite"`.
- Color is never the only cue: actors have a text tag, steps have numbers, arrows have heads.
- All controls are real buttons or a range input and have a visible focus ring.
- Text on the stage is at least 11 SVG units, and inside the stage.

## Honesty rules

- Say "Illustration only: the timings are made up, not measured." on the page.
- Tag every number: measured, calculated, or example. Example: `12 pages (example)`.
- Draw only steps that really happen. Mark proposed steps with a dashed outline.
- If a part of the process is left out, say so in one line below the stage.

## Pre-ship checklist

Open the page, then check each line.

- [ ] At every beat, one thing is bright and the rest is dim.
- [ ] Every arrow has a head, and every moving dash travels toward it.
- [ ] A still screenshot of any beat shows direction (a head, a number, a trail or a pose), with no motion needed.
- [ ] The figure's arm and eyes point at the moving thing, and the arm is not hidden behind the head.
- [ ] Each step beat has a counter, a badge, a caption, a spotlight, and at most one flight. (Intro and recap have no focal node, so they are exempt from the spotlight and badge.)
- [ ] Each caption has 12 words or fewer, and the words appear in the order of the pictures.
- [ ] Scrub to the start, the middle and the end: nothing is stuck, overlapping or off-screen.
- [ ] Press Next and Back at every beat: the state matches the one reached by playing.
- [ ] Reduced motion: Play is off, the static frames show, and scrub still works.
- [ ] Legend: actor colors, arrow meaning, and "illustration only".
- [ ] Every number is tagged, and nothing names a real person or company (use invented names).
- [ ] No library, no network request, and no console error.
- [ ] The automated probe report has zero failures, and a block-out (color off) frame still shows direction.
- [ ] Take 4 screenshots at different beats and read them in order. They should tell the story with no sound.

## Common mistakes

| Mistake | Fix |
|---|---|
| The arrow has motion but no head | Add the marker. The head is the permanent cue. |
| Everything animates at once | One flight per beat. Everything else rests. |
| The figure stands under the thing it points at | Stand off to the side so the arm makes a diagonal. |
| The figure is decoration | Make it aim and look, or remove it. |
| The caption shows all at once | Reveal word by word from the beat start. |
| The page only works while playing | Make `draw(t)` pure and test scrubbing. |
| A color is the only difference | Add a word, a number, or a shape. |
| The frame pans or zooms | Fix the stage. Move cues, not the camera. |

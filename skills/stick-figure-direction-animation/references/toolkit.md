# Direction toolkit (cues 1 to 19)

Snippets assume an SVG with `viewBox="0 0 960 540"` and a function `draw(t)` (see [the clock section](figure-and-clock.md)). `clamp`, `smooth` and `lerp` are the usual helpers.

### A. Which way is it going?

**1. Numbered step badges.**
- Rule: put a small numbered circle on the top-left corner of each step. It stays hollow until the step begins, then fills.
- Why: the number gives order even when the viewer cannot read the arrows. Numbers are the strongest direction cue.
- Snippet:
```js
badge.setAttribute("class", "badge" + (t >= STEP_AT[k] ? " on" : ""));   // .badge.on { fill: var(--c) }
```

**2. Flowing dashed arrows.**
- Rule: the arrow of the current step is dashed, and the dashes travel toward the arrowhead. Past arrows turn solid. Future arrows are dim and still. An arrow that only belongs to one beat (for example the hand-off from the person) fades out when that beat ends; it must not linger as clutter.
- Why: motion along the line answers "which way?" even for a viewer who ignores the arrowhead. Stillness on past and future arrows keeps attention on the present.
- Snippet (decreasing offset moves the dashes forward along the path):
```js
if (edgeBeat === beat) { e.setAttribute("stroke-dasharray", "8 7"); e.setAttribute("stroke-dashoffset", -t * 34); }
else if (edgeBeat < beat) e.setAttribute("stroke-dasharray", "none");      // done: solid
else { e.setAttribute("stroke-dasharray", "3 9"); e.setAttribute("opacity", .2); } // not yet: faint
```
```html
<marker id="ah" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M0,1L9,5L0,9z"/></marker>
```

**3. A token that travels the path.**
- Rule: a small labeled dot leaves the source and moves along the arrow to the target. The glyph on it says what is being carried (`?` question, `≡` plan, `▤` pages, `“` quotes, `✓` answer).
- Why: the dot is the one moving object, so the eye follows it. The glyph shows that the data changes shape at each step.
- Snippet (a path with a lookup by distance, so no DOM measuring is needed; this also works inside hidden elements):
```js
const u = GLIDE((t - t0) / (t1 - t0));       // slow start, slow stop
const [x, y] = path.at(u);                   // point at distance u along the curve
token.setAttribute("transform", `translate(${x} ${y})`);
```

**4. Ghost trail and smear.**
- Rule: draw 4 to 5 fading copies of the token at `t - 0.07 s`, `t - 0.14 s`, and so on. Stretch the head along its direction of travel in proportion to speed.
- Why: the trail shows where the token came from. The stretch shows the direction and speed in a single still frame.
- Snippet:
```js
ghosts.forEach((g, j) => { const q = tokenAt(t - (j + 1) * 0.07).pos; g.setAttribute("cx", q[0]); g.setAttribute("cy", q[1]); g.setAttribute("opacity", .42 - j * .08); });
const stretch = 1 + Math.min(1.6, speed / 260), angle = Math.atan2(vy, vx) * 180 / Math.PI;
head.setAttribute("rx", 10 * stretch); head.setAttribute("ry", 10 / Math.sqrt(stretch));
group.setAttribute("transform", `translate(${x} ${y}) rotate(${angle})`);
```

**5. Actor colors with a text tag.**
- Rule: one color per actor (for example person amber, model purple, code blue). The arrow takes the color of the actor that sends. Always print the actor word too (`MODEL`, `CODE`).
- Why: the color tells the viewer who acts; the word keeps it readable for color-blind viewers.

### B. Where do I look?

**6. Spotlight and dim.**
- Rule: current step at 100% opacity, finished steps at 80%, future steps at 30%.
- Why: this removes the need to search. The brightest thing is the answer to "where".
```js
node.setAttribute("opacity", beat === k ? 1 : (beat > k ? .8 : .32));
```

**7. Focus reticle.**
- Rule: four pink corner brackets snap around the focal object about half a second into the beat, from 135% size down to 100% with a small overshoot. They sit there until the next beat.
- Why: the snap is an "arrow" that has no direction and always works. It ends the search for what matters.
```js
const q = OVER((s - 0.5) / 0.4);                       // OVER = bezier(.34,1.56,.64,1)
ret.setAttribute("transform", `translate(${cx} ${cy}) scale(${1 + .35 * (1 - q)})`);
```

**8. Centered actor, fixed camera, empty space.**
- Rule: do not pan, zoom or scroll the stage. The main object stays where the reader expects it. Bring information to the viewer: new content appears or lights up in place. Leave empty space around the focus.
- Why: a moving frame hides which things moved. When the frame is still, any motion has meaning.

**9. Entry drop (optional).**
- Rule: start a beat with one small spark or token that falls or flies on a straight, short path and "ignites" the target (a pop and a color change).
- Why: it shows cause and effect in one gesture: this thing started that.

### C. When is it happening?

**10. Anticipate, release, settle.**
- Rule: before the token leaves, the figure leans back about 8 degrees. When it leaves, the figure snaps forward. When the token lands, the target squashes about 6%, then springs to 112% and settles to 100%.
- Why: the lean warns "something is about to go". The spring marks "it arrived". A step with only a slide looks like a glitch.
```js
// target arrival: squash before, damped spring after (a is the arrival time)
let sc = 1;
if (t >= a - .25 && t < a) sc = 1 - .06 * smooth((t - (a - .25)) / .25);
else if (t >= a)           sc = 1 + .12 * Math.exp(-5 * (t - a)) * Math.cos(11 * (t - a));
```

**11. Step counter that swaps.**
- Rule: a small `02 / 04` at the top right. It changes instantly at the start of the beat. No fade.
- Why: an instant swap reads as a "tick" and can be noticed in the corner of the eye.

**12. A timeline strip with phase brackets.**
- Rule: draw a thin time axis with one numbered dot per beat. Dots light up in order. A white playhead sits at `t`. Pink brackets `[ ]` wrap the current beat. A small diamond marks the moment the data lands.
- Why: it shows how much is left and lets the reader scrub to a known spot. It is a fake player bar that is also a map.
```js
head.setAttribute("transform", `translate(${X(t)} ${Y})`);
br.setAttribute("d", `M${a+11},${top}H${a+6}V${bot}H${a+11} M${z-11},${top}H${z-6}V${bot}H${z-11}`);  // [  ]
```

**13. Beat timing.**
- Intro 2 s, then 4 s per step, then a 5 s recap (a 2 s return flight, then the celebration and the pills). Inside a 4 s step: 0 to 0.9 s walk and lean (anticipate), 0.9 to 2.3 s token flight (release), 2.3 to 3.2 s arrival and content (settle), 3.2 to 4 s hold.
- A beat should never carry more than one flight and one new idea. If a step needs more, split it.
- Open the page paused at a moment that shows the most (a token in flight mid-step).

### D. What does it say?

**14. One caption per beat, word by word.**
- Rule: one plain sentence of 12 words or fewer. Each word appears 0.2 s after the last, starting 0.3 s into the beat. Bold sans for the sentence. One key word in accent italic serif.
- Why: the words arrive in the same order as the pictures, so the reader's eyes and the sentence stay in step.
```js
words.forEach((w, i) => w.classList.toggle("on", s >= 0.3 + i * 0.2));   // s = time since the beat began
```

**15. Ticking counters.**
- Rule: a number that grows with the arrival (0 to 12 pages) so the reader sees the quantity build. Tag it `(example)` unless it is measured.

**16. Recap with leader lines.**
- Rule: at the end, bring every step back together. Draw a thin line from each step outward to a numbered label pill. Draw the line first (0.3 s, with `stroke-dashoffset`), then fade in the pill.
- Why: the line shows which label belongs to which part, and the order of arrival repeats the order of the story.
```js
ln.setAttribute("pathLength", 1); ln.setAttribute("stroke-dasharray", `${clamp(s / .3)} 1`);
pill.setAttribute("opacity", clamp((s - .25) / .25));
```

**17. "What to avoid" pills (optional).** Small red pills with an `×` ("anything muddy") state the anti-patterns right on the picture. Use when a page compares a wrong way to a right way.

**18. A clean loop (optional).** If the animation repeats on a loop, make the last frame equal the first, so the loop has no visible seam.

**19. Change-of-state and scale cues .**
- Pause icon over a frozen frame, to mark "stop and look".
- A thin cyan scan line that sweeps across the frame to turn one state into another (finished into rough blocks, before into after).
- Stacked, fanned cards labeled "again" to show repeated tries; a wall of small thumbnails with ticking counters to show scale; a clock (11:52 PM, 3:59 AM) to show elapsed time.
- Use one of these when the story is about change or effort, not for flow.
```js
scan.setAttribute("transform", `translate(0 ${lerp(0, 540, clamp((t - a) / .8))})`);   // sweep a line, and swap the state at its position
```

# The clock

This is the whole engine. Copy it, then fill in `draw`.

```js
const END = 10;                     // seconds on the clock
const STEP_AT = [0, 2, 4, 6, 8];    // start time of each step
let t = 4.5, playing = false, last = 0, raf = 0;
const still = matchMedia("(prefers-reduced-motion: reduce)").matches;

function draw(t) {
  // Set every element from t. Keep no other state here.
}

function loop(now) {
  raf = 0;
  if (playing) {
    t = Math.min(END, t + (now - last) / 1000);
    if (t >= END) playing = false;
  }
  last = now;
  draw(t);
  if (playing) schedule();
}
function schedule() { if (!raf) raf = requestAnimationFrame(loop); }

function seek(v) { t = Math.max(0, Math.min(END, v)); draw(t); }
function play()  { if (still) return; if (t >= END) t = 0; playing = true; last = performance.now(); schedule(); }
function pause() { playing = false; }
function step(d) {
  pause();
  const i = STEP_AT.filter(s => s <= t + 0.001).length - 1;
  seek(STEP_AT[Math.max(0, Math.min(STEP_AT.length - 1, i + d))]);
}
draw(t);
```

## Rules

- `draw(t)` is pure. Scrub is `seek(value)`. Replay is `seek(0)` and `play()`.
- In the scrub handler, read the slider value first. Then stop play and call `seek`. A redraw before the read resets the slider to the old time.
- `requestAnimationFrame` has one call site, in `schedule`. Use no `setInterval`.
- The page opens paused, at a `t` that shows the most.
- Under reduced motion, hide or disable Play. Scrub, Back and Next still work.
- Build SVG elements once. In `draw`, call only `setAttribute` and `classList.toggle`.
- Use `hidden` or an off-screen position for items that are not active yet. Do not rebuild the page on every frame.
- Easing is optional. A smoothstep `g * g * (3 - 2 * g)` makes a dot glide.

## Controls

Put these in one bar that stays at the top. Mark each with `data-ctl`.

| `data-ctl` | Element |
|---|---|
| `play` | Button. Its text toggles between Play and Pause. |
| `scrub` | `<input type="range">` over the whole clock. |
| `back`, `next` | Buttons. Jump to the previous or next step. |
| `restart` | Button. `seek(0)`. |

Show the time as text, for example `t = 4.5 s`, and the current step.

## Tag every number

Wrap each number in an element with `class="num"`, `data-kind` and `data-source`:

```html
<span class="num" data-kind="calculated" data-source="200 + 400 + 800">1,400 ms</span>
```

Style each kind in a different way, and print the kind next to the number or in a legend.

# Stick-figure guide and the one clock

## The stick-figure guide

The figure is the "centered actor" of the animation. It has three jobs: stand where the viewer should look, aim an arm at the moving thing, and look at the next element. It is never decoration.

**Proportions.** All numbers in SVG units on a 960 by 540 stage.

| Part | Size |
|---|---|
| Head | circle, radius 13, stroke 4, no fill (the page color) |
| Torso | 44 long, from hip to neck |
| Upper arm and forearm | 19 and 17 |
| Leg | 40 |
| Line | 4 px, round caps and joins, one color (ink) |
| Eyes | two white circles, radius 3.4, with a black pupil radius 1.6 |
| Hand | small dot, 3.6, in the actor color of what it holds |

Total height is about 130 units, which is a quarter of the stage. Keep the figure the same size in every beat.

**Pose as numbers, not as drawings.** A pose is five numbers: lean, right upper arm, right forearm, left upper arm, left forearm (angles in degrees from straight down, positive toward the direction the figure faces). Blend poses with `mix(a, b, w)` over 0.35 s. Never swap one drawing for another.

```js
const BASE = { lean: 0, R: [12, 10], L: [-12, -10], hop: 0 };
const POSE = {
  idle:      () => ({ ...BASE }),
  holdCard:  () => ({ ...BASE, lean: 2, R: [62, 95] }),        // holds the token out in front
  think:     () => ({ ...BASE, R: [25, 165] }),                // hand near chin
  receive:   () => ({ ...BASE, lean: 2, R: [65, 80] }),        // arm out, palm open
  celebrate: t  => ({ lean: 0, R: [125, 140], L: [-125, -140], hop: Math.abs(Math.sin(t * 6)) * 9 }),  // wide V, hands clear of the head
  point:     (tx, ty, x) => { const a = Math.atan2(tx - x, ty - SH_Y) * 180 / Math.PI;
                              return { ...BASE, lean: 4, R: [a - Math.min(30, Math.max(0, a - 60)), a] }; },  // bend the elbow away from the head
};
```

**Pointing.** The arm angle is computed from the target, not chosen by hand: `atan2(dx, dy)` from the shoulder to the thing. During a flight, the target is the token. After it lands, the target is the node. Leave a 3-unit neck gap between shoulder and head, and bend the upper arm away from the head on steep angles. Raised arms must stay at least 16 units from the head center, or they read as horns.

**Gaze.** Move the pupils toward the target by 1.7 units and shift the whites by 1.5. This is the cheapest and strongest "look here" cue. The eyes follow the token while it flies, rest on the node when it lands, and look at the viewer only in the last beat.

**Walking.** Move the figure along the ground to stand left of the arrow it launches, so the pointing arm is a clear diagonal and does not hide behind the head. Make leg swing a function of distance, not time, so the legs stop when the figure stops:
```js
const amp = clamp(Math.abs(velocity) / 90), ph = x * 0.14;
legs = [5 + amp * 30 * Math.sin(ph), -5 - amp * 30 * Math.sin(ph)];
```

**Pose map (guide).**

| Moment | Pose | Gaze |
|---|---|---|
| Intro | holdCard | the first node |
| Walk to a new spot | idle with leg swing | the next node |
| Token in flight | point, following the token | the token |
| Token landed (model step) | think, with a "…" bubble | the node |
| Token landed (code step) | point at the node | the node |
| Return of the answer | receive | the token |
| Recap | celebrate, small hop | out at the viewer |

## One clock

One clock drives the page. `draw(t)` is a pure function: given `t`, it sets every attribute and keeps no other state.

```js
const END = 23, STEP_AT = [0, 2, 6, 10, 14, 18];     // beat start times
let t = 7.6, playing = false, last = 0, raf = 0;
const still = matchMedia("(prefers-reduced-motion: reduce)").matches;

function loop(now) { raf = 0; if (playing) t = Math.min(END, t + (now - last) / 1000); last = now; draw(t); if (playing && t < END) schedule(); }
function schedule() { if (!raf) raf = requestAnimationFrame(loop); }
function seek(v)  { t = clamp(v, 0, END); draw(t); }
function play()   { if (still) return; if (t >= END) t = 0; playing = true; last = performance.now(); schedule(); }
function pause()  { playing = false; }
function step(d)  { pause(); const i = STEP_AT.filter(s => s <= t + .001).length - 1; seek(STEP_AT[clamp(i + d, 0, STEP_AT.length - 1)]); }
```

Rules:
- Play, pause, scrub, back, next and restart only change `t`.
- Build the SVG once. In `draw`, only call `setAttribute` and `classList.toggle`.
- Derived values (token position, pose, figure x) are functions of `t`. Compute speed by sampling `t ± 0.02`. Never keep a velocity variable.
- One `requestAnimationFrame` call site. No `setInterval`, no timeout chains.
- To record a video, call `seek(i / fps)` for each frame and take a screenshot. The result is exact.
- Mark controls with `data-ctl="play|back|next|restart|scrub"`. Show `t = 7.6 s · step 2 of 4` as text.

**Easing.** Use CSS-equivalent curves written in JS: overshoot `bezier(.34,1.56,.64,1)` for arrivals and the reticle, and `bezier(.5,0,.2,1)` for travel.

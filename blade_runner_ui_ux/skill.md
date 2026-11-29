---
name: blade-runner-ui
description: Team UI standard for building software in a Blade Runner (1982 / 2049) inspired style. Use when designing, building or reviewing any screen, component, dashboard, form, table or theme that should follow this analog-future, worn-instrument look. Covers tokens, type, layout, components, motion, sound by device type, accessibility and a review checklist. Not for generic neon cyberpunk.
---

# Blade Runner UI: team standard

**Idea:** the product feels like a dependable instrument that has been in service for years. Atmosphere comes from colour, type, rules and the way things move. It never costs the user legibility or speed.

**Must** rules block a merge. **Should** rules can be broken with a reason written in the pull request.

## 1. Before building

Answer in the ticket or pull request:

1. What one task or question does this screen serve?
2. What is the primary work area?
3. Is it `product` (people use it to get work done) or `showcase` (landing page, demo, splash)? Default to `product`.

Do not use this style, beyond its colour and type tokens, for life-safety alarms, screens read in direct sunlight, long-form reading or printed output. It is dark-only; a light theme needs separate design work.

## 2. Must rules

1. Meet WCAG 2.2 AA. Text 4.5:1; control borders, icons and focus rings 3:1.
2. Use tokens. No raw hex, font names or durations in component code.
3. Hue means status. Never use a status colour for decoration, and never use colour alone: pair it with a word or shape.
4. No grain, scanlines, blur, bloom or chromatic offset over text, tables or controls.
5. Every value on screen is real. No decorative serials, coordinates or readouts.
6. Use native elements for buttons, links, inputs and tables, with visible focus.
7. Work at 320px width without page-level horizontal scroll. Wide tables scroll inside their own container.
8. Respect reduced motion. Nothing flashes more than 3 times per second.
9. Animation never delays input or hides a result.
10. Sound is off until the user turns it on, and is never the only signal.

## 3. Tokens

Choose **one theme per product**, not per screen. `precinct` suits records, jobs and status boards. `lab` suits analysis, imagery and search.

```css
:root{ /* precinct (default) */
  --bg:#06101A; --surface:#0C1A28; --ink:#B7D3E6; --dim:#7E9DB6;
  --ok:#7FD99A; --warn:#F2B84B; --error:#FF8577; --info:#8FB8FF;
  --font-ui:"IBM Plex Sans",system-ui,sans-serif;
  --font-data:"IBM Plex Mono",ui-monospace,monospace;
  --font-label:"Barlow Condensed","Arial Narrow",sans-serif;
  --s1:4px; --s2:8px; --s3:16px; --s4:24px; --s5:40px;
  --fast:100ms; --move:240ms;
  color-scheme:dark;
}
[data-theme="lab"]{--bg:#071111;--surface:#0E1C1C;--ink:#BFE9E4;--dim:#78AAA7}
```

These colours are our own choices, not samples from the films. Any new colour pair must be contrast-checked on both `--bg` and `--surface`.

## 4. Type

| Role | Family | Size | Case |
|---|---|---|---|
| Body, help, errors | `--font-ui` | 14-16px | sentence |
| Data, IDs, times, numbers | `--font-data`, tabular figures | 14px | as stored |
| Field and section labels | `--font-label`, tracking 0.12em | 13px | uppercase, 3 words or fewer |
| Screen title | `--font-label` | 24-28px | uppercase |
| Inputs | `--font-ui` | 16px (avoids iOS focus zoom) | sentence |

Minimum 13px anywhere. Self-host the fonts (all listed are SIL OFL) and confirm they render: a missing font fails silently.

## 5. Layout

- 4/8px spacing from the tokens. 1px rules in `--dim` separate regions. Square corners, no drop shadows.
- Should: one dominant work area, a narrow side column for context, a status strip for system state. On narrow screens the work area comes first.
- Should: use space and rules before adding a boxed panel.
- Tick marks, crop marks and index tabs are allowed only when they measure, count or navigate something.
- Density follows the task: compact for comparing records, roomy for entering them.

## 6. Components

```css
body{margin:0;background:var(--bg);color:var(--ink);font:15px/1.5 var(--font-ui)}
.label{font:500 13px var(--font-label);letter-spacing:.12em;text-transform:uppercase;color:var(--dim)}
.data{font:14px var(--font-data);font-variant-numeric:tabular-nums;white-space:nowrap}
button,input,select{min-height:44px;border-radius:0;font:16px var(--font-ui)}
button{padding:0 var(--s3);cursor:pointer;background:transparent;color:var(--ink);border:1px solid var(--dim);transition:background var(--fast),color var(--fast)}
button.primary{background:var(--ink);border-color:var(--ink);color:var(--bg);font-weight:600}
button:hover:not(:disabled){background:var(--ink);color:var(--bg)}
button.primary:hover:not(:disabled){background:transparent;color:var(--ink)}
button:disabled{border-style:dashed;color:var(--dim);cursor:not-allowed}
input,select{background:var(--surface);color:var(--ink);border:1px solid var(--dim);padding:0 var(--s2)}
:focus-visible{outline:2px solid var(--ink);outline-offset:2px}
[aria-invalid="true"]{border-color:var(--error)}
.error-text{color:var(--error)}
.table-wrap{overflow-x:auto}
table{width:100%;border-collapse:collapse}
th,td{text-align:left;padding:var(--s2) var(--s3) var(--s2) 0;border-bottom:1px solid color-mix(in srgb,var(--dim) 40%,transparent)}
th.num,td.num{text-align:right}
.status{font:500 13px var(--font-label);letter-spacing:.12em;text-transform:uppercase;white-space:nowrap}
.status::before{content:"■ " / ""}
.status.ok{color:var(--ok)} .status.warn{color:var(--warn)} .status.error{color:var(--error)} .status.info{color:var(--info)}
@media (prefers-reduced-motion:reduce){*,*::before,*::after{animation:none!important;transition:none!important}}
```

| Component | Rules |
|---|---|
| Button | One primary per view. Label is a verb. Destructive actions say what is destroyed and offer confirm or undo. |
| Form | Visible label above each field; placeholder is not a label. Error text sits by the field, says how to fix it and is linked with `aria-describedby`. Keep input after a failure. |
| Table | Numbers right-aligned. Sticky header for long lists. Sort state shown with a symbol and `aria-sort`. |
| Status | Fixed vocabulary across the product, always text plus colour. |
| Dialog | Native `dialog`. Focus moves in, Escape closes, focus returns. |
| Chart | Direct labels and units. Distinguish series by line style or marker as well as colour. |

**Every data component ships five states:** loading, empty, populated, error and stale or offline. Each says what happened and what to do next.

## 7. Motion

Mechanical and brief: things index, seat and focus. Acknowledge input within `--fast`; complete transitions within `--move`.

- Allowed: a detent step for paging, a short focus-in for a newly opened image, a line-by-line reveal for new results (never delaying access).
- Not allowed: typewriter text, idle glitching, looping decoration beside work, boot sequences before a task.
- Waiting: show real progress if known, otherwise a plain indicator with a text label.

## 8. Sound

Sound makes the product feel like a machine: small relays, detents, lenses seating, short electronic tones. In the films it blends into the room more than it announces itself. 2049's sound team layered delicate mechanical detail for devices and gave its archive and bone-scanning machines their own physical movement. Keep ours quiet, short and tied to something that happened.

### Device type

Choose **one device type per product** (or per clearly separate tool). It sets the voice; the event patterns stay the same everywhere, so users learn them once.

| Device type | `device` | Use for | Voice |
|---|---|---|---|
| Records terminal | `terminal` | data entry, admin, command tools | thin square-wave tones, dry clicks |
| Optical reader | `reader` | image viewing, inspection, search | pure tones, lens servo and seat |
| Card archive | `archive` | lists, files, job history | soft low tones, ratchet detents |
| Comms unit | `comms` | messaging, calls, notifications | narrow telephone-like band |
| Field unit | `field` | mobile, vehicle, on-site tools | rough tones that cut through, slight hiss |

### Events

| Event | When | Pattern |
|---|---|---|
| `press` | a primary action only | one tick |
| `confirm` | an action succeeded | two notes rising |
| `warn` | needs attention, can continue | two notes level |
| `error` | an action failed | two low notes falling |
| `notify` | something arrived unprompted | one longer note |
| `step` | paging or moving one item | detent click |
| `seat` | zoom or focus lands | short sweep, then a knock |

### Rules

- **Must:** off by default, with a visible mute and volume setting that persists.
- **Must:** every sound has a visible equivalent. Screen reader announcements still work with sound on or off.
- **Must:** no audio before a user gesture. Anything that plays for more than 3 seconds needs its own stop or volume control.
- **Must:** UI sounds last 400ms or less. One action makes one sound; a bulk action makes one summary sound.
- **Must:** nothing may resemble a fire, evacuation or emergency signal: no sirens, sweeping alarms, repeating alerts or three-pulse patterns.
- **Must:** original or properly licensed audio only. No sounds or music sampled, processed or closely imitated from the films, series or games.
- **Should:** no sound on hover, typing, scrolling or page load.
- **Should:** no ambient loop in `product` mode. In `showcase`, ambience is opt-in.

### Reference engine

Synthesised in the browser, so there are no audio files to license. Treat the values as a starting point and tune them by ear on the target hardware, including phone speakers.

```js
export const DEVICES = {
  terminal: {wave:"square",   base:880, cut:3200, click:2500, hiss:0},
  reader:   {wave:"sine",     base:660, cut:6000, click:4000, hiss:0},
  archive:  {wave:"triangle", base:440, cut:2200, click:1400, hiss:0},
  comms:    {wave:"sine",     base:560, cut:1800, click:1200, hiss:0},
  field:    {wave:"sawtooth", base:700, cut:2400, click:1800, hiss:.015},
};
// [start seconds, semitones from base, length seconds]
const TONES = {
  press:[[0,12,.025]], confirm:[[0,0,.07],[.09,7,.11]], warn:[[0,3,.09],[.15,3,.09]],
  error:[[0,-5,.12],[.14,-12,.18]], notify:[[0,5,.28]],
};

function env(ctx, dest, t, len, peak){
  const g = ctx.createGain();
  g.gain.setValueAtTime(0, t);
  g.gain.linearRampToValueAtTime(peak, t + .004);
  g.gain.exponentialRampToValueAtTime(.0001, t + len);
  g.connect(dest); return g;
}
function tone(ctx, dest, d, t, freq, len, peak=.16, endFreq=freq){
  const o = ctx.createOscillator(), f = ctx.createBiquadFilter();
  o.type = d.wave; f.type = "lowpass"; f.frequency.value = d.cut;
  o.frequency.setValueAtTime(freq, t);
  o.frequency.exponentialRampToValueAtTime(endFreq, t + len);
  o.connect(f).connect(env(ctx, dest, t, len, peak));
  o.start(t); o.stop(t + len);
}
function noise(ctx, dest, t, freq, len, peak){
  const b = ctx.createBuffer(1, Math.ceil(ctx.sampleRate * len), ctx.sampleRate);
  const x = b.getChannelData(0);
  for (let i = 0; i < x.length; i++) x[i] = Math.random() * 2 - 1;
  const n = ctx.createBufferSource(), f = ctx.createBiquadFilter();
  n.buffer = b; f.type = "bandpass"; f.frequency.value = freq; f.Q.value = 3;
  n.connect(f).connect(env(ctx, dest, t, len, peak)); n.start(t);
}
export function schedule(ctx, dest, device, event, t){
  const d = DEVICES[device];
  if (event === "step") return noise(ctx, dest, t, d.click, .03, .5);
  if (event === "seat") {
    tone(ctx, dest, d, t, d.base * .5, .18, .06, d.base);
    noise(ctx, dest, t + .19, d.click * .5, .05, .6);
    return;
  }
  for (const [at, semi, len] of TONES[event])
    tone(ctx, dest, d, t + at, d.base * 2 ** (semi / 12), len);
  if (d.hiss) noise(ctx, dest, t, d.cut, .08, d.hiss);
}

export function createSound(device){
  const KEY = "ui-sound";
  let prefs = {on:false, volume:.5}, ctx, master, last = 0;
  try { prefs = {...prefs, ...JSON.parse(localStorage.getItem(KEY))}; } catch {}
  const save = () => { try { localStorage.setItem(KEY, JSON.stringify(prefs)); } catch {} };
  const unlock = () => {            // call from a click or key press
    if (!ctx) { ctx = new AudioContext(); master = ctx.createGain(); master.connect(ctx.destination); }
    master.gain.value = prefs.volume;
    if (ctx.state === "suspended") ctx.resume();
  };
  return {
    get prefs(){ return {...prefs}; },
    set(next){ prefs = {...prefs, ...next}; save(); if (prefs.on) unlock(); },
    unlock,
    play(event){
      if (!prefs.on || !ctx || ctx.state !== "running") return;
      const now = performance.now();
      if (now - last < 100) return;
      last = now;
      schedule(ctx, master, device, event, ctx.currentTime + .005);
    },
  };
}
```

If sound was left on from an earlier visit, call `unlock()` on the first click or key press.

## 9. Atmosphere

In `product` mode, texture and imagery live only where there is no text or control: sign-in art, empty-state illustration, image viewers. Imagery should feel optical and organic (macro, contour, cellular, film grain) and load after the interface is usable. Never apply a filter to an image the user needs to inspect accurately.

In `showcase` mode only, you may add grain, vignette, scanlines, bloom, lens-style transitions and a large hero. Must rules 1, 6, 7, 8, 9 and 10 still apply, and text stays free of distortion.

## 10. Originality and licensing

"Blade Runner" is our internal name for a design direction. Do not use the name, film logos, in-film brands, character likenesses, dialogue, music, stills or recreated screens in shipped product or marketing without a licence. Invent our own marks and names.

## 11. Avoid

Magenta-cyan gradients, glow everywhere, hexagon grids, HUD rings that measure nothing, glassmorphism, rounded card grids, Orbitron-style fonts, random glyphs or untranslated decorative script, fake code.

## 12. Review checklist

- [ ] Task and primary work area are stated, and obvious on screen.
- [ ] Only tokens used; one theme.
- [ ] Automated accessibility check passes (e.g. axe-core).
- [ ] Keyboard-only run through the task works, focus always visible.
- [ ] Checked at 320px and desktop width, and at 200% zoom.
- [ ] All five data states built and seen.
- [ ] Reduced motion checked.
- [ ] Task works with sound off; with sound on, one action makes one short sound.
- [ ] Greyscale view: status is still readable.
- [ ] Each decoration removed in turn; anything not missed stays removed.

Automated tools catch only part of accessibility, so the manual checks are not optional.

**When this standard does not cover a case,** choose the plainer, more legible option and propose an addition. Fix a repeated problem in the tokens or shared component, not screen by screen.

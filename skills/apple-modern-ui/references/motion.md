# Motion and interaction

## 9. Motion (Motion + anime.js)

### 9.1 Philosophy and the frequency filter

Motion explains: what changed, where it came from, what happens on press. If an animation explains nothing and gives no feedback, it doesn't exist.

| How often the user sees it | Example | Decision |
|---|---|---|
| 100+ times a day | hotkeys, command palette, in-app tab switching, typing | no animation (at most 120 ms on color or opacity) |
| dozens of times | hover, list navigation, toggles | minimal: 120–180 ms |
| occasionally | menus, modals, sheets, toasts | standard: 180–450 ms |
| rarely | hero, onboarding, successful purchase | "delight" allowed: 600–1200 ms, one scene |

- Never delay keyboard feedback or animate focus appearance. Optional brief state transitions may serve any input when they preserve context and honor reduced motion.
- Feedback under 100 ms, on `pointerdown` (`:active`), not after `click`.
- Everything is interruptible: input isn't blocked during animation; a new animation starts from the current value.
- The exit retraces the enter path, 25–40 % faster, also `ease-out`.
- Motion is never the only carrier of information.

### 9.2 Choosing the tool: the cheapest one that does the job

| Task | Tool |
|---|---|
| hover, press, color, background | CSS `transition` on the specific properties. Keep focus immediate. |
| Popover, dialog, toast entry | CSS `@starting-style` + `transition-behavior: allow-discrete` |
| Hero first load, loading indicators | CSS `@keyframes` |
| Programmatic animation without a library | WAAPI `element.animate()` |
| React: mount/unmount, layout, shared element, gestures, scroll-linked, springs | **Motion** (`motion/react`) |
| Vanilla: in-view entry, scroll, springs, stagger | **Motion** (`motion`: `animate`, `inView`, `scroll`, `stagger`, `hover`, `press`) |
| Splitting text into lines and words, SVG drawing and morphing, complex timelines, counters | **anime.js v4** (`splitText`, `createDrawable`, `morphTo`, `createTimeline`) |
| Page and state transitions | View Transitions API (CSS); Motion `animateView` |
| GSAP | only if the project already uses GSAP. Never mix three engines in one component |

- One element is animated by one engine.
- React: preserve the installed animation engine and version. For a new Motion installation, use its documented `motion/react` or server-compatible entry point. Do not install both packages or migrate a working `framer-motion` project merely for this recipe. Verify APIs against the installed release.
- Bundle: in large apps use `LazyMotion` + `domAnimation` (or `domMax` for layout and drag) and the `m` component instead of `motion`.
- Import anime.js per module (`import { animate } from "animejs"` tree-shakes); for simple hardware-accelerated animations there is the light `waapi.animate`.

### 9.3 Motion tokens

```css
:root {
  --ease-out:      cubic-bezier(0.23, 1, 0.32, 1);      /* UI: enters, hover, menus (< 600 ms) */
  --ease-out-expo: cubic-bezier(0.16, 1, 0.3, 1);       /* reveals, headline lines (≥ 600 ms) */
  --ease-in-out:   cubic-bezier(0.77, 0, 0.175, 1);     /* on-screen movement, morphs, drawers */
  --ease-drawer:   cubic-bezier(0.32, 0.72, 0, 1);      /* sheet, drawer (iOS-like) */
  --ease-soft:     cubic-bezier(0.33, 1, 0.68, 1);      /* slow photo scale and drift */
  --ease-exit:     cubic-bezier(0.55, 0.055, 0.675, 0.19); /* only for "leaving for good", ≤ 200 ms */

  --dur-press: 120ms;  --dur-hover: 180ms;  --dur-ui: 240ms;    --dur-overlay: 320ms;
  --dur-sheet: 450ms;  --dur-reveal: 800ms; --dur-open: 1100ms;
  --stagger-line: 90ms; --stagger-item: 60ms; --stagger-char: 24ms;
}
```

```ts
// motion-tokens.ts (Motion)
export const ease = {
  out: [0.23, 1, 0.32, 1],
  outExpo: [0.16, 1, 0.3, 1],
  inOut: [0.77, 0, 0.175, 1],
  drawer: [0.32, 0.72, 0, 1],
} as const;

export const spring = {
  ui:    { type: "spring", bounce: 0,   visualDuration: 0.3 },  // icons, toggles, menus
  move:  { type: "spring", bounce: 0,   visualDuration: 0.4 },  // layout, layoutId
  sheet: { type: "spring", bounce: 0,   visualDuration: 0.5 },  // sheet, drawer
  flick: { type: "spring", bounce: 0.2, visualDuration: 0.45 }, // only after a fling with momentum
} as const;
```

```js
// anime-tokens.js (anime.js v4)
import { cubicBezier, spring } from "animejs";
export const animeEase = {
  out: cubicBezier(0.23, 1, 0.32, 1),
  outExpo: "outExpo",
  inOut: cubicBezier(0.77, 0, 0.175, 1),
  ui: spring({ bounce: 0, duration: 300 }),   // duration: perceived duration, ms
};
```

**Curves:** enter and exit `ease-out`; moving or morphing an already visible element `ease-in-out`; color change `ease`; constant motion (progress) `linear`. **No `ease-in` in UI** (except a deliberately brief final departure using `--ease-exit`). Don't use the stock `cubic-bezier(.4, 0, .2, 1)` or springs with overshoot.

**Springs:** no bounce by default (`bounce: 0`). `bounce` 0.15–0.2 only after a gesture with momentum (flinging a sheet, swiping a card). For computed values use `visualDuration`: it sets the time until the visual stop.

| What | Duration | Curve |
|---|---|---|
| Press (`scale(0.97)`) | 120 ms | `--ease-out` |
| Hover: color, background | 180 ms | `ease` |
| Tooltip | 120–180 ms, subsequent ones instant | `--ease-out` |
| Menu, popover, select | 180 enter / 120 exit | `--ease-out`, origin at the trigger |
| Icon swap, toggle, segment | `spring.ui` | — |
| Accordion (`grid-template-rows: 0fr → 1fr`) | 240–320 ms | `--ease-in-out` |
| Modal | 240–320 enter / 180–200 exit | `--ease-out` |
| Sheet, drawer | 450 ms or `spring.sheet` | `--ease-drawer` |
| Toast | 320 enter / 200 exit | `--ease-out` |
| Section reveal | 700–900 ms | `--ease-out-expo` |
| Hero sequence | ≤ 1200 ms in total | `--ease-out-expo` |
| Image "opening" (`clip-path`) | 1000–1300 ms | `--ease-in-out` + scale `--ease-soft` |
| Page transition | old 200 / new 380 (+60 ms) | `--ease-out` |

**Distances and steps:**

- Rise on entry 12–32 px (4–8 px in UI), never more than 40 px.
- Scale from 0.95–0.98, never from 0 and never below 0.9.
- Blur on entry at most 8 px (4 px for icons), never on body text.
- Stagger: lines 80–110 ms, items 50–70 ms, characters 20–40 ms (only for 1–3 words). At most 4–6 steps; the whole sequence lasts at most ~500 ms beyond the item duration. Don't stagger frequent elements.
- Opacity never lingers below 0.2 for more than a few frames; a scrim dims at least 40 %.

### 9.4 Motion budget

Treat these as upper bounds for expressive motion. Ordinary control feedback and clear focus states stay available at every level.

| Situation | Useful motion |
|---|---|
| Frequent work, reading, comparison | Immediate feedback. Preserve the eye's position and keep values still enough to compare. |
| A change of context | Carry a selected object into its detail view or expand the control that owns the new content. Reverse cleanly on return. |
| An explanation that depends on movement | Consider one composed sequence driven by the relevant action. Hold still while the user reads. If a 3D scene already leads, coordinate with it and leave competing DOM movement out. |

The following techniques are optional. Pick one only if it makes the change easier to follow. A page can ship with no entrance animation or scroll scene. Respect reduced motion and keep all essential information available at rest.

1. **Opening emphasis** on a short heading or image (R2). For a specifically directed masked heading see R9.
2. **"Opening window":** framed media with a radius expands to full-bleed over one screen of scroll (R11).
3. **Sticky scene:** the product holds in place while text blocks replace each other.
4. **Phrase fill:** a large statement fills with color as you scroll (from 45 % to 100 % brightness).
5. **Running numbers:** real values only (R12).
6. **Carried image:** an image "moves" onto the next page (R13).
7. **Horizontal gallery** on `scroll-snap`, without scroll hijacking.

### 9.5 Recipes

**R1. JS gate and safety net.** Reserve reveals for optional noninteractive detail. Keep the heading, reading text, controls and primary subject visible. The timeout restores visibility if initialization stalls.

```html
<html lang="en" class="no-js">
<head>
  <script>
    document.documentElement.classList.replace("no-js", "js");
    setTimeout(function () {
      if (!window.__motionReady) document.documentElement.classList.add("motion-failsafe");
    }, 2500);
  </script>
```

```css
@media (prefers-reduced-motion: no-preference) {
  .js [data-reveal]:not([data-inview]) { opacity: 0; transform: translateY(24px); }
}
.motion-failsafe [data-reveal], .js [data-reveal]:focus-within { opacity: 1 !important; transform: none !important; transition: none !important; }
```

Use the [observer and fallback](static-starter.md#225-reveal-without-a-library) to set `data-inview`. Set `window.__motionReady = true` after every observer is attached. If initialization cannot complete, leave the failsafe active. In Next.js use the project’s approved pre-hydration script mechanism and CSP.

**R2. Optional opening gesture in CSS.** Use sparingly when a short title benefits from a change of emphasis. Keep meaningful text visible from first paint. Let real copy wrap naturally. For a product-led opening, a small settling motion on a cropped image can serve the same purpose. Choose the relevant element. Keep the action immediately usable.

```css
@media (prefers-reduced-motion: no-preference) {
  .opening-title[data-emphasis] {
    animation: title-settle 420ms var(--ease-out);
  }
  .opening-image[data-emphasis] {
    animation: image-settle 700ms var(--ease-soft);
  }
}
@keyframes title-settle { from { transform: translateY(.12em); } }
@keyframes image-settle { from { transform: scale(1.025); } }
```

Check that the crop still protects the subject, focus and legibility during the transition. Leave a comparison, a reading flow or an already moving 3D view still in the DOM. For an explicitly requested masked display sequence, see R9 and test wrapping at zoom.

**R3. Reveal on scroll.** Both variants use the CSS below with R1. Mark each item visible individually so a short final section can appear even at the end of the page. Reduced motion leaves every item visible, including when the preference changes.

Vanilla (Motion):

```js
import { inView } from "motion";

const stop = inView("[data-reveal]", (item) => {
  item.setAttribute("data-inview", "");
});
window.__motionReady = true;
// For routed pages, call stop() on unmount.
```

React (SSR-safe: content is visible without JS because only CSS under `.js` hides it):

```tsx
"use client";
import { useRef } from "react";
import { useInView } from "motion/react";

export function Reveal({ children, index = 0 }: { children: React.ReactNode; index?: number }) {
  const ref = useRef<HTMLDivElement>(null);
  const inView = useInView(ref, { once: true });
  return (
    <div ref={ref} data-reveal data-inview={inView || undefined} style={{ "--i": index } as React.CSSProperties}>
      {children}
    </div>
  );
}
```

```css
@media (prefers-reduced-motion: no-preference) {
  .js [data-reveal] {
    transition: opacity var(--dur-reveal) var(--ease-out-expo), transform var(--dur-reveal) var(--ease-out-expo);
    transition-delay: calc(clamp(0, var(--i, 0), 5) * var(--stagger-item));
  }
  .js [data-reveal][data-inview] { opacity: 1; transform: none; }
}
```

`initial={{ opacity: 0 }}` on a server-rendered `motion.div` hides content if JS fails. Use it only in client components that appear after hydration (dialog contents, tabs).

**R4. Press and hover.**

```css
.btn {
  touch-action: manipulation;
}
@media (hover: hover) and (pointer: fine) {
  .btn--primary:enabled:hover { background-color: var(--accent-hover); }
  .btn--secondary:enabled:hover { background-color: var(--fill-2); }
}
.btn--primary:enabled:active { background-color: var(--accent-pressed); }
.btn--secondary:enabled:active { background-color: var(--fill-2); }
@media (prefers-reduced-motion: no-preference) {
  .btn { transition: transform var(--dur-press) var(--ease-out); }
  .btn:enabled:active { transform: scale(0.97); }
}
```

For a Motion button, use `whileTap={reduce ? undefined : { scale: 0.97 }}` with `useReducedMotion()`. Keep the pressed state visible without scale. Link variants need their own link selectors.

**R5. Optional copy feedback for a verified CLI command.**

```tsx
"use client";
import { useEffect, useRef, useState } from "react";
import { AnimatePresence, motion, useReducedMotion } from "motion/react";
import { Check, Copy } from "lucide-react";

const swap = {
  initial: { opacity: 0, scale: 0.95 },
  animate: { opacity: 1, scale: 1 },
  exit:    { opacity: 0, scale: 0.95 },
};

export function CommandField({ command }: { command: string }) {
  const reduce = useReducedMotion();
  const [status, setStatus] = useState<"idle" | "copied" | "error">("idle");
  const timer = useRef<ReturnType<typeof setTimeout> | null>(null);
  const request = useRef(0);
  useEffect(() => () => {
    request.current++;
    if (timer.current) clearTimeout(timer.current);
  }, []);

  async function copy() {
    const id = ++request.current;
    if (timer.current) clearTimeout(timer.current);
    setStatus("idle");
    try {
      await navigator.clipboard.writeText(command);
      if (id !== request.current) return;
      setStatus("copied");
      timer.current = setTimeout(() => setStatus("idle"), 1800);
    } catch {
      if (id === request.current) setStatus("error");
    }
  }

  return (
    <div className="command glass-media">
      <code translate="no">{command}</code>
      <button type="button" className="command__copy" onClick={copy} aria-label="Copy command">
        <AnimatePresence mode="popLayout" initial={false}>
          <motion.span
            key={status === "copied" ? "check" : "copy"}
            aria-hidden="true"
            {...(reduce ? {} : swap)}
            transition={{ duration: reduce ? 0 : 0.16 }}
            style={{ display: "inline-flex" }}
          >
            {status === "copied" ? <Check size={18} strokeWidth={2} /> : <Copy size={18} strokeWidth={1.75} />}
          </motion.span>
        </AnimatePresence>
      </button>
      <span role="status" className={status === "error" ? undefined : "sr-only"}>
        {status === "copied" ? "Command copied" : status === "error" ? "Could not copy. Select the command manually" : ""}
      </span>
    </div>
  );
}
```

If the command can change, render `<CommandField key={command} command={command} />` so a past copy result cannot describe another command.

**R6. Menu and popover** (origin at the trigger, 180 ms enter, 120 ms exit, interruptible). Keep the opening instant when it would hide or delay keyboard focus.

```css
@media (prefers-reduced-motion: no-preference) {
/* Native popover */
.menu {
  transform-origin: top center;
  transition: opacity 180ms var(--ease-out), transform 180ms var(--ease-out),
              overlay 180ms allow-discrete, display 180ms allow-discrete;
}
.menu:not(:popover-open) { opacity: 0; transform: scale(.96) translateY(-4px); transition-duration: 120ms; }
@starting-style { .menu:popover-open { opacity: 0; transform: scale(.96) translateY(-4px); } }

/* Base UI */
.popup { transform-origin: var(--transform-origin); transition: opacity 180ms var(--ease-out), transform 180ms var(--ease-out); }
.popup[data-starting-style], .popup[data-ending-style] { opacity: 0; transform: scale(.96); }
.popup[data-ending-style] { transition-duration: 120ms; }

/* Radix */
.radix-menu { transform-origin: var(--radix-dropdown-menu-content-transform-origin); }
}
```

- Modal dialogs are the exception: they appear centered, origin not at the trigger.
- Hover navigation menus: open after 80–120 ms, close 200–300 ms after the pointer leaves, plus click, Enter and Space. Esc closes and returns focus to the trigger.

**R7. Segmented control** (shared element via `layoutId`, unique per instance).

Place this group in a `fieldset` with a descriptive `legend`. Use the radio styles from Segmented control in `components.md`. The checked border remains immediate even while the optional thumb moves.

```tsx
"use client";
import { useId } from "react";
import { motion, useReducedMotion } from "motion/react";

export function Segmented({ options, value, onChange }: {
  options: { id: string; label: string }[]; value: string; onChange: (id: string) => void;
}) {
  const uid = useId();
  const reduce = useReducedMotion();
  return (
    <div className="segmented">
      {options.map((o) => (
        <label key={o.id} className="segmented__item">
          {value === o.id && !reduce && (
            <motion.span aria-hidden="true" layoutId={`${uid}-thumb`} className="segmented__thumb"
              transition={{ type: "spring", bounce: 0, visualDuration: 0.3 }} />
          )}
          <input type="radio" name={uid} value={o.id} checked={value === o.id}
            onChange={() => onChange(o.id)} />
          <span className="segmented__label">{o.label}</span>
        </label>
      ))}
    </div>
  );
}
```

```css
.segmented__thumb {
  display: none;
  position: absolute; inset: 0; pointer-events: none;
  border-radius: var(--radius-pill); background: light-dark(var(--surface), var(--fill-2));
}
.segmented__label { position: relative; }
@media (prefers-reduced-motion: no-preference) and (forced-colors: none) {
  .segmented__thumb { display: block; }
  .segmented .segmented__thumb + input:checked + span { background: transparent; }
}
```

For an existing accessible primitive, retain its keyboard and selection logic. Add only the decorative thumb.

**R8. Header turns to glass after scrolling starts.** Use the complete `.glass` rule from `layout-glass.md`. Keep an opaque header until the observer runs. Apply the effect only where the foreground remains legible.

```html
<div id="top-sentinel" aria-hidden="true" style="position:absolute;top:0;width:1px;height:1px"></div>
```

```js
const header = document.querySelector(".site-header");
const sentinel = document.getElementById("top-sentinel");
if (header && sentinel && "IntersectionObserver" in window) {
  const observer = new IntersectionObserver(([entry]) => {
    header.dataset.scrolled = String(!entry.isIntersecting);
    header.classList.toggle("glass", !entry.isIntersecting);
  });
  observer.observe(sentinel);
  // For routed pages, call observer.disconnect() on unmount.
}
```

```css
.site-header:not(.glass) { background-color: var(--surface); color: var(--ink); }
```

In React the same via `useScroll` + `useMotionValueEvent(scrollY, "change", (y) => setScrolled(y > 8))`: state changes only when the threshold is crossed.

**R9. Section heading lines from under a mask** (anime.js `splitText`, re-splits on resize).

```js
import { animate, createScope, onScroll, splitText, stagger } from "animejs";

const scope = createScope({
  mediaQueries: { reduce: "(prefers-reduced-motion: reduce)" },
}).add((self) => {
  if (self?.matches.reduce) return; // self is typed as optional in anime.js 4
  const splits = [...document.querySelectorAll("[data-split-lines]")].map((el) => {
    const split = splitText(el, { lines: { wrap: "clip" } });
    split.addEffect(({ lines }) =>
      animate(lines, {
        y: ["105%", "0%"],
        duration: 800,
        ease: "outExpo",
        delay: stagger(90),
        autoplay: onScroll({ target: el, enter: "85% top", repeat: false }),
      })
    );
    return split;
  });
  return () => splits.forEach((s) => s.revert());
});
// SPA: scope.revert() on unmount
```

```css
[data-split-lines] [data-line] { padding-block-end: .1em; }
[data-split-lines] span:has(> [data-line]) { margin-block-end: -.1em; }
```

`splitText` keeps accessible text for screen readers by default. `enter: "85% top"` means "the heading's top reached 85 % of the viewport height".

**R10. Drawing a Lucide icon** (rare success moment only).

```js
import { animate, createDrawable } from "animejs";
// <svg class="lucide lucide-check success-icon">…<path d="M20 6 9 17l-5-5"/></svg>
if (matchMedia("(prefers-reduced-motion: no-preference)").matches) {
  animate(createDrawable(".success-icon path"), { draw: ["0 0", "0 1"], duration: 420, ease: "outExpo" });
}
```

**R11. Optional media expansion on scroll.** Use when moving from a framed detail to the whole image explains something.

```tsx
"use client";
import { useEffect, useRef, useState } from "react";
import { motion, useMotionTemplate, useReducedMotion, useScroll, useTransform } from "motion/react";

export function OpeningWindow({ src, alt }: { src: string; alt: string }) {
  const ref = useRef<HTMLElement>(null);
  const reduce = useReducedMotion();
  const [ready, setReady] = useState(false);
  useEffect(() => { setReady(true); }, []);
  const active = ready && reduce === false;
  const { scrollYProgress } = useScroll({ target: ref, offset: ["start start", "end end"] });
  const inset = useTransform(scrollYProgress, [0, 0.6], [12, 0]);
  const radius = useTransform(scrollYProgress, [0, 0.6], [28, 0]);
  const scale = useTransform(scrollYProgress, [0, 1], [1.08, 1]);
  const clipPath = useMotionTemplate`inset(${inset}% round ${radius}px)`;

  return (
    <section ref={ref} className="opening" data-scroll-active={active || undefined}>
      <div className="opening__stage">
        <motion.div className="opening__frame" style={active ? { clipPath } : { clipPath: "none" }}>
          <motion.img src={src} alt={alt} width={2400} height={1350} style={active ? { scale } : { scale: 1 }} />
        </motion.div>
      </div>
    </section>
  );
}
```

```css
.opening img { display: block; width: 100%; height: auto; }
@media (prefers-reduced-motion: no-preference) {
  .opening[data-scroll-active] { min-height: 200svh; }
  .opening[data-scroll-active] .opening__stage { position: sticky; top: 0; height: 100svh; overflow: clip; }
  .opening[data-scroll-active] .opening__frame,
  .opening[data-scroll-active] .opening__frame img { height: 100%; object-fit: cover; }
}
```

Keep the natural image in normal flow for reduced motion or disabled JS. If enabling the scene after hydration shifts visible content, keep the static composition. Preserve native scrolling.

**R12. Running numbers** (real data only, tabular figures).

```html
<span class="sr-only">1,280 commands</span>
<span class="num" aria-hidden="true" data-count="1280">1,280</span>
```

```js
import { animate, createScope, onScroll, utils } from "animejs";
const fmt = new Intl.NumberFormat(document.documentElement.lang || undefined);

const counters = createScope({
  mediaQueries: { reduce: "(prefers-reduced-motion: reduce)" },
}).add((self) => {
  if (self?.matches.reduce) return;
  const labels = new Map();
  document.querySelectorAll("[data-count]").forEach((el) => {
    const target = Number(el.dataset.count);
    if (!Number.isFinite(target)) return;
    labels.set(el, el.textContent);
    const state = { n: 0 };
    animate(state, {
      n: target,
      duration: 1200,
      ease: "outExpo",
      modifier: utils.round(0),
      onUpdate: () => { el.textContent = fmt.format(state.n); },
      autoplay: onScroll({ target: el, enter: "85% top", repeat: false }),
    });
  });
  return () => labels.forEach((text, el) => { el.textContent = text; });
});
// For routed pages, call counters.revert() on unmount.
```

**R13. View Transitions.**

```css
@view-transition { navigation: auto; }   /* MPA cross-page transitions */
::view-transition-old(root) { animation: 200ms var(--ease-out) both vt-out; }
::view-transition-new(root) { animation: 380ms var(--ease-out) 60ms both vt-in; }
@keyframes vt-out { to { opacity: 0; } }
@keyframes vt-in  { from { opacity: 0; transform: translateY(8px); } }
.product-shot { view-transition-name: product-shot; }   /* name must be unique on the page */
@media (prefers-reduced-motion: reduce) {
  ::view-transition-group(*), ::view-transition-old(*), ::view-transition-new(*) { animation: none !important; }
}
```

In an SPA, call `document.startViewTransition(update)` only if the API exists and `matchMedia("(prefers-reduced-motion: no-preference)").matches`. Otherwise call `update()` directly.

### 9.6 Reduced motion

- Remove movement, scale, parallax, artificial scroll distance and video autoplay. Offer a poster and Play button. Show final states immediately. Optional color or opacity changes up to 200 ms must leave focus, status and actions available at once.
- React: `<MotionConfig reducedMotion="user">` at the root (disables transform and layout, keeps opacity and color).
- anime.js: `createScope({ mediaQueries: { reduce: "(prefers-reduced-motion: reduce)" } })`.
- GSAP: `gsap.matchMedia()` with `(prefers-reduced-motion: no-preference)`.
- CSS: decorative animation goes inside `@media (prefers-reduced-motion: no-preference)`. Don't use a global kill switch `* { animation: none !important }`: it breaks loading indicators and necessary crossfades.
- `scroll-behavior: smooth` also only under `no-preference`.
- Anything moving longer than 5 s has a visible pause.

### 9.7 Motion performance

- Prefer `transform` and `opacity`. A short size transition can help explain a small accordion when surrounding content needs to reflow. Keep the affected subtree small, measure layout and paint on the target device, and use an immediate state change if cost is unknown or reduced motion is requested. Consider FLIP or Motion layout transitions when only the apparent position needs to change.
- Compositing depends on the browser, property and animation path. Check frame cost before assuming acceleration. Limit `filter`, `clip-path`, shadows and other paint-heavy effects to small measured surfaces.
- Set `will-change` only for the duration of the animation and only for `transform`, `opacity`, `filter`.
- Don't update CSS variables on a parent every frame (restyles all children). Write per-frame values to `ref.style`, not React state.
- Blur in animations at most 20 px (Safari). Don't animate `backdrop-filter` on large surfaces.
- Infinite animations stop off-screen (IntersectionObserver). Long sections below the fold: `content-visibility: auto` + `contain-intrinsic-size`.
- Correctness doesn't depend on `animationend` and `transitionend`: without animation the state is the same.
- When relevant and permitted, use CPU throttling or slow playback to diagnose frame drops. Distinguish those observations from a real device in Low Power Mode.

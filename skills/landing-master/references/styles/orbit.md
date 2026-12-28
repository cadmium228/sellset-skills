# Style Orbit · immersive 3D product scene

**First-screen example (Proof-led):** Lumo headphones. Place hotspot pins over the product, open details in a dialog and retain a poster fallback. This is a fictional brief; mark any mockup as a demo in plain fine print.

The product as a real-time object: a lit 3D model on a dark or pale stage that the visitor can turn, a camera that moves between authored views as the page scrolls, specifications in quiet labels and a poster image underneath everything. Cinematic, heavy, and honest about performance. Built from the 3D and Apple-style pages galleries file (Lapa Ninja "3D", Awwwards "3D", Land-book "Apple Style") and the Rerun case in `../design-cases.md` §2.

Use for hardware, sneakers, automotive, jewellery, watches, games, furniture and 3D tools — any product with a real model (glTF/GLB) or an authored scene. The visitor is product-aware and wants to inspect. See [page structure](../landing-structure.md) and [gallery observations](../best-practices.md) §1 (3D / immersive, Apple-like product page).

## When to pick it

- A real, optimised 3D model exists or can be made, and a poster render exists as its stand-in.
- Inspection is part of the sale: form, materials, mechanism, colourways.
- The budget allows a code-split scene and a performance pass.

Not without a model (Vitrine does the same job with alpha cutouts), for services without a physical object (Pulse, Contour), or when the page must load in under a second on a mid-range phone with no fallback plan.

## Palette · Set N (measured, two skins)

| Token | "Carbon & glacier" (default) | "Pale stage" | Role |
|---|---|---|---|
| `--bg` | `#0c0d10` | `#eceef1` | the stage field |
| `--surface` | `#15171c` | `#ffffff` | spec panels, dialogs |
| `--ink` | `#f1f2f4` (17.35 on bg) | `#0e1014` (16.38 on bg) | text |
| `--ink-2` | `#a5abb5` (8.41 on bg, 7.76 on surface) | `#4f5661` (6.37 on bg) | body text, labels |
| `--hairline` | `rgb(255 255 255 / .12)` | `#d6dae1` | rules |
| `--accent` | `#9fd3ff` glacier (carbon on it 12.25; as text on carbon 12.25) | `#185a99` steel (white on it 7.09; as text on stage 6.10) | rim light, primary action, focus |
| `--on-accent` | `#0c0d10` | `#ffffff` | label on the accent |
| `--focus` | `#9fd3ff` | `#0e1014` | 2 px focus ring |

Try an accent that echoes the rim light. Choose a dark or pale field to preserve the actual silhouette and the contrast of controls across views.

## Typography example (display + Onest)

- **Display face** — a wide or technical grotesque. Cyrillic pages: **Unbounded** 600–700, **Tektur** (variable width), **Geologica**, **Golos Text** 700–800. Latin-only: **Archivo** 800 at wide widths, **Anton**, **League Gothic**, **Syne** 700–800, **Host Grotesk**. Coverage: `../design-cases.md` §5.
- **Hero H1:** `clamp(2.6rem, 1.4rem + 5.6vw, 7.5rem)` · 41.6 → 120 px, weight 600–800, tracking -0.03em, leading .95–1.0; short — the model is the sentence.
- **Section H2:** `clamp(1.6rem, 1.2rem + 1.8vw, 2.5rem)`, weight 600.
- **Specification labels:** Onest 12–13 px / 500 uppercase + .08em, tabular numerals, carrying data (name, value, unit) — never section names. If the brand's display face is a mono (JetBrains Mono, Martian Mono), the labels share it.
- **Body/UI (e.g. Onest):** 17 px / 400 `--ink-2` for paragraphs, `--ink` for the lead.

## Stage, surfaces, buttons

| Token | Value | Where |
|---|---|---|
| `--radius-stage` | `clamp(1.5rem, 4vw, 3rem)` | the canvas stage panel |
| `--radius-control` | `999px` | buttons and view chips |
| `--radius-dialog` | `24px` | dialogs |

- **Stage:** let the WebGL canvas occupy the hero or a framed panel. An optional soft vignette can separate the object from its surroundings. Reserve dimensions for a poster `<img>` under the canvas and prioritise it if it is the likely LCP element.
- **Buttons:** on carbon — glacier fill with a carbon label (12.25), pill, 52 px; secondary — 1 px hairline pill with an ink label. View chips (Front · Side · Top): hairline pills, the active one filled. Hover uses the selected theme’s accent hover colour; press `scale(.98)`.
- **Hotspots:** numbered markers on the model as real `<button>`s with a 44 px hit area; each opens a `<dialog>` with its specification. They are positioned per authored view, not by projecting vertices every frame.
- **Colourway swatches:** real controls that change the model's material; buttons with the colour name as accessible text.

## Page structure (example: a mirrorless camera called Lumo)

1. **Header:** transparent over the stage; wordmark; anchors Design, Specs, Gallery, Buy; pill CTA "Pre-order".
2. **Hero — the stage:** the model turning in a slow idle drift (about 0.1 rad/s), drag or arrow keys to rotate (the stage is focusable, with an accessible name that says how), H1 + one line + the CTAs as HTML on top of the poster, and a hint line "Drag to turn · arrow keys rotate". H1 + one line + the primary action fit 1440×900 and 390×844.
3. **Scroll chapters:** three or four authored camera views (front, top, macro on the mount); each view has a short text block that scrolls beside the sticky stage while the camera eases to it.
4. **Specifications:** a two-column ledger (label · value) with tabular numerals and an SVG dimension drawing with real measurements.
5. **Colourways and materials:** swatch controls that change the render.
6. **Gallery:** a scroll-snap rail of real photographs or authored renders, labelled honestly.
7. **In the box:** a ledger.
8. **Price and buy:** the price in the display face, a real ship date, and an honest note when checkout is not connected.
9. **FAQ + footer:** split FAQ; a compact footer.

## Optional motion

- **Signature scene — the scroll-driven camera:** scroll progress eases the camera between the authored views (lerp 0.08–0.12); the idle drift stops while the visitor drags, when the stage is off-screen and when the tab is hidden.
- **Supporting:** view chips, dialogs, the hotspot rings on hover (no pulsing).
- **Fallbacks:** `prefers-reduced-motion`, Save-Data / `prefers-reduced-data`, no WebGL or no JS → the poster and, for the chapters, one static render per view with the same text. No loader curtain: the offer is readable before the model arrives.

## Performance (part of the style, not an afterthought)

- Device pixel ratio capped at 2 (1.5 on mid-range phones); render only while visible; pause on `visibilitychange`.
- Model compressed (Draco or meshopt), target ≤ ~1.5 MB; loaded after the page is interactive (`requestIdleCallback` or first interaction), never ahead of the H1.
- The 3D code is a client-only, code-split island; pointer moves are handled in `requestAnimationFrame` with no per-frame DOM writes (INP).
- LCP is the poster (≤ ~110 KB); the canvas reserves its box so nothing shifts (CLS).

## Responsive

- **1440:** full-viewport stage, H1 left-bottom or left-top over the poster, chapters 6/6 with the sticky stage.
- **768:** stage 16:10 under a shorter header; chapters stack with static renders and text below each.
- **390 / 320:** stage 4:5; H1 40 px above it; hotspots ≥ 44 px; chapters vertical with one render each; the model is skipped on Save-Data.

## Adapt to the material

Choose views around the physical decision. A camera buyer may need the mount and grip. A headphone buyer may want to see how a hinge folds. Use only supported poses from the actual model. Provide labelled view buttons, keyboard access and matching HTML descriptions.

Keep a poster visible until a usable frame is ready. Preserve selected details in the fallback on load failure or context loss. A rendered scan cannot establish usable controls inside a canvas or contrast across all camera views.

## Anti-copy rules

- No particles, starfields, "cosmic" AI backdrops, glowing orbs, violet gradients — the model is the only spectacle.
- No fake dimensions, materials or ship dates; no "Add to cart" that does nothing.
- No 3D replacing the message: if the H1 and the price are harder to find than the model, the page is a toy.
- No autoplay sound; no scroll-jacking — the camera follows the scroll, it does not capture it.

## Research notes

- 3D / immersive: real-time or rendered scenes as the hero, scroll-triggered and rotatable, heavy assets; fails for enterprise B2B and on mid-range phones, and when 3D replaces the message (§1 #21).
- Apple-like product pages keep one product, headlines of about five words and a sticky section whose scroll scrubs a single visual — and can weigh tens of megabytes (§1 #8).
- The studies in §2 Speed motivate keeping the main offer available before 3D loads. Their figures cannot predict a particular page's conversion rate.

## Tokens · Set N

Use the [shared defaults and components](../tokens.md) with this set.

```css
:root {
  color-scheme: dark;                  /* Pale stage skin: color-scheme: light and the pale column */

  --bg: #0c0d10;  --surface: #15171c;  --ink: #f1f2f4;  --ink-2: #a5abb5;  --hairline: rgb(255 255 255 / .12);
  --accent: #9fd3ff;  --on-accent: #0c0d10;  --focus: #9fd3ff;
  --danger: #ff9d94;  --success: #8fe3b0;
  --bg-2: var(--surface);  --accent-text: var(--accent);
  --accent-hover: #b7dfff;  /* pale skin: change to #114a81 */

  --font-display: "Unbounded", "Onest", system-ui, sans-serif;
  --font-sans: "Onest", "Onest Variable", system-ui, -apple-system, "Segoe UI", Roboto, "Helvetica Neue", Arial, sans-serif;

  --text-hero: clamp(2.6rem, 1.4rem + 5.6vw, 7.5rem);      /* 41.6 → 120 px */
  --text-display: clamp(1.6rem, 1.2rem + 1.8vw, 2.5rem);   /* 25.6 → 40 px */
  --text-price: clamp(2rem, 1.4rem + 2.4vw, 3.5rem);       /* 32 → 56 px */
  --text-body: 1.0625rem;  --text-small: 0.9375rem;  --text-caption: 0.8125rem;  --text-spec: 0.8125rem;

  --section: clamp(4.5rem, 2.8rem + 5.5vw, 8.5rem);
  --container: 84rem;  --gutter: clamp(1.25rem, 3.4vw, 3rem);  --grid-gap: clamp(1rem, 1.6vw, 1.5rem);
  --header-h: 4rem;

  --radius-stage: clamp(1.5rem, 4vw, 3rem);  --radius-control: 999px;  --radius-dialog: 24px;

  --ease-out: cubic-bezier(0.23, 1, 0.32, 1);
  --ease-out-expo: cubic-bezier(0.16, 1, 0.3, 1);
  --dur-press: 120ms;  --dur-hover: 180ms;  --dur-ui: 240ms;  --dur-view: 900ms;  --lerp: 0.1;

  --z-raised: 10;  --z-header: 40;  --z-overlay: 100;
}
/* Pale stage skin
--bg: #eceef1;  --surface: #ffffff;  --ink: #0e1014;  --ink-2: #4f5661;  --hairline: #d6dae1;
--accent: #185a99;  --accent-hover: #114a81;  --on-accent: #ffffff;  --focus: #0e1014;  --danger: #9b2c1c;  --success: #1f6b45;
*/
```

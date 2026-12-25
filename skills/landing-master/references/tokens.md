# Tokens and CSS starter

Start with `tokens.css` and the shared base and components below. Use the reference blue palette (Set A), Pulse in chalk & jade (Set B), Contour in lime (Set C) or Vitrine on a dark canvas with white sheets (Set D). For a monochrome fashion capsule like SAINT, use an achromatic inversion palette with CSS custom properties in `src/styles/tokens.css` and local `@font-face` rules in `global.css`. Sets E–O live in the individual specs (`styles/<name>.md` → Tokens), each with a complete `:root` block using the same variable names as the base below. For measured contrast, see `visual-language.md` → Palette sets and each spec’s Palette section.

## 1. tokens.css (Set B · chalk & jade, Warm Nose example)

```css
:root {
  color-scheme: light;

  --bg: #f4f5f1;  --bg-2: #e6ebe4;  --surface: #ffffff;  --surface-tint: #e3efec;
  --ink: #14211f;  --ink-2: #53625e;  --ink-3: #87948f;
  --hairline: rgb(20 33 31 / .10);  --field-border: #788782;

  --accent: #0f6b63;  --accent-hover: #0b5852;  --accent-pressed: #084742;
  --accent-text: #0c5b54;  --accent-tint: #e3efec;  --on-accent: #ffffff;  --focus: #0c5b54;

  --brand-deep: #0c2b2c;  --brand-deep-ink: #cfe0dc;  --brand-deep-line: rgb(255 255 255 / .16);
  --focus-on-dark: #9fe3d4;
  --on-media: #ffffff;  --on-media-2: rgb(255 255 255 / .84);
  --scrim-rgb: 12 43 44;  --media-solid: #0a2526;

  --danger: #b3261e;  --danger-on-dark: #ffb4ab;  --success: #166a41;  --success-on-dark: #9be3bd;

  --font-sans: "Onest", "Onest Variable", system-ui, -apple-system, "Segoe UI", Roboto, "Helvetica Neue", Arial, sans-serif;
  --font-display: "Literata", Georgia, "Times New Roman", serif;  /* demo pair; choose per DESIGN.md */

  --text-hero: clamp(2.15rem, 1.32rem + 3.1vw, 3.6rem);
  --text-display: clamp(1.85rem, 1.3rem + 2.2vw, 2.75rem);
  --text-title: clamp(1.45rem, 1.2rem + 1vw, 1.85rem);
  --text-card: clamp(1.075rem, 1.02rem + 0.3vw, 1.25rem);
  --text-lead: clamp(1.0625rem, 1rem + 0.4vw, 1.25rem);
  --text-body: 1.0625rem;  --text-small: 0.9375rem;  --text-caption: 0.8125rem;  --text-fine: 0.75rem;

  --space-1: .25rem; --space-2: .5rem; --space-3: .75rem; --space-4: 1rem; --space-5: 1.5rem;
  --space-6: 2rem; --space-7: 3rem; --space-8: 4rem;
  --section: clamp(4rem, 2.7rem + 5.6vw, 7.5rem);
  --section-sm: clamp(3rem, 2.2rem + 3.4vw, 5rem);

  --container: 84rem;  --gutter: clamp(1.25rem, 3vw, 2.5rem);  --grid-gap: clamp(1rem, 1.7vw, 1.5rem);
  --header-h: 4.25rem;

  --radius-sm: 8px; --radius-control: 10px; --radius-media: 16px;
  --radius-card: 24px; --radius-panel: 28px; --radius-pill: 999px;

  --shadow-float: 0 1px 1px rgb(0 0 0 / .04), 0 4px 12px rgb(0 0 0 / .06), 0 16px 40px rgb(0 0 0 / .10);
  --shadow-modal: 0 2px 4px rgb(0 0 0 / .04), 0 12px 32px rgb(0 0 0 / .14), 0 40px 80px rgb(0 0 0 / .18);

  --ease-out: cubic-bezier(0.23, 1, 0.32, 1);
  --ease-out-expo: cubic-bezier(0.16, 1, 0.3, 1);
  --dur-press: 120ms; --dur-hover: 180ms; --dur-ui: 240ms; --dur-reveal: 700ms; --stagger-item: 60ms;

  --z-raised: 10; --z-header: 40; --z-overlay: 100;
}
@media (min-width: 48rem) { :root { --header-h: 4.5rem; } }
```

## 2. tokens.css (Set A · reference blue)

Same structure; swap the color block:

```css
--bg: #ffffff;  --bg-2: #f9f9f9;  --surface: #ffffff;  --surface-tint: #f2f7fc;
--ink: #333333;  --ink-2: #707070;  --ink-3: #bebebe;
--hairline: #f3f3f3;  --field-border: #707070;
--accent: #0564c6;  --accent-hover: #1e74cd;  --accent-pressed: #0b5aae;
--accent-text: #0564c6;  --accent-tint: #f2f7fc;  --on-accent: #ffffff;  --focus: #0564c6;
--brand-deep: #0b2f5c;  --brand-deep-ink: #d6e2f2;  --brand-deep-line: rgb(255 255 255 / .18);
--focus-on-dark: #ffffff;
--scrim-rgb: 6 20 38;  --media-solid: #0b2f5c;
--danger: #d70015;  --danger-on-dark: #ffb4ab;  --success: #207a39;  --success-on-dark: #9be3bd;
```

Measured (Set B): white on `#0f6b63` 6.36; `#0c5b54` on `#e3efec` 6.75; `#53625e` on `#f4f5f1` 5.85; white on `#0c2b2c` 15.03; `#9fe3d4` on `#0c2b2c` 10.31; `#b3261e` on `#f4f5f1` 5.97; `#166a41` on `#f4f5f1` 6.05. (Set A examples: white on `#0564c6` 5.76; `#0564c6` on `#f2f7fc` 5.35; `#707070` on `#f9f9f9` 4.70.) Re-run `<skill-dir>/scripts/contrast.py` after any change.

## 2b. tokens.css (Set C · lime contour, style Contour)

```css
:root {
  color-scheme: light;

  /* Color */
  --bg: #ffffff;  --bg-2: #fafafa;
  --lime: #adf28c;  --lime-2: #b2f991;  --lime-hover: #9de874;
  --ink: #242424;  --ink-hover: #3a3a3a;  --ink-2: #6b6b6b;  --ink-2-lime: #3d4a36;  --ink-3: #8a8a8a;
  --deep: #002013;  --hairline: #e8e8e8;  --line-dark: rgb(255 255 255 / .42);
  --dark: #242424;  --on-dark: #ffffff;  --on-dark-2: rgb(255 255 255 / .62);
  --focus: #242424;  --focus-on-dark: #adf28c;
  --danger: #b3261e;  --danger-on-dark: #ffb4ab;  --success-on-dark: #adf28c;

  --font-sans: "Onest", "Onest Variable", system-ui, -apple-system, "Segoe UI", Roboto, "Helvetica Neue", Arial, sans-serif;

  /* Type scale: light editorial display, giant statement lines */
  --text-hero: clamp(1.85rem, 1.15rem + 3.2vw, 4rem);
  --text-display: clamp(1.9rem, 1.2rem + 2.4vw, 3.25rem);
  --text-giant: clamp(2.75rem, 0.6rem + 8.4vw, 9rem);
  --text-card: clamp(1.25rem, 1.15rem + 0.4vw, 1.5rem);
  --text-lead: clamp(1.0625rem, 1rem + 0.4vw, 1.25rem);
  --text-body: 1.0625rem;  --text-small: 0.9375rem;  --text-caption: 0.8125rem;  --text-fine: 0.75rem;

  /* Rhythm and layout */
  --section: clamp(4.5rem, 3rem + 6vw, 8.5rem);
  --container: 84rem;  --gutter: clamp(1.25rem, 3.4vw, 3.5rem);  --grid-gap: clamp(1rem, 1.8vw, 1.5rem);
  --header-h: 4rem;

  /* Radii: capsule pills as a style system, 36 cards, leaf tabs, 56 capsule/field corners */
  --radius-media: 28px;  --radius-card: 36px;  --radius-tab: 36px 0 36px 0;
  --radius-field: 56px;  --radius-pill: 999px;

  /* Motion */
  --ease-out: cubic-bezier(0.23, 1, 0.32, 1);
  --ease-out-expo: cubic-bezier(0.16, 1, 0.3, 1);
  --dur-hover: 180ms;  --dur-ui: 240ms;  --dur-reveal: 650ms;  --stagger-item: 60ms;

  --z-header: 40;  --z-overlay: 100;
}
```

Set C rules: ink on lime, never white on lime; muted text on the lime field uses `--ink-2-lime`; `#b2f991` cards sit on the `#adf28c` field by tone only (all text ink); hero/H2 weight 300–400, giant lines weight 500; buttons and tabs are 999 px pills. Full geometry, blocks and scroll recipes: `styles/contour.md`.

## 2c. tokens.css (Set D · vitrine, style Vitrine)

```css
:root {
  color-scheme: dark;

  /* Dark canvas + white sheets */
  --bg: #1b1b1b;  --sheet: #ffffff;  --sheet-2: #f5f5f5;
  --card-dark: #242424;  --on-dark: #ffffff;  --on-dark-2: #b5b5b5;  --on-dark-3: #9d9d9d;
  --ink: #1b1b1b;  --ink-2: #5b5b5b;  --ink-3: #8a8a8a;
  --hairline: #e6e6e6;  --line-dark: rgb(255 255 255 / .16);  --watermark: #e0e0e0;
  --dot: #dcdcdc;  --stripe: #e3e3e3;  --giant: #d2d2d2;   /* decorative: hero dots, stage stripes, giant word */

  /* Coral accent (only on dark fields / shapes / chips — never text on white) */
  --accent: #ff8562;  --accent-strong: #f95d51;  --green: #62c584;
  --focus: #ff8562;            /* on dark; .sheet { --focus: #1b1b1b; } */
  --danger: #b3261e;  --danger-on-dark: #ffb4ab;

  --font-sans: "Onest", "Onest Variable", system-ui, -apple-system, "Segoe UI", Roboto, "Helvetica Neue", Arial, sans-serif;

  /* Type: light display + giant wordmark wall */
  --text-wordmark: clamp(3.4rem, 0.5rem + 19.5vw, 18rem);
  --text-price: clamp(3rem, 2rem + 3.6vw, 4.5rem);
  --text-display: clamp(2rem, 1.2rem + 1.9vw, 2.5rem);
  --text-giant: clamp(3.8rem, 0.4rem + 17.5vw, 15rem);
  --text-lead: clamp(1.125rem, 1rem + 0.45vw, 1.375rem);
  --text-card: 1.25rem;  --text-body: 1rem;  --text-small: 0.9375rem;  --text-caption: 0.8125rem;

  /* Rhythm and layout */
  --section: clamp(4.5rem, 3rem + 6vw, 8.5rem);
  --section-sm: clamp(3rem, 2rem + 4vw, 5rem);
  --container: 82rem;  --gutter: clamp(1.25rem, 4.4vw, 4.5rem);  --grid-gap: clamp(1rem, 1.6vw, 1.5rem);

  /* Radii */
  --radius-sheet: clamp(2.5rem, 5vw, 4.5rem);  --radius-card: 24px;  --radius-card-dark: 30px;  --radius-thumb: 16px;
  --radius-control: 4px;  --radius-pill: 999px;

  /* Motion */
  --ease-out: cubic-bezier(0.23, 1, 0.32, 1);
  --ease-out-expo: cubic-bezier(0.16, 1, 0.3, 1);
  --dur-hover: 180ms;  --dur-reveal: 650ms;  --stagger-item: 60ms;
  --z-header: 40;  --z-overlay: 100;
}
.sheet { --focus: #1b1b1b; }   /* switch the focus ring token inside white sheets */
```

Set D rules: the page is dark and the content is white — there is no grey middle field; coral is for dark surfaces, shapes and chips only (ink on coral is allowed: 7.20); on white sheets use ink, `--ink-2`, `--green`, `--danger`. Sheets have 72 px corners; outline buttons are 4 px. Full geometry, sheets and the cutout-over-wordmark recipe: `styles/vitrine.md`.

## 3. Base and utilities (shared by all sets)

```css
@font-face { font-family: "Onest"; src: url("assets/fonts/Onest.ttf") format("truetype"); font-weight: 100 900; font-style: normal; font-display: swap; }
*, *::before, *::after { box-sizing: border-box; }
html {
  font-size: 100%; background: var(--bg); color: var(--ink); font-family: var(--font-sans);
  -webkit-font-smoothing: antialiased; -moz-osx-font-smoothing: grayscale; font-synthesis: none;
  text-size-adjust: 100%; scroll-padding-top: calc(var(--header-h) + 1rem);
  accent-color: var(--accent); caret-color: var(--accent);
}
body { margin: 0; min-block-size: 100svh; font-size: var(--text-body); line-height: 1.55; }
h1, h2, h3, h4 { margin: 0; font-weight: 600; text-wrap: balance; overflow-wrap: break-word; }
p { margin: 0; text-wrap: pretty; }
ul, ol { margin: 0; padding: 0; list-style: none; }
img, video { display: block; max-inline-size: 100%; height: auto; }
:focus-visible { outline: 2px solid var(--focus); outline-offset: 2px; }
[hidden] { display: none !important; }
@media (prefers-reduced-motion: no-preference) { html { scroll-behavior: smooth; } }

.container { inline-size: 100%; max-inline-size: var(--container); margin-inline: auto; padding-inline: var(--gutter); }
.section { padding-block: var(--section); }
.section--band { background: var(--bg-2); }
.accent { color: var(--accent-text); }
.lead { font-size: var(--text-lead); line-height: 1.45; letter-spacing: -.005em; }
.fine { font-size: var(--text-caption); line-height: 1.45; color: var(--ink-2); }
.sr-only { position: absolute; inline-size: 1px; block-size: 1px; margin: -1px; padding: 0; overflow: hidden; clip: rect(0 0 0 0); white-space: nowrap; border: 0; }
.nowrap { white-space: nowrap; }
```

On dark fields override the focus ring: `--focus-on-dark` (`#9fe3d4` Set B, `#fff` Set A) and apply it inside `.site-header`, `.hero`, `.booking__panel` with `:focus-visible { outline-color: var(--focus-on-dark) }`. Never use the dark ring on light surfaces.

## 4. Components (minimal recipes)

### Buttons

```css
.btn {
  display: inline-flex; align-items: center; justify-content: center; gap: .5rem;
  min-block-size: 44px; max-inline-size: 100%; padding: .7rem 1.35rem;
  border: 1px solid transparent; border-radius: var(--radius-control);
  font: 600 .9375rem/1.25 var(--font-sans); text-align: center; text-decoration: none;
  white-space: normal; overflow-wrap: anywhere; cursor: pointer; touch-action: manipulation;
  transition: background-color var(--dur-hover) ease, color var(--dur-hover) ease, border-color var(--dur-hover) ease, transform var(--dur-press) var(--ease-out);
}
.btn:active:not(:disabled) { transform: scale(.97); }
.btn--primary { background: var(--accent); color: var(--on-accent); }
.btn--tinted  { background: var(--accent-tint); color: var(--accent-text); }
.btn--ghost   { background: rgb(255 255 255 / .10); color: var(--on-media); border-color: rgb(255 255 255 / .45); }
.btn--lg { min-block-size: 54px; padding: .9rem 1.75rem; font-size: 1rem; }
.btn:disabled { cursor: not-allowed; background: rgb(255 255 255 / .16); color: rgb(255 255 255 / .72); }
@media (hover: hover) and (pointer: fine) {
  .btn--primary:hover { background: var(--accent-hover); }
  .btn--tinted:hover { background: color-mix(in srgb, var(--accent-tint) 86%, var(--accent) 14%); }
  .btn--ghost:hover { background: rgb(255 255 255 / .18); border-color: rgb(255 255 255 / .72); }
}
.icon-btn { display: inline-flex; align-items: center; justify-content: center; inline-size: 44px; block-size: 44px; padding: 0; border: 0; border-radius: 50%; background: transparent; color: inherit; cursor: pointer; }
.icon-btn--outline { border: 1px solid var(--field-border); background: var(--surface); color: var(--ink); }
.icon-btn--outline:disabled { color: var(--ink-3); border-color: var(--hairline); cursor: not-allowed; }
.media-toggle { display: inline-flex; align-items: center; gap: .5rem; min-block-size: 44px; padding: .5rem .85rem; border: 1px solid rgb(255 255 255 / .38); border-radius: var(--radius-control); background: rgb(12 31 25 / .55); color: #fff; font: 500 .8125rem/1 var(--font-sans); letter-spacing: .02em; cursor: pointer; -webkit-backdrop-filter: blur(8px); backdrop-filter: blur(8px); }
```

Hover and pressed always darken; focus ring is immediate (never animated). Buttons are a designed family (see `visual-language.md` §4): no arrow on every CTA, no generic floating round play triangle — the hero video uses the labelled `.media-toggle` with a custom two-bar/play SVG.

### Service card

```css
.svc-card { display: flex; flex-direction: column; min-inline-size: 0; background: var(--surface); border-radius: var(--radius-card); overflow: clip; }
.svc-card__media { margin: 0; padding: 10px 10px 0; }
.svc-card__media img { inline-size: 100%; aspect-ratio: 16 / 10; object-fit: cover; border-radius: var(--radius-media); background: var(--surface-tint); }
.svc-card__body { display: flex; flex-direction: column; flex: 1; padding: 1.15rem 1.35rem 1.2rem; }
.svc-card__title { font-size: var(--text-card); line-height: 1.25; letter-spacing: -.012em; }
.svc-card__desc { margin-block: .5rem 1.1rem; font-size: .9375rem; line-height: 1.55; color: var(--ink-2); }
.specs { margin: auto 0 0; padding-block-start: .95rem; border-block-start: 1px solid var(--hairline); display: grid; gap: .3rem; }
.specs > div { display: flex; align-items: baseline; justify-content: space-between; gap: 1rem; }
.specs dt { font-size: .875rem; font-weight: 500; color: var(--ink-2); }
.specs dd { margin: 0; font-size: .9375rem; font-weight: 600; font-variant-numeric: tabular-nums; white-space: nowrap; }
.svc-card__cta { margin-block-start: 1rem; align-self: flex-start; }
```

Grid: `grid-template-columns: repeat(6, minmax(0,1fr))`; cards span 2; cards 4–5 span 3 and become `display: grid; grid-template-columns: .82fr 1.18fr` with the photo filling the left side. Under 64 rem: 2 columns, card 5 spans both; under 40 rem: 1 column.

### Fields on the dark panel

```css
.field__id { /* label above */ font-size: .875rem; font-weight: 500; color: rgb(255 255 255 / .88); }
.field__input {
  inline-size: 100%; min-block-size: 48px; padding: .65rem .9rem; scroll-margin-block: calc(var(--header-h) + 1rem);
  background: rgb(255 255 255 / .07); border: 1px solid rgb(255 255 255 / .42); border-radius: var(--radius-control);
  color: #fff; font: inherit; font-size: 1rem;
}
.field__input::placeholder { color: rgb(255 255 255 / .68); opacity: 1; }
.field__input:focus { outline: 0; border-color: #fff; background: rgb(255 255 255 / .11); }
html[data-input="keyboard"] .field__input:focus-visible { outline: 2px solid var(--focus-on-dark); outline-offset: 2px; }
.field__input[aria-invalid="true"] { border-color: var(--danger-on-dark); }
.field__error { margin-block-start: .35rem; font-size: .8125rem; line-height: 1.35; color: var(--danger-on-dark); }
.select { position: relative; }
.select select { appearance: none; padding-inline-end: 3rem; cursor: pointer; }
.select select option { background: #fff; color: var(--ink); }
.select__chevron { position: absolute; inset-block-start: 50%; inset-inline-end: 1rem; inline-size: 1rem; block-size: 1rem; translate: 0 -50%; pointer-events: none; }
```

Blended boundaries measured on `#0c2b2c`: 42 % white ≈ 3.4:1; 68 % white placeholder ≈ 6:1+; light danger `#ffb4ab` 8.85:1; `--focus-on-dark` 10.31:1.

### Section head and accent phrase

```html
<header class="section-head">
  <div><h2>We solve <span class="accent">most pet health issues</span></h2></div>
  <p class="section-head__note">Prices are shown as "from" — we confirm the exact amount after the exam.</p>
</header>
```

H2: `font-family: var(--font-display); font-size: var(--text-display); line-height: 1.08; letter-spacing: -.015em; max-inline-size: 17ch` (retune tracking for the chosen display face). On ≥ 60 rem the note sits in a right column aligned to the bottom of the heading block.

- No eyebrow line above the heading (no "[ SERVICES ]", no tracked-out category, no descriptor under the logo).
- Accent phrase only on 1–3 key headings in Pulse; none in Contour / Vitrine.
- Demo marking is plain fine print: `<p class="fine">Demo landing: …</p>` — no `demo-badge` pill class.

## 5. Wiring interactions on top of these tokens

See `recipes.md` and `stack.md` for the wiring patterns. Compare Sets E–O by taking the `:root` block from each style spec and scoping it to the matching first-screen container rather than letting the palettes overwrite one another.

- **Pulse, Set B:** header state, mobile dialog menu, reveal-on-scroll, hero video gating + toggle, gallery rail, form validation + an explicit “nothing sent” demo state, service preselect.
- **Contour, Set C:** capsule header state, canvas wireframe sphere, giant-line veil scrub, mobile menu, form validation + an explicit “nothing sent” demo state.
- **Vitrine, Set D:** static header + mobile sheet, cutout rise-in, gallery rail arrows, FAQ `<details>`, demo cart & specs dialogs with real state.
- **First-screen comparison (styles 04–14, Sets E–O):** Copy button (`data-copy`), demo form (`data-demo`), `<dialog>` hotspots (`data-dialog`), marquee Pause (`data-marquee-toggle`, `aria-pressed`) and the nav scroll-spy — use one inline script for the comparison and limit motion to the two marquees.
- Tokens are the single place to re-skin: change the colour block for a new brand, keep the structure and re-run contrast checks.

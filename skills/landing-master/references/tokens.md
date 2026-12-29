# Tokens and CSS starter

Use the project's existing tokens first. For a new system, combine the low-specificity defaults below, **one** direction, then the relevant base and component rules in §§3–4. For Pulse start with B or substitute A’s colours in B. Contour uses C, Vitrine D. Sets E–O live under **Tokens** in [each style](style-picker.md). Keep alternate skins’ colour pairs together. Check the rendered pair on each actual surface, including hover and focus. See [visual language](visual-language.md) for palette notes.

## Shared defaults

Each set supplies the main text, background, action and focus colours, fonts and layout. Map local names to these roles once. The component consumes `--action-bg`, `--action-ink` and `--action-border`. Outline styles can override these independently of the filled hover pair. Neutrals and control states are resolved again on a new `data-surface` because CSS variables inherited from an ancestor retain that ancestor’s computed values. Place these named surfaces side by side. If nesting, restore the inner surface’s own colour roles explicitly.

```css
:where(:root) {
  --radius-control: 0px;  --radius-card: 0px;  --radius-media: 0px;
  --text-lead: 1.125rem;  --text-card: 1.25rem;
  --dur-press: 120ms;  --ease-out: ease-out;
  --dur-ui: 240ms;  --dur-reveal: 650ms;  --stagger-item: 60ms;
  --ease-out-expo: cubic-bezier(0.16, 1, 0.3, 1);
  --grid-gap: 1rem;  --z-header: 40;
  --panel-bg: #161a20;  --focus-on-dark: #fff;
  --on-media: #fff;  --danger-on-dark: #ffb4ab;  --danger: #a01812;
}
:where(:root, [data-surface]) {
  --surface: var(--bg);  --bg-2: var(--surface);  --surface-tint: var(--bg-2);
  --hairline: var(--ink-2);  --field-border: var(--ink-2);
  --focus-halo: var(--bg);
  --accent-text: var(--ink);  --accent-tint: var(--surface);
  --accent-hover: var(--accent);  --on-accent-hover: var(--on-accent);
  --accent-pressed: var(--accent-hover);  --on-accent-pressed: var(--on-accent-hover);
  --action-bg: var(--accent);  --action-ink: var(--on-accent);
  --action-border: transparent;  --action-bw: 1px;
  --disabled-bg: var(--bg);  --disabled-ink: var(--ink-2);
}
:where([data-surface="dark"]) {
  color-scheme: dark;
  --bg: var(--panel-bg);  --ink: #fff;  --ink-2: #ddd;
  --focus: var(--focus-on-dark);  --danger: var(--danger-on-dark);
  --accent: #fff;  --on-accent: var(--panel-bg);  --accent-hover: #e4e8ec;
}
```

Choose a face for the actual language and its role. Onest is a bundled example and fallback. Replace `--font-sans` with the approved stack or reuse it as `--font-display` for a single-family design. Copy the font file and licence only when shipping it, and resolve the font URL relative to the CSS.

## 1. tokens.css (Set B · chalk & jade)

```css
:root {
  color-scheme: light;

  --bg: #f4f5f1;  --bg-2: #e6ebe4;  --surface: #ffffff;  --surface-tint: #e3efec;
  --ink: #14211f;  --ink-2: #53625e;  --ink-3: #87948f;
  --hairline: rgb(20 33 31 / .10);  --field-border: #788782;

  --accent: #0f6b63;  --accent-hover: #0b5852;  --accent-pressed: #084742;
  --accent-text: #0c5b54;  --accent-tint: #e3efec;  --on-accent: #ffffff;  --focus: #0c5b54;

  --panel-bg: var(--brand-deep);  --panel-action: var(--accent);
  --panel-hover: var(--accent-hover);  --panel-pressed: var(--accent-pressed);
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
[data-surface="dark"] {
  --accent: var(--panel-action);  --on-accent: #fff;  --action-border: #fff;
  --accent-hover: var(--panel-hover);  --accent-pressed: var(--panel-pressed);
}
@media (min-width: 48rem) { :root { --header-h: 4.5rem; } }
```

## 2. tokens.css (Set A · reference blue)

Use Set B with the following colour overrides inside its `:root`. Keep its panel aliases and the dark surface rule.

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

Measured (Set B): white on `#0f6b63` 6.36; `#0c5b54` on `#e3efec` 6.75; `#53625e` on `#f4f5f1` 5.85; white on `#0c2b2c` 15.03; `#9fe3d4` on `#0c2b2c` 10.31; `#b3261e` on `#f4f5f1` 5.97; `#166a41` on `#f4f5f1` 6.05. (Set A examples: white on `#0564c6` 5.76; `#0564c6` on `#f2f7fc` 5.35; `#707070` on `#f9f9f9` 4.70.) For new opaque colour pairs, use `<skill-dir>/scripts/contrast.py` when a measurement is warranted.

## 2b. tokens.css (Set C · lime contour, style Contour)

```css
:root {
  color-scheme: light;

  /* Color */
  --bg: #ffffff;  --bg-2: #fafafa;
  --lime: #adf28c;  --lime-2: #b2f991;  --lime-hover: #9de874;
  --ink: #242424;  --ink-hover: #3a3a3a;  --ink-2: #6b6b6b;  --ink-2-lime: #3d4a36;  --ink-3: #8a8a8a;
  --deep: #002013;  --hairline: #e8e8e8;  --line-dark: rgb(255 255 255 / .42);
  --accent: var(--ink);  --on-accent: #fff;  --accent-hover: var(--ink-hover);
  --radius-control: var(--radius-pill);  --panel-bg: var(--dark);
  --font-display: "Cormorant Garamond", Georgia, serif;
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
[data-surface="lime"] { --bg: var(--lime);  --ink-2: var(--ink-2-lime);  --accent-hover: var(--ink-hover); }
[data-surface="dark"] { --accent: var(--lime);  --on-accent: var(--dark);  --accent-hover: var(--lime-hover); }
```

Set C rules: ink on lime, never white on lime; muted text on the lime field uses `--ink-2-lime`; `#b2f991` cards sit on the `#adf28c` field by tone only (all text ink); hero/H2 weight 500, giant lines weight 500; buttons and tabs are 999 px pills. Full geometry, blocks and scroll recipes: `styles/contour.md`.

## 2c. tokens.css (Set D · vitrine, style Vitrine)

```css
:root {
  color-scheme: dark;

  /* Dark canvas + white sheets */
  --canvas: #1b1b1b;  --bg: var(--canvas);  --sheet: #ffffff;  --sheet-2: #f5f5f5;
  --card-dark: #242424;  --on-dark: #ffffff;  --on-dark-2: #b5b5b5;  --on-dark-3: #9d9d9d;
  --ink: var(--on-dark);  --ink-2: var(--on-dark-2);  --surface: var(--card-dark);
  --sheet-ink-2: #5b5b5b;  --ink-3: #8a8a8a;
  --font-display: "Playfair Display", Georgia, serif;  --header-h: 4rem;
  --hairline: var(--line-dark);  --line-dark: rgb(255 255 255 / .16);  --watermark: #e0e0e0;
  --dot: #dcdcdc;  --stripe: #e3e3e3;  --giant: #d2d2d2;   /* decorative: hero dots, stage stripes, giant word */

  /* Coral accent (only on dark fields / shapes / chips — never text on white) */
  --accent: #ff8562;  --accent-strong: #f95d51;  --green: #62c584;
  --on-accent: var(--canvas);  --accent-hover: var(--accent-strong);
  --focus: var(--accent);  --danger: var(--danger-on-dark);

  --font-sans: "Onest", "Onest Variable", system-ui, -apple-system, "Segoe UI", Roboto, "Helvetica Neue", Arial, sans-serif;

  /* Type: light display + giant wordmark wall */
  --text-hero: var(--text-display);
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
[data-surface="sheet"] {
  color-scheme: light;
  --bg: var(--sheet);  --bg-2: var(--sheet-2);  --ink: var(--canvas);  --ink-2: var(--sheet-ink-2);
  --hairline: #e6e6e6;  --focus: var(--ink);  --danger: #b3261e;
  --accent: var(--ink);  --on-accent: var(--sheet);
  --action-bg: transparent;  --action-ink: var(--ink);  --action-border: var(--ink);
}
```

Set D rules: the page is dark and the content is white — there is no grey middle field; coral is for dark surfaces, shapes and chips only (dark canvas text on coral has 7.20:1 contrast); on `data-surface="sheet"` use ink, `--ink-2` and `--danger`. Keep green on dark or use it with a dark label. Sheets have 72 px corners; outline buttons are 4 px. Full geometry, sheets and the cutout-over-wordmark recipe: `styles/vitrine.md`.

## 3. Base and utilities (shared by all sets)

```css
@font-face { font-family: "Onest"; src: url("assets/fonts/Onest.ttf") format("truetype"); font-weight: 100 900; font-style: normal; font-display: swap; }
*, *::before, *::after { box-sizing: border-box; }
html {
  font-size: 100%; font-family: var(--font-sans);
  -webkit-font-smoothing: antialiased; -moz-osx-font-smoothing: grayscale; font-synthesis: none;
  text-size-adjust: 100%; scroll-padding-top: calc(var(--header-h) + 1rem);
}
html, [data-surface] { background-color: var(--bg); color: var(--ink); accent-color: var(--accent); caret-color: var(--ink); }
body { margin: 0; min-block-size: 100svh; font-size: var(--text-body); line-height: 1.55; }
h1, h2, h3, h4 { margin: 0; font-family: var(--font-display); text-wrap: balance; overflow-wrap: anywhere; }
h1 { font-size: var(--text-hero); }
h2 { font-size: var(--text-display); }
p { margin: 0; text-wrap: pretty; }
ul, ol { margin: 0; padding: 0; list-style: none; }
img, video { display: block; max-inline-size: 100%; height: auto; }
:focus-visible { outline: 2px solid var(--focus); outline-offset: 2px; box-shadow: 0 0 0 2px var(--focus-halo); }
@media (forced-colors: active) { :focus-visible { outline-color: Highlight; } }
[hidden] { display: none !important; }
@media (prefers-reduced-motion: no-preference) { html { scroll-behavior: smooth; } }

.container { inline-size: 100%; max-inline-size: var(--container); margin-inline: auto; padding-inline: var(--gutter); }
.section { padding-block: var(--section); }
.section--band { background: var(--bg-2); } /* Same text and control palette only. */
.accent { color: var(--accent-text); }
.lead { font-size: var(--text-lead); line-height: 1.45; letter-spacing: -.005em; }
.fine { font-size: var(--text-caption); line-height: 1.45; color: var(--ink-2); }
.sr-only { position: absolute; inline-size: 1px; block-size: 1px; margin: -1px; padding: 0; overflow: hidden; clip: rect(0 0 0 0); white-space: nowrap; border: 0; }
.nowrap { white-space: nowrap; } /* Only for short units known to fit the narrow layout. */
```

On a dark panel apply `data-surface="dark"` to the panel, including its controls. Keep the ring visible on both the control and its surroundings. Check focus at sticky headers and clipped edges. Keep the entire visible H1 legible at narrow widths and enlarged text. Only an additional decorative copy with `aria-hidden="true"` may be cropped.

## 4. Components (minimal recipes)

### Buttons

```css
.btn {
  display: inline-flex; align-items: center; justify-content: center; gap: .5rem;
  min-block-size: 44px; max-inline-size: 100%; padding: .7rem 1.35rem;
  border: var(--action-bw) solid transparent; border-radius: var(--radius-control);
  font: 600 .9375rem/1.25 var(--font-sans); text-align: center; text-decoration: none;
  white-space: normal; overflow-wrap: anywhere; cursor: pointer; touch-action: manipulation;
  transition: transform var(--dur-press) var(--ease-out);
}
.btn--primary { background: var(--action-bg); color: var(--action-ink); border-color: var(--action-border); }
.btn--tinted { background: var(--accent-tint); color: var(--accent-text); border-color: currentColor; }
.btn--ghost { background: var(--panel-bg); color: var(--on-media); border-color: currentColor; }
.btn--lg { min-block-size: 54px; padding: .9rem 1.75rem; font-size: 1rem; }
@media (hover: hover) and (pointer: fine) {
  .btn--primary:where(:not(:disabled, [aria-disabled="true"])):hover {
    background: var(--accent-hover); color: var(--on-accent-hover);
  }
  .btn:is(.btn--tinted, .btn--ghost):where(:not(:disabled, [aria-disabled="true"])):hover { text-decoration: underline; }
}
.btn--primary:where(:not(:disabled, [aria-disabled="true"])):active {
  background: var(--accent-pressed); color: var(--on-accent-pressed);
}
@media (prefers-reduced-motion: no-preference) {
  .btn:where(:not(:disabled, [aria-disabled="true"])):active { transform: translateY(1px); }
}
.icon-btn { display: inline-flex; align-items: center; justify-content: center; inline-size: 44px; block-size: 44px; padding: 0; border: 0; border-radius: 50%; background: transparent; color: inherit; cursor: pointer; }
.icon-btn--outline { border: 1px solid var(--field-border); background: var(--surface); color: var(--ink); }
:is(.btn, .icon-btn):is(:disabled, [aria-disabled="true"]) {
  cursor: not-allowed; color: var(--disabled-ink); background: var(--disabled-bg); border: 1px dashed currentColor;
}
.media-toggle { display: inline-flex; align-items: center; gap: .5rem; min-block-size: 44px; padding: .5rem .85rem; border: 1px solid var(--field-border); border-radius: var(--radius-control); background: var(--surface); color: var(--ink); font: 500 .8125rem/1 var(--font-sans); letter-spacing: .02em; cursor: pointer; }
```

Switch both colours together when inverting a button. Avoid a low-contrast midpoint from animating opposing fills and labels. Apply style-specific motion only under `prefers-reduced-motion: no-preference`. Keep focus immediate. Use native `disabled` for unavailable buttons, explain why nearby, and block activation explicitly for custom controls using `aria-disabled`. See [forms](forms.md) for a disconnected demo and [visual language](visual-language.md) §4 for button treatments.

### Service card (when applicable)

```css
.svc-card { display: flex; flex-direction: column; min-inline-size: 0; background: var(--surface); border-radius: var(--radius-card); overflow: clip; }
.svc-card__media { margin: 0; padding: 10px 10px 0; }
.svc-card__media img { inline-size: 100%; aspect-ratio: 16 / 10; object-fit: cover; border-radius: var(--radius-media); background: var(--surface-tint); }
.svc-card__body { display: flex; flex-direction: column; flex: 1; padding: 1.15rem 1.35rem 1.2rem; }
.svc-card__title { font-size: var(--text-card); line-height: 1.25; letter-spacing: -.012em; }
.svc-card__desc { margin-block: .5rem 1.1rem; font-size: .9375rem; line-height: 1.55; color: var(--ink-2); }
.specs { margin: auto 0 0; padding-block-start: .95rem; border-block-start: 1px solid var(--hairline); display: grid; gap: .3rem; }
.specs > div { display: flex; align-items: baseline; flex-wrap: wrap; justify-content: space-between; gap: .25rem 1rem; }
.specs dt { font-size: .875rem; font-weight: 500; color: var(--ink-2); }
.specs dd { margin: 0; font-size: .9375rem; font-weight: 600; font-variant-numeric: tabular-nums; overflow-wrap: anywhere; }
.svc-card__cta { margin-block-start: 1rem; align-self: flex-start; }
```

Grid: `grid-template-columns: repeat(6, minmax(0,1fr))`; cards span 2; cards 4–5 span 3 and become `display: grid; grid-template-columns: .82fr 1.18fr` with the photo filling the left side. Under 64 rem: 2 columns, card 5 spans both; under 40 rem: 1 column.

### Fields on `data-surface="dark"`

```css
.field__id { /* label above */ font-size: .875rem; font-weight: 500; color: rgb(255 255 255 / .88); }
.field__input {
  inline-size: 100%; min-block-size: 48px; padding: .65rem .9rem; scroll-margin-block: calc(var(--header-h) + 1rem);
  background: rgb(255 255 255 / .07); border: 1px solid rgb(255 255 255 / .42); border-radius: var(--radius-control);
  color: #fff; font: inherit; font-size: 1rem;
}
.field__input::placeholder { color: rgb(255 255 255 / .68); opacity: 1; }
.field__input:focus {
  border-color: #fff; background: rgb(255 255 255 / .11);
  outline: 2px solid var(--focus); outline-offset: -4px;
  box-shadow: none;
}
@media (forced-colors: active) { .field__input:focus { outline-color: Highlight; } }
.field__input:disabled { cursor: not-allowed; opacity: 1; color: var(--disabled-ink); border-style: dashed; }
.field__input[aria-invalid="true"] { border-color: var(--danger-on-dark); }
.field__error { margin-block-start: .35rem; font-size: .8125rem; line-height: 1.35; color: var(--danger-on-dark); }
.select { position: relative; }
.select select { appearance: none; padding-inline-end: 3rem; cursor: pointer; }
.select select option { background: var(--bg); color: var(--ink); }
.select__chevron { position: absolute; inset-block-start: 50%; inset-inline-end: 1rem; inline-size: 1rem; block-size: 1rem; translate: 0 -50%; pointer-events: none; }
```

Measure against the actual panel and field fill, including on focus and error. For example, check the placeholder with `contrast.py "rgb(255 255 255 / .68)" "rgb(255 255 255 / .07)" --backdrop "#0c2b2c"`. Verify the border and focus ring separately at 3:1.

### Section head and accent phrase

```html
<header class="section-head">
  <div><h2>We solve <span class="accent">most pet health issues</span></h2></div>
  <p class="section-head__note">Prices are shown as "from" — we confirm the exact amount after the exam.</p>
</header>
```

H2: `font-family: var(--font-display); font-size: var(--text-display); line-height: 1.08; letter-spacing: -.015em; max-inline-size: 17ch` (retune tracking for the chosen display face). On ≥ 60 rem the note sits in a right column aligned to the bottom of the heading block.

- Omit a redundant eyebrow. Keep useful issue numbers, dates or locations.
- Accent phrase only on 1–3 key headings in Pulse; none in Contour / Vitrine.
- Demo marking is plain fine print: `<p class="fine">Demo landing: …</p>` — no `demo-badge` pill class.

## 5. Wiring interactions on top of these tokens

Use [recipes.md](recipes.md) and [stack.md](stack.md) as needed. Scope tokens to the component when comparing variants. Wire only the interactions that serve the selected direction.

- **Pulse, Set B:** header state, mobile dialog menu, reveal-on-scroll, hero video gating + toggle, gallery rail, live form validation or a clearly disabled demo, service preselect.
- **Contour, Set C:** capsule header state, canvas wireframe sphere, giant-line veil scrub, mobile menu, live form validation or a clearly disabled demo.
- **Vitrine, Set D:** static header + mobile sheet, cutout rise-in, gallery rail arrows, FAQ `<details>`, demo cart & specs dialogs with real state.
- For other styles, start with the tokens in the selected specification. Set the palette in one place and re-evaluate affected contrast pairs after a change.

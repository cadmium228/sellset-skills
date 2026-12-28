# Token recipes

These starting values illustrate one two-theme system. Reuse the project's tokens and theme policy. Bind the UI type token to the loaded Onest font using `typography.md`. For a single theme declare its `color-scheme` and use only its colors. In an existing Tailwind project omit the namespace resets (`--…-*: initial`) unless explicitly replacing those utilities. Check actual contrast after adapting the palette. See `color.md` for accent families.

## 16. Tokens (CSS + Tailwind v4)

### 16.1 `tokens.css` (any stack)

```css
/* tokens.css · apple-modern-ui */
:root {
  color-scheme: light dark;

  /* Color */
  --bg:             light-dark(#ffffff, #000000);
  --bg-2:           light-dark(#f5f5f7, #161617);
  --surface:        light-dark(#ffffff, #1d1d1f);
  --surface-2:      light-dark(#fafafc, #272729);
  --ink:            light-dark(#1d1d1f, #f5f5f7);
  --ink-2:          light-dark(#6e6e73, #a1a1a6);
  --ink-3:          light-dark(#86868b, #86868b);
  --hairline:       light-dark(rgb(0 0 0 / .08), rgb(255 255 255 / .10));
  --fill:           light-dark(rgb(0 0 0 / .04), rgb(255 255 255 / .08));
  --fill-2:         light-dark(rgb(0 0 0 / .08), rgb(255 255 255 / .14));
  --accent:         #0071e3;
  --accent-hover:   #006edb;
  --accent-pressed: #0066cc;
  --accent-text:    light-dark(#0066cc, #2997ff);
  --on-accent:      #ffffff;
  --focus:          light-dark(#0071e3, #2997ff);
  --danger:         light-dark(#d70015, #ff6961);
  --success:        light-dark(#207a39, #30d158);
  --warning:        light-dark(#c93400, #ff9f0a);
  --on-media:       #ffffff;
  --on-media-2:     rgb(255 255 255 / .8);
  --media-solid:    #1d1d1f;

  /* Glass */
  --glass-border:       light-dark(rgb(0 0 0 / .06), rgb(255 255 255 / .10));
  --glass-highlight:    light-dark(rgb(255 255 255 / .55), rgb(255 255 255 / .08));
  --glass-media-fill:   rgb(255 255 255 / .14);
  --glass-media-border: rgb(255 255 255 / .18);

  /* Fonts (next/font sets --font-onest and --font-geist-mono) */
  --font-sans: var(--font-onest, "Onest"), "Onest Variable", -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, "Helvetica Neue", Arial, sans-serif;
  --font-mono: var(--font-geist-mono, "Geist Mono"), "Geist Mono Variable", ui-monospace, "SF Mono", Menlo, Consolas, monospace;

  /* Type scale */
  --text-hero:     clamp(2.5rem, 1.25rem + 5.2vw, 5.75rem);
  --text-display:  clamp(2.25rem, 1.4rem + 3.2vw, 4rem);
  --text-title:    clamp(2rem, 1.5rem + 1.9vw, 3rem);
  --text-headline: clamp(1.375rem, 1.2rem + 0.6vw, 1.75rem);
  --text-lead:     clamp(1.1875rem, 1.05rem + 0.55vw, 1.5rem);
  --text-body:     1.0625rem;
  --text-callout:  0.9375rem;
  --text-caption:  0.8125rem;
  --text-fine:     0.75rem;

  /* Spacing and rhythm */
  --space-1: .25rem;  --space-2: .5rem;  --space-3: .75rem; --space-4: 1rem;   --space-5: 1.5rem;
  --space-6: 2rem;    --space-7: 3rem;   --space-8: 4rem;   --space-9: 5rem;   --space-10: 6rem;
  --space-11: 7.5rem; --space-12: 10rem; --space-13: 12.5rem;
  --section-sm: clamp(4rem, 3rem + 4vw, 7.5rem);
  --section:    clamp(5rem, 3rem + 7vw, 10rem);
  --section-lg: clamp(6rem, 3rem + 10vw, 12.5rem);

  /* Layout */
  --container: 80rem;  --container-wide: 90rem;  --measure: 65ch;
  --gutter: clamp(1.25rem, 4vw, 4rem);  --grid-gap: clamp(1rem, 2vw, 1.5rem);
  --header-h: 3.5rem;

  /* Radii */
  --radius-xs: 6px;  --radius-sm: 10px;  --radius-field: 12px;  --radius-md: 16px;
  --radius-card: 22px;  --radius-panel: 28px;  --radius-pill: 999px;

  /* Shadows: each layer's color depends on the theme (see Shadows in layout-glass.md) */
  --shadow-float:
    0 0 0 1px light-dark(transparent, rgb(255 255 255 / .08)),
    0 1px 1px light-dark(rgb(0 0 0 / .04), transparent),
    0 4px 12px light-dark(rgb(0 0 0 / .06), rgb(0 0 0 / .3)),
    0 16px 40px light-dark(rgb(0 0 0 / .10), rgb(0 0 0 / .5));
  --shadow-modal:
    0 0 0 1px light-dark(transparent, rgb(255 255 255 / .08)),
    0 2px 4px rgb(0 0 0 / .04),
    0 12px 32px light-dark(rgb(0 0 0 / .12), rgb(0 0 0 / .4)),
    0 40px 80px light-dark(rgb(0 0 0 / .16), rgb(0 0 0 / .6));
  --shadow-product: drop-shadow(3px 5px 30px rgb(0 0 0 / .22));

  /* Motion */
  --ease-out:      cubic-bezier(0.23, 1, 0.32, 1);
  --ease-out-expo: cubic-bezier(0.16, 1, 0.3, 1);
  --ease-in-out:   cubic-bezier(0.77, 0, 0.175, 1);
  --ease-drawer:   cubic-bezier(0.32, 0.72, 0, 1);
  --ease-soft:     cubic-bezier(0.33, 1, 0.68, 1);
  --ease-exit:     cubic-bezier(0.55, 0.055, 0.675, 0.19);
  --dur-press: 120ms;  --dur-hover: 180ms;  --dur-ui: 240ms;  --dur-overlay: 320ms;
  --dur-sheet: 450ms;  --dur-reveal: 800ms; --dur-open: 1100ms;
  --stagger-line: 90ms;  --stagger-item: 60ms;  --stagger-char: 24ms;

  /* Layers */
  --z-raised: 10;  --z-sticky: 20;  --z-header: 40;  --z-popover: 60;  --z-overlay: 100;  --z-toast: 1000;
}

/* Manual theme choice over the system one */
:root[data-theme="light"] { color-scheme: light; }
:root[data-theme="dark"]  { color-scheme: dark; }
```

`light-dark()` is supported in Chrome 123+, Safari 17.5+, Firefox 120+. For older browsers, duplicate the colors in `@media (prefers-color-scheme: dark)`.

### 16.1.1 Support baseline and fallback

Without `light-dark()`, a color token resolves to an invalid value and the whole palette collapses, not just one swatch. Test the oldest target or declare the baseline above as a requirement.

If older browsers must work, keep opaque fallback values outside a support query and let the modern declarations win where supported:

```css
:root { --bg: #ffffff; --ink: #1d1d1f; }                 /* fallback, extend for every token used */
@media (prefers-color-scheme: dark) {
  :root { --bg: #000000; --ink: #f5f5f7; }
}
@supports (color: light-dark(#000, #fff)) {
  :root { --bg: light-dark(#ffffff, #000000); --ink: light-dark(#1d1d1f, #f5f5f7); }
}
```

- Extend the fallback for each token actually used; a partially defined palette is worse than none.
- A manual `[data-theme]` choice needs its own light/dark value copies inside the fallback; the system media query alone does not cover it.
- Do not place the fallback after the `light-dark()` declarations without `@supports`: the later declaration wins in every browser.

### 16.2 Base

```css
*, *::before, *::after { box-sizing: border-box; }
html {
  font-size: 100%;
  background: var(--bg);
  color: var(--ink);
  font-family: var(--font-sans);
  -webkit-font-smoothing: antialiased;
  -moz-osx-font-smoothing: grayscale;
  font-synthesis: none;
  text-size-adjust: 100%;
  scroll-padding-top: calc(var(--header-h) + 1rem);
  accent-color: var(--accent);
  caret-color: var(--accent);
  scrollbar-color: color-mix(in srgb, var(--ink) 28%, transparent) transparent;
}
body { margin: 0; min-height: 100svh; font-size: var(--text-body); line-height: 1.5; }
h1, h2, h3, h4 { margin: 0; font-weight: 600; text-wrap: balance; overflow-wrap: break-word; }
p { margin: 0; text-wrap: pretty; }
img, video { display: block; max-width: 100%; height: auto; }
button, input, select, textarea, output { font-family: inherit; }
::selection { background: color-mix(in srgb, var(--accent) 24%, transparent); color: inherit; }
:focus-visible { outline: 2px solid var(--focus); outline-offset: 2px; }
.sr-only { position: absolute; width: 1px; height: 1px; margin: -1px; padding: 0; overflow: hidden; clip: rect(0 0 0 0); white-space: nowrap; border: 0; }
.nowrap { white-space: nowrap; }
@media (prefers-reduced-motion: no-preference) { html { scroll-behavior: smooth; } }
```

The 17 px font size is set on `body`, not `html`: otherwise `1rem` becomes 17 px and the whole scale shifts.

### 16.3 Tailwind v4

```css
/* app/globals.css */
@import "tailwindcss";
@import "./tokens.css";   /* shadows, glass, durations, section rhythm, header offsets */
/* Optional: import the complete block from “Glass: recipes and fallbacks” as glass.css. */
/* @import "./glass.css" layer(utilities); */

@theme {
  --color-*: initial;   /* drop the stock palette (indigo-500 etc.) */
  --color-bg: light-dark(#ffffff, #000000);
  --color-bg-2: light-dark(#f5f5f7, #161617);
  --color-surface: light-dark(#ffffff, #1d1d1f);
  --color-surface-2: light-dark(#fafafc, #272729);
  --color-ink: light-dark(#1d1d1f, #f5f5f7);
  --color-ink-2: light-dark(#6e6e73, #a1a1a6);
  --color-ink-3: #86868b;
  --color-hairline: light-dark(rgb(0 0 0 / .08), rgb(255 255 255 / .10));
  --color-fill: light-dark(rgb(0 0 0 / .04), rgb(255 255 255 / .08));
  --color-fill-2: light-dark(rgb(0 0 0 / .08), rgb(255 255 255 / .14));
  --color-accent: #0071e3;
  --color-accent-hover: #006edb;
  --color-accent-pressed: #0066cc;
  --color-accent-text: light-dark(#0066cc, #2997ff);
  --color-on-accent: #ffffff;
  --color-focus: light-dark(#0071e3, #2997ff);
  --color-danger: light-dark(#d70015, #ff6961);
  --color-success: light-dark(#207a39, #30d158);
  --color-warning: light-dark(#c93400, #ff9f0a);
  --color-on-media: #ffffff;
  --color-media-solid: #1d1d1f;

  --text-*: initial;    /* our scale only, no 9 near-identical sizes */
  --text-hero: clamp(2.5rem, 1.25rem + 5.2vw, 5.75rem);
  --text-hero--line-height: 1;
  --text-hero--letter-spacing: -0.035em;
  --text-hero--font-weight: 600;
  --text-display: clamp(2.25rem, 1.4rem + 3.2vw, 4rem);
  --text-display--line-height: 1.04;
  --text-display--letter-spacing: -0.03em;
  --text-display--font-weight: 600;
  --text-title: clamp(2rem, 1.5rem + 1.9vw, 3rem);
  --text-title--line-height: 1.08;
  --text-title--letter-spacing: -0.025em;
  --text-title--font-weight: 600;
  --text-headline: clamp(1.375rem, 1.2rem + 0.6vw, 1.75rem);
  --text-headline--line-height: 1.2;
  --text-headline--letter-spacing: -0.015em;
  --text-headline--font-weight: 600;
  --text-lead: clamp(1.1875rem, 1.05rem + 0.55vw, 1.5rem);
  --text-lead--line-height: 1.35;
  --text-lead--letter-spacing: -0.01em;
  --text-body: 1.0625rem;
  --text-body--line-height: 1.5;
  --text-callout: 0.9375rem;
  --text-callout--line-height: 1.45;
  --text-caption: 0.8125rem;
  --text-caption--line-height: 1.38;
  --text-caption--letter-spacing: 0.005em;
  --text-fine: 0.75rem;
  --text-fine--line-height: 1.33;
  --text-fine--letter-spacing: 0.01em;

  --radius-*: initial;
  --radius-xs: 6px;
  --radius-sm: 10px;
  --radius-field: 12px;
  --radius-md: 16px;
  --radius-card: 22px;
  --radius-panel: 28px;
  --radius-pill: 999px;

  --ease-*: initial;
  --ease-out: cubic-bezier(0.23, 1, 0.32, 1);
  --ease-out-expo: cubic-bezier(0.16, 1, 0.3, 1);
  --ease-in-out: cubic-bezier(0.77, 0, 0.175, 1);
  --ease-drawer: cubic-bezier(0.32, 0.72, 0, 1);
  --ease-soft: cubic-bezier(0.33, 1, 0.68, 1);

  --drop-shadow-product: 3px 5px 30px rgb(0 0 0 / .22);
  --container-page: 80rem;
  --container-wide: 90rem;
}

@theme inline {
  --font-sans: var(--font-onest, "Onest"), "Onest Variable", system-ui, sans-serif;
  --font-mono: var(--font-geist-mono, ui-monospace), "SF Mono", Menlo, monospace;
}

```

- **Glass utilities.** Use one copy of the complete CSS from [Glass: recipes and fallbacks](layout-glass.md#75-glass-recipes-and-fallbacks). For plain classes, save it as `glass.css` and enable the import above. If Tailwind variants are needed, put the blocks at the top level of the Tailwind stylesheet instead. Change the outer selectors `.glass`, `.glass-media`, `.glass--panel` to `@utility glass`, `@utility glass-media`, `@utility glass--panel`, retaining each opaque base and all nested conditions. Keep the CSS tokens those rules use (`--surface`, `--ink`, `--bg`, `--on-media`, `--media-solid`, glass and shadow values), or alias them to the project's theme.
- Shadows and durations come from `tokens.css`: `shadow-(--shadow-float)`, `shadow-(--shadow-modal)`, `duration-(--dur-ui)`.
- One source of truth. In a Tailwind project, the scale, radii and curves live in `@theme`, while `tokens.css` keeps shadows, glass, durations, section rhythm and `--header-h` (identical names with identical values don't conflict, but must never diverge).
- Use the project spacing scale. For the sample system, typical Tailwind steps include `1, 2, 3, 4, 6, 8, 12, 16, 20, 24, 30, 40, 50`.
- A short standalone action can use `class="inline-flex min-h-11 max-w-full items-center justify-center gap-2 rounded-pill bg-accent px-5 py-2 text-callout font-medium text-on-accent transition-colors hover:bg-accent-hover active:bg-accent-pressed"`. Match grouped actions to their neighbors and allow long labels to grow.

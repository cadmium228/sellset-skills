> **apple-modern-ui** skill · `references/typography.md` · holds §4. See **Resources** in `SKILL.md` for related files. Cite headings rather than section numbers.

## 4. Typography

Use Onest for all new and redesigned UI unless the user explicitly requests another family. Vary hierarchy using the type scale, weights and spacing. Keep comparison values aligned. Reserve monospace for code. Check glyph coverage, weights and features in the shipped files.

### 4.1 Onest: what matters

- **Variable, `wght` axis 100–900**, one upright style. No italic: don't fake it (`font-synthesis: none`). Emphasis is weight 600, not italic.
- **Full Latin and Cyrillic coverage**, including guillemets, quotes, dashes, ellipsis, currency and numero signs.
- **OpenType:** `tnum`, `pnum`, `case`, `calt`, `locl`, `ordn`, `sups`, `salt`, `ss01`, `ss02`.
  - `ss01` changes the forms of `a` (Latin and Cyrillic), `f`, `g`, `l`, `t`, `y` and the figure `1`; `ss02` changes `a` (Latin and Cyrillic), `l`, `t`, `y`. Enable only after a visual check at display size, and project-wide at once: `font-feature-settings: "ss01"`.
  - `tnum` for prices, tables, timers, counters (`font-variant-numeric: tabular-nums`).
- **No `opsz` axis**, so size optics are set manually via tracking and leading (see **Tracking and leading by size**).
- **Onest has no non-breaking hyphen U+2011 and no ⌘ sign (U+2318):** the browser falls back to a system font for them. Write compounds with a regular hyphen and wrap in `<span class="nowrap">` (`white-space: nowrap`) when needed; show keys in `<kbd>` with the system font.
- **Don't embed SF Pro:** Apple's license doesn't allow web hosting. SF is allowed only as a system fallback via `-apple-system`.

```css
--font-sans: var(--font-onest, "Onest"), "Onest Variable", -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, "Helvetica Neue", Arial, sans-serif;
--font-mono: var(--font-geist-mono, "Geist Mono"), "Geist Mono Variable", ui-monospace, "SF Mono", Menlo, Consolas, monospace;
```

### 4.2 Loading

**Next.js (recommended):** self-hosting, subsetting and a metric fallback out of the box.

```ts
// app/fonts.ts
import { Onest, Geist_Mono } from "next/font/google";

export const onest = Onest({
  subsets: ["latin", "cyrillic"],
  display: "swap",
  variable: "--font-onest",
});

export const geistMono = Geist_Mono({
  subsets: ["latin", "cyrillic"],
  display: "swap",
  variable: "--font-geist-mono",
});

// app/layout.tsx → <html lang="en" className={`${onest.variable} ${geistMono.variable}`}>
```

**Vite, Astro, SvelteKit, Nuxt:** Fontsource.

```bash
npm i @fontsource-variable/onest @fontsource-variable/geist-mono
```

```ts
import "@fontsource-variable/onest";        // font-family: "Onest Variable"
import "@fontsource-variable/geist-mono";   // font-family: "Geist Mono Variable"
```

**Local or standalone HTML**

Copy `assets/Onest.ttf` and `assets/OFL.txt` from the skill alongside the project. The font is the variable [Onest from Google Fonts](https://github.com/google/fonts/tree/main/ofl/onest), SIL OFL 1.1. In standalone HTML encode the TTF bytes into a `data:font/ttf;base64,…` URL and include the copyright and full OFL text in the source. No network or installed system copy should be necessary.

```css
@font-face {
  font-family: "Onest";
  src: url("./assets/Onest.ttf") format("truetype");
  font-style: normal;
  font-weight: 100 900;
  font-display: swap;
}
:root { --font-sans: "Onest", system-ui, sans-serif; }
body { font-family: var(--font-sans); font-synthesis: none; }
button, input, select, textarea, output { font-family: inherit; }
```

Check `font` shorthands on wordmarks, buttons and overlays. Await `document.fonts.ready`, then use the browser's Rendered Fonts panel or `CSS.getPlatformFontsForNode` on actual headings, controls, numeric values and localized body text. A computed family name alone can hide a failed download. Recheck wrapping on narrow screens after the font loads.

Rules: load only the weight range in use; preload only the critical file (the active script's subset, e.g. Latin for `lang="en"`); `font-display: swap`; a fallback of the same kind (grotesque → system grotesque).

### 4.3 Scale

| Token | Size (390 → 1440 px) | Weight | Leading | Tracking | Use |
|---|---|---|---|---|---|
| `--text-hero` | `clamp(2.5rem, 1.25rem + 5.2vw, 5.75rem)` · 40 → 92 | 600 | 1.0 | -0.035em | optional display title |
| `--text-display` | `clamp(2.25rem, 1.4rem + 3.2vw, 4rem)` · 36 → 64 | 600 | 1.04 | -0.03em | key section headings |
| `--text-title` | `clamp(2rem, 1.5rem + 1.9vw, 3rem)` · 32 → 48 | 600 | 1.08 | -0.025em | regular section h2 |
| `--text-headline` | `clamp(1.375rem, 1.2rem + 0.6vw, 1.75rem)` · 22 → 28 | 600 | 1.2 | -0.015em | h3, card titles |
| `--text-lead` | `clamp(1.1875rem, 1.05rem + 0.55vw, 1.5rem)` · 19 → 24 | 400 | 1.35 | -0.01em | hero subtitle, lead |
| `--text-body` | `1.0625rem` · 17 | 400 | 1.5 | 0 | body text (17, like Apple) |
| `--text-callout` | `0.9375rem` · 15 | 400 / 500 | 1.45 | 0 | navigation, buttons, field labels |
| `--text-caption` | `0.8125rem` · 13 | 400 | 1.38 | +0.005em | media captions, helper text |
| `--text-fine` | `0.75rem` · 12 | 400 | 1.33 | +0.01em | footnotes, legal text (minimum) |

- Use a small set of sizes with clear roles. For reading, prioritize the body measure. For a working screen, use a modest title and a consistent row rhythm. Reserve large display steps for words that deserve to dominate. Heading semantics are independent of visual size.
- Set `clamp()` bounds in `rem` and test real enlargement and reflow. No fixed ratio between bounds guarantees zoom support.
- Sizes in `rem`, spacing around text in `rem`/`em`: the page must respect the user's font size.

### 4.4 Tracking and leading by size

| Size | Tracking | Leading |
|---|---|---|
| ≥ 72 px | -0.035…-0.04em (limit -0.04em) | 0.98–1.02 |
| 48–72 px | -0.03em | 1.02–1.06 |
| 32–48 px | -0.025em | 1.08–1.12 |
| 24–32 px | -0.015…-0.02em | 1.15–1.2 |
| 19–24 px | -0.01em | 1.3–1.4 |
| 15–18 px | 0 (leave as is) | 1.45–1.55 |
| 12–14 px | +0.005…+0.01em | 1.33–1.4 |

- **Light text on dark:** leading +0.03–0.05, tracking +0.005em, weight 20–40 axis units lighter (400 → 370, 600 → 570). Light on dark visually "gains weight".
- **Text on glass and over photos (vibrancy):** the opposite, one step denser (labels 500 instead of 400) and higher contrast.
- Capitals appear only in abbreviations: tracking 0…+0.03em.
- Optical alignment: a display heading starting with a round or diagonal letter ("O", "A", "V") is shifted -0.02…-0.04em left when it is edge-aligned with text.

### 4.5 Weights

- **400** text, **500** controls (buttons, navigation, field labels), **600** headings. The hero may use 600–650 via the variable axis.
- Use these weights as a starting point for Onest. Keep roles distinct at the actual rendering size. Other faces may need different weights to achieve the same hierarchy. Avoid synthetic styles.
- Secondary text is distinguished by **ink-2 color**, not by a lighter weight or smaller size.

### 4.6 Line breaks and measure

- **h1:** prefer a concise headline and roughly `20ch` measure. Two desktop lines are a useful starting point, not a mobile limit. Allow additional lines for real content, translation and enlarged text; never clip or shrink essential wording to meet a quota. h2 around `30ch`, h3 around `40ch` are starting measures.
- **Paragraph:** 45–75 characters (`max-inline-size: 65ch`), 35–60 on mobile.
- `text-wrap: balance` for h2–h4, short centered blocks and captions; `text-wrap: pretty` for paragraphs (no one-word last lines). h1: an authored `<br>` by meaning, verified at all widths, or `balance` (see the core typography guardrails).
- **Non-breaking spaces:** use selectively for short semantic groups, especially number + unit. Do not glue an entire sentence or headline together; check narrow layouts and enlarged text.
- `hyphens: manual` by default; never hyphenate headings. URLs and e-mails: `overflow-wrap: anywhere`. Display headings: `overflow-wrap: break-word` and `min-width: 0` on the grid/flex parent.
- Within the same column, leave more space before a new heading than between it and the content it introduces. For paragraphs choose spacing or first-line indents according to the editorial system.

### 4.7 Typesetting details

```css
html {
  font-family: var(--font-sans);
  font-size: 100%;                 /* respect the user's setting */
  -webkit-font-smoothing: antialiased;
  -moz-osx-font-smoothing: grayscale;
  font-synthesis: none;
  font-kerning: normal;
  text-size-adjust: 100%;
}
.num, td, .price, time { font-variant-numeric: tabular-nums; }
.prose a {
  color: var(--accent-text);
  text-decoration-line: underline;
  text-decoration-thickness: 0.07em;
  text-underline-offset: 0.18em;
}
code, pre { font-family: var(--font-mono); font-size: 0.92em; letter-spacing: 0; }
kbd { font-family: system-ui, -apple-system, sans-serif; font-size: 0.92em; }   /* ⌘ ⌥ ⇧ exist in system fonts */
```

- Mono only for real code, commands and measurements.
- Numbers in copy are written as digits ("3 steps", not "three steps"), with a non-breaking space between number and unit.

### 4.8 Localized typography

- Use the punctuation of the document language, not a mix: English curly quotes “ ” and ‘ ’, or guillemets « » where the locale calls for them; ellipsis `…`; numero sign `№` where used; typographic apostrophe `’`.
- Money and numbers: group digits and attach the currency sign with a non-breaking space as the locale requires (`$1,290` in en-US, `1 290 €` in de-DE — via `Intl.NumberFormat(locale)`). Minus in numbers: `−20 %` (U+2212), not a hyphen.
- Units with a non-breaking space: `10&nbsp;MB`, `5&nbsp;min`, `<kbd>⌘</kbd>&nbsp;<kbd>K</kbd>`. Write `%` consistently across the project.
- Dates and time: use the document locale, e.g. `March 12, 2026`, `18:30`, via `Intl.DateTimeFormat(locale, …)`.
- Ranges in UI phrases as words ("from 10 to 20 minutes"); `10–20` (en dash, no spaces) is fine in tables and specs.
- Headings and buttons in sentence case ("Copy command", not "Copy Command"). No all-caps lines.

### 4.8.1 Labels, numbering and eyebrows

- **No leading-zero labels.** `01`, `02`, `03` are banned as eyebrows, section indices, card labels, list markers and slide numbers. Plain `1`, `2`, `3` are valid numerals, but do not add numbering merely to make a layout look designed; use it only when the content is genuinely ordered.
- Do not number slides or sections unless the user explicitly needs navigation by number. Even then write `1`, not `01`.
- **No filler eyebrows.** Strings like "Interactive concept · 2026", "01 · Roast profile demo" stacked above "Medium roast", "Slide 03" or "Section 02" are banned. They repeat the heading, invent a taxonomy or add a meaningless year.
- An eyebrow must carry a real fact the heading does not: a verified status, category or date that helps the reader. If it cannot, delete the eyebrow and let the heading start the block.
- If a date is real and useful, write it normally ("Updated March 12, 2026"); do not decorate it with "concept", "demo" or a middle dot.

### 4.9 Verify Onest coverage

Check the scripts, punctuation, numerals and weights in the shipped text, including localized forms and dialogs. If a script needs additional glyphs, use a compatible fallback for those glyphs and report the exception. Keep Onest for supported content. If the font fails to load, repair its delivery before marking typography as verified.

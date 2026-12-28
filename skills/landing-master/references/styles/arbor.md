# Style Arbor · organic and material

**First-screen example (Character-led):** Ember, a coffee roastery. Frame a material detail in an arch, using paper grain and a deep green field. This is a fictional brief; mark any mockup as a demo in plain fine print.

A page made of material: a neutral field, deep green chapters, arch-topped photographs, a paper grain, macro shots of the real thing and hand-drawn details that point at facts. Softness in the shapes, strictness in the measurements. Built from the organic / earthen pages that galleries file under "Minimal" and "Pastel Colors" (the evidence here is thin — see Research notes) and from the Huts case in `../design-cases.md` §2.

Use for skincare and cosmetics, wellness, food and drink (coffee, bakery, chocolate), plants, eco products, yoga, ceramics, home textiles and weddings. The visitor is unaware to product-aware and buys with the senses, then checks the facts. See [page structure](../landing-structure.md) and [gallery observations](../best-practices.md) §1 (Organic / soft / earthen) and [offer examples](../offer-types.md) (Health & wellness, E-commerce / DTC).

## When to pick it

- The product has a material worth photographing close: a texture, a leaf, a crumb, a glaze.
- The palette can come from the material itself (moss, cocoa, oat, indigo dye) rather than from a UI kit.
- Warmth is honest: the brand really is natural or handmade.

Not when warmth would be a costume for a technical or financial product (Ledger, Frame), and never as the reflex "cream + terracotta" — that pair is an AI default; Arbor's default is green-led on a cool neutral field.

## Palette · Set L "moss & stone" (measured)

| Token | Value | Role | Contrast (measured) |
|---|---|---|---|
| `--bg` | `#e8ece3` | field — a cool green-grey, not cream | `--ink` on it 12.55; `--ink-2` 5.80 |
| `--surface` | `#f7f8f4` | cards, the set block | `--ink-2` on it 6.51 |
| `--ink` | `#1b2a1f` | text | 12.55 on field |
| `--ink-2` | `#4f5d53` | body text, captions | 5.80 on field, 6.51 on surface |
| `--hairline` | `#cdd5c8` | rules, card borders | decorative |
| `--moss` | `#1e3a29` | deep chapter, primary button | `--on-moss` on it 11.02; `--on-moss-2` 7.11 |
| `--moss-hover` | `#16301f` | button hover | label on it 12.63 |
| `--on-moss` / `--on-moss-2` | `#eef3ea` / `#b9c8ba` | text on moss | 11.02 / 7.11 |
| `--ochre-ink` | `#8f5a0a` | links and small marks as text | 4.83 on field, 5.42 on surface |
| `--ochre` | `#c98a2b` | decorative only: hand-drawn arrows, dots, swatches — never text | — |
| `--focus` / `--focus-on-moss` | `#1b2a1f` / `#e9c46a` | 2 px focus rings | `#e9c46a` on moss 7.43 |

Swap rule: the deep chapter takes the material's colour (cocoa brown, oat, indigo dye, clay), the field stays a quiet neutral tinted toward it. Measure ink, muted, button label and focus against each new field. Ochre never carries text: `#c98a2b` on the field is 2.45:1 — use `--ochre-ink` for anything readable.

## Typography example (soft serif display + Onest)

- **Display face** — a text serif with a human voice. Cyrillic pages: **Literata** 400–500 (variable optical size), **Source Serif 4** 400–500 (optical size), **Lora**, **Alegreya**, **Bitter** (slab, sturdier), **Piazzolla**. Latin-only: **Fraunces** (variable `SOFT`, `WONK`, optical size — the archetype of the style) and **Newsreader**. Coverage: `../design-cases.md` §5.
- **Hero H1:** `clamp(2.4rem, 1.4rem + 4.4vw, 5.75rem)` · 38.4 → 92 px, weight 400–500, leading 1.04–1.08, tracking -0.015em, sentence case.
- **Section H2:** `clamp(1.75rem, 1.2rem + 2vw, 3rem)`, weight 400–500. **H3:** 20–22 px / 500 Onest.
- **Body/UI (e.g. Onest):** 17 px / 400, leading 1.6; captions 13–14 px `--ink-2`; labels 12–13 px / 500 in sentence case — no tracked caps.
- **Hand-drawn annotation:** inline SVG paths (arrow, circle, underline), 1.5–2 px stroke in `--ochre`, drawn once on reveal. Handwritten notes are illustrations, never a third typeface.

## Surfaces, masks, buttons

| Token | Value | Where |
|---|---|---|
| `--radius-arch` | `50% 50% 0 0 / 28% 28% 0 0` (or `999px 999px 0 0` on a square) | the signature: arch-topped photo masks |
| `--radius-blob` | `42% 58% 55% 45% / 48% 40% 60% 52%` | colour fields behind an object |
| `--radius-card` | `28px` | cards, the set block |
| `--radius-control` | `999px` | pill buttons and inputs |

- **One mask family per page:** arches, half-arches and ovals, applied to every photograph; mixed radii read as accidental.
- **Grain:** an SVG `feTurbulence` noise as a data-URI background at 4–6 % opacity over colour chapters (`aria-hidden`, dropped under forced colors). Grain sits on the AI-tell lists as well as on the trend lists — keep it only where the material (paper, stone, leaf) earns it, never on every section (`../best-practices.md` §4).
- **Cards:** `--surface`, 1 px `--hairline`, radius 28, no shadow — or the hairline as the only edge.
- **Buttons:** moss fill, pill, label Onest 600 in `--on-moss` (11.02), 48–52 px; hover `--moss-hover`; press `translateY(1px)`. Secondary: hairline pill with an ink label. Links: `--ochre-ink` with a 1 px underline.
- **Icons:** 1.5 px stroke, round caps, botanical or linear, drawn from the product's world.
- **Ledger:** a hairline table for ingredients or ritual facts — rows separated by hairlines, numerals tabular.

## Page structure (example: a skincare brand called Mallow)

1. **Header:** field or surface; serif wordmark; 3–4 anchors; bag icon with a real count; pill CTA "Shop the set".
2. **Hero — a feature opening, not a split:** the H1 spans the full width at the top; under it a tall arch-masked macro photograph stands right of centre with a small second arch overlapping it; the sub, the CTA and three material facts sit in the column to its left, as in a magazine feature. H1 + one sentence + primary action fit 1440×900 and 390×844.
3. **Ingredients ledger:** a hairline table — ingredient · what it does · concentration (when real) — with round macro swatches of each material.
4. **Ritual — a filmstrip:** three arch-masked photographs in order with a verb as each title ("Cleanse", "Press", "Seal") and one line under it; no numbered circles.
5. **Results:** only real, sourced numbers with the sample size ("112 volunteers, 28 days, independent lab") — or matched before/after photographs, or process facts. Otherwise omit the block.
6. **Moss chapter:** a full-bleed deep-green section — a founder pull-quote, sourcing and certification facts with links, one arch photograph.
7. **Reviews:** real, with skin type or age range as metadata; a licensed portrait or no avatar.
8. **The set — product-in-frame (P3):** the products on a blob of `--surface`, price, what is included, "Add to cart" driving a real cart or an honest demo dialog.
9. **FAQ + footer:** split FAQ; footer with contacts, legal, the plain demo note.

## Optional motion

- **Signature scene — the arch reveal:** images grow out of their masks (scale 1.1 → 1 inside the arch, 900 ms, expo) once as they enter; the hand-drawn annotations stroke-draw after them.
- **Supporting:** header state; product photos zoom 1.04 on hover; pills darken; `<details>` accordion.
- **Budget:** nothing bounces, no parallax stacks, no cursor followers, the grain is static. Reduced motion / no JS: images and annotations are visible at once.

## Responsive

- **1440:** H1 80–92 px full width, arch photograph 4:5 right of centre, ledger three columns.
- **768:** H1 ≈ 56 px; the arch photograph full-width under the text; the filmstrip scrolls in a snap rail.
- **390 / 320:** H1 38–40 px; arch 4:5 full width; ledger becomes stacked definition rows; the filmstrip is a vertical column; tap targets ≥ 44 px.

## Adapt to the material

Build the composition from the material. A roaster can pair the bean’s green and roasted stages at the same scale. A ceramicist can align the raw edge and glazed surface. Use the arch when it frames that comparison, or keep the material’s natural outline.

Keep details legible without texture. If a static scan flags colour inside the grain data URI, inspect the final surface, including text contrast and forced colours.

## Anti-copy rules

- No "clean beauty" claims without a standard behind them; no miracle wording (see [health claims guidance](../regulation.md)); no invented test results.
- No cream + terracotta reflex; no third typeface for handwritten notes; no mixed mask shapes.
- No identical icon-card rows; no stat banner (a result without a sample size and a source is decoration).
- No stock photography that could belong to any brand: the material is the proof.

## Research notes

- Organic / earthen: warm tactile surfaces, a soft serif with a humanist sans, arch-topped frames and organic radii, off-grid stagger, paper-grain noise, real photography. **The evidence is thin** — no gallery files the style under its own tag and the exemplars are tag-inferred; avoid decoration replacing real photos, washed-out text and imperfection that reads as carelessness (§1 #16).
- DTC: show shipping and total price early, and link independent reviews when available ([offer examples](../offer-types.md), E-commerce / DTC).
- Health & wellness: calibrated outcomes, typical results, credentials ([offer examples](../offer-types.md), Health & wellness).

## Tokens · Set L

Use the [shared defaults and components](../tokens.md) with this set.

```css
:root {
  color-scheme: light;

  --bg: #e8ece3;  --surface: #f7f8f4;  --ink: #1b2a1f;  --ink-2: #4f5d53;  --hairline: #cdd5c8;
  --moss: #1e3a29;  --moss-hover: #16301f;  --on-moss: #eef3ea;  --on-moss-2: #b9c8ba;
  --ochre-ink: #8f5a0a;  --ochre: #c98a2b;
  --focus: #1b2a1f;  --focus-on-moss: #e9c46a;
  --danger: #9b2c1c;  --success: #2f6b4a;
  --bg-2: var(--surface);
  --accent: var(--moss);  --on-accent: var(--on-moss);
  --accent-hover: var(--moss-hover);  --accent-text: var(--ochre-ink);
  --panel-bg: var(--moss);  --focus-on-dark: var(--focus-on-moss);

  --font-display: "Literata", Georgia, serif;
  --font-sans: "Onest", "Onest Variable", system-ui, -apple-system, "Segoe UI", Roboto, "Helvetica Neue", Arial, sans-serif;

  --text-hero: clamp(2.4rem, 1.4rem + 4.4vw, 5.75rem);      /* 38.4 → 92 px */
  --text-display: clamp(1.75rem, 1.2rem + 2vw, 3rem);       /* 28 → 48 px */
  --text-card: 1.3125rem;  --text-lead: clamp(1.125rem, 1rem + 0.45vw, 1.375rem);
  --text-body: 1.0625rem;  --text-small: 0.9375rem;  --text-caption: 0.8125rem;

  --section: clamp(4.5rem, 2.8rem + 5.5vw, 8.5rem);
  --container: 80rem;  --gutter: clamp(1.25rem, 3.4vw, 3rem);  --grid-gap: clamp(1rem, 1.6vw, 1.5rem);
  --header-h: 4.25rem;

  --radius-arch: 50% 50% 0 0 / 28% 28% 0 0;
  --radius-blob: 42% 58% 55% 45% / 48% 40% 60% 52%;
  --radius-card: 28px;  --radius-control: 999px;

  --ease-out: cubic-bezier(0.23, 1, 0.32, 1);
  --ease-out-expo: cubic-bezier(0.16, 1, 0.3, 1);
  --dur-press: 120ms;  --dur-hover: 180ms;  --dur-ui: 240ms;  --dur-reveal: 900ms;  --stagger-item: 90ms;

  --z-raised: 10;  --z-header: 40;  --z-overlay: 100;
}
```

# Style Frame · product-led SaaS

**First-screen example (05 · Proof-led):** Quay, a support inbox. Put a real inbox view inside a crisp frame and align the first step with the interface it describes. This is a fictional brief; mark any mockup as a demo in plain fine print.

The real interface is the hero: a crisp browser, app or phone frame holding the product doing its job, on a cool paper field with a monochrome chrome and one brand accent. Sections are built from framed UI, captioned feature splits and a pinned story — proof by showing the thing, not by describing it. Built from the "Stripe-style" corporate SaaS pages galleries file (Land-book "Stripe Style" / "Apple Style", saaslandingpage.com) and the cases in `../design-cases.md` §2 (LocalCan, Vessa, Cofounder), minus their defaults.

Use when there is a real product to show: SaaS and B2B tools, internal apps, analytics, fintech apps, productivity, AI products (real input → output), mobile and web apps. The visitor is solution- to product-aware and decides in about a minute. Selling structure: `../landing-structure.md`; evidence: `../best-practices.md` §1 (Corporate SaaS, Apple-like, Bento, Dark tech) and §3 (B2B SaaS, AI product, Mobile app).

## When to pick it

- Real UI exists: screenshots, recorded flows or a live embed. No fake dashboards — if the UI is not real yet, record a labelled prototype or pick Ledger (argument by facts) or Contour.
- The product does something visible in one screen (inbox cleared, chart updated, document signed).
- A calm, light (or graphite) page with one accent fits the brand.

Not when the product is code (Terminal), one physical product carries the page (Vitrine), or the buyer is a committee that needs numbers before pictures (Ledger).

## Palette · Set F (measured, two skins)

| Token | Light "paper & cobalt" | Dark "graphite & mint" | Role |
|---|---|---|---|
| `--bg` | `#f4f6f9` | `#0f1216` | page field |
| `--surface` | `#ffffff` | `#171b21` | frames, quote cards, plan tiles |
| `--ink` | `#0f1419` (18.51 on surface) | `#e9edf2` (15.97 on bg) | text |
| `--ink-2` | `#56606b` (6.40 on surface, 5.91 on bg) | `#a3adb8` (8.25 on bg, 7.59 on surface) | muted text, captions |
| `--hairline` | `#e2e6eb` | `rgb(255 255 255 / .12)` | borders |
| `--frame` | `#0f1419` | `#0a0c0f` | window chrome bar |
| `--accent` | `#2a3fd0` (white on it 7.72; as text on surface 7.72; on tint 6.55) | `#5fe0b0` (ink on it 11.42; as text on bg 11.42) | primary action, links, focus, one chart line |
| `--accent-hover` | `#2234b4` | `#8aeac6` | hover |
| `--accent-tint` | `#e8ecfb` | `rgb(95 224 176 / .12)` | selected row, callout background |
| `--focus` | `#0f1419` | `#5fe0b0` | 2 px focus ring |
| `--danger` / `--success` | `#b3170f` / `#1a7a3c` | `#ff8a80` / `#5fe0b0` | status |

Pick the skin by where the real UI looks right: a light app on the light skin, a dark app on the dark skin, so the frame sits in the page instead of punching a hole in it. The accent colours only the primary action, links, focus and one data line — the screenshot supplies every other colour. Never ship the framework default blue: cobalt `#2a3fd0` is the example, the brand's own accent replaces it after measuring the same pairs.

## Typography (display + Onest)

- **Display face** — a clean grotesque with a point of view. Cyrillic pages: **Golos Text** 500–700, **Wix Madefor Display** 500–700, **Jost** 500–600 (geometric). Latin-only: **Hanken Grotesk**, **Schibsted Grotesk**, **Host Grotesk**, or **Bricolage Grotesque** 700–800 at a wide optical size for a characterful voice. Coverage: `../design-cases.md` §5.
- **Hero H1:** `clamp(2.5rem, 1.4rem + 4.4vw, 5.5rem)` · 40 → 88 px, weight 600, tracking -0.025em, leading 1.02; a headline of roughly five words ("Close every ticket, first time."), at most 3 lines.
- **Section H2:** `clamp(1.6rem, 1.2rem + 1.6vw, 2.4rem)` · 25.6 → 38.4 px, weight 600. **Feature H3:** 20–22 px / 600 Onest.
- **Onest body/UI:** 17 px / 400, leading 1.55; UI labels 13–14 px / 500; captions 13–14 px `--ink-2`; frame title 12–13 px / 500.

## Surfaces, radii, buttons

| Token | Value | Where |
|---|---|---|
| `--radius-control` | `8px` | buttons, inputs |
| `--radius-frame` | `12px` | browser / app window frames |
| `--radius-card` | `16px` | quote cards, plan tiles |
| `--radius-thumb` | `10px` | thumbnails, logo tiles |
| `--radius-pill` | `999px` | status and version chips only |

- **Frame:** 1 px `--hairline` border, a 36–40 px chrome bar carrying the real route or window name ("app.quay.dev/inbox"), not three decorative dots. One soft shadow under frames only: `0 1px 2px rgb(15 20 25 / .06), 0 12px 32px rgb(15 20 25 / .08)`. Cards are flat with a hairline.
- **Buttons:** primary accent fill, radius 8, Onest 600, 44–48 px (52 px in the hero); hover `--accent-hover`; press `translateY(1px)`. Secondary: `--surface` + 1 px hairline + ink label. Tertiary: accent text link with a 1 px underline. Focus ring 2 px `--focus`. Labels verb + object ("Start free trial", "Watch the 2-min tour"); no arrow on every CTA.
- **Inputs:** `--surface`, 1 px hairline, radius 8, focus ring in the accent.
- **Feature splits (P1):** real UI crop on one side (bleeding to the page edge), H3 + two lines + text action on the other; alternate sides; never a row of icon cards.
- **Bento (one group at most):** 4–6 tiles in two sizes — a sourced statistic, a mini chart, a mini-UI crop, a quote, a CTA tile. Only when the items truly differ in weight; radius 16; collapses to one column under 48 rem. Identical equal siblings with an icon and a paragraph and no control are the banned icon-card row, not a bento.
- **Pinned story (P3 + P8):** the frame stays sticky on one side while 3–4 steps scroll on the other; the active step highlights a region of the frame (a marker and a tinted outline). Without JS or with reduced motion the steps stack with static crops.

## Page structure (example: a helpdesk called Quay)

1. **Header:** `--surface` + hairline; wordmark (display 700 + a small mark); 4 anchors; "Sign in" text link + primary "Start free trial" (44 px). No glass.
2. **Hero — headline beside a bleeding frame:** left 5 columns: H1, a two-line sub, the CTA row (primary + a quiet "Watch the 2-min tour" that opens a real video dialog) and microcopy that is true ("Free for 14 days · no card"); right 7 columns, from column 6: the product frame, cropped by the right edge, with numbered callout markers linked to the features below. Keep the H1 inside its five columns: the frame's toolbar is dark, so a headline tail that crosses it disappears. H1 + one sentence + primary action fit 1440×900 and 390×844.
3. **One proof row:** under a hairline, either three sourced facts or a row of client logos with permission — not both.
4. **Pinned story:** "From ticket to solved" — the sticky frame, four steps, each with a real crop and two lines.
5. **Feature splits:** three editorial splits with real UI crops, alternating sides.
6. **Workflow / integrations:** a ledger table or an SVG flow diagram with real integration names; tabs with a code snippet when there is an API.
7. **Proof:** two or three quote cards (radius 16, hairline) with full name, role, company and a link; the rating with its source (G2, Capterra).
8. **Pricing:** plan tiles (they are independent purchasable units, so cards are allowed) or a ledger table; highlight only the plan that deserves it and say why with a number that has a source ("Chosen by 61 % of teams"); a monthly/annual toggle with real prices.
9. **FAQ + closing + footer:** split FAQ; a closing block on `--surface` (or the dark chapter in the light skin); a compact footer with real links.

**Variants.** *Mobile app:* the hero frame is a phone with real screens; official store badges as the CTA; a QR code on desktop; on mobile a dismissible bottom "Download" bar that never covers content. *AI product:* the hero shows a real input and its output; an ungated "Try it" block when possible; the privacy line sits beside the demo, not in the footer.

## Motion

- **Signature scene — the pinned frame:** steps scroll, the frame stays and each step swaps the highlighted region (crop crossfade 300 ms, marker moves with a 240 ms transform).
- **If there is no story:** the hero frame rises 24 px and fades once (600 ms), then one slow scroll parallax of the screenshot inside the frame (translateY ≤ 6 %).
- **Supporting:** header state (surface + hairline on scroll, 240 ms); clickable cards lift 2 px; the tab underline slides; dialogs fade 200 ms. No fade-up on every section, no bounce.
- Reduced motion / no JS: steps stack with static crops, frames visible, tabs switch instantly.

## Responsive

- **1440:** hero 5/7, frame bleeding right, three feature splits, plan tiles 3 across.
- **768:** hero stacks (headline, sub, CTAs, frame full-width); splits stack with the crop first; the pinned story becomes stacked steps; tiles 2 across.
- **390 / 320:** H1 40 px; frame 16:10 with the important region in view (use `object-position`); callout markers ≥ 44 px; tiles one column; toggle and prices wrap; no horizontal scroll.

## Gates and waivers

- `template_gate.py` / `slop_audit.py`: no expected findings. A centered variant of the hero is allowed only with the frame on the same axis under the H1 and no pill or badge above it (the audit's "centered H1 + badge" check).
- **Default-plan check:** Frame spends its one tick on the **split hero** — text in the left five columns, the product frame from column six bleeding off the right edge; the bleed, a live-looking UI and numbered callout pins are what keep the split from reading as the template. Everything else stays clean: pricing is plan tiles, not label–value rows; no closing form band (the CTA is a button row on a surface block); no dark footer under a giant wordmark.
- Dark skin: a permanent dark page is Reflex-adjacent ("dark mode as the modern default"). Record in `DESIGN.md` §2 that the app itself is dark and the frame must sit in the page.

## Anti-copy rules

- No fake dashboards, no invented logos or ratings, no "AI-powered" in the H1; no gradient blobs or glass cards standing in for product evidence.
- No identical icon-card rows; no bento as wallpaper; no "Most popular" ribbon without a number behind it.
- No Tailwind indigo/violet, no purple→blue gradient on the frame or buttons, no glow, no gradient text.
- Copy: outcome + who in the H1; the microcopy under the CTA is true (trial length, card or no card, setup time).

## Research notes

- 40 % of SaaS heroes show the software; pages with one CTA and no nav dominate; logos paired with outcomes beat bare logo walls; at most five fields and a "what happens next" line (§3 B2B SaaS, Enterprise lead-gen).
- AI products: the H1 names the task and the outcome, the hero shows real input → output, the best demos run 5–13 steps and 66 % are ungated (§3 AI product).
- Mobile app: a ≤ 30-character benefit, real in-app footage, store badges, trial length and renewal stated (§3 Mobile app).
- The bento "is starting to feel like a genre rather than a choice" (§1 #14); the dark Linear-like look is the statistical average of AI sites (§1 "The measured AI SaaS look") — a real, legible product frame is what separates Frame from it.

## Tokens · Set F

```css
:root {
  color-scheme: light;                 /* dark skin: color-scheme: dark and the dark column */

  --bg: #f4f6f9;  --surface: #ffffff;
  --ink: #0f1419;  --ink-2: #56606b;  --hairline: #e2e6eb;  --frame: #0f1419;
  --accent: #2a3fd0;  --accent-hover: #2234b4;  --accent-tint: #e8ecfb;  --on-accent: #ffffff;
  --focus: #0f1419;
  --danger: #b3170f;  --success: #1a7a3c;

  --font-display: "Golos Text", "Onest", system-ui, sans-serif;
  --font-sans: "Onest", "Onest Variable", system-ui, -apple-system, "Segoe UI", Roboto, "Helvetica Neue", Arial, sans-serif;

  --text-hero: clamp(2.5rem, 1.4rem + 4.4vw, 5.5rem);       /* 40 → 88 px */
  --text-display: clamp(1.6rem, 1.2rem + 1.6vw, 2.4rem);    /* 25.6 → 38.4 px */
  --text-card: 1.3125rem;  --text-lead: clamp(1.125rem, 1rem + 0.45vw, 1.375rem);
  --text-body: 1.0625rem;  --text-small: 0.9375rem;  --text-caption: 0.8125rem;  --text-fine: 0.75rem;

  --section: clamp(4rem, 2.5rem + 5vw, 7.5rem);
  --container: 80rem;  --gutter: clamp(1.25rem, 3.2vw, 2.75rem);  --grid-gap: clamp(1rem, 1.6vw, 1.5rem);
  --header-h: 4rem;

  --radius-control: 8px;  --radius-frame: 12px;  --radius-card: 16px;  --radius-thumb: 10px;  --radius-pill: 999px;
  --shadow-frame: 0 1px 2px rgb(15 20 25 / .06), 0 12px 32px rgb(15 20 25 / .08);

  --ease-out: cubic-bezier(0.23, 1, 0.32, 1);
  --ease-out-expo: cubic-bezier(0.16, 1, 0.3, 1);
  --dur-press: 120ms;  --dur-hover: 180ms;  --dur-ui: 240ms;  --dur-reveal: 600ms;  --stagger-item: 60ms;

  --z-raised: 10;  --z-header: 40;  --z-overlay: 100;
}
/* Dark skin "graphite & mint": swap the colour block
--bg: #0f1216;  --surface: #171b21;  --ink: #e9edf2;  --ink-2: #a3adb8;
--hairline: rgb(255 255 255 / .12);  --frame: #0a0c0f;
--accent: #5fe0b0;  --accent-hover: #8aeac6;  --accent-tint: rgb(95 224 176 / .12);  --on-accent: #0f1216;
--focus: #5fe0b0;  --danger: #ff8a80;  --success: #5fe0b0;
*/
```

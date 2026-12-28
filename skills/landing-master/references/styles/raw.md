# Style Raw · neo-brutalist

**First-screen example (Character-led):** Loudmouth, a podcast host. Combine a hard-edged poster headline, an offset shadow and one marquee with a Pause button. This is a fictional brief; mark any mockup as a demo in plain fine print.

Thick black rules, flat colours that clash on purpose, hard offset shadows with zero blur, stickers, one marquee and type that shouts. The page looks screen-printed rather than rendered, and it sells by personality: loud, handmade, honest about what it is. Built from the neo-brutalist pages galleries file (Land-book "Brutalism" / "Visible Borders", Httpster "Brutalist", Lapa Ninja "Pattern") and NN/g's description: "high contrast, blocky layouts, bold colors, thick borders, and 'unpolished' elements".

Use for indie products and tools with attitude, streetwear, festivals, zines, podcasts, record labels, youth brands and Gumroad-style commerce. The visitor arrives unaware or problem-aware from social and rewards boldness while punishing pretence. See [page structure](../landing-structure.md) and [gallery observations](../best-practices.md) §1 (Neo-brutalism, Maximalism).

## When to pick it

- The brand already has a voice (a host, a founder, a scene) and can write the way it talks.
- There is something physical to show: a product, a studio, a stage, a print.
- The audience is on mobile and scrolls fast: Raw survives a 320 px thumbnail.

Not for finance, healthcare, security, enterprise or luxury — the style reads as careless where the visitor needs care (use Ledger, Frame or Atelier).

## Palette · Set H "paper & clash" (measured)

| Token | Value | Example role | Contrast (measured) |
|---|---|---|---|
| `--bg` | `#f3f4f6` | cool paper — not cream | `--ink` on it 17.16; `--ink-2` 9.87 |
| `--ink` | `#111111` | every border, all text on fills, the dark slab | `#ffffff` on it 18.88 |
| `--ink-2` | `#3d3d3d` | secondary text on paper only | 9.87 on paper |
| `--pink` | `#ff4fa3` | primary action, the one thing to click | ink on it 6.20 |
| `--sky` | `#7cc4ff` | information blocks, quotes | ink on it 10.07 |
| `--lime` | `#c6f24b` | proof, highlights, the "yes" | ink on it 14.57 |
| `--orange` | `#ff8a2b` | warning, promo, the "look here" | ink on it 8.02 |
| `--bw` / `--offset` | `3px solid var(--ink)` / `6px 6px 0 0 var(--ink)` | the border and the shadow | — |

Use ink on bright fills and white on the ink slab. Give each accent a clear role and measure it with the actual background. Pull hues from the brand's printed assets.

## Typography example (display + Onest)

- **Display face** — heavy, wide or condensed. Cyrillic pages: **Unbounded** 800–900, **Dela Gothic One**, **Rubik Mono One**, **Russo One**, **Rubik** 900, **Oswald** 700 (condensed caps). Latin-only: **Archivo Black**, **Anton**, **Bricolage Grotesque** 800, **Syne** 800, **League Gothic**, **Bungee**. Coverage: `../design-cases.md` §5.
- **Hero H1:** `clamp(2.6rem, 1.3rem + 6vw, 8rem)` · 41.6 → 128 px, weight 800–900, uppercase, leading .92–.98, tracking -0.02em. It may run past the viewport edge or sit on a fill; 3–8 words.
- **Highlighter block:** one phrase per page sits on a fill (`.mark { background: var(--lime); padding: 0 .12em; box-decoration-break: clone }`).
- **Section H2:** `clamp(1.6rem, 1.2rem + 2vw, 3rem)`, uppercase 700, on a 3 px rule.
- **Body/UI (e.g. Onest):** 17 px / 400 on paper; labels and buttons Onest 700, 16–17 px, sentence case (the contrast with the caps display is the point).
- **Stickers:** short labels (2–4 words) rotated −3°…+3° on a fill with the border and the shadow — at most three per page, each carrying a fact ("SHIPS WORLDWIDE", "NO ADS").

## Surfaces, radii, buttons

| Token | Value | Where |
|---|---|---|
| `--radius` | `0px` | everything |
| `--bw` | `3px` (`2px` under 48 rem) | every border |
| `--offset` | `6px 6px 0 0 var(--ink)` (`4px 4px` under 48 rem) | every raised element |
| `--bw-rule` | `3px solid var(--ink)` | section boundaries, table rules |

- **Panels:** paper or a fill, 3 px border, hard offset shadow. Hover: `translate(-2px, -2px)` and the shadow grows to `8px 8px 0 0`; the transition is 120 ms ease-out on `transform` and `box-shadow` only.
- **Buttons:** fill (`--pink` for the primary, paper for the secondary), 3 px border, offset shadow, Onest 700, 48–56 px. Press: `translate(4px, 4px)` and the shadow collapses to `0 0 0 0` — the button goes into the page.
- **Focus:** a double ring that reads on paper, fills and the ink slab: `outline: 3px solid var(--ink); outline-offset: 2px; box-shadow: 0 0 0 2px #fff` (on ink, the white ring carries it).
- **Images:** 3 px border + offset shadow; a slight rotation is allowed on one photo per section; a strip of "tape" (a rotated `::after` in a translucent fill) on at most one image.
- **Tables:** 3 px rules, row hover `--sky`, no card frames.
- **Marquee (P7):** one line of display type crossing the viewport — `overflow: hidden` on the track, CSS animation on `transform`, a second `aria-hidden` copy, and a 44 px Pause button at the right end (`aria-pressed`, the label swaps to "Play the marquee") because the loop runs longer than five seconds (WCAG 2.2.2); it also pauses on hover; static under reduced motion and without JS-independent CSS support.

## Page structure (example: an independent podcast host called Loudmouth)

1. **Header:** paper, 3 px rule under it; wordmark in the display face; anchors as boxed links; pink boxed CTA.
2. **Hero:** giant H1 on paper with a lime highlighter block; a real photo (studio, product or host) with the border, the shadow and a tape strip; a two-line sub; pink primary + boxed secondary; plain demo fine print if demo.
3. **Marquee:** one line of facts ("NO ADS · NO ALGORITHM · YOUR VOICE").
4. **The problem, in three panels:** fills sky / orange / lime, arranged asymmetrically (two stacked, one tall), each with a headline, two lines and a text action.
5. **Spec sheet:** a ledger table with 3 px rules — storage, episodes, analytics, exports — the product's real numbers.
6. **Show the thing:** one big framed screenshot (3 px border, offset shadow) with two sticker captions pointing at facts.
7. **Pricing as tickets:** two or three boxed plans on different fills, rotated 1–2°, the starting plan marked with a sticker that states a fact ("START HERE — most hosts pick this"); price 64–96 px.
8. **Quotes:** speech-bubble boxes on lime, name and a link each.
9. **Final call + footer:** a short ink slab (white type, pink button) before a paper footer — not a dark footer under a giant wordmark; footer: contacts, legal, demo note, a second marquee of the wordmark if the first is far above.

## Optional motion

- **Signature scene — the press:** active buttons press (translate + shadow collapse, 120 ms) and clickable panels lift on hover.
- **Supporting:** header rule darkens on scroll; selected blocks slide in 12 px with their shadow; summary `+` rotates 45°.
- **Budget:** no parallax, no cursor followers, no spinning badges beyond one, no wobble loops, no second marquee within one screen. Reduced motion / no JS: everything is visible and still; the marquee shows its first copy.

## Responsive

- **1440:** H1 112–128 px, photo right of the headline or behind it, three panels asymmetric.
- **768:** H1 ≈ 80 px; panels stack (tall first); tickets 2 across or stacked.
- **390 / 320:** H1 32–40 px; borders 2 px, shadows 4 px; panels one column; the marquee's font drops to 40 px; tap targets ≥ 44 px (the border counts toward size).

## Adapt to the material

Let a real artefact set the grid. A podcaster can pair the waveform of a published episode with its transcript. A print studio can expose the registration marks from its own proof. Use stickers for factual details or omit them. Keep audio user-initiated.

An uppercase display may be a deliberate screen-print treatment. If `slop_audit.py` flags it, check long words and use mixed case for explanatory text. Offset shadows should indicate controls clearly even without animation.

## Anti-copy rules

- No clashing fills without a job per colour; no text in a colour other than ink or white; no low-contrast pairs (yellow on cyan, lime on paper).
- No fake stickers ("5 STARS", "BESTSELLER") without a source; no rotating everything.
- No emoji, no gradient, no glow, no glass, no rounded corners — those belong to Arcade.
- Copy in the brand's real voice, specific and short; no "revolutionary", no "unlock".

## Research notes

- Neo-brutalism: ~3 px black borders, zero-blur offset shadows, no radius, clashing flat primaries, bold display with a clean body face, marquees and sticker tags; it fails on contrast and when everything shouts, and is wrong for finance and healthcare (§1 #5).
- Maximalism: keep one headline and one CTA as the hierarchy; never on pricing-heavy or catalogue pages (§1 #15).

## Tokens · Set H

Use the [shared defaults and components](../tokens.md) with this set. Add the offset shadow to the button, preserving the focus outline and dropping the shadow when disabled.

```css
:root {
  color-scheme: light;

  --bg: #f3f4f6;  --ink: #111111;  --ink-2: #3d3d3d;
  --pink: #ff4fa3;  --sky: #7cc4ff;  --lime: #c6f24b;  --orange: #ff8a2b;  --on-ink: #ffffff;
  --focus: #111111;
  --accent: var(--pink);  --on-accent: var(--ink);  --accent-hover: #ff73b5;
  --action-border: var(--ink);  --action-bw: var(--bw);  --panel-bg: var(--ink);
  --danger: #a01812;

  --font-display: "Unbounded", "Onest", system-ui, sans-serif;
  --font-sans: "Onest", "Onest Variable", system-ui, -apple-system, "Segoe UI", Roboto, "Helvetica Neue", Arial, sans-serif;

  --text-hero: clamp(1.9rem, -.04rem + 10.5vw, 8rem);        /* 30 → 128 px; 40 at 390, 80 at 768. Unbounded caps are ~0.8 em wide: the longest word (ALGORITHM.) must still fit the column — 41.6 px in a 296 px screen broke the period onto its own line */
  --text-marquee: clamp(2.5rem, 1.2rem + 5.4vw, 7rem);       /* 40 → 112 px */
  --text-display: clamp(1.6rem, 1.2rem + 2vw, 3rem);         /* 25.6 → 48 px */
  --text-price: clamp(4rem, 2.4rem + 4vw, 6rem);             /* 64 → 96 px */
  --text-body: 1.0625rem;  --text-small: 0.9375rem;  --text-caption: 0.8125rem;

  --section: clamp(4rem, 2.5rem + 5vw, 7.5rem);
  --container: 80rem;  --gutter: clamp(1.25rem, 3.2vw, 2.75rem);  --grid-gap: clamp(1rem, 1.6vw, 1.5rem);
  --header-h: 4.25rem;

  --radius: 0px;  --bw: 3px;  --offset: 6px 6px 0 0 var(--ink);  --offset-hover: 8px 8px 0 0 var(--ink);

  --ease-out: cubic-bezier(0.23, 1, 0.32, 1);
  --dur-press: 120ms;  --dur-hover: 120ms;  --dur-ui: 240ms;  --marquee: 28s;
  --z-header: 40;  --z-overlay: 100;
}
@media (max-width: 47.99rem) { :root { --bw: 2px;  --offset: 4px 4px 0 0 var(--ink);  --offset-hover: 6px 6px 0 0 var(--ink); } }
```

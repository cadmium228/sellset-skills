# Style Atelier · luxury editorial

**First-screen example (Craft-led):** Lumen, a lighting house. Give a single object room in a full-bleed photograph, with high-contrast serif type and fine rules. This is a fictional brief; mark any mockup as a demo in plain fine print.

High-contrast serif, small legible navigation, full-bleed photography, hairline rules and generous space. The page sells by letting the object and the craft carry the price. Built from the luxury and fashion pages galleries file (Awwwards "Luxury" / "Fashion", Siteinspire "Fashion", Httpster "Photographic") and the JANET & JANET and Mùn cases in `../design-cases.md` §2. See `../recipes.md` for component patterns.

Use for fashion, beauty, jewellery, watches, hotels, premium real estate, spirits, design objects, private clinics and cars. The visitor is product- to most-aware and brand-driven; discount language cheapens the object. See [page structure](../landing-structure.md) and [gallery observations](../best-practices.md) §1 (Luxury / premium, Fashion / lookbook) and [offer examples](../offer-types.md) (Luxury, Travel).

## When to pick it

- There is a real object with craft behind it and photography or film worthy of full-bleed use.
- Price is quiet or on request, and the next step is an appointment, a visit or an enquiry.
- The brand can say less than the competition and mean more.

Not for price-led local services (Pulse), feature-led SaaS (Frame), data-led B2B (Ledger) or anything sold on urgency.

## Palette · Set J (measured, three skins)

| Token | "Ivory & oxblood" (default) | "Noir & champagne" | "Ink" (lookbook) | Role |
|---|---|---|---|---|
| `--bg` | `#f4f1eb` | `#0e0c0b` | `#ffffff` | field |
| `--ink` | `#141414` (16.34 on bg) | `#ece5d8` (15.58) | `#0e0e0e` (19.30) | text |
| `--ink-2` | `#5c5751` (6.34 on bg, 7.15 on white) | `#b3aa9c` (8.50) | `#5f5f5f` (6.39) | body text, captions |
| `--hairline` | `#d8d2c8` | `rgb(236 229 216 / .18)` | `#e2e2e2` | rules |
| `--accent` | `#5e1b22` oxblood (ivory on it 11.25; as text on ivory 11.25, on white 12.68) | `#c9a962` champagne (noir on it 8.67; as text on noir 8.67; on ink 8.19) | — | the one action, one rule |
| `--on-accent` | `#f4f1eb` (11.25 on oxblood) | `#0e0c0b` | — | label on the accent |
| `--focus` | `#141414` | `#ece5d8` | `#0e0e0e` | 2 px focus ring |

Rules: text is ink, `--ink-2` or the accent — never a tinted grey on a photo without a measured scrim. The warm ivory ground is allowed only when the brand's product and photography are warm, and it pairs with oxblood, champagne or black serif ink — never with terracotta (that pair is the AI default the skill bans). Ink is the skin for a brand whose photographs carry all the colour.

## Typography example (display + Onest)

- **Display face** — a high-contrast serif. Cyrillic pages: **Playfair Display** 400–500, **Prata** 400, **Cormorant** 400–500, **Oranienbaum**. Latin-only: **Bodoni Moda** (variable optical size), **DM Serif Display**, **Italiana**, **Marcellus**, **Cinzel** (caps). Coverage: `../design-cases.md` §5.
- **Hero H1:** `clamp(2.6rem, 1.5rem + 5vw, 7rem)` · 41.6 → 112 px, weight 400–500 (600+ only for a two-word line), leading 1.0–1.04, tracking -0.01em…0, sentence case. A short italic line may complete the lockup — italic is part of the serif voice here, used on a whole line, never as a one-word trick inside a sans headline.
- **Section H2:** `clamp(1.9rem, 1.3rem + 2.4vw, 3.5rem)`, weight 400–500. **Pull-quote:** display 400 italic, `clamp(1.75rem, 1.2rem + 2.4vw, 3.5rem)`.
- **Navigation and labels:** Onest 12–13 px, uppercase, letter-spacing .18–.22em — the one place wide tracking belongs. Labels never go under 11 px.
- **Body (e.g. Onest):** 16–17 px / 400, leading 1.6–1.65, measure 58–62ch, `--ink-2`.
- **Prices:** Onest 15–16 px with tabular numerals — quiet, never oversized, never struck through.

## Surfaces, rules, buttons

| Token | Value | Where |
|---|---|---|
| `--radius` | `0px` | everything except `2px` on inputs |
| `--hairline` | `1px solid var(--hairline)` | rules, caption underlines, navigation separators |
| `--ease` | `cubic-bezier(.22, 1, .36, 1)` | the slow, deliberate easing |

- **No cards.** A product tile is a photograph with a caption row (name · material · price) over a hairline.
- **Buttons:** a hairline box around an uppercase tracked label (padding 18–22 px 32–40 px); the primary is the accent line with an accent label; hover fills ink (or the accent) with the inverted label over 240–400 ms; never a filled colour block, never a radius. Text links carry a 1 px underline that fades on hover.
- **Imagery:** full-bleed editorial photography in one consistent grade; square-cropped or uncropped, never rounded; product on neutral grounds; a real zoom (hover pan or a `<dialog>` with the high-resolution image).
- **Deco skin (heritage brands):** a thin double rule and stepped corner ornaments as inline SVG around the hero and the closing block — two places, not a frame on every section.
- No shadows except one floating layer (menu, dialog, bag).

## Page structure (example: a jewellery house called Mère)

1. **Header:** wordmark in the display face, tracked .08em, centred or left; micro-caps navigation; search and bag (the bag shows a real count). Hairline under.
2. **Hero — poster type over full-bleed media (P2):** a campaign photograph fills the first screen (`clamp(36rem, 92svh, 58rem)`); the H1 in white or ivory over a scrim measured against the lightest frame region, one line, a text CTA. Variant: image left seven columns, text right on the field. H1 + one line + the CTA fit 1440×900 and 390×844.
3. **Collection — image mosaic (P6):** two to four product photographs at two or three ratios with caption rows on a hairline baseline.
4. **Craft story — editorial split:** a display pull-quote, two short paragraphs, a macro photograph; an optional silent film loop with a labelled Play / Pause.
5. **Object study (P9):** one piece at three scales (macro, worn, full) on the field with a specification ledger (material · weight · stones) in micro-caps labels and Onest values.
6. **Heritage — sticky chapter rail (P8):** an index of years beside real archive images — only real history.
7. **Appointment — the closing split:** a hairline-box CTA "Book a private viewing" opens a form (name, phone or email, preferred boutique) in a dialog or inline; "Price on request" is answered by this enquiry, never by a fake cart.
8. **Newsletter (only when the brief asks for it):** one email field on a hairline underline.
9. **Footer:** compact on the field — wordmark, anchors, contacts, legal links that exist, the plain demo note.

## Optional motion

- **Signature scene — slow reveals:** full-bleed images uncrop (scale 1.08 → 1 inside a clip, 900–1200 ms) once as they enter; the serif H1 fades up line by line (three lines, 90 ms stagger, 700 ms).
- **Supporting:** navigation underline; a second photograph crossfades on hover; dialogs fade 300 ms.
- **Budget:** slow and few — nothing bounces, nothing travels more than 16 px, no marquee, one image parallax ≤ 4 % at most, no cursor followers. Reduced motion / no JS: images and headings are simply visible.

## Responsive

- **1440:** H1 96–112 px over the photograph, mosaic 3–4 images, split 7/5.
- **768:** H1 ≈ 62 px; mosaic 2 columns; the split stacks with the image first.
- **390 / 320:** H1 40–44 px; the photograph is cropped to 4:5 with the H1 over its calmest region (re-measure the scrim); navigation collapses into a full-screen `<dialog>` with the same micro-caps links; captions wrap to two lines; tap targets ≥ 44 px (the hairline box already is).

## Adapt to the material

A lamp can lead with the shape of its light on a wall. A jeweller can open on the join between a setting and a stone. Match the crop to the detail that explains the price. Keep essential dimensions, terms and availability accessible even in a sparse composition.

A scan alone cannot verify type over photography. Check the least favourable area behind each label, including alternate crops. The optional `<skill-dir>/scripts/contrast.py` compares flat colour pairs. Use a stable field when imagery varies too much.

## Anti-copy rules

- No discount bars, countdowns, "% off" strikethroughs, star ratings, review carousels, "Hurry" — the [luxury examples](../offer-types.md) favour a quieter presentation.
- No invented heritage, ambassadors or store network; no stock photography that could belong to any brand.
- No cards, no rounded corners, no gradient text, no gold gradients or glow — champagne is a flat colour.
- No blurry or low-resolution imagery; the object is the proof.

## Research notes

- Luxury: a high-contrast Didone serif with wide-tracked caps, black / cream / gold or near-black with metallic lines, centred symmetry, no cards, hairline rules, full-bleed photography, slow easing, labels ≥ 11 px; avoid hairlines too thin to render and dark variants on reading-heavy pages (§1 #11).
- Fashion / lookbook: edge-to-edge imagery with tiny utilitarian type; beauty over findability is the failure — keep prices and the CTA findable (§1 #22).
- One editorial option is to open with a full-bleed hero, tell the craft story, show material close-ups, and end in an appointment or a boutique; low-pressure CTAs ("Discover", "Book an appointment") ([offer examples](../offer-types.md), Luxury).

## Tokens · Set J

Use the [shared defaults and components](../tokens.md) with this set.

```css
:root {
  color-scheme: light;                 /* Noir skin: color-scheme: dark and the noir column */

  --bg: #f4f1eb;  --ink: #141414;  --ink-2: #5c5751;  --hairline: #d8d2c8;
  --accent: #5e1b22;  --on-accent: #f4f1eb;
  --focus: #141414;  --danger: #8a1c1c;
  --accent-hover: var(--accent);  --accent-text: var(--accent);
  --action-bg: transparent;  --action-ink: var(--accent);  --action-border: var(--accent);
  --ease-out: var(--ease);

  --font-display: "Playfair Display", "Onest", Georgia, serif;
  --font-sans: "Onest", "Onest Variable", system-ui, -apple-system, "Segoe UI", Roboto, "Helvetica Neue", Arial, sans-serif;

  --text-hero: clamp(2.6rem, 1.5rem + 5vw, 7rem);           /* 41.6 → 112 px */
  --text-display: clamp(1.9rem, 1.3rem + 2.4vw, 3.5rem);   /* 30.4 → 56 px */
  --text-lead: clamp(1.125rem, 1rem + 0.45vw, 1.375rem);
  --text-body: 1.0625rem;  --text-small: 0.9375rem;  --text-caption: 0.8125rem;
  --track-caps: .2em;

  --section: clamp(5rem, 3rem + 6vw, 9.5rem);
  --container: 84rem;  --gutter: clamp(1.25rem, 4vw, 4rem);  --grid-gap: clamp(1rem, 1.6vw, 1.5rem);
  --header-h: 4.25rem;

  --radius: 0px;  --radius-control: 0px;

  --ease: cubic-bezier(.22, 1, .36, 1);
  --ease-out-expo: cubic-bezier(0.16, 1, 0.3, 1);
  --dur-hover: 240ms;  --dur-ui: 400ms;  --dur-reveal: 1000ms;  --stagger-item: 90ms;

  --z-header: 40;  --z-overlay: 100;
}
/* Noir & champagne skin
--bg: #0e0c0b;  --ink: #ece5d8;  --ink-2: #b3aa9c;  --hairline: rgb(236 229 216 / .18);
--accent: #c9a962;  --on-accent: #0e0c0b;  --focus: #ece5d8;  --danger: #e8a09a;
   Ink skin (lookbook): --bg: #ffffff;  --ink: #0e0e0e;  --ink-2: #5f5f5f;  --hairline: #e2e2e2;  --accent: #0e0e0e;  --on-accent: #ffffff;
*/
```

# Style Folio · image-led portfolio

**First-screen example (Craft-led):** Mara Voss, architectural photographer. Let one strong image and the name set the scale; keep an index of real project links. This is a fictional brief; mark any mockup as a demo in plain fine print.

The work is the page: large photographs in a deliberate grid, tiny utilitarian type and a monochrome chrome that recedes until it is needed. Navigation is an index; each project is a picture with a caption line. Nothing competes with the image. Built from the monochrome and photographic pages galleries file (Land-book "Black & White", Httpster "Monotone" / "Photographic", Siteinspire "Minimal") and the Human Interest case in `../design-cases.md` §2.

Use for photographers, architects, interior and set designers, stylists, model agencies and any brand whose work is seen rather than explained. The visitor is solution-aware and judging taste. See [page structure](../landing-structure.md) and [gallery observations](../best-practices.md) §1 (Monochrome black & white, Flat minimal) and [offer examples](../offer-types.md) (Agency / portfolio).

## When to pick it

- There is enough real, licensed work for a coherent visual sequence or project index. A single well-documented project can lead.
- The next step is an enquiry, a commission or a call — not a priced cart.
- The brand is comfortable saying little.

Not when there is little imagery (Contour, Pulse), when work must be quantified before it is admired (Ledger, Frame), or when the images are not yours to use at full bleed.

## Palette · Set M (measured, achromatic)

| Token | Value | Role | Contrast (measured) |
|---|---|---|---|
| `--bg` | `#ffffff` | field | `--ink` on it 19.30; `--ink-2` 6.39 |
| `--band` | `#f4f4f4` | alternate field, index hover | `--ink` 17.55; `--ink-2` 5.81 |
| `--ink` | `#0e0e0e` | text; the dark chapter and image-stage field | white on it 19.30 |
| `--ink-2` | `#5f5f5f` | captions, secondary text | 6.39 on white |
| `--hairline` | `#e2e2e2` | index rows, rules | decorative |
| `--on-dark` / `--on-dark-2` | `#ffffff` / `#b4b4b4` | text on the dark field | 19.30 / 9.31 |
| `--focus` | double ring: `outline: 2px solid #fff; box-shadow: 0 0 0 4px #0e0e0e` | reads on any photograph | — |

There is no accent: state is carried by inversion (black on white ↔ white on black). A brand that owns one colour may replace black with it after measuring ink, muted, the inverted label and the focus ring against every field.

## Typography example (display + Onest)

- **Display face** — a quiet grotesque or a plain serif. Cyrillic pages: **Golos Text** 500–600, **Jost** 500, **Wix Madefor Display**, **Tenor Sans**, or **Playfair Display** / **Literata** for a serif studio. Latin-only: **Archivo**, **Schibsted Grotesk**, **Familjen Grotesk**, **Host Grotesk**, **Bricolage Grotesque**. One family can carry both roles through scale and weight, as in the Human Interest portrait. Coverage: `../design-cases.md` §5.
- **Name / wordmark:** `clamp(2.5rem, 1rem + 9vw, 11rem)` · 40 → 176 px, weight 500–600, tracking -0.03em, leading .96–1.0; it may sit over the hero portrait.
- **Hero H1:** the name, or a positioning line ("Photographer of quiet buildings") — `clamp(2.4rem, 1.4rem + 4.8vw, 6rem)`, weight 500–600, leading .96–1.0.
- **Captions:** Onest 12–13 px, `--ink-2`, one line: "House on the Hill — Lisbon, 2025"; index numbers tabular.
- **Navigation:** Onest 13–14 px, sentence case, no pills. **Body:** Onest 17 px / 400, leading 1.55, in one column of 58–64ch.

## Surfaces, crops, controls

| Token | Value | Where |
|---|---|---|
| `--radius` | `0px` (or `2px`) | sharp crops everywhere |
| `--hairline` | `1px solid var(--hairline)` | index rows, caption rules |
| `--gap` | `clamp(2px, .6vw, 8px)` | the mosaic gutter — thin, so images read as one wall |

- **No borders on images, no shadows:** the edge of the picture is the frame. Cards do not exist; a caption is a line under or beside an image.
- **Hover:** the image scales 1.02–1.04 inside `overflow: clip` and the caption turns ink; on touch the image is simply a link.
- **Controls:** text links with a 1 px underline; a primary action is a text button with a 2 px ink underline that becomes a 4 px one on hover, or an ink fill with a white label when the brief needs a filled button (44 px, square). Focus is the double ring.
- **Lightbox:** native `<dialog>`, arrow keys move between images, Escape closes, focus returns to the opener.
- **Header over an image:** white text only where the real frame is dark enough; otherwise a solid bar.

## Page structure (example: an architectural photographer)

1. **Header:** name left, three anchors right (Work, About, Contact); over the hero in inverse colour or on a solid bar.
2. **Hero — poster type over full-bleed media (P2):** a portrait or place photograph fills the first screen (`clamp(32rem, 100svh, 60rem)`), the name at display size over it, one positioning line (place · discipline), a text link to the selected work. Name + one line + the link fit 1440×900 and 390×844.
3. **Selected work — image mosaic (P6):** six to nine photographs at two or three ratios with captions; a full-bleed single image between rows for pace.
4. **The index (P4):** every project as a text row (year — title — place) on hairlines; on hover and focus a preview thumbnail appears beside the row; on touch the row links to the project.
5. **About — a margin-note portrait:** a small portrait in the left margin beside one wide column of two short paragraphs, the real client list and real exhibitions or awards.
6. **Services and process:** a quiet ledger of commission types and deliverables; day rates only if the studio publishes them.
7. **Contact:** the email at display size (`overflow-wrap: anywhere`), phone, studio address, one social link that is real, and an optional three-field form on underline inputs.
8. **Footer:** tiny — copyright, city, "Back to top".

## Optional motion

- **Signature scene — the index preview:** as a row is hovered or focused its thumbnail fades and slides in beside it (240 ms); and images uncrop on first entry (scale 1.06 → 1 inside a clip, 700 ms).
- **Supporting:** the header inverts when it leaves the image (an IntersectionObserver sentinel sets `data-on-image`); caption underlines.
- **Budget:** no slideshows, no parallax, no cursor followers, no autoplay. Reduced motion / no JS: the index rows are plain links to projects, images are visible.

## Responsive

- **1440:** name 144–176 px over the hero, mosaic 3–4 columns with thin gutters, index two text columns + preview.
- **768:** name ≈ 96 px; mosaic 2 columns; the preview thumbnail is dropped (rows link).
- **390 / 320:** name 44–56 px; mosaic 1–2 columns; index rows stack (year above the title); the email wraps anywhere; tap targets ≥ 44 px.

## Adapt to the material

Edit by what the client needs to see. A single renovation can read as a sequence from site to threshold to inhabited room. A photographer with many commissions can offer an index by location or series. Match crops to the work and retain rights and credit details.

A large uppercase name may be intentional poster type. If a scan flags it, check wrapping and reading order. Give meaningful artwork a text equivalent. Put informative photographs in semantic markup and make an index usable without hover.

## Anti-copy rules

- No watermark tiles, no stolen-testimonial reels, no "passionate about capturing moments"; the positioning line names the discipline and the place.
- No slideshow in the hero, no masonry randomness, no mixed grades.
- No unnamed client logos ("Nike —" without permission), no award logos without the award.
- No accent colour, no rounded corners, no shadows.

## Research notes

- Monochrome black & white: one family, contrast, scale and rules carry everything, monochrome photography; avoid grey-on-grey under 4.5:1 and hidden navigation, prices or buttons (§1 #4).
- A portfolio can lead with one flagship work, then relevant cases, audience, process and an invitation to discuss the project ([offer examples](../offer-types.md), Agency / portfolio).

## Tokens · Set M

Use the [shared defaults and components](../tokens.md) with this set. The shared primary is the filled variant. Prefer an underlined link when it already draws the eye.

```css
:root {
  color-scheme: light;

  --bg: #ffffff;  --band: #f4f4f4;  --ink: #0e0e0e;  --ink-2: #5f5f5f;  --hairline: #e2e2e2;
  --on-dark: #ffffff;  --on-dark-2: #b4b4b4;
  --danger: #9b2c1c;
  --bg-2: var(--band);  --focus: var(--ink);  --focus-halo: var(--bg);
  --accent: var(--ink);  --on-accent: var(--bg);  --accent-hover: #303030;
  --panel-bg: var(--ink);

  --font-display: "Golos Text", "Onest", system-ui, sans-serif;
  --font-sans: "Onest", "Onest Variable", system-ui, -apple-system, "Segoe UI", Roboto, "Helvetica Neue", Arial, sans-serif;

  --text-name: clamp(2.5rem, 1rem + 9vw, 11rem);            /* 40 → 176 px */
  --text-hero: clamp(2.5rem, 1rem + 10.2vw, 11rem);         /* 40 → 176 px; 56 at 390, 94 at 768, 163 at 1440 — a name has to be huge or it is not a folio */
  --text-display: clamp(1.5rem, 1.2rem + 1.6vw, 2.5rem);    /* 24 → 40 px */
  --text-body: 1.0625rem;  --text-small: 0.9375rem;  --text-caption: 0.8125rem;

  --section: clamp(4rem, 2.5rem + 5vw, 8rem);
  --container: 90rem;  --gutter: clamp(1.25rem, 3.4vw, 3rem);  --gap: clamp(2px, .6vw, 8px);
  --header-h: 4rem;

  --radius: 0px;

  --ease-out: cubic-bezier(0.23, 1, 0.32, 1);
  --ease-out-expo: cubic-bezier(0.16, 1, 0.3, 1);
  --dur-hover: 180ms;  --dur-ui: 240ms;  --dur-reveal: 700ms;

  --z-header: 40;  --z-overlay: 100;
}
```

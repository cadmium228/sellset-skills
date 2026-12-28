# Style Vitrine · monochrome product showcase

Vitrine gives a real product the scale of a shop-window display. Contrast the silhouette with its surroundings and bring price, variants and purchase terms close together. The reference at `averis.su`, a Russian chair brand, uses a giant wordmark behind a product cutout. Adapt that composition with original materials.

Use when the landing sells ONE hero product (or a small family): electronics, furniture, lamps, appliances, gadgets, premium goods. The product is the protagonist; copy is short and confident. Block jobs and the selling argument: `../landing-structure.md`; product-sale order: hero product → what you get → price + buy → proof/gallery → FAQ → repeat buy + contacts.

## When to pick it

- There is a real product view detailed enough to show its silhouette or a defining material. An alpha cutout works well for overlapping type.
- The product has verified terms and a purchase or enquiry path.
- A dark, gallery-like frame around bright white product sheets fits the brand.

If visitors compare services by price, consider Pulse. For an editorial studio story, consider Contour.

## Adapt to the material

Use a chair’s side profile to frame the dimensions a buyer needs to check, or show the exact fit and finish of a pair of headphones. When only rectangular photography is available, place an edge-to-edge photograph against a quiet type field. Keep the offer legible even if the image fails. Never add a second colourway only to balance the composition.

## Palette · Set D "vitrine" (measured)

| Token | Value | Role | Contrast (measured) |
|---|---|---|---|
| `--canvas` | `#1b1b1b` | dark page background, text and outlines on white sheets | on white 17.22; white on it 17.22 |
| `--sheet` | `#ffffff` | white sheets, cards on dark photos | — |
| `--sheet-2` | `#f5f5f5` | soft panel (striped product stage) | ink on it 15.80 |
| `--card-dark` | `#242424` | text cards on the dark canvas | white 15.52, `#b5b5b5` 7.57 |
| `--on-dark` | `#ffffff` | headings on dark | 17.22 on `#1b1b1b` |
| `--on-dark-2` | `#b5b5b5` | body text on dark | 8.40 on `#1b1b1b`, 7.57 on `#242424` |
| `--on-dark-3` | `#9d9d9d` | fine print on dark | 6.35 on `#1b1b1b` |
| `--ink-2` | `#5b5b5b` | muted text on white | 6.79 on white, 6.23 on `#f5f5f5` |
| `--ink-3` | `#8a8a8a` | disabled only, never body text on white | — |
| `--hairline` | `#e6e6e6` | dividers on white | decorative |
| `--line-dark` | `rgb(255 255 255 / .16)` | dividers on dark cards / accordion | decorative |
| `--accent` | `#ff8562` | coral: focus ring on dark, small labels, icon chips, hover shapes | on `#1b1b1b` 7.20, on `#242424` 6.49; ink on coral 7.20 |
| `--accent-strong` | `#f95d51` | coral pressed / emphasis | on `#1b1b1b` 5.51 |
| `--green` | `#62c584` | positive status (in stock, delivery badge) | on `#1b1b1b` 8.07 |
| `--focus` | `#1b1b1b` (on sheets) / `#ff8562` (on dark) | focus ring | 17.22 / 7.20 |
| `--danger` | `#b3261e` (on white) / `#ffb4ab` (on dark) | errors | 6.54 / 10.14 |
| `--watermark` | `#e0e0e0` | outlined footer wordmark (decorative) | — |
| `--dot` | `#dcdcdc` | CSS dot texture on the hero sheet (decorative) | — |
| `--stripe` | `#e3e3e3` | striped product-stage lines (decorative) | — |
| `--giant` | `#d2d2d2` | giant word on the dark canvas | 11.39 on `#1b1b1b` |

Rules: **coral never carries text on white** (`#ff8562` on `#ffffff` = 2.39:1 — fail); use coral only on dark fields, as a shape/icon fill, or with ink text on a coral chip. On white sheets the only text colours are ink, `--ink-2`, `--green`/`--danger` for status. Sheets are white; the page is dark; there is no grey "middle" field.

Use [shared defaults and Set D](../tokens.md). On the dark canvas `--ink` is white. Mark each white sheet with `data-surface="sheet"` to switch text, button and focus colours together.

## Typography example (display + Onest)

- **Display face** — for example, **Playfair Display** 500–800 (alternatives: Cormorant Garamond, Literata, a custom display grotesque). Use it for the wordmark wall, product title, price, checker headings, FAQ heading, footer "Contacts", dialog titles and giant word.
- **Hero wordmark wall:** `font-size: clamp(3.4rem, 0.5rem + 19.5vw, 18rem)`, display face weight **800**, uppercase, `line-height: .86`, `letter-spacing: -.02em`, ink `#1b1b1b` on the white sheet, `white-space: nowrap`, centred. It is a decorative brand wall (`aria-hidden="true"`); a visible `<h1>` states the product and the promise.
- **Display (light):** product title & feature headings `clamp(2rem, 1.2rem + 1.9vw, 2.5rem)` · 32→40 px in the display face, **weight 500**, leading 1.03, tracking -0.01em; FAQ heading and "Contacts" the same; hero tagline 22 px Onest / 300.
- **Price:** `clamp(3rem, 2rem + 3.6vw, 4.5rem)` · 48→72 px display face, weight 400–500, tracking -0.02em, tabular numerals where supported.
- **Nav & outline-button labels:** Onest 15–17 px, weight 300–400, uppercase, `letter-spacing: .04em`.
- **Body on dark cards:** Onest 20 px / 300, leading 1.35; answer text Onest 16 px / 400, leading 1.5.
- **Fine print:** Onest 13 px, `--ink-2` on white, `--on-dark-3` on dark.
- Headline rule: no accent phrase, no italics; use scale, contrasting weights and the shift from dark to white to establish hierarchy. No all-caps headings (the wordmark wall is the exception).

## Surfaces, radii, buttons

| Token | Value | Where |
|---|---|---|
| `--radius-sheet` | `clamp(2.5rem, 5vw, 4.5rem)` (40→72 px) | white sheets: hero `0 0 var(--radius-sheet) var(--radius-sheet)`, product sheet all corners, FAQ+footer top corners only |
| `--radius-card` | `24px` (cards on dark 30 px) | photo cards, text cards, gallery tiles, big card |
| `--radius-thumb` | `16px` | small 16:9 photos, social squares |
| `--radius-control` | `4px` | outline buttons — crisp, almost square, the style's signature |
| `--radius-pill` | `999px` | badges, chips, round icon buttons, slider arrows |

- **Sheet model:** the page background is `#1b1b1b`; light content lives on full-width white sheets with 72 px corners; dark sections (checker cards, gallery rail, giant word) sit directly on the canvas between sheets. The white corners cut into the dark field — that is the rhythm.
- **Checker cards (dark section):** two rows, each `4 + 8` columns (photo portrait 3:4 + text card) then `8 + 4` (text card + photo portrait 3:4). Text card: `--card-dark`, radius 30, padding 32–44; optional badge pill (1 px `--line-dark` border, mint `--green` text for a delivery window) or a 50 px outline circle with a line icon; heading 36/300 white; paragraph 20/300 `#d8d8d8`–`#e5e5e5`.
- **Product sheet:** left column — title 36/300, price 72/300, one spec line 16/400 `--ink-2`, stacked outline buttons 60 px tall, 240–360 px wide; right column — striped stage: `repeating-linear-gradient(180deg, #fff 0 11px, #e4e4e4 11px 12px)` on `--sheet-2`, radius 20, with the two cutouts standing on it.
- **Buttons on white sheets (outline family):** `border: 1px solid var(--ink)`, `border-radius: 4px`, transparent fill, ink label, 60 px tall, uppercase 17/300 +0.04em; hover fills ink from the leading edge with a white label (180–220 ms); active `translateY(1px)`; focus ring 2 px offset 3. Never a filled primary button on white — the outline IS the button; a single coral or ink accent chip is enough. Labels stay verb + object ("Choose headphones" → "Add to cart" on the product sheet) — no "Learn more", no arrow on every button.
- **Round icon buttons:** 44–48 px circle, limited to real icon actions; on dark sections white circle + ink chevron (rail arrows); on white sheets ink circle + white icon and coral circle + ink icon for the two contacts. No generic floating round play button over media (there is no video here unless real; if added, use a labelled text toggle).
- **Dialogs:** white panel, radius 24–28, solid (no glass), native `<dialog>`; dark FAQ accordion uses `--ink`-black block radius 24 inside the white sheet.
- **Forbidden chrome:** no bracketed eyebrows ("[ ABOUT THE PRODUCT ]"), no descriptor under the wordmark, no "DEMO" pill — demo marking is plain text near the offer and affected action; no initials avatars (product pages rarely need reviews; if real reviews are shown they follow `../anti-template.md` §§4–5).

## Page structure (example for fictional headphones)

1. **Header (static, on the hero sheet).** Left: outlined brand wordmark (display face 800, `-webkit-text-stroke: 1.2px` with a solid-colour `@supports not` fallback) or a solid small wordmark — no descriptor tagline. Centre: 3–4 uppercase anchors. Right: bag icon button (opens the cart dialog, shows a count badge after adding — a real state indicator) + burger under 64 rem (`<dialog>` sheet, white, big links, plain demo fine print). Demo marking is not a pill: one plain fine-print line sits in the hero under the tagline and another beside the cart action.
2. **Hero sheet (white, `0 0 72px 72px`).** CSS dot texture: `radial-gradient(#dcdcdc 1.4px, transparent 1.5px)` at `46px 46px` on the sheet. Giant wordmark wall centred near the top; two product cutouts (alpha, colourways) absolutely positioned in front, overlapping the lower half of the wordmark and standing near the sheet's bottom edge; visible H1 and tagline (22/300) bottom-left, outline CTA "BUY …" bottom-right, demo note under the tagline; optional 62 px scroll-hint circle. The cutouts rise in: `translateY(100px) → 0` + fade, 480–560 ms `--ease-out-expo`, 80–120 ms stagger, only under `prefers-reduced-motion: no-preference` (default: visible). Add `filter: drop-shadow(0 22px 30px rgb(0 0 0 / .18))` so a dark product separates from dark letters.
   - Mobile: the stage becomes flow — wordmark centred, cutouts in a flex row with a negative top margin pulling them over the wordmark's lower edge, then H1 and tagline, full-width outline CTA, demo note.
3. **Dark checker (on `--bg`).** Two photo/text rows as above: "Delivery" (status chip "2–5 days", "We ship the same day…") and "30-day trial" (clock circle icon, "Doesn't fit? We'll refund…"). Photos are lifestyle shots in the product's world; keep one visual temperature.
4. **Product sheet (white, 72 px all corners).** Two-column: title + huge price + spec line + two stacked outline buttons ("ADD TO CART" with a bag icon, "SPECS" opening a specs dialog; in a real shop this is the product page link); striped stage with both cutouts overlapping side by side.
5. **Dark gallery + giant word.** A scroll-snap rail of 3:2 lifestyle photos (radius 24, widths ~ `clamp(18rem, 56vw, 54rem)`) with two round arrow buttons (white, disabled at ends); below, a giant single-word statement (`clamp(3.8rem, 0.4rem + 17.5vw, 15rem)`, weight 800, uppercase, `#d2d2d2` on `#1b1b1b` — contrast 11.39:1) partially overlapped by a wide 16:9 photo card (radius 32) and a row of three 16:9 thumbnails (radius 16). In the reference this is the "YOUTUBE" wordmark + video block; in your project use your own one-word section title and real video/photos (no fake play button over a still image).
6. **FAQ + footer sheet (white, `72px 72px 0 0`).** FAQ: heading 36/300 in a narrow left column (~9ch, three lines) + dark accordion block (`#1b1b1b`, radius 24, 5 items) on the right or below: `<details>` rows with 20/300 white questions, `+` icon rotating 45° to `×` when open (CSS `[open]`), dividers `--line-dark`, answers 15–16/400 `--on-dark-2` `#b5b5b5`. Footer inside the same sheet: centred "Contacts" 36/300, two contact items (round icon 56 px + value: phone `tel:` ink circle + white icon; email `mailto:` coral circle + ink icon), demo note; legal line `position: relative; z-index: 1`; behind it the outlined watermark wordmark (`-webkit-text-stroke: 2px #e0e0e0; color: transparent`, `aria-hidden="true"`, `user-select: none`), flush to the bottom edge.
7. **Dialogs (demo honesty).** Cart dialog: title "Cart", empty state ("Your cart is empty" + hint), filled state (thumb, name · colour, price, total, demo note "checkout is not connected", "Clear", "Continue shopping"). Specs dialog: title + `<dl>` of 6–8 specs + close. Both close on Escape, backdrop click and the button; focus returns to the opener (native `<dialog>`).

## Optional motion and depth

- **Signature scene — cutouts over the wordmark:** fadeinup 100 px, ~0.5 s (`--ease-out-expo`), stagger 80–120 ms, once on load; under reduced motion the images are simply visible. Scroll depth: over the first hero scroll the wordmark scales 1 → 0.96 while the cutouts drift −24 px and the stage fades/scales subtly (Motion `useScroll` or ScrollTrigger; disabled under reduced motion). The product must stay clear of the tagline/CTA at every width.
- **Supporting:** selected-block reveal only (e.g. checker cards or product sheet — not every section): 12–16 px rise, 600–700 ms, 60 ms stagger, gated by `.js` + no-preference + 2.5 s failsafe (or framework-safe visible default); gallery rail native scroll-snap + arrows with instant fallback, disabled at the ends; FAQ native `<details>` with `+` rotating 45°; dialog open/close native `<dialog>`; outline button hover fill sweep 180–220 ms; optional subtle stage parallax (stripes/cutouts ≤ 12 px) — disable movement under reduced motion while retaining the controls.
- **Budget:** use movement where it clarifies the relation between product and backdrop. Prioritise gallery and dialog usability. Avoid competing parallax layers, cursor followers and scroll-jacking.

## Anti-copy rules

- Use the project’s own name, logo, photography, copy and terms. Choose a type scale that frames the product.
- Do not clone third-party marks: YouTube/RUTUBE/Avito/Ozon icons, CDEK badge, marketplace logos or the metallic "YOUTUBE" wordmark. Use your own words, own icons, own badges.
- No Vanta CDN or three.js for the dots: CSS `radial-gradient` texture (0 bytes, static, respects reduced motion).
- A live wordmark can adapt to locale and viewport. If used as a backdrop, keep the product silhouette clear of functional copy and controls.
- No fake cart, cart badge without state or disabled "Buy" that does nothing: in a demo the cart dialog says plainly that checkout is not connected.
- Don't invent reviews, ratings, "bestseller" badges or stock counters. Never use initials circles as reviewer avatars; real reviews only in real shops, labelled demo reviews only in demos.
- No AI chrome: no "DEMO" pill, no bracketed eyebrows, no descriptor under the wordmark, no generic round play button, no default Tailwind indigo/violet, no purple gradient, no glass cards, no gradient text/glow, no fade-up on every section.

## Worked example

For a modular lamp, show a real product cutout against the manufacturer’s wordmark. Selecting a finish updates the image, accessible name, price and order summary together. Follow with the shade dimensions over a measured drawing and a photograph of the actual light distribution. On a phone keep the selected finish beside the price. If only one photograph is available, show the confirmed finish and omit unsupported variations.

# Style Pulse · commercial bold

Pulse puts service conditions and the next action in easy reach. A dark media opening, bright accent and price or time rows are useful starting points. The example follows the commercial rhythm of `putilkovoauto.ru`, a Russian auto-service landing.

Use for a local service, shop, clinic, salon or delivery offer when visitors need practical answers quickly. Show verified conditions and a way to act early. See `../anatomy.md` for block recipes.

## When to pick it

- Strong atmosphere photo/video exists, or a price/time offer is the main selling point.
- Visitors need to compare options or reach a working contact channel quickly.
- A strong accent can make the next action easy to find.

## Adapt to the material

For repairs, lead with the exact service, price basis and expected turnaround, then carry the selected repair into the request. For a clinic, lead with the relevant appointment type and verified availability or a link to the clinic’s schedule. A concise timetable with a booking action can carry the opening if media adds little. Omit a promotion or review area when the business has no suitable evidence.

## Palette

Default **Set A — reference blue** (energetic, neutral): `#ffffff` canvas, `#f9f9f9` band, `#0564c6` accent (`#1e74cd` hover, `#0b5aae` pressed, `#f2f7fc` tint, `#0564c6` text), `#333333` ink, `#707070` muted, `#f3f3f3` hairline, `#0b2f5c` deep. Full measured table: `../visual-language.md` → Palette sets.

Swap the accent and neutrals to the brand, but keep the recipe: one accent family + one deep brand field, verified pairs. Never leave Tailwind `indigo-500` / `blue-600` in place or build a purple/violet gradient; cream + terracotta and black + acid green are also defaults now — use them only when the brand/photos genuinely own them (the old warm Set B was retired for this reason).

**Verified cool swap — Set B "chalk & jade":** chalk `#f4f5f1` canvas, pale sage `#e6ebe4` band, white surface, ink `#14211f`, muted `#53625e`, teal accent `#0f6b63` (`#0c5b54` text, `#e3efec` tint), deep `#0c2b2c` form/header field, focus-on-dark `#9fe3d4`, success `#166a41`. A vet clinic still feels like Pulse with a cool clinical palette instead of the usual beige/terracotta.

Do not put white text on a light accent tint; do not mix two interactive accents.

Use [shared defaults and Set A or B](../tokens.md) for this direction.

## Typography example (display + Onest)

- **Display face** (for example, Literata; alternatives: Lora, PT Serif, Unbounded): H1, H2, the big price/review score. Weight 500–600, tracking tuned to the face (-0.015…-0.025em), sentence case by default. No all-caps H1; uppercase only if the brand wordmark concept demands it.
- **Body/UI** (e.g. Onest): 17 px body, 15 px controls, 13 px captions, functional micro-labels 11–12 px / 600 uppercase + 0.06em (spec rows, form labels only — no section eyebrows, no bracketed labels, no descriptor under the wordmark).
- Hero H1: `clamp(2.15rem, 1.3rem + 3.1vw, 3.6rem)` display face; H2: `clamp(1.85rem, 1.3rem + 2.2vw, 2.75rem)`, `text-wrap: balance`, optional accent on a meaningful phrase.
- Price/review score: `clamp(2.5rem, 2rem + 2vw, 3.25rem)` display face, tabular figures where supported.
- Prices and durations: "from $35", "from 30 min", tabular numerals.

## Fields and surfaces

1. **Dark media hero** (photo or muted video + brand-tinted scrim) → 2. **light body** → 3. **pale sage band** for promotions/showcase → 4. **deep teal panel** for the lead form beside a white reviews card → 5. **light footer** with a big closing statement.
- Matte, flat surfaces; white cards separated by tone, not borders or shadows; radius ladder: 10 px controls, 16 px media, 24 px cards, 28 px panels, 999 px pills for chips/circles only. No colored glow, no gradient chrome, no glass on cards, no colored left/top stripes.
- **Services:** try hairline-separated rows on a light field with a small photo, service name, concise description, aligned `Time` and `Price` columns and a clear booking link. For services chosen by appearance, use real photographs and consistent spec rows.
- **Promotions:** prefer a promo band with 2–3 clickable offer units (real conditions + action) or one wide ledger of offers; no decorative icon-card triptych.
- **Buttons (bespoke, not a kit):** primary accent fill, radius 10 px, label 600, 52–54 px on hero/form; hover uses the selected palette’s hover colour with a subtle inner highlight or leading-edge sweep; press `translateY(1px)`; tinted secondary (`--accent-tint` + `--accent-text`); ghost over media. Card/row actions are text actions: accent-text label with a 2 px underline that draws in from the left on hover and a 14–16 px arrow that shifts 3 px. Labels are verb + object ("Book a vaccination"); no "Learn more", no arrow on every CTA, no arrow-in-circle chips, no bounce.
- **Hero video control:** a labelled text toggle ("Pause" / "Play") with a custom two-bar/play mark on a small solid/scrimmed surface in a corner — never a floating round ghost play button with a triangle. Starts hidden, appears on `playing`; poster stays without JS/reduced motion/Save-Data.
- Dividers: 1 px hairline. Field boundaries ≥ 3:1 (`--field-border`). No shadows on cards; shadows only for floating layers.

## Block options (details in `../anatomy.md`)

| Block | Move |
|---|---|
| Header | Transparent at top → solid `--brand-deep` on scroll (scroll/sentinel state); 4–6 anchors, phone + address, one CTA; collapses to a dialog sheet. Wordmark alone (Onest 650 or display face), no descriptor tagline, no "DEMO" pill |
| Hero | Media-led full-bleed, scrim from the brand deep tone (directional + bottom + header band), display H1 bottom-left, sub with mechanism/numbers, primary CTA + optional quiet secondary, plain demo fine print; verified facts aligned with hairlines. Include a labelled toggle for video |
| About | Claim heading in the display face + lead; photo collage (4:3 main + overlapping 4:5) and 2×2 points with round outline icon chips. No eyebrow line |
| Services & prices | Give each option a real action. Pass the service to the form and focus the selected control, or link to the appropriate booking destination. Use a shared content source for names and conditions. |
| Showcase | Scroll-snap rail of 4:5 photos with captions, 44 px arrow buttons (style-shaped, not generic floating circles), disabled at the ends; smooth `scrollTo` + instant fallback; real photos only |
| Promotions | Pale sage band, 2–3 clickable promo cards or a promo ledger row, benefit titles with real conditions, footnote; actions preselect a service. Only if the business runs real promos |
| Lead form + reviews | `--brand-deep` panel radius 28: white heading, fields per `../forms.md`, contact field, select with custom chevron, consent if applicable, submit, visibly disabled demo if disconnected; white reviews card: real reviews with name/date/source, or demo reviews labelled plainly with licensed portraits or no avatar. No real reviews → replace the card with "How a visit works" |
| Footer | Closing statement with accent phrase, big phone, hours, address, CTA, legal links only if real, plain demo note, "Back to top". Follow required attribution terms |

## Optional motion and depth

- **Signature scene:** media-led hero — brand-tinted scrim; optionally one authored scroll depth on the media (scale 1.04 → 1 or translateY ≤ 6 %, disabled under reduced motion); the opening content group enters with a short staggered rise (400–600 ms) under `prefers-reduced-motion: no-preference`.
- **Supporting:** header surface 240 ms; a selective reveal later on the page (e.g. service photos or promo band) — never a fade-up on every section; hero video JS-gated, pausable, paused off-screen; gallery step scroll with fallback; text-action underline draw; press feedback. No bounce/elastic easing on every hover.
- **Budget:** keep native scrolling. Skip parallax stacks, automatic carousels and cursor followers. A static opening can be complete.
- **Evidence:** hero video has no verified conversion lift in either direction (`../best-practices.md` §2) — it is atmosphere, never the argument. Poster first, never ahead of the offer; a strong still photograph is an equal default.

## Anti-copy rules

- Do not reuse the reference's name, logo, texts, photos, Tilda scripts or Yandex reviews widget.
- Do not hard-code the reference blue when the brand has its own accent; do not clone exact card copy like "Learn more" when there is no detail view; do not use default Tailwind indigo/blue.
- The 3D renders on blue ellipses are the reference's device; use your own photo shoot, own renders or tinted backdrops instead.
- No row of three identical icon cards, no bento without reason, no three-tier pricing with "Most popular", no three numbered step circles, no stat banner filler, no uninspired generic copy.
- No AI chrome: no "DEMO" pill, no bracketed eyebrows, no descriptor under the wordmark, no initials avatars, no generic round play button, no glass cards, no gradient text/glow, no stock clichés (handshake, arms crossed, white coat on blue).

## Worked example

For a tyre workshop with a published tariff, let the driver choose wheel size, see the total for a set with included services and proceed to the actual booking calendar. For body repair with a portfolio, lead instead with one documented before-and-after pair and an estimate request. Keep the comparison usable without dragging. If the action opens an external channel, explain how to submit the photos there and avoid claiming that the estimate request was received.

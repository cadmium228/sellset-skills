# Style Pulse · commercial bold

The house style for local services (and the one to leave when the brief is not that): a dark media-led opening, a bright commercial rhythm, price/time rows, promotions and a branded lead form beside reviews. Derived from the mechanics of `putilkovoauto.ru` (a Russian auto-service landing) — the structure and energy, not its brand.

Use when the brief is a local service or shop that must sell fast: auto service, clinic, repair, salon, delivery. The visitor has a task and wants price, time and a reason to trust you — show all three in the first screen. Block jobs, copy formulas and the strategy brief: `../landing-structure.md`; full block recipes: `../anatomy.md`. Pre-code contract and default audit: `../design-contract.md`.

## When to pick it

- Strong atmosphere photo/video exists, or a price/time offer is the main selling point.
- The page needs many scannable blocks (services, promos, showcase, reviews, form).
- The brand can live with a dark opening and one strong accent colour.

## Palette

Default **Set A — reference blue** (energetic, neutral): `#ffffff` canvas, `#f9f9f9` band, `#0564c6` accent (`#1e74cd` hover, `#0b5aae` pressed, `#f2f7fc` tint, `#0564c6` text), `#333333` ink, `#707070` muted, `#f3f3f3` hairline, `#0b2f5c` deep. Full measured table: `../visual-language.md` → Palette sets.

Swap the accent and neutrals to the brand, but keep the recipe: one accent family + one deep brand field, verified pairs. Never leave Tailwind `indigo-500` / `blue-600` in place or build a purple/violet gradient; cream + terracotta and black + acid green are also defaults now — use them only when the brand/photos genuinely own them (the old warm Set B was retired for this reason).

**Verified cool swap — Set B "chalk & jade":** chalk `#f4f5f1` canvas, pale sage `#e6ebe4` band, white surface, ink `#14211f`, muted `#53625e`, teal accent `#0f6b63` (`#0c5b54` text, `#e3efec` tint), deep `#0c2b2c` form/header field, focus-on-dark `#9fe3d4`, success `#166a41`. A vet clinic still feels like Pulse with a cool clinical palette instead of the usual beige/terracotta.

Do not put white text on a light accent tint; do not mix two interactive accents.

## Typography (display + Onest)

- **Display face** (Literata in the Warm Nose example; alternatives: Lora, PT Serif, Unbounded): H1, H2, the big price/review score. Weight 500–600, tracking tuned to the face (-0.015…-0.025em), sentence case by default. No all-caps H1; uppercase only if the brand wordmark concept demands it.
- **Onest** body/UI: 17 px body, 15 px controls, 13 px captions, functional micro-labels 11–12 px / 600 uppercase + 0.06em (spec rows, form labels only — no section eyebrows, no bracketed labels, no descriptor under the wordmark).
- Hero H1: `clamp(2.15rem, 1.3rem + 3.1vw, 3.6rem)` display face; H2: `clamp(1.85rem, 1.3rem + 2.2vw, 2.75rem)`, `text-wrap: balance`, an accent phrase on 1–3 key headings per page at most.
- Price/review score: `clamp(2.5rem, 2rem + 2vw, 3.25rem)` display face, tabular figures where supported.
- Prices and durations: "from $35", "from 30 min", tabular numerals.

## Fields and surfaces

1. **Dark media hero** (photo or muted video + brand-tinted scrim) → 2. **light body** → 3. **pale sage band** for promotions/showcase → 4. **deep teal panel** for the lead form beside a white reviews card → 5. **light footer** with a big closing statement.
- Matte, flat surfaces; white cards separated by tone, not borders or shadows; radius ladder: 10 px controls, 16 px media, 24 px cards, 28 px panels, 999 px pills for chips/circles only. No colored glow, no gradient chrome, no glass on cards, no colored left/top stripes.
- **Services default: ledger rows, not a card grid.** Hairline-separated rows on the light field: `01`/index or small 4:3 photo · title + 2-line description · `Time` / `Price` columns (tabular) · text-action "Book →". Rows align on a baseline and replace the 3-column icon-card cliché. Rich photo cards (photo + spec rows + action, as in Warm Nose) are allowed only when the photos carry the decision and you keep them to one group on the page — never icon-circle + title + two lines, never six equal boxes.
- **Promotions:** prefer a promo band with 2–3 clickable offer units (real conditions + action) or one wide ledger of offers; no decorative icon-card triptych.
- **Buttons (bespoke, not a kit):** primary accent fill, radius 10 px, label 600, 52–54 px on hero/form; hover darkens with a subtle inner highlight or leading-edge sweep; press `translateY(1px)`; tinted secondary (`--accent-tint` + `--accent-text`); ghost over media. Card/row actions are text actions: accent-text label with a 2 px underline that draws in from the left on hover and a 14–16 px arrow that shifts 3 px. Labels are verb + object ("Book a vaccination"); no "Learn more", no arrow on every CTA, no arrow-in-circle chips, no bounce.
- **Hero video control:** a labelled text toggle ("Pause" / "Play") with a custom two-bar/play mark on a small solid/scrimmed surface in a corner — never a floating round ghost play button with a triangle. Starts hidden, appears on `playing`; poster stays without JS/reduced motion/Save-Data.
- Dividers: 1 px hairline. Field boundaries ≥ 3:1 (`--field-border`). No shadows on cards; shadows only for floating layers.

## Blocks (details in `../anatomy.md`)

| Block | Move |
|---|---|
| Header | Transparent at top → solid `--brand-deep` on scroll (scroll/sentinel state); 4–6 anchors, phone + address, one CTA; collapses to a dialog sheet. Wordmark alone (Onest 650 or display face), no descriptor tagline, no "DEMO" pill |
| Hero | Media-led full-bleed, scrim from the brand deep tone (directional + bottom + header band), display H1 bottom-left, sub with mechanism/numbers, primary CTA + optional quiet secondary, plain demo fine print; 3 trust facts right-aligned with hairlines; labelled video toggle |
| About | Claim heading in the display face (accent phrase only if one of the 1–3 key headings) + lead; photo collage (4:3 main + overlapping 4:5) and 2×2 points with round outline icon chips. No eyebrow line |
| Services & prices | Ledger rows by default (index/photo, title, 2-line description, `Time` / `Price`, text-action CTA that preselects the service and focuses the form heading); one rich-card group only if photos genuinely drive the choice (Warm Nose uses 3 + 2 photo cards with specs + action — not icon cards). Data from one typed content module |
| Showcase | Scroll-snap rail of 4:5 photos with captions, 44 px arrow buttons (style-shaped, not generic floating circles), disabled at the ends; smooth `scrollTo` + instant fallback; real photos only |
| Promotions | Pale sage band, 2–3 clickable promo cards or a promo ledger row, benefit titles with real conditions, footnote; actions preselect a service. Only if the business runs real promos |
| Lead form + reviews | `--brand-deep` panel radius 28: white heading, fields per `../forms.md`, phone field, select with custom chevron, consent, submit, honest demo note; white reviews card: real reviews with name/date/source, or demo reviews labelled plainly with licensed portraits or no avatar. No real reviews → replace the card with "How a visit works" |
| Footer | Closing statement with accent phrase, big phone, hours, address, CTA, legal links only if real, plain demo note, "Back to top". No stock/font credits line |

## Motion and depth

- **Signature scene:** media-led hero — brand-tinted scrim; optionally one authored scroll depth on the media (scale 1.04 → 1 or translateY ≤ 6 %, disabled under reduced motion); the opening content group enters with a short staggered rise (400–600 ms) under `prefers-reduced-motion: no-preference`.
- **Supporting:** header surface 240 ms; **one** reveal group later on the page (e.g. service photos or promo band) — never a fade-up on every section; hero video JS-gated, pausable, paused off-screen; gallery step scroll with fallback; text-action underline draw; press feedback. No bounce/elastic easing on every hover.
- **Budget:** no scroll-jacking, no parallax stacks, no auto-playing carousels, no cursor followers. A page with only fade-ups is not finished.
- **Evidence:** hero video has no verified conversion lift in either direction (`../best-practices.md` §2) — it is atmosphere, never the argument. Poster first, never ahead of the offer; a strong still photograph is an equal default.

## Anti-copy rules

- Do not reuse the reference's name, logo, texts, photos, Tilda scripts or Yandex reviews widget.
- Do not hard-code the reference blue when the brand has its own accent; do not clone exact card copy like "Learn more" when there is no detail view; do not use default Tailwind indigo/blue.
- The 3D renders on blue ellipses are the reference's device; use your own photo shoot, own renders or tinted backdrops instead.
- No row of three identical icon cards, no bento without reason, no three-tier pricing with "Most popular", no three numbered step circles, no stat banner filler, no uninspired generic copy.
- No AI chrome: no "DEMO" pill, no bracketed eyebrows, no descriptor under the wordmark, no initials avatars, no credits in the footer, no generic round play button, no glass cards, no gradient text/glow, no stock clichés (handshake, arms crossed, white coat on blue).

## Worked example

Warm Nose (fictional vet clinic, Set B chalk & jade + Literata display, Onest body): video hero, 3 + 2 photo service cards with spec rows, patients rail, promo band, form + reviews, footer.

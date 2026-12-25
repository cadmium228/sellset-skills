# Art direction for landings

Read this when the composition is open, the page looks interchangeable, or the user asks for another variant. For a fixed brief, keep the given layout and use the checks. For a new build, fill `design-contract.md` first; the composition primitives in `design-cases.md` §4 (editorial split, poster type over media, product-in-frame, ledger/hairline table, colour chapter, image mosaic, object study) are the first menu to choose from. A centered hero needs a written reason; it is the default AI shape, not the neutral one.

Style first: all fourteen styles are complete visual systems in `styles/` (choose with `style-picker.md`). This file helps pick a composition *inside* the chosen style (or compare two approaches on the same facts). The five hero archetypes below describe the media-led, split, type-led, utility and collage openings; each style then declares its own opening in its spec — Contour's wireframe sphere, Ledger's type over the grid, Frame's headline over a bleeding frame, Stage's poster, Orbit's stage, Folio's poster over a portrait, Atelier's poster over full-bleed media, Broadsheet's headline with an inline field, Terminal's install line, Arbor's feature opening, Arcade's centred stage, Raw's giant type with a taped photo.

## Decide six things before layout

1. **Hero archetype** — what the first screen is built around (below).
2. **Field plan** — the order of light, tinted, dark and accent surfaces down the page.
3. **Accent strategy** — one interactive accent family; where the highlighted phrase sits; which dark field carries the brand.
4. **Card system** — how services/promos are shaped and how many per row.
5. **Media treatment** — one shoot/light/crop logic for hero, cards, gallery.
6. **Voice of the headline** — result-led, price-led or process-led; consistent across H1 and H2s.

## Hero archetypes

Choose with the material, not by mood. Test each against the actual photo/video and the real headline length.

### A. Media-led full-bleed (the reference)

Dark scrimmed photo or video fills the first screen; H1 + sub + CTA sit bottom-left; 3 trust facts stack on the right with hairlines. Header floats transparent above.

- **Use when** the media is atmospheric and has a quiet region (wall, floor, dark area) for text; the business is local/emotional (service, clinic, studio, repair).
- **Watch** the lightest frame and the mobile crop: on a phone the H1 moves to the bottom over the heaviest scrim; trust facts move under the CTA; the header keeps the CTA reachable.
- **Video variant:** loop ≤ 12–15 s, muted, poster first, JS-gated autoplay, labelled text toggle "Pause" / "Play" with a custom mark (not a floating round play icon). Scrim from the brand's dark tone (not generic black) keeps the brand color in the shadow.
- **Depth variant:** subtle scroll-linked media scale/translate (≤ 6–8 %, disabled under reduced motion) so the opening has one authored movement instead of a plain static photo.

### B. Split hero

Left: text on a solid light or dark brand field. Right: media in a large rounded panel (photo or video). Trust facts as a row under the CTA or a strip below.

- **Use when** the photo is bright and busy, the copy is long, or the project has no rights to a full-bleed shot.
- **Watch** that the media panel does not look like a floating card by accident: it should bleed to the right/top edge or be deliberately framed with a consistent radius. On mobile: text first, media second (or a 16:10 banner above the H1 if the photo is the main proof).

### C. Type-led statement

One large sentence on a quiet field, accent phrase inside, small action row, then a full-width media strip or card row entering from below.

- **Use when** the offer itself is the strongest asset (a price, a speed, a guarantee) and no photo can beat it; also good for a second variant of the same brief.
- **Watch** line length and wrapping at 320 px and 200 % zoom; the media strip must still show the subject at thumbnail size.

### D. Utility / offer hero

The first screen is a working element: price estimate, service + date picker, slot list, or a short real calculation. Media and proof support it.

- **Use when** the decision depends on price/time and the business can supply real rules. The widget must actually compute from real data; no fake "calculator".
- **Watch** keyboard and mobile keyboards, error states, and the form handoff (selected service travels into the lead form).

### E. Editorial collage

Two or three photos of different crops, a compact headline, a stat block, a narrow CTA. Common for portfolio-led landing pages (interiors, renovation, photography).

- **Use when** the work photos are the product. Keep crops intentional and aligned on a grid line; skip random rotation stickers.

## Field plan

A landing reads best when the surface changes when the question changes:

| Order | Field | Typical block |
|---|---|---|
| 1 | Dark photo/video + brand-tinted scrim | Hero |
| 2 | Light canvas (`--bg`) | About, services (cards white), gallery |
| 3 | Tinted band (`--bg-2`) | Promotions, sometimes showcase |
| 4 | Accent/dark panel (`--brand-deep` or accent) | Lead form (+ white reviews card beside) |
| 5 | Light canvas + dark bottom bar or big statement | Contacts, footer |

Rules: two adjacent blocks on the same field are fine if the spacing and heading hierarchy separate them; a tone change is a stronger separator than a border. Don't alternate light/tinted every section — it turns into stripes. The accent panel appears once, maybe twice (form + small CTA strip), never as a full page background.

## Headline and accent phrase

- H1: 2–4 content words per line, ≤ 3 desktop lines. Test with the longest real service name.
- H2: one claim per section. Put one phrase (2–4 words) in the accent color only on 1–3 key headings if it names the outcome or the offer: "We fix **any car issue**", "Save on maintenance today". Colouring a word in every heading is a template tell; Contour and Vitrine use no accent phrase at all.
- **No eyebrow line:** no bracketed category labels ("[ SERVICES ]", "[ PROMOTIONS ]"), no tracked-out category captions, no descriptor under the wordmark. If the heading is a claim, the anchor text and context say which section it is; if a plain label is clearer, use it as the H2 itself ("Services and prices").
- Numbers are digits with units: "from $1,220", "40 min", "up to 2 years". Use `tnum` for price columns and specs.
- Uppercase headline: only for a punchy brand; keep tracking near -0.01…0 and leading 1.02–1.06.
- Copy formulas and 4U test: `landing-structure.md` §5; cliché list: `anti-template.md` §6.

## Card systems

- **3 + 2 (reference):** three cards in the first row, two wider cards in the second where the photo sits left and the text right. Good for 5 services: the top row carries the most requested. If services are not equal, vary the layout instead of forcing identical cards.
- **3 + 3 / 2 × 2:** use only when all items are equal. Never let cards in the same row differ in height: align title, divider and spec rows in a grid (`.card { display: flex; flex-direction: column }`, action pinned with `margin-top: auto`).
- **2 wide:** for two big directions; each card may hold a small spec list.
- **Promo cards:** shorter, 2–3 across, meaningful visual/icon at top, benefit title, conditions, action pinned bottom. No arrow on every action.
- **No default row of three identical icon cards** (circle icon + bold title + two lines) unless the content is truly three equal facts and the style's anatomy makes it specific.
- Card actions: in Pulse use text actions with a drawn underline, in Vitrine outline buttons, in Contour capsule pills with label-roll hover — never the same filled button cloned across every block. The later styles each define a button family in their spec (square invert, press-down box, acid square, hairline box, moss pill, text with a double ring…); use that family.

## Showcase treatments

- **Scroll-snap rail** with square arrow buttons and captions — default for 5+ photos of equal importance.
- **Matched pair** (before/after) only with real matched-angle photos and a caption; no fake slider over one stock image.
- **Single hero story** — one wide photo + 2–3 photos in a row below, when one result is clearly flagship.
- **Video block** — a short muted clip inside a rounded frame with a play/pause button; never autoplay with sound.

## Compose the narrow view first

- Decide what stays together: the H1, sub, CTA and trust facts; a price with its service title; a caption with its photo; the form with its submit.
- At 390 px the hero becomes a single column: headline → sub → CTA → demo note → trust facts (2-col grid or list with short dividers). The media fills the top/bottom with a stronger gradient.
- Grids collapse 3 → 2 → 1 at the width where the card text stops breathing; the 3 + 2 layout goes 1 column below ~40 rem, 2 columns is optional between 40–64 rem.
- Gallery rail keeps 1.15 cards visible on a phone (peek) so the scroll affordance is obvious; arrows hide on touch, swipe + focusable scroll region remain.
- The header collapses at the real-label breakpoint; phone icon + menu button stay 44×44.

## When asked for another variant

Compare with the previous result. Change the first focus and the path, not just the palette: A (media-led hero) → C (type-led statement) or B (split hero); 3 + 2 cards → list with price rows; gallery rail → single flagship story + row. Keep the brand, facts and working controls stable. If, in grayscale thumbnails, the dominant shapes and first action still sit in the same places, the concept has not changed.

## The swap test

Cover the logo and the business name. Could another clinic / service / studio use this page unchanged? If yes, the evidence is generic: replace the photo shoot, make the specs specific, name the place, add the real price list and reviews, and adjust the opening to this business's strongest fact.

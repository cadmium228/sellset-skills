# Art direction for landings

Use this guide for an open brief or a design that feels interchangeable. For a [variant or experiment](#variants-and-ab-tests), start with the requested scope. Preserve an approved direction, layout and explicit effects. Use [reference-analysis.md](reference-analysis.md) when matching a supplied example.

## Compare open directions

On an open brief, compare two feasible ways to answer the same visitor question. With `apple-modern-ui`, use the same comparison. Hold the offer, facts, brand constraints and destination fixed. Skip this step for a settled design, a narrow change or a single feasible approach.

Start from an action, property or change specific to the offer. Give one idea a strong visual interpretation of it. Let the other change the first focus and how visitors reach the evidence. Choose the medium after the idea. A product example can appear in either opening or immediately after it. Without an approved product view, original artwork or expressive typography can carry the opening while a verified fact supports the promise.

For each idea describe the dominant shape, placement of the real words, next step and phone composition in one line. If both ideas collapse to the same outline, rethink one. When a previous design is available, treat a repeated scene or layout as a reason to explore further unless the user wants continuity.

**Example.** A parquet restorer has licensed photos of the same room before and after repair, a close-up of the repaired border and a working estimate request. Visitors worry about losing the original pattern.

| Opening and next step | What it shows | Phone and failure modes |
|---|---|---|
| A finished room fills the opening. Follow the line of the border to a close-up beside the estimate link. | The room's scale and quality of finish. Visitors still need evidence of what survived the repair. | A tall centre crop could lose the border. Use a deliberate crop or show the detail separately. |
| Align matching crops of the same corner, labelled before and after. Continue the seam down to the repair notes and estimate link. | A visitor can trace the original inlay from one view to the next. | Keep the same landmark visible in both frames. Stack the pair with captions if two columns hide the join. The comparison works without dragging. |

Choose the paired view for this question if the source angles and resolution support it. With mismatched shots, lead with the finished room and caption the verified repair detail. Avoid implying a precise overlay. A change of accent colour would leave the evidence and reading order unchanged.

Compare candidates by how directly they answer the question, how recognizable the subject remains and how readily the visitor can act at narrow widths or without an effect. Prefer the more distinctive composition when both communicate equally well. Carry the decision and the decisive trade-off into [design-contract.md](design-contract.md) when in scope. Consult [style-picker.md](style-picker.md) for useful techniques once the direction is clear. Keep sketches in notes unless the user asked to see alternatives.

## Decisions before layout

1. **Opening** — what the first screen is built around (below).
2. **Continuity** — which visual relationship carries into the next decision, such as a shared baseline, crop or unit of comparison.
3. **Emphasis** — how the main action stands out and where a change of surface clarifies a new topic.
4. **Comparison** — which items need matching rows, independent cards or a common image scale.
5. **Media treatment** — consistent light, scale and focal points across crops.
6. **Voice of the headline** — result-led, price-led or process-led, with the deciding condition close by.

## Hero archetypes

Match the opening to the actual material and headline length. A centred opening can work well for a single uninterrupted subject. Use an offset layout when the visitor needs to compare a claim with a detail in the picture.

### A. Media-led full-bleed

A photo or video fills the opening. Group the heading, support line and action in a quiet region. An overlay can keep this group legible. Leave the subject uncovered.

- **Use when** the media is atmospheric and has a quiet region (wall, floor, dark area) for text; the business is local/emotional (service, clinic, studio, repair).
- **Watch** the lightest frame and the mobile crop: on a phone the H1 moves to the bottom over the heaviest scrim; trust facts move under the CTA; the header keeps the CTA reachable.
- **Video variant:** loop ≤ 12–15 s, muted, poster first, JS-gated autoplay, labelled text toggle "Pause" / "Play" with a custom mark (not a floating round play icon). Scrim from the brand's dark tone (not generic black) keeps the brand color in the shadow.
- **Depth variant:** a subtle scroll-linked change of scale can bring a repair detail closer if the image has enough resolution. Keep the detail available in a static crop for reduced motion.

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

Consider changing the surface when the visitor's question changes. This example suits a local service with licensed photography and a working lead channel.

| Order | Field | Typical block |
|---|---|---|
| 1 | Dark photo/video + brand-tinted scrim | Hero |
| 2 | Light canvas (`--bg`) | About, services (cards white), gallery |
| 3 | Tinted band (`--bg-2`) | Promotions, sometimes showcase |
| 4 | Accent/dark panel (`--brand-deep` or accent) | Lead form (+ white reviews card beside) |
| 5 | Light canvas + dark bottom bar or big statement | Contacts, footer |

Adjacent blocks can share a field when spacing and heading hierarchy separate them. Use stronger changes for a new decision. Alternating every section mechanically can turn the page into stripes.

## Headline and accent phrase

- H1: prefer a short line that names the offer. Allow wrapping for the longest service name, translations and enlarged text.
- H2: one claim per section. Use colour sparingly to draw attention to a meaningful phrase. A consistent type hierarchy can carry the whole page without an accent phrase.
- **No eyebrow line:** no bracketed category labels ("[ SERVICES ]", "[ PROMOTIONS ]"), no tracked-out category captions, no descriptor under the wordmark. If the heading is a claim, the anchor text and context say which section it is; if a plain label is clearer, use it as the H2 itself ("Services and prices").
- Numbers are digits with units: "from $1,220", "40 min", "up to 2 years". Use `tnum` for price columns and specs.
- Uppercase headline: only for a punchy brand; keep tracking near -0.01…0 and leading 1.02–1.06.
- See `landing-structure.md` for the 4U test and `anti-template.md` for cliché examples.

## Card systems

- **3 + 2 (reference):** three cards in the first row, two wider cards in the second where the photo sits left and the text right. Good for 5 services: the top row carries the most requested. If services are not equal, vary the layout instead of forcing identical cards.
- **3 + 3 / 2 × 2:** use only when all items are equal. Never let cards in the same row differ in height: align title, divider and spec rows in a grid (`.card { display: flex; flex-direction: column }`, action pinned with `margin-top: auto`).
- **2 wide:** for two big directions; each card may hold a small spec list.
- **Promo cards:** shorter, 2–3 across, meaningful visual/icon at top, benefit title, conditions, action pinned bottom. No arrow on every action.
- **No default row of three identical icon cards** (circle icon + bold title + two lines) unless the content is truly three equal facts and the style's anatomy makes it specific.
- Use one recognisable action family. Examples include underlined text in Pulse, outlined buttons in Vitrine and capsule controls in Contour. Respect the project's existing accessible controls.

## Showcase treatments

- **Scroll-snap rail** with square arrow buttons and captions — default for 5+ photos of equal importance.
- **Matched pair** (before/after) only with real matched-angle photos and a caption; no fake slider over one stock image.
- **Single hero story** — one wide photo + 2–3 photos in a row below, when one result is clearly flagship.
- **Video block** — a short muted clip inside a rounded frame with a play/pause button; never autoplay with sound.

## Compose the narrow view first

Choose what must remain legible for the visitor to act. For an address cleanup service with an approved sample, the two strings may be the strongest evidence on the page. On a wide layout align the original and corrected addresses beside the offer. On a phone stack the labelled lines directly above the demo request and allow both to wrap. Keep the changed words visible. Drop decorative browser chrome before shrinking type. If the example needs more height, let the action follow it in normal flow.

- Decide what stays together: the H1, sub, CTA and trust facts; a price with its service title; a caption with its photo; the form with its submit.
- At narrow widths, try a single column with the headline, explanation, action and relevant terms together. Lead with the image if it carries the proof. Preserve any demo disclosure next to the affected control and keep text legible over changing media.
- Grids collapse 3 → 2 → 1 at the width where the card text stops breathing; the 3 + 2 layout goes 1 column below ~40 rem, 2 columns is optional between 40–64 rem.
- A partial next image in a gallery can suggest horizontal movement. Keep focusable navigation and a visible non-drag alternative on touch devices.
- Collapse navigation when the actual labels stop fitting. Aim for 44×44 CSS px targets for menu and contact controls.

## Variants and A/B tests

The goal determines what may change. Keep the original available when an alternative is requested.

| Goal | Change | Keep stable |
|---|---|---|
| Explore another concept | Change the arrangement and path to the evidence. A project index could become a single repair story. A single photograph can lead with the whole object or a detail the resolution actually supports. | Facts, offer, brand commitments and working destination. If these concepts are tested, any result applies to the whole treatment. |
| Offer choices for one element | Return just the requested labels, headlines, crops or other alternatives in the requested format. | The rest of the page. Preserve the meaning of each action and disclose any necessary dependency. |
| Measure the effect of one change | State the hypothesis and vary only the factor named. For a button label, allow room for both labels so a second line does not also move the content below. | Surrounding copy, offer, proof, placement, interaction, destination and measurement. If multiple things must change, describe what the comparison can establish. |

For an experiment plan, define the eligible visitors, primary outcome, denominator and data source. Assign variants randomly and consistently per visitor during the same period. Agree on a decision rule and stopping point before launch. Report inconclusive results when data are insufficient. Follow [landing-structure.md](landing-structure.md) §6 for the boundary between planning and execution. A request for options or a test plan grants no permission to install analytics, send data, publish or run an experiment.

**Example.** For a piano tuning service, compare «Позвонить мастеру» with «Позвонить и обсудить выезд». Keep the same price, before/after recording and phone destination. If an approved system can attribute connected calls to the variant, compare the share of visitors who connected, including calls via the header. A `tel:` click measures intent only. If that is all the available data, leave the question of actual calls open.

## The swap test

Cover the logo and the business name. Could another clinic / service / studio use this page unchanged? If yes, the evidence is generic: replace the photo shoot, make the specs specific, name the place, add the real price list and reviews, and adjust the opening to this business's strongest fact.

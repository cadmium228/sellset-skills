# The look

Reference cards from the user are in `assets/references/`; built studies are in `assets/examples/`. For an infographic, look at the closest PNG and source before drawing. Light: 05, `desk`, `mug`. Dark or vivid: 01, 03, 04, `backpack`, `headphones`, `sweatshirt`, `banana`. Consult another if the treatment is unclear. Borrow hierarchy and lighting, not copy, slot rules or layer markup.

Start with the role in `SKILL.md` and the exceptions in `references/platforms.md`. **Clean cover**: the whole product is identifiable at 240 px with no overlays. Skip the infographic recipes below. The starter's `html[data-cover]` gives it a separate white stage. **Main infographic**: product, name, up to three verified facts. **Additional slide**: one buyer question. If a composition competes with that job, simplify it.

| File | Archetype | What to learn from it |
|---|---|---|
| 01-cable-dark-lime.png | Stage, dark | two-colour headline (accent + white), lime plaques with dark text, dark photo background, product bleeding off the edge |
| 02-pencils-light-blue.png | Split | CAPS headline over three lines, outline pill in the subline, three stat chips (one accent, two white), product row with soft shadows |
| 03-wires-blue-stats.png | Stat panel | gradient headline, yellow pills, glass panel with hero numbers, badge plaque with an icon |
| 04-wires-blue-benefits.png | Stat panel | use-case list with highlighted names, glass panel, thin grid over a gradient |
| 05-pens-white-checklist.png | Checklist | dark headline on white, check bullets in accent circles, blue stat block, product in a scene |
| 06-pens-desk-icon-cards.png | Desk scene | icon cards in a column, scene photo, accent bar at the bottom |
| 07-plaques-dark-40.png | Plaque board | 40 dark UI shapes: glossy number tiles, arch tiles, scalloped seal, shield, ring and dotted gauges, toggle, sliders, barcode and ticket tags |
| 08-plaques-glass-blue.png | Plaque board | glossy glass plaques: notched ticket, countdown flip numbers, arc gauge with a needle, thermometer scale, toggle pair, ring with text on a circle, 4K badge |
| 09-plaques-pack-700.png | Plaque board | arch stat cards with huge numbers, photo-insert cards, barcode tickets, spec cells, mini badges, segmented sizes |

The three `07–09` boards are shape and texture references, not layout templates: borrow one or two shapes from them per card via the kit in `references/components.md` ("Plaque kit").

## Fit the silhouette first

- Look at the visible bounds in `imginfo.py`, then at the actual cutout on the intended background. For a tall item start around 55–75% of the height. For a wide item use 80–94% of the width; give it a horizontal row, not a narrow side column. Keep a kit together. Never stretch a product or drop a strap or accessory to meet a target. Use the optical adjustments in `components.md` if a thin strap or unequal margins throw the balance off.
- Make the name and key fact readable at thumbnail size. Carry a single accent through a whole headline word or plaque. Keep plaque text one colour. The hero can cross a poster headline if it paints in front and the word still reads.
- Keep copy and whole plaques out of marketplace interface zones (`platforms.md`), including the Ozon/Yandex bottom band from y ≈ 1290. Let only the product and its light or shadow run to the edge.
- Show the most important fact once. Use a stat for a measurement, a callout for a visible detail, or a short list for comparable specs. One panel can be complete. Do not fill negative space with repeated promises or extra icons.
- Use ~8% side margins for text, related radii and a spacing step (24 or 32 px). Ground a cutout with light and shadow consistent with the source. Skip decorative props that do not explain the product.

## Archetypes

```
A. Stage                  B. Split                  C. Desk scene
┌────────────────┐        ┌────────────────┐        ┌────────────────┐
│ HEADLINE       │        │ HEADLINE       │        │ HEADLINE       │
│ [fact]         │        │                │        │                │
│                │        │ [fact]         │        │ ┌──┐  PRODUCT  │
│    PRODUCT     │        │        TALL    │        │ │ic│  in a     │
│                │        │ detail PRODUCT │        │ └──┘  photo    │
│    on a        │        │                │        │       scene    │
│    gradient    │        │                │        │                │
│                │        │                │        │                │
└────────────────┘        └────────────────┘        └────────────────┘
  refs 01, 02                refs 02, 06                ref 06

D. Stat panel             E. Checklist               F. Callouts
┌────────────────┐        ┌────────────────┐        ┌────────────────┐
│ HEADLINE  pill │        │ HEADLINE       │        │ label          │
│ ┌──────────┐   │        │ ✓ benefit      │        │   ╲            │
│ │ 120 шт   │   │        │ ✓ benefit      │        │ label ─ PRODUCT │
│ │ 10 см    │ P │        │ ✓ benefit  ┌──┐│        │        │       │
│ └──────────┘ R │        │            │30││        │        ╲ label │
│  PRODUCT    O │        │   PRODUCT  │шт││        │                 │
│             D │        │   in a     └──┘│        └────────────────┘
│                │        │   scene        │        labels point at parts
└────────────────┘        └────────────────┘
  refs 03, 04                ref 05
```

| Archetype | Use for | Key numbers at 1200×1600 |
|---|---|---|
| A. Stage | most main infographics | `stage`: headline 140–180 px at the top, strongest fact below it, large cutout in the remaining space. `wide`: horizontal silhouette across the frame, short facts in a row above. Use `backpack` for weight and `desk` for light, not for coordinates. |
| B. Split | tall, narrow products | `split`: roughly one third for facts and two thirds for the product. Make the column narrower if the hero feels cramped. Use Stage for sets arranged horizontally. |
| C. Desk scene | home, office, kids, food | full-bleed photo with a veil on the text side; optional 240–290 px column. Keep all copy above the bottom band, even if `mug` puts its bar lower. |
| D. Stat panel | electronics, cables, sets with specs | hero stat 140–220 px with unit beside the product, supporting facts grouped underneath; a single panel is enough (`headphones`) |
| E. Checklist | bundles, consumables | short bullets at 44–52 px; optional compact stat tile for a verified count |
| F. Callouts | products whose value is in visible parts | short labels of 2–4 words, 40–44 px; leader lines 5–6 px ending on the actual part |
| G. Poster + liquid glass | streetwear, merch, anything with one strong word | chrome-gradient Onest 900 headline 190–270 px behind the product (the model crosses it); brand logo top-left; a big glowing accent plaque over the word (backing taller than the text: room for Ё dots and Й breve); a side column of mixed plaques — accent plaque with arrow, numbered list card, arch stat tile; a glass callout with a dot-and-line leader, the dot sitting on the detail itself; painted canvas backdrop (gradient, grid, glows, the product drawn in) so the glass refracts something; nothing below y ≈ 1290 (`assets/examples/sweatshirt`, Phosphor icons) |

Take the archetype as a starting grid, then move with the product: the product's shape decides where text may go.

A plaque with a 36–40 px label and a caption is often 170–280 px tall. Check the combined height **including gaps** above y ≈ 1290. Move overflow to a secondary slide instead of shrinking type. Shape ideas: `assets/plaques.png` (23 built types, sources in `assets/plaques.src.html`).

## Palette

1. Run `imginfo.py` on the product photo: it prints the dominant colours and a candidate accent from the saturated colours.
2. Build three neutrals and one accent: background (two stops of a gradient), ink (text), paper (chips and cards), accent.
3. Light product → richer or darker background; dark product → light or vivid background. The accent must contrast with both the background and the product; a colour complementary to the product's dominant one usually works.
4. Black-and-white or grey photo, nothing saturated in the palette: take the accent from the brand, from the category convention (wood and leather → amber or terracotta, kids → bright primaries, tech → blue), or choose one on purpose — and say so in the report.
5. Dark cards: white or near-white text; chips either in the accent with dark text or white with dark text. Light cards: near-black ink and one accent chip.
6. Avoid a second accent, generic blue-purple gradients and neon on neon. On expressive cards, prefer tinted neutrals to pure black or white. Use white where a clean cover calls for it.

## Light and depth

- One light source (top left); every shadow falls the same way: `drop-shadow(0 50px 54px rgba(...))` under the product, `0 18px 44px` under chips and cards.
- A ground shadow (radial-gradient ellipse) where the product stands.
- A radial highlight behind the product on flat and gradient backgrounds (refs 02, 03).
- Give chips a soft shadow only when it helps separation. On dark or photo stages a faint halo behind the **headline** is optional. Keep small type crisp; avoid outlines and glow on captions.
- Liquid glass (`components.md`): one big pane or a few pills over a photo or painted-canvas backdrop — each catches its own rim light and bends what is behind it. Not on every block.

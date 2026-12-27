# Typography for product cards

## Rules

1. **Two families at most**: a display face for the headline and numbers, a text face for the rest. One family in several weights is even safer.
2. **Cyrillic first.** Bebas Neue, Anton, Poppins, Barlow, Figtree, Outfit, Sora, Urbanist, Epilogue, Fredoka, Quicksand and Kanit have no Cyrillic subset on Google Fonts: Russian text set in them silently falls back to Arial. `python <skill-dir>/scripts/fonts.py check "Family"` answers in a second.
3. **Raleway is the house default for every product** (variable 100–900): display 800–900, text 500–600 — one family carries the whole card (`assets/examples/banana` is Raleway only). **Headlines are set in lowercase** (for example, «спелые бананы» means “ripe bananas”) — that is the house look; CAPS only when the brief or the product asks for it. Chips and spot labels may stay in caps. **Two-tone display pair**: when a sub-headline word sits above the display headline, give it a different shade of the accent — amber `#ffb52c` over a lemon-yellow `#ffe14d` headline — never the same yellow twice; with tilt shift it also sits on a dark paint-smear brush stroke (`references/components.md`, "Text effects"). **Onest is the selective alternative** for display faces (tech, minimal, poster cards); other grotesques from the table below only when the product clearly calls for it (Golos Text / Manrope for food and everyday goods, Unbounded / Days One for loud promo, Oswald for sport). Headline 700–900, chips 700–800, text 400–600; titles 800–900; sub-headlines and captions 400–500.
4. **Variable fonts and weights.** Request exactly the weights used, or a variable range — `fonts.py link "Golos Text:400..900" "Onest:400,600,800"` builds the tag; Google serves only 400 when the URL names none. A range (`lo..hi`) returns one variable file that covers every weight between the ends — lighter than five static files and free to fine-tune by `font-weight: 650`. The curated `fonts.py` catalog marks which families are variable (`weights 400–900`, `axes wght`).
5. **Embed** with `<link data-embed href="…">`: build.py inlines the woff2 files for the subsets the card's text needs. A `<link>` without `data-embed` stays external and fails the build on purpose.
   **Own fonts** (Benzin, Google Sans, a brand face): copy the licensed .woff2/.ttf next to `card.src.html` and write `@font-face { font-family: 'Benzin'; src: url(benzin.woff2) format('woff2'); font-weight: 800; }` in the card's `<style>` — build.py inlines the file like any other asset. Google Sans and Benzin are not on Google Fonts: without the file the name silently falls back to Arial.
6. **Sizes at 1200×1600** (scale linearly for other widths):

| Role | Size | Weight | Notes |
|---|---|---|---|
| Headline | 110–180 px, line-height 0.95–1.0 | 800–900 | ≤ 6 words, ≤ 3 lines; one short word may run to 200 px |
| Sub-headline | 28–40 px | 400–500 | under a poster headline: wide, airy, lighter than everything else |
| Lead, subline | 46–56 px | 500–600 | for whom, for what |
| Chip text | 48–60 px | 700–800 | one fact per chip |
| Hero number | 140–240 px | 900 | unit in 40–56 px beside it |
| Feature text | 32–44 px | 600–700 | 2–5 words; list rows and plaque titles sit at 32–36 |
| Caption | ≥ 28 px | 500–600 | never smaller: unreadable in the catalogue |
| Brand | 30–36 px, caps, letter-spacing .12em | 600–700 | top corner, quiet colour |

7. **Thumbnail test**: at 240 px wide, recognize the product first. On an infographic the name and the decisive fact must also read, including its unit or qualifier. A 28 px caption becomes only 5.6 px at that size: reserve captions for secondary detail. Shorten or move anything important that vanishes. Clean covers have no added type.
8. **Spacing**: display sans at ≥ 100 px likes letter-spacing −0.01…−0.03em; caps and small labels need +0.08…+0.14em. Line-height under 0.9 clips Cyrillic descenders (у, щ, р, д): check the render.
9. **Numbers**: non-breaking space between number and unit (`30&nbsp;шт`), decimal comma (`0,5&nbsp;мм`), the unit smaller and lighter than the number.

## Grotesques: pick by product

All ship a Cyrillic subset and a `wght` variable axis unless a weight list is given. `python <skill-dir>/scripts/fonts.py` prints the live catalog (`--all` for all 296 Cyrillic-capable Google families).

| Product | Display face (weights) | Character |
|---|---|---|
| **All products — default** | **Raleway** (100–900): display 800–900, text 500–600; headlines in lowercase | geometric sans with the signature w, clean Cyrillic; one family carries the whole card (`assets/examples/banana` is Raleway only, «спелые бананы») |
| Selective alternative | **Onest** (100–900) | modern Russian grotesque, very even Cyrillic — tech, minimal, poster cards |
| Food, FMCG, everyday goods | Golos Text (400–900), Manrope (200–800) | warm humanist grotesque, even Cyrillic |
| Tech, gadgets, electronics | **Manrope** (200–800), Geologica (100–900), Wix Madefor Display (400–800), Exo 2 (100–900), Play (400/700) | squarish curves, engineered feel |
| Beauty, fashion, cosmetics | **Raleway** (100–900), Jost (100–900), Playfair Display (400–900), Prata (400) | elegance, high contrast |
| Sport, auto, tools | **Oswald** (200–700), Russo One (400), Alumni Sans (100–900), Exo 2 (100–900) | condensed, heavy, loud |
| Kids, soft goods, pets | **Nunito** (200–1000), Rubik (300–900), Comfortaa (300–700), M PLUS Rounded 1c | rounded terminals, friendly |
| Loud promo, streetwear, sales | **Unbounded** (200–900), Days One (400), Dela Gothic One (400), Onest 900 | wide brutalist display; Unbounded is very wide — one giant word at most, not a full headline |
| Home, handmade, craft | **Lora** (400–700), PT Sans (400/700), Philosopher, Bitter (100–900) | warm, editorial |
| Universal / safe | **Montserrat** (100–900), Inter (100–900), Inter Tight (100–900) | geometric caps; neutral text |
| Condensed caps | Oswald, Sofia Sans Extra Condensed (100–900), Alumni Sans, PT Sans Narrow (400/700), Roboto Condensed (100–900) | the Cyrillic stand-ins for Bebas Neue |
| Themed display | Rubik Bubbles, Rubik Wet Paint, Rubik Glitch, Rubik Moonrocks, Press Start 2P | one loud line at most |
| Handwriting accents | Caveat (400–700), Bad Script (400), Neucha (400), Marck Script (400), Amatic SC (400/700) | notes, arrows, "hand-made" feel |
| Monospace specs | JetBrains Mono (100–800), Roboto Mono (100–700), PT Mono (400) | article numbers, sizes |

Text face: the display family's own 400–600 (Raleway 500/600 by default), or Onest 400–600 / Inter 400–600.

## Pairings that work (headline + text)

- **House default (all products): Raleway 900 + Raleway 500/600** (`assets/examples/banana`)
- Selective alternative: Onest 800 + Onest 500/600 (or Inter 500/600)
- Food, everyday: Golos Text 900 + Onest 500/600
- Tech: Manrope 800 + Inter 400/600
- Beauty: Raleway 900 (or Jost 800) + Raleway 500
- Russian modern: Onest 800 + Golos Text 500
- Marketplace universal: Montserrat 900 + Inter 400/600
- Loud poster: Unbounded 900 (one word) + Onest 500
- Kids: Nunito 900 + Nunito 600
- Premium: Playfair Display 700 + Inter 400
- Sport: Oswald 700 in caps + Roboto Condensed 500
- Home: Lora 700 + PT Sans 400

# Example cards

The cards show Russian marketplace copy. The descriptions below translate the labels into English. Use these visual studies for composition only. Verify product claims, nutrition values, category rules and artwork rights separately before uploading. Copy a folder into your workspace before rebuilding `card.src.html`; never overwrite the installed examples. For new work start with `../starter.html`.

`backpack`, `headphones`, `mug` and `desk` predate the info-layer contract. Their original sources are not clean-cover templates. To adapt one, group all added graphics under `data-layer="info"`, give `html[data-cover]` its own framing and background, and inspect the exported cover for canvas and image leftovers. `banana` and `sweatshirt` illustrate layering and effects, not a requirement to use them.

| Folder | Archetype | Shows |
|---|---|---|
| `backpack/` | Stage, dark | painted canvas stage with dots and a light beam, Onest headline with an accent word, hero product across two thirds of the card, lime plaque with a big number, liquid-glass plaque and three glass emoji pills (RefractGL) |
| `sweatshirt/` | Poster + liquid glass | SAINT sweatshirt on a model in front of a chrome-gradient Onest 900 headline; a glowing lime plaque “BLACK” centered above the word; a left column of varied plaques — lime “Relaxed fit ↗”, a liquid-glass numbered list card 01/02/03, a dark arch stat tile “4 details”; a two-line glass callout “WHITE COLLAR” with a leader line whose dot sits on the white collar; painted canvas backdrop (violet and lime glows, grid, the product drawn in), grain, nothing in the bottom band |
| `desk/` | Stage, light, tall product | built by a fresh agent from a seller's brief: cream stage with an arch, serif headline over three lines, plaque column beside the product, facts taken from the brief and the photo |
| `headphones/` | Stat panel, vivid | vivid painted canvas with a grid and a beam, Onest headline, big yellow stat beside the product, liquid-glass tag and chip, liquid-glass feature panel over the product's lower edge (the cable ends pass behind it and leave through the bottom edge), Apple emoji accents |
| `mug/` | Desk scene | photo background with a veil, Onest headline, icon cards in a column, product at half the card height, accent bar at the bottom |
| `banana/` | Stage, dark, food | amber “ripe” with a real tilt shift — crisp diagonal band, blurred ends — on a dark brush-stroke smear (`brush-stroke.png` used as a CSS mask, ragged dry-brush edges); lowercase Raleway 900 gradient headline “bananas” with a soft glow, the mirrored banana bunch **in front of the headline** with its stem over the last letter; no category pill; yellow accent plaque “Source of potassium” and white checklist card, both with a slight glow; compact liquid-glass stat card “≈90 kcal” (RefractGL, h 176); dark-green canvas stage (gradient, warm glow, vignette, dot grid, ground shadow, floor light in the lower-left corner), grain, nothing in the bottom band |

`sweatshirt/` also keeps `card.cover.png` — the same source built with `build.py card.src.html --cover`, a clean cover without the infographic layer for WB slot 1. The user's own references that define the style are in `../references/`. The plaque kit — 23 shapes with ready CSS — is `../plaques.png` (source `../plaques.src.html`). The optional text effects (tilt shift and sand dissolve) are shown on `../tilt-shift/card.png` and in `banana/`; the library is fetched live with `scripts/tst.py`.

## Credits for the photos

- `backpack/product.png` — cutout of "Wenger backpack.jpg" by Sir Tragedy, CC0, Wikimedia Commons, https://commons.wikimedia.org/wiki/File:Wenger_backpack.jpg
- `desk/product.png` — cutout of "Child's Desk MET 129758.jpg", CC0 (The Metropolitan Museum of Art, Open Access), https://commons.wikimedia.org/wiki/File:Child%27s_Desk_MET_129758.jpg
- `headphones/product.png` — cutout of "Black brown headphones wired.jpg" by Marcus-richardson, CC BY 4.0, Wikimedia Commons, https://commons.wikimedia.org/wiki/File:Black_brown_headphones_wired.jpg
- `mug/product.png` — cutout of "Mug MET DP232140.jpg", Rookwood Pottery Company, CC0 (The Metropolitan Museum of Art, Open Access), https://commons.wikimedia.org/wiki/File:Mug_MET_DP232140.jpg
- `mug/bg.jpg` — "Weatherworn top of wooden table.jpg" by W.carter, CC0, Wikimedia Commons, https://commons.wikimedia.org/wiki/File:Weatherworn_top_of_wooden_table.jpg
- `sweatshirt/model.png`, `sweatshirt/flat.png` — model photo and flat view of the sweatshirt, `sweatshirt/logo.svg` — SAINT logo: all supplied by the user (cutouts by the user)
- `banana/product.png` — cutout of "Free bunch banana white background", CC0 1.0, Rawpixel (via Openverse), https://www.rawpixel.com/image/5902390/photo-image-public-domain-plant-fruit
- `../brush-stroke.png` (used by `banana/`) — procedural dry-brush mask generated for this skill, CC0

Fonts: Golos Text, Onest, Inter, Playfair Display (SIL Open Font License, served by Google Fonts). Icons: Lucide (ISC), Tabler (MIT), Phosphor (MIT), Fluent Emoji (MIT, via Iconify). Emoji artwork: Apple. Liquid glass: RefractGL 1.4.0 by cadmium228, MIT — vendored in `../vendor/refractgl/`. Text effects: tilt-shift-text / sand-text by cadmium228, MIT — fetched live with `scripts/tst.py`.

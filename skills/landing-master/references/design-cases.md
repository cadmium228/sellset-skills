# Design cases: what award-level landings do (and AI slop does not)

Research base for the anti-slop layer: 16 sites curated by Godly.design (`godly.design/websites/`) and Lapa Ninja (`lapa.ninja/category/business/`), inspected live at 1440×900 on 2026-12-20 (screenshots + computed fonts, colours, radii, media and structure), plus four articles on AI design slop:

- Habr — "AI sites look like AI sites — let's try to fix this": https://habr.com/ru/articles/1004960/
- Developers Digest / Adrian Krebs — "AI Design Slop and How to Spot It": https://www.developersdigest.tech/blog/ai-design-slop-and-how-to-spot-it
- dev.to / James Anderson — "The Purple Gradient Problem": https://dev.to/james_anderson_h/the-purple-gradient-problem-why-ai-ui-all-looks-alike-and-how-to-fix-it-3j65
- Technium / Andrey Ivashev — "Neural-network website design without neural slop": https://technium.ru/blog/tutorial/dizajn-sajta-nejrosetyu-bez-nejroslopa/

The rulebook distilled from these sources lives in `anti-template.md`; the required pre-code decisions live in `design-contract.md`. This file is the evidence and the well of moves to steal.

## 1. Why slop happens

Slop is not a bug; it is the statistical average. A model asked for "modern and beautiful" picks the most probable pattern in its training data: Inter, violet-blue gradient, centered hero with a pill above it, three identical cards, every section fading up. Adrian Krebs audited 1,590 Show HN landing pages deterministically: 22% carried 4+ slop patterns, 32% carried 2–3, 46% were clean — the pages were not broken, just interchangeable. "Taste" is the decisions the model does not make unless someone makes them.

Three practical consequences for an agent:

1. **A ban list alone fails.** Ban purple and the model picks cream + terracotta (already an Anthropic-skill default tell) or black + acid green. The fix is a recorded decision for *this* business, not a different default.
2. **The tell is a constellation, not one feature.** One pill or one serif is nothing; four together (Inter + lavender gradient + centered hero + three icon cards) are a confession.
3. **The cure is a contract plus eyes.** Write explicit decisions before code (`design-contract.md`), then actually look at the rendered result and compare it with the contract and references — at least two rounds. Habr's pipeline adds a screenshot loop for exactly this reason; the model has no eyes unless the workflow gives it some.

Tension between the articles — resolve it this way: Habr recommends gradients, layered shadows and two fonts to escape flatness; Krebs and dev.to ban gradients, glows, colored shadows and glass. Do not trade one slop for another. Prefer matte surfaces, hairlines and strong composition; allow **one** authored gradient/texture/depth moment per page if the subject earns it (a media scrim, a product spotlight, a dot/stripe texture), never a gradient system on every component.

## 2. The 16 cases, stripped to what transfers

| Site | Category | One ownable idea | Palette (sampled) | Type pairing | Layout / motion / asset | Steal this |
|---|---|---|---|---|---|---|
| **Minifundi** (minifundi.coffee) | Coffee roaster, Toulouse | Editorial product photography of coffee and equipment; packaging itself is the colour event | Cool grey `#efefef`, white, ink `#222620`, signal red `#dc0909` | Overused Grotesk + HEX Franklin (2 custom grotesques) | Oversized photo tiles "Nos cafés / Nos équipements", flat product grid with magenta bags, sharp 2 px UI, 3 videos | Let the product/packaging supply colour; sharp radii + flat cards; photo-first compositions |
| **Mùn Rooftop** (munrooftoprome.com) | Rooftop cocktail bar, Rome | Night-sky navy + cream editorial poster with a custom display face | Navy `#222944`, cream `#f2f0dd`, sage `#92aba0` | Qualettee display (97 px, uppercase) + Forma DJR Text | Centered poster hero with real photography, 7.5 px uppercase buttons, 30 px cards, full-bleed place shots | Two-colour atmosphere; one display face doing the shouting; compact uppercase labels only on controls |
| **Huts** (huts.com) | Country homes, architecture | Warm illustrated "future home" world: drawings + photography, calm cream field | Cream `#faf7ed`, paper `#fffdf6`, brown `#664a42`, forest green `#0c310a` | HW Cigars serif display + ABC Walter Neue | Big serif statement, pill buttons, illustrative home cards, glass only on small floating pills | Serif display + quiet sans; illustration as a system; colour-block chapter in deep forest |
| **Make Good** (mk.gd) | Sustainable shoes | Product as poster: bold athletic wordmark + cut-out shoe photography on collage graphics | Off-white `#fffef7`, black `#030303`, lilac collage artwork | Athletics (900) + Editorial New serif | Full-bleed campaign hero, giant lilac graphic shapes, pill buttons, honest material callouts | A bold single graphic language; product cutouts at large scale; black/white + one artwork colour |
| **JANET & JANET** (janetandjanet.com) | Italian fashion | Fashion-editorial giant type over full-bleed campaign photo | White, black, cool grey `#f4f4f4`, electric blue `#1863dc` | Monument Grotesk + Times New Roman (deliberate system serif) | Huge marquee-like "Collection / New Collection" cropped by viewport; 8 px UI radius; sparse nav | Let a line of type run beyond the viewport; minimal chrome; fashion photo does the work |
| **Human Interest** (humaninterest.co.nz) | Copywriter | The page *is* the typography: 226 px name over a B&W portrait, one family, zero colour | Black + white only | Overused Grotesk 600 at 226 px | Full-bleed monochrome photo, monumental wordmark, small-caps service list, enormous whitespace | One family can work when scale and crop are extreme; monochrome + a real portrait; no decoration |
| **IVERSON** (iverson.inc) | Digital product agency | Cinematic dark reel: black stage, moving media, giant white words over video | `#060606`, light grey `#bbBCC4`, white | Senes + Die Grotesk B + Roboto Mono labels | 13 videos, 9 canvases, full-screen intro, giant "category" word over photo tiles, 2 px sharp UI | Dark stage as a deliberate brand choice; work shown as motion; mono for data labels |
| **United Carriers** (unitedcarriers.com) | Freight / logistics | Logistics as data-viz world: route map, globe, mono labels, giant uppercase headline | White, `#111111`, `#f4f4f4`, blue/red route accents | BT Steinhart + BT Steinhart Mono | "EVERY LEG OF THE JOURNEY" 80 px; globe/route canvas; 5 px cards + 90 px pills; image-heavy sections | Turn the business's core object (routes/map) into the hero visual; mono + heavy display contrast |
| **LocalCan** (localcan.com) | Developer tool | Calm documentation-like landing with a mono headline and a real product UI in a browser frame | Pale warm grey, ink, forest `#2b5a43`, signal green `#4ab35a` | Cascadia Mono display 50 px / 350 + Inter body | Numbered steps 01/02, product screenshots in a framed panel, command chip, 8–12 px radii | Mono display + sans body; show the real product instead of abstract cards; a framed UI panel as hero object |
| **Deck** (deck.co) | AI agents / APIs | Huge plain grotesque statement (`137 px`) on near-black, restraint everywhere else | `#0d100f`, `#f6f6f6`, `#d0d0d0`, blue `#2167e8`, cream `#fdfac3` | Plain display 500 + system sans | Left-aligned giant statement, dark logo wall, rare bright accents, tiny 2–6 px radii | Scale contrast (137 px H1 vs 13 px meta); dark but matte; one bright accent used sparingly |
| **Rerun** (rerun.io) | Robotics infrastructure | Technical black stage + one physical hero object (robot arm) + prismatic light beam | `#000`, `#fff`, `#999`, red `#d72f21`, mint `#86d9a6` | Geist + Geist Mono | Split hero: copy left, 3D arm/light visual right; mono metadata; 12/24 px radii; video proof | Make the hardware/3D object the hero; mono labels; green/red only for state/accents |
| **Vessa** (vessa.design) | Brand-guideline SaaS | Animated brand boards as product proof, electric blue chapter on cool grey | Cool grey `#eef0f3`, ink `#101216`, electric blue `#1f2de6` | Switzer (one modern grotesque) | Centered 56 px H1, blue full-bleed product showcase, interactive board previews, 8 px buttons | A bold colour chapter; show the product doing its job; one family with strong weight/scale contrast |
| **Pryzm** (pryzm.design) | Visual studio for designers | Black gallery of generated backgrounds — the output is the interface | Black/white/grey chrome + colourful artwork tiles | Poppins display + Inter body + Geist Mono labels | Dense image mosaic as hero/feature, dark studio UI, 14 px controls | Let the generated work provide colour; chrome stays monochrome |
| **Spade** (spade.com) | Finance data & AI | Pale green-white paper, deep ink-green and an engraving-style illustration of a card stack | `#f4faed`, `#090f05`, `#b2eb76`, `#3f7308` | polar + naNSuperX display 84 px + polarMono | Centered 84 px H1 over line-art illustration, hairline data tables, sharp 2–6 px radii, zero gradients/glass | Custom technical illustration instead of stock photos; ink + one acidic accent on pale field |
| **Teak** (teak.io) | Game retention SaaS | Playful product UI fragments + highlighter-yellow word in a serif-ish display | `#f8faf7`, `#000`, blue `#0000ee`, plum `#2a0f14`, grey `#766e70` | ABC Solar Display 65 px + Haffer + Haffer Mono | Left 65 px headline, scattered product UI cards with vivid illustrations, highlighted keyword, 18 px cards | One highlighted phrase + real UI fragments; a warm/odd accent (plum) instead of default blue |
| **Cofounder** (cofounder.co) | AI company builder | A rendered 3D world (garden/farm with robots) as hero, real dashboard screenshots below | Warm grey `#f5f5f2`, white, ink `#171717`, greens `#708d38`/`#93b83f` | neoris 46 px + sans | Full-bleed 3D scene with copy on the left, product screenshots in frames, 33 sections of real content | One rendered world as the opening; real UI screenshots as proof; 2.5–8 px UI radii |

Sample sites are re-checked on each research pass; treat the mechanics as inspiration, not as a layout to clone.

## 3. What the good ones have in common

1. **One ownable idea per page.** A giant wordmark over a portrait, a route map, a rendered farm, an engraving, a framed product UI, an animated brand board. It is recognisable in a 200 px thumbnail. Slop has no such moment.
2. **Palette taken from the subject, not from a UI kit.** 3–5 colours: field, surface, ink, one accent (sometimes a second state colour). Off-whites, deep greens, navy + cream, pale sage + dark ink, electric blue on cool grey — no lavender-by-default. In the 16 samples, none leads with a purple-blue gradient.
3. **A type voice, not a default.** Custom or non-default display faces at 46–226 px: serif (Huts, Make Good, Human Interest), mono as display (LocalCan), wide or tight grotesques (Deck, Spade, Teak), fashion grotesque (JANET). Several use two faces; the one-family cases push scale, crop and monochrome to an extreme — they never look like a normal 32 px/17 px Inter page.
4. **A composition, not a stack of sections.** Editorial split, full-bleed poster, giant type cropped by the viewport, framed UI panel, ledger table, image mosaic, colour-block chapter. Cards appear only where something is genuinely a unit (product SKU, article, plan) — never as a generic three-icon explanation row.
5. **Real subject matter as media.** Product photos, 3D renders, custom illustration, actual UI screenshots, video loops, data visualisations. Every case shows the thing it sells. Stock handshakes, abstract blobs and placeholder images are absent.
6. **Matte surfaces and a small radius system.** Radii are either sharp (2–8 px, most product/SaaS cases) or a deliberate pill (Huts 104 px, United 90 px), rarely a uniform 16 px on everything. Borders are hairlines; shadows are rare. Glass appears only on small floating controls (Huts, Human Interest nav), not on every card.
7. **Colour blocks and chapters.** A full-bleed deep green field (Huts), electric blue section (Vessa), black data chapter (Rerun), deep navy poster (Mùn) — the page changes temperature at section boundaries instead of repeating white cards.
8. **Motion serves a scene.** A reel, an animated board, a marquee line cropped by the viewport, a 3D object; not "every section fades up 20 px". Reduced motion is respected.
9. **Copy is short, specific and unafraid.** "Agents that connect where APIs don't", "Backgrounds nobody else has, in seconds", "The retention engine", "EVERY LEG OF THE JOURNEY", "Human Interest", "Public URLs for developers, designers and agents". No "unlock the potential of your business".
10. **Chrome recedes.** Navigation is sparse, labels are tiny or absent, one CTA at most; the work, product or typography dominates. Dense SaaS pages stay dense with real UI, not padding.

## 4. Composition primitives (pick one as the page's signature, repeat it 3+ times)

These are layout moves seen in the cases. A page should commit to one primitive and vary its sections *within* that language, not alternate unrelated templates. ASCII is a wireframe, not a covenant.

**P1 · Editorial split** (Make Good, Rerun, LocalCan)
```text
┌──────────────────────────┬──────────────────────────┐
│ kicker / 01              │                          │
│ H1 huge, 3–4 lines       │   real photo / product   │
│ 1–2 line sub             │   cutout / UI frame      │
│ [CTA]  [quiet link]      │   caption + index        │
└──────────────────────────┴──────────────────────────┘
```
Use for Pulse and Vitrine. Asymmetric 55/45 or 60/40; the media bleeds to one edge; a caption or vertical index sits on the seam.

**P2 · Poster type over full-bleed media** (Human Interest, JANET, Mùn)
```text
┌─────────────────────────────────────────────────────┐
│ NAV                                                 │
│   GIANT  WORDMARK  OR  HEADLINE  (may bleed edge)   │
│   [full-bleed portrait / place / product photo]     │
│ meta lower left                         CTA lower   │
└─────────────────────────────────────────────────────┘
```
Use for editorial openings and Contour's giant statements. Type must be the image's subject; verify contrast over the actual frame.

**P3 · Product-in-frame** (LocalCan, Cofounder, Vessa)
```text
┌─────────────────────────────────────────────────────┐
│ H1 left, short sub, CTA                              │
│   ┌──────────── browser / app / device frame ──────┐│
│   │ real UI screenshot — the product doing the job ││
│   └────────────────────────────────────────────────┘│
│ 3 short facts, hairline separated                     │
└─────────────────────────────────────────────────────┘
```
For SaaS/tools and for Pulse's "how it works". Screenshot must be real (built UI), not a fake dashboard.

**P4 · Ledger / hairline table** (Spade, United, Minifundi lists)
```text
HEADING
─────────────────────────────────────────────────────
01  Service name        What you get              from $35  →
─────────────────────────────────────────────────────
02  Service name        What you get              from $50  →
─────────────────────────────────────────────────────
```
Rows on a single field with hairlines, aligned columns, tabular numerals. Replaces the 3-column service-card grid in Pulse; also works for pricing, specs and FAQ.

**P5 · Colour block chapter** (Huts, Vessa, Rerun)
A full-bleed section in the deep brand colour, one huge statement + one visual or one interactive control, then back to paper. One or two per page, never alternating stripes.

**P6 · Image mosaic** (Pryzm, Minifundi, Make Good)
A deliberate grid of 4–7 images at 2–3 different ratios with captions on a baseline; one image can break the grid edge. Works for Vitrine gallery and Contour work.

**P7 · Cropped marquee / ticker** (JANET, Teak)
One line of display type larger than the viewport, optionally drifting slowly; pauses for reduced motion. Use once as a chapter divider, not on every section.

**P8 · Sticky chapter rail** (editorial pages, long Contour pages)
A narrow left column keeps the section name/index while the right column scrolls case studies or steps. On mobile the rail becomes a top caption.

**P9 · Object study** (Make Good, Vitrine cutouts)
One product isolated at 2–3 scales/angles on a flat colour field with a small spec line; no card frame needed.

**P10 · Process as a timeline of artefacts** (Pulse/Pulse-like services)
A vertical or horizontal line with real deliverables (photos, docs, times) per step instead of three numbered circles.

**P11 · Split FAQ** (editorial/footer)
Sticky display heading on the left, plain `<details>` list on the right; no card around the accordion.

**P12 · Contact colour field** (all styles)
The closing CTA repeats the signature move (giant wordmark, cutout, type) on the deep/accent field; no new card template.

## 5. Type pairings that do not read as default

Use **Onest** for body/UI. Add **one** display face with a reason, self-hosted with its licence file (most Google Fonts families are OFL 1.1 — open the family's folder and confirm before shipping).

**Check script coverage before choosing.** Half of the "tasteful" display faces have no Cyrillic and drop to the system fallback mid-word on a Russian page. The table was verified on 2026-12-20 with `<skill-dir>/scripts/font_coverage.py` (subsets from the Google Fonts CSS API, axes from the fonts metadata endpoint); re-run it for the face you pick:

```bash
python "<skill-dir>/scripts/font_coverage.py" --require latin,cyrillic "Playfair Display" "Anton" "JetBrains Mono"
# exit 0 = every family has both scripts; 1 = a family lacks a required subset; 2 = request/usage error
```

A listed subset means the script's glyph range exists, not that every glyph of the real copy does — spot-check the rendered page for tofu at 320 px and 200 % zoom.

**Latin + Cyrillic** (brackets: variable weight range, other axes):

| Direction | Faces | Used by |
|---|---|---|
| Text & warm serif | Literata [200–900, opsz], Lora [400–700], Source Serif 4 [200–900, opsz], Alegreya [400–900], Merriweather [300–900, opsz, wdth], Bitter (slab) [100–900], Piazzolla [100–900, opsz], EB Garamond [400–800], Spectral, PT Serif, Gentium Plus | Pulse example (Literata) |
| High-contrast display serif | Playfair Display [400–900], Prata [400], Cormorant / Cormorant Garamond [300–700], Oranienbaum [400], Playfair Display SC | Vitrine (Playfair) and Contour (Cormorant Garamond) demos |
| Wide, heavy or condensed grotesque | Unbounded [200–900], Golos Text [400–900], Sofia Sans Extra Condensed [1–1000], Oswald [200–700], Tektur [400–900, wdth 75–100], Rubik [300–900], Dela Gothic One [400], Russo One, Days One, Jost [100–900], Commissioner, Geologica, Advent Pro [wdth 100–200], Wix Madefor Display [400–800], Tenor Sans [400] | — |
| Rounded & playful | Comfortaa [300–700], Nunito [200–1000], Shantell Sans, M PLUS Rounded 1c, Caveat (handwriting) [400–700], Neucha [400] | — |
| Pixel & retro display | Press Start 2P, Pixelify Sans [400–700], Handjet, Tiny5, Rubik Mono One, Rubik Glitch, Stalinist One | — |
| Mono / technical voice | JetBrains Mono [100–800], IBM Plex Mono, Source Code Pro [200–900], Martian Mono [100–800, wdth 75–112.5], Fira Code [300–700], Ubuntu Sans Mono [400–700], Overpass Mono, Anonymous Pro; Cascadia Mono (Microsoft, OFL, not on Google Fonts) | LocalCan, Rerun, United (class) |

**Latin only — never on a Cyrillic page:** Bodoni Moda, DM Serif Display, Fraunces, Newsreader, Cinzel, Marcellus, Italiana, Libre Caslon Display · Bricolage Grotesque, Syne, Archivo / Archivo Black, Anton, Bebas Neue, League Gothic, Host Grotesk, Schibsted Grotesk, Familjen Grotesk, Gabarito · Baloo 2, Quicksand, Varela Round, Lilita One, Chango, Permanent Marker, Bungee · Space Mono, Red Hat Mono, Azeret Mono, Chivo Mono, Spline Sans Mono, Reddit Mono. (The fictional SAINT capsule in `../SKILL.md` uses Bodoni Moda because its copy is English-only.) Hanken Grotesk and Fjalla One carry `cyrillic-ext` only — no plain Cyrillic.

Rules: two families maximum (display + Onest); display applies to H1, H2, giant lines, price or wordmark; body, buttons, nav and fields stay Onest; no third font; no Inter/Roboto/Space Grotesk/Instrument Serif/Geist/Geist Mono/Poppins/Montserrat/Open Sans/Lato as the default choice (the same list `template_gate.py` flags); no serif-italic accent word dropped into a sans headline; no all-caps headings unless the wordmark is the concept. The display face must contrast in *structure* (serif vs grotesque, width, x-height), not just weight.

Onest alone is a documented exception, allowed only when the brand legally owns only Onest: then push contrast to extremes (e.g. 200 vs 800, 56–226 px display, custom wordmark, uppercase display wall) and record the exception in `DESIGN.md`. Never ship Onest 600 at 36 px as the whole type system.

## 6. Palette recipes taken from the cases (starting points, not defaults)

Each palette is 4–6 roles: field, surface, ink, muted, accent (+ deep field). Measure every pair with `<skill-dir>/scripts/contrast.py`; numbers below are measured flat sRGB.

| Recipe | Field | Surface | Ink | Accent | Deep field | Use / notes |
|---|---|---|---|---|---|---|
| **Paper & signal red** (Minifundi) | `#f2f1ed` | `#ffffff` | `#222620` | `#dc0909` | — | Ink on field 13.60; white on accent 5.14; accent on field 4.55 (small text ok). Red only for small marks/prices/one button |
| **Cream & forest** (Huts) | `#faf7ed` | `#fffdf6` | `#664a42` | `#0c310a` | `#0c310a` | Ink on field 7.47; cream on forest 13.43. Brown as text ink, forest for chapters/CTA |
| **Navy & sage** (Mùn) | `#222944` | `#f2f0dd` | `#f2f0dd` | `#92aba0` | `#222944` | Cream on navy 12.45; sage on navy 5.83; navy on sage 5.83 |
| **Pale sage & acid lime** (Spade) | `#f4faed` | `#ffffff` | `#090f05` | `#b2eb76` | `#090f05` | Ink on field 18.25; lime on ink 13.90. Lime only on dark; never lime text on the pale field |
| **Cool grey & electric blue** (Vessa) | `#eef0f3` | `#ffffff` | `#101216` | `#1f2de6` | `#1f2de6` | Ink on field 16.42; blue on field 7.14; white on blue 8.15 |
| **Black, paper, red & mint** (Rerun) | `#0a0a0a` | `#f6f6f6` | `#f6f6f6` | `#d72f21` / `#86d9a6` | `#0a0a0a` | Paper on black 18.32; mint on black 11.77; red on black 4.07 (**graphics/large only**); white on red 4.86 |

Do not ship these as a new kit of six themes; derive the palette from the client's photos, signage, packaging or place, then verify it. Explicitly **not** allowed as unconsidered defaults: Tailwind `indigo-500/blue-600` (`#6366f1`, `#3b82f6`), any purple→blue/cyan gradient, cream + terracotta, black + acid green.

## 7. How to use a case without copying it

1. Pick **two** cases maximum per project whose *subject* or *mood* matches (not whose colours you like).
2. From each, write **three concrete mechanics** you take: e.g. "display serif on a 96 px left-aligned H1", "photo tiles with a thin caption baseline", "one deep-green chapter before the form". No "vibes like this".
3. Change at least two axes: own palette, own type pairing, own layout primitive, own assets, own copy. If your plan still needs the reference's logo, photos, text or exact grid, you are cloning — stop.
4. Record the steals in `DESIGN.md` §2. During visual QA, compare your render to those mechanics, not to the reference's brand.

## 8. Sources

- Research digest with sources — how galleries classify styles and what curators reward, conversion evidence, eighteen offer types, 2025–2026 trends, regulation: `best-practices.md`.

- Godly — best website inspiration: https://godly.design/websites/ (24 current picks at capture; 16 sites above inspected live)
- Lapa Ninja — Business websites: https://www.lapa.ninja/category/business/ (2,462 business sites indexed at capture)
- Inspected sites: minifundi.coffee, munrooftoprome.com, huts.com, mk.gd, janetandjanet.com, humaninterest.co.nz, iverson.inc, unitedcarriers.com, localcan.com, deck.co, rerun.io, vessa.design, pryzm.design, spade.com, teak.io, cofounder.co
- Habr, AI design slop (RU): https://habr.com/ru/articles/1004960/
- Developers Digest, AI design slop checklist: https://www.developersdigest.tech/blog/ai-design-slop-and-how-to-spot-it
- dev.to, The Purple Gradient Problem: https://dev.to/james_anderson_h/the-purple-gradient-problem-why-ai-ui-all-looks-alike-and-how-to-fix-it-3j65
- Technium, neural-network design without slop (RU): https://technium.ru/blog/tutorial/dizajn-sajta-nejrosetyu-bez-nejroslopa/

# Components: CSS that renders

Sizes are for a 1200×1600 card. `--accent`, `--accent-ink`, `--ink`, `--ink-soft`, `--paper`, `--radius`, `--pad`, `--font-head`, `--font-text` are the starter's tokens (`assets/starter.html`). The recipes are exercised by the example cards in `assets/examples/` and the plaque kit in `assets/plaques.src.html`.

## Asset tokens in the source HTML

| Write | Becomes |
|---|---|
| `<link data-embed href="https://fonts.googleapis.com/css2?...">` | inline `@font-face` with woff2 for only the subsets the card's text uses |
| `<link data-embed href="tilt-shift-text.css">` | any other stylesheet — a local `.css` next to the source or an https URL — inlined as `<style>`, its `url()` refs included |
| `<i data-icon="lucide:check" class="…"></i>` | an inline `<svg>` (class kept), 1em square by default, coloured by `currentColor` |
| `<i data-emoji="🔥" data-style="apple"></i>` | an `<img>` with a 160×160 PNG, 1em square by default: `style="font-size:120px"` sets its size |
| `<img src="product.png">` | the file next to the source HTML (or an https URL), inlined; images over 3200 px are downscaled |
| `background: url(bg.jpg)` or `-webkit-mask: url(brush-stroke.png)` in `<style>` or `style=""` | any relative file in CSS `url()` is inlined as a data URI |
| `<script data-embed src="refractgl.js"></script>` | the script source inlined into the HTML (local file next to the source, or https URL); copy `assets/vendor/refractgl/refractgl.js` next to the card first. The same works for any library, e.g. `tilt-shift-text.js` |

Helpers for the audit: `data-decor` on decorative text (skipped), `data-audit="overlay-ok"` on an element deliberately placed in an interface zone, `data-audit="overlap-ok"` on text layered over other text on purpose, `data-audit="skip"` on an image that is upscaled on purpose.

## Icons and emoji

- One icon set per card, one stroke weight. Beyond Lucide (`lucide`, 2,200 icons) the catalogue has 30+ recommended sets: `tabler` (7,000+, `*-filled` twins), `ph` Phosphor (9,000+, `-bold` / `-fill` / `-duotone` / `-light` twins), `solar` (10,000+, `-bold` / `-linear` / `-duotone`; CC BY), `hugeicons`, `iconoir`, `mynaui`, `mingcute`, `iconamoon`, `clarity`, `tdesign`, `ix`, `uil`, `bi`, `ion`, `octicon`, `fa7-solid`, `streamline-flex`, `glyphs`, `eva`, `basil`, `material-symbols`, `mdi`, `fluent`, `ri`, `carbon`, `heroicons`, `gravity-ui`, `icon-park-outline`; colour and 3D: `fluent-color`, `fluent-emoji`, `noto`, `twemoji`, `openmoji`, `icon-park-solid`, `icon-park-twotone`, `flat-color-icons`, `streamline-color`. `python <skill-dir>/scripts/icons.py sets` prints the live list with licences — CC BY sets (solar, iconamoon, streamline, fa7-solid, basil) need a credit line.
- Find the real name first: `python <skill-dir>/scripts/icons.py search lock tree drawer` — several stems in one call, a guessed name fails the build. `icons.py search feather zip --sets tabler,ph` narrows to chosen sets, `--color` searches the colour sets, `icons.py preview tabler:brush ph:feather --out icons.png` shows candidates before they go on the card.
- Lucide is the smallest of the good line sets and has no tree, wood, zipper or hoodie: when a stem is missing, search `--sets tabler,ph,solar,hugeicons,mdi` and move the whole card to that set instead of mixing two (`assets/examples/sweatshirt` uses Phosphor throughout).
- A name match is not a meaning match: `zip` is a .zip archive, `feather` is a quill, not fur. Render candidates with `icons.py preview ph:star-four-fill ph:needle-fill --out icons.png` and look at the glyphs before they go on the card; if no icon truly fits the meaning, drop the icon (or use an emoji) rather than putting a wrong one.
- 3D objects (shiny cursors, stars, shapes, 3D emoji): Fluent 3D emoji in Iconify (`icons.py search cursor --color --sets fluent-emoji`, also `noto`, `emojione`) or PNG renders from 3dicons.co (CC0, free for personal and commercial use, no attribution). Save the file next to the card, place it like an emoji (`<img src="star3d.png" style="width:180px; filter: drop-shadow(0 18px 24px rgba(0,0,0,.45))">`), 1–2 per card, and check the licence on the pack page.
- Size: 56–72 px inside chips and cards, 96–128 px on icon cards. Colour comes from CSS: accent on white, white on accent.
- For an icon that represents a feature, prefer a verified SVG from one family. The legacy `data-emoji` token is supported for existing files, not a default for new work. A cached asset is not proof of commercial rights: verify the licence and credit requirements before reusing any artwork. Drop uncertain decoration.

## The product

```css
/* cutout PNG in a fixed box: any aspect ratio fits, the shadow follows the silhouette */
.hero { position: absolute; left: 100px; top: 660px; width: 1000px; height: 700px; object-fit: contain;
        filter: drop-shadow(0 50px 54px rgba(12, 22, 40, .38)); }
/* soft ground shadow where it stands (behind the hero) */
.ground { position: absolute; left: 250px; top: 1270px; width: 700px; height: 90px; border-radius: 50%;
          background: radial-gradient(closest-side, rgba(0, 0, 0, .42), rgba(0, 0, 0, 0)); filter: blur(8px); }
/* a photo with a white background on a light card, without a cutout */
.hero-blend { mix-blend-mode: multiply; }
/* podium */
.podium { position: absolute; left: 160px; top: 900px; width: 880px; height: 480px; border-radius: 64px;
          background: linear-gradient(180deg, #2c313a, #15181d);
          box-shadow: inset 0 2px 0 rgba(255, 255, 255, .14), 0 60px 80px rgba(0, 0, 0, .45); }
/* glossy floor reflection */
.reflect { -webkit-box-reflect: below -30px linear-gradient(transparent 68%, rgba(0, 0, 0, .28)); }
```

The product is the largest element and stays uncovered: text goes beside it or into its empty areas. No hue-rotate or strong contrast filters, the colours must stay true.

**Product over the headline (poster layering)**: a giant display word sits behind the hero and the product crosses it. Put `.headline` before the hero in the DOM (the hero paints above it), size the word to span the content width (200–290 px, Unbounded 900 or Onest 900 caps, `white-space: nowrap`), let the hero cover the lower part of one or two middle letters — the upper half of every letter stays visible and the word still reads at thumbnail size. Keep the headline ink below the top 16% heart zone (or its right end out of it). A big flat plaque with one word (colour, model, size: «ЧЁРНЫЙ») goes above the headline, centered over the word and straight — no tilt, no backing tag; facts live in the side column of glass cards. A short callout for a product detail (collar, logo, pocket) sits in the free zone beside the product, not on top of the print: a dot on the detail, a thin line to a small two-line label (glass or outline, 28–32 px caps) (`assets/examples/sweatshirt`).

The same layering fixes a Stage card whose hero would otherwise sit low in a corner: raise the hero so its stem or top edge crosses the last letter of the headline and the hero **paints above the word** — the headline goes first in the DOM and the hero after it (or the hero gets a higher `z-index`), so the bunch covers the letters and never the word over the bunch (`assets/examples/banana`: the bunch lifted to y 350, 39 % of «ы» behind the stem, the word still reads at 240 px). When the natural cutout has its narrow end on the wrong side, mirror it with `transform: scaleX(-1)` (and the same flip in the canvas draw: `g.translate(r.right, r.top); g.scale(-1, 1); g.drawImage(hero, 0, 0, r.width, r.height)`). Mirror only a symmetric product with no text or logo — packaging with print, labels or fasteners is never flipped.

**Size the visible item, not its CSS box.** For a close-trimmed cutout with width `w` and height `h` in a `W × H` contain box, the rendered scale is `min(W/w, H/h)`. Multiply that by the visible bounds from `imginfo.py` (which can be smaller than the file). A 2:1 item in a box 820 px wide cannot appear taller than 410 px. Widen the box instead of increasing its height. Measure a set as one silhouette and check every piece against the original.

- In `assets/starter.html`, choose `data-layout="stage"` for most items, `wide` for a horizontal silhouette with copy above it, `split` for a narrow item beside a short facts column. Use 55–75% of the height for a tall item or roughly 80–94% of the width for a wide one as starting points, not requirements. Check the visual center at 240 px. Adjust `--hero-x` and `--hero-y` in pixels if transparent padding or a thin strap shifts the perceived balance. Inspect the new edges. A crop cannot restore a missing plug or handle.
- For an HTML/canvas combination, draw the image into the actual contained rectangle including the offsets, not the stretched element bounds. A larger resampled file is not extra sensor detail. If it looks soft, reduce display size or request a sharper shot.

### Clean cover

`build.py --cover` sets `html[data-cover]` in the standalone HTML and hides `[data-layer="info"]`. Keep the product outside those wrappers. Hide all added badges, labels, separate logos, canvases with painted type, decorative backgrounds, leader lines and their shadows. Check CSS pseudo-elements too. `--cover` **does not** recompose an arbitrary source by itself. The starter switches to a centered 90% contain box and white background. Adjust `--cover-bg`, `--cover-x` and `--cover-y` independently. On a custom card, add equivalent cover CSS or use a separate photo-only source. A flat image with text baked in needs the original photo.

For a square, change the source dimensions to 1200×1200 and pass `--size square`. `--out-size square` on 3:4 stretches the product. For Fresh use a real shot of the product in its packaging. For a photo-only source remove unneeded font links, info markup and effects so there are no unnecessary downloads.

### A clean cutout out of a messy photo

`cutout.py` is a one-shot tool, not a project: two runs and a look, then move on. The default model isnet is the best on clean studio shots and can fail on clutter (it may punch a hole where the product is solid); another model often wins on the same photo.

1. `python <skill-dir>/scripts/cutout.py photo.jpg -o cards/<slug>/product.png --check`, open `product.check.jpg`. It shows the cutout on dark, magenta and white at card size: judge it at that size, not zoomed.
2. What the sheet shows → the next move:

| On the check sheet | Run |
|---|---|
| wrong silhouette, debris everywhere, a hole where the product is solid | `--model all` renders isnet, u2net, silueta, u2netp on one sheet → pick the best by eye → rerun with `--model <name> --check` |
| a hole the product does not have | `--fill-holes` (fills what the model punched out inside the outline) |
| bits of the scene around the product: straw, leaves, a neighbour object | `--crop x0,y0,x1,y1` around the product; separate small parts are dropped anyway (`--min-part 0.02`) |
| a light halo or fringe around the edges | `--erode 2` (never more than 3) |
| large parts missing, or every model is messy | stop cutting: frame the original photo uncut (rounded photo card, caption below), or ask the user for a cleaner shot on a plain background |

3. A light fringe usually stands out **more on a dark background**. Compare dark and light, then recheck at the final size on the intended stage. Keep real holes (handles, straps) and small kit parts. Prefer the original photo or another shot to hiding defects by painting over pixels.
4. A flaw that is invisible in the check sheet at card size does not matter. Do not write repair scripts, do not zoom-hunt in the mask; if two runs with different settings did not fix it, it is a framed-photo card or a question to the user. Say in the report which way you went.

## Backgrounds

```css
.bg-tint  { background: linear-gradient(180deg, #e9f2f8 0%, #cfe0ec 70%, #b9cfe0 100%); }            /* wall and floor */
.bg-dark  { background: radial-gradient(120% 80% at 22% 0%, #2b2b30 0%, #141416 58%, #0a0a0b 100%); } /* dark stage */
.bg-vivid { background: linear-gradient(160deg, #1f6bff 0%, #0a3fd6 100%); }                         /* vivid gradient */
.bg-light::before { content: ""; position: absolute; inset: 0;                                     /* highlight behind the product */
                    background: radial-gradient(50% 40% at 70% 45%, rgba(255, 255, 255, .75), rgba(255, 255, 255, 0) 70%); }
.dots::before { content: ""; position: absolute; inset: 0; background-size: 28px 28px;
                background-image: radial-gradient(rgba(255, 255, 255, .14) 1.5px, transparent 1.5px); }
.grid::before { content: ""; position: absolute; inset: 0; background-size: 90px 90px;
                background-image: linear-gradient(rgba(255, 255, 255, .07) 1px, transparent 1px),
                                  linear-gradient(90deg, rgba(255, 255, 255, .07) 1px, transparent 1px); }
.sheen::before { content: ""; position: absolute; inset: 0;
                 background: linear-gradient(115deg, transparent 42%, rgba(255, 255, 255, .07) 50%, transparent 58%); }
.noise::after { content: ""; position: absolute; inset: 0; opacity: .07; mix-blend-mode: overlay;
                background: url("data:image/svg+xml;utf8,<svg xmlns='http://www.w3.org/2000/svg' width='300' height='300'><filter id='n'><feTurbulence type='fractalNoise' baseFrequency='.9' numOctaves='2' stitchTiles='stitch'/></filter><rect width='100%' height='100%' filter='url(%23n)'/></svg>"); }
/* photo background: full bleed, the text stays legible through a veil */
.bg { position: absolute; inset: 0; width: 100%; height: 100%; object-fit: cover; }
.veil { position: absolute; inset: 0;
        background: linear-gradient(90deg, rgba(255, 255, 255, .92) 0%, rgba(255, 255, 255, .55) 45%, rgba(255, 255, 255, 0) 75%); }
```

Photo backgrounds: the user's photo first; otherwise `bg.py search "<2–3 words>"`, look at `sheet.jpg`, `bg.py get <n>`. When the sheet has nothing usable, stay with a gradient: a clean gradient beats a wrong photo. Blur the photo (`filter: blur(6px); transform: scale(1.04)`) when it competes with the product.

**Backgrounds without props**: the default stage is a clean gradient + one soft radial glow behind the product + one subtle texture (dots, grid, grain). An arch, a light beam, a ribbon or a podium behind the hero reads as a template unless it does a job (a podium grounds a standing product, a niche frames a hero) — an arch under a banana or a diagonal beam across the card is exactly what makes a background look random. A light headline glow and a soft product shadow give more depth than props. When the hero fills the right side and the lower-left corner stays empty, fill it with **light, not elements**: a lime or warm radial floor glow in the corner, a wider floor bounce ellipse under the hero and the ground shadow reaching left, on top of the dot grid (`assets/examples/banana`) — facts and tiles never move down there, below y ≈ 1290 is the bottom band.

## Text

```css
.headline { font: 900 118px/.98 var(--font-head); letter-spacing: -.02em; }
.headline .accent { color: var(--accent); }                       /* two-colour headline, ref 01 */
.hl-grad { background: linear-gradient(#ffffff, #c9d3e2); -webkit-background-clip: text; background-clip: text; color: transparent; } /* ref 03 */
.hl-mark { padding: 0 .08em; background: linear-gradient(transparent 58%, var(--accent) 58%, var(--accent) 92%, transparent 92%); } /* marker */
.lead { font: 600 50px/1.2 var(--font-text); color: var(--ink-soft); }
.stat { font: 900 200px/1 var(--font-head); }
.stat small { margin-left: 12px; font: 800 52px/1 var(--font-head); }
```

### Text fills: gradient, chrome, gloss

A headline can take a gradient, a brushed texture and a gloss streak through `background-clip: text`. Keep the fill light-to-dark top to bottom, apply it to a whole headline or one word, and check contrast by eye — the audit counts these lines as unverified.

```css
/* silver chrome: brushed lines + diagonal gloss + vertical gradient (assets/examples/sweatshirt) */
.hl-chrome { color: transparent; background-clip: text; -webkit-background-clip: text;
  background-image:
    linear-gradient(104deg, rgba(255,255,255,0) 36%, rgba(255,255,255,.80) 46%, rgba(255,255,255,0) 56%),
    repeating-linear-gradient(180deg, rgba(255,255,255,.10) 0 2px, rgba(8,12,22,.08) 2px 4px),
    linear-gradient(180deg, #ffffff 0%, #e7ecf4 32%, #98a3b6 52%, #f2f5fa 66%, #8490a5 100%); }
/* hot red with texture: the look of painted pack covers */
.hl-hot { color: transparent; background-clip: text; -webkit-background-clip: text;
  background-image:
    linear-gradient(100deg, rgba(255,255,255,0) 40%, rgba(255,255,255,.55) 48%, rgba(255,255,255,0) 56%),
    repeating-linear-gradient(0deg, rgba(255,255,255,.10) 0 2px, rgba(60,0,0,.10) 2px 4px),
    linear-gradient(180deg, #ffd2c4 0%, #ff5a3c 28%, #d5162c 56%, #7a0416 100%); }
```


### Text effects (optional): tilt shift and sand dissolve

[cadmium228/tilt-shift-text](https://github.com/cadmium228/tilt-shift-text) (MIT) ships two heading effects: **tilt shift** — one band of a word stays sharp, the rest falls into directional blur with a coloured halo, real HTML text — and **sand** — letters dissolve into grain with a wind-blown dust cloud, drawn on canvas while the DOM text stays for screen readers. Both work offline once inlined. **The repository is alive — do not rely on a cached copy: run `python <skill-dir>/scripts/tst.py --dest cards/<slug>` first. It lists the repo, downloads every effect (`*.css`, `*.js`) and `LICENSE` next to the card and prints the current README — file names, attributes and the JS API change between updates; the README is the source of truth.** Demo board: `assets/tilt-shift/card.png`; a card with tilt shift: `assets/examples/banana`.

#### Tilt shift

```html
<link data-embed href="tilt-shift-text.css">          <!-- in <head>: build.py inlines the file -->
<h1 class="tst-title" data-tst data-tst-angle="9" data-tst-focus="50" data-tst-width="0.18"
    data-tst-falloff="0.34" data-tst-blur="0.055" data-tst-stretch="1.32" data-tst-layers="8" data-tst-halo="#ff7a1a">спелые</h1>
<script data-embed src="tilt-shift-text.js"></script> <!-- before </body> -->
```
```css
.tst-title { width: max-content; font: 900 104px/1 var(--font); color: #ffe14d; }
```

Attributes (defaults; the fetched README wins): `data-tst` turns the effect on; `angle` 15° (positive — down to the right), `focus` 56 % (where the sharp band sits along the blur axis, 50 = centre), `width` 0.1 em (half-thickness of the sharp band), `falloff` 0.5 em (sharp edge → full blur), `blur` 0.062 em (max blur sigma), `stretch` 1.25 (smear along the axis), `curve` 1.1, `layers` 12, `halo` (colour the blur drifts to), `ink` (sharp text colour, default = `color`). JS: `TiltShiftText.get(el).update({…})`, `.setText()`, `.refresh()`, `.destroy()`.

**Presets** (they live in the repo's demo page `index.html`: `tst.py` prints them and caches the page): Soft («Мягкий») — `angle 11, focus 51, width 0.14, falloff 0.70, blur 0.042, stretch 1.35`; Reference («Референс») — `15.5 / 57 / 0.10 / 0.50 / 0.062 / 1.25`; Film («Плёнка») — `22 / 58 / 0.07 / 0.46 / 0.078 / 1.45`. They are starting points: for a card, tune the band so the word keeps a crisp core and blurs only at the edges (`assets/examples/banana` uses `9 / 50 / 0.18 / 0.34 / 0.055 / 1.32`). Add `data-tst-layers="8"` for build speed.

Marketplace-safe recipe (`assets/tilt-shift/card.png`, `assets/examples/banana`):
- **Box hugs the word**: `width: max-content` or `display: inline-block`. The band is measured from the box centre; in a full-width block the focus slides right off the text.
- **Solid `color` only**: not with gradient or chrome fills through `background-clip: text` — the ink comes from `color`. Pick a contrasting `halo` (the accent, or a second brand colour) and keep the sharp band over the readable part of the word.
- **Crisp band, blur only at the edges**: tilt shift is a plane of focus, not a haze. Keep a real sharp band across the word (`width` 0.16–0.22 em) and let the blur happen outside it: short `falloff` 0.25–0.35 em, `blur` 0.05–0.06 em, `stretch` 1.3–1.4, `curve` 1–1.1. Look at the render: the middle letters stay crisp, the ends and corners fall out of focus with the halo (banana: «спелые» sharp through the middle band, «сп» and «ые» blurred). If the whole word reads soft, the falloff is too long for the band — shorten the falloff and widen `width`; raising blur alone turns the word into a smudge. A sub-headline gets a **different shade of the accent** — amber `#ffb52c` over lemon `#ffe14d` — never the same yellow as the display word next to it.
- **Paint-smear backing**: a tilt-shift sub-headline sits on a brush stroke, not on a rounded glass/rect card. `assets/brush-stroke.png` (1400×420, procedural, CC0) is a dark ink smear with ragged dry-brush edges and a solid core; use it as a CSS mask so only the paint shape shows:
  ```html
  <div class="sub-wrap" data-layer="info">
    <div class="brush" aria-hidden="true"></div>
    <div class="sub" data-tst …>спелые</div>
  </div>
  ```
  ```css
  .sub-wrap { position: absolute; left: 66px; top: 74px; width: 670px; height: 204px; display: flex; align-items: center; justify-content: center; }
  .brush { position: absolute; inset: 0; filter: drop-shadow(0 14px 22px rgba(0, 0, 0, .38)); }  /* shadow on the parent follows the masked shape */
  .brush::before { content: ""; position: absolute; inset: 0; background: linear-gradient(180deg, #1b211c, #121613);
                   -webkit-mask: url(brush-stroke.png) center / 100% 100% no-repeat; mask: url(brush-stroke.png) center / 100% 100% no-repeat; }
  ```
  The word sits on the opaque core; ragged ends and bristle streaks stick out around it (draw the box ~1.4–1.5× the word width; the mask stretches to 100% 100%). Ink colour: charcoal `#1b211c` on a dark stage (or the accent itself for a bright smear with a dark word); the tilt-shift halo stays over the paint. Keep `data-layer="info"` on the wrapper so `--cover` hides the whole block. The big headline below stays crisp with a gradient fill.
- **Dose**: 1–2 per card — a short sub-headline word or the big headline. On a two-line block the effect eats too much of the word (see `assets/examples/banana`: the effect sits on «спелые», the big «бананы» stays clean). Never on facts, chips or small text. The word must read at 240 px (`card.thumb.png`).
- **Add a text glow** around the heading — the effect is blur, not light: `filter: drop-shadow(0 0 24px rgba(255,180,60,.5))` on the tilt-shift element or a `text-shadow` glow on the clean headline (see "Glow").
- **Headroom**: the halo reaches ~`falloff + blur` em past the glyphs and past the element box — keep that air off the card edge and the Ozon overlay zones.
- **Build time**: every blur layer is rasterised in software here — 8 layers on a 178 px headline cost ~15 s, the three-effect demo ~20 s. `build.py` waits up to two minutes for the screenshot; on very large words drop `data-tst-layers` to 6–8 instead of cutting the effect.
- **Audit**: the decorative `.tst__layer` copies are skipped, the real text is measured once. Put `data-layer="info"` on the heading so `--cover` hides it. Without JS the heading stays plain text.

#### Sand («Песок»)

```html
<link data-embed href="sand-text.css">
<h1 class="grain" data-sand data-sand-density="0.84" data-sand-grain="1.4" data-sand-scatter="0.12"
    data-sand-dust="0.6" data-sand-drift="0.05" data-sand-wind="22" data-sand-seed="7" data-sand-ink="#ffe14d">бананы</h1>
<script data-embed src="sand-text.js"></script>
```
```css
.grain { width: 1008px; font: 900 196px/1 var(--font); letter-spacing: -.03em; color: #ffe14d; }  /* the box is the canvas */
```

- The element needs a real box (width + line-height): the effect paints the text on a canvas inside it; the DOM text stays with transparent colour for screen readers. `text-align`, line breaks and `letter-spacing` are reproduced; nested markup with its own font or colour is not — use tilt shift for that.
- Parameters (defaults; README wins): `density` 0.84 (core solidity — lower dissolves more), `grain` 1.3 px (grain cell), `scatter` 0.125 em (dust cloud radius), `dust` 0.62, `drift` 0.055 em (wind-blown shift), `wind` 22° (0 — right, 90 — down), `clump` 0.58 (lumps), `seed` 7 (deterministic), `ink` (grain colour, default `color`).
- Presets (same demo page): Reference («Референс») — `density 0.84, grain 1.3, scatter 0.125, dust 0.62, drift 0.055, wind 22, clump 0.58`; Dust («Пыль») — `0.64 / 1.2 / 0.16 / 0.78 / 0.07 / 12 / 0.55`; Disintegration («Распад») — `0.56 / 1.45 / 0.10 / 0.55 / 0.045 / 32 / 0.72`.
- Marketplace-safe: one decorative word at most (a poster headline or a sticker word), never facts, prices or the only carrier of the product name. The DOM text is transparent, so the audit counts those lines as unverified contrast, and the dust is pixels, not text: judge legibility on `card.png` and `card.thumb.png` by eye. The dust is clipped by the element box — add line-height or padding when it has to breathe. With JS off the heading stays plain text.
- JS: `SandText.get(el).update({…})`, `.shake()` (new seed), `.destroy()`.

**Credit**: MIT, no attribution needed; name `cadmium228/tilt-shift-text` in the report when either effect is used.

## Chips, plaques, cards

```css
.chip { display: inline-flex; align-items: center; gap: 16px; padding: 22px 40px; border-radius: var(--radius);
        background: var(--paper); color: var(--ink); font: 800 54px/1 var(--font-head); box-shadow: 0 18px 44px rgba(12, 22, 40, .12); }
.chip.accent { background: var(--accent); color: var(--accent-ink); }
.chip.outline { background: transparent; box-shadow: inset 0 0 0 5px currentColor; }    /* outline pill, ref 02 */
.pill { padding: 16px 34px; border-radius: 999px; font: 700 40px/1 var(--font-text); }
.plaque { padding: 30px 38px; border-radius: var(--radius); font: 700 46px/1.2 var(--font-text); }
.plaque.dark { background: rgba(16, 18, 22, .72); color: #fff; }                        /* on photo backgrounds */
.plaque.lime { background: #a6f511; color: #101214; }
.glass { border-radius: 36px; background: rgba(255, 255, 255, .13); border: 1.5px solid rgba(255, 255, 255, .32); backdrop-filter: blur(24px); }  /* plain CSS frost: cheap, no refraction; real liquid glass below */
.icard { width: 260px; padding: 32px 22px; border-radius: 36px; background: var(--paper); text-align: center; }
.icard svg { width: 104px; height: 104px; color: var(--accent); }
.icard span { display: block; margin-top: 16px; font: 700 36px/1.2 var(--font-text); }
.check { display: flex; align-items: center; gap: 22px; font: 600 46px/1.2 var(--font-text); }
.check .dot { display: grid; place-items: center; flex: none; width: 64px; height: 64px; border-radius: 50%; background: var(--accent); color: var(--accent-ink); }
.check .dot svg { width: 38px; height: 38px; }
.bar { position: absolute; left: var(--pad); right: var(--pad); bottom: 300px; display: flex; align-items: center; gap: 26px;   /* above the bottom band */
       padding: 32px 40px; border-radius: 40px; background: var(--accent); color: var(--accent-ink); font: 700 46px/1.2 var(--font-text); }
```

A chip holds one fact. A big number reads as `120` + `шт`, the unit smaller and lighter. Three chips fit in a row at 54 px; the fourth fact becomes a plaque or a bullet. A category pill in the top corner (“FRUIT · SNACK”) is decoration, not information — skip it; the card opens with the sub-headline smear or the headline, and a pill earns its place only with a real badge fact (age, size, model).

A plaque with a 36–40 px label and a caption is often 170–280 px tall. Start beside the product and check the full column, including gaps, against the bottom band at y ≈ 1290. Drop a secondary point or move it to another slide before squeezing the text.

Inside plaques, chips, feature lists and benefit rows the text is one colour. An accent first word (“Wooden **cups**” with a coloured adjective) reads as a mistake — colour belongs to the headline (optional accent word — a whole word, never one letter), icons, badges and one solid accent plaque.

### Plaque kit: 23 shapes beyond "icon → title → description"

Three identical cards read as a template. The kit is built and audited in `assets/plaques.src.html` → `assets/plaques.png` (open the PNG, copy the CSS from the source): 23 shapes, demo copy, Onest, dark stage. The user's own shape boards: `assets/references/07-plaques-dark-40.png` (dark UI tiles, rings, seals, shields), `08-plaques-glass-blue.png` (glossy glass look: gauges, toggles, flip numbers) and `09-plaques-pack-700.png` (arch stat cards, ticket tags, spec grids, photo-insert cards). Choose the shape that explains each fact. A single stat can carry a main image. Group related specs in one panel rather than filling a quota of shapes. Inside each shape the text stays one colour.

**Text blocks**
- **Icon → title → description** — the classic: 64–72 px icon in an accent circle, 32–36 px title 800, 28–32 px caption 500; paper, dark or glass (`.icard` above).
- **Accent plaque with arrow** — solid accent block, 32–44 px title with an arrow icon on its line (`display:flex; justify-content:space-between`), 400 caption, soft glow (`assets/examples/sweatshirt`: «Свободный крой ↗»).
- **Numbered list card** — one glass or dark card, rows `01 / 02 / 03` (number 800 at 58 % white, title 800, caption 400), 1.5 px dividers (`assets/examples/sweatshirt`).
- **Checklist card** — rows with a 40 px accent circle and a `check` icon, 600 28 px text; use for kit contents.
- **Stat card** — number 100–200 px 900 + unit 40–52 px 800, a 28 px caption; a big number can carry a card alone (`assets/examples/headphones`, `backpack`). Keep it compact: height set by the content — about 176 px for an 86 px numeral plus a two-line label (20 px padding) — a taller glass box only adds empty glass under the number. A glass stat card sits above the bottom band (ends ≤ y 1290).
- **Arch stat tile** — doorway shape with **clearly rounded bottom corners**: `border-radius: 88px 88px 48px 48px` on a 430 px tile (bottom radius 10–14 % of the width; a 28 px bottom reads square and the tile looks like a tombstone); flat or same-hue subtle fill (`linear-gradient(180deg, #223a2b, #16271d)`), thin `inset 0 0 0 1.5px rgba(255,255,255,.14)` rim, **no outer drop shadow and no grey-blue gradient on a green card**; big solid numeral on the left (accent or white, no glossy gradient) and two stacked labels on the right (`assets/examples/sweatshirt`: «4 акцента / ворот · принт · строчка · сетка»); 170–430 px wide. When the column already has a pill, a plaque and a list card, a plain 36 px rounded stat card is calmer than an arch (`assets/examples/banana`).
- **Glossy number tile** — rounded square, centred number 80–100 px with a gradient fill, word + caption under it; two stacked gradients (top light, bottom dark) + an `inset` top rim.
- **Spec grid 2×2** — one card, four cells, hairline dividers (`:nth-child` borders), value 900 34 px, label 28 px soft.
- **Ticket with notches** — two semicircle cut-outs at the left and right mid-height through a mask, a dashed tear line inside:
  ```css
  .ticket { background: linear-gradient(180deg, #2b3146, #171b2b);
            -webkit-mask: radial-gradient(circle 14px at 0 50%, transparent 13px, #000 13.6px), radial-gradient(circle 14px at 100% 50%, transparent 13px, #000 13.6px);
            mask: radial-gradient(circle 14px at 0 50%, transparent 13px, #000 13.6px), radial-gradient(circle 14px at 100% 50%, transparent 13px, #000 13.6px);
            mask-composite: intersect; -webkit-mask-composite: source-in; }
  ```
  A mask clips outer shadows: keep the rim as an `inset` box-shadow.
- **Tag with pointer** — a pill or rounded tag plus a 20 px square rotated 45° as `::after`, sticking out 7 px on the side facing the product; accent fill, 800 30 px text (the “Fast charging” look).
- **Pills and chips row** — a solid accent pill, an outline pill with an arrow, a dot status chip (14 px glowing dot + 28 px text); 1–3 per card.
- **Sticker / starburst** — scalloped `clip-path: polygon(...)` (24–36 points) or a blob (`border-radius: 62% 38% 55% 45% / 48% 58% 42% 52%`) in the accent, 2–3 words or a number; one per card, slightly tilted.
- **Callout with leader** — a dot on the product detail, a 4.5 px line, a two-line glass label 28–32 px caps. The dot must read on both light and dark fabric: dark core `#0c0e14` with a 4.5 px white ring (or the reverse); put the dot on the detail itself, not beside it (`assets/examples/sweatshirt`).

**Numbers, badges, gauges**
- **Ring gauge** — SVG circle r 72–84, track `rgba(255,255,255,.14)` 14 px, accent value arc with `stroke-linecap: round`, `stroke-dasharray: C·share C; transform: rotate(-90 cx cy)` (C = 2πr); value 900 46 px + 28 px caption inside. Check the inner diameter against the caption: «за 30 мин» at 28 px needs about 150 px.
- **Arc dial with needle** — a 180° arc `M cx-r cy A r r 0 0 1 cx+r cy`, track + accent value arc, 11 ticks, a needle line from the hub to the value angle (`x = cx + r·cos φ`, `y = cy − r·sin φ`, `φ = 180°·(1 − share)`), white hub 11 px; end labels 0 and max at 28 px.
- **Scalloped seal** — 16–18 lobes through `clip-path: polygon(...)` (alternate radii 85 and 78 px on a 180 px box), accent fill, inner 132 px ring via `box-shadow: inset 0 0 0 2px rgba(0,0,0,.26)`, number 900 66 px + 28 px word.
- **Shield / crest** — `clip-path: path("M100 4 C … Z")` on a fixed 200×212 box, dark gradient + `inset` rim + accent icon 38 px, value 900 46 px, caps label 28 px.
- **Clock / flip tile** — dark glossy card, digits 900 64 px with `font-variant-numeric: tabular-nums`, 28 px caption; reads as an alarm or timer tile.
- **Round emblem / stat disc** — a 130–150 px disc with a ring border or glass, a big number or icon and a caps word; a `textPath` ring of text makes it a stamp. Never repeat the brand mark in a disc when the logo is already on the card.

**Controls and indicators**
- **Toggle switches** — 92×48 px track, radius 999, 38 px white knob; `on` = accent track + knob right, `off` = translucent track + knob left; 28 px labels.
- **Segmented level bar** — three bars in a row, each track 12 px with an accent fill of `--w` (25 / 50 / 100 %), 800 28 px labels under them.
- **Thermometer scale** — a 44×150 px capsule tube with ticks (`repeating-linear-gradient`) and a bottom-up fill (white → accent), value 900 50 px + 28 px caption.
- **Slider** — 12 px track with an accent fill and a 32 px white knob at `left: 62%` (with an accent halo), value 900 46 px above, “min / max” 28 px below.
- **Barcode tag** — a row of `rect` bars in an inline SVG (`preserveAspectRatio="none"`, `fill: rgba(255,255,255,.92)`), 28 px caption above and a 34 px bold label; reads as a garment or spec tag.
- **Photo-insert card** — a 90–110 px image strip on top (a real photo or a painted gradient) with a 30 px 800 title and 28 px caption under it; glass or dark card.

### Distortion, warp, motion

Cards stay straight, decorative elements may be deformed:
- **Tilt / skew / perspective**: `transform: rotate(-3deg)`, `skew(-8deg)`, `perspective(600px) rotateY(-12deg)` on a pill, tag or sticker.
- **Shapes**: cut corners with `clip-path: polygon(...)`, blob radii, scalloped stamps.
- **Warp / ripple**: an inline SVG filter — `<svg width="0" height="0"><filter id="warp"><feTurbulence type="fractalNoise" baseFrequency=".012 .02" numOctaves="2" seed="7"/><feDisplacementMap in="SourceGraphic" scale="26"/></filter></svg>` — then `filter: url(#warp)` on a decorative shape or a huge word.
- **Motion blur**: directional blur is an anisotropic Gaussian — `<filter id="mblur-x"><feGaussianBlur stdDeviation="26 0"/></filter>` (`url(#mblur-x)` smears horizontally, `"0 22"` vertically). Put it on a duplicated ghost of a word or a streak behind it, never on the readable headline itself; 1–2 per card.
- **Liquid glass panes** have their own distortion options: `ripple`, `grain`, `relief`, `dome`, `aberration`, `iridescence`, `vignette`, `soften`, `pixelate` — pass them to RefractGL on a decorative pane (`{ preset: 'ios', ripple: 0.4 }`); keep readable cards on plain `ios`.

### Glow

One accent glow, subtle: `box-shadow: 0 0 22px rgba(212,255,58,.55), 0 0 72px rgba(212,255,58,.34)` on the plaque plus a matching radial bloom in the backdrop canvas (`rgba(212,255,58,.30)` → 0). Icons: `filter: drop-shadow(0 0 14px rgba(212,255,58,.6))`. Never glow everything — the glow is what makes the one accent element pop; if the element already sits on a painted bloom, skip the box-shadow.

**Plaque and card glow** — on a dark stage the accent plaque and the white/paper card lift off the background with a slight glow in their own fill colour: yellow plaque `box-shadow: 0 0 42px rgba(255,216,60,.38), 0 0 96px rgba(255,200,50,.14), 0 16px 32px rgba(0,0,0,.28), inset 0 1px 0 rgba(255,255,255,.35)`; white checklist card `box-shadow: 0 0 38px rgba(245,246,239,.26), 0 0 90px rgba(230,255,210,.10), 0 18px 36px rgba(0,0,0,.28)` (`assets/examples/banana`). Small: the halo lights the air around the tile, the tile edge stays crisp — no neon bloom, no glow on small chips, icons or the sub-headline smear.

**Headline glow** — on dark or photographic backgrounds, try a faint halo only if it improves separation: `text-shadow: 0 0 34px rgba(255,216,61,.5), 0 0 96px rgba(255,216,61,.25)` in the accent colour, or `filter: drop-shadow(0 0 26px rgba(255,190,60,.45))` on the heading — the filter is what works on gradient-filled text and on a tilt-shift element (the shadow follows the masked layers). Keep it faint: glyph edges stay crisp, only the air around them lights up; on light cards use a dark accent glow or skip it.

## Liquid glass (RefractGL)

A real liquid-glass pane: a WebGL2 shader bends the backdrop at the bevel, splits colour, blurs the centre, adds a specular highlight and a rim light. Vendored MIT copy (cadmium228/RefractGL 1.4.0, `assets/vendor/refractgl/refractgl.js`); runs offline and from `file://` on the headless Chromium of this skill; build.py waits for it before the screenshot.

- **Dose**: one or two big panes (feature panel, stat plaque) and/or 2–4 small pills — not the whole card. Glass over a flat colour shows only a tint and a rim: it needs a backdrop with detail — a photo, or the painted canvas of a gradient card (grid, dots, light beams, the product itself).
- **How**: a backdrop source (an `<img>` or a `<canvas>`; the shader cannot see DOM elements) plus glass host elements with a **transparent background**, a `border-radius` and their content inside. RefractGL inserts `<canvas class="rgl-layer">` as the first child of each host and paints the refracted backdrop there. Never combine it with `background` or `backdrop-filter` on the same element.

```html
<!-- A. photo backdrop: the full-bleed <img class="bg"> of a desk scene. Copy refractgl.js next to the card source first -->
<script data-embed src="refractgl.js"></script>
<script>
  RefractGL.setBackdrop(document.querySelector('.bg'));
  new RefractGL('#panel', { preset: 'ios', thickness: 26 });      /* big panel */
  new RefractGL('#tag',   { preset: 'iosClear', thickness: 16 });  /* small pill */
</script>
```

```html
<!-- B. gradient card: paint the backdrop on a <canvas class="bg"> yourself and draw the product into it at its
     exact box, so the glass bends the product too (the hero then needs explicit left/top/width/height, no box) -->
<canvas class="bg" width="1200" height="1600"></canvas>
<img class="hero" src="product.png" alt="">
<script data-embed src="refractgl.js"></script>
<script>
(() => {
  const cv = document.querySelector('canvas.bg'), g = cv.getContext('2d'), W = 1200, H = 1600;
  const hero = document.querySelector('.hero');
  const paint = () => {
    const rad = g.createRadialGradient(220, 40, 0, 220, 40, 1500);           /* gradient */
    rad.addColorStop(0, '#4d9cff'); rad.addColorStop(.4, '#1d55e6'); rad.addColorStop(1, '#050e42');
    g.fillStyle = rad; g.fillRect(0, 0, W, H);
    g.strokeStyle = 'rgba(180,212,255,.2)'; g.lineWidth = 2;                 /* grid or dots: refraction needs something to bend */
    for (let x = 50; x < W; x += 92) { g.beginPath(); g.moveTo(x, 0); g.lineTo(x, H); g.stroke(); }
    for (let y = 60; y < H; y += 92) { g.beginPath(); g.moveTo(0, y); g.lineTo(W, y); g.stroke(); }
    if (hero.complete && hero.naturalWidth) { const r = hero.getBoundingClientRect(); g.drawImage(hero, r.left, r.top, r.width, r.height); }
  };
  paint();
  hero.decode().then(() => { paint(); RefractGL.invalidateBackdrop(); }).catch(() => {});
  RefractGL.setBackdrop(cv);
  new RefractGL('#panel', { preset: 'ios', thickness: 26 });
})();
</script>
```

**Presets**: `ios` — adaptive tint, blur 12, the everyday glass; `iosClear` — blur 1.5, detail stays sharp, good for small pills; `iosTinted` — blur 22, denser, for text-heavy panes on busy photos; `smoked` — charcoal glass for light backdrops; `obsidian` — glossy black. `thickness` is the bevel width: 14–18 px on pills, 20–28 px on big panes. A host needs `border-radius` (the shader follows it) and 26–44 px of padding.

**Make it visible**: a pane needs a textured or rich backdrop (grid, dots, glow, the product drawn into the canvas); over a flat fill it reads as a plain box. The `lens` preset is a round magnifier (`border-radius: 50%`) for a decorative zoom — not a sticker on the product: a lens on the print reads as a physical object on the garment.

**Text on glass** stays one colour: white over dark or photo backdrops, dark ink on light ones. The audit cannot measure contrast over glass and counts those lines as unverified — check them by eye; if contrast is weak, switch the pane to `smoked` / `iosTinted` or darken the backdrop behind it. Without WebGL2 the panes stay plain CSS and the audit prints `glass-unsupported`. Do not nest glass in glass: it refracts the backdrop, not the pane below. Full cards built this way: `assets/examples/headphones` (gradient canvas backdrop, a glass card + two glass pills) and `assets/examples/sweatshirt` (gradient canvas: a glass list card and a glass callout).

## Leader lines (archetype F)

```html
<svg class="leader" width="440" height="220" viewBox="0 0 440 220" fill="none">
  <path d="M24 196 C 130 196, 180 60, 420 36" stroke="#fff" stroke-width="6" stroke-linecap="round" stroke-dasharray="2 20"/>
  <circle cx="24" cy="196" r="13" fill="#fff"/>
</svg>
```

On a photo the same idea works as a callout badge: a small glass or outline label (two words stacked, 28–32 px caps) placed in the free background beside the product, a 7 px dot on the detail and a 4 px line from the dot to the label edge (`assets/examples/sweatshirt`: «БЕЛЫЙ ВОРОТ» points at the collar from the shoulder side). Keep it short and off the main print.

## Common mistakes

- A white-background photo dropped on a dark card shows its white box: cut it out, or use multiply on a light card.
- Text positioned over the product's box "because it looked empty" covers the product on a different crop: keep text in the card's free zones.
- A fixed `width` on a tall product overflows the card: use the fixed box with `object-fit: contain`.
- Three fonts, two icon styles, four accents: pick and delete.
- Everything centred: a left-aligned headline with an asymmetric composition reads more designed and leaves the product its room.
- Headline painted over the hero: the product crosses the word, not the other way round — put the headline before the hero in the DOM or raise the hero's `z-index`.
- A tilt-shift word gone uniformly blurry: it needs a crisp focus band with blur only beyond it, and a sub-headline on tilt shift sits on a paint-smear stroke, not on a rounded card.

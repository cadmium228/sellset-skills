# Components for photo-based product cards

Use the sections needed for the current composition. Sizes below assume a 1200 × 1600 canvas. Adjust them to the actual photo, copy, placement and platform.

## Compose from the image

First decide what the buyer must recognize at 240 px. Read the actual silhouette, dominant edges, direction of light, negative space and identifying detail. Anchor the photo, place the shortest useful text in the space that remains and check whether it competes with the product. Use an accent only where it helps the eye find the answer. A detail slide can be a single genuine close view.

The starter supplies `--pad`, `--radius`, `--accent`, `--accent-ink`, `--paper`, `--ink`, `--ink-soft`, `--font-head` and `--font-text`. Treat them as editable design decisions. Place controls in `:root` and reuse them for a series.

- Let a wide silhouette use the available width, with copy above. A narrow silhouette may gain height by placing facts beside it. Choose total occupied area and optical balance by eye. The starter's `stage`, `wide` and `split` are layout options.
- For a `w × h` image inside a `W × H` contain box, the scale is `min(W / w, H / h)`. Multiply the visible alpha bounds from `imginfo.py` by this factor. Extra height does nothing once width limits the scale. Adjust `--hero-x` and `--hero-y` for optical balance and recheck every edge.
- For poster layering, let the product paint above a small part of the headline using DOM order or `z-index`. Keep every word recognizable at 240 px. Keep facts clear of the product. If the layer obscures the word, change spacing, size or alignment.
- Preserve orientation, count, surface texture, colour, labels and proportions. Never fabricate missing edges, parts, reflections of extra items or alternate views. For a detail crop, keep enough of the actual photo to identify the feature. Verify sharpness at the delivered size.

## Source and audit markers

| In the source | Purpose |
|---|---|
| `<img class="hero" data-product data-required src="product.png" alt="Термос">` | Mark the actual product and supply an accurate alt description. Keep it outside all info layers. Add `data-required` to every indispensable image. For a single photo of several items, verify each item by eye. |
| `<span data-fact="volume">500&nbsp;мл</span>` | Exact, seller-verified text linked to the project SKU in [series.md](series.md). Use a link only if the corresponding fact is defined in that project. |
| `data-layer="info"` | Wrap added text, badges, separate logos, callouts, icons and their backings. The builder hides the whole layer on a cover. |
| `data-zone-check` | Mark each visible plaque, badge or standalone icon on the element whose box matches the graphic. A shared full-width layout container would report unrelated empty space. |
| `<link data-embed href="type.css">` | Inline the stylesheet and its referenced files. Use the tag printed by `fonts.py link` for a Google font. |
| `<script data-embed src="refractgl.js"></script>` | Inline a reviewed local script. Place required files beside the source first. |
| `<i data-icon="lucide:check"></i>` | Embed a verified SVG glyph. Size with CSS and use `currentColor`. |
| `url(bg.jpg)` inside an inline stylesheet | Embed a local background, font or mask. Relative paths start at the source directory. |

Keep rebuild inputs with the editable source. A linked `<link data-embed href="styles/card.css">` resolves `url(...)` relative to `styles/card.css`. Inline styles resolve paths relative to the HTML. Keep SVG fragment IDs on sprite and filter references. For offline work use licensed local dependencies throughout, including fonts and icons. Remove unused dependencies and check licensing for every distributed asset.

Markup gives the audit real geometry. Borders and padding are included in marked boxes. Pseudo-elements, masks, long leader tips, shadows and painted pixels can extend beyond those boxes. Judge these on the exported image. Never silence a fact collision with `overlay-ok` or hide essential copy from the audit. Special cases for actual quotations are in [copy.md](copy.md).

## Clean cover

`--cover` sets `html[data-cover]` and hides info layers. For an existing design, explicitly reset the background, padding, cropping, transforms, effects and product position. Hide decorative canvases, pseudo-elements, separate brand overlays and painted copies of the product. Skip JavaScript that creates these effects in cover mode. The starter allows independent optical adjustment with `--cover-x` and `--cover-y`.

```css
html[data-cover] .card {
  position: relative;
  display: block;
  padding: 0;
  background: var(--cover-bg, #fff);
}
html[data-cover] .card::before,
html[data-cover] .card::after,
html[data-cover] .decor { display: none; }
html[data-cover] .card img[data-product] {
  position: absolute;
  inset: 5%;
  width: 90%;
  height: 90%;
  object-fit: contain;
  object-position: center;
  translate: var(--cover-x, 0px) var(--cover-y, 0px);
  transform: none;
  rotate: none;
  scale: none;
  filter: none;
  mix-blend-mode: normal;
  clip-path: none;
  mask: none;
  box-shadow: none;
}
```

Apply this centring rule to a single full photo or a real group shot. Position multiple supplied elements together only when the composition accurately represents the offer. Check that the whole intended product survives and that any text is genuine print in the photo. A flattened image with added text needs the original clean photo. For a square source set both dimensions to 1200 px and pass `--size square`. Never force a different ratio through output resizing. Consult [platforms.md](platforms.md) for category and packaging constraints.

## Cutouts

Keep a good transparent original. Otherwise prepare a separate PNG and a comparison sheet. Without an explicit output name a PNG input keeps its original and uses a free .cutout.png name. An explicit -o can replace an earlier export. Choose a fresh name for revisions. For multiple components or thin detached parts add `--kit` from the first pass. This disables small-component removal and erosion by default. It cannot recover parts missed by the segmentation model.

```sh
python "<skill-dir>/scripts/imginfo.py" photo.jpg
python "<skill-dir>/scripts/cutout.py" photo.jpg -o cards/<slug>/product.png --check
```

Use the actual workspace location and slug. With `--check`, the cutout and review sheet are prepared together. If the command fails, a previous pair may still exist. Check the exit status before reviewing `product.check.jpg` on dark, magenta and white. Compare with the original for count, holes, fine edges and colour. Choose a targeted correction based on the defect.

| Observation | Action |
|---|---|
| Missing accessories or thin edges | Keep `--kit` on all passes. Compare models if parts are still missing. |
| Wrong silhouette or attached debris | Use `--model all` to get `product.models.jpg`. Choose the closest mask visually and rerun with `--model NAME --check`. |
| Extraneous scene around the item | Use `--crop x0,y0,x1,y1` in pixels **after EXIF rotation**, retaining the entire intended silhouette. |
| An artificial hole in a solid area | Consider `--fill-holes` only if no real opening would disappear. |
| Light fringe on a thick edge | Try `--erode 2` and check the outline at export size. Avoid this on fine details. |

Some cleanup filters depend on SciPy. Check the log for skipped steps. If the cutout still loses detail, frame the original where the slot allows it or [look for a better source](color.md#source-a-product-photo) before requesting another shot. Do not reconstruct or paint over the product.

## Background, light and depth

Use the supplied scene or set a simple field that separates the product from the background. Match shadow direction and softness to the source. Use a ground shadow only where the object actually meets a surface. Keep true colours and a single silhouette. Add texture only if it survives reduction without distracting from the product.

```css
.hero { object-fit: contain; filter: drop-shadow(0 24px 36px rgb(12 22 40 / 22%)); }
.ground {
  border-radius: 50%;
  background: radial-gradient(closest-side, rgb(0 0 0 / 25%), transparent);
  filter: blur(8px);
}
.field { background: radial-gradient(ellipse at 46% 32%, var(--bg-1), var(--bg-2)); }
.photo-bg { position: absolute; inset: 0; width: 100%; height: 100%; object-fit: cover; }
.veil { position: absolute; inset: 0; background: linear-gradient(90deg, rgb(255 255 255 / 90%), transparent 75%); }
.texture {
  background-image: radial-gradient(rgb(255 255 255 / 12%) 1px, transparent 1.5px);
  background-size: 28px 28px;
}
```

Give a ground shadow its own size and location based on the observed contact point. Place a veil behind text and away from the item. Keep the bottom interface band quiet. Light or negative space can balance an asymmetric composition.

When an external background is appropriate, use `bg.py search` in the work folder, inspect `sheet.jpg` and use `bg.py get` with the chosen number. Retain `CREDITS.txt` and check the licence. Use the photo as a background only. Reject any scene implying a different product, scale, quantity, bundle or included prop.

## Type and emphasis

See [typography.md](typography.md) for language, hierarchy and sizing. Keep identifying text crisp. Use one strong typographic difference to guide the eye. Give a value and its unit enough room to stay together. For a qualified claim the qualifier must read at the same viewing distance as the number.

```css
.headline { font: 900 118px/1 var(--font-head); letter-spacing: -.02em; text-wrap: balance; }
.headline .accent { color: var(--accent); }
.lead { font: 600 50px/1.2 var(--font-text); color: var(--ink-soft); }
.stat { display: inline-flex; align-items: baseline; gap: .08em; white-space: nowrap; font: 900 156px/1 var(--font-head); }
.stat .unit { font: 700 56px/1 var(--font-head); }
```

### Optional display finishes

When a brief calls for a textured or glossy display word, keep a solid fallback colour and check every letter over its actual background. A glow should separate edges while preserving sharp contours. Apply a shape mask or slight rotation to decoration only. Keep important text, logos and product geometry undistorted.

```css
@supports (background-clip: text) {
  .chrome {
    background-image:
      linear-gradient(104deg, transparent 36%, rgb(255 255 255 / 75%) 46%, transparent 56%),
      repeating-linear-gradient(180deg, rgb(255 255 255 / 9%) 0 2px, transparent 2px 4px),
      linear-gradient(180deg, #fff, #aab5cb 52%, #f2f5fa 66%, #94a0bc);
    background-clip: text;
    color: transparent;
  }
}
.halo { filter: drop-shadow(0 0 20px rgb(255 240 200 / 32%)); }
```

## Chips and plaques

Choose the least structure needed to explain the information. Use a chip for a short fact, a value and unit for a measurement, a list for related items or a small grid for comparable specifications. Align rows and values. Avoid empty sections, repeated information, imitation buttons, decorative price tags and unsupported seals. A gauge requires a verified value, scale and denominator. For a circular arc of radius `r` the coloured length is `2πr × share`. Keep the exact value as readable text.

Adjust padding and width to the real content. Keep the entire backing outside interface zones, including any protruding pointer. Give each backing `data-zone-check` and put the full component in `data-layer="info"`. Move a secondary point to another slide before reducing the font below legibility.

```css
.chip, .plaque {
  max-width: 100%;
  border-radius: var(--radius);
  background: var(--paper);
  color: var(--ink);
}
.chip {
  display: inline-flex;
  align-items: center;
  gap: 16px;
  padding: 20px 32px;
  font: 800 54px/1.1 var(--font-head);
}
.chip.accent { background: var(--accent); color: var(--accent-ink); }
.chip.outline { background: transparent; box-shadow: inset 0 0 0 4px currentColor; }
.plaque { padding: 28px 36px; font: 600 46px/1.2 var(--font-text); }
.plaque .row { display: flex; align-items: center; gap: 16px; }
.plaque .row + .row { margin-top: 18px; padding-top: 18px; border-top: 2px solid currentColor; }
.specs { display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 24px; }
.specs .value { font-weight: 800; font-variant-numeric: tabular-nums; }
```

### Icons and supporting artwork

Use one family and stroke weight. Confirm that the glyph matches the intended meaning in the buyer's language. When the meaning is ambiguous, leave it out. An icon must never imply an unverified capability. For a small mark, 56–72 px on a 1200 px source is a useful starting range. Preserve the text even when the icon appears familiar.

```sh
python "<skill-dir>/scripts/icons.py" sets
python "<skill-dir>/scripts/icons.py" search check --sets tabler,ph
python "<skill-dir>/scripts/icons.py" preview tabler:check ph:check --out icons.png
```

Check attribution and usage rights. Existing `data-emoji` assets remain supported. A cache entry alone says nothing about reuse rights. Keep any licensed supporting artwork separate from the product photograph.

### Leader lines

Place a short label in clear space beside a visible detail. Land a small, contrasting dot on the exact feature, keep the line off important markings and check its position again after every crop. Use the coordinates of the final rendered image. Fit the SVG's view box tightly to the line and put it inside an info layer. Use a separate marked element for the label.

```css
.leader { position: absolute; overflow: visible; pointer-events: none; }
.leader path { fill: none; stroke: currentColor; stroke-width: 4px; stroke-linecap: round; }
.leader circle { fill: var(--ink); stroke: var(--paper); stroke-width: 4px; }
```

## Text effects

For an expressive brief, one secondary decorative word can carry an effect. Never blur a fact, a qualifier, a model code or the only readable product name. Keep the original text in the DOM, put the effect and its backing inside an info layer, and inspect both the full-size image and the 240 px thumbnail. Remove the effect if any necessary word becomes harder to read.

For offline use, copy the matching CSS and JS pair from `assets/vendor/tilt-shift/` beside the source. Keep the MIT notice from `LICENSE` with the distributed library. The files come from [cadmium228/tilt-shift-text](https://github.com/cadmium228/tilt-shift-text). For a needed upstream refresh, `python "<skill-dir>/scripts/tst.py" --dest cards/<slug>/effects` fetches the current files. `--cached` uses an existing download without network access. Inspect the downloaded files and documentation before embedding. Use a fresh folder to avoid replacing approved project dependencies.

### Tilt shift

Embed `tilt-shift-text.css` in the head and `tilt-shift-text.js` before the closing body with `data-embed`. Apply `data-tst` to the selected word. Use a solid foreground colour and `width: max-content` so the focus band tracks the actual text.

- Set `data-tst-focus` near 50 for a central band. A small `data-tst-angle` gives a diagonal plane of focus.
- Start with `data-tst-width` around 0.18 em, `data-tst-falloff` around 0.32 em and `data-tst-blur` around 0.05 em. Supply numeric attributes without unit suffixes. Raise the width or shorten the falloff if the entire word looks soft.
- Keep the sharp core readable. Leave room for the halo and any blur. Try 6–8 layers for a large word if software rendering is slow.
- For a dry-brush backing, copy the CC0 `assets/brush-stroke.png` into the project and mask only a backing layer. Keep the word over the opaque core. Use a distinct, legible shade when an adjacent display word shares the accent.

```css
.brush-word { position: relative; isolation: isolate; display: inline-grid; place-items: center; padding: .32em .55em; }
.brush-word::before {
  content: "";
  position: absolute;
  inset: 0;
  z-index: -1;
  background: var(--ink);
  mask: url(brush-stroke.png) center / 100% 100% no-repeat;
}
.brush-word [data-tst] { width: max-content; color: var(--paper); }
```

### Sand dissolve

Embed `sand-text.css` and `sand-text.js` and apply `data-sand` to a single decorative element. Give the element a real width and enough line height for the dust. The effect paints on a canvas clipped by its box. Keep a single font and colour. Use `data-sand-density` for the remaining ink, `data-sand-grain` for grain size, `data-sand-scatter` and `data-sand-dust` for spread, `data-sand-wind` for direction and a fixed `data-sand-seed` for repeatable renders. The text audit cannot judge the resulting pixels.

## Liquid glass (RefractGL)

Use real refraction only when texture behind a pane makes it useful. Plain CSS translucency is sufficient on a flat field. Avoid nesting panes and keep important details outside the refracted area. Copy `assets/vendor/refractgl/refractgl.js` beside the source and retain its MIT licence. The local [RefractGL](https://github.com/cadmium228/RefractGL) runtime uses WebGL2. The builder waits for it to paint.

The shader reads a background image or canvas. It cannot see arbitrary DOM objects. Position the backdrop at the same dimensions and origin as the card. A canvas may carry light and texture. Keep the product as a single separate `img[data-product]`. Hide the decorative canvas and glass panes on a clean cover.

Give the pane a physical size through content and padding, a radius and a legible solid fallback. Mark the host `data-zone-check` inside its info layer. When the library activates, use a transparent host and remove any CSS backdrop filter. The following setup expects a backdrop with class `bg` and one pane with ID `panel`.

```css
#panel { padding: 30px; border-radius: var(--radius); background: #1a202c; color: #fff; }
#panel.gpu { background: transparent; backdrop-filter: none; }
```

```html
<script data-embed src="refractgl.js"></script>
<script>
  if (!document.documentElement.hasAttribute('data-cover') && window.RefractGL) {
    const bg = document.querySelector('.bg');
    const panel = document.querySelector('#panel');
    if (bg && panel) {
      RefractGL.setBackdrop(bg);
      new RefractGL('#panel', { preset: 'iosTinted', thickness: 22 });
      const sync = () => panel.classList.toggle('gpu', RefractGL.mode === 'gpu');
      RefractGL.on('mode', sync);
      sync();
    }
  }
</script>
```

Use `RefractGL.invalidateBackdrop()` after repainting a canvas. The `ios` preset gives moderate refraction, `iosClear` keeps texture sharper and `iosTinted` or `smoked` can separate text from a busy field. Match bevel thickness to pane size. Check actual contrast and edge clarity on the exported PNG. On `glass-unsupported` confirm that the fallback remains legible or switch to an opaque plaque.

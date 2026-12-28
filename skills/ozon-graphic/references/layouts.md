# Layout examples

Select a [composition](composition.md) and set its exact `data-layout` on `.card` in the [starter](../assets/starter.html). Use only the matching fragment below. The Russian examples illustrate structure. Replace every name, count, measurement, file and coordinate with verified material for the requested slide. Remove unused blocks. Keep each required photo outside info layers and mark it `data-product data-required`.

The grids work with local files and CSS alone. Set shared colours and [type](typography.md) in `:root`. Tune this slide's `--display`, `--fact`, `--hero-x`, `--hero-y` and `--focus` after loading the actual font and image. Optional choices include `data-gradient` on `.card` with two background colours, `data-fill` on a marked chip, and `data-shadow` on the hero with an appropriate `--shadow`.

## editorial

For a shape-led composition, put the title in `.top` and a short caption in `.facts`. Both sit above the photograph. Set the split by changing the two column fractions in the editorial rule. A long name can take the full row by omitting `.facts`. The example keeps spare space to the left of the vase.

```html
<header class="top" data-layer="info"><h1 class="headline">Ваза</h1></header>
<div class="facts" data-layer="info"><p class="feature">Матовая керамика</p></div>
<img class="hero" data-product data-required src="vase.png" alt="Ваза с узким горлом" style="--focus:85% 50%">
```

## macro

For a detail slide, retain a short header and replace the hero with a sharp close view. The lower field crops to fill. Move the focal point along the cropped axis until the relevant texture and a reference edge survive. If the source cannot support this crop, switch to a contained view.

```html
<img class="hero" data-product data-required src="seam.jpg" alt="Двойная строчка у края кармана" style="--focus:50% 68%">
```

## callouts

Keep the product centred with `--subject-width` on `.card`. Add each pin as a direct child after the hero. Its dot is at `--x`, `--y` from the canvas origin. Set `--reach` to clear the silhouette and add `data-side="right"` to place the label on the other side. Recheck the dot after every framing change. If a line crosses print, use another side or a detail slide.

```html
<p class="pin" data-layer="info" data-zone-check style="--x:37%;--y:46%;--reach:104px">Кнопка</p>
<p class="pin" data-side="right" data-layer="info" data-zone-check style="--x:61%;--y:68%;--reach:96px">Разъём</p>
```

## hero-number

Use a short header and replace `.facts` with one number block. Widen `--number-width` on `.card` for longer values. Adjust `--number-size` while keeping the unit and any limiting word legible at 240 px.

```html
<div class="facts" data-layer="info">
  <p class="stat"><span class="qualifier">до</span>&nbsp;8&nbsp;<span class="unit">ч</span></p>
  <p class="feature">В режиме чтения</p>
</div>
```

### More detail on a standard Ozon main or infographic

For a tall product, move the main value into the full-width header. Use the space beside the photo for 2–4 distinct verified facts when they fit. Use fewer if evidence or space runs out. Here a light-coloured torch stands out on a dark field. Replace the starter's `main` and add these rules before its cover reset.

```html
<main class="card" data-layout="hero-number">
  <header class="top" data-layer="info">
    <h1 class="headline">Фонарь</h1>
    <p class="stat">1&#8239;200&nbsp;<span class="unit">лм</span></p>
  </header>
  <div class="facts" data-layer="info">
    <p class="feature"><strong>до 150&nbsp;м</strong>Дальность луча</p>
    <p class="feature">
      <svg data-zone-check aria-hidden="true" viewBox="0 0 24 24"><circle cx="12" cy="12" r="5"/><path d="M12 1v3m0 16v3M1 12h3m16 0h3M4 4l2 2m12 12 2 2M4 20l2-2M18 6l2-2"/></svg>
      3 уровня яркости
    </p>
    <p class="feature">
      <svg data-zone-check aria-hidden="true" viewBox="0 0 24 24"><rect x="1" y="6" width="22" height="12" rx="6"/><path d="M7 12h10"/></svg>
      Зарядка через USB-C
    </p>
  </div>
  <img class="hero" data-product data-required src="torch.png" alt="Ручной фонарь">
</main>
```

```css
html:not([data-cover]) .card[data-layout="hero-number"] {
  --clear-top: 80px; --display: 88px; --number-size: 200px; --number-width: 34%;
  --bg-1: #10263c; --accent: #ffda64; color: #fff;
}
[data-layout="hero-number"] .facts { gap: 48px; }
.feature strong { display: block; font-size: 1.5em; white-space: nowrap; }
.feature svg { display: block; width: 72px; height: 72px; margin-bottom: 8px;
  fill: none; stroke: var(--accent); stroke-width: 2; }
```

This raised header uses the free upper left on Ozon. Keep text left of x = 924 through y = 256 and all facts above y = 1290 at 1200 × 1600. Restore the starter's `--clear-top` for shared layouts. For a visible feature, trade one row for a [labelled detail](components.md#leader-lines) anchored to the actual photo. Keep the product large at 240 px.

## dimensions

Use a straight view with both endpoints visible. Place each measure after the hero, directly inside `.card`. For width, `--x` is the left tick and `--y` is the line centre. For height, `--x` is the centre and `--y` is the top tick. Set `--span` to the distance between visible endpoints on the rendered canvas. Use [the contain calculation](components.md#compose-from-the-image) to exclude empty margins. For example, edges at x = 310 and x = 660 need a horizontal span of 350 px starting at 310 px, regardless of the HTML image width. Derive the printed value from seller data. If perspective or a short span prevents accurate alignment, use a labelled specification instead.

```html
<p class="measure" data-layer="info" data-zone-check style="--x:96px;--y:540px;--span:786px">40&nbsp;см</p>
<p class="measure" data-axis="y" data-layer="info" data-zone-check style="--x:990px;--y:623px;--span:590px">30&nbsp;см</p>
```

## lifestyle

Use a real scene as the hero. Set `--focus` on the image to preserve contact points. Put copy in a quiet region using `--side: start` or `end`, `--stack: start`, `center` or `end`, and `--copy-width` on `.card`. For uneven backgrounds, place the text on a marked solid panel. Check the real contrast and any objects that could suggest included accessories.

```html
<header class="top" data-layer="info" data-panel data-zone-check>
  <h1 class="headline">Посадка</h1>
</header>
<img class="hero" data-product data-required src="fit.jpg" alt="Рюкзак на спине" style="--focus:78% 50%">
```

## kit

Prefer a genuine group shot as the hero. List included parts in `.facts`, one `.feature` per entry. For separate verified photographs, replace the hero with this grid. Set `--cols` to suit the actual count. Keep each part once, preserve relative scale where known and state quantities in text. Check detached pieces and counts against the packing list.

```html
<div class="items" style="--cols:2">
  <figure class="item">
    <img data-product data-required src="lamp.png" alt="Лампа">
    <figcaption data-layer="info">Лампа · 1&nbsp;шт.</figcaption>
  </figure>
  <figure class="item">
    <img data-product data-required src="clamp.png" alt="Струбцина">
    <figcaption data-layer="info">Струбцина · 1&nbsp;шт.</figcaption>
  </figure>
</div>
```

## comparison

Use the same `.items` markup with two columns. Captions share a row. A genuine pair of photos of one item folded and open can use the heading “Два положения” and captions “В сложенном виде” and “В рабочем положении”. Keep angles and scale comparable. For separate seller variants, confirm that showing alternatives is allowed, identify the offered SKU explicitly and distinguish options from included contents. Avoid competitor claims and fabricated before/after results.

## Clean cover

`--cover` resets a single hero to a centred, contained view and hides panels, pointers and measures. Verify the photo itself is complete and suitable. Use a separate full-product source for a detail-only shot or unsuitable scene. A grid of separate photos is hidden on cover builds. Supply a separate genuine group shot for a set or one whole-product photo of the offered variant for a comparison. Keep the required markers intact.

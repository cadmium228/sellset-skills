---
name: ozon-graphic
description: "Design, revise or audit marketplace product cards, primary images, photo infographics and gallery slides for Ozon, Wildberries and Yandex Market. Use even when the marketplace is omitted. Turn a real product photo into standalone HTML, PNG and a catalog thumbnail. Not for listing text alone, store UI or general infographics."
---

# Ozon Graphic

## Purpose

Make the product recognizable in a 240 px catalog tile. Give the buyer one reason to look closer. A clean product shot and a detailed infographic have different jobs; pick the job before choosing the layout.

## Requirements

`<skill-dir>` is this directory. Work in `cards/<slug>/` in the user's workspace, not in the installed examples. Keep originals intact. Use the user's language for copy and delivery.

Python 3.10+, Pillow, NumPy, Playwright and Chromium (`python -m pip install pillow numpy playwright`, `python -m playwright install chromium`). Cutout only: `onnxruntime`, optional `scipy` filters and a model download. Assets cache in `%LOCALAPPDATA%\ozon-graphic\cache`. For setup issues run `python "<skill-dir>/scripts/doctor.py"` (`--net` only for network diagnostics). After changing the builder: `python -B -m unittest discover -s "<skill-dir>/tests"`.

## Workflow

### Read the brief and the photo

- Identify the SKU, platform, category, image slot, requested sizes and count, exact wording, brand constraints and supplied files. For a revision, inspect the existing source and render first; preserve approved choices and change only what the request needs. For a critique or copy review, review the supplied material without demanding a new photo or building unsolicited files.
- **No usable product photo for a new image?** Ask for a sharp, whole-product shot on a plain light background (roughly 1000 px or more on the long side) and any necessary kit or packaging view. Stop before rendering, even if asked to improvise. Never draw, generate, swap in stock, duplicate items or invent angles. A layout reference is not a source photo.
- Read the photo with vision, including small print, handles, openings and edges. Run `python "<skill-dir>/scripts/imginfo.py" photo.jpg` for dimensions, alpha bounds and palette. Distinguish the item's silhouette from its file rectangle. Resolve ambiguous SKU or brand before building.
- For each claim, identify its source: seller's brief/spec, legible marking on this SKU or an unambiguous visible feature. A filename, category stereotype or another card is not proof. If sources conflict, omit that claim or clarify if essential. A disclaimer in chat cannot fix a false label on an image. See `references/copy.md` before writing copy.

### Pick the output

Use `references/platforms.md` for category exceptions, limits, interface zones and dated sources. Separate documented rules from conservative design choices. When current compliance is the question, check the linked official guidance; don't promise acceptance.

| Request | Composition | Export |
|---|---|---|
| Standard Ozon main | Product, short name, up to three distinct verified facts. One is enough; no filler if none. | `card.png`, `--market ozon` |
| Clean cover, WB slot 1 (safe default), Ozon Select main | Whole product centered on a clean neutral field. No added copy, badges or decorations. | `card.cover.png`, `--cover --market wb` or `--cover --market ozon` |
| Yandex Market main | Clean white field, product fills at least 2/3 of the frame; verify the actual silhouette. | `--cover --market yandex` |
| Ozon Fresh main | **Packaged product**, light clean field, **1:1**. If only the loose product is shown, ask for the packaging shot; do not build a substitute. | Separate source with `--w: 1200px; --h: 1200px`, `--size square --cover --market ozon` |
| Additional slide | Answer one question: size, kit, care, use, compatibility or a detail. Usually 1–5 related points, fewer when the photo answers it. | Numbered source, `--market` for the destination |
| Expressive poster | A bold word and hero silhouette, effects only if the brief fits. For a marketplace, the slot's constraints still apply. | Use `--market none` only for off-market artwork |

Default to 1200×1600 (3:4). When the platform is unspecified, use the shared safe zones (`--market all`). For one universal **main** image choose the clean white version; for an unspecified **infographic** build the restrained version, not an extra batch. For a multi-market request, share a clean cover where compatible and deliver a separate infographic when needed. Map each file to its intended slot.

**Series:** outline `slot → buyer question → source photo → new fact` before building. Keep the same palette, type, spacing and light; adapt framing to each shot. First specs slide: actual measurements with units if supplied. Use `card-01.src.html`, `card-02.src.html`, etc. If there isn't enough material for the requested count, make the supported slides, identify missing views/data and report the shortfall. Never turn one shot into fake front/back views.

### Choose a composition, not a quota

For infographics, read `references/style.md`, then open the closest example PNG and its `card.src.html` for visual weight. Use a second reference or `assets/plaques.png` when choosing between treatments. Examples teach techniques, **not** facts, moderation rules or layer markup. Use `assets/starter.html` for current cover behavior.

- **Stage** for a typical product: name and a short fact above a large photo. **Wide** for a horizontal tool or set: use the width, no side column. **Split** for a tall, narrow cutout: facts beside it. Judge the visible pixels, not `object-fit`'s box. Center a clean cover independently; never cut off a handle, strap, plug or member of a kit to hit a size target.
- **Poster** (`assets/examples/sweatshirt`) or a layered Stage (`banana`): let the product paint **in front** of part of the headline only if the word still reads at 240 px. Keep text off the product. Do not mirror logos, printing, controls, asymmetric items or packaging.
- Use the product or brand for one accent and three neutrals. Raleway is the house default: 800–900 display, 500–600 text, lowercase headlines unless the brief calls for another treatment. Preserve brand and model casing. Onest is the selective alternative for tech, minimal and poster work. See `references/typography.md` for Cyrillic support and sizes.
- Short headline (usually 1–6 words), optional lead, then the strongest fact. A real number gets its unit. No decorative category pill, repeated benefit, promo language or guessed advantage. Fit the panel to the information, not the reverse. Within a plaque use one text colour. Keep an 8% text margin, consistent spacing and one icon family.
- **Zones:** reserve the upper right (x ≥ 77%, y ≤ 16%) and the bottom band (from y ≈ 1290 at 1600 high) on Ozon/Yandex. Keep entire plaques clear, not just their text. WB may overlay the top 13%. Only the product, light and background can extend into the bottom band. Never silence a collision on a fact with `data-audit="overlay-ok"`.

### Prepare only the assets you need

- **Cutout:** keep a clean transparent PNG. Otherwise `python "<skill-dir>/scripts/cutout.py" photo.jpg -o cards/<slug>/product.png --check`. Inspect `product.check.jpg` on dark, magenta and white. For missing parts or debris compare `--model all`, then rerun the best with `--check`. Crop, edge and hole options are in `references/components.md`. Protect real holes and small accessories. If the edge is still bad, frame the original where allowed or ask for a better shot. No hand-painted repairs.
- **Background:** prefer the supplied scene or CSS light and shadow. For an appropriate licensed photo, `bg.py search "desk surface"` → view `sheet.jpg` → `bg.py get <n>`. At most one search per card. Retain `CREDITS.txt`. Avoid random beams, arches, ribbons and props.
- **Type and icons:** `fonts.py link "Raleway:400..900"` prints the embed tag. A local licensed font uses `@font-face` with `url(...)`. Search icon names together (`icons.py search lock zip --sets tabler,ph`), preview and check meaning before using one SVG family. If no glyph fits, omit it. `icons.py sets` gives licences.
- **Optional finishes:** read the relevant recipe in `references/components.md` first. A faint halo can separate display type on dark imagery; keep edges crisp. For glass, copy `assets/vendor/refractgl/refractgl.js` and embed locally; give it texture to refract. For tilt shift or sand use `tst.py --dest cards/<slug>` and inspect the downloaded documentation and files before use. Tilt shift keeps a crisp diagonal focus band. A tilt-shift subheading sits on the dark dry-brush mask `assets/brush-stroke.png`, a different accent shade from the title (`banana`), not a pill. Never blur a fact. Effects are optional, especially on a small tile.

### Compose and build

Copy `assets/starter.html` to `cards/<slug>/card.src.html`. Set `:root`, `data-layout="stage|wide|split"` (choose one), `alt` and the supported fields; remove unused blocks. The starter intentionally contains no sample claims. A title and a single visible detail can be the entire copy:

```html
<header class="top" data-layer="info"><h1 class="headline">backpack</h1></header>
<div class="facts" data-layer="info"><p class="chip">zip pocket</p></div>
```

Keep the product outside `[data-layer="info"]`. Wrap **all** added text, icons, glass, leader lines, brand overlays and their backings in info layers. Use `html[data-cover]` to reset the background and recenter the product; hide any decorative canvas that paints another copy. A photo-only source needs no font link or effects. `--cover` still bundles referenced files, so remove unused imports. For a different canvas, change the CSS dimensions **and** pass `--size`.

Use local assets beside the source and `<link data-embed>` / `<script data-embed>` for dependencies. The bundler can fetch resources; the final HTML must work offline. Use reviewed local scripts. See `references/components.md` for asset tokens, CSS and plaque recipes.

```sh
python "<skill-dir>/scripts/build.py" cards/<slug>/card.src.html --market ozon
python "<skill-dir>/scripts/build.py" cards/<slug>/card.src.html --market wb --cover
```

Run only the commands needed. Each invocation writes **one** variant: `card.html`, `card.png`, `card.thumb.png` or their `.cover.*` counterparts. `--jpg` adds JPEG. Use `--out-size 900x1200` to resize without changing the ratio. `-o` sets the exact output stem; keep variant names distinct. Do not rebuild over the source HTML.

## Verification

1. Read `references/checklist.md`. Fix failures and review warnings. A failed audit may still leave a PNG for diagnosis; it is not a finished card. On `--cover`, expect `text: none`; text printed on the product itself stays in the photo.
2. Read the actual PNG **and** its 240 px thumbnail for each delivered variant. At thumbnail size check recognition, headline and key fact; at full size compare the source photo, edges, units, type, contrast and complete plaques against the zones. Watch for baked-in graphics, duplicate heroes and stray effects on the cover. Rebuild and inspect after the final edit.
3. Link the requested images by slot; give the source location, dimensions, audit result and what was visually checked. Note any omitted or conflicting facts, unresolved limitations and required credits. Never imply a live marketplace check from a local render.

## Resources

- [Source template](assets/starter.html) and [examples](assets/examples/README.md). Use the editable `.src.html` files and PNG previews. Build standalone HTML with `scripts/build.py` as needed.
- [Copy](references/copy.md), [platform constraints](references/platforms.md) and [review checklist](references/checklist.md).
- [Composition](references/style.md), [type](references/typography.md) and [components](references/components.md).
- [Tools](scripts/) and [builder tests](tests/). Russian product copy, quoted marketplace terms and matching rules are retained as locale-specific examples and test data.

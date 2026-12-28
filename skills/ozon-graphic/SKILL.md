---
name: ozon-graphic
description: "Создание, правка и разбор изображений для карточек товаров по реальным фото. Главное фото, инфографика, галереи и A/B-варианты для Ozon, Wildberries (WB), Яндекс Маркета и без указания площадки. Исключи отдельное описание товара, вёрстку интернет-магазина и общую инфографику."
---

# Ozon Graphic

Design for immediate recognition at a catalogue width of 240 px. Give the buyer one clear reason to look closer. Use the user's language for copy and delivery. Keep originals intact. Respect the project's working and delivery directories. For new work use `cards/<slug>/` under the working directory. Keep editable sources, assets and any `design.json` there, separate from release folders. Resource paths below start at the skill directory.

## Select the workflow

Identify the exact product and variant, platform, category, image slot, requested sizes, wording, brand requirements and files. Read the existing project before a new slide or revision. Preserve approved decisions and check that the SKU still matches.

| Request | Action |
|---|---|
| Audit or copy review | Use [revision.md](references/revision.md). Report visible problems and specific corrections. Stop before production. |
| Revise | Inspect the existing render and editable source first. Work on a copy, constrain the change and compare before and after. See [revision.md](references/revision.md). |
| Adapt | Preserve identity and facts. Recompose the source for the destination, including the clean cover or a different aspect ratio. |
| Create | Choose the slot below, then design from the actual photo and brief. |
| Series | Plan each buyer question, source and new view, detail or fact. Order slides per destination. Keep an extras-only request scoped to extras. See [series.md](references/series.md) for shared style, SKU evidence and batch rendering. |
| Variants | Only when requested, design alternatives for the same SKU and slot. Compare them at equal width. Keep alternatives outside the same upload sequence. See [art-direction.md](references/art-direction.md). |

For a requested competitor review use supplied material or authorized research. Describe visual patterns and opportunities. Keep competitors' assets and unverified claims out of the card.

## Decide what can be made

- Inspect each photo visually. Check small print, edges, openings, handedness, quantity and packaging. Use `python "<skill-dir>/scripts/imginfo.py" photo.jpg` for oriented dimensions and visible bounds. For difficult inputs see [color.md](references/color.md).
- Assess inputs **per slide**. A whole-product shot is needed for a new main image. A genuine close view may be sufficient for a detail. If a photo is missing, ask for that specific view, preferably sharp, on a simple light background and at least about 1000 px on the long side. Finish independent supported slides and report gaps. Never invent, draw, duplicate, mirror asymmetric goods, substitute stock or generate an unseen angle.
- Before writing copy read [copy.md](references/copy.md). Verify each statement against the seller's data for this SKU, a legible marking or an unambiguous visible feature. Lead with the answer that most affects the buyer's choice. Omit unsupported claims. Resolve conflicts essential to identity, safety or the slide before producing it.

## Choose the slot

Use [platforms.md](references/platforms.md) for category limits, dated sources and overlay zones. Check current official guidance if compliance is requested. Separate marketplace rules from design defaults.

| Destination | Composition | Single build flags |
|---|---|---|
| Standard Ozon main | Large product, short name, zero to three distinct verified facts | `--market ozon` |
| WB first image by default, Ozon Select main | Whole product centred on a clean neutral background, no added lettering, badges or decoration | `--cover --market wb` or `--cover --market ozon` |
| Yandex Market main | Clean white background, verify the visible product fills at least two thirds of the frame | `--cover --market yandex` |
| Ozon Fresh main | Real packaged product on a light field. Require the packaging shot and a separate square source | `--cover --market ozon --size square` |
| Additional image | One question about the product. One view or a few related points may answer it | `--market` for the destination |
| Off-market poster | Expressive treatment when requested | `--market none` |

Default to 1200 × 1600. Use 1200 × 1200 for Fresh mains. With no platform use `--market all`. For a universal main image choose a clean white cover where compatible. For an unspecified infographic produce a single restrained design. The market flag chooses audit zones only. Check category, final dimensions and byte limits separately, including after a resize.

On a main image judge the actual product at 240 px. Transparent padding, the scene and shadows can make its box look deceptively large. Protect the outline, the detail that distinguishes this variant and every included part. If hiding the copy leaves a small or off-centre product, reframe the cover independently.

## Compose and build

1. For a new infographic choose a direction using [art-direction.md](references/art-direction.md). Consider alternative ideas internally when useful. Fit the real silhouette using [composition.md](references/composition.md) and the matching [layout example](references/layouts.md). Set [type](references/typography.md) and [colour](references/color.md) deliberately. Skip styling recipes for clean covers.
2. Prefer a good transparent PNG or the supplied scene. When a cutout is needed use `cutout.py photo.jpg -o product.png --check`. Add `--kit` for sets or fine detached parts. Inspect the sheet on all three backgrounds. See [components.md](references/components.md) for edge corrections, licences, icons, fonts, glass and effects.
3. For a **new** source only, copy [starter.html](assets/starter.html) to `card.src.html` or use `series.py new` with an approved design. Set `:root`, `data-layout`, photo, alt and verified fields. Delete empty blocks and unused imports. Match CSS dimensions to `--size`. Keep dependencies beside the source. Use reviewed local scripts and `data-embed` for scripts and stylesheets.
4. Keep `img[data-product]` outside all `data-layer="info"` wrappers. Add `data-required` to each indispensable product image, including individual kit parts. Wrap all added information and decoration. Mark each plaque, badge or icon backing with `data-zone-check`. Reset background, framing and painted copies independently under `html[data-cover]`. Never bypass a fact collision.
5. Run only requested variants. Use a distinct stem for revisions. With repeated claims link verified facts to the SKU. Build tracked claims through [series.py](references/series.md#keep-facts-consistent-across-revisions), including exports to multiple markets. Otherwise use `export.py` for one source across markets. Use `--organized` for batch delivery.

```sh
python "<skill-dir>/scripts/build.py" card.src.html --market ozon --production
python "<skill-dir>/scripts/build.py" card.src.html --market wb --cover --production
```

Production requires a visible marked product, proportional resizing and separate failure diagnostics. It is automatic for `html[data-zcode-design]` and batches. Single builds write standalone HTML, PNG and a 240 px thumbnail. `--cover` adds `.cover` to default stems. `-o` specifies the exact stem or PNG path. `--jpg` adds JPEG. Use `--out-size 900x1200` to resize proportionally. Recompose for a new ratio.

## Review and delivery

Follow [checklist.md](references/checklist.md). Compare each actual thumbnail and full image with the photo. Use the visual criteria to prioritise fixes and inspect the final result. Treat a failed build as a diagnostic. For batches review the files selected under `upload/<target>/`. Link requested files by destination and slot. Include source location, dimensions, audit outcome, visual checks, limitations, missing inputs and required credits. A local preview cannot verify moderation or sales performance.

## Environment

Python 3.10+, Pillow, NumPy, Playwright and Chromium. For setup use `python -m pip install pillow numpy playwright` and `python -m playwright install chromium`. Segmentation additionally needs `onnxruntime` and a model. SciPy assists optional cleanup. Cache under `%LOCALAPPDATA%/ozon-graphic/cache`. For setup issues use `scripts/doctor.py`, with `--net` only for network diagnostics. After builder changes use `python -B -m unittest discover -s "<skill-dir>/tests"`.

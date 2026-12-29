# Project style, galleries and exports

The optional flags `--direction`, `--light` and `--icons` in `series.py init` save the actual creative choices in the project JSON. Use these commands from the card's work folder, substituting the actual path to each script. Keep original photos and editable sources together. Use a fresh output directory for every batch. Do not render during an audit-only request.

## Plan the sequence

For each requested slot identify the destination, buyer question, exact input and new view, detail or verified fact. Use the most useful available view first. On the first specs slide prefer actual measurements and units when supplied. A clear product detail can stand alone. Avoid repeated claims, manufactured angles or repeated subjects that imply extra quantity. [Source missing or low-resolution views](color.md#source-a-product-photo) together for the exact variant and check [missing specifications](copy.md) before reporting gaps. Continue with independent slides.

Read the order separately for each destination. A clean cover can hide the only statement of a key fact. Move that fact to the earliest suitable extra when the gallery needs it. For example, if an Ozon main shows “500 мл” and the WB cover hides it, use a supplied close-up of the capacity marking on a WB extra. If only the cover was requested, keep the scope to that cover.

- For a complete gallery put the chosen `main` or clean `cover` first for that target. The exporter preserves order. It never promotes a later main. An extras-only batch starts at `01-extra` within its own folder. Identify the intended positions in the existing gallery when known.
- `series.py check` and `build` report `gallery-order` when a later slot is `main` or `cover`. The message gives the project slide and the position in that target's folder. Reorder the plan if needed. A clean secondary view can stay there. This advisory leaves `--strict` scoped to style mismatches.
- For requested alternatives use separate output directories or a comparison sheet. Keep each ready-to-upload sequence limited to one selection per buyer-facing slot. Retain linked facts in each variant's plan.

## Keep the project style

For new design work preserve the project style next to its sources. If an approved `design.json` already exists, read it first. Never regenerate over it. Create one from the approved source, including additional sources in delivery order when available.

```sh
python "<skill-dir>/scripts/series.py" init card-01.src.html card-02.src.html --target ozon
python "<skill-dir>/scripts/series.py" new design.json card-03.src.html
python "<skill-dir>/scripts/series.py" check design.json
python "<skill-dir>/scripts/series.py" build design.json -o gallery --jpg --organized
```

- `init` accepts one or more HTML sources. It reads literal shared CSS variables from the first source's `:root`. Record any custom choices manually. Use `--design` for a different JSON path, `--first extra` for a gallery of secondary images or `--first cover` to force a clean first image.
- `new` creates an empty, editable source with the saved colours, shadows, font stacks, spacing and radii. The optional `finishes` array carries the first source's explicit `data-gradient`, `data-fill` and `data-shadow` choices into the starter. Older projects can add these names to enable the corresponding effects. Reconsider the fit of each effect on the new image. Position, dimensions, headline size and facts belong to the new shot. Supply licensed local files for custom faces. The command leaves the approved JSON unchanged.
- Edit `slides` in the project JSON to add, reorder or adapt images. Each entry has `source` relative to the JSON, `target`, `slot` and `size`. Optional `out_size` is proportional. A single source may have distinct destinations and roles. Check the plan against the brief before building.
- `check` compares declared style values on non-cover slides and validates the export plan. A `canvas-size` warning identifies literal `--w` and `--h` values that disagree with the planned source size. Review overrides before rendering. `--strict` blocks shared token mismatches only. A cover may use its own field. `build` includes the same check.
- The default target `all` gives a universal clean main. For an infographic with no named marketplace use `--first extra` with `--target all` for shared zones and the full information layer. For the first image of a standard Ozon gallery use `--target ozon`. Subsequent slots default to `extra`.

## Keep facts consistent across revisions

For a series with repeated claims, use one project per SKU. Add the optional fields to the existing version 1 design or start a new one with the seller's variant ID. Leave unknown details out. A style-only project needs no additional setup.

```sh
python "<skill-dir>/scripts/series.py" init card-01.src.html card-02.src.html --target ozon --sku T500 --product "Термос" --audience "Туристы"
```

The SKU option creates empty `facts` and `fact_ids`. Keep the existing style keys and all slides. An example of the relevant fields for a single slide follows.

```json
{
  "sku": "T500",
  "facts": {
    "volume": {"value": "500 мл", "source": "T500-label.jpg, маркировка на дне", "verified": true}
  },
  "slides": [
    {"source": "card-02.src.html", "target": "ozon", "slot": "extra", "size": "1200x1600",
     "question": "Какой объём у термоса?", "fact_ids": ["volume"]}
  ]
}
```

- Verify the value and its scope using [copy.md](copy.md) before setting `verified` to `true`. Keep disputed facts unused with `verified: false` or `conflict: true`. Optional `sku` on a fact or slide and `data-sku` on the HTML must match the project. `new` adds that HTML attribute when the project has a SKU.
- For exact text use `<span data-fact="volume">500&nbsp;мл</span>`. Every marked occurrence links automatically. `check` and `build` compare literal text with decoded entities and normalized spaces. A clean cover ignores markers in hidden `data-layer="info"` blocks. Declare `fact_ids` for other dependencies such as paraphrases, diagrams or packaging print. Explicit links apply even on covers.
- Before revising a value run `python "<skill-dir>/scripts/series.py" impact design.json volume`. Omit the ID for all linked slides. The report works with stale text or unfinished dimensions. It needs a readable HTML source, target and slot for each slide. Restore dimensions and update every affected source before `check` or `build`. Links require a verified value, a source and a matching SKU even without `--strict`. Inert `<template>` content is skipped. Declare `fact_ids` for values inserted at runtime. Review the actual image, evidence, unmarked wording and package print.

## Adapt one source for different destinations

```sh
python "<skill-dir>/scripts/export.py" card.src.html --targets ozon wb yandex --slot main --jpg --organized -o release
```

| Option | Behaviour |
|---|---|
| `--targets` | `ozon`, `ozon-select`, `ozon-fresh`, `wb`, `yandex`, `all`. Choose only requested destinations. |
| `--slot main` | Standard Ozon retains the infographic. The other targets select a clean cover. Verify real packaging and independent framing before building. |
| `--slot cover` | Clean version for every selected destination. |
| `--slot extra` | Retains information layers and audits the requested marketplace zones. |
| `--size` | Source dimensions. Uses literal pixel `--w` and `--h` in the source when present, else defaults to 1200 × 1600. |
| `--out-size` | Resize at the original ratio. A different shape needs a separate source. Fresh mains need a packaged shot and square layout. |

## Deliver a batch

Both batch commands use the production audit. A failed job stops the batch and leaves previous releases untouched. Rendered audit failures go to a separate `diagnostics/failed-*/` beside the requested release directory. Correct the cause or select the supported subset and report gaps. When using tracked claims, build through `series.py`. Direct `export.py` and `build.py` do not read project evidence.

Each release contains `manifest.json` and `upload/<target>/` with one raster per slide, numbered in project order separately for each target. The default is PNG. With `--jpg`, JPEG is selected when it fits the byte limit, with PNG as fallback. A batch without a suitable format for every slide stops. An `all` target stays in its own folder. It does not create three platform-specific layouts.

Use `--organized` on `export.py` or `series.py build` for these additional folders. The same structure works for a single image, for example `python "<skill-dir>/scripts/export.py" card.src.html --targets ozon --slot main --organized -o release`.

| Folder | Contents |
|---|---|
| `sources/` | Standalone HTML for each rendered variant. Keep the original editable HTML, local assets and project JSON in the work folder for revisions. |
| `previews/` | Thumbnails made from the selected format, `review.png` for multiple images and other formats within the limit in `alternates/`. |
| `diagnostics/` | Audit logs and any oversized alternatives. |

Without `--organized` the original flat files and `review.png` remain available alongside `upload/`. In the manifest, `source_path` identifies the editable input and `upload` identifies the selected raster. Paths are relative to the release root when possible. `within_byte_limit` lists formats at or below 10,000,000 bytes. Read the logs, inspect the actual files and verify category limits with [the checklist](checklist.md) before delivery. No files are sent to a marketplace.

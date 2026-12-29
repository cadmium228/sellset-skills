# Build and visual review

For critique without production use [revision.md](revision.md). For every exported variant, check the actual raster and thumbnail and read the audit. Fix material failures before delivery. A passing DOM audit cannot verify facts, licence terms, authentic printing, moderation or product identity.

## Interpret the report

Use `--production` for deliverables. It is automatic on the starter's `html[data-zcode-design]` and in batches. A failed build exits 1. A single production render that fails the audit writes only to `diagnostics/failed-*/`. Earlier exports stay intact. Errors before rendering can leave no new files. A legacy single build without either switch or marker can also leave a diagnostic PNG at the requested path on first failure. Check the current exit status and reported paths.

| Message | Action |
|---|---|
| `canvas-size`, `page-overflow` | In a series plan, compare the declared CSS dimensions with the intended source size and any overrides. For a rendered failure, match the actual canvas origin, padding and CSS dimensions to `--size`. |
| `aspect-ratio` | Production and batch builds reject mismatched ratios. Recompose for the target shape. A legacy single build may add white padding with a warning. |
| `missing-product` | All marked images are hidden, empty, broken or outside the frame. Restore the correct photo and layer placement. |
| `unmarked-product`, `missing-required-product` | Production needs a visible `img[data-product]`. Check that each mandatory photo has both `data-product` and `data-required`. Restore missing parts in the correct composition. For a photo grid used as a clean cover, supply a genuine whole-product or group shot in its own source. |
| `product-alpha`, `product-crop`, `product-small` | Check the silhouette, boundaries, clipping and optical size. Confirm that each required component is recognisable. A deliberate detail crop can be appropriate on a secondary slide. Inspect occlusion by other layers, masks and objects in a single photograph manually. |
| `cover-text`, `cover-overlay` | Added text or marked graphics remain. Put the entire decoration under `data-layer="info"` and inspect the canvas, icon and photo pixels separately. |
| `clipped`, `off-canvas`, `off-canvas-box` | Find the clipping parent, shorten copy or reposition. Include icon and backing edges. |
| `broken-image`, `font-error`, `external-request`, `js-error` | Check dependencies, weight availability, paths, names, embedded resources and scripts. The delivered HTML must work offline. |
| `banned-text` | Inspect the matched phrase in context. Correct promotions and unsupported claims. Limit `text-ok` to genuine quotations. See [copy.md](copy.md). |
| `overlay-zone`, `wb-top-strip` | Text or a marked box lies under a possible interface overlay. Check the full backing, unmarked decoration, pointer and product feature. |
| `safe-zone` | The default warning margin is 48 px. Aim for 96 px text margins at 1200 wide. |
| `overlap`, `text-overflow-box` | Correct layout and wrapping before shrinking type. Reserve `overlap-ok` for intentional decorative overlaps. |
| `small-text`, `low-contrast`, unverified contrast, system fonts | Inspect individual fragments, especially units and qualifiers. A 20 px label at 1200 px width scales to about 4 px at 240 px. The estimated size uses CSS type size, which differs from the actual letter height. Check the real thumbnail, Cyrillic glyphs and the weakest part of the background. |
| `glass-unsupported`, `upscaled-image` | Inspect the fallback or softness. Simplify effects or obtain a sharper source when useful detail is lost. |
| `file-size` | A single `build.py --production` can finish with this warning. Check bytes and category dimensions on the selected output. If needed, try JPEG, then a smaller proportional size within limits. Never pass an oversized file as upload-ready. |
| `gallery-order` | Review the indicated position in that target's folder. See [sequence planning](series.md#plan-the-sequence) for extras, clean secondary views and A/B options. |

## Visual pass

1. **First glance.** At 240 px identify the item before reading small text. Can you read the headline and the decisive fact with its unit? Remove distractions, strengthen separation or give the photo more room. Check the design fits the buyer, product and brand.
2. **Composition.** Inspect optical balance, negative space, baseline alignment, cropping, lighting and the intended reading order. If ornament is the first thing you notice, simplify it. Protect the important feature and the full backing of each fact.
3. **Photo fidelity.** Compare the full PNG and any delivered JPEG to the original. Check the exact variant, colour, count, labels, openings, fine edges, seams and accessories. Avoid halos, softened areas, repeated items and distorted geometry. The builder sees the embedded file. Compare the [original product pixels](color.md#source-a-product-photo) with the placement even if an intermediate enlargement produced no warning. If the result is soft, seek a sharper original first. Disclose any remaining enlargement and source limitations.
4. **Information.** Confirm the SKU, claims, quantities, units, qualifiers, exclusions and spelling. For a [rich infographic](composition.md#rich-infographic), check that the main fact stands out at 240 px and supporting groups are easy to scan. Use available evidence and space for missing buyer information. Remove decorative duplicates and keep clean covers free of added content. Each gallery slide must add a useful decision, angle or detail. Check consistency of scale, light, type and colours across the series.
5. **Main image.** Trace the outer contour and each required piece in the final raster. Check the defining feature against the catalogue overlays. For a transparent cutout, use [scaled visible bounds](components.md) to estimate the span. For opaque scenes inspect the product directly. A CSS box, background or shadow can overstate coverage. If a numeric rule's measurement basis is unclear, report the observed framing and leave compliance unconfirmed. On clean covers expect `text: none`. Remove stray graphics and painted copies. Preserve authentic printing and check the required packaging and background.
6. **Final output.** Fix structure first, spacing second, decoration last. Rebuild affected variants after a material edit, inspect the final images and verify their dimensions and bytes. Disclose any unresolved warnings and limitations.

## Compare and improve

First exclude any result with an incorrect SKU, altered product, misleading quantity, unsupported claim, failed audit or unresolved placement requirement. No visual score can compensate for these. For a new design or requested visual comparison, use the following weights to prioritise revisions. Judge the actual thumbnail first, then the full raster. For a narrow edit concentrate on the changed area and its effects.

| Criterion | Weight | What a strong result shows |
|---|---:|---|
| Recognition | 25% | The item, orientation and distinguishing feature are immediately clear. |
| Hierarchy | 20% | Attention flows from the item to the most useful information. Nothing unrelated wins the first glance. |
| Legibility at 240 px | 20% | The decisive words, value, unit and conditions read together. |
| Composition | 15% | Scale, crop, alignment and whitespace fit the silhouette and marketplace overlays. |
| Distinctiveness | 10% | Light, colour and framing highlight something specific to this product. |
| Consistency | 10% | Type, colour, light and scale feel coherent with the brief and related slides. |

When comparing close choices, rate applicable criteria from 0 (fails) through 2 (works with effort) to 4 (clear on first glance). Omit inapplicable rows, such as text legibility on a clean cover. The score out of 100 is `100 × sum(weight × rating) / (4 × sum(applied weights))`. Use the largest weighted shortfall to choose a concrete edit, then review the changed output. For example, if “8” survives but “до” disappears, enlarge the qualifier or reduce the numeral and review both together. Keep scores internal unless requested. They describe design judgement and cannot predict sales or moderation.

## Optional local diagnostics

Run these only when they help the review. Each writes a separate PNG. Keep them out of upload files. Choose `-o` for a custom path or `--replace` to update a previously generated diagnostic.

```sh
python "<skill-dir>/scripts/preview.py" card.png --market ozon
python "<skill-dir>/scripts/compare.py" card-a.png card-b.png --width 240 --columns 2
```

`preview.py` shows the clean raster and colour-coded zones from the builder. `--market all` separates WB's top strip from the Ozon/Yandex zones. Use `--beside` with actual local neighbour files only when available and appropriate. A preview simulates placement, with no live test or sales prediction. `compare.py` preserves order and aspect ratios at equal width.

## Handoff

For batches open each `manifest.json` entry's `upload` path and its thumbnail. Resolve any material warning, including an interface collision on a fact, before handing over the folder. Check actual category rules and file limits. Map requested files to slot and destination. Include source location, final dimensions, checks actually performed, audit outcome, omissions, disputed facts, credits and remaining limitations. For externally sourced material, link the photo and supporting specifications and flag any unclear usage rights. Keep licence notices, `CREDITS.txt`, diagnostics and project files outside `upload/`. Never use the folder name alone as evidence of approval.

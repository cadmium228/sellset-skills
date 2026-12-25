# Build and visual review

## Read the build report

`result: FAIL` after audit means exit 1. A PNG may still exist for diagnosis. Invalid arguments, missing assets or dependency errors can stop the build before a new PNG is written; never treat an old file as today's result. Warnings don't block export. Fix them or explain why they are acceptable for this particular output.

| Message | Action |
|---|---|
| `canvas-size` (fail), `page-overflow` (warn) | Match the `.card` origin and CSS dimensions to `--size`; check padding and content outside the canvas. |
| `aspect-ratio` (warn) | `--out-size` has stretched the pixels. Change the source layout and `--size`, then export at that ratio. Do not deliver distorted product geometry. |
| `cover-text` (fail) | Added DOM text survived `--cover`. Mark the whole overlay `data-layer="info"`. `text-ok`, `data-decor` and `skip` don't turn visible text into a clean cover. |
| `clipped`, `off-canvas` (fail) | Find the clipping ancestor or out-of-frame text. Shorten copy, move the block or enlarge the usable width. |
| `broken-image`, `font-error`, `external-request`, `js-error` (fail) | Check paths and font weights. Embed dependencies, fix console errors, then rebuild offline. The initial bundler may need network access; the final HTML must not. |
| `file not found`, `icon not found` | Resolve paths relative to the source. Search real icon names with `icons.py search`. |
| `banned-text` (fail or warn) | Read the matched wording and surrounding quote. The builder checks full visible text blocks, not just the short labels used for layout messages. Replace promotions with supported facts. Scope `data-audit="text-ok"` to an actual quote only; report the exception. See `copy.md` and `platforms.md`. |
| `overlay-zone` (warn), `wb-top-strip` (info) | Check the whole plaque and the product's identifying detail, not only its glyphs. No key content under UI. `overlay-ok` is not for facts. |
| `safe-zone` (warn) | Audit default is 48 px; aim for 96 px text margins at 1200 wide. |
| `overlap`, `text-overflow-box` (warn) | Check the ink against adjacent blocks and its parent. Fix alignment or wrapping before reducing type. Only deliberately layered decorative type may use `overlap-ok`. |
| `small-text`, `low-contrast` (warn) | Default warning below 26 px. Aim for ≥28 px secondary text and much larger key facts. Use ≥4.5:1 contrast for small text and ≥3:1 for large type. |
| `contrast: N ...`, `system fonts in use` | Check text on gradients, photos and glass by eye; verify Cyrillic glyphs and the embedded font weights. |
| `glass-unsupported`, `upscaled-image` (warn) | Inspect CSS fallback or softness. Remove the effect if essential detail is lost; get a larger original if necessary. |
| `file-size` (warn) | Check the actual final file against the target limit. `--jpg` adds a JPEG, not a guarantee of its size. |

`--market` selects zone checks only. The audit inspects the rendered DOM **before** output resizing. It cannot establish truth, crop quality, full plaque bounds, contrast on every background, or the contents of image pixels, canvas, SVG paths or generated CSS text. A passing result is not a moderation guarantee.

## Review each requested variant

1. **Open the 240 px thumbnail first.** Can you identify the product immediately? On a text card, can you read the name and strongest differentiator, including its unit? If not, remove competing words, enlarge the decisive element or simplify the background. A clean cover should have no added text.
2. **Compare the full PNG with the source.** Same variant, colour, count, connectors, logo orientation, seams and accessories? No broken strap, missing part, erased opening, fringe or distorted shape? Check sharpness at output size. Judge visible mass, not the image box: width for a horizontal object, height for a tall one, the whole arrangement for a kit.
3. **Check the role.** Main infographic: short name and at most three distinct verified facts, no minimum. Secondary slide: one buyer question, no reused filler. Series: each file earns its place and shares the palette, light, type and spacing. Match every claim to a source, including units, quantities, conditions and spelling.
4. **Check geometry.** No word obscures the product. Edges and gaps align. Keep whole panels clear of the heart and bottom zones (from y ≈ 1290 at 1600 high on Ozon/Yandex). Check WB's top strip if relevant. Keep a callout's dot on the correct detail. A compact stat needs no extra height below its caption.
5. **Check finish only where used.** One accent, one icon family, consistent light. On a poster, the product crosses in front of the headline without destroying the word. Glass needs visible refraction and readable text. Glow should not soften edges. Tilt shift needs a crisp focus band, blurred ends and a readable subheading on the brush mask. See `components.md` for specific settings.
6. **Check the clean cover separately.** `--cover` writes `card.cover.html`, `card.cover.png` and `card.cover.thumb.png` by default. Expect `text: none`. Inspect for a ghost badge, leftover canvas, added logo, unbalanced hero or empty photo. Only authentic print in the photo remains. Verify the background and framing for the platform. Fresh: packaged item and square canvas. Yandex: white field and sufficient coverage.

Fix structure first, then spacing, then polish. Rebuild from the source and reopen both images after the final edit. Check pixel dimensions, byte size and requested formats on disk.

## Handoff

Link each requested file by marketplace and slot. Give source location, dimensions, what was actually checked, audit results and any unresolved warnings. Name omitted or disputed claims and missing views. Include required credits from the asset licences and `CREDITS.txt`. Do not claim an in-app test unless performed.

Example (only use the values actually verified):

> Ozon main image: [PNG](card.png), 1200 × 1600. Wildberries first image: [clean cover](card.cover.png). [Editable source](card.src.html). I checked both images and thumbnails. The audit returned no errors or warnings. I omitted capacity because only the filename mentioned 30 L. Confirm the final crop in the marketplace app.

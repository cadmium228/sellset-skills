# Photo quality, colour and light

Use `imginfo.py photo.jpg product.png` to inspect several inputs together. It reports low resolution from the visible alpha bounds when available and continues past unreadable files with a nonzero final status. When comparing shots or investigating softness, run `quality.py photo.jpg product.png`. For colour choices run `palette.py product.png` on a clean cutout. Both accept `--json`. Keep the original photo available for visual comparison.

- On transparent photos the palette weights visible pixels by opacity. The quality report exposes the alpha bounds and fill where known. A rectangular opaque file includes its background. A transparent border alone does not prove a clean cutout.
- Contrast uses luminance percentiles and sharpness uses local variation of the Laplacian. Compare similar crops and scales. Texture, noise and sharpening can increase that number. A white studio backdrop can increase near-white area without clipping the product. Inspect logos, edges, print and highlights visually before rejecting a photo.
- Check phone orientation before cropping. Measure after EXIF rotation. Use `cutout.py --kit` when a smaller separate component is part of the offer. See [components.md](components.md).

## Source a product photo

Start with the user's files. When a view is missing, soft or too small, automatically look for a sharper original before asking, unless the user restricts sourcing. Keep an approved shot unless the user authorises a replacement.

- Search only with public model details. Keep private briefs, seller files and internal IDs local. Use Parallel MCP `web_search` for the model and manufacturer's media library, `image_search` for the variant and angle, and `web_fetch` to check source pages and usage terms. Use Exa only if Parallel fails, is unavailable or gives insufficient results. When neither can verify the item, state the gap and use approved inputs. Use no other providers, browsers or shell commands for public web research.
- Prefer authorised brand assets. Search by model code, regional name, finish and view. If results are small, follow links to the manufacturer's gallery or press kit and try the model's original language. Save full-resolution files in the project, separate from cropped or resized derivatives. Skip search thumbnails, watermarks and other sellers' photos.
- Compare available originals. First match markings, colour, openings, accessories and view to the exact SKU. Then favour sharp edges, legible detail and the largest usable product area. Verify claims separately using [copy.md](copy.md). Check commercial reuse and editing rights. Keep source and original image URLs, licence and required credits with the project. Public visibility alone grants no rights.
- Measure the product itself after EXIF correction, before layout rotation, padding or resampling. Exclude background and shadows. A 1408 × 800 scene may contain just 300 × 620 usable pixels. Aim for at least one native pixel per output pixel on both axes at the planned unrotated placement. Inspect fine detail at full size. Enlarging a cutout adds no detail.

If a smaller exact match stays sharp, adapt the framing and disclose the limitation. If no usable match is available, report the limiting factor and request only the missing view, native size or permission. Finish supported slides and include source links and required credits in delivery.

## Palette

The suggested CSS pairs include contrast ratios for solid fills. Start from approved brand colours, then product colours. Choose the background to separate the important edges, even on a dark product against a dark field. Keep a consistent ink, paper and one accent unless the brief calls for more. For a neutral product choose a deliberate contrast with the surrounding field. Keep the original product colour unchanged.

Use ≥4.5:1 for normal text and ≥3:1 for large type as design thresholds. A passing solid pair cannot guarantee the same contrast over a photo, translucent surface or gradient. Inspect the weakest spot under the text at final size. Improve local contrast or place a quiet backing behind the information.

## Light

Infer the direction and softness from the photo. Coordinate shadows, surface reflections and any added light. Use a subtle contact shadow for grounded objects. Avoid invented reflections and highlights that change material or shape. On a clean cover remove decorative lighting and keep the required field. Preserve light direction and comparable exposure throughout a series.

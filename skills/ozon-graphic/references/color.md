# Photo quality, colour and light

Use `imginfo.py` first. When comparing input photos or investigating softness, run `quality.py photo.jpg product.png`. For colour choices run `palette.py product.png` on a clean cutout. Both accept `--json`. Keep the original photo available for visual comparison.

- On transparent photos the palette weights visible pixels by opacity. The quality report exposes the alpha bounds and fill where known. A rectangular opaque file includes its background. A transparent border alone does not prove a clean cutout.
- Contrast uses luminance percentiles and sharpness uses local variation of the Laplacian. Compare similar crops and scales. Texture, noise and sharpening can increase that number. A white studio backdrop can increase near-white area without clipping the product. Inspect logos, edges, print and highlights visually before rejecting a photo.
- Check phone orientation before cropping. Measure after EXIF rotation. Use `cutout.py --kit` when a smaller separate component is part of the offer. See [components.md](components.md).

## Palette

The suggested CSS pairs include contrast ratios for solid fills. Start from approved brand colours, then product colours. Choose the background to separate the important edges, even on a dark product against a dark field. Keep a consistent ink, paper and one accent unless the brief calls for more. For a neutral product choose a deliberate contrast with the surrounding field. Keep the original product colour unchanged.

Use ≥4.5:1 for normal text and ≥3:1 for large type as design thresholds. A passing solid pair cannot guarantee the same contrast over a photo, translucent surface or gradient. Inspect the weakest spot under the text at final size. Improve local contrast or place a quiet backing behind the information.

## Light

Infer the direction and softness from the photo. Coordinate shadows, surface reflections and any added light. Use a subtle contact shadow for grounded objects. Avoid invented reflections and highlights that change material or shape. On a clean cover remove decorative lighting and keep the required field. Preserve light direction and comparable exposure throughout a series.

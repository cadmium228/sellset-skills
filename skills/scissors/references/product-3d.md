# 3D product photography, lighting, and markings

Before building the sequence, compose **one strong frame with the actual material and lettering**. Judge the image on its own merits, regardless of light or polygon counts. Then check the most challenging angle, a close-up, and a short move between them. For a continuous orbit, pay particular attention to the moment a highlight crosses the lettering.

## 1. Light the product first

1. Pick an angle that reveals the shape and material. Temporarily disable post-processing, extra lights, and bright surroundings. Start with one large rectangular light above and to the side. Rotate it until a **gradient from light to shadow** runs across the form. Keep a visible bevel on the edges. Inspect the object without titles and in grayscale.
2. Assess the shadow side. If details disappear, bounce back some light with a reflector or add a weak fill. If everything looks equally bright, remove the fill or place a black flag to create a dark stripe in the reflection. Use a narrow rim light only along edges that blend into the background. Avoid outlining the object with a glow. Keep a distinct shadow between parts. A standing product needs a contact shadow directly under its support.
3. **For metal**, position a long bright panel beside a dark panel so the reflection traces the curvature and bevel. **For glass**, leave a clear area to see through and separate the edge reflections. Keep white glare and artificial concentric stripes off the lens. **For matte plastic**, soften the light source and preserve the texture. The materials should remain distinguishable under the same lighting, even without color differences.
4. Compare two previews at the same camera position and exposure, one with just the key light and one with the adjustment. Keep the adjustment only if it clarifies the silhouette, material, or lettering. During rotation, check for flicker and highlights that wash out the engraving. Adjust light position, angle, and size before power and exposure. If only the background looks better, the product still needs lighting work.

## 2. Make the lettering part of the model

- Preserve actual brand markings. For an original model, start with **Onest Medium/SemiBold (500–600)** or another proven sans serif such as Manrope. Use one family and one or two weights. Give the name more prominence than functional labels. Avoid random serial numbers, repeated scales, and invented specifications used as filler.
- Typeset complete lines with kerning. Never insert spaces to spread letters apart. For a ring, use text on a curve, a UV decal, or place letters along the arc using **actual glyph widths and pair spacing**. Check the reading direction on the lower arc, optical centering, and spacing around numerals, the decimal comma, and units. Equal angular steps for `I`, `W`, and a space ruin the spacing.
- Use a material mask or decal for printing. For engraving, choose bump mapping, normals, or geometry to suit the close-up scale. Attach the mark to the **moving part** so that it follows the curvature, passes behind neighboring parts, and responds to light. Eliminate z-fighting, floating letters, mirrored text, stretched UVs, and emission from ordinary paint. An on-screen label cannot fix poor engraving.
- Check a close-up crop at full resolution and the entire frame at phone size. The main label must be readable during the hold. Otherwise, remove secondary lines or adjust the angle, light, type size, or weight. Check fine scale marks for moiré, including after encoding.

## 3. Load the actual font in Blender

A Remotion web font has no effect on Blender Text. Replace `Bfont` and avoid relying on a variable font’s default weight. Use a suitable static TTF/OTF if available. Otherwise, run the following example in Git Bash from the edit root, substituting **every character in the actual markings** for the sample string. This requires FontTools and a variable font. The command looks for a user-installed copy of Onest on Windows, then the bundled Manrope. It leaves the original intact and downloads nothing.

```bash
python -I -X utf8 - "$S" 'ОПТИКА 50 мм 1:1,4 Ø' <<'PY'
import os, sys
from pathlib import Path
from fontTools.ttLib import TTFont
from fontTools.varLib.instancer import instantiateVariableFont

sources = [Path(sys.argv[1]) / 'assets/example/public/fonts/Manrope.ttf']
if os.getenv('LOCALAPPDATA'):
    sources.insert(0, Path(os.environ['LOCALAPPDATA']) / 'Microsoft/Windows/Fonts/Onest-VariableFont_wght.ttf')
for path in sources:
    if not path.is_file():
        continue
    with TTFont(path) as font:
        missing = set(sys.argv[2]) - set(map(chr, font.getBestCmap()))
        if missing:
            print(path.name, 'missing glyphs:', ''.join(sorted(missing)))
            continue
        face = instantiateVariableFont(font, {'wght': 600}, updateFontNames=True)
        dest = Path('assets/fonts') / (face['name'].getDebugName(6) + '.ttf')
        dest.parent.mkdir(parents=True, exist_ok=True)
        with dest.open('xb') as out:
            face.save(out)
        print(dest.resolve())
        break
else:
    raise SystemExit('Choose a different font that covers all required characters.')
PY
```

If the user requires a specific font, disable automatic substitution. Check Cyrillic, `Ё`, `Ø`, `°`, `∞`, and any other characters **actually used**. Cyrillic coverage alone does not guarantee every scale symbol. In `bpy`, apply the selected absolute `font_path` to the Text object `label` as follows.

```python
face = bpy.data.fonts.load(str(font_path), check_existing=True)
label.data.font = face
if not face.packed_file:
    face.pack()
```

Embed a font only if its license allows it. Keep attribution and the license for the exact font selected. Do not ship Manrope’s license with Onest. Reopen the `.blend` file and verify the font assignment. If handing off a decal, check that it is packed as well.

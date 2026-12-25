# Assets, screenshots, and 3D models

Start with what the user and the project already have. Download or generate assets only if the video would otherwise suffer or the user explicitly asks for them.

## Source priorities

1. A file supplied by the user or an asset from their project. Do not substitute a similar image.
2. An official brand kit, logo, or screenshot from the project itself.
3. Official documentation, the product website, a press kit, or a public page.
4. A trusted source of openly licensed assets (Poly Haven for 3D, freely licensed fonts, open icon sets). Record the license and link.
5. A generated diagram or typographic layout if no real image is available and it accurately explains the idea without inventing an interface.

Download files into the project (`public/`, `assets/`, `public/models/`). Do not hotlink assets at render time. Keep `manifest.json`, `sources.json`, or `CREDITS.md` alongside the material.

## Reviewing an existing project

Gather facts before writing the script. Do not guess.

```bash
python -I -X utf8 "$S/scripts/project_brief.py" . --out out/project-brief.json
```

`project_brief.py` reads the README and metadata from `package.json`/`pyproject.toml`, lists documents and media, and identifies the stack and language. It **skips** `.env`, keys, history, secrets, version control data, `node_modules`, and caches. It does not modify the project.

- Use only verified facts from the brief: the name, description, actual capabilities, launch commands, and media found. Do not invent figures, metrics, testimonials, features, or prices.
- Take screenshots and screen recordings from the actual application or project. If you cannot run the application and have no screenshots, do not draw a fake dashboard. Present the verified facts using typography or diagrams, or ask for one screenshot.
- If the project already contains images or videos (`screenshots` and `media` in the brief), use them as evidence and label exactly what they show.
- Do not recolor or distort the user’s images without a reason. Keep the interface legible and scale images without blurring them.

## 3D models from the web

For free CC0 models, use Poly Haven via `scripts/models.py`. The script downloads only from `api.polyhaven.com` and `dl.polyhaven.org` over HTTPS, checks the MD5 hash against the metadata, records the SHA-256 hash, and writes `manifest.json`. It rejects path traversal and never executes downloaded files.

```bash
python -I -X utf8 "$S/scripts/models.py" search "chair" --limit 8
python -I -X utf8 "$S/scripts/models.py" get ArmChair_01 --out public/models/armchair --res 2k --format gltf
```

- Use specific English search terms: `laptop`, `monitor`, `chair`, `lamp`, `plant`, `rock`, `camera`, `box`, `book`.
- The default format is `gltf`, suitable for Remotion/Three.js and import into Blender. Use `fbx` or `blend` if needed. Choose `1k` or `2k` for backgrounds or web use. Avoid downloading `4k` without a reason.
- The default download limit is 150 MB (`--max-mb`). The destination directory must be new or empty. Keep `manifest.json` and the `https://polyhaven.com/a/<id>` link. Poly Haven uses CC0 1.0.
- Check the model’s scale, orientation, lighting, and materials in the first frame or a test render. After importing into Blender, check `Principled BSDF`, normals, and dimensions. In Remotion/Three.js, unlit models can appear black. Add lights or environment lighting.
- If the model is large and `gltf-transform` is available, you can compress a copy: `npx @gltf-transform/cli optimize model.gltf model.opt.glb --compress draco --texture-compress webp --texture-size 2048` (this downloads an npm package, so run it only when needed). Never optimize your only original without making a copy.
- If the network is unavailable or the model does not fit, keep working on the video. Build a 3D primitive in Blender (`bpy`) or use an accurate 2D diagram, and note that the external model was not loaded.
- Never run scripts or add-ons from downloaded archives. Import only the model data.

## SVG files, logos, and icons

- Prefer a transparent SVG or PNG supplied by the user or obtained from an official source.
- Reject SVG files containing `<script>`, `on*` event handlers, `foreignObject`, external links, or links that use `javascript:` or data URLs. Do not render a suspicious SVG in a browser without checking it first. If in doubt, rasterize it safely or replace it with text.
- Do not use screenshots of logos, search thumbnails, watermarks, emoji in place of icons, or approximate redrawings of brand marks. If the exact mark is unavailable, typeset the name as text.
- Preserve the original mark’s geometry, color, and proportions. Do not add a glow or 3D extrusion without a reason.

## Fonts and music

- Check Cyrillic font support before rendering. The project includes Manrope under the OFL. Load it with `@remotion/fonts` or `@font-face` and wait for it to finish loading before measuring text.
- Use music attached by the user or already in the project. Do not substitute a random track without warning. Follow `references/beat-sync.md` for beats, the music window, and lyrics. Lyrics are protected by copyright. Do not publish someone else’s full lyrics without the necessary rights.
- Do not upload user videos, voice recordings, or private documents to external services. Search the local `scissors` banks for sound. For models, use only Poly Haven and only on explicit request.

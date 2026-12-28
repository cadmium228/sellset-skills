# Local rendering on Windows

Use Remotion Studio with the local CLI as your primary tool. Keep the edit, video, voice-over, and text animation in one project. Use Blender and its Python API for geometry, camera work, lighting, and shadows. For short inserts, pass RGBA PNGs and anchor coordinates to Remotion. Use FFmpeg and FFprobe to prepare the footage and check the result. This workflow needs neither cloud rendering nor network ports left open permanently.

## Local setup

For an installation problem, `python -I -X utf8 "$S/scripts/doctor.py"` reports local tools and optional workflows without downloading or modifying anything. Use `--require remotion` for a 2D setup, `--require remotion blender` for 3D compositing, or `--require speech` for offline GigaAM. `--json` returns the same findings as data. The inventory checks paths, package metadata and cache presence. It cannot certify GPU compatibility or a successful render. Missing optional tools only block the workflows that use them.

`scripts/project.py` uses `assets/runtime` by default. For a separate MotionLab installation, copy `package.json`, `package-lock.json`, and `tsconfig.json` from that directory into a new folder and set `MOTIONLAB_HOME` to its absolute path. Keep each edit in a separate project.

For the initial setup in Git Bash, check dependencies and agree on the package and browser downloads first. Substitute the actual path to the installed skill.

```bash
S="$HOME/.agents/skills/scissors"
(cd "${MOTIONLAB_HOME:-$S/assets/runtime}" && npm ci --ignore-scripts && npx --no-install remotion browser ensure)
python -I "$S/scripts/project.py" --flat
```

The last command checks the environment without creating a project. For 3D, add Blender to `PATH` or set `BLENDER_EXE` to the path to `blender.exe` and repeat the check without `--flat`. You can store personal paths in an optional `local.json` beside `SKILL.md`, using the `remotionHome` and `blender` fields. Environment variables take precedence.

For 2D-only work, use `python -I "$S/scripts/project.py" ./edit --flat`. For a shared timeline with audio, read `references/sync.md`. It also describes the standalone `--sound-demo` test, which uses material markers and does not launch Blender.

To create a new editing project with Blender, run `python -I "$S/scripts/project.py" ./edit`. It checks the environment, transfers the manifest and lockfile, copies the font and `tracks.py`, runs `npm ci --ignore-scripts --prefer-offline`, and points the CLI to the installed browser. In the empty `src` directory, create `index.ts`, `Root.tsx`, and your own scenes. The ready-made test miniature is included only with `--example`. For an existing project, use its own packages and compositions and transfer only the functions that fit. Do not write to `node_modules` manually.

If the browser disappears after an update, run `npx --no-install remotion browser ensure` in the Remotion installation directory. To repair corrupted dependencies, repeat the installation in a new folder with a separate `MOTIONLAB_HOME`. To move an existing project, transfer its sources, `public/`, manifest, and lockfile, then run `npm ci`. The local browser path is used only if the file exists.

For reproducible graphics, derive the scene from the frame number, composition parameters, and a [stable seed in `random()`](https://www.remotion.dev/docs/using-randomness). Avoid `Math.random()` and system time. With the same inputs, the preview and final render must show the same scene state. For the “Cross-Section” demo, see `soil-example.md` and `soil-camera.md` as needed.

## Test example

Run these commands from your working directory in Git Bash. Choose an unused folder name. The setup steps so far do not create a video on their own.

```bash
S="$HOME/.agents/skills/scissors"
BLENDER="${BLENDER_EXE:-D:/steam/steamapps/common/Blender/blender.exe}"
python -I "$S/scripts/project.py" ./soil-test --example
cd soil-test
"$BLENDER" -b --factory-startup --disable-autoexec --python-exit-code 1 --python scene.py
"$BLENDER" -b --disable-autoexec soil.blend -f 0,80,155
npm run check
npm run list
npm run still -- Soil out/look.png --frame=155
```

The scene creation command assumes an empty test project. If a `.blend` file already exists, work with it. Load only your own `bpy` code and keep automatic script execution disabled for third-party files. After previewing, render the frame range for the plate and assemble the composition.

```bash
"$BLENDER" -b --disable-autoexec soil.blend -a
npm run render -- Soil out/soil.mp4 --codec=h264 --crf=16 --image-format=png --pixel-format=yuv420p --color-space=bt709
python -I "$S/scripts/review.py" out/soil.mp4 --frames 0,50,90,112,145,155,251 --expect src/timing.json
```

For interactive editing, double-click `Open-Studio.cmd` in the project folder or run `npm run studio`. The terminal displays the editor’s local URL. For automated checks without the UI, `npm run list`, `npm run still`, and a render are enough. Change layer labels through `defaultProps` in `src/Root.tsx` or via `--props=...`. `Soil` has `top`, `middle`, and `bottom`. This is an integration example. For a new story, design a new scene, edit, and labels.

## Aligning 2D with 3D

Before batch rendering a product animation, follow `product-3d.md` to check lighting and reflections on the actual materials, lettering on the geometry, and camera angles. Section 3 shows how to load and pack a sans serif in Blender. Use `tracks.py` below only for anchoring external graphics. Apply printed details directly to the product body.

1. A single plan in `src/timing.json` defines width, height, frame rate, and duration. Composition duration is a frame count. Blender includes both endpoints of the frame range. If the track starts at `first`, map Remotion frame `f` to `f + first`, using local time inside a `<Sequence>`. In the example, both counts start at 0. Use the last file for the final still only when `holdLast: true`.
2. Place an `Empty` at the point you want to explain. Parent it to the appropriate part of the mechanism and check the parent transform. Save the scene. Export the coordinates again after changing the camera, animation, or dimensions. For this example, run `"$BLENDER" -b --disable-autoexec soil.blend --python-exit-code 1 --python tracks.py -- src/tracks.json top middle bottom`.
3. The script traverses the evaluated scene, accounting for the parent, camera animation, and constraints. Normalized `x,y` coordinates start at the top-left corner. For full-frame output, multiply them by the width and height, respectively. `inFrame` checks the frame bounds and camera depth. If another object obscures the anchor, hide it with a visibility mask or render a separate pass. When cropping or transforming, apply the same matrix to the plate and graphics.
4. Render RGBA PNGs with a transparent background to a separate directory. The example PNGs already include Blender’s view transform. Do not apply AgX a second time. For advanced grading, save a linear EXR master, then explicitly apply the display transform. On a GTX 1650 with 4 GB of VRAM, start with a few EEVEE test frames and low concurrency. If rendering is expensive, adjust `resolution_percentage` in Blender while preserving the aspect ratio and frame mapping. Check edge quality and flicker at 1× speed. For pure 2D, you can skip Blender.
5. For overlays on video, keep the source resolution, timing, and FPS. Put the footage in `public`, reference it with `staticFile()`, and use `Video` from `@remotion/media`. To export a layer without a background, first disable the backdrop and any shadows cast on it, then use `--codec=prores --prores-profile=4444 --image-format=png --pixel-format=yuva444p10le` with `.mov`. Check the alpha channel over both dark and light backgrounds. Standard H.264 is opaque.

## Smooth zoom into a screen

Project creation copies `assets/zoom.ts` to `src/zoom.ts`. Choose an anchor in composition coordinates after the initial layout. On the full-screen container shared by the image and cursor, set `transformOrigin: '0 0'` and `transform: matrixForCamera(zoomAt(frame, shot))`. If a label must keep a constant size, put it on a separate layer. Use `x * s + tx` and `y * s + ty` for its anchor coordinates.

```ts
import {zoomAt, matrixForCamera, inspectZoom} from './zoom';
const shot = {start: 12, end: 66, from: 1, to: 1.5, anchor: {x: 780, y: 468}};
const samples = Array.from({length: shot.end - shot.start + 1}, (_, i) => zoomAt(shot.start+i, shot));
const {drift, problems} = inspectZoom(samples, shot.anchor, 60);
```

Before rendering, check `problems` and look for position jumps near the boundaries. Pass the entire active segment to the check, including both endpoints but excluding adjacent holds. The check assumes scaling and translation without rotation. Do not use this formula to evaluate a perspective orbit. Treat speed thresholds as prompts to inspect the frames. For a 2D pullback to a scale below 1, leave extra image area beyond the frame. If the Blender camera is already animated, do not duplicate the zoom in the browser.

## References

- [CLI and Studio](https://www.remotion.dev/docs/cli/studio), [rendering](https://www.remotion.dev/docs/cli/render), [official agent instructions](https://github.com/remotion-dev/skills), [licensing](https://www.remotion.dev/docs/license/pricing). If the use case changes, check the terms for organizations and automated services.
- [Blender CLI](https://docs.blender.org/manual/en/latest/advanced/command_line/arguments.html) and [projecting a point into camera space](https://docs.blender.org/api/current/bpy_extras.object_utils.html#bpy_extras.object_utils.world_to_camera_view).
- [Manrope](https://github.com/google/fonts/tree/main/ofl/manrope) ships with the original SIL OFL. It is the open-source typeface chosen for its Cyrillic support.

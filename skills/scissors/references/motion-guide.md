# Visuals and editing

The complete visual guide to the unified `scissors` skill. Read it before planning a scene and camera, assembling the edit in Blender or Remotion, or rendering.

First state what the viewer will be able to explain after watching. Let the viewer see one familiar object change. Add labels when it is already clear what they refer to. If the audio is muted and the labels are hidden, the main cause-and-effect action must still be recognizable.

## 1. Determine what kind of edit is needed

- For reference analysis and palette selection, see `references/style.md`. Treat the numbers below as starting points. The user’s material takes precedence.
- Check the source files, script, voice track, previous version, and platform requirements. Preserve existing edits and the project structure. If the request is to redo an old video, find where the viewer loses the thread and preserve the part that works.
- For new graphics without other specifications, use the settings in `SKILL.md` and the video language specified in the request (Russian by default). When editing footage, start from the frame rate of the main recording. Preserve the existing fps and resolution in an established project. Recompose for portrait video instead of blindly cropping a landscape frame. Never present repeated frames as new animation.
- If both the subject and the material are completely absent, ask one question about the content. If the meaning is clear, choose a demonstration yourself and continue. Tie lines and numbers to the user’s material or a verifiable source. Do not invent names, interfaces, test results, or logos.
- If you have permission to analyze a local reference and the analyzer is installed, run `python -I -X utf8 "$HOME/.agents/skills/reference-matching/scripts/analyze_reference.py" reference/clip.mp4 out/reference`. For continuous motion, also extract adjacent frames with this skill’s `scripts/review.py`. Note the focal point, the magnitude and direction of the scale change, the acceleration phase, the hold, the label position, and the moment the sound hits. Do not upload the user’s source files to external services.

For Motion styling, open `references/motion-design.md`. If you need a specific component, consult its section in `references/motion-patterns.md` and `assets/motion-theme.ts`. For external 3D models and screenshots, see `references/assets-and-models.md`.

## 2. Choose the visual language for the scene

**Game worlds and object construction.** Place a single compact, tangible object against a soft, uniform background. Start with warm sand, mint, light blue, or lilac from the table. Check that the silhouette stands out in grayscale. Show how the object works by taking it apart, revealing the interior, assembling it, replacing a part, or moving from a single unit to a system. When explaining chunks, make it easy to identify the chosen chunk in the finished world. Give each part its own shape, thickness, and response to light. Avoid turning everything into cubes.

**Comparison.** Place two comparable results of the same task side by side on a near-black background. Synchronize the start of the action and match the scale. Keep margins and baselines identical. If the difference appears in just one place, lock the position and change only the state being compared. Label the difference under review. Keep the visual style of the episode independent of any model outputs it showcases.

**Narrative with a demonstration.** Show the real screen, then clearly break down one mechanism, and return to the part where the result is visible. Do not cover meaningful interface content. Preserve the real cursor, target position, and context. Take authentic icons and logos from the user’s material or an official source. If no mark is verified, use the name as typeset text.

**Diagram or text without 3D.** Arrange elements along an axis that reflects their relationship. Derive the next shape from the current one by masking, changing the outline, or moving part of it. Give viewers time to notice the difference before reading a short label. A flat diagram works well when depth adds no information.

Use a dark-tech treatment with black cards and an amber accent only when explicitly requested. Do not automatically carry over long screen recordings, pulsing objects, glowing outlines, or a label for every sentence. The specific scene determines the number of layers and effects.

## 3. Plan the action and camera

Use a single frame count in the existing timeline or `src/timing.json`. For each story beat, record the sequence `word or event → visible cause → change → hold for reading`. For the line “Distant trees can be simplified,” show one tree, pull back to the edge of the forest, reduce detail only in the distant row, and hold the wide shot. Keep this example separate from real test data.

Map events to global frames in `src/timing.json`, as in the fragment `"markers": {"open": 24, "flight": 59, "land": 82}`. Only for synchronized effects, consult `references/sound-guide.md` and `references/sync.md` and reuse the marker names. If a referenced marker changes, update the track with `sync.py`. When editing color or text, avoid rendering unchanged sources again.

- Choose one focal point. For a flat push-in, calculate the pixel position as `P' = A + (P − A) × s`, where A is the fixed point and P is the pixel before the zoom. Apply the same transformation to the screen, cursor, and attached graphics. Change scale monotonically within one move. A return is justified when a new context is needed.
- The ready-made functions `zoomAt`, `matrixForCamera`, and `inspectZoom` are in `assets/zoom.ts` and are copied to `src/zoom.ts` in the project. Examples of integration and applicability limits are in `references/render.md`. For your own curve, pass the actual values rendered in each frame to the check.
- Start with the curve `u = t³ × (10 − 15t + 6t²)` for `t` from 0 to 1 and scale `s = s0 × (s1 / s0)^u`. It accelerates and stops smoothly. For two continuous segments, preserve the tangent at the join. At the key moment, the action must end on a readable shot.
- For a first pass, allow 0.55–1.25 s for a scale change, 0.25–0.5 s to reveal a label, and 0.06–0.16 s for a dependent detail to respond. Give a separate story step more time. Tie endings to the narrator’s words and reading duration. Do not turn the guidelines into a metronome.
- If the object has mass, give it anticipation and decay appropriate to its material. When moving the camera, do not make every element jump independently. In a long segment, alternate demonstration, explanation, and a return to the evidence. A decorative fly-through between two cards explains nothing.

## 4. Assemble the edit using the installed tools

For new work, check the “Local setup” section in `references/render.md`. For Blender, also read “Aligning 2D with 3D.” In Git Bash, set `S="$HOME/.agents/skills/scissors"`. For a new 2D edit without Blender, run `python -I "$S/scripts/project.py" ./edit --flat`. For 3D, omit `--flat`. Omitting `./edit` runs only the environment check. Use the project’s own dependencies for existing work. The `--example` demo (“Cross-Section” in Blender) and `--sound-demo` (“How does each material sound?” with Wood, Metal, and Glass in 2D) help verify the installation. Build an original composition for a new story.

1. For a 3D product scene, start with `references/product-3d.md` §§1–2. Light the form and check the material and lettering on the model itself. In Blender, use `bpy`, real geometry, bevels, and `Empty` objects as anchors at points of action. Inspect the rendered material as well as its `Base Color`. Save an editable `.blend`. Use an orthographic camera for diagrams and perspective for a move through space.
2. Before a long render, preview the opening, the most failure-prone moment, and the ending. Render a transparent image sequence with consistent filenames. Run `tracks.py` as described in `references/render.md`. First make a test with a frame outline and anchors, then remove all guide marks. Check for occlusion by other parts and for elements moving out of frame. If only the text changes, rebuild just the Remotion layer.
3. In Remotion Studio, compose the 3D layer, SVG, masks, font, and video frame by frame. Calculate state from `useCurrentFrame()` and `useVideoConfig()`. Keep local files, a deterministic seed, and valid interpolation bounds. Account for the local clock of `<Sequence>`. With overall time 0…N−1 on the timeline, there are exactly N frames.
4. For on-screen labels, load a Cyrillic-capable font before measuring text. The template includes Manrope. Align labels along a shared axis. Check the longest line, margins, and overlaps at the start, middle, and end of the move. Keep the event visible. Set the type on the model surface separately and avoid Blender’s default font.
5. Preserve speech and location sound. For SFX, follow “Choose sound events” in `references/sound-guide.md` first, then align the attack of the selected recording with contact. Do not copy the voice or music from the reference. Keep silent inserts silent and honor requests to remove sound.

## 5. Check meaning, smoothness, and export

- Show the most difficult combination of movement, material, and label in a short test. Compare it at the same scale with the available reference. If the subject is recognizable only from the text, change the shape or angle. Analyze the specific mismatch, including object size, camera motion, rhythm, or material.
- Inspect adjacent frames around cuts and layer switches. For a zoom around a fixed point, measure anchor drift and sudden changes in speed. At Full HD, aim for no more than 1–2 pixels of drift at a stationary anchor. Graphics attached to an object must move with it. A hold is appropriate once the action ends.
- Follow `references/delivery.md` for review and delivery, including checking that `SoundLayer` is current if present. Do not claim an exact match to a reference based on still images.

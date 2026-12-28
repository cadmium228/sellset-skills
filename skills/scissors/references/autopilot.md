# Autopilot from a short request to a finished file

Use this workflow for a complete video. Advice, reviews of existing edits and single-track work fall outside its scope. Follow the defaults and constraints in `SKILL.md`. Skip the opening questionnaire.

## 1. Find the facts and the primary material

Distinguish `SOURCE` (the user's project) from `EDIT` (the editing workspace). For a code overview, run discovery in the **source** root rather than the empty edit folder. The `--out` option writes a report. If the name is taken or `SOURCE` is read-only, choose a new path outside the source tree or omit `--out` and read stdout.

```bash
S="$HOME/.agents/skills/scissors"
SOURCE="$PWD"
python -I -X utf8 "$S/scripts/project_brief.py" "$SOURCE" --out "$SOURCE/out/project-brief.json"
```

Use the README, commands, dependencies and available media to identify one real task and the evidence for it. A file list alone cannot establish a feature. Verify it in code, a recording or an available running instance. Avoid running unfamiliar code just to capture a screenshot. With no working UI, show a verifiable snippet, input → result or a labeled diagram. For recorded footage, use `editing.md` in place of code discovery.

## 2. Set up the root before the plan

Preserve the structure and dependencies of an existing project. For a new Remotion project choose an **unused** path. In Git Bash, run the following commands (omit `--flat` for Blender work).

```bash
EDIT="$PWD/edit"
python -I -X utf8 "$S/scripts/project.py" "$EDIT" --flat &&
  cd "$EDIT" && cp -n "$S/assets/hook-plan.md" src/hook-plan.md
```

If setup fails, leave the folder intact. A standard `project.py` run does not create a finished scene. Add `src/index.ts`, `src/Root.tsx` and components. See `render.md` for installation and trial runs. From here on, project paths are relative to `EDIT`. Copy only the necessary local assets into `public/`. Preserve originals and source links. A simple FFmpeg cut needs neither Remotion nor Blender. Give it a separate root with `src/` and `out/`, copy the plan template into `src/` and save a reproducible build command.

For a new Scissors timeline, fill in `src/hook-plan.md` from the template. Put global event frames only in `src/timing.json`. Keep source in/out points and excerpt-local music times separate. For example, a demonstration that naturally lasts 12 seconds at 60 fps uses 720 frames.

```json
{"width":1080,"height":1920,"fps":60,"frames":720,"markers":{"hook":0,"proof":70,"development":180,"payoff":558,"end":558}}
```

Use unique names with integer frames satisfying `0 = hook ≤ proof ≤ development < payoff ≤ end < frames`. Omit `proof` or `development` when unnecessary. The last marker before `payoff` must precede it strictly. `end` starts the final beat and can coincide with `payoff`. Hold the result through the natural finish. Name further events for what happens. Choose real cut points and preserve the actual frame rate. For fractional rates use precise values, such as `"30000/1001"` in the timeline and its numeric equivalent when an API requires a number.

## 3. Assemble the rough cut

Use `direction.md` to decide what the audience needs to notice and how the camera, speech and pace will reveal it. When adapting a supplied reference, use `reference-analysis.md` first. For an interview with many takes, start with `auto-edit.md` and check the proposed selections in context.

- For a short in a scrolling feed, use “Short-form openings” in `hook-craft.md` before locking the story. Find the strongest moment anywhere in the material. Try starting there, then just before it. Which cut gives a stranger enough context to care and a reason to stay for the next action? Keep the better sequence in `src/hook-plan.md` and fill in the hypothesis.
- For any platform, complete the plan around the actual demonstration, story or joke. In a short tutorial the result can already be visible at `hook`. Use `payoff` to show how to reproduce or verify it. Let the action and natural speech set the pace. Add one CTA only if useful.
- Determine each audio file's role from its content and the brief. Even a lone WAV may be an interview rather than music. Preserve speech and useful ambience. When music is needed and available, choose the window per `beat-sync.md` §§1–2 **before** anchoring edit events. For example, 12 s into a track falls 3 s into a 9–39 s window. Lyrics are optional.
- For requested narration, measure the recording per `voiceover.md` before fixing scene durations. Check any approved series profile per `direction.md` and retain it across revisions.
- Set `src/timing.json` per §2 using the duration of the action, speech and finish within the brief. A complete short demonstration needs no filler. Check that the promise and result make sense without decorative layers and that trimming preserved essential conditions.

Review the plain cut using the draft pass in `direction.md`. If using an independent reviewer, show the render before the brief per `agents.md`. Correct the most consequential problems before spending time on graphics, music or final captions.

## 4. Finish and verify

For graphics, open the relevant section of `motion-guide.md`. Keep essential UI visible. Use an external model only on explicit request, with `manifest.json` and an import check per `assets-and-models.md`. Otherwise use your own geometry or a diagram.

- Product 3D — **before rendering the entire scene**, check the lit shape, material, lettering on the body and highlight movement per `product-3d.md`.
- SFX — select sounds by fit per `sound-guide.md`, regardless of marker count. Leave the mix clean if nothing fits. When using synchronized effects in Remotion, connect a single `SoundLayer` per `sync.md`.
- For speech, prepare subtitles per `captions.md` §1 once cuts are locked. Protect the first revealing word, keep the action clear and use matching timings for the screen and SRT. Respect user choices.

For iterative builds use `reuse.md` to keep verified work. Complete `delivery.md` on the latest export, including silent videos. If published analytics arrive later, use `retention.md` with this version's timeline.

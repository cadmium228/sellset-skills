---
name: scissors
description: "Plan, edit, review and export short videos for TikTok, YouTube Shorts, Reels, VK Clips and other platforms. Use for scripts, hooks, storyboards, product demos, screen recordings, motion graphics, 2D or 3D animation, captions, audio cues, beat sync, speed ramps and final quality checks. For a short brief, use the default workflow unless the user or existing project specifies otherwise."
---

# Scissors

## Purpose

Build a short video around what the viewer should understand at each moment. Start with a promise and evidence, mark the story beats, align any supplied music, build the visuals, add sound where needed and verify the actual export. Use one timeline for picture and sound. For advice, a hook or a script, deliver the requested text without creating a project.

## Requirements

`<skill-dir>` means the directory containing this file. Set `S` to its absolute path in Bash before running the examples, for instance `S="$HOME/.agents/skills/scissors"`. Paths to guides and templates are relative to this directory. Run project commands from the edit root.

Use Python 3.10+ and FFmpeg with ffprobe for media work. For Remotion use Node.js, npm and the pinned dependencies in `assets/runtime/`. Additional tools depend on the route: see `references/render.md` for Blender and rendering, `references/beat-sync.md` for music analysis and `references/sources.md` for audio sources and licenses.

- Establish the topic, audience, source material, rights and destination. Ask at most one question if choosing the subject, project, primary asset or one of several equally likely tracks is impossible. Otherwise state a reasonable default and proceed.
- Prefer user and project assets. Identify any substitutions before using them. Record the origin and rights for external material; unknown rights are not CC0.
- Never invent project facts, metrics, testimonials, UI, test results, music, sound effects or voice recordings. An animation explains a model; it does not prove an external claim. If a real capture is missing, use verified facts, type, diagrams, code or an explicitly illustrative 3D metaphor. Identify missing evidence and narrow claims accordingly.
- Without a real track, do not invent tempo, beats, drops or lyrics. A script is not a recorded voice. Work only with authorized media.

## Workflow

### Choose the route

Read only the guides for the request. All guide names below are relative to `references/`.

| Request | Guides | Deliverable |
|---|---|---|
| Short brief, project overview or promo | `autopilot.md` | An editable project and checked export based on actual evidence |
| Idea, opening hook or first frame | `hook-guide.md`, `hook-craft.md` | Three to five shot/line pairs, why each works, and one testable hypothesis |
| Script, storyboard or voice-over text | `hook-guide.md`, `patterns.md`, `hook-craft.md` | Viewer contract and beats in the response; label any proposed timings as examples |
| Critique or recut | `audit.md`, then relevant technical guides | Earliest likely loss of attention and smallest useful change; no invented timestamps |
| Edit, animation or screencast | `hook-guide.md`, `motion-guide.md`, `render.md` | Plan, timeline, visuals and verified export |
| Beat sync, lyrics or speed ramps | `beat-sync.md` | Events aligned to local frames within the chosen track window |
| Model, screenshot or external asset | `assets-and-models.md` | Suitable material, provenance and a verified import |
| Sound effects, Foley or WAV files | `sound-guide.md`, `sources.md`, `mix.md` | Audio and credits; make a timeline only if synchronization is requested |
| Review or export an existing file | `ffmpeg.md`, `mix.md`, plus `sync.md` for SoundLayer | Check the file itself without rebuilding unless requested |

### Set the frame and pace

For a new social short, default to **1080 × 1920 at 60 fps** and the requested duration (30 seconds is 1,800 frames). For a standalone landscape explainer use 1920 × 1080 at 60 fps. Explicit requirements take precedence; otherwise keep the dimensions, frame rate and approved timing of an existing project. Use the selected codec and loudness preset in `references/ffmpeg.md`. Pass `--fps 60` to `export.py` when that rate is required rather than assuming a preset changes the project frame rate.

Default to one focal point, one accent color, Manrope with Cyrillic coverage, pauses long enough to read, and entrances that animate two or three properties. Choose 3D when it explains the subject or anchors the scene.

### Create the edit

1. For a project overview use `scripts/project_brief.py` to collect evidence in the source project. Choose or create a separate edit root before writing `src/`. Do not run `scripts/project.py` over a nonempty directory.
2. Define the viewer, one takeaway, the promise, first frame, early proof and payoff before writing dialogue. Copy `assets/hook-plan.md` to `src/hook-plan.md`. Each beat must demonstrate, develop, complicate or resolve the promise. Include one testable hypothesis.
3. For music, choose the window first. Use the same start, end and frame rate for `beats.py` and applicable lyric alignment. Trim the authorized audio to `public/audio/music.m4a` so the window starts at zero. Use `src/beats.json` and, when applicable, `src/lyrics.json` for analysis. Only then place the edit markers.
4. Keep numeric edit positions exclusively in `src/timing.json`. Refer to unique marker names from the plan, scenes and audio cues. Require `hook`, `payoff` and `end`; use `proof` and `development` where helpful. Marker values must be integers from zero through `frames - 1` in a plausible sequence. Music data may keep `beat_frames` and `lines[].frame` for the same window and frame rate.
5. Build a visible chain of cause and effect. Cut, zoom or change captions when the meaning, beat or hit changes, not just on whole seconds. Keep credits and a `manifest.json` for external models. The project scan belongs in `out/project-brief.json`.
6. Use a real voice track or an available authorized recording tool. Place effects on visible contacts. Avoid duplicate layers and duck music and effects under speech. For effects only, add `src/cues.json`; `sync.py` generates `src/SoundLayer.tsx`, `src/sound-studio.json` and `public/sfx/`. Run it again after cue or marker changes.

Example `src/timing.json`:

```json
{
  "width": 1080,
  "height": 1920,
  "fps": 60,
  "frames": 1800,
  "markers": {"hook": 0, "proof": 120, "development": 540, "payoff": 1320, "end": 1620}
}
```

## Verification

Run only the checks that apply. Set `COMPOSITION` to the actual Remotion composition ID from `npm run list`.

```bash
# A project with an edit plan
python -I -X utf8 "$S/scripts/check_plan.py" . --strict
# Only for synchronized cues and SoundLayer
python -I -X utf8 "$S/scripts/sync.py" . --check
# A Remotion project
npm run check && npm run list
npm run still -- "${COMPOSITION:?Select a composition}" out/look.png --frame=0
npm run render -- "$COMPOSITION" out/final.mp4 --codec=h264 --crf=16 --audio-codec=aac
# The actual export
python -I -X utf8 "$S/scripts/probe.py" out/final.mp4
python -I -X utf8 "$S/scripts/review.py" out/final.mp4 --expect src/timing.json --markers
# For a standalone file without project timing, use this instead
python -I -X utf8 "$S/scripts/review.py" out/final.mp4
```

With effects, pass `--placements` and `--stem` to `review.py` using the paths in `src/sound-studio.json`. Skip these and `sync.py` for silent work. `check_plan.py` checks plan structure, timing and cues, not beat accuracy. `review.py` checks dimensions, frame rate, duration, loudness and optionally the effects stem. Neither verifies the song window: compare `beats.json`, `music.m4a`, ffprobe output and actual playback separately.

Extract a contact sheet with `frames.py`. Watch the opening, hardest proof, payoff and ending at normal speed. Listen to speech and the mix when available. Metadata, LUFS and true peak readings do not replace playback. Fix failed checks at the source and rebuild. Report missing inputs, unverified claims and skipped checks.

### Handoff

- **Finished video:** link the export and editable project. Identify where to change copy and scenes, timeline markers, cues, music, external assets and licenses. Report checks actually performed.
- **Plan or script:** give the viewer contract, opening line, beats, payoff, one hypothesis and any caveats in the response.
- **Hook variants:** pair each first frame with a line and explain what differs from the baseline.
- **Sound only:** deliver WAV files, `placements.json`, `CREDITS.md` and `cues.json` if synchronized.

Change one variable at a time based on real data. Do not promise virality or present advertising advice as evidence of organic ranking.

## Resources

- [Editing workflow](references/autopilot.md), [worked examples](references/examples.md), [platform evidence](references/platforms.md) and [retention template](assets/hook-plan.md).
- [Motion direction](references/motion-design.md), [motion patterns](references/motion-patterns.md), [style](references/style.md), [camera](references/soil-camera.md) and [example scene](references/soil-example.md).
- [Scripts](scripts/), [templates and media catalogs](assets/), [regression tests](tests/). The guides above cover the remaining task-specific tools.

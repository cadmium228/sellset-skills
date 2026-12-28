# A shared timeline for video and audio

Use markers when the same events drive animation, labels, and sound. For a standalone insert that needs no mix, leave the sound layer out. If the finished edit already includes a master mix, avoid adding a duplicate track.

## Quick start

From the parent directory in Git Bash, create a separate demo project. It uses four sound cues, three materials, and local audio files. It requires neither Blender nor network access to sound libraries. Remotion uses dependencies from the standard environment and the npm cache when available.

```bash
S="$HOME/.agents/skills/scissors"
python -I -X utf8 "$S/scripts/project.py" ./materials --sound-demo
cd materials
npm run check
npm run list
npm run still -- Materials out/look.png --frame=179
npm run render -- Materials out/materials.mp4 --codec=h264 --crf=16 --audio-codec=aac
```

Use `project.py ./edit --flat` for a standard 2D composition. For Blender, keep using `project.py ./edit` or run the `--example` demo scene. Both demos help verify the installation. Design a fresh composition around the user’s story.

## Integrate sound into your edit

1. Add a `markers` object alongside `fps` and `frames` in `src/timing.json`. Assign each name an integer frame number from 0 through `frames - 1`. Name markers after observable events such as `open`, `flight`, and `land`. In a dynamic project, write the calculated global frame numbers for contacts to this file before building. Avoid duplicating these numbers in the code or sound plan.

```json
{
  "width": 1920, "height": 1080, "fps": 60, "frames": 180,
  "markers": {"open": 24, "flight": 59, "land": 82}
}
```

2. Use `sound-guide.md` to select effects, then put only the ones you need in `src/cues.json`. This example gives just one of the three markers a sound, when a wooden object hits the table. `offset_frames` shifts the cue relative to the event. `sync` specifies the position of the attack within the audio file. The optional `speech` field specifies speech intervals in frames with an exclusive end and ducks only the effects.

```json
{
  "timing": "timing.json",
  "speech": [[0, "flight"], [100, 145]],
  "cues": [
    {"marker": "land", "id": "fs:406270", "gain_db": -8}
  ]
}
```

3. From the project root, run `python -I -X utf8 "$S/scripts/sync.py" .`. This creates `src/SoundLayer.tsx`, `src/sound-studio.json`, and a WAV in `public/sfx`. The individual effects, `placements.json`, and `CREDITS.md` go in `out/sound/<version>/`. Include the relevant report directory when handing off the project. For strict recording provenance, use `--recorded` on the first run. Subsequent builds retain this setting. The first build downloads the selected sounds from pinned sources and caches them. Only FSD50K entries beyond the 20 default recordings need `--online`. If the sound script is elsewhere, pass `--sound path/to/scripts/sound.py`.

4. Mount the layer once alongside the other root tracks. This example calculates the local animation frame from the global time at the root. Inside a `Sequence`, account for its start offset. The code assumes TypeScript’s `resolveJsonModule` is enabled and `@remotion/media` is installed.

```tsx
import {AbsoluteFill, useCurrentFrame} from 'remotion';
import {SoundLayer} from './SoundLayer';
import timing from './timing.json';

export function Edit() {
  const frame = useCurrentFrame();
  const elapsed = frame - timing.markers.land;
  return <AbsoluteFill>
    <Scene framesSinceContact={elapsed}/>
    <SoundLayer markers={timing.markers}/>
  </AbsoluteFill>;
}
```

## Revisions and checks

To link measured speech, replace the inline `speech` field with `"speech_file": "speech.json"`. The path is relative to `cues.json`. Create the file with `speech_timing.py` per [captions.md](captions.md) or [voiceover.md](voiceover.md). Both word tracks and Fish timelines work. The generated file must have speech intervals, matching fps and frame count, and unchanged voice markers. Caption pages alone are insufficient. Use fresh paths on revisions and update the link.

To retime the impact, edit `timing.markers.land` and rerun `sync.py .`. Rebuild any voice timeline and speech intervals tied to a moved marker first. Edit `cues.json` to change the sound, level or take. Each run checks the saved WAV, build settings and source files. It reuses a matching version and leaves earlier WAVs on disk. Changes to caption spelling, positioning or the linked filename alone leave the sound cache valid. Select the intended version for export.

Before building or reusing a SoundLayer mix, `sync.py` compares any separate audio timeline with `src/timing.json` when present. The frame rate, duration in frames and markers used by effects or speech must agree. `check_plan.py` applies the same comparison to project cues once `SoundLayer.tsx` or `sound-studio.json` exists. Prefer `"timing": "timing.json"` in `src/cues.json`. A standalone WAV rendered with `sound.py` can still use its own timing.

```bash
S="$HOME/.agents/skills/scissors"
python -I -X utf8 "$S/scripts/sync.py" . --check
npm run check
npm run render -- Materials out/materials-02.mp4 --codec=h264 --crf=16 --audio-codec=aac
REPORT=$(python -I -X utf8 -c 'import json; print(json.load(open("src/sound-studio.json"))["report"])')
STEM=$(python -I -X utf8 -c 'import json; print(json.load(open("src/sound-studio.json"))["src"])')
python -I -X utf8 "$S/scripts/review.py" out/materials-02.mp4 --expect src/timing.json --markers --placements "$REPORT" --stem "public/$STEM"
```

With `--stem`, the review compares the selected audio track (`--track N`, zero-based in the export, default 0) with the WAV using normalized cross-correlation. Look at `audio_matches` in `*.review.json`. `lag_ms` measures delay relative to the source WAV. With `method: "cue"`, the match was found in the cue’s own window. With `method: "stem"`, the offset comes from matching the whole track. Spectral whitening of the decoded mix helps detect quiet accents under loud music. A confirmed offset greater than half a frame raises an error. If neither pass finds a confident peak, the result stays `inconclusive` and requires manual review. Possible causes include a cue completely masked by speech or music, a repeating pattern, an offset outside the ±80 ms window, or a track longer than five minutes. Matching checks whether the export preserved WAV placement. Judge the creative fit and choice of contact point separately. This check requires NumPy, SoundFile, and about 23 MB per minute for a temporary stereo WAV.

Replace `Materials` with the actual composition name. The pre-render check detects an outdated plan, missing track, or changed sources. In Studio, `SoundLayer` stops playback if any linked marker, fps, or duration changes. The final file check compares events with the report and extracts frames around contact. Before delivery, review playback at normal speed, especially when the export includes voiceover and music.

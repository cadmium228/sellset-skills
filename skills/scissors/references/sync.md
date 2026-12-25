# A shared timeline for picture and sound

Markers are useful when the same events drive animation, captions, and sound. For a single insert that needs no mixing, leave the project without a sound layer. If a finished edit already has a master mix attached, do not add a duplicate track.

## Quick start

In Git Bash, run the following commands from the parent directory to create a standalone test project. It uses four accents, three materials, and local audio files. You do not need Blender or network access to sound libraries. Remotion uses dependencies from the standard environment and the npm cache when available.

```bash
S="$HOME/.agents/skills/scissors"
python -I -X utf8 "$S/scripts/project.py" ./materials --sound-demo
cd materials
npm run check
npm run list
npm run still -- Materials out/look.png --frame=179
npm run render -- Materials out/materials.mp4 --codec=h264 --crf=16 --audio-codec=aac
```

For a standard 2D composition, use `project.py ./edit --flat`. For Blender, use `project.py ./edit` or the `--example` test scene. Both demos are for checking the installation. Build a new composition around the user’s story.

## Connect sound to your edit

1. In `src/timing.json`, add a `markers` object alongside `fps` and `frames`. Assign each name an integer frame number from 0 to `frames - 1`. Name markers after observable events, such as `open`, `flight`, and `land`. In a dynamic project, save the calculated global frame numbers for contact points to this file before building. Do not duplicate the numbers in the code and the sound plan.

```json
{
  "width": 1920, "height": 1080, "fps": 60, "frames": 180,
  "markers": {"open": 24, "flight": 59, "land": 82}
}
```

2. Put the effects in `src/cues.json`. If you use a single hit for the entire frame, keep it on the main contact. Align a whoosh with peak speed. For a subtle response, use `offset_frames` relative to the main action. Account for the attack already present in the file. The optional `speech` field specifies speech intervals in frames, excluding the end frame, and ducks only the effects.

```json
{
  "timing": "timing.json",
  "speech": [[0, "flight"], [100, 145]],
  "cues": [
    {"marker": "open", "id": "wyz:click-button-soft", "gain_db": -5},
    {"marker": "flight", "id": "wyz:whoosh-medium-soft", "gain_db": -8},
    {"marker": "land", "id": "fs:406270", "gain_db": -5}
  ]
}
```

3. From the project root, run `python -I -X utf8 "$S/scripts/sync.py" .`. This creates `src/SoundLayer.tsx`, `src/sound-studio.json`, and a WAV in `public/sfx`. The individual effects, `placements.json`, and `CREDITS.md` are in `out/sound/<version>/`. Copy the relevant report directory when handing over the project. If you need verified recordings only, use `--recorded` on the first run. Subsequent builds retain that setting. The first build downloads selected sounds from pinned sources and caches them. Only FSD50K entries beyond the 20 default recordings need `--online`. If the sound script is elsewhere, pass `--sound path/to/scripts/sound.py`.

4. Add the layer once, alongside the other root-level tracks. In this example, the local animation frame is calculated from the global frame at the top level. If the component is inside a `Sequence`, account for its start offset. The code assumes the TypeScript option `resolveJsonModule` is enabled and `@remotion/media` is installed.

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

To move the impact, change only `timing.markers.land` in the JSON and rerun `sync.py .`. To change a sound, its level, or its take, edit `cues.json`. Each subsequent run checks the saved WAV, build settings, and hashes of external files. It reuses a matching build. Earlier WAV files remain on disk. Export the version you need. If you changed only a color, text, or a marker not used for sound, you do not need to rebuild the track.

```bash
S="$HOME/.agents/skills/scissors"
python -I -X utf8 "$S/scripts/sync.py" . --check
npm run check
npm run render -- Materials out/materials-02.mp4 --codec=h264 --crf=16 --audio-codec=aac
REPORT=$(python -I -X utf8 -c 'import json; print(json.load(open("src/sound-studio.json"))["report"])')
STEM=$(python -I -X utf8 -c 'import json; print(json.load(open("src/sound-studio.json"))["src"])')
python -I -X utf8 "$S/scripts/review.py" out/materials-02.mp4 --expect src/timing.json --markers --placements "$REPORT" --stem "public/$STEM"
```

With `--stem`, the check compares the first audio track against the WAV using normalized cross-correlation. Look for `audio_matches` in `*.review.json`. `lag_ms` reports the delay relative to the original WAV. `method: "cue"` means the accent was found within its own window. `method: "stem"` means the offset came from matching the entire track. The check whitens the spectrum of the decoded mix so it can still detect quiet accents under loud music. A confirmed offset greater than half a frame triggers an error. If neither the cue window nor the full-track comparison produces a reliable peak, the result remains `inconclusive`. Check it manually. This can happen when speech or music completely masks the accent, the pattern repeats, the offset falls outside the ±80 ms window, or the track exceeds 5 minutes. Matching checks whether the WAV retained its timing during export. It cannot tell whether the sound suits the scene or whether you chose the right contact point. You need NumPy, SoundFile, and space for a temporary stereo WAV, about 23 MB per minute.

Replace `Materials` with the actual composition name. The pre-render check detects an outdated plan, a missing track, and changes to source files. In Studio, `SoundLayer` stops playback if any linked markers, the frame rate, or the duration change. The final file check compares events against the report and extracts frames around the contact point. Before delivery, check playback at normal speed, especially when the export includes voice-over and music.

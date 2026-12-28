# Sound and effects

This guide covers the sound workflow for the unified `scissors` skill, from finding and checking effects and tracking their provenance to building `src/cues.json`, ducking effects under speech, and mixing. See `references/beat-sync.md` for music, BPM, lyrics, and speed ramps. This guide covers effects, speech, and the mix.

Place finished audio files in the edit. For a request for individual sounds, deliver the selected WAV files with descriptive names and sources. If the user wants sound added to a project, build and connect the track, preserve voice and music, and check the final file. When you can obtain and prepare the material, go beyond advice and links.

## Choose sound events

- Inspect the project. Consider its purpose, style, existing effects, speech, and source preferences. In a `scissors` project, get fps and duration from `src/timing.json`. Identify contact points in the composition or preview, accounting for nested `Sequence` components. For an existing video, use FFprobe to check the tracks, duration, and frame rate first. For VFR, follow actual timestamps or the agreed editing timeline.
- Start with a version **without added effects**. Preserve useful location sound. Decide what listeners should notice even with their eyes closed. A marker identifies an action and can remain silent. By default, avoid giving every camera move, title, weightless separation, or step of an assembly its own whoosh or impact.
- For a short product scene, start with **only the main contact**. Add another sound if it conveys a different action and there is an audible pause between the two. In a lens shot, aperture blades moving and a ring locking into place are two possible cues, both optional. Avoid duplicating them with impacts for every part. An explicit request for dense sound design still requires clarity.
- Before searching, describe the source in order of **what interacts with what → material and mass → force → distance → duration and tail**. Start with the precise action (`aperture blades`, `lens mount click`), then look for a recording with similar mass and mechanics. Matching `metal` alone is insufficient. Pitch-shifting a falling coin, box snap, or wooden knock cannot turn it into a camera shutter. Resist picking the first file just because it is cached.
- For a key sound, compare 2–3 suitable takes at similar perceived loudness, first in isolation and then with the picture at 1×. Listen to the attack, body, tail, and extraneous noise. Choose **one** and avoid stacking the candidates. Mute the effect and compare. If the action remains equally clear or becomes clearer, leave the effect out. Never mask a poor substitute with reverb.
- If listening is unavailable, avoid building a complex mix by guesswork. Keep only clear, non-overlapping matches with verified sources and offer uncertain candidates separately. If nothing suitable is available, preserve silence or the original ambience and report the gap. Continue searching authorized sources for explicitly requested sounds. Report any unmet request accurately.
- If the user only needs a set of files, skip the timeline. Do not ask for a video to deliver three clicks. If sync is required but you have neither footage nor timings, ask which video or moments to sync to.
- By default, avoid sound generators. Do not use `sound-design/scripts/sfx.py`, the PlinkFX CLI, oscillators, or a generative service to fill a gap. If the selection is too narrow, broaden the search. If nothing matches, keep the accents that work and say which sounds you still need to find.

## Find and retrieve a file

Run the commands in Git Bash from the project directory. If the skill is installed elsewhere, substitute its actual directory. You need Python 3.11+, NumPy, SoundFile, and FFmpeg. Catalog searches work offline. Each selected sound downloads on first use and comes from the local cache thereafter.

```bash
S="$HOME/.agents/skills/scissors"
python -I -X utf8 "$S/scripts/sound.py" search 'soft button click' --limit 3
python -I -X utf8 "$S/scripts/sound.py" search 'whoosh fast soft' --seconds 0.25 --details --limit 2
python -I -X utf8 "$S/scripts/sound.py" search 'paper rustle' --recorded --strict
python -I -X utf8 "$S/scripts/sound.py" preview 'soft click' --voice --limit 3 --out out/clicks-01
python -I -X utf8 "$S/scripts/sound.py" get bart:kit-click wyz:click-button-soft fs:398897 --out out/selection-01
```

If the user wants alternatives or you are unsure how a sound fits, build a `preview`. You get one WAV with pauses between sounds for comparison, a `preview.json` with names and timecodes, and full-length versions in `files/`. A selection can contain 1 to 8 recordings. For long effects, `--clip 4` sets the excerpt length in seconds. The preview matches peak levels for comparison, with a cap on gain. Use the full files for editing. `--voice` helps select options that work under speech. `search --online` only expands the search to the full FSD50K index (6,716 entries). `preview`, `get`, and `render` download only the selected files that are not already cached.

1. Choose by material, duration, and acoustic perspective. Search with 2–4 short keywords. The search recognizes common Russian words and English tags. If results are poor, translate the object and action into English and try again. `missing` lists unmet criteria. `--strict` excludes partial matches. `--seconds` ranks results by duration without time-stretching. In `--details`, look for `use`, `avoid`, `fits`, `voice_db`, and the sync type when available. Use these to guide selection and placement.
2. Start with the right bank. Use `--bank wyz` for Wyzowl interface sounds, movements, and transitions. Use `--bank bart` for short effects from Barty-Bart’s Freesound and Kenney collection, `--bank plink` for PlinkFX game sounds with four takes each, and `--bank fs` for Freesound recordings from FSD50K. For repeated PlinkFX sounds, vary `take` from 1 to 4. To export a single file, use `get plink:coin --take 2 --out out/coin-02`.
3. Distinguish a ready-made file from a field recording. `published-synthesis` means a synthesized file published by the creators of Wyzowl or PlinkFX. `library` means the production method is unknown. For requests such as “live recordings,” “microphone recordings only,” or an explicit ban on any synthesis, add `--recorded` when searching, retrieving, and rendering. This filter admits 20 curated recordings. For other material, verify its origin at the primary source, then use `file` with `"origin": "recording"` and `proof`.
4. For a rare sound, try `search 'camera shutter' --bank fs --online --details`. This searches the expanded index locally. In the results, `local: true` means the file is already cached. Other files download during `get`, `preview`, or `render`. Before the first download, read `references/sources.md`. For FSD50K entries beyond the 20 default recordings, add `--online` to `get` or `render`. Retrieve only the selected files. The cache prevents duplicate downloads. Once the edit is approved, use the saved copy with its attribution.
5. For a named meme or a Myinstants link, see the Myinstants section in `references/sources.md`. Check the specific sound page and terms, use the browser’s standard download option, and reference the local `file`. Do not substitute a similar sound for the requested original without warning. For other external libraries, also record the sound page, creator, and basis for permitted use.

## Build the track

Create `src/cues.json` alongside `src/timing.json` only if you have selected accents. Preserve the picture timing. In this example, someone lifts a wooden block, moves it, and sets it on a table. The `timing.json` file specifies `"markers": {"open": 12, "flight": 40, "land": 56}`, 60 fps, and at least 130 frames. Only the landing makes a sound. The `flight` marker defines a speech boundary and triggers no effect. Older events using `frame` still work.

```json
{
  "timing": "timing.json",
  "speech": [[0, "flight"], [72, 110]],
  "cues": [
    {"marker": "land", "id": "fs:406270", "gain_db": -8}
  ]
}
```

For a `scissors` project using this format, run `python -I -X utf8 "$HOME/.agents/skills/scissors/scripts/sync.py" .` from the project root. See `references/sync.md` for instructions on connecting `SoundLayer` and checking versions. For a standalone track, one command is enough.

```bash
python -I -X utf8 "$S/scripts/sound.py" render src/cues.json --out public/sound-01
```

- An event accepts either `marker` or `frame`. To place a response two frames later, add `"offset_frames": 2` alongside `marker`. Rebuild after moving a marker. `"take": "auto"` cycles through the available takes of a sound in the order the cues appear in the plan. The sequence is reproducible on subsequent runs.
- `speech` specifies actual speech intervals `[start, end)` using frames or markers. Alternatively link the verified ranges via `"speech_file": "speech.json"` per [sync.md](sync.md). Omit both for no ducking. The voice stays in the original project. Effects fade down over the 50 ms before a line and return to their previous level over the 250 ms after it. Set `duck_db` on an event or the plan to a value from −60 to 0 dB. Otherwise, the Wyzowl recommendation or −6 dB applies. This feature does not detect speech automatically.

- Instead of `timing`, you can specify `"fps": "30000/1001", "frames": 180`. Global frame numbers start at zero. `frame` sets the event time. The script starts the file earlier by the `sync` offset and trims any audio outside the timeline. Check `trim_front` and `trim_tail` in `placements.json`. If an important phase of the movement is missing, choose a shorter sound or change the accent.
- Wyzowl uses the creator’s `sync.at` by default. For other sounds, use `"sync": "onset"` for the attack, `"peak"` for the center of the highest-energy 10 ms window, `"end"` for the finish, or `"start"` for the start of the file. A numeric value such as `"sync": 0.117` aligns the sample at 117 ms with the specified frame. For multiple hits or background noise, inspect the waveform and choose the intended contact manually. Different takes may have different delays.
- If the source contains multiple hits, isolate the one you need with `"region": [0.285, 0.65]` in seconds. The `sync` position is measured from the start of the full file and must fall inside this region. Other uses of the same file are unaffected. In the report, `source_in` and `source_out` give the region boundaries in samples, and `sync_sample` is relative to `source_in`.
- `gain_db` adjusts the level relative to the file and defaults to −10 dB. `pan` ranges from −1 to 1 and attenuates the opposite channel. Start with a quiet accent and check it against the speech. The script caps the bus peak at −3 dBFS by attenuating the entire bus, without automatically boosting quiet passages. This is a separate effects track. Do not normalize it to the loudness of the full program.
- For an external file, use `file` instead of `id`. The path is relative to the plan. Fill in `source`, `author`, `license`, and `proof` if available. See `references/sources.md` for a template and guidance on unverified rights.
- Set `--out` to a new directory for each version. `files/` contains the selected WAV files in 48 kHz, 24-bit PCM. `sources.json` contains original hashes and links, and `CREDITS.md` lists the sources. `render` also produces the stereo track `sfx.wav` and the report `placements.json`. Keep the plan and these files for project handoff. Do not publish the entire `public/` directory if it contains assets with redistribution restrictions.

## Connect and verify

In Remotion, place `Audio` at the top level of the root composition, starting at frame 0. Do not duplicate effects if the finished WAV is already in the master mix. In a project using `@remotion/media`, import it as follows.

```tsx
import {Audio} from '@remotion/media';
import {staticFile} from 'remotion';
// Inside the composition
<Audio src={staticFile('sound-01/sfx.wav')} />
```

For an existing video and loudness checks, see `references/mix.md`. You can verify actual accent placement against a selected audio track of the export (`--track N`, zero-based, default 0). The example below assumes a project with `src/timing.json` and effects built separately. If you built the track with `sync.py`, use the paths from `src/sound-studio.json` as described in `references/sync.md`.

```bash
python -I -X utf8 "$HOME/.agents/skills/scissors/scripts/review.py" out/final.mp4 --expect src/timing.json --placements public/sound-01/placements.json --stem public/sound-01/sfx.wav
```

Keep the originals. Confirm that the voice, music, and all planned accents are present. Check LUFS and true peak on the final mix. Play a couple of key moments at normal speed, especially around speech. If you cannot listen, state exactly what you measured and provide a short sample with timecodes. Do not present measurements as a listening check.

Deliver the result in the requested format, explain where to adjust timing and levels, and flag only significant caveats about sources or missing effects.

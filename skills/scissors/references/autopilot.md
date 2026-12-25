# Autopilot: from a short prompt to a finished video

If the user gives a short prompt such as “Make a 30-second video reviewing my project” or “Put together a vertical video about my product,” skip the questionnaire. Choose sensible defaults, state them in one line, and carry the work through to a verified export. Ask a question only if you genuinely cannot identify the topic or project, or cannot choose the main material without an answer.

## Default profile

| Setting | Default |
|---|---|
| Frame | 1080×1920, 9:16, standalone vertical composition |
| Frame rate | 60 fps. Keep the original frame rate when working in an existing project. |
| Duration | Use the prompt. Default: 30 seconds = 1800 frames at 60 fps. |
| Codec | H.264 High, yuv420p, bt709, `+faststart`. Use the selected preset’s CRF and AAC bitrate. |
| Loudness | Aim for −14 LUFS for social media, true peak ≤ −1 dBTP. |
| Style | Motion: one base, one primary color, one accent, Manrope with Cyrillic support, and pauses for reading. |
| 30-second structure | 0–1.5 s hook → 1.5–3 s context → 3–22 s body → 22–27 s payoff → 27–30 s one CTA |
| Sound | Attached music and 4–8 effects timed to actual contact points. Without music, use silence apart from effects tied to actions. |
| 3D | Use 1–2 accents if they help explain the subject. Otherwise, use 2D graphics or Blender primitives. |

The user’s instructions take precedence over the table. `export.py` uses the settings of the selected preset. To keep the default 60 fps, pass `--fps 60`. Do not describe the output as CRF 16/AAC 320k until you have verified the actual export.

## Step 1. Gather facts in the source root

Keep the user’s **source root** separate from the **edit root**. Do not inspect an empty scaffold for project facts or write the plan into the edit project before creating it.

For a project overview, run this from the source root:

```bash
S="$HOME/.agents/skills/scissors"
SOURCE=.
python -I -X utf8 "$S/scripts/project_brief.py" "$SOURCE" --out "$SOURCE/out/project-brief.json"
```

`project_brief.py` reads the README, metadata, code files, and actual media and identifies the technology stack. It skips `.env`, keys, history, version control data, `node_modules`, and caches. Take only verified facts from the brief: the name, description, dependencies, launch commands, screenshots found, and 3–5 actual capabilities. Do not invent numbers, metrics, testimonials, features, prices, or interfaces.

If there is no topic and you cannot identify the project from the material, ask one question. If you have neither screenshots nor a working interface, do not draw a fake dashboard. Present the facts using typography, a diagram, code, or a 3D metaphor, and list the missing materials.

## Step 2. Create the edit root before writing `src/*`

For a new project, first choose a new, empty directory for `EDIT` and create the project there with `project.py`. The script refuses to overwrite a nonempty directory. That safeguard is not a reason to delete files.

```bash
# 2D:
python -I "$S/scripts/project.py" ./edit --flat
# 3D: omit --flat
cd ./edit
cp "$S/assets/hook-plan.md" src/hook-plan.md
mkdir -p public/audio
```

Copy the selected local media from `SOURCE` into `EDIT/public/` before running analysis and build commands. Do not modify the originals or hotlink the user’s files. If the user already has a Remotion or Blender project, do not scaffold over it. Work in its root and preserve its dependencies, resolution, frame rate, and structure. Once you create or select `EDIT`, all `src/*`, `public/*`, and `out/*` paths and the commands below refer to that directory. `project-brief.json` remains the report on the source root.

## Step 3. Script and timing

First complete `src/hook-plan.md`. Under **Viewer contract**, specify **Target viewer** and a single takeaway under **What the viewer can explain or do afterward**. Under **Promise and payoff**, state the promise in the **Opening line** and fill in **First frame**, **Early proof**, **Main question** if needed, and **Payoff**. Complete **Story beats**, the **Pre-edit checklist**, and one **Next iteration hypothesis**. Leave no placeholders. Then create `src/timing.json` using global frame numbers from the root composition. Include `hook`, `payoff`, and `end`. Add `proof` and `development` as the story requires. Store numeric frame positions for edit events only in that file. `beats.json` and `lyrics.json` may contain their own local frame numbers for the music grid.

Here is the structure for 30 seconds at 60 fps. The values are examples, not a universal rhythm.

```json
{
  "width": 1080,
  "height": 1920,
  "fps": 60,
  "frames": 1800,
  "markers": {"hook": 0, "proof": 120, "development": 540, "payoff": 1320, "end": 1620}
}
```

## Step 4. Music: choose the window first, then build the final JSON files

Look for an `mp3`, `wav`, `m4a`, `flac`, `ogg`, or `aac` file among the user’s attachments or in the project. If there is only one, use it. If there are several and the main track is unclear, choose by filename, looking for `music`, `soundtrack`, or `audio`, and state your choice. Ask only when the candidates are equally suitable.

You can scan the full song once to choose a drop, but **after selecting the window, recalculate both JSON files using the same absolute start and end times**. Do not leave full-track data in the final `src/beats.json` or `src/lyrics.json`.

Example: use seconds 9–39 of the original song for 30 seconds of video:

```bash
START=9
END=39
DURATION=30
FADE_OUT_START=29.4

python -I -X utf8 "$S/scripts/beats.py" public/audio/song.mp3 \
  --start "$START" --end "$END" --fps 60 --out src/beats.json
python -I -X utf8 "$S/scripts/lyrics.py" public/audio/song.mp3 \
  --start "$START" --end "$END" --fps 60 --out src/lyrics.json
ffmpeg -y -ss "$START" -i public/audio/song.mp3 -t "$DURATION" \
  -af "afade=t=in:st=0:d=0.02,afade=t=out:st=${FADE_OUT_START}:d=0.6" \
  -c:a aac -b:a 320k -ar 48000 public/audio/music.m4a
```

`beats.py` and `lyrics.py` store times and frames **relative to the start of the window**. A drop at 12 seconds in the song therefore lands at 3 seconds in the video. Do not mix that timing with JSON calculated from the start of the full song. Align `hook`, `payoff`, and intermediate events with `beat_frames` or `hit_frames` from this window. If there is no music, skip this entire step and do not invent a BPM.

For synced lyrics, use only `lines[].frame`. If the result is plain text, instrumental, or no match, proceed without karaoke. Do not publish someone else’s full lyrics without the necessary rights.

## Step 5. Assets, picture, and sound

- Use actual project screenshots and recordings as the main material. Copy them to `public/` and keep important parts of the interface visible.
- If you need a 3D accent, use `models.py` to find only a permitted CC0 model. Keep `manifest.json`, check scale, lighting, and materials, and do not run third-party scripts. If the network is unavailable, use a primitive or a 2D diagram.
- Read `references/motion-guide.md`, `motion-design.md`, and `render.md`. Show cause and effect through action rather than inventing a UI. Cut on beats or hits, not at round-number timestamps.
- For SFX, read `sound-guide.md`. Create `src/cues.json` only for actual contacts and specify `speech` intervals if there is speech. Run `sync.py` and mount `SoundLayer` once at the top level. Do not create a voice track from text alone or duplicate music already in the mix.

## Step 6. Verification and delivery

Run the applicable checks from `EDIT`:

```bash
python -I -X utf8 "$S/scripts/check_plan.py" . --strict
# Only if cues/SoundLayer are present:
python -I -X utf8 "$S/scripts/sync.py" . --check
npm run check
npm run list
npm run still -- <Composition> out/check.png --frame=0
npm run render -- <Composition> out/final.mp4 --codec=h264 --crf=16 --audio-codec=aac
python -I -X utf8 "$S/scripts/frames.py" out/final.mp4 out/frames --times 0,1.5,5,15,22,29 --sheet
python -I -X utf8 "$S/scripts/review.py" out/final.mp4 --expect src/timing.json --markers
```

If the project uses SoundLayer, add `--placements` and `--stem` using the paths in `src/sound-studio.json`. For silent video, skip `sync.py`, `placements`, and `stem`. A video without audio is valid. `review.py` checks dimensions, frame rate, duration, loudness, and SFX. It does not establish that the music matches the selected source window. For music, separately verify `window_start`, `duration`, `fps`, and `music.m4a`, inspect the final track with `ffprobe`, and listen to it. If you cannot listen, report only the measurements and what remains unverified.

Open the contact sheet and watch the opening, the most demanding demonstration, the payoff, and the ending at normal speed. Before delivery, list missing source materials, unverified facts, and skipped checks. Deliver the video and editable project. Identify where to edit text, markers, sound, and music, and include model licenses and the actual export settings. Do not promise that the video will go viral.

## When to ask one question

- The source root contains no project or topic, and you cannot identify the main subject.
- Several music files are equally suitable, and their names do not help you choose one.
- The user requests unavailable or nonexistent material that is genuinely essential to the result.

In all other cases, choose a default, state it in one line, and continue.

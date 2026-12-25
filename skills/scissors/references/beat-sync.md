# Music, Beats, Lyrics, and Speed Ramps

Scripts in `scissors/scripts/`:

- `beats.py MUSIC --out src/beats.json [--start S --end E] [--fps 60]` — tempo, beats, downbeat phase, strong onsets (hits), RMS energy per 0.5 s, and frame numbers.
- `timemap.py SRC OUT ramps.json [--fps 60] [--size 1080x1920] [--blend 3]` — applies a speed ramp frame by frame using ffmpeg.
- `lyrics.py SONG --out src/lyrics.json [--fps 60] [--start S] [--end S]` — finds synced or plain lyrics on LRCLIB using file tags or a query.

If the video uses a song excerpt, choose the window **before** the final analysis and pass the same absolute `--start` and `--end` values to `beats.py` and `lyrics.py`. Both JSON files will then report times and frame numbers relative to the start of the window (frame zero of the video). Analyze the full song only to scout for a suitable excerpt. Once you’ve cut the window, stop using the full-song JSON as your marker source.

Example for a 9–39 s window at 60 fps:

```bash
S="$HOME/.agents/skills/scissors"
python -I -X utf8 "$S/scripts/beats.py" public/audio/song.mp3 \
  --start 9 --end 39 --fps 60 --out src/beats.json
python -I -X utf8 "$S/scripts/lyrics.py" public/audio/song.mp3 \
  --start 9 --end 39 --fps 60 --out src/lyrics.json
```

`beats.py` requires `librosa`, `numpy`, and `soundfile`: `pip install librosa numpy soundfile`.

If you first cut `public/audio/music.m4a`, you can analyze that file without an offset (`--start 0`, and `--end DURATION` if needed). Do not mix this approach with JSON calculated from the full song.

## 1. Music analysis

`src/beats.json` contains `tempo`, `beat_period`, `beats`, `downbeats`, `hits`, `beat_frames`, `downbeat_frames`, `hit_frames`, `energy_per_0_5s`, `duration`, `window_start`, and `fps`. Times are in seconds relative to `--start`; frame numbers use `--fps`.

- Beat period `P = 60 / BPM`. At 60 fps, a beat at 120 BPM = 30 frames; at 30 fps = 15.
- **Hits are not always beats.** They can be vocal accents, the ends of risers, or drops. When you want to emphasize a moment, cut to a hit rather than following the metronome.
- `librosa` can lock onto half-time or double-time. Check against the genre: pop 90–130 BPM, trap 130–160 (often perceived as half-time), EDM 120–128, phonk 130–150. If the grid looks wrong in a test, recheck with `P × 2` or `P / 2`.
- To locate a drop or chorus on the energy curve, look for the largest RMS jump after a quiet passage. Do not treat every local maximum as a drop.

## 2. Song window

- For a short video, the window is usually 7–30 s; for a 30-second video, use a 30-second window or the track's natural length. Start the window **on a downbeat** and end it on a downbeat or at the end of a phrase (4 or 8 bars).
- Put the strongest visual on the drop. If the song's drop is at 12 seconds and it should land at 3 seconds in the video, the window starts at 9 seconds.
- Choose `START` and `END` first, then analyze the source song with `--start START --end END`. In the resulting JSON files, the timing of `beats`, `downbeats`, `hits`, `energy_per_0_5s`, and `lines[].frame` is relative to the start of the window. Don’t copy over the full track’s 12-second marker unchanged if the excerpt starts at 9 seconds: it belongs at the 3-second mark in the video.
- A trending sound on TikTok/Reels starts at a fixed point in the app. If the post will use the built-in sound, align the edit to that point and export a version with the reference track for checking.
- At the start of the window, use a 10–50 ms fade-in to avoid a click if the window does not start on a transient. At the end, use a 0.3–1.5 s fade-out or a hard ending on a hit.

Cut the window into `public/audio/music.m4a` (for `<Audio>` in Remotion or for mixing). Use `END-START` for `DURATION` and `DURATION-0.6` for `FADE_OUT_START`. The example below runs as written for a 9–39 s window:

```bash
START=9
END=39
DURATION=30
FADE_OUT_START=29.4
ffmpeg -y -ss "$START" -i song.mp3 -t "$DURATION" \
  -af "afade=t=in:st=0:d=0.02,afade=t=out:st=${FADE_OUT_START}:d=0.6" \
  -c:a aac -b:a 320k -ar 48000 public/audio/music.m4a
```

After cutting, use `ffprobe` to check that the duration of `music.m4a` matches the window in `beats.json`, and that `timing.json` uses the same fps and frame count. If you analyze the already-cut file, pass `--start 0` and do not add the original `START` a second time.

## 3. Grid and events

```python
fps = 60
fr = lambda t: round(t * fps)           # nearest frame
U = beat_period / 2                     # half-beat (8th note) for a dense track
```

- **Cuts:** use beats for flow and hits for impact. Cutting on every beat gets tiring: cut every 2 or 4 beats, and use every beat only in short 2–4 s bursts before a drop.
- **Lead-in:** cutting 1–2 frames **before** a beat feels tighter on phones (audio latency + perception). Test both options and stick to one rule.
- **Flashes, shakes, zoom punches:** trigger them on hits and let them decay over 2–6 frames.
- **Text:** bring a word in on a vocal syllable or a beat; keep a standalone word on screen for at least 0.4 s and a word in a rhythmic line for about 0.25 s.
- **Speed or effect changes:** use a downbeat or a drop.
- Record the reason for each event in `src/timing.json`. Align the markers `hook`, `proof`, `development`, `payoff`, `end`, and additional event names (`hit_1`, `turn`, `check`) with beats and hits from `src/beats.json`. Store edit frame numbers only in `timing.json`; sound accents in `src/cues.json` refer to the same markers.

## 4. Speed ramps (velocity)

A time map defines `src_t = f(out_t)` using segments in which the speed changes smoothly:

```json
{
  "src_start": 2.0,
  "segments": [
    {"dur": 0.8, "speed": [1.0, 1.0]},
    {"dur": 0.6, "speed": [1.0, 4.0], "ease": "in"},
    {"dur": 0.4, "speed": [4.0, 0.3], "ease": "out"},
    {"dur": 1.0, "speed": [0.3, 1.0], "ease": "inout"}
  ]
}
```

```bash
python -I -X utf8 "$S/scripts/timemap.py" public/video/clip.mp4 out/ramp.mp4 src/ramps.json --fps 60 --size 1080x1920 --blend 3
```

- Ramp speed smoothly (smoothstep/cubic curve); an instantaneous 1x→4x jump looks glitchy.
- Go slow (0.2–0.5x) **on** the hit and fast (2–5x) **between** hits. The hit frame should contain the key action: an impact, turn, or look.
- Slow motion requires a high-fps source or interpolation (`minterpolate`, RIFE). Add motion blur in fast sections (`--blend 3+` or `tmix=frames=3`) to avoid strobing.
- `timemap.py` decodes the entire source into RAM at the output size: use short clips or trim the source first. The script handles video only; assemble music and sound separately.
- If the camera is already animated in Blender or the clip has its own motion blur, do not duplicate the effect without a reason.

## 5. Lyrics from LRCLIB

`lyrics.py` reads `title/artist/album` tags and duration using `ffprobe`, searches for a match on `lrclib.net`, ranks results by title, artist, and duration, and saves JSON. If tags are missing, you can pass `--title`, `--artist`, `--album`, `--query "artist song"`, or parse a filename in the form `Artist - Title.mp3`.

```bash
python -I -X utf8 "$S/scripts/lyrics.py" song.mp3 --fps 60 --start 0 --end 30 --out src/lyrics.json --lrc src/lyrics.lrc
```

`src/lyrics.json` contains `match` (id, trackName, artistName, duration, `confidence`, `duration_diff`), `instrumental`, `synced`, `lines`, and the original `plainLyrics`/`syncedLyrics`. Synced lines have `time` (seconds from the start of the window) and `frame` when `--fps` is set; `--start`/`--end` trim the window. If only plain text is found, `time` and `frame` will be `null` — **do not invent timings**; time the lines to the actual speech or music, or skip word-level synchronization. For instrumentals, the script saves an empty `lines` array. `--pick 2` selects the second result, and `--query` searches using a free-form string.

- Never invent song lyrics if LRCLIB finds nothing or the network is unavailable: the script exits with an error, and the video is made without lyric subtitles.
- Song lyrics are copyrighted material. Use them for internal timing notes, or display short lines if the user has the rights; do not publish the full lyrics of someone else's song as your own content. If in doubt, keep only short key phrases or omit lyric subtitles.
- For synced subtitles, use `frame` from `src/lyrics.json` as the start of a line; keep it on screen until the next line starts or the phrase ends, allowing enough time to read it.

## 6. Music, speech, and effects

- Keep music in the background, typically −18 to −12 dB under speech or effects. Duck it during speech. Effects (whooshes, clicks, impacts) belong on visible contacts and hits, not on every beat.
- If music is the only sound, check the mix level against `references/mix.md` (targets: −16 to −14 LUFS, true peak ≤ −1 dBTP; platform requirements take priority).
- In Remotion, add the music as a separate `<Audio>` component at the top level next to `SoundLayer` (effects are already ducked under `speech`), or assemble the final mix through ffmpeg using `references/mix.md`. Do not duplicate the track.
- For a social platform's built-in sound, provide a silent version for upload and a version with the reference track for checking; state the exact second where the sound starts.
- If you cannot listen, report only measured values (BPM, cut frames, LUFS, true peak) and ask someone to check by ear; do not write “sounds synchronized” without listening.

## 7. Verification

- Detect cuts in the render (`ffmpeg -i final.mp4 -vf "select='gt(scene,0.3)',showinfo" -f null - 2>&1 | grep pts_time`) and compare: cut time × fps = the planned frame, with a tolerance of ±0–1 frame.
- For debugging, lay a click track over the beats (`aevalsrc` with sine bursts) and use `scripts/frames.py` to extract frames at hits.
- Check that `beats.json`, `lyrics.json`, and `timing.json` use the same `fps`, and that `beats.json.window_start` matches the selected source-song window. `lyrics.json.query.window_start/window_end` should have the same absolute boundaries; `lines[].frame` is already local to the window.
- `check_plan.py` checks the plan structure, marker boundaries, and cue references, but it does not open `beats.json` or prove that a marker belongs to `beat_frames`/`hit_frames`. A story marker does not have to coincide with a musical hit; check musical alignment separately using the JSON, cuts, and frames.
- `review.py` checks SFX using `--placements/--stem`, but does not compare the music reference with the final mix. For music, check `music.m4a`, inspect the final audio track with `ffprobe`, and listen to the selected window. Neither a LUFS reading nor the review JSON alone confirms that the music is correct.
- If the grid sounds off, recalculate the tempo as half-time/double-time and rebuild the markers; do not stretch clips “by eye.”

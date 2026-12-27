# Music, beats, lyrics and speed ramps

Identify what each file contains. A lone WAV could be speech. Work with supplied material or authorized local files. Never search the web for protected recordings. Without a track, do not invent a tempo or drop. For background music without beat sync, go to §§6–7. For speed changes see §4, and for speech see `captions.md`.

## 1. Choose an excerpt

- For a music-led edit, select a distinctive phrase **before** placing markers. For a narrative, preserve the natural cadence of the speech first. For example, to land an accent at 12 seconds in the source on the third second of the video with music playing from frame zero, start the excerpt at 9 s. Only mark accents you can hear.
- Listen for a strong opening beat and an ending at a phrase boundary (perhaps 4 or 8 bars) where the recording supports it. A brief musical insert can cover just part of the video. Use whole-track analysis to find candidates, then derive the final grid from the selected excerpt.

## 2. Use the same window for analysis and playback

This example uses a source at least 39 s long, the window `[9,39)` and a 60 fps project. Substitute your own parameters. `beats.py` requires `librosa`, `numpy` and `soundfile`. Both this script and `lyrics.py` take a numeric `--fps`. Use a sufficiently precise decimal for fractional rates. Keep previous versions and avoid overwriting user files.

```bash
S="$HOME/.agents/skills/scissors"
SONG=public/audio/song.mp3
START=9 END=39 FPS=60
python -I -X utf8 "$S/scripts/beats.py" "$SONG" --start "$START" --end "$END" --fps "$FPS" --out src/beats.json
ffmpeg -n -ss "$START" -i "$SONG" -t 30 \
  -af 'afade=t=in:st=0:d=0.02,afade=t=out:st=29.4:d=0.6' \
  -c:a aac -b:a 320k -ar 48000 public/audio/music.m4a
```

Set `-t = END − START` and start the fade-out at the duration minus the fade length. To eliminate clicks, try a 10–50 ms fade-in and a 0.3–1.5 s fade-out. Preserve the intended attack or abrupt ending. When analyzing a trimmed file, use `--start 0`, record the original window in the plan and avoid subtracting its start twice. Edit directly from the original where possible to avoid repeated compression.

## 3. Map events to the edit

- In `src/beats.json` check `source`, `window_start`, actual `duration`, `fps`, `tempo` and `beat_period`. The arrays `beats`, `downbeats` and `hits` use local seconds. Their counterparts `beat_frames`, `downbeat_frames` and `hit_frames` use local frames. When music enters later, **global frame = music entry frame + local frame**. Discard events at or beyond the end of either the window or the timeline, including values rounded to the excluded boundary.
- `60 / BPM` gives the period in seconds (120 BPM at 60 fps = 30 frames). Phase must be determined separately. A value of `tempo=0` or `beat_period=null` means there is no reliable grid. Check for half-time or double-time detection against the phrase. The `downbeats` estimate assumes a four-beat cycle. A jump in `energy_per_0_5s` suggests a possible drop. The `hits` array contains strong attacks that may fall off the beat. Raising `--hit-threshold` from 0.8 toward 1 keeps fewer peaks.
- Transfer only the events you need into `src/timing.json`. Try changing shots every 2–4 beats or on an accent, with closer cuts during a short buildup. Avoid cutting on every beat or shifting all tracks to compensate for assumed phone latency. Compare edit points at 1× and check reading time. Story markers can fall between beats.

## 4. Speed ramps

The map specifies the source time for each output frame. `src_start` is in source seconds and `dur` is in **output** seconds. Speeds must be nonnegative. Valid `ease` values are `linear`, `in`, `out` and `inout`. Sample `src/ramps.json` follows.

```json
{"src_start":2.0,"segments":[
  {"dur":0.8,"speed":[1,1]},
  {"dur":0.6,"speed":[1,4],"ease":"in"},
  {"dur":0.4,"speed":[4,0.3],"ease":"out"},
  {"dur":1.0,"speed":[0.3,1],"ease":"inout"}
]}
```

```bash
python -I -X utf8 "$S/scripts/timemap.py" public/video/clip.mp4 out/ramp.mp4 src/ramps.json --src-fps 120 --fps 60 --size 1080x1920 --blend 3
```

- Set `--src-fps` to the true CFR source rate and `--fps` to the editing rate. For VFR footage, align the time base first (`ffmpeg.md` §1). The script decodes the **entire** clip into RAM at output size, center-crops it and outputs silent video. Use a short section with handles and recalculate `src_start` after trimming. Choose an unused output filename.
- Calculate source consumption by integrating speed over time. Summing `dur` gives the output duration. The script rounds each `dur × fps` separately and repeats the nearest edge frame outside the available range. Check length, boundaries, unintended freezes and the intended phase of the action. Edit audio and titles separately.
- Try 2–5× between actions and 0.2–0.5× on the gesture itself. Clean slow motion requires a high enough capture rate or verified interpolation. At 120 → 60 fps, 0.5× is possible without repeats, while 0.3× needs additional frames. `--blend` averages frames above 1.5× and cannot recover missing motion. If motion trails are already present or edges double, compare with `--blend 1`.

## 5. Use lyrics only when needed

Use supplied timing data first. `lyrics.py` performs an **online** lyrics lookup via LRCLIB. It does not transcribe speech. Only when lyrics are requested, rights are in place and metadata sharing is authorized, use the same source parameters as in §2.

```bash
python -I -X utf8 "$S/scripts/lyrics.py" "$SONG" --start "$START" --end "$END" --fps "$FPS" --out src/lyrics.json
```

Refine a search based on tags or the filename with `--title`, `--artist`, `--album`, `--query` or `--pick 2` (second result). Check `match`, track version, duration, `confidence` and `query.window_start/window_end/fps`. For `synced` results, `lines[].frame` marks the line start relative to the window. Use the next line or phrase ending for the end, allowing time to read. Check phrases that began before the window manually because filtering uses the **start** of each line. A `plain` result has no timings and `instrumental` has no lines. If the text or network is unavailable, skip karaoke and never invent words. `--lrc`, `plainLyrics` and `syncedLyrics` may include the entire source text beyond the local window. Do not redistribute them without rights.

## 6. Mix

Add the music once, either with `Audio` in Remotion or in the master mix. `SoundLayer` handles effects and cannot duck a separate music track. Lower the background under speech, keep consonants clear and avoid duplicate effects. Choose levels by ear and check the finished mix against `mix.md`. If the platform will add music, retain voice and SFX in a music-free version and specify the verified entry point. Only provide a guide-track version if the recording is authorized.

## 7. Verify

Check the excerpt length and final streams with `ffprobe`. Match the window and FPS to the JSON, then compare planned accents against actual cuts and adjacent frames. A separate click track can help diagnose sync issues. Remove it from the final export. `check_plan.py` does not verify the beat grid. `review.py --placements … --stem …` checks effects only. Listen to the opening, key moment and ending. BPM or LUFS alone cannot establish audible sync. Follow `delivery.md` for the full export.

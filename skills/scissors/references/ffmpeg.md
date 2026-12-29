# Preparing, assembling, and exporting video with FFmpeg

Find `scripts/probe.py`, `scripts/frames.py`, and `scripts/export.py` in `scissors/scripts/`. Run each with `python -I -X utf8 "$S/scripts/<name>.py"`.

- `probe.py IN...` reports display size after sample aspect ratio and rotation, coded dimensions when different, approximate fps, HDR indicators, duration, audio and embedded subtitle tracks. Each `s:N` lists the subtitle codec, language (`und` if unknown) and default or forced flags when set. Embedded artwork flagged `attached_pic` does not count as footage. Preserve `duration unknown` as unknown. A probe failure produces `ERROR` and exit code 1 after processing all files. It tells you nothing about whether the video has sound.
- `export.py IN OUT --preset instagram|tiktok|shorts|youtube|master|preview [--track N]` transcodes the input. See §3 for limitations.
- `frames.py IN OUTDIR (--times 0.5,3,7.2 | --every 1 | --cuts) [--sheet]` extracts additional frames for selection. Avoid duplicating the `review.py` contact sheet without a reason.

## 1. Probe and normalize first

Watch for these issues in phone footage.
- **Rotation** — iPhones store landscape pixels with a rotation flag. FFmpeg auto-rotates on decode unless you set `-noautorotate`. OpenCV `VideoCapture` may skip rotation. Check `frame.shape` and rotate manually if needed.
- **FPS and VFR** — Preserve the frame rate of the existing edit or primary footage, including rates like `30000/1001`. A mismatch between `r_frame_rate` and `avg_frame_rate` in `probe.py` warrants investigation but does not prove variable frame rate. If in doubt, check presentation intervals over the relevant range with `ffprobe -v error -select_streams v:0 -show_frames -show_entries frame=best_effort_timestamp_time -of csv=p=0 IN.mov`. For VFR footage, cut at timestamps and avoid estimating time from `frame number / average fps`. For frame-by-frame assembly, choose a common constant frame rate for the project and conform working copies and final footage to it once, for example with `-vf fps=30000/1001`. Verify duration, sync, and smooth motion. [FFmpeg](https://ffmpeg.org/ffmpeg.html#Video-Options) may duplicate or drop frames during conversion. Duplicates add no motion detail.
- **HDR** — Look for `color_transfer=arib-std-b67` (HLG) or `smpte2084` (PQ). Untreated footage can look washed out or gray in SDR. Use tone mapping.

```bash
# HDR (HLG or PQ) -> SDR Rec.709, CPU zscale path
-vf "zscale=t=linear:npl=100,format=gbrpf32le,zscale=p=bt709,tonemap=tonemap=hable:desat=0,zscale=t=bt709:m=bt709:r=tv,format=yuv420p"
```
`hable` gives a filmic look. `mobius` retains more saturation. If zscale is missing, use `libplacebo` (`-vf libplacebo=tonemapping=bt.2390:colorspace=bt709:color_primaries=bt709:color_trc=bt709`).

- **Apple Log / camera log** — Apply the manufacturer's Log → Rec.709 LUT first (`lut3d=AppleLog_to_Rec709.cube`), then grade.
- **10-bit sources** — Keep intermediates at 10 bits (`-pix_fmt yuv422p10le` ProRes or `yuv420p10le` x265) when grading heavily. Convert to 8-bit `yuv420p` only on final export for social media.

## 2. Architecture of a build script

```
sources/ (never modified)
edit/
  build.py          # regenerates everything from sources + data files
  edl.json          # optional source selections, see agents.md
  segments/         # reusable high-quality intermediates when needed
  overlays/         # PNG / PNG-sequence / ProRes 4444 / WebM alpha
  preview.mp4, final.mp4
```

For a short clip, a single filter graph can assemble the originals and encode once. For repeatable revisions, store selections separately (source `in/out` points per `agents.md`) and cache only unchanged segments. Keep draft proxies out of the final export. When using intermediate passes, follow these steps.

1. Combine trimming, speed changes, cropping, color, and frame-rate conversion in one pass per clip. For a lossless master, use a codec such as FFV1 with appropriate bit depth and chroma subsampling. ProRes 422 HQ and x264 CRF 10 offer high quality with some loss.
2. **Concat** segments with the concat demuxer and `-c copy` when no transitions are needed (all segments must share codec, resolution, fps, pix_fmt, timebase).
3. **Overlays and text** in one final pass over the concatenated video, then encode once to the delivery spec.
4. Audio is built separately (music + SFX + dialogue → one WAV), then muxed in the final pass.

### Accurate trim

```bash
# Example: 30 fps SDR project, video only. Use your sequence rate; no scaling if not needed.
ffmpeg -n -ss 12.40 -i IN.mov -t 2.333 -vf "fps=30,scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920" \
  -c:v libx264 -crf 10 -preset medium -pix_fmt yuv420p -an seg_003.mp4
```
Never use `-c copy` for trims that must be frame-accurate (it snaps to keyframes).

### Fill 9:16 from 16:9

- **Crop** (cover): `scale=-2:1920,crop=1080:1920:(iw-1080)*X:0` with X 0..1 to choose the subject position (track it if the subject moves).
- **Blurred background** (contain): `split[a][b];[a]scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,boxblur=40:2[bg];[b]scale=1080:-2[fg];[bg][fg]overlay=(W-w)/2:(H-h)/2`

### Concat

```bash
# list.txt:  file 'segments/seg_001.mp4'  (one per line)
# Use a local list you created, with safe relative paths only.
ffmpeg -n -f concat -i list.txt -c copy joined.mp4
```

### Transitions with xfade

```bash
ffmpeg -i a.mp4 -i b.mp4 -filter_complex \
 "[0:v][1:v]xfade=transition=fade:duration=0.5:offset=4.5,format=yuv420p[v]; \
  [0:a][1:a]acrossfade=d=0.5[a]" -map "[v]" -map "[a]" out.mp4
```
`offset` = first clip duration − transition duration. Types: fade, fadeblack, fadewhite, wipeleft, slideup, smoothleft, circleopen, radial, zoomin, hblur, pixelize, dissolve… Chain offsets cumulatively for many clips (each xfade shortens the total by its duration).

### Overlays

```bash
# static PNG (full-frame, transparent) for the whole video — no -loop needed
[0:v][1:v]overlay=0:0:format=auto
# time-limited
overlay=0:0:enable='between(t,2.0,5.5)'
# animated overlay clip starting at T in the output
[1:v]setpts=PTS-STARTPTS+T/TB[ov];[0:v][ov]overlay=0:0:eof_action=pass
```
Alpha overlays: PNG sequence (`-framerate 30 -i ov/%04d.png`), ProRes 4444 (`-c:v prores_ks -profile:v 4444 -pix_fmt yuva444p10le`), or VP9 WebM (`-c:v libvpx-vp9 -pix_fmt yuva420p`).
Don't `-loop 1` a 4K RGBA PNG for long videos; it eats RAM. A single-image input is repeated by overlay automatically.

Piping raw frames from Python (PIL/OpenCV compositing) into ffmpeg:
```python
p = subprocess.Popen(["ffmpeg","-y","-f","rawvideo","-pix_fmt","rgb24","-s",f"{W}x{H}","-r","30","-i","-",
                      "-c:v","libx264","-crf","12","-pix_fmt","yuv420p","out.mp4"], stdin=subprocess.PIPE)
p.stdin.write(frame.tobytes())   # numpy uint8 HxWx3, per frame
```
Read source frames the same way (`-f rawvideo -pix_fmt rgb24 -`), which avoids OpenCV rotation and codec issues.

### Speed

- Constant: `setpts=PTS/2` (2x) + `atempo=2.0` (atempo range 0.5-100; chain for more).
- Smooth slow-mo from 30 fps: `minterpolate=fps=60:mi_mode=mci:mc_mode=aobmc:vsbmc=1`, then `setpts=2*PTS`. Check for warping on edges/hands.
- Variable speed ramps: render frame-by-frame from a time-map (see `beat-sync`), never stack many `setpts` expressions.

### Subtitles (last)

```bash
-vf "subtitles=captions.ass:fontsdir=fonts"     # ASS gives full styling control
```

## 3. Export profiles

Use `export.py` for a single local SDR video. Choose a **new filename**. The script refuses to replace a file by default. Use `--overwrite` only for a replacement the user requested. Encoding and measurements complete in a temporary folder beside the destination before publication. The source can never serve as the output. Check `PRESETS` in `scripts/export.py` for project-specific settings.

| `--preset` | Default dimensions | Video | Audio |
|---|---|---|---|
| `instagram` / `tiktok` | 1080×1920 | H.264 High, CRF 17, capped at 25 / 20 Mbps | AAC 48 kHz, 320 / 256 kbps |
| `shorts` / `youtube` | 1080×1920 / 3840×2160 | H.264 High, CRF 16 | AAC 48 kHz, 320 kbps |
| `master` | Source | ProRes 422 HQ, 10-bit, MOV container | 24-bit PCM, 48 kHz |
| `preview` | 720×1280 | H.264, CRF 28, veryfast | AAC 128 kbps |

- The script selects the first video stream excluding cover art and one audio track if present. It defaults to the first audio track. Inspect multitrack masters with `ffprobe -v error -select_streams a -show_streams -of json IN.mov` and listen to identify the intended mix. Count only audio streams from zero. For example, `--track 1` uses the second audio track for both normalization passes and encoding. The output mix becomes `a:0`. An explicitly requested missing track, failed probe or failed measurement stops publication.
- A preset size or `--size` fits the displayed picture, including anamorphic footage, into a square-pixel canvas with padding. Use even dimensions for H.264. The exporter verifies coded and display dimensions before replacing a previous export. Recompose when padding would hide the subject at feed size. For Full HD use `python -I -X utf8 "$S/scripts/export.py" out/master.mov out/web.mp4 --preset youtube --size 1920x1080`. Never use `preview` as a master.
- Without `--fps`, the script skips the `fps` filter. Leave it off when the recording already has the intended rate. For deliberate conversion, pass the actual number or fraction, e.g. `--fps 30000/1001`. The exporter checks the resulting rate before publication. Decimal `29.97` and `30000/1001` describe different clocks. [YouTube recommends keeping the original recording rate](https://support.google.com/youtube/answer/1722171?hl=en).
- The script tags the output as BT.709. It **does not convert HDR to SDR**. Configure color and `-map` separately for HDR or multitrack delivery. For standard social SDR video, use `yuv420p` and `+faststart`. The `--loudnorm` option runs two passes on profiles targeting −14 LUFS and skips `preview`. Enable it only when appropriate. Check peaks after encoding.

### Selectable subtitles

Use a clean picture for a switchable track. Already burned-in words remain visible when the viewer turns the track off. Inspect the master with `probe.py`. Preserve the requested tracks explicitly. By default `export.py` omits embedded subtitles and warns about skipped tracks.

```bash
# Export the second embedded subtitle and add an aligned Russian SRT
python -I -X utf8 "$S/scripts/export.py" master.mov web.mp4 --preset shorts --subtitle 1 --subtitle-file speech.srt --subtitle-language eng --subtitle-language rus
```

- Count subtitles from zero, independently of audio. Repeat `--subtitle N` for embedded `mov_text`, SubRip or WebVTT and `--subtitle-file FILE` for aligned UTF-8 SRT or VTT. Output order is embedded selections first, then files. Omit `--subtitle-language` to inherit embedded languages and use `und` for files. To assign languages, give one ISO 639-2 code per output track in that order.
- MP4 and MOV use `mov_text`. Before publishing, the script checks the number, codec and language of the selected tracks, decodes them back to SRT and compares cue count, plain text and start/end times (2 ms tolerance). Retain editable sources. Check playback with each track enabled and disabled when possible.
- Keep overlapping speakers on separate tracks. Styled subtitles, positioning and forced/default behavior do not reliably transfer between formats and players. Preserve a compatible original container for ASS or bitmap subtitles, or prepare a proofread plain SRT. If the requested track cannot be preserved, report the limitation and leave the prior export intact. Never retry by silently dropping the request.

## 4. Verification

Follow the general procedure in `delivery.md` §§2–3. To diagnose scene changes, run `ffmpeg -i out.mp4 -vf "select='gt(scene,0.3)',showinfo" -an -f null - 2>&1 | grep pts_time`. Flashes may also trigger the detector, while cuts between similar shots can go unnoticed. Check adjacent frames and audio to confirm ambiguous cuts.

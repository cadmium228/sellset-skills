# Video review and delivery

For an existing video, start with §2. Keep the codec unchanged and skip project creation. To export from a master, select a profile from `ffmpeg.md` §3, then follow §2 below. The paths here are Git Bash examples. Set `S="$HOME/.agents/skills/scissors"`. When reviewing someone else’s file or comparing versions, set `--out-dir` to a folder in your workspace. The script creates the folder and refuses to overwrite an existing PNG or JSON. Without this option, it writes beside the video and replaces reports with matching names.

## 1. Builds from a project only

If the project uses `src/reuse.json`, run `python -I -X utf8 "$S/scripts/reuse.py" .` before reusing layers. Resolve changed or unverified dependencies per `reuse.md`. A cache hit covers only the recorded files.

- If the project includes a `scissors` plan, run `python -I -X utf8 "$S/scripts/check_plan.py" . --strict`. This checks completeness, ordering, boundaries, and references. Assess the content and musical alignment separately. Make sure `src/cues.json` uses the same timing.
- If there are `cues` for `SoundLayer`, run `python -I -X utf8 "$S/scripts/sync.py" .` with the previous bank settings whenever effect sources, cues, referenced markers, fps, or duration change. Before rendering, run `python -I -X utf8 "$S/scripts/sync.py" . --check`. Skip this step for speech or music without effects.
- For Remotion, check the project commands. In the standard template, run `npm run check && npm run list` and set `COMP` to the actual ID. Render `npm run still -- "$COMP" out/look.png --frame=0` and another still at a challenging moment. Review a short motion segment at 1×. Remove production markers and replace proxies with originals. A typical final export uses `npm run render -- "$COMP" out/final.mp4 --codec=h264 --crf=16 --audio-codec=aac`. Avoid re-encoding a good export just to match a preset.

## 2. Check the latest version

```bash
VIDEO=out/final.mp4
python -I -X utf8 "$S/scripts/probe.py" "$VIDEO"
```

Verify the expected streams, dimensions, rotation, and fps. Investigate any read error. Choose **one** `review.py` command per file and mix and add all necessary options before running it. For revisions and alternate aspect ratios, follow `versions.md` and give each version or track its own report directory.

```bash
# Example with speech in an existing video and no project
python -I -X utf8 "$S/scripts/review.py" "$VIDEO" --require-audio --out-dir work/review-01
# Alternative for a silent video with a project
python -I -X utf8 "$S/scripts/review.py" "$VIDEO" --expect src/timing.json --markers
```

| Condition | What to check |
|---|---|
| Separate SRT/VTT files | Follow `captions.md` §3 using the actual duration of this version. For burned-in text, also check an encoded frame. |
| Selectable subtitles | Follow `ffmpeg.md` §3. Compare the requested languages and tracks with `probe.py` on the export. Confirm that playback can switch them on and off, or report that player behavior remains unchecked. |
| A `timing.json` file | `--expect src/timing.json` checks dimensions, fps, and duration. `--markers` includes the first and last frames, each marker and as many adjacent frames as fit. If the required positions including the edges and explicit selections exceed 24, replace `--markers` with `--frames 0,24,25,26` using the actual indices in groups of up to 24. Cover both edges across the groups and give each group its own `--out-dir`. |
| Speech, music, or other sound expected | Include `--require-audio`, even with `--expect`. The first audio track is the default. Use `--track 1` for the second audio track **in the exported file**, counting only audio tracks from zero. The selection applies to loudness, timing and SFX matching. Confirm `audio.track` and `audio.stream_index` in the report. Listen for the intended speech or music. For an intentionally silent video without an audio stream, omit both flags and check for an unwanted track. |
| Separately mixed SFX | Add `--placements` and `--stem`. In `src/sound-studio.json`, the corresponding paths are `report` relative to the project root and `public/` + `src` (see `sync.md` §3). Treat `shifted` as an error. `inconclusive` requires further checking before approval. |
| A selected music window | Follow `beat-sync.md` §7 to verify source boundaries, the local beat grid, `public/audio/music.m4a`, and the actual mix. `review.py` cannot confirm the chosen track or drop. |

An early failure, such as missing required speech, may prevent report creation. Record the failure and check the visuals separately if needed. An old report or a rerun that omits a required option cannot establish a pass.

On success, open `*.frames.png` and `*.review.json`. Check `warnings`, appearance, sync, and actual file properties. The report keeps coded `width` and `height` and compares `display_size` with `--expect` after applying sample aspect ratio and rotation. `sample_times` records decoded `pts_s` and playback `time_s` relative to the file start. A label with `est.` or `source: estimate` means the timestamp was unavailable. Verify those positions via `ffmpeg.md` §1 before cutting variable-rate footage.

Check `audio.start_offset_s` and `audio.end_offset_s` when present. Each is the selected audio boundary minus the matching video boundary, in seconds. Negative means earlier, positive means later and `null` means the timestamps or duration were unavailable. Inspect intentional lead-ins or tails before changing anything. Matching stream boundaries cannot establish word or effect sync.

Compare loudness with the brief. A full web mix typically targets −16 to −14 LUFS and a peak ≤ −1 dBTP. Other files may have different requirements (`mix.md`). Use `frames.py` only if you need additional moments. For a suspect file or an integrity check, decode all audio and video streams to the end.

```bash
ffmpeg -nostdin -v error -xerror -i "$VIDEO" -map 0:v -map '0:a?' -f null -
```

## 3. Review the viewing experience

- **Short-form openings you edited** (TikTok, Shorts, Reels, VK Clips and other feed videos). Follow the opening through the next action at normal speed, using “Short-form openings” in `hook-craft.md`. Can a new viewer spot the telling detail before the cut? Does the next beat give them something new? Check for a second intro, a repeated preview or a caption that hides the reveal. For sound-led openings, check the first audible attack and whether the muted version makes the setup clear.

- **Title frames.** Inspect the opening and each new chapter, including the frames where titles animate in. Remove any added decorative heading above the title and its dots, rules or other ornaments. Keep requested wording, speech captions and labels that identify objects.

- **Edits with speech.** For a full edit, confirm visible captions in the encoded video and a matching editable SRT unless the user specifies another format or opts out. Check the opening, fast dialogue and last line. For a narrow revision, preserve the approved caption mode and update only affected cues and timing. A file check or simple export adds no new captions by default.
- **Reveal timing and placement.** When an answer must stay hidden until a specific moment, inspect the last frame before it and the first frame showing it. After splitting a cue, check the reading time on both sides and make sure the earlier text gives nothing away. In Remotion, check text placement and visibility of key objects on both sides of scene changes.

- **3D products.** Inspect the wide shot, macro view, and most difficult angle after encoding. Check that the shape and material remain recognizable without captions, highlights leave letters legible, and scale markings stay steady during rotation. Fix lighting or lettering on the part itself before delivery (`product-3d.md`).
- **Effects.** Compare the busiest section with a version that omits questionable layers (`mix.md`). Can you tell what causes each sound? Is there one main accent? Are there pauses? `SFX timing matches` verifies the source track’s placement. Judge timbre, unwanted overlaps, and artistic quality by ear. Never approve a mix without listening.

Watch a short final video in full at 1×. Then mute it and check the first frame, the most complex supporting evidence, caption legibility, the answer, and the final frame. Listen for word onsets and endings, breaths, clicks, balance, and sync at the start and end. If you find a problem, compare adjacent frames with the cut in the source, fix the cause, repeat the relevant checks, and review the updated final video. For a diagnosis-only request, provide the timecode, observation, and remedy and leave the file untouched.

Deliver the video, editable project, or requested report. Give the actual specifications and identify where to edit text (scenes and `src/hook-plan.md`), timing (`src/timing.json`), sound (`src/cues.json`), music (`public/audio/`, `src/beats.json`, optionally `src/lyrics.json`), captions, and rights information. Distinguish **measured / viewed / heard / unchecked**. For a sampled review, name the segments. List missing assets, unconfirmed facts, and limitations. Never mark an unavailable check as passed.

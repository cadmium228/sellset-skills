# Revisions, comparisons and alternate formats

## Preserve a working version

Identify the master, its timeline and the approved elements. For a revision, keep the master available. Work on a new sequence or project version using existing project conventions. For a file-only edit, use an unused name such as `demo-v03-portrait.mp4`. Keep the matching subtitle track, report and editable changes together. Where a timeline changes, preserve the original timing file as part of the old version. Each version has one active timeline. For simple edits, follow `editing.md` and record old and new times only where they changed.

For repeated builds, `reuse.md` explains how to carry over reviewed outputs. Reuse the active project profile per `direction.md`. Keep the exact timeline for published cuts so a later `retention.md` analysis can name the right events.

## Compare two cuts

Use a visual comparison for a requested comparison or a change that may have disturbed approved material. Work from local files. The first example compares corresponding action after two seconds have been removed. The second checks two full versions from time zero and includes optional marker and audio comparisons. Use actual available paths and ranges and a fresh output directory.

```bash
python -I -X utf8 "$S/scripts/visual_report.py" v01.mp4 work/join --compare v02.mp4 --start 12 --new-start 10 --duration 3 --samples 8 --scan --audio-tracks 0 0
python -I -X utf8 "$S/scripts/visual_report.py" v01.mp4 work/compare --compare v02.mp4 --timings v01/src/timing.json v02/src/timing.json --audio-tracks 0 0
```

- Open `sheet.png` and `report.json`. Each row shows A, B and the amplified RGB difference. `mean_abs_rgb` is the average absolute channel difference on resized, padded samples. It ranks frames for inspection. Compression, reframing or a one-frame shift can produce differences. A small number can hide a critical changed digit. Check the original at full resolution.
- The default window ends at the shorter remaining video. Check the longer tail separately. Align on a common action or verified marker after each material shift. The script uses one fixed offset per window. It cannot infer where a scene moved.
- `--timings` lists declared old/new marker times in seconds, with null for an absent marker. Confirm them against the exports. For an audit of preserved material, use `--scan` for all decoded frames and `--audio-tracks 0 0` for blocks of 4096 samples on the selected audio tracks (zero-based). Both apply to the **aligned window**. After a cut from 6 s to 10 s, compare 0–6 s against 0–6 s and the remaining section from 10 s in A against 6 s in B. Inspect the actual join separately.
- `video_scan` and `audio_scan` compare decoded bytes in sequence order. Check counts, relative presentation time differences, the first mismatching pair and the reported runs (exclusive stop). Match video geometry, sample rates and channel layouts first. A shifted or missing frame can change every later pair. Re-encoding can change bytes across the whole edit, so a mismatch alone does not identify a creative change. Realign on the next intact action, then inspect picture and sound using `delivery.md`.
- Compare approved text, logo placement, quotes, gestures, speech timing and the first unchanged action after the edit. Report the meaningful differences with paired times, the preserved elements actually checked and any uncertainty. If only asked for a comparison, leave both cuts intact.

## Recompose for requested destinations

Build only the requested variants. In a new project, typical display sizes are 1080×1920 (9:16), 1920×1080 (16:9) and 1080×1080 (1:1). Preserve agreed dimensions, frame rate and speech. Prefer separate compositions using the same source selections, event markers and text data. Derive per-format export metadata for `review.py --expect` from the shared timing and actual output dimensions. If the order or duration changes, treat that cut as a new version.

| Source situation | Portrait | Landscape | Square |
|---|---|---|---|
| Two speakers | Reframe to the active speaker when appropriate, or stack two synchronous views | Preserve shared eyelines and the space between speakers | Keep both faces if gestures fit, otherwise switch on the dialogue |
| Screen demonstration | Show a readable detail with a small overview when context matters | Place the result beside the action | Move the result below the action between steps |
| Product in motion | Follow the entire path of the decisive detail. Put copy in the remaining space | Use the space ahead of movement | Center the action and keep extremities clear through the turn |

Use a crop only while the complete action stays legible. For a static image of width W and height H at the intended orientation and square pixels, the largest crop for ratio r is `cw = min(W, H*r)`, `ch = cw/r`. Center it on the focus point and clamp the origin to the available image. For moving subjects, check the whole path and smooth the crop. If both important details cannot fit, change the layout. Preserve geometry. Scaling and padding in `export.py` alone does not reposition titles or recover cropped content.

Reflow title lines, labels and captions at the actual display size. Protect the gesture, mouths, data and interface controls for each platform. Check the busiest frame, longest line, camera travel, opening and ending. Reuse speech timings only for an identical dialogue timeline. Verify each export via `delivery.md` and name files by version and aspect ratio.

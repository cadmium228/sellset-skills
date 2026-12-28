# Analyze a supplied reference

First identify the transferable quality the user wants: pace, framing, typography, sound, a transition or the overall feel. A request for analysis ends with observations and advice. For an edit, turn those observations into decisions about the user's own material. Keep reference files separate from production assets. Use local files without uploading them.

## Measure the relevant passage

For a still, inspect composition, type and palette only. For video, use `S` as in `SKILL.md`. Pick an available range and a new report directory. The example inspects six seconds from the start.

```bash
python -I -X utf8 "$S/scripts/visual_report.py" reference/clip.mp4 work/ref-01 --start 0 --duration 6 --samples 12
```

Read `report.json` and open `sheet.png`. FFmpeg and Pillow are sufficient. Omitting `--duration` analyzes the remaining video. For long pieces choose representative windows such as an opening, a typical transition and the reveal. The report gives display geometry, average fps, audio stream metadata, candidate cuts from FFmpeg scene detection and a sampled six-color palette. The sheet shows evenly spaced target times. A repeated sample can occur with short windows or a low frame rate.

- Treat scene boundaries as leads. A flash or a fast pan can trigger a false cut, and a dissolve or a cut between similar backgrounds can be missed. The median includes the two partial shots at the edges. Check the actual boundaries before describing a cutting rhythm. Use `frames.py --times` for a closer look or `review.py --frames` for exact decoded frame indices. For variable frame rate use presentation timestamps per `ffmpeg.md`.
- For movement, track a point relative to the width and height and compare subject size at the start, maximum change and settle. Check parallax and background edges before describing a zoom. Use `style.md` for the two-point method. A still cannot establish the motion curve.
- For color and text, separate the subject and background from a recurring graphic accent. Estimate letter height relative to the frame, margins and when the text becomes readable. Confirm a font by metadata or supplied files before naming it. The sampled RGB colors are approximate, especially for HDR and letterboxed material.
- Listen to the chosen passage. Identify what initiates the cut, which sound continues across it and where speech gets space. Metadata alone cannot identify a musical accent, instrument or dialogue. Report any unavailable playback.

## Turn observations into an edit

Lead with the strongest transferable choice. For each important moment separate **observed feature**, **likely purpose**, **adaptation** and **what to check**. Cite the reference time only when verified. For example, a demonstration may hold the background still while a hand enters and a number settles. In the new screen recording, keep the control in the same area, let the pointer stop, then expose the resulting value. Check that the change is readable without the narration.

Preserve distinctive user-supplied material only within the brief and rights available. Build new artwork and sound for the new subject. Do not reconstruct a soundtrack from a reference. For a reusable style, save the chosen decisions via `direction.md`. For a comparison with an actual draft use `versions.md`, comparing the relevant action rather than trying to minimize pixel differences across unrelated subjects.

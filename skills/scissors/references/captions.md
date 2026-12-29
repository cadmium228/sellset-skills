# Speech captions and on-screen emphasis

Apply the scope in `SKILL.md` first. A narrow revision preserves the existing subtitle mode, including none. **Captions** convey speech, **emphasis** highlights selected words and **lyrics** belong to a song (`beat-sync.md` §5). A handful of large words cannot replace full captions. For SRT/VTT alone skip project creation and video re-encoding. For a selectable track see `ffmpeg.md` §3.

## 1. Sync to the final speech

Listen to identify the speech track. Ideally, use a clean, edited dialogue stem with any leading silence preserved from composition time zero. Otherwise use a rough export with the cuts locked. For AI narration, check the words against the approved script and derive timing from the recording. Keep any proofread caption track for the same version. A picture-only change requires no new transcription.

### Choose the timing source

For a proofread track alone, `speech_timing.py --captions src/speech.srt --timing src/timing.json --out src/speech.json` builds plain pages without ducking or word highlights. For a verified Fish Audio timeline add `--fish-timeline work/voice-timeline.json` as shown in [voiceover.md](voiceover.md). It derives ducking from project-time segments, including on overlapping dialogue. Use separate caption layers when speakers overlap. For `--protect` or `--require-highlights` use a verified word track instead. An SRT hold or a multiword segment cannot identify the onset of a particular word.

### Russian speech with GigaAM

Run from the editing project (see `SKILL.md` for `S`). Substitute the actual input and an unused output filename. Use the `.vtt` extension for WebVTT. When the file contains multiple audio tracks, choose the right one. For example, `--track 1` selects the second track. The first is the default.

```bash
python -I -X utf8 "$S/scripts/gigaam_captions.py" "out/rough.mp4" "src/speech.srt" --words-json "work/words.json"
```

- Use `--words-json` for dialogue editing, pauses, ducking, reveal protection or Remotion captions. Omit it for a standalone subtitle file. Both outputs must be new. For a proofread SRT, use a separate draft filename when recovering missing word times.
- In iterative edits add `--cache-dir work/.scissors/asr` to reuse recognizer results for identical decoded chunks. This optional **private project cache contains words**. Keep it outside `public/`, version control, exports and the shared model cache. See `reuse.md` for invalidation and handling corrections.
- The word track contains `source` (relative to this JSON, absolute across drives), zero-based audio `track`, `duration_ms` through the end of that audio and an ordered `words` array of `{text, start_ms, end_ms}`. Times are ASR estimates in milliseconds from the input's timeline zero, including leading silence. Repeated words keep separate entries. These are independent of caption line breaks and extra reading time. Keep the raw transcript and local paths in private project storage, outside `public/` and the model cache. Exclude them from unrelated handoffs.
- The first transcription downloads [GigaAM v4 CTC](https://github.com/salute-developers/GigaAM) (~472 MB), verifies SHA-256 and caches the weights at `~/.cache/gigaam/v4_ctc.ckpt`. The pinned code and isolated dependencies are stored alongside them. In a new chat, use the same command and Python interpreter. The script detects the cache on disk. There is no need to copy it into the project. Add `--offline` to work without a network connection. Audio processing stays local.
- Requirements include FFmpeg, Python 3.11+ with pip, compatible torch and torchaudio versions, numpy, sentencepiece, tqdm and soundfile. Use the existing environment. If GPU memory runs low, add `--device cpu`. If the download fails or the checksum differs, never run unverified weights. Report the reason if caption generation fails.
- The script splits long recordings near pauses into chunks of up to 20 s, derives word timings and groups the text into one or two lines. Check continuous speech near chunk boundaries for split words. Proofread the captions before embedding them.

For other languages, use an appropriate local speech recognizer or a time-aligned transcript. In multilingual speech, check foreign-language passages separately. Never upload a recording to a cloud service without consent. Without audio or reliable timings, offer copy edits or sample line breaks and state that sync is unknown.

- Match captions to the actual spoken line, including across J-cuts and L-cuts. After cuts, rearrangements, shifts or speed changes, remap the intervals to the edit or transcribe the final speech again. At constant speed use `t_output = clip_start_on_timeline + (t_source − in) / speed`. Use the audio clip's timing. For variable speed, use the time map.
- Listen for negatives, numbers, units, names, technical terms and speaker changes. Mark unclear passages without guessing. For accessibility, identify speakers when ambiguous and include significant sounds such as `[lock clicks]`. Skip incidental background noise. [W3C WAI](https://www.w3.org/WAI/media/av/captions/) treats automatic transcription as a draft until checked for accuracy.

### Reuse the final word timings

For assembly, use the **edited** dialogue from the same timeline as the proofread captions. Source-clip words used for selecting interview excerpts belong on the source clock. After a recut or speed change, remap or regenerate them even when the total duration is unchanged. For a spoken reveal or busy scenes use the extended command below in place of this one.

```bash
python -I -X utf8 "$S/scripts/speech_timing.py" work/words.json --timing src/timing.json --captions src/speech.srt --out src/speech.json
```

- `--timing` produces `speech` as frame ranges `[first, exclusive_end)` covering every touched frame. Gaps up to `--gap-ms 120` are bridged for ducking only. Check breaths, missed speech and intentional pauses. Link the verified intervals via `"speech_file": "speech.json"` in `src/cues.json` and rerun `sync.py` per `sync.md`. Apply the same ranges separately to a music gain envelope when needed. The script edits no mix files.
- `--captions` produces Remotion `pages` from plain, nonoverlapping SRT or WebVTT cues. It matches words in order within each cue, retaining proofread text, punctuation and line breaks. Unmatched lines remain plain and are reported. Use separate layers for simultaneous speakers. Recreate styling and placement from the original if the subtitle file uses markup. Omit either flag when only one output is needed. Use a new output path on revisions.

For requested word highlighting, add `--require-highlights`. It stops before writing for unmatched, overlapping or clipped tokens and words outside every cue. With `--timing`, the helper checks that each final cue and each required highlight reaches at least one actual frame, including after a reveal split. A rounded end timestamp can extend past the last frame. Without project timing, frame visibility remains unchecked.

Check the listed cues or word numbers against the audio. Work in a copy of the word track. For a spelling or numeral correction, update only the corresponding token text while retaining its measured interval. If a written number combines several spoken words, use their verified outer boundaries. Keep the original word intervals for ducking. Never invent missing timings or degrade to unhighlighted lines without disclosing the limitation.

If the final word in a recognition window extends at least 400 ms into near-digital silence, the helper leaves 80 ms after the last detected signal. The optional `asr_end_ms` records an original boundary when adjusted or clipped. Review the tail by ear. Noise, quiet speech and music can obscure a word boundary.

### Protect reveals and place captions

For new edits and recuts, identify the first word that gives away each answer, price, result or punchline. Listen at the cut. Use `--protect payoff` when that marker identifies the spoken reveal. For another reveal, add its own named marker in `src/timing.json` and repeat `--protect`. Put each marker on the frame containing the first revealing word's onset or in the silence immediately before it. Leave unrelated visual markers alone. The helper uses the first word starting at or after the marker. It cannot infer meaning.

```bash
python -I -X utf8 "$S/scripts/speech_timing.py" work/words.json --timing src/timing.json --captions src/speech.srt --protect payoff --srt-out src/final.srt --regions src/caption-regions.json --out src/speech.json
```

- Omit `--regions` when placement is already clear. Omit `--protect` and `--srt-out` when there is no spoken reveal. For placement alone on a verified track, also omit the positional word JSON if unavailable. This produces no ducking or highlights.
- Protection requires aligned words. It splits or delays the affected cue to the measured onset, keeping the proofread words and punctuation. The new plain SRT and JSON use the same breaks. Publish that SRT, keep the original for revisions. Check the logged word number and onset, the last frame before each reveal and the first frame showing the answer. Check reading speed again. If a required word cannot be matched, correct the alignment or split the cue by ear and verify the result manually. Never guess timing or silently publish an unprotected draft.
- For placement, mark faces, gestures, UI, existing text and important details in the final crop. Reuse available bounds or mark rectangles by hand, including the whole path of moving objects. No visual detection runs. In `src/caption-regions.json`, list scenes in marker order from frame zero. Each lasts until the next scene or the end. Use `"avoid": {}` for a clear scene. Rectangles are normalized `[left, top, right, bottom]` from the top left. The example shows the default safe area and reserved line count.

```json
{
  "safe": [0.06, 0.08, 0.94, 0.84],
  "lines": 3,
  "scenes": [
    {"from": "hook", "avoid": {"face": [0.24, 0.14, 0.71, 0.43]}},
    {"from": "payoff", "avoid": {"result": [0.12, 0.66, 0.86, 0.83]}}
  ]
}
```

The helper reserves a band across the safe width, holds one position for as many cues as possible and clears both scenes across a cut. It stops if no band fits. Recompose, split at a verified word or adjust the safe area. With the project font loaded, `CaptionLayer` checks actual text overflow. Reflow the cue or reserve more lines if needed. Rebuild when the dialogue, text, relevant markers, framing or regions change. Keep approved placements on unrelated revisions.

## 2. Make captions readable

During editing, add the proofread track as a visible project layer. For fixed placement with FFmpeg, insert `subtitles=src/final.srt:fontsdir=fonts` after cropping and scaling, using the actual final SRT and font directory. Plain SRT has no scene positioning. Use Remotion for automatic placement or reproduce the JSON positions in a separate styled ASS layer. With Remotion display each line while `start_ms ≤ frame × 1000 / fps < end_ms`. For a caption file or selectable track alone, avoid burning in text (`ffmpeg.md` §3).

Keep captions steady by default. For the pinned Remotion template, copy `assets/CaptionLayer.tsx` into `src/` and use it once at the composition root (`motion-patterns.md` §17). Enable word color only when requested or when it clarifies the spoken action. Verify repeated words, the last word before a pause and the first word after it. The highlight should clear during silence even while the sentence stays readable.

Group words by meaning and syntax. Start with one or two lines on mobile. Keep prepositions with nouns, negatives with verbs and numbers with units. Never reveal an answer before it is spoken. If the text is too fast to read at 1×, adjust the breaks and available hold time first. Preserve qualifications and keep type legible. Follow the target platform's line length and reading speed rules.

Check the font, contrast over bright and dark frames, line breaks and the longest line at the intended display size. Keep mouths, gestures, buttons, data and app controls clear. Ad templates and fixed height percentages cannot guarantee placement in organic posts. Disclose when a device preview was unavailable.

## 3. Deliver and verify

Save the editable track as UTF-8. Number SRT cues from 1 and format timestamps like `00:00:01,200 --> 00:00:03,000`. For WebVTT, use a `WEBVTT` header followed by a blank line and a decimal point in timestamps. Separate cues with blank lines. The sample times are illustrative.

Check the completed file locally. Supply the actual duration of the final edit in seconds, retaining fractional precision. Allow for rounding to the nearest subtitle millisecond. If unknown, omit `--duration` and report that the upper bound remains unchecked. For WebVTT with `X-TIMESTAMP-MAP`, resolve the media offset before importing local timestamps into the edit. The checker flags the mapping and leaves the source intact.

```bash
python -I -X utf8 "$S/scripts/check_captions.py" "src/speech.srt" --duration 29.967
```

Exit code 1 indicates a read, structure or timing error. Fix the indicated line in the caption source. For diagnostics alone, leave the file unchanged. Exit code 0 can still include numbering or overlap warnings. Two speakers may overlap intentionally. For a specified reading speed limit, add a flag such as `--max-cps 17`. This approximate peak includes spaces and excludes common tags. The threshold is illustrative, and platform limits may differ.

- The script cannot judge speech sync, WebVTT styling or on-screen readability. Play back the first and last phrases, edits, peak reading speed and fast exchanges. With multiple voices, check that viewers can distinguish the speakers.
- For burned-in captions, render from the same cue boundaries and review the final video on a phone with sound off. Then check sync at 1× with sound on. Avoid displaying a second copy of the burned-in captions. Deliver the requested file and distinguish automated checks from visual and listening checks.

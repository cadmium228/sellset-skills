# Speech captions and on-screen emphasis

Identify the task first. **Captions** convey the spoken content, **emphasis** highlights selected words and **lyrics** belong to a song (`beat-sync.md` §5). A handful of large words cannot replace full captions. If the request is for SRT/VTT alone, skip project creation and video re-encoding.

## 1. Sync to the final speech

Listen to identify the speech track. Ideally, use a clean, edited dialogue stem with any leading silence preserved from composition time zero. Otherwise use a rough export with the cuts locked. For AI narration, check the words against the approved script and derive timing from the recording. Keep any proofread caption track for the same version. A picture-only change requires no new transcription.

### Russian speech with GigaAM

Run from the editing project (see `SKILL.md` for `S`). Substitute the actual input and an unused output filename. Use the `.vtt` extension for WebVTT. When the file contains multiple audio tracks, choose the right one. For example, `--track 1` selects the second track. The first is the default.

```bash
python -I -X utf8 "$S/scripts/gigaam_captions.py" "out/rough.mp4" "src/speech.srt"
```

- The first transcription downloads [GigaAM v4 CTC](https://github.com/salute-developers/GigaAM) (~472 MB), verifies SHA-256 and caches the weights at `~/.cache/gigaam/v4_ctc.ckpt`. The pinned code and isolated dependencies are stored alongside them. In a new chat, use the same command and Python interpreter. The script detects the cache on disk. There is no need to copy it into the project. Add `--offline` to work without a network connection. Audio processing stays local.
- Requirements include FFmpeg, Python 3.11+ with pip, compatible torch and torchaudio versions, numpy, sentencepiece, tqdm and soundfile. Use the existing environment. If GPU memory runs low, add `--device cpu`. If the download fails or the checksum differs, never run unverified weights. Report the reason if caption generation fails.
- The script splits long recordings near pauses into chunks of up to 20 s, derives word timings and groups the text into one or two lines. Check continuous speech near chunk boundaries for split words. Proofread the captions before embedding them.

For other languages, use an appropriate local speech recognizer or a time-aligned transcript. In multilingual speech, check foreign-language passages separately. Never upload a recording to a cloud service without consent. Without audio or reliable timings, offer copy edits or sample line breaks and state that sync is unknown.

- Match captions to the actual spoken line, including across J-cuts and L-cuts. After cuts, rearrangements, shifts or speed changes, remap the intervals to the edit or transcribe the final speech again. At constant speed use `t_output = clip_start_on_timeline + (t_source − in) / speed`. Use the audio clip's timing. For variable speed, use the time map.
- Listen for negatives, numbers, units, names, technical terms and speaker changes. Mark unclear passages without guessing. For accessibility, identify speakers when ambiguous and include significant sounds such as `[lock clicks]`. Skip incidental background noise. [W3C WAI](https://www.w3.org/WAI/media/av/captions/) treats automatic transcription as a draft until checked for accuracy.

## 2. Make captions readable

During editing, add the proofread track as a visible project layer. With FFmpeg, insert `subtitles=src/speech.srt:fontsdir=fonts` in the final filter chain after cropping and scaling, using the actual font directory. With Remotion, load the same intervals into the caption component and display each line while `start_ms ≤ frame × 1000 / fps < end_ms`. Deliver an SRT from the same data. For requests limited to a caption file or a selectable track, avoid burning in text.

Group words by meaning and syntax. Start with one or two lines on mobile. Keep prepositions with nouns, negatives with verbs and numbers with units. Never reveal an answer before it is spoken. If the text is too fast to read at 1×, adjust the breaks and available hold time first. Preserve qualifications and keep type legible. Follow the target platform's line length and reading speed rules.

Check the font, contrast over bright and dark frames, line breaks and the longest line at the intended display size. Keep mouths, gestures, buttons, data and app controls clear. Ad templates and fixed height percentages cannot guarantee placement in organic posts. Disclose when a device preview was unavailable.

## 3. Deliver and verify

Save the editable track as UTF-8. Number SRT cues from 1 and format timestamps like `00:00:01,200 --> 00:00:03,000`. For WebVTT, use a `WEBVTT` header followed by a blank line and a decimal point in timestamps. Separate cues with blank lines. The sample times are illustrative.

Check the completed file locally. Supply the actual duration of the final edit in seconds, retaining fractional precision. If unknown, omit `--duration` and report that the upper bound remains unchecked.

```bash
python -I -X utf8 "$S/scripts/check_captions.py" "src/speech.srt" --duration 29.967
```

Exit code 1 indicates a read, structure or timing error. Fix the indicated line in the caption source. For diagnostics alone, leave the file unchanged. Exit code 0 can still include numbering or overlap warnings. Two speakers may overlap intentionally. For a specified reading speed limit, add a flag such as `--max-cps 17`. This approximate peak includes spaces and excludes common tags. The threshold is illustrative, and platform limits may differ.

- The script cannot judge speech sync, WebVTT styling or on-screen readability. Play back the first and last phrases, edits, peak reading speed and fast exchanges. With multiple voices, check that viewers can distinguish the speakers.
- For burned-in captions, render from the same cue boundaries and review the final video on a phone with sound off. Then check sync at 1× with sound on. Avoid displaying a second copy of the burned-in captions. Deliver the requested file and distinguish automated checks from visual and listening checks.

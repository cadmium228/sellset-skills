# Interview rough cut from timed words

Use this for an interview, podcast or talking-head assembly when real timed speech is available. For a specific removal, footage without a transcript or a cut already in an editor, follow `editing.md`. For analysis alone, return the selects and uncertainties and leave the media untouched.

## 1. Find complete thoughts

Work locally. Use the transcript of the **source**, preserving its time origin and audio track. For Russian, follow `captions.md` §1 with `--words-json work/words.json`. An existing aligned transcript can use the same schema. Keep raw words and private review notes outside the published assets. Check duration, channels and the intended speaker against the recording.

From the edit root, set `S` per `SKILL.md` and use unused paths.

```bash
python -I -X utf8 "$S/scripts/auto_edit.py" suggest work/words.json edl.json
```

- `source` resolves relative to the words file. After moving the recording use `--source sources/interview.mp4` only for the same time-aligned material. For multiple speakers on separate tracks, identify the right recording or prepare a time-aligned dialogue mix first.
- Defaults propose shortening gaps of at least `--pause-ms 1200` to `--handle-ms 250` on each side, including handles at the recording ends. Shorter pauses remain. Adjust to the speaker. A gap between recognized words may contain a reaction, an interruption, an unrecognized word or a sound central to the story. Listen across **each proposed removal**. Merge adjacent entries to restore a pause by keeping the first `in` and the last `out`.
- Adjacent repeated spans of up to six words are flagged and kept. Check both takes. A repeated “no” can carry meaning. Prefer a complete retake over a splice. Never silently delete qualifiers, change who answered which question or present separate excerpts as one continuous quote. For news or sensitive interviews, use intact sound bites and follow the relevant editorial standard.

## 2. Edit the proposal

Identify the question, the most specific answer, its evidence and the limits of the claim. Read the surrounding answer and listen past the proposed boundaries. Keep the minimum context a stranger needs to understand **whose experience, under which conditions and with what certainty**. For example, preserve “on one test device” when a speaker reports “twice as fast.” Restore the question if the answer depends on it. Let a meaningful hesitation or reaction play.

Choose the strongest complete passages yourself. Edit `edl.json` in playback order using source seconds per `agents.md`. Remove or merge rows, adjust boundaries to breaths and replace each provisional `why` with its actual editorial purpose. The script's `hook` and `cut002` names are suggestions. Update them after reordering. To combine recordings, resolve each `src` against the combined list's folder and give each row a unique marker. Do not re-time the raw word file.

## 3. Assemble and review

```bash
python -I -X utf8 "$S/scripts/auto_edit.py" render edl.json out/dialogue-01.mp4
```

The render checks the list first. Add `--timing src/timing.json` only if all selected markers are already mapped in the project. For an audio cut use a new `.wav` output. For a list-only handoff, run `check_edl.py` per `agents.md`.

- The helper supports one straight-cut sequence at normal speed with one audio track per clip. MP4 requires matching SDR working copies with the same rate, size, rotation and aspect ratio. Use aligned, constant-rate copies for frame-critical work (`ffmpeg.md` §1). WAV uses the selected audio only. Both render 48 kHz stereo. Preserve channel-specific masters. For mixed formats, offsets between tracks, B-roll, transitions, speed changes or J/L cuts, build in the editor or use a dedicated filter graph.
- For more than eight clips, rendering uses temporary batches beside the output to bound memory and Windows command length. Allow space for H.264 picture when applicable and uncompressed stereo audio. AAC encoding runs once on the joined output. At proposal time only, up to 100 ms of an untranscribed AAC tail beyond the media boundary can be trimmed. Review that boundary and any rejected range against both tracks. The validator never adjusts manual decisions.
- Compare actual time, lip sync, word onsets, tails, room tone and every join at 1×. Frame rounding and encoder padding can affect boundaries.
- After picture and dialogue lock, derive visible captions and an editable track from the **edited** speech per `captions.md`. Rebuild the final from the originals with the approved selections. Use `delivery.md` before handing over video. The rough export alone is for review.

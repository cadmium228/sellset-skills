# Editing footage from selects to rough cut to precise cuts

Build a coherent story from what was actually recorded. Skip the take catalog for a single specified trim. For an archive or parallel selection, see `agents.md`.

## Revising an existing cut

Tie all notes to one version. If the user has a project, edit the original scene, title or track. If only an export remains, determine whether you can isolate the layer first. You cannot toggle a burned-in title like a track, and the pixels it covers may be lost. Preserve the original and export a new version under an unused name.

- **Multiple changes.** For each, record the original interval `[in, out)`, the action and what to preserve. Resolve overlaps before assembly. For independent removals, work backwards or assemble the retained ranges in one pass. For example, removing 00:04–00:06 shifts a title from the original 00:12 to 00:10. Avoid subtracting those two seconds again if the editor has already shifted linked layers.
- **Preserve scope.** For a title, color, crop or sound correction, preserve the approved subtitle mode, including no subtitles. Recheck visibility against the changed image. For selectable subtitles use `ffmpeg.md` §3 and explicitly map the intended tracks. For a standalone SRT/VTT, `captions.md` is sufficient.
- **Unchanged duration.** Check title breaks and reading time. Copy the video stream on audio-only changes when supported. Replacing a line, swapping equal-length clips or changing speed can shift words and accents with no runtime change. Re-align affected existing captions and ducking on the dialogue timeline. If an audio-only replacement conflicts with burned-in words, preserve the picture and flag those words. Use `reuse.md` for repeat builds.
- **Changed duration.** Move linked markers, speech, subtitles and effects. Check that a line at the cut still makes sense with the remaining words. Check that music accents still land after the cut. If the runtime must stay fixed, fill the gap with a meaningful shot or hold. Avoid stretching the entire dialogue.

Compare the entry and exit of the edited range, the first unchanged event after it and the ending with the original version. For video, finish per `delivery.md`. If timings shifted, include the old and new times for key changes in your reply.

For comparisons and multiple deliverables, follow `versions.md`. For a transcript-based rough cut, see `auto-edit.md`.

## 1. Inspect the material

Work in the edit root and leave originals untouched. For example, to inspect one recording, substitute the actual paths below.

```bash
python -I -X utf8 "$S/scripts/probe.py" sources/A.mov sources/B.mov
python -I -X utf8 "$S/scripts/frames.py" sources/A.mov out/selects/A --every 5 --width 360 --sheet
```

- Start with a quick overview. Adjust the sampling interval to the duration and action. For a long recording, increase the interval or search timestamped speech first. For previously edited material, use `--cuts` **instead of** `--every` to identify possible scene changes. These candidates may miss action boundaries. If the contact sheet is empty, return to time-based sampling. Refine with `--times 12.1,12.5,13` and watch the surrounding motion with sound.
- Check rotation, aspect ratio, fps/PTS, HDR, audio start and channels (`ffmpeg.md` §1). Sync external audio to a clap, lip movement or shared sound. Check a second point near the end. Correct a constant offset by shifting the track. For increasing drift, check clock rates, duration conversion and dropped samples or frames. Find the cause before moving individual lines.
- [Proxies](https://helpx.adobe.com/premiere/desktop/organize-media/ingest-proxy-workflow/ingest-and-proxy-workflow.html) help with demanding footage. Preserve the link to the original through ID, start, duration, edit frame rate or time map, channels, rotation and crop. A small proxy works for selects but cannot establish focus, noise, color or final quality. Relink the originals before export and confirm alignment at several events, including the last.

## 2. Select and assemble

1. Describe the action or exact words each beat needs. Match it to a clip where the event is **visible** and an alternative if needed. Record the path or ID, source time, content, rationale and any doubts. Transcripts and automated descriptions help locate candidates. Verify the content directly. Watch before and after the boundaries and leave handles for breaths, motion and transitions.
2. First exclude misleading material, unusable audio and anything you cannot use. Choose among viable takes for expression, clarity of action, continuity and technical quality. Brevity alone is a poor criterion. A precise detail shot can cover a weak image. Replace an unintelligible key line with a verified take where possible.
3. For an interview, assemble a dialogue cut without music. Check it against the question and full answer. Who spoke, when, under what conditions and with what degree of certainty? Preserve negations, qualifications such as “so far,” numbers, hesitation and any pause that changes the meaning. Never splice together a line the speaker never said. For news, follow the editorial standard. For example, [AP, Quotations](https://www.ap.org/about/news-values-and-principles/telling-the-story/) prohibits internal edits to a newsmaker's sound bite. Never present separate excerpts as a continuous answer.
4. For action, build a silent sequence first. Establish the initial state, the change and the result. Comparisons need comparable scale, angle and conditions. Check that the change is clear on first viewing at 1×. Hold after introducing a new fact. A pause, anticipation or reaction may convey more than another cut.
5. For a new short-form opening in a feed, use “Short-form openings” in `hook-craft.md`. A later moment can lead if it stands on its own. Play through the join with the body. If a preview repeats, let the second view reveal a cause or a missed detail. Preserve chronology cues, speaker context and any condition that changes the claim. If the excerpt depends on an unseen question, include the shortest context that makes it intelligible or choose another take.

## 3. Choose the cut by its function

| Problem | What to try | How to check |
|---|---|---|
| A cut breaks motion | Cut to another angle at the same phase of the action. Check the axis, eyeline, hand and state of the object | Loop a short section. Look for repeated gestures, jumping objects or unexplained changes of direction. Cross the axis using a landmark, camera move or deliberate break |
| The next scene feels abrupt | **J-cut** — bring in the next shot's audio before the picture changes | A new location or voice anticipates the image without masking the previous thought |
| The result needs to appear mid-sentence | **L-cut** — let the previous speech continue over the new picture | The speaker finishes over a real detail and remains identifiable. Avoid attributing someone else's reaction to them |
| A trim is conspicuous or context is missing | Use a cutaway (B-roll) to show the place, object or stage of an action. Keep the cut visible if elapsed time matters | Remove the cutaway. Leave it out if meaning, orientation and the necessary transition remain intact |
| A click is audible or ambience changes | Move the boundary clear of a consonant or breath, adjust a short audio fade and use room tone from the same scene when permitted | Listen normally and in mono for gaps, doubled syllables, phase cancellation of the voice or any suggestion of an event that never happened |

Start with a straight cut. A dissolve changes the sense of time and needs extra handles. After assembly, match brightness, white balance and skin tones across adjacent takes before applying a look. Never grade away a difference in a comparison. Check the 9:16 crop throughout the **entire** movement. After dialogue lock apply the caption scope in `SKILL.md`, update affected audio, then proceed to `delivery.md`.

For technique, see [Adobe — J/L cuts](https://www.adobe.com/creativecloud/video/post-production/cuts-in-film/l-and-j-cut.html) and [B-roll](https://www.adobe.com/creativecloud/video/discover/b-roll.html). Use these options only where they solve a problem.

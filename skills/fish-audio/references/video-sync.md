# Video timing and project subtitles

Use PowerShell 7.3+. Timeline placement requires ffprobe. Checking or exporting subtitle files needs only PowerShell. Resolve manifest paths from the original working directory. The new timeline records absolute source paths, so keep it in private project storage. Raw PCM needs a WAV container with known audio parameters before probing.

For one clip with valid timing JSON, convert it offline with `& $cli subtitles --input narration.json --out alternate.srt` or a fresh VTT path. Check `$LASTEXITCODE`. Timing sidecars use clip-relative seconds and may have null duration. Native subtitles reflect spoken wording. For different screen text or nonzero placement use a timeline.

## Place clips

Use a completed batch manifest directly if every clip has a project start. Otherwise make an editing copy, preserving the generated file paths. For one narration clip, wrap the generated result in a lines array and add an id. An omitted start defaults to zero only for a single clip. For a sequence without planned starts, use `-Sequential` to position missing starts in script order from the previous measured end. Optional `-GapSeconds 0.15` inserts a gap before each such clip except the first. Existing starts are always preserved. Recheck overlaps when mixing explicit and automatic positions.

A dry run or a partial result (`partial`, `failedId`, `incomplete`, nonempty `missingIds` or `audioOnly`) cannot serve as a finished timeline. Review saved recordings with [audio checks](audio-checks.md). For an intentionally smaller cut, create a separate edit manifest containing only the selected complete lines and disclose exclusions. Historical `uncertainIds` alone do not block that cut.

Put the following optional editing fields in the local project script for `validate-batch.ps1` or in an editing copy of a completed manifest. The CLI rejects them in raw batch input.

- **end** limits the window in absolute project seconds.
- **playbackRate** is the local editor speed multiplier relative to the generated file. Leave at 1 if speed was set during synthesis.
- **allowOverlap** set to true permits overlap only with the next clip in stable start order. An explicit end still applies. If A spans B and C, allowing A+B still reports A+C.
- **displayText** replaces the spoken wording with one caption across the aligned speech. Use short lines for dates, abbreviations or prices. An explicit `\n` in the JSON string preserves a reviewed line break. Empty rows are discarded to keep the cue intact. Without this field, the merger groups timed segments.

~~~json
{
  "lines": [
    {
      "id": "price", "role": "guide", "start": 2.4, "end": 4.1,
      "audio": "dialogue/price.wav", "timings": "dialogue/price.json",
      "displayText": "Цена — 1 499 ₽.", "playbackRate": 1.05
    },
    {
      "id": "reply", "role": "player", "start": 4.1,
      "audio": "dialogue/reply.wav", "timings": "dialogue/reply.json"
    }
  ]
}
~~~

From the project directory, choose fresh output paths. For cached takes use the collector's project.json in place of edit.json.

~~~powershell
& "$scripts/sync-timeline.ps1" -Manifest edit.json -Fps '30000/1001' -OutFile timeline.json
~~~

### Use a video project's markers

For a Scissors project use `-ProjectTiming` in place of `-Fps`. The project supplies `fps` (including fractions), `frames` and named zero-based `markers`. The last project boundary also limits the final clip, including its tail. For clip starts tied to events, map line IDs to marker names with `-StartMarkers`. Leave those starts unset in the editing copy. A conflicting explicit start stops placement. Omit the mapping to keep numeric starts or use `-Sequential` to fill the remaining gaps.

~~~powershell
# edit.json has complete lines "price" and "reply" without numeric starts.
$starts = @{ price = 'proof'; reply = 'payoff' }
$cut = & "$scripts/sync-timeline.ps1" -Manifest edit.json -ProjectTiming src/timing.json -StartMarkers $starts -OutFile voice-timeline.json
$cut | Format-List projectDuration, overrunIds, overlapPairs, missingTimingIds
~~~

By default a marker places the start of the file, including leading silence. For a word inside a take, measure the onset in **source seconds** from the start of the recording, before local speed changes. A phrase timestamp alone cannot locate an interior word. Add `-SourceOnsets` for just the lines that need an offset and omit their numeric starts in the editing copy.

~~~powershell
# The word starts at 0.36 s in the source. At 1.2× the file begins 0.30 s before proof.
$cut = & "$scripts/sync-timeline.ps1" -Manifest edit.json -ProjectTiming src/timing.json -StartMarkers $starts -SourceOnsets @{price=0.36} -OutFile word-timeline.json
~~~

Keep the mappings with the edit. Rebuild after changes to markers, FPS or playback speed. The script computes `start = markerFrame / fps − sourceOnset / playbackRate`. A negative start needs more lead-in or a later marker. Measure again after a trim or new take. The timeline carries `startMarker` for a file start or `onsetMarker` and `sourceOnset` for an interior word. Both retain the project marker for Scissors to detect later moves. Listen for the actual sync before claiming a match.

Rebuild the affected timeline, voice stem and existing captions after timing changes. Reuse the recordings locally. To pad the WAV to the final project boundary, pass `-DurationSeconds $cut.projectDuration` to `assemble-track.ps1`.

## Review the cut

- Check **overrunIds**, **overlapIds** and **missingTimingIds**. Clip end uses measured audio duration including trailing silence. The limit is the earlier of the explicit end and the next non-permitted cut. Equal starts give no available window unless overlap is intentional.
- **summary.overlapPairs** gives both line IDs (`id`, `otherId`), start, end and actual `overlapSeconds` for each conflict. The line's `overlapSeconds` is its longest such intersection. Its `overrunSeconds` measures how far it extends past its first cut.
- **suggestedPlaybackRate** is the total local multiplier needed to fit. A 2.1 s clip in a 1.7 s window needs about 1.2353×. For an anchored word only the audio after its onset must fit between the marker and the cut. A cut at or before that marker has no speed solution. Review the pause or move the cut first. Propose a shorter line if speeding up would hurt intelligibility. Preserve the script unless editing is authorized.
- For an accepted change set playbackRate in the editing copy, apply that same speed to the original clip in the editor and rebuild the timeline to a fresh path. This script only computes timing. If you rendered a retimed file and retimed its sidecar separately, use the new pair at 1×.
- Each segment uses project seconds = start + local seconds / playbackRate. Read startFrame and endFrame as rounded, zero-based project boundaries with an exclusive end. Use the project’s actual FPS. For a one-based editor add the editor's first frame to both boundaries. In a frame-only editor review cuts that round to the same frame.

The timeline checks saved hashes when present and records the current audio hash for assembly. For a deliberate replacement such as a cleaned WAV and its revised sidecar, create a separate edit manifest with that new pair and its own metadata. Leave the original project and hashes intact. Use the same reviewed timeline for [track assembly and post-production](post-production.md).

## Export

~~~powershell
$export = & "$scripts/merge-subtitles.ps1" -Timeline timeline.json -OutFile project.srt -ReviewFile captions.json
$export.review.issues | Format-Table id, start, end, code, message -Wrap
& "$scripts/merge-subtitles.ps1" -Timeline timeline.json -OutFile project.vtt
~~~

Both exports use absolute cue times. Do not add the clip offset again. Missing alignments block export to prevent silent omissions. Restore the correct JSON or disclose the missing track. Review long cues and simultaneous speech in the destination player. Split a long display caption only at verified timed boundaries.

For a Scissors video, give the editor the mixed voice stem, the proofread subtitles and the same private timeline. Use `speech_timing.py --fish-timeline` per Scissors `references/voiceover.md` for speech intervals. A Fish segment can cover multiple words. Obtain verified word timings for highlights or a reveal inside a phrase.

When rounding to milliseconds collapses a segment, the merger keeps its text on a neighboring cue of the same line within a pause under 600 ms. With `displayText` it uses the positive speech intervals. Inspect `zeroSegment` warnings. A line without usable speech or an isolated zero-length fragment blocks export before writing.

## Check existing subtitles

~~~powershell
$qa = & "$scripts/check-subtitles.ps1" -InputFile captions.vtt -OutFile captions-review.json
$qa.issues | Format-Table id, start, end, code, message -Wrap
$qa.cues | Sort-Object cps -Descending | Select-Object -First 5 id, start, end, cps, characters
$qa.overlapPairs
~~~

Use UTF-8 SRT or WebVTT. The checker reads timestamps and visible text, including multiline captions, inline markup and escaped entities. It flags a timestamp arrow inside WebVTT metadata and warns about `X-TIMESTAMP-MAP` without applying an offset. It does not validate player-specific positioning or styles. Native cue IDs are preserved when present, otherwise the cue number identifies the text. The merger's `review` also maps each cue to its source line ID.

Both commands accept `-MaxCps 20 -MinDuration 0.8 -MaxDuration 6 -MaxLineLength 42 -MaxLines 2`. These defaults are review thresholds. Adjust them for the audience and screen. CPS counts visible text elements, including spaces and a single space between lines, per second. The merger uses the line length and duration limits to guide grouping at known boundaries.

**failed** indicates structural errors such as malformed times, end at or before start, or empty captions. **review** flags reading speed, length, duration, ordering, overlaps or adjusted zero-length segments. **pass** means no issues detected by these checks. Check `issues` and `overlapPairs` before delivery. Optional reports require fresh files. No Fish Audio request is made.

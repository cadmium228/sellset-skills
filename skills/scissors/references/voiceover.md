# Narration and dialogue

## Pick the deliverable

- **Copy only.** Use `hook-craft.md` for pace. Keep estimates separate from measured lengths. Skip synthesis and project setup.
- **An existing recording.** Reuse the approved take, including its deliberate pauses. For a new cut place it on the timeline below. For transcription use `captions.md`. No voice service is needed.
- **A new spoken track.** Keep approved voices and phrasing. Use the requested engine or choose an available voice that fits the brief. For an offline request use a local voice. If the required voice is unavailable, identify what is missing. Never substitute a different voice or service silently.
- **An audio file alone.** Deliver the checked WAV or requested format. Skip the video project and automatic subtitles. Include timings only when useful or requested.

## Prepare a take

Work in private project storage. Keep the source wording and a separate spoken copy. Assign a stable ID to each line that may need replacement. Record the speaker, voice ID, intent, target action, pause and pronunciation decisions. Keep adjacent phrases together when splitting would break an inflection. Reuse the approved cast across episodes.

For Russian, check names, stress, ё, abbreviations, foreign words, units and number agreement. If the display text is «За 2,5 с», the spoken copy might read «За две с половиной секунды». Respect a literal reading. Keep the meaning and on-screen spelling. For a demonstration, time the first important word to the action and leave enough silence to see the consequence. Keep a question and answer on separate subtitle cues when the answer is a reveal.

## Windows offline

Use PowerShell 7.3+ with System.Speech, a locally installed SAPI voice and UTF-8 plain text. This is suitable for an explicitly local read or a timing draft. It makes no network calls, estimates no word times and does not clone a voice. Work in the project directory. Set `$S` per `SKILL.md`. The following example selects the installed Russian voice by its exact reported name. For another speaker choose an appropriate entry from `-List`.

```powershell
$voices = & "$S/scripts/local_voice.ps1" -List
$voices | Format-Table Name, Language
$voice = $voices | Where-Object Name -eq 'Microsoft Irina Desktop'
if (!$voice) { throw 'The requested local voice is unavailable.' }
$take = & "$S/scripts/local_voice.ps1" -TextFile narration.txt -Voice $voice.Name -OutFile take-01.wav
python -I -X utf8 "$S/scripts/probe.py" $take.Audio
```

The destination directory must exist. Use a fresh filename. The optional `-Rate` is a SAPI setting from −10 to 10, default 0. Measure the actual result. Leave the original WAV intact if a project needs sample-rate conversion.

## Directed synthesis with Fish Audio

When available and appropriate, use the installed `fish-audio` skill and its own CLI instructions for a requested performance. Check authorization before transmitting private text or material. Keep casting, pronunciation and project files local. Do not send tests, switch models or incur paid usage without authorization.

1. Follow its script preparation, Russian pronunciation and casting references. Match existing roles first. Otherwise compare ready voices in the right language and listen to available previews when possible. Set one specific delivery intention per take.
2. For a new synthesis task, follow the current model selection instructions in `fish-audio`. Pass the selected model and voice explicitly. Prefer WAV for editing. Keep the matching timing JSON. Stop on an unclear model choice, unsupported mode or uncertain service failure. Never automatically resubmit a potentially charged request.
3. For caption or placement changes use an editing copy, or `-Previous` and `-ReuseOnly` on a revised script. This works locally without a model lookup. For requested recordings follow “Change only affected lines” in Fish Audio’s `references/dialogue.md`. Keep the complete edit in order and limit synthesis to the intended IDs. For an explicit new take with identical words and settings, add `-RefreshId` for that line. Check pending text and reasons before execution and collect partial results locally.
4. Check the audio per the skill's audio checks. Do not treat a segment that covers multiple words as individual word timestamps.

## Place and check

Use the actual dialogue timeline. Store voice starts in the editor or derive them from the corresponding event frames in `src/timing.json`. Apply each offset and speed change once. Measure each take including its tail. Resolve overruns by moving a flexible cut or adjusting pauses before considering a faster delivery. Preserve approved copy. Keep real conversation overlaps only where intended.

### From Fish Audio to the edit

Start in the original working directory. Set `$scripts` to the Fish Audio scripts directory and `$S` per SKILL.md. Use a completed `project.json` with reviewed line starts in seconds. For starts tied to named events, omit those numeric starts in an editing copy and pass a mapping such as `-StartMarkers @{intro='hook'; answer='payoff'}`. The marker anchors the file start including any leading silence.

For an **interior word**, measure its onset in seconds from the beginning of the source file, including leading silence, before local speed changes. For example, add `-StartMarkers @{price='proof'} -SourceOnsets @{price=0.36}` to the command below and use an editing copy with no numeric start for `price`. At 1.2× the file begins 0.30 s before the marker. A negative start needs more lead-in or a different cut. Keep the mappings with the edit. Rebuild after changing the marker, fps or playback speed. Measure the onset again for a new take or trim.

```powershell
$scripts = Join-Path $HOME '.codex/skills/fish-audio/scripts'
$cut = & "$scripts/sync-timeline.ps1" -Manifest take-01/project.json -ProjectTiming src/timing.json -OutFile work/voice-timeline.json
$cut | Format-List projectDuration, overrunIds, overlapPairs, missingTimingIds
```

Resolve conflicts and missing alignments. Never cut a tail to fit. Make a full-length voice stem, then draft captions if needed. Keep the private timeline outside the public bundle.

```powershell
$mix = & "$scripts/assemble-track.ps1" -Timeline $cut.timeline -DurationSeconds $cut.projectDuration -OutFile work/dialogue.wav -ReportFile work/voice-mix.json
$sub = & "$scripts/merge-subtitles.ps1" -Timeline $cut.timeline -OutFile work/draft.srt -ReviewFile work/voice-cues.json
$sub.review.issues | Format-Table id, code, message -Wrap
```

Proofread into `src/speech.srt`. For plain captions and ducking, import once. Omit `--captions` for ducking alone. The importer uses absolute speech segments. The default ducking envelope bridges gaps up to 120 ms. Set `--gap-ms 0` to keep separate pauses wherever the frame grid allows.

The importer checks project rate, length, clip bounds and used voice markers. When source timing is present, each clip must end at `start + sourceDuration / playbackRate`, including clips placed without markers. For a word tied to a marker it also checks the source onset. If any timing changed, regenerate the timeline from the edit and reassemble the stem before importing. A single measured onset does not provide word timing for the rest of the phrase.

```powershell
python -I -X utf8 "$S/scripts/speech_timing.py" --fish-timeline work/voice-timeline.json --timing src/timing.json --captions src/speech.srt --out src/speech.json
```

Use `"speech_file": "speech.json"` in `src/cues.json` for effects per `sync.md`. For reveals inside a phrase or word highlights, use verified word JSON in place of `--fish-timeline` per `captions.md`. Never divide phrase duration evenly among its words.

**Simultaneous speakers.** Intentional voice overlap can produce overlapping SRT cues that a single `CaptionLayer` rejects. Import the full Fish timeline without `--captions` for ducking. Use separate caption layers for simultaneous speakers or a readable shared cue over the common interval, splitting at verified boundaries. Keep the approved vocal overlap and speaker identity.

### Final check

For any engine, compare the final recording to the approved words. Check starts, consonants, stress, breath gaps, numbers, omissions, speaker identity, clipping and loudness. Listen across every replaced line and its neighbors when possible. State what was heard and what was only measured. For video use `captions.md` §1 on the locked dialogue including leading silence. Use local GigaAM for Russian when verified alignment is missing. Keep the voice independent of effects until the mix and check it in the final export per `delivery.md`.

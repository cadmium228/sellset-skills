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
3. For a batch use `validate-batch.ps1` with the earlier project via `-Previous` and the stable cast. Limit requests with `-OnlyIds` for a revised line. Inspect pending text and reasons using `invoke-batch.ps1` before executing the approved plan. Keep prior takes. Collect partial results locally. A caption correction or placement change alone needs no new recording.
4. Check the audio per the skill's audio checks. Do not treat a segment that covers multiple words as individual word timestamps.

## Place and check

Use the actual dialogue timeline. Store voice starts in the editor or derive them from the corresponding event frames in `src/timing.json`. Apply each offset and speed change once. Measure each take including its tail. Resolve overruns by moving a flexible cut or adjusting pauses before considering a faster delivery. Preserve approved copy. Keep real conversation overlaps only where intended.

For a complete Fish Audio project, `$scripts` below points to that skill's scripts directory. The editing manifest contains reviewed line starts in project seconds. From the original working directory run the stages separately, inspecting the first result before assembly.

```powershell
$timing = Get-Content -LiteralPath src/timing.json -Raw -Encoding utf8 | ConvertFrom-Json
$cut = & "$scripts/sync-timeline.ps1" -Manifest take-01/project.json -Fps ([string]$timing.fps) -OutFile voice-timeline.json
$cut | Format-List overrunIds, overlapPairs, missingTimingIds
```

After resolving conflicts and missing alignments, make the voice stem and, for a captioned video, draft text from the same timeline.

```powershell
$mix = & "$scripts/assemble-track.ps1" -Timeline voice-timeline.json -OutFile dialogue.wav -ReportFile voice-mix.json
$sub = & "$scripts/merge-subtitles.ps1" -Timeline voice-timeline.json -OutFile dialogue.srt -ReviewFile voice-cues.json
```

For any engine, compare the final recording to the approved words. Check starts, consonants, stress, breath gaps, numbers, omissions, speaker identity, clipping and loudness. Listen across every replaced line and its neighbors when possible. State what was heard and what was only measured. For video use `captions.md` §1 on the locked dialogue including leading silence. Use local GigaAM for Russian when verified alignment is missing. Keep the voice independent of effects until the mix and check it in the final export per `delivery.md`.

# Review finished audio

Run from the working directory used by the CLI. Manifest paths resolve from there. Use PowerShell 7 and FFmpeg with ffprobe on PATH.

```powershell
$check = Join-Path $skillRoot 'scripts/check-audio.ps1'
$report = & $check -Audio narration.wav -Timings narration.json
$report = & $check -Manifest dialogue/manifest.json -OutFile review.json
$report.status
$report.errors
$report.warnings
$report.lines | Format-Table id, duration, peakDbfs, lufs, errors, warnings -Wrap
```

For a single clip, omitting `-Timings` looks for a matching JSON beside the audio. Omit `-OutFile` to keep results in memory. The report path must be new. Inputs are read-only.

- **failed** means a broken or incomplete batch, an audio read/decode error, digital silence or invalid alignment. Inspect each line and preserve usable recordings.
- **incomplete** means measurements could not run, for example because tools are missing or the recording is raw PCM. With known sample format, channels and rate, wrap raw samples in a separate WAV first.
- **review** flags a warning, including missing timings. **pass** means the automated checks found no issues. Check both the summary and the line-level details.

When a manifest includes saved file hashes, the checker verifies the audio and timing JSON separately. A missing saved sidecar or a changed file fails that line. Review intentional replacements in a separate edit manifest. For an ordinary standalone WAV without saved timings, a missing sidecar still produces only a warning.

For recovery, use the assembled project or the original partial CLI manifest. The report includes available audio from `incomplete` and `audioOnly`, with the recovery reason when supplied. A dry run, partial result, failed line, `missingIds` or `audioOnly` prevents a passing status. A dry run does not measure planned paths. Past `uncertainIds` alone do not fail the current selection. Resolve gaps before [timeline and subtitle export](video-sync.md). For a rendered track see [post-production](post-production.md).

## Interpreting measurements

- The script decodes the first audio stream, measures length in seconds and compares it with the container (150 ms tolerance). It targets WAV, MP3 and Ogg Opus. A sample peak at or above −0.1 dBFS flags possible clipping. Listen for distortion before changing gain. A lower peak does not rule out earlier clipping.
- Silence detection uses −50 dBFS for at least 100 ms. Review leading silence over 0.5 s, trailing silence over 0.75 s and recordings below the threshold throughout. Keep intentional pauses. After trimming, realign the sidecar and recheck the edit.
- Review a spread above 6 LU between clips. If integrated LUFS is unavailable for a short or quiet clip, compare RMS levels in dBFS across the set instead. Silence and deliberate changes of delivery affect this estimate. Adjust gain on the edit timeline if needed.
- Timing segments need text, finite nonnegative intervals and ordered starts. The script flags zero-length cues with their local times, overlaps over 20 ms and duration discrepancies over 100 ms. Null duration is allowed. The final segment can end before the recording. If a segment extends more than 1 ms beyond the ffprobe length (`timelineDuration`), review the pair before export. The timeline rejects such cues.

When playback is available, compare the finished lines with the script for missing words, stress, speaker identity, emotion and audible artifacts. Report which lines were heard. Without playback, describe only measured properties. Keep original files and avoid automatically resubmitting uncertain or paid requests.

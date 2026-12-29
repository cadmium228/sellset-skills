# Local voice editing and assembly

Use PowerShell 7.3+, FFmpeg and ffprobe. Work from the original project directory. Use new files for every render and keep the cached originals and their timing JSON intact. These operations never call Fish Audio.

## Optional cleanup

~~~powershell
$clip = & "$scripts/process-audio.ps1" -Audio line.wav -Timings line.json -OutFile clean.wav -TrimSilence -KeepSilenceMs 80 -FadeMs 8 -PlaybackRate 1.03 -TargetLufs -18
$clip | Format-List audio, timings, appliedPlaybackRate, duration, removedStart, removedEnd, level, warnings
~~~

Choose only the edits requested or needed by the brief. Input defaults to the JSON beside the recording, when present. If timings exist, the output includes a matching new JSON. Check both after editing. Use the new pair in an editing copy of the manifest at `playbackRate = 1`. To keep the original speech onset when trimming only, move the clip start forward by `removedStart`. For a new cut, set starts to the intended positions.

- By default there is no trimming, no fade and no speed change. `-TrimSilence` removes only detected edge silence below −50 dBFS lasting at least 100 ms. It retains the specified padding and protects nonempty aligned speech. Keep intentional pauses.
- `-PlaybackRate` uses pitch-preserving FFmpeg `atempo` at 0.5–2×. Use modest changes. Retimed segment boundaries are proportional estimates. Listen for consonants and check alignment after processing. For ordinary timing adjustments prefer applying the speed once during assembly.
- `-FadeMs` fades both edges inside the clip, limited to half its length. A fade can soften an initial consonant. Listen before keeping it.
- Output is 48 kHz 24-bit PCM WAV, mono by default. Use `-Channels 2` for stereo. Raw PCM must first be wrapped with known audio parameters.

## One timed track

Use the actual project FPS. For a plain sequence without assigned starts, choose the gap deliberately. With existing starts, omit `-Sequential` and `-GapSeconds`. Read [timeline placement](video-sync.md) for window edits and explicit overlap permissions.

~~~powershell
$cut = & "$scripts/sync-timeline.ps1" -Manifest take-01/project.json -Fps 30 -Sequential -GapSeconds 0.15 -OutFile timeline.json
$cut | Format-List overrunIds, overlapPairs, missingTimingIds
$mix = & "$scripts/assemble-track.ps1" -Timeline timeline.json -OutFile narration.wav -MatchLevels -TargetLufs -16 -ReportFile mix.json
$sub = & "$scripts/merge-subtitles.ps1" -Timeline timeline.json -OutFile narration.srt -ReviewFile captions.json
~~~

Assembly checks source lengths and any saved audio hashes, refuses unresolved overlaps and overruns, and preserves approved simultaneous speech. Starts and ends are rounded to 48 kHz sample boundaries. `-DurationSeconds` pads the tail to a requested duration and refuses to truncate speech. With `-ProjectTiming` use `$cut.projectDuration` for a full-length stem. Missing timings are reported and still block caption export. Avoid using a mix report with the same basename as an audio file meant to have clip timing JSON.

`-MatchLevels` sets a common level on individual lines, useful across roles. Without it the original relative dynamics are retained. `-TargetLufs` sets a whole-track target and, when matching, the individual target. With matching alone, individual lines target −18 LUFS. Gain is constant within each render, capped at +18 dB and a measured true-peak ceiling of −1.5 dBTP (`-PeakDb`). No boost is applied without a target. Check `level.limited` and `level.metric` for peak limits and short-clip RMS estimates. Measure the result before claiming a loudness target. Temporary floating-point lanes require about 11 MiB per minute per mono lane. Final WAV exports must fit below 4 GiB.

## Combined delivery review

~~~powershell
$qa = & "$scripts/check-audio.ps1" -Manifest take-01/project.json -OutFile recordings.json
$report = & "$scripts/review-project.ps1" -AudioReport recordings.json -Timeline timeline.json -CaptionReport captions.json -Estimate forecast.json -MixReport mix.json -OutFile delivery.json
$report | Format-List status, warnings, errors, captionIssues, overlapPairs, trackSeconds, targetSeconds
$report.lines | Format-Table id, lufs, peakDbfs, deltaSeconds, overrunSeconds, errors, warnings -Wrap
~~~

Only `-AudioReport` is required. Supply reports from the same edit.

- `-MixReport` reads the WAV path from the assembly report. To check a copy in another location, also pass `-Track` with that path. Without the report, `-Track` measures length and checks caption and timeline bounds only.
- Without `-Timeline`, the recording and mix reports must agree on line IDs and per-line audio and timing hashes. Missing hashes in older reports prompt review. Supply the matching timeline to check editing windows and compare retimed lengths with the forecast.
- New reports compare available hashes of recordings, timing JSON, timeline, subtitle file and mixed WAV. A mismatch or a moved subtitle file needs review. Even reformatting timeline JSON changes its hash. Check the edit before reusing outputs. Older reports lack some comparisons.
- After proofreading, check the edited SRT or VTT again and supply the new review. Standalone caption checks cannot establish which timeline produced a file. `-Estimate` compares the edited durations with an earlier forecast.

Use `check-audio.ps1 -Audio narration.wav` for actual mix levels. A combined track with external SRT alone has no clip-relative JSON, so a missing-sidecar warning is expected. Automated checks cannot assess delivery, pronunciation or speaker identity.

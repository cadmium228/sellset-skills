#requires -Version 7.0
[CmdletBinding(DefaultParameterSetName='Clip')]
param(
    [Parameter(Mandatory, ParameterSetName='Batch')][string]$Manifest,
    [Parameter(Mandatory, ParameterSetName='Clip')][string]$Audio,
    [Parameter(ParameterSetName='Clip')][string]$Timings,
    [string]$OutFile
)
$ErrorActionPreference = 'Stop'
. "$PSScriptRoot/project.ps1"
. "$PSScriptRoot/clip-duration.ps1"
$PSNativeCommandUseErrorActionPreference = $false
$ffprobe = Get-Command ffprobe -CommandType Application -ErrorAction SilentlyContinue | Select-Object -First 1
$ffmpeg = Get-Command ffmpeg -CommandType Application -ErrorAction SilentlyContinue | Select-Object -First 1
$warnings = @()
$errors = @()
$incomplete = $false

function Test-Seconds($Value) {
    return ($Value -is [long] -or $Value -is [double] -or $Value -is [int]) -and
        [double]::IsFinite($Value) -and $Value -ge 0
}

function Read-Alignment($Row, $ExpectedHash) {
    if (!$Row.timings -or !(Test-Path -LiteralPath $Row.timings -PathType Leaf)) {
        if ($ExpectedHash) { throw 'Missing timing JSON from the saved take. Restore the original pair.' }
        $Row.warnings += 'No timing JSON. Alignment could not be checked.'
        return
    }
    $Row.timingsHash = Get-ClipHash $Row.timings $ExpectedHash $Row.id
    $doc = Read-ProjectJson $Row.timings
    if ($doc.segments -isnot [array] -or !$doc.segments.Count) { throw 'Expected a nonempty segments array.' }
    $last = 0.0
    $maxEnd = 0.0
    $hasText = $false
    $overlap = $false
    $zeroLength = [Collections.Generic.List[double]]::new()
    foreach ($part in $doc.segments) {
        if (!(Test-Seconds $part.start) -or !(Test-Seconds $part.end) -or $part.start -lt $last -or $part.end -lt $part.start) {
            throw "Invalid or unordered segment after $last s."
        }
        if ($part.text -isnot [string]) { throw 'Expected text on each segment.' }
        if ($part.text.Trim()) {
            $hasText = $true
            if ($part.end -eq $part.start) { $zeroLength.Add($part.start) }
        }
        if ($part.start -lt $maxEnd - 0.02) { $overlap = $true }
        $last = $part.start
        $maxEnd = [math]::Max([double]$maxEnd, [double]$part.end)
    }
    if (!$hasText) { throw 'No text in timing segments.' }
    if ($zeroLength.Count) { $Row.warnings += "Zero-length text segments at $($zeroLength -join ', ') s." }
    if ($overlap) { $Row.warnings += 'Timing segments overlap by more than 20 ms.' }
    if ($null -ne $Row.duration -and $maxEnd -gt $Row.duration + 0.1) { throw 'Segments extend past the audio by more than 100 ms.' }
    if ($null -ne $Row.timelineDuration -and $maxEnd -gt $Row.timelineDuration + 0.001) {
        $Row.warnings += 'Timing exceeds the ffprobe clip length by over 1 ms. Verify the sidecar and audio before timeline export.'
    }
    if ($null -ne $doc.duration) {
        if (!(Test-Seconds $doc.duration)) { throw 'Invalid timing duration.' }
        if ($maxEnd -gt $doc.duration + 0.1 -or ($null -ne $Row.duration -and [math]::Abs($Row.duration - $doc.duration) -gt 0.1)) {
            $Row.warnings += 'Declared timing duration disagrees with the segments or audio by more than 100 ms.'
        }
    }
    $Row.segmentCount = $doc.segments.Count
}

function Measure-Recording($Row, $ExpectedHash) {
    if (!$Row.audio) { throw 'Missing audio path.' }
    $file = Get-Item -LiteralPath $Row.audio
    if ($file.PSIsContainer -or !$file.Length) { throw 'Empty file or directory.' }
    $Row.audioHash = Get-ClipHash $file.FullName $ExpectedHash $Row.id
    if ($file.Extension -eq '.pcm') {
        $Row.warnings += 'Raw PCM requires known encoding, channel count and sample rate. Supply a lossless WAV for analysis.'
        return
    }
    if (!$ffmpeg -or !$ffprobe) {
        $Row.warnings += 'ffmpeg and ffprobe are both required for audio measurements.'
        return
    }
    $inputOptions = @('-protocol_whitelist','file','-format_whitelist','wav,ogg,mp3,flac,mov,matroska,aiff')
    $probe = & $ffprobe.Source -v error @inputOptions -select_streams a:0 -show_entries stream=sample_rate,duration:format=duration -of json -i $file.FullName 2>&1
    if ($LASTEXITCODE -ne 0) { throw 'ffprobe could not read the recording. Check format and file integrity.' }
    $media = $probe -join "`n" | ConvertFrom-Json
    foreach ($value in @($media.streams[0].duration, $media.format.duration)) {
        if ($value -match '^\d+(\.\d+)?$' -and [double]$value -gt 0) {
            $Row.timelineDuration = [double]$value
            break
        }
    }
    if (!$Row.timelineDuration) { $Row.warnings += 'No ffprobe duration. Timeline export requires a measurable clip length.' }
    $rate = [int]$media.streams[0].sample_rate
    if ($rate -le 0) { throw 'Missing audio stream or invalid sample rate.' }
    $filter = 'silencedetect=n=-50dB:d=0.1,astats=measure_perchannel=none:measure_overall=Peak_level+RMS_level+Number_of_samples,ebur128=framelog=verbose'
    $log = (& $ffmpeg.Source -hide_banner -nostdin -nostats -xerror @inputOptions -i $file.FullName -map 0:a:0 -af $filter -f null - 2>&1) -join "`n"
    if ($LASTEXITCODE -ne 0) { throw 'FFmpeg decode or measurement failed. Check the file and installed filters.' }
    if ($log -notmatch 'Number of samples:\s*([0-9.]+)' -or [double]$Matches[1] -le 0) { throw 'No decoded samples.' }
    $Row.duration = [double]$Matches[1] / $rate
    if ($media.format.duration -and $media.format.duration -ne 'N/A' -and [math]::Abs([double]$media.format.duration - $Row.duration) -gt 0.15) {
        $Row.warnings += 'Container and decoded lengths differ by more than 150 ms. Check for truncation.'
    }
    if ($log -notmatch 'Peak level dB:\s*([-0-9.]+|-inf)\s') { throw 'Sample peak unavailable.' }
    if ($Matches[1] -eq '-inf') { throw 'Digital silence throughout the recording.' }
    $Row.peakDbfs = [double]$Matches[1]
    if ($log -notmatch 'RMS level dB:\s*([-0-9.]+)\s') { throw 'RMS level unavailable.' }
    $Row.rmsDbfs = [double]$Matches[1]
    if ($log -match 'I:\s*(-?[0-9.]+) LUFS' -and [double]$Matches[1] -gt -70) { $Row.lufs = [double]$Matches[1] }
    if ($Row.peakDbfs -ge -0.1) { $Row.warnings += 'Near full scale. Listen for clipping.' }
    if ($Row.peakDbfs -le -50) { $Row.warnings += 'Entire recording at or below -50 dBFS.' }
    $Row.leadingSilence = $Row.trailingSilence = 0.0
    foreach ($pause in [regex]::Matches($log, 'silence_end:\s*([0-9.eE+-]+)\s*\|\s*silence_duration:\s*([0-9.eE+-]+)')) {
        $end = [double]$pause.Groups[1].Value
        $length = [double]$pause.Groups[2].Value
        if ($end - $length -le 0.005) { $Row.leadingSilence = $length }
        if ($end -ge $Row.duration - 0.005) { $Row.trailingSilence = $length }
    }
    if ($Row.leadingSilence -gt 0.5) { $Row.warnings += 'More than 0.5 s of leading silence.' }
    if ($Row.trailingSilence -gt 0.75) { $Row.warnings += 'More than 0.75 s of trailing silence.' }
    $Row.measured = $true
}

$missingIds = @()
$audioOnly = @()
if ($Manifest) {
    $batch = Read-ProjectJson $Manifest
    if ($batch.partial) {
        $errors += 'Partial batch. Measurements cover saved recordings only.'
        if ($batch.lines -isnot [array] -and $batch.partial.lines -is [array]) { $batch = $batch.partial }
    }
    # The CLI may omit lines entirely if the first request failed.
    if ($batch.failedId -and $batch.completed -eq 0 -and $null -eq $batch.lines) { $batch.lines = @() }
    if ($batch.lines -isnot [array]) { throw 'Expected a manifest with a lines array.' }
    $countIssue = Get-ManifestCountIssue $batch
    if ($countIssue) { $errors += $countIssue }
    $source = @($batch.lines)
    if ($batch.failedId -or $batch.incomplete) { $errors += "Incomplete batch. Check failedId '$($batch.failedId)' and saved files." }
    if ($batch.missingIds.Count) {
        $missingIds = @($batch.missingIds)
        $errors += "Missing lines: $($missingIds -join ', ')."
    }
    if ($batch.audioOnly.Count) {
        $audioOnly = @($batch.audioOnly)
        $errors += "Audio without usable timings: $($audioOnly.id -join ', ')."
    }
    if ($batch.dryRun) {
        $errors += 'Dry-run manifest. Planned paths do not identify completed takes.'
        $source = @()
    } else {
        # A failed CLI line and its recovered audio may point to the same file.
        $seenPaths = [Collections.Generic.HashSet[string]]::new([StringComparer]::OrdinalIgnoreCase)
        $seenIds = [Collections.Generic.HashSet[string]]::new([StringComparer]::OrdinalIgnoreCase)
        foreach ($row in $source) {
            [void]$seenPaths.Add($row.audio)
            if ($row.id -and !$seenIds.Add($row.id)) { $errors += "Duplicate line ID '$($row.id)'." }
        }
        foreach ($saved in @($audioOnly; $batch.incomplete)) {
            if ($saved.audio -and $seenPaths.Add($saved.audio)) { $source += $saved }
        }
        if (!$source.Count) { $errors += 'No completed recordings in the manifest.' }
    }
} else {
    if (!$Timings) { $Timings = [IO.Path]::ChangeExtension($Audio, '.json') }
    $source = @([pscustomobject]@{id = [IO.Path]::GetFileNameWithoutExtension($Audio); audio = $Audio; timings = $Timings})
}
$lines = @(foreach ($clip in $source) {
    $row = [ordered]@{
        id = $clip.id; role = $clip.role; audio = $clip.audio; timings = $clip.timings
        audioHash = $null; timingsHash = $null
        measured = $false; duration = $null; timelineDuration = $null; peakDbfs = $null; rmsDbfs = $null; lufs = $null
        leadingSilence = $null; trailingSilence = $null; segmentCount = $null; errors = @(); warnings = @()
    }
    if ($clip.reason) { $row.warnings += [string]$clip.reason }
    try { Measure-Recording $row $clip.audioHash } catch { $row.errors += "Audio: $($_.Exception.Message)" }
    try { Read-Alignment $row $clip.timingsHash } catch { $row.errors += "Timings: $($_.Exception.Message)" }
    if (!$row.measured) { $incomplete = $true }
    [pscustomobject]$row
})
$audible = @($lines | Where-Object { $_.measured -and $_.peakDbfs -gt -50 })
if ($audible.Count -gt 1) {
    $metric = if (@($audible | Where-Object { $null -eq $_.lufs }).Count) { 'rmsDbfs' } else { 'lufs' }
    $range = $audible | Measure-Object -Property $metric -Minimum -Maximum
    if ($range.Maximum - $range.Minimum -gt 6) { $warnings += "Clip level spread exceeds 6 dB ($metric). Compare the loudest and quietest lines." }
}
$status = if ($errors.Count -or ($lines | Where-Object { $_.errors.Count })) { 'failed' }
          elseif ($incomplete) { 'incomplete' }
          elseif ($warnings.Count -or ($lines | Where-Object { $_.warnings.Count })) { 'review' }
          else { 'pass' }
$report = [pscustomobject]@{
    status = $status; errors = $errors; warnings = $warnings; lines = $lines
    missingIds = $missingIds; audioOnlyIds = @($audioOnly | ForEach-Object { $_.id })
}
if ($OutFile) {
    $target = $ExecutionContext.SessionState.Path.GetUnresolvedProviderPathFromPSPath($OutFile)
    $json = $report | ConvertTo-Json -Depth 8
    $stream = [IO.File]::Open($target, 'CreateNew', 'Write', 'None')
    try { $stream.Write([Text.Encoding]::UTF8.GetBytes($json)) } finally { $stream.Dispose() }
}
$report

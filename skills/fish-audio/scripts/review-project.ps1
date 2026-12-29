#Requires -Version 7.3
<#
.SYNOPSIS
Combine existing local reports by line ID, including measured versus planned time. No generation.
#>
[CmdletBinding()]
param(
    [Parameter(Mandatory)][string]$AudioReport,
    [string]$Timeline, [string]$CaptionReport, [string]$Estimate,
    [string]$Track, [string]$OutFile, [string]$MixReport
)
$ErrorActionPreference = 'Stop'
. "$PSScriptRoot/project.ps1"
$qa = Read-ProjectJson $AudioReport
if ($qa.status -notin 'failed','incomplete','review','pass' -or $qa.lines -isnot [array]) { throw 'Expected a check-audio report.' }
$problems = [Collections.Generic.List[string]]::new()
$cuts = @{}
$mixClips = @{}
$missingClipHashes = $false
$targets = @{}
$lastEnd = 0.0
$edit = $forecast = $captions = $trackSeconds = $mix = $timelineHash = $null
if ($Timeline) {
    $timelineHash = (Get-FileHash -LiteralPath $Timeline -Algorithm SHA256).Hash
    $edit = Read-ProjectJson $Timeline
    if (!$edit.fps -or !$edit.lines.Count -or $edit.lines.Count -ne $edit.summary.clipCount) { throw 'Expected a sync-timeline result.' }
    foreach ($item in $edit.lines) {
        if (!$item.id -or $cuts.ContainsKey($item.id)) { throw 'Missing or duplicate timeline ID. Rebuild with sync-timeline.ps1.' }
        $cuts[$item.id] = $item
        $lastEnd = [math]::Max($lastEnd,[double]$item.end)
    }
    if ($edit.summary.overrunIds.Count) { $problems.Add("Overruns: $($edit.summary.overrunIds -join ', ')") }
    if ($edit.summary.missingTimingIds.Count) { $problems.Add("Missing timings: $($edit.summary.missingTimingIds -join ', ')") }
}
if ($Estimate) {
    $forecast = Read-ProjectJson $Estimate
    if (!$forecast.estimateOnly -or !$forecast.lines.Count) { throw 'Expected an estimate-duration report.' }
    foreach ($line in $forecast.lines) { $targets[$line.id] = $line }
}
if ($CaptionReport) {
    $captions = Read-ProjectJson $CaptionReport
    if ($captions.status -notin 'failed','review','pass' -or $null -eq $captions.cueCount) {
        throw 'Expected a check-subtitles or merge-subtitles review file.'
    }
    if ($captions.subtitlesHash -and (!(Test-Path -LiteralPath $captions.subtitles -PathType Leaf) -or
        (Get-FileHash -LiteralPath $captions.subtitles -Algorithm SHA256).Hash -ne $captions.subtitlesHash)) {
        $problems.Add('The reviewed subtitles are missing or have changed. Check the final caption file again.')
    }
    if ($captions.timelineHash) {
        if ($timelineHash -and $captions.timelineHash -ne $timelineHash) {
            $problems.Add('Captions were exported from a different timeline. Review their text and placement.')
        }
        if (!$timelineHash) { $timelineHash = $captions.timelineHash }
    }
}
if ($MixReport) {
    $mix = Read-ProjectJson $MixReport
    if (!$mix.audio -or $mix.lines -isnot [array] -or !$mix.clips -or $mix.lines.Count -ne $mix.clips) {
        throw 'Expected an assemble-track report.'
    }
    if (!$Track) { $Track = $mix.audio }
    if (!$mix.timelineHash -or !$mix.audioHash) {
        $problems.Add('Legacy mix report. Cannot verify the WAV and timeline revision.')
    } elseif ($timelineHash -and $mix.timelineHash -ne $timelineHash) {
        $problems.Add('The mix and the supplied timeline or captions are from different edits.')
    }
    if (!$Timeline) {
        if ($mix.lines.Count -ne $qa.lines.Count) { $problems.Add('Recording and mix reports have different line counts.') }
        foreach ($clip in $mix.lines) {
            if (!$clip.id -or $mixClips.ContainsKey($clip.id)) {
                $problems.Add('Missing or duplicate line ID in the mix report.')
                continue
            }
            $mixClips[$clip.id] = $clip
        }
    }
}
if ($Track) {
    . "$PSScriptRoot/clip-duration.ps1"
    if ($mix.audioHash -and (Get-FileHash -LiteralPath $Track -Algorithm SHA256).Hash -ne $mix.audioHash) {
        $problems.Add('The supplied track differs from the WAV in the mix report.')
    }
    $trackSeconds = Get-ClipLength $Track
    if ($lastEnd -gt $trackSeconds + 0.001) { $problems.Add('Track ends before the final timeline clip.') }
    if ($captions.cues.Count) {
        $transcriptEnd = ($captions.cues | ForEach-Object { $_.end } | Measure-Object -Maximum).Maximum
        if ($transcriptEnd -gt $trackSeconds + 0.001) { $problems.Add('Captions extend past the assembled track.') }
    }
}
$checkedIds = @{}
$details = @(foreach ($row in $qa.lines) {
    $checkedIds[$row.id] = $true
    $cut = $cuts[$row.id]
    $estimated = $targets[$row.id]
    if ($Timeline -and !$cut) { $problems.Add("No timeline clip for '$($row.id)'.") }
    if ($Estimate -and !$estimated) { $problems.Add("No forecast for '$($row.id)'.") }
    # A mix without its timeline can establish source identity, not editing windows.
    $source = $cut ?? $mixClips[$row.id]
    if ($MixReport -and !$Timeline -and $source.id -cne $row.id) {
        $problems.Add("No matching mix clip for '$($row.id)'. Check the ID and its case.")
    }
    if ($source) {
        foreach ($field in 'audioHash','timingsHash') {
            if (!$source[$field] -or !$row[$field]) {
                if (!$Timeline) { $missingClipHashes = $true }
            } elseif ($source[$field] -ne $row[$field]) {
                $problems.Add("Different take or timing data for '$($row.id)' ($field). Check both reports against the same edit.")
            }
        }
    }
    if ($cut -and $row.timelineDuration -and [math]::Abs($cut.sourceDuration - $row.timelineDuration) -gt 0.001) {
        $problems.Add("Duration mismatch for '$($row.id)'. Recheck the source and timeline.")
    }
    $measured = if ($cut) { $cut.end - $cut.start } else { $row.duration }
    [pscustomobject]@{
        id = $row.id; role = $row.role; seconds = $measured; estimatedSeconds = $estimated.estimatedSeconds
        deltaSeconds = $(if ($null -ne $measured -and $estimated) { [math]::Round($measured - $estimated.estimatedSeconds,3) })
        lufs = $row.lufs; peakDbfs = $row.peakDbfs; errors = $row.errors; warnings = $row.warnings
        overrunSeconds = $cut.overrunSeconds; suggestedPlaybackRate = $cut.suggestedPlaybackRate
    }
})
if ($missingClipHashes) {
    $problems.Add('Missing clip hashes. Include the matching timeline or use current recording and mix reports to verify the takes.')
}
foreach ($id in (@($cuts.psbase.Keys) + @($targets.psbase.Keys) + @($mixClips.psbase.Keys) | Sort-Object -Unique)) {
    if (!$checkedIds.ContainsKey($id)) { $problems.Add("No audio review for '$id'.") }
}
if ($null -ne $forecast.targetSeconds -and ($trackSeconds ?? $lastEnd) -gt $forecast.targetSeconds + 0.001) {
    $problems.Add('The edited track exceeds the planned time budget.')
}
$states = @($qa.status, $captions.status)
$status = if ('failed' -in $states) { 'failed' } elseif ('incomplete' -in $states) { 'incomplete' }
          elseif ($problems.Count -or 'review' -in $states) { 'review' } else { 'pass' }
$report = [pscustomobject]@{
    status = $status; audioStatus = $qa.status; captionStatus = $captions.status
    warnings = @($qa.warnings) + @($problems); errors = $qa.errors
    trackSeconds = $trackSeconds; targetSeconds = $forecast.targetSeconds
    timelineEnd = ($Timeline ? $lastEnd : $null); overlapPairs = $edit.summary.overlapPairs
    captionIssues = $captions.issues; lines = $details
}
if ($OutFile) { Write-ProjectJson $OutFile $report }
$report

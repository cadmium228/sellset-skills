#Requires -Version 7.3
<#
.SYNOPSIS
Combine existing local reports by line ID, including measured versus planned time. No generation.
#>
[CmdletBinding()]
param(
    [Parameter(Mandatory)][string]$AudioReport,
    [string]$Timeline, [string]$CaptionReport, [string]$Estimate,
    [string]$Track, [string]$OutFile
)
$ErrorActionPreference = 'Stop'
. "$PSScriptRoot/project.ps1"
$qa = Read-ProjectJson $AudioReport
if ($qa.status -notin 'failed','incomplete','review','pass' -or $qa.lines -isnot [array]) { throw 'Expected a check-audio report.' }
$problems = [Collections.Generic.List[string]]::new()
$cuts = @{}
$targets = @{}
$lastEnd = 0.0
$edit = $forecast = $captions = $trackSeconds = $null
if ($Timeline) {
    $edit = Read-ProjectJson $Timeline
    if (!$edit.fps -or !$edit.lines.Count -or $edit.lines.Count -ne $edit.summary.clipCount) { throw 'Expected a sync-timeline result.' }
    foreach ($item in $edit.lines) {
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
    if (!$captions.status -or $null -eq $captions.cueCount) { throw 'Expected a check-subtitles or merge-subtitles review file.' }
}
if ($Track) {
    . "$PSScriptRoot/clip-duration.ps1"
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
foreach ($id in (@($cuts.Keys) + @($targets.Keys) | Sort-Object -Unique)) {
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

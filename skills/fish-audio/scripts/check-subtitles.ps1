#requires -Version 7.0
<#
.SYNOPSIS
Check a local UTF-8 SRT or WebVTT file for timing errors and readability.
#>
[CmdletBinding()]
param(
    [Parameter(Mandatory)][Alias('Path','Subtitles')][string]$InputFile,
    [string]$OutFile,
    [ValidateRange('Positive')][double]$MaxCps = 20,
    [ValidateRange('NonNegative')][double]$MinDuration = 0.8,
    [ValidateRange('Positive')][double]$MaxDuration = 6,
    [ValidateRange('Positive')][int]$MaxLineLength = 42,
    [ValidateRange('Positive')][int]$MaxLines = 2,
    # Optional provenance when checking output from merge-subtitles.ps1.
    [string[]]$SourceIds,
    [object[]]$SourceWarnings,
    [string]$SourceTimelineHash
)
$ErrorActionPreference = 'Stop'
if ($MinDuration -gt $MaxDuration -or ![double]::IsFinite($MaxDuration + $MinDuration + $MaxCps)) {
    throw 'Use finite thresholds with MinDuration <= MaxDuration.'
}
$file = Get-Item -LiteralPath $InputFile
if ($file -isnot [IO.FileInfo] -or $file.Extension -notin '.srt', '.vtt') { throw 'Choose a .srt or .vtt file.' }
$vtt = $file.Extension -eq '.vtt'
$issues = [Collections.Generic.List[object]]::new()
$valid = [Collections.Generic.List[object]]::new()
$pairs = [Collections.Generic.List[object]]::new()
function Add-CaptionIssue($Cue, $Code, $Message, $Severity = 'warning') {
    $issues.Add([pscustomobject]@{
        severity = $Severity; code = $Code; index = $Cue.index; id = $Cue.id
        start = $Cue.start; end = $Cue.end; message = $Message
    })
}
foreach ($warning in $SourceWarnings) {
    Add-CaptionIssue $warning $warning.code $warning.message
}
function Read-CaptionTime([string]$Value) {
    if ($Value -notmatch $timePattern) { return $null }
    ([long]$Matches.h * 3600000L) + ([long]$Matches.m * 60000L) + ([long]$Matches.s * 1000L) + [long]$Matches.ms
}
function Get-CaptionLength([string]$Text) {
    [Globalization.StringInfo]::ParseCombiningCharacters($Text).Length
}

$raw = [IO.File]::ReadAllText($file.FullName, [Text.UTF8Encoding]::new($false, $true)) -replace '\r\n?', "`n"
if ($vtt) {
    $timePattern = '^(?:(?<h>[0-9]{2,9}):)?(?<m>[0-5][0-9]):(?<s>[0-5][0-9])\.(?<ms>[0-9]{3})$'
    if ($raw -cnotmatch '\AWEBVTT(?:[ \t][^\n]*)?(?:\n|\z)') {
        Add-CaptionIssue $null 'header' 'Missing WEBVTT header.' 'error'
    } else {
        $header = ($raw -split '\n[ \t]*\n', 2)[0]
        if ($header -cmatch '(?m)^X-TIMESTAMP-MAP=') {
            Add-CaptionIssue $null 'timestampMap' 'WebVTT times are local. Resolve the media offset before using them as project times.'
        }
        if ($header.Contains('-->')) {
            Add-CaptionIssue $null 'header' 'Separate WEBVTT metadata from cues with a blank line.' 'error'
            $raw = $raw -replace '\A[^\n]*\n', ''
        } else { $raw = $raw.Substring($header.Length) }
    }
} else {
    $timePattern = '^(?<h>[0-9]{2,9}):(?<m>[0-5][0-9]):(?<s>[0-5][0-9]),(?<ms>[0-9]{3})$'
}
$lastStart = -1L
$index = 0
foreach ($block in ($raw.Trim() -split '\n(?:[ \t]*\n)+')) {
    if (!$block.Trim()) { continue }
    if ($vtt -and $block -cmatch '^(?:NOTE(?:[ \t]|\n|$)|(?:STYLE|REGION)(?:\n|$))') {
        if ($block.Contains('-->')) {
            Add-CaptionIssue $null 'separator' 'Timestamp arrow in WebVTT metadata. Check for a missing blank line.' 'error'
        }
        continue
    }
    $index++
    $rows = $block -split '\n'
    $hasId = !$rows[0].Contains('-->')
    $at = [int]$hasId
    $cueId = if ($hasId) { $rows[0].Trim() } else { [string]$index }
    $id = if ($SourceIds.Count -ge $index) { $SourceIds[$index - 1] } else { $cueId }
    $cue = [ordered]@{ index = $index; id = $id; cueId = $cueId; start = $null; end = $null }
    if ($rows[$at] -notmatch '^\s*(?<a>\S+)\s+-->\s+(?<b>\S+)(?:\s+(?<settings>.*))?\s*$') {
        Add-CaptionIssue $cue 'timing' 'Expected a start --> end timing line.' 'error'
        continue
    }
    $aText, $bText, $settings = $Matches.a, $Matches.b, $Matches.settings
    $a = Read-CaptionTime $aText
    $b = Read-CaptionTime $bText
    if ($null -eq $a -or $null -eq $b) {
        Add-CaptionIssue $cue 'timestamp' "Malformed timestamp in '$aText --> $bText'." 'error'
        continue
    }
    $cue.start = $a / 1000.0
    $cue.end = $b / 1000.0
    if ($b -le $a) {
        Add-CaptionIssue $cue 'interval' 'End must be later than start.' 'error'
        continue
    }
    if ($settings -and ($settings.Contains('-->') -or (!$vtt -and $settings -notmatch '^(?:[XY][12]:\d+\s*)+$'))) {
        Add-CaptionIssue $cue 'settings' 'Unexpected text after the end timestamp.' 'error'
    }
    if ($a -lt $lastStart) { Add-CaptionIssue $cue 'order' 'Cue starts before the preceding cue.' }
    $lastStart = $a
    $characters = $widest = $lineCount = 0
    for ($i = $at + 1; $i -lt $rows.Count; $i++) {
        if ($rows[$i] -match '^\s*\d+:[\d:.,]+\s*-->') {
            Add-CaptionIssue $cue 'separator' 'Missing blank line before the next cue.' 'error'
            break
        }
        # Strip markup before decoding entities so escaped angle brackets remain visible.
        $plain = $rows[$i] -replace '</?(?:b|i|u|s|font|v|c|lang|ruby|rt)(?:[.\s][^>]*)?>|<[\d:.]+>', ''
        $plain = ([Net.WebUtility]::HtmlDecode($plain) -replace '\s+', ' ').Trim()
        if (!$plain) { continue }
        $width = Get-CaptionLength $plain
        $widest = [Math]::Max($widest, $width)
        if ($lineCount) { $characters++ }
        $characters += $width
        $lineCount++
    }
    if (!$characters) {
        Add-CaptionIssue $cue 'empty' 'No visible caption text.' 'error'
        continue
    }
    $cue.duration = ($b - $a) / 1000.0
    $cue.characters = $characters
    $cue.lineCount = $lineCount
    $cue.maxLineLength = $widest
    $cue.cps = [Math]::Round($characters / $cue.duration, 2)
    if ($characters / $cue.duration -gt $MaxCps) { Add-CaptionIssue $cue 'fast' "$($cue.cps) characters/s exceeds $MaxCps." }
    if ($cue.duration -lt $MinDuration) { Add-CaptionIssue $cue 'short' "Duration below $MinDuration s." }
    if ($cue.duration -gt $MaxDuration) { Add-CaptionIssue $cue 'long' "Duration above $MaxDuration s." }
    if ($widest -gt $MaxLineLength) { Add-CaptionIssue $cue 'wide' "Line length $widest exceeds $MaxLineLength." }
    if ($lineCount -gt $MaxLines) { Add-CaptionIssue $cue 'lines' "$lineCount lines exceeds $MaxLines." }
    $valid.Add([pscustomobject]$cue)
}
if (!$index) { Add-CaptionIssue $null 'emptyFile' 'No cues found.' 'error' }
if ($SourceIds.Count -and $SourceIds.Count -ne $index) {
    Add-CaptionIssue $null 'count' 'Cue count differs from the supplied source IDs.' 'error'
}

$overlapping = 0
$active = [Collections.Generic.List[object]]::new()
foreach ($cue in ($valid | Sort-Object -Stable -Property start)) {
    $before = $pairs.Count
    for ($i = $active.Count - 1; $i -ge 0; $i--) {
        $prior = $active[$i]
        if ($prior.end -le $cue.start) { $active.RemoveAt($i); continue }
        $end = [Math]::Min($prior.end, $cue.end)
        $pairs.Add([pscustomobject]@{
            id = $prior.id; index = $prior.index; otherId = $cue.id; otherIndex = $cue.index
            start = $cue.start; end = $end; overlapSeconds = [Math]::Round($end - $cue.start, 3)
        })
    }
    if ($pairs.Count -gt $before) {
        $overlapping++
        Add-CaptionIssue $cue 'overlap' "Overlaps $($pairs.Count - $before) earlier cue(s). See overlapPairs."
    }
    $active.Add($cue)
}
$errors = @($issues | Where-Object { $_.severity -eq 'error' })
$status = if ($errors.Count) { 'failed' } elseif ($issues.Count) { 'review' } else { 'pass' }
$report = [pscustomobject]@{
    status = $status; subtitles = $file.FullName; cueCount = $index; validCueCount = $valid.Count
    subtitlesHash = (Get-FileHash -LiteralPath $file.FullName -Algorithm SHA256).Hash
    timelineHash = $SourceTimelineHash
    errorCount = $errors.Count; warningCount = $issues.Count - $errors.Count
    thresholds = @{
        maxCps = $MaxCps; minDuration = $MinDuration; maxDuration = $MaxDuration
        maxLineLength = $MaxLineLength; maxLines = $MaxLines
    }
    issues = $issues; cues = $valid; overlappingCues = $overlapping; overlapPairs = $pairs
}
if ($OutFile) {
    $target = $ExecutionContext.SessionState.Path.GetUnresolvedProviderPathFromPSPath($OutFile)
    $bytes = [Text.Encoding]::UTF8.GetBytes(($report | ConvertTo-Json -Depth 8))
    $stream = [IO.File]::Open($target, 'CreateNew', 'Write', 'None')
    try { $stream.Write($bytes, 0, $bytes.Length) } finally { $stream.Dispose() }
}
$report

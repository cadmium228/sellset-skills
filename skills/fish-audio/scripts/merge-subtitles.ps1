#requires -Version 7.0
[CmdletBinding()]
param(
    [Parameter(Mandatory)][string]$Timeline,
    [Parameter(Mandatory)][string]$OutFile,
    [string]$ReviewFile,
    [ValidateRange('Positive')][double]$MaxCps = 20,
    [ValidateRange('NonNegative')][double]$MinDuration = 0.8,
    [ValidateRange('Positive')][double]$MaxDuration = 6,
    [ValidateRange('Positive')][int]$MaxLineLength = 42,
    [ValidateRange('Positive')][int]$MaxLines = 2
)
$ErrorActionPreference = 'Stop'
$target = $ExecutionContext.SessionState.Path.GetUnresolvedProviderPathFromPSPath($OutFile)
$ext = [IO.Path]::GetExtension($target)
if ($ext -notin '.srt', '.vtt' -or (Test-Path -LiteralPath $target)) { throw 'Choose a new .srt or .vtt file.' }
if ($ReviewFile -and ([IO.Path]::GetExtension($ReviewFile) -ne '.json' -or (Test-Path -LiteralPath $ReviewFile))) {
    throw 'Choose a new .json review file.'
}
if ($MinDuration -gt $MaxDuration -or ![double]::IsFinite($MaxDuration + $MinDuration + $MaxCps)) {
    throw 'Use finite thresholds with MinDuration <= MaxDuration.'
}
$vtt = $ext -eq '.vtt'
$separator = if ($vtt) { '.' } else { ',' }
$options = @{ AsHashtable = $true }
if ((Get-Command ConvertFrom-Json).Parameters.ContainsKey('DateKind')) { $options.DateKind = 'String' }
$doc = Get-Content -LiteralPath $Timeline -Raw -Encoding utf8 | ConvertFrom-Json @options
if (!$doc.fps -or !$doc.lines.Count) { throw 'Use the timeline JSON written by sync-timeline.ps1.' }
if ($doc.summary.missingTimingIds.Count) {
    throw "Missing timings for $($doc.summary.missingTimingIds -join ', '). Restore them and rebuild the timeline."
}

function Format-Timestamp([long]$Ms) {
    $t = [TimeSpan]::FromMilliseconds($Ms)
    '{0:00}:{1:00}:{2:00}{3}{4:000}' -f [Math]::Floor($t.TotalHours), $t.Minutes, $t.Seconds, $separator, $t.Milliseconds
}
function Join-Speech([string]$Left, [string]$Right) {
    $eastAsian = '[\u3040-\u30ff\u3400-\u9fff]'
    if (!$Left -or $Right -match '^[.,:;!?%…。，！？、»)\]}\u2019]' -or $Left -match '[«(\[{\u2018]$' -or
        ($Left -match "$eastAsian$" -and $Right -match "^$eastAsian")) {
        return $Left + $Right
    }
    "$Left $Right"
}
function Format-Caption([string]$Text) {
    if ($MaxLines -gt 1 -and $Text.Length -gt $MaxLineLength -and !$Text.Contains("`n")) {
        # Prefer a balanced, readable break that fits both lines. Leave manual breaks alone.
        $best = [double]::PositiveInfinity
        $split = -1
        foreach ($space in [regex]::Matches($Text, ' ')) {
            $i = $space.Index
            $right = $Text.Length - $i - 1
            $wide = [Math]::Max(0, [Math]::Max($i, $right) - $MaxLineLength)
            $cost = 100 * $wide + [Math]::Abs($i - $right)
            $leftText = $Text.Substring(0, $i)
            if ($leftText -match '(?:^|\s)(?:в|во|к|ко|на|за|до|по|не|ни|и|а|но|из|от|для|о|с|у|без|под|при|—)$' -or
                ($leftText -match '\d$' -and $Text.Substring($i + 1) -match '^(?:[₽$€%]|\d{3}\b|(?:руб|кг|мл|км|м|см|с|мин|ч)\b)')) {
                $cost += 40
            } elseif ($leftText -match '[.,?!:…]$') { $cost -= 8 }
            if ($cost -lt $best) { $split = $i; $best = $cost }
        }
        if ($split -ge 0) { $Text = $Text.Remove($split, 1).Insert($split, [Environment]::NewLine) }
    }
    $Text.Replace('&', '&amp;').Replace('<', '&lt;').Replace('>', '&gt;')
}

$cues = [Collections.Generic.List[object]]::new()
$sourceWarnings = [Collections.Generic.List[object]]::new()
foreach ($line in $doc.lines) {
    if (!$line.segments.Count) { throw "No timed speech for $($line.id)." }
    $cue = $null
    $pending = ''
    $pendingStart = $null
    foreach ($seg in $line.segments) {
        if ($null -eq $seg.start -or $null -eq $seg.end -or ![double]::IsFinite($seg.start) -or
            ![double]::IsFinite($seg.end) -or $seg.start -lt 0 -or $seg.end -lt $seg.start) {
            throw "Invalid timing for $($line.id) at [$($seg.start), $($seg.end)] s."
        }
        $a = [long][Math]::Round($seg.start * 1000, [MidpointRounding]::AwayFromZero)
        $b = [long][Math]::Round($seg.end * 1000, [MidpointRounding]::AwayFromZero)
        $word = ([string]$seg.text -replace '\s+', ' ').Trim()
        if (!$word) { continue }
        # Do not fabricate a 1 ms interval when rounding collapses a segment.
        if ($b -eq $a) {
            $sourceWarnings.Add([pscustomobject]@{
                id = $line.id; start = $seg.start; end = $seg.end; code = 'zeroSegment'
                message = 'No duration at millisecond precision. Used adjacent speech within this line.'
            })
            if ($line.displayText) { continue }
            if ($cue -and $a - $cue.end -lt 600 -and !$pending) {
                $cue.text = Join-Speech $cue.text $word
            } else {
                if (!$pending) { $pendingStart = $a }
                $pending = Join-Speech $pending $word
            }
            continue
        }
        if ($pending) {
            if ($a - $pendingStart -ge 600) {
                throw "No adjacent speech for zero-length text in $($line.id) at $($pendingStart / 1000.0) s. Check timings."
            }
            $word = Join-Speech $pending $word
            $pending = ''
        }
        if ($cue -and !$line.displayText) {
            $combined = Join-Speech $cue.text $word
            if ($a -ge $cue.end -and $a -gt $cue.start -and
                ($a - $cue.end -ge 600 -or $b - $cue.start -gt [Math]::Min(5.0, $MaxDuration) * 1000 -or $combined.Length -gt $MaxLineLength -or
                 $cue.text -match '[.!?…。！？]$') -and $word -notmatch '^[.,:;!?%…。，！？、»)\]}\u2019]') {
                $cue = $null
            } else { $cue.text = $combined }
        }
        if (!$cue) {
            $text = if ($line.displayText) {
                # Blank lines terminate SRT and WebVTT cues. Preserve only intentional visible rows.
                $rows = foreach ($row in ($line.displayText -split '\r\n?|\n')) {
                    if ($row.Trim()) { ($row -replace '[ \t]+', ' ').Trim() }
                }
                $rows -join [Environment]::NewLine
            } else { $word }
            $cue = [pscustomobject]@{ start = $a; end = $b; text = $text; id = $line.id }
            $cues.Add($cue)
        }
        $cue.end = [Math]::Max($cue.end, $b)
    }
    if ($pending) { throw "No adjacent speech for zero-length text in $($line.id) at $($pendingStart / 1000.0) s. Check timings." }
    if (!$cue) { throw "No positive caption interval for $($line.id) near $($line.segments[0].start) s. Check timings." }
}

$output = [Text.StringBuilder]::new()
if ($vtt) { [void]$output.AppendLine('WEBVTT').AppendLine() }
$n = 0
$ids = [Collections.Generic.List[string]]::new()
$longIds = [Collections.Generic.HashSet[string]]::new()
foreach ($cue in ($cues | Sort-Object -Property start -Stable)) {
    $n++
    $ids.Add($cue.id)
    if (!$vtt) { [void]$output.AppendLine([string]$n) }
    $span = "$(Format-Timestamp $cue.start) --> $(Format-Timestamp $cue.end)"
    if ($cue.text.Length -gt $MaxLineLength * $MaxLines -or $cue.end - $cue.start -gt $MaxDuration * 1000) {
        [void]$longIds.Add($cue.id)
    }
    [void]$output.AppendLine($span).AppendLine((Format-Caption $cue.text)).AppendLine()
}
$stream = [IO.File]::Open($target, [IO.FileMode]::CreateNew, [IO.FileAccess]::Write)
try {
    $bytes = [Text.Encoding]::UTF8.GetBytes($output.ToString())
    $stream.Write($bytes, 0, $bytes.Length)
} finally { $stream.Dispose() }
$options = @{
    InputFile = $target; OutFile = $ReviewFile; SourceIds = $ids.ToArray(); SourceWarnings = $sourceWarnings.ToArray()
    MaxCps = $MaxCps; MinDuration = $MinDuration; MaxDuration = $MaxDuration
    MaxLineLength = $MaxLineLength; MaxLines = $MaxLines
}
$review = & "$PSScriptRoot/check-subtitles.ps1" @options
if ($review.overlappingCues) { Write-Warning "$($review.overlappingCues) overlapping cues preserved. Review simultaneous speakers in the destination player." }
if ($longIds.Count) { Write-Warning "Long indivisible cues. Review line IDs: $($longIds -join ', ')." }
if ($review.status -ne 'pass') {
    Write-Warning "Subtitle checks found $($review.errorCount) error(s) and $($review.warningCount) warning(s). Inspect review.issues for affected IDs and times."
}
[pscustomobject]@{
    subtitles = $target; cueCount = $n; overlappingCues = $review.overlappingCues
    longCueIds = @($longIds); review = $review
}

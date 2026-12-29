#Requires -Version 7.3
<#
.SYNOPSIS
Estimate timing before synthesis using spoken words and optionally completed project clips.
#>
[CmdletBinding()]
param(
    [Parameter(Mandatory)][string]$ScriptFile,
    [string[]]$Previous = @(), [string]$ModelId, [string]$Profile = 'neutral',
    [ValidateRange(30,500)][double]$Wpm,
    [ValidateRange(0.01,864000)][double]$TargetSeconds,
    [ValidateRange(0,3600)][double]$GapSeconds = 0,
    [string]$OutFile
)
$ErrorActionPreference = 'Stop'
$PSNativeCommandUseErrorActionPreference = $false
. "$PSScriptRoot/speech.ps1"
$preset = Get-SpeechProfile $Profile
$data = Read-SpeechScript $ScriptFile
$forced = $PSBoundParameters.ContainsKey('Wpm')
if (!$forced) { $Wpm = $preset.wpm }
$targetSet = $PSBoundParameters.ContainsKey('TargetSeconds')
$warnings = [Collections.Generic.List[string]]::new()
$rates = [Collections.Generic.Dictionary[string,object]]::new([StringComparer]::Ordinal)
$seen = [Collections.Generic.HashSet[string]]::new([StringComparer]::OrdinalIgnoreCase)
$scriptCounts = @{}
$countsByHash = @{}
foreach ($line in $data.lines) {
    $n = Get-SpeechWordCount $line.text
    if (!$n) { throw "Cannot estimate '$($line.id)' without spoken words." }
    $scriptCounts[$line.id] = $n
    if ($Previous.Count -and !$forced) { $countsByHash[(Get-StringHash $line.text)] = $n }
}
if (!$ModelId) { $ModelId = $data.model }
if ($Previous.Count -and !$forced) {
    . "$PSScriptRoot/clip-duration.ps1"
    $null = Get-Command ffprobe -CommandType Application -ErrorAction Stop
    foreach ($file in $Previous) {
        $prior = Read-ProjectJson $file
        if ($prior.schema -cne 'fish-project-v1' -or $prior.lines -isnot [array]) { throw "Expected fish-project-v1 in '$file'." }
        foreach ($old in $prior.lines) {
            $voice = $old.voiceId
            if (!$voice -or $voice -cnotin $data.cast.psbase.Values -or ($ModelId -and ($old.model ?? $prior.model) -cne $ModelId)) { continue }
            try {
                if (!$old.audio -or !(Test-Path -LiteralPath $old.audio -PathType Leaf)) { throw 'missing audio' }
                $source = (Get-Item -LiteralPath $old.audio).FullName
                if ($seen.Contains($source)) { continue }
                if ($old.audioHash -and (Get-FileHash -Algorithm SHA256 -LiteralPath $source).Hash -cne $old.audioHash) { throw 'changed audio' }
                # A matching line ID alone does not prove the wording stayed the same.
                $estimateNote = $null
                if ($old.wordCountVersion -eq $speechWordCountVersion -and $old.wordCount) {
                    $n = [int]$old.wordCount
                } elseif ($old.textHash -and $countsByHash.ContainsKey($old.textHash)) {
                    $n = $countsByHash[$old.textHash]
                } elseif ($old.text -is [string] -and $old.text.Trim() -and
                    (!$old.textHash -or (Get-StringHash $old.text) -eq $old.textHash)) {
                    $n = Get-SpeechWordCount $old.text
                } elseif ($old.timings -and (Test-Path -LiteralPath $old.timings -PathType Leaf)) {
                    if ($old.timingsHash) { $null = Get-ClipHash $old.timings $old.timingsHash $old.id }
                    $timing = Read-ProjectJson $old.timings
                    $n = Get-SpeechWordCount ($timing.segments.text -join ' ')
                    $estimateNote = 'estimated the word count from timing segments'
                } elseif ($old.wordCount) {
                    $n = [int]$old.wordCount
                    $estimateNote = 'used an older word count without the original text. Stress marks may inflate the estimated rate'
                } else { throw 'missing spoken text, timings and word count' }
                if ($n -lt 3) { continue }
                $seconds = Get-ClipLength $source
                if ($seconds -lt 1) { continue }
                # Undo synthesis rate once. Editorial playbackRate was never applied to the source file.
                $baseRate = 60 * $n / ($seconds * [double]($old.speed ?? 1))
                if ($baseRate -lt 45 -or $baseRate -gt 350) { continue }
                if (!$rates.ContainsKey($voice)) { $rates[$voice] = [Collections.Generic.List[double]]::new() }
                $rates[$voice].Add($baseRate)
                $null = $seen.Add($source)
                if ($estimateNote) { $warnings.Add("$($old.id) $estimateNote.") }
                if (!$old.speed) { $warnings.Add("$($old.id) assumed synthesis speed 1.") }
            } catch { $warnings.Add("Skipped $($old.id) in '$file' ($($_.Exception.Message)).") }
        }
    }
}
# The same voice often serves hundreds of lines. Sort each history once.
$history = [Collections.Generic.Dictionary[string,object]]::new([StringComparer]::Ordinal)
foreach ($voice in $rates.psbase.Keys) {
    $sample = $rates[$voice]
    $sample.Sort()
    $middle = [int][math]::Floor($sample.Count / 2)
    $history[$voice] = @{
        samples = $sample.Count
        median = ($sample[$middle] + $sample[$sample.Count - 1 - $middle]) / 2
    }
}
$cursor = 0.0
$extent = 0.0
$words = 0
$fixedStarts = $false
$rows = @(foreach ($line in $data.lines) {
    $n = $scriptCounts[$line.id]
    if ($line.text -match '\d|[\u3040-\u30ff\u3400-\u9fff\uac00-\ud7af]') {
        $warnings.Add("$($line.id) contains digits or unsegmented text. A word-count estimate may be unreliable.")
    }
    $words += $n
    $voice = $data.cast[$line.role]
    $source = if ($forced) { 'manual' } else { 'profile' }
    $rate = $Wpm
    $count = 0
    if ($voice -and $history.ContainsKey($voice)) {
        $count = $history[$voice].samples
        $rate = $history[$voice].median
        $source = 'history'
    }
    $effective = $rate * ($line.speed ?? 1) * ($line.playbackRate ?? 1)
    $duration = ($n * 60.0) / $effective
    if ($line.Contains('start')) { $fixedStarts = $true }
    $start = [double]($line.start ?? $cursor)
    $finish = $start + $duration
    $extent = [math]::Max($extent,$finish)
    $cursor = $finish + $GapSeconds
    [pscustomobject]@{
        id = $line.id; role = $line.role; voiceId = $voice; words = $n; rateSource = $source
        samples = $count; baseWpm = [math]::Round($rate,1); effectiveWpm = [math]::Round($effective,2)
        start = $start; estimatedSeconds = $duration; end = $finish
        windowEnd = $line.end; allowOverlap = [bool]$line.allowOverlap
        overrunSeconds = 0; suggestedMaxWords = $null
    }
})
$ordered = @($rows | Sort-Object -Stable -Property start)
$overruns = [Collections.Generic.List[string]]::new()
for ($i = 0; $i -lt $ordered.Count; $i++) {
    $row = $ordered[$i]
    $next = $i + 1 + [int]$row.allowOverlap
    $limit = $row.windowEnd
    if ($next -lt $ordered.Count -and ($null -eq $limit -or $ordered[$next].start -lt $limit)) { $limit = $ordered[$next].start }
    if ($targetSet -and ($null -eq $limit -or $TargetSeconds -lt $limit)) { $limit = $TargetSeconds }
    if ($null -ne $limit) {
        $row.windowEnd = [math]::Round([double]$limit,3)
        if ($row.end -gt $limit + 0.001) {
            $row.overrunSeconds = [math]::Round($row.end - $limit,3)
            $row.suggestedMaxWords = [math]::Floor([math]::Max(0.0,($limit - $row.start)) * $row.effectiveWpm / 60)
            $overruns.Add($row.id)
        }
    }
    foreach ($key in 'start','end','estimatedSeconds') { $row.$key = [math]::Round($row.$key,3) }
}
$totalBudget = $null
if ($targetSet -and !$fixedStarts) {
    $gaps = $GapSeconds * ($rows.Count - 1)
    $totalBudget = [math]::Floor($words * [math]::Max(0.0,($TargetSeconds - $gaps)) / ($extent - $gaps) + 1e-8)
}
$report = [pscustomobject]@{
    estimateOnly = $true; profile = $Profile; words = $words; estimatedSeconds = [math]::Round($extent,3)
    targetSeconds = ($targetSet ? $TargetSeconds : $null)
    overrunSeconds = ($targetSet ? [math]::Round([math]::Max(0.0, ($extent - $TargetSeconds)),3) : $null)
    suggestedTotalWords = $totalBudget; overrunIds = $overruns; warnings = $warnings; lines = $rows
}
if ($OutFile) { Write-ProjectJson $OutFile $report }
$report

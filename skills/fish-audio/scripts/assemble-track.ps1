#Requires -Version 7.3
<#
.SYNOPSIS
Mix a checked sync-timeline.json into a sample-aligned WAV. No synthesis or implicit cuts.
#>
[CmdletBinding()]
param(
    [Parameter(Mandatory)][string]$Timeline, [Parameter(Mandatory)][string]$OutFile,
    [switch]$MatchLevels, [ValidateRange(-40,-5)][double]$TargetLufs,
    [ValidateRange(-12,0)][double]$PeakDb = -1.5,
    [ValidateRange(0,2000)][double]$FadeMs = 0,
    [ValidateSet(1,2)][int]$Channels = 1, [ValidateRange(0.001,86400)][double]$DurationSeconds,
    [string]$ReportFile
)
$ErrorActionPreference = 'Stop'
. "$PSScriptRoot/render.ps1"
. "$PSScriptRoot/clip-duration.ps1"
$target = Get-NewWavPath $OutFile
if ($ReportFile -and ([IO.Path]::GetExtension($ReportFile) -ne '.json' -or (Test-Path -LiteralPath $ReportFile))) {
    throw 'Choose a new .json report path.'
}
$timelineHash = (Get-FileHash -LiteralPath $Timeline -Algorithm SHA256).Hash
$doc = Read-ProjectJson $Timeline
if (!$doc.fps -or $doc.lines -isnot [array] -or !$doc.lines.Count -or $doc.summary.clipCount -ne $doc.lines.Count) {
    throw 'Use the JSON written by sync-timeline.ps1.'
}
if ($doc.summary.overrunIds.Count -or $doc.summary.overlapIds.Count) {
    throw "Resolve overruns or unintended overlaps before mixing. Check $($doc.summary.overrunIds -join ', ')."
}
$lines = @($doc.lines | Sort-Object -Stable -Property { $_.start })
$maxSample = 0L
$seenIds = @{}
$jobs = @(for ($i = 0; $i -lt $lines.Count; $i++) {
    $line = $lines[$i]
    $id = $line.id
    if (!$id -or $seenIds.ContainsKey($id) -or $line.allowOverlap -isnot [bool]) { throw 'Invalid timeline. Rebuild with sync-timeline.ps1.' }
    $seenIds[$id] = $true
    foreach ($key in 'start','end','sourceDuration','playbackRate') {
        $v = $line[$key]
        if ($v -isnot [ValueType] -or $v -is [bool] -or ![double]::IsFinite($v) -or $v -lt 0) { throw "$id has invalid $key." }
    }
    $rate = [double]$line.playbackRate
    if ($rate -lt 0.5 -or $rate -gt 2) { throw "Review '$id'. Local speech playback supports 0.5 to 2x." }
    $path = (Get-Item -LiteralPath $line.audio).FullName
    $audioHash = if ($line.Contains('audioHash') -or $ReportFile) { Get-ClipHash $path $line.audioHash $id }
    $length = Get-ClipLength $path
    if ([math]::Abs($line.sourceDuration - $length) -gt 0.001 -or
        [math]::Abs($line.start + $length / $rate - $line.end) -gt 0.001 -or
        ($null -ne $line.windowEnd -and $line.end -gt $line.windowEnd + 1e-9)) {
        throw "Source or editing window changed for '$id'. Rebuild the timeline."
    }
    $next = $i + 1 + [int]$line.allowOverlap
    if ($next -lt $lines.Count -and $line.end -gt $lines[$next].start + 1e-9) { throw "Unresolved overlap at '$id'." }
    $start = Get-Samples $line.start
    $end = Get-Samples $line.end
    if ($end -le $start) { throw "Empty audio interval at '$id'." }
    $maxSample = [math]::Max($maxSample,$end)
    [pscustomobject]@{
        id = $id; path = $path; start = $start; end = $end; rate = $rate; level = $null
        audioHash = $audioHash; timingsHash = $line.timingsHash
    }
})
if ($PSBoundParameters.ContainsKey('DurationSeconds')) {
    $requested = Get-Samples $DurationSeconds
    if ($requested -lt $maxSample) { throw 'DurationSeconds would cut off speech. Resolve the timeline before mixing.' }
    $maxSample = $requested
}
$frameBytes = 4 * $Channels
if ($maxSample * $Channels * 3 -ge 4294967200) { throw 'Split the timeline into shorter WAV exports (4 GiB limit).' }
$goal = if ($PSBoundParameters.ContainsKey('TargetLufs')) { $TargetLufs }
$lineTarget = $goal ?? -18.0
$prefix = Join-Path ([IO.Path]::GetDirectoryName($target)) ('.' + [guid]::NewGuid().ToString('N'))
$part = "$prefix.part.f32"
$temp = "$prefix.mix.wav"
$lanes = [Collections.Generic.List[object]]::new()
try {
    # Spool contiguous audio per lane. Seeking creates exact silence without one long delay filter per line.
    foreach ($job in $jobs) {
        $lane = $lanes | Where-Object { $_.end -le $job.start } | Select-Object -First 1
        if (!$lane) {
            $laneFile = "$prefix.$($lanes.Count).f32"
            $lane = [pscustomobject]@{ file = $laneFile; end = 0L; stream = [IO.File]::Open($laneFile,'CreateNew','Write','None') }
            $lanes.Add($lane)
        }
        $count = $job.end - $job.start
        $filter = Get-VoiceFilter $job.rate $count $FadeMs $Channels
        $inputs = $mediaOptions + @('-i',$job.path,'-map','0:a:0')
        if ($MatchLevels) {
            $job.level = Get-VoiceGain $inputs $filter $lineTarget $PeakDb
            $filter += ",volume=$($job.level.gainDb)dB"
        }
        $null = Invoke-VoiceRender ($inputs + @('-af',$filter,'-c:a','pcm_f32le','-f','f32le',$part))
        $clip = [IO.File]::OpenRead($part)
        try {
            if ($clip.Length -ne $frameBytes * $count) { throw "Unexpected decoded length for '$($job.id)'." }
            $lane.stream.Position = $job.start * $frameBytes
            $clip.CopyTo($lane.stream)
            $lane.end = $job.end
        } finally { $clip.Dispose() }
        Remove-Item -LiteralPath $part
    }
    $inputs = @()
    $labels = ''
    for ($i = 0; $i -lt $lanes.Count; $i++) {
        $lane = $lanes[$i]
        if (!$i) { $lane.stream.SetLength($maxSample * $frameBytes) }
        $lane.stream.Dispose()
        $inputs += @('-f','f32le','-ar',"$sampleRate",'-ac',"$Channels",'-i',$lane.file)
        $labels += "[$i`:a:0]"
    }
    $mix = $labels + "amix=inputs=$($lanes.Count):duration=longest:normalize=0"
    $level = Get-VoiceGain $inputs $mix $goal $PeakDb
    $mix += ",volume=$($level.gainDb)dB"
    $null = Invoke-VoiceRender ($inputs + @('-filter_complex',$mix,'-c:a','pcm_s24le','-ar',"$sampleRate",$temp))
    $measured = Get-ClipLength $temp
    if ([math]::Abs($measured - ($maxSample / [double]$sampleRate)) -gt 0.001) { throw 'Mix length does not match the timeline.' }
    [IO.File]::Move($temp, $target, $false)
} finally {
    foreach ($lane in $lanes) {
        $lane.stream.Dispose()
        if (Test-Path -LiteralPath $lane.file -PathType Leaf) { Remove-Item -LiteralPath $lane.file }
    }
    foreach ($staged in $part,$temp) {
        if (Test-Path -LiteralPath $staged -PathType Leaf) { Remove-Item -LiteralPath $staged }
    }
}
$report = [pscustomobject]@{
    audio = $target; duration = $measured; sampleRate = $sampleRate; channels = $Channels
    timelineHash = $timelineHash
    audioHash = if ($ReportFile) { (Get-FileHash -LiteralPath $target -Algorithm SHA256).Hash }
    clips = $jobs.Count; lanes = $lanes.Count; targetLufs = $goal; level = $level
    missingTimingIds = $doc.summary.missingTimingIds
    lines = @(foreach ($job in $jobs) {
        [ordered]@{
            id = $job.id; startSample = $job.start; endSample = $job.end; playbackRate = $job.rate; level = $job.level
            audioHash = $job.audioHash; timingsHash = $job.timingsHash
        }
    })
}
if ($ReportFile) { Write-ProjectJson $ReportFile $report }
$report

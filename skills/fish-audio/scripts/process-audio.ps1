#Requires -Version 7.3
<#
.SYNOPSIS
Create a separate 48 kHz WAV and, when available, a matching clip-relative timing JSON.
#>
[CmdletBinding()]
param(
    [Parameter(Mandatory)][string]$Audio, [Parameter(Mandatory)][string]$OutFile,
    [string]$Timings, [switch]$TrimSilence, [ValidateRange(0,5000)][int]$KeepSilenceMs = 80,
    [ValidateRange(0,2000)][double]$FadeMs = 0, [ValidateRange(0.5,2)][double]$PlaybackRate = 1,
    [ValidateRange(-40,-5)][double]$TargetLufs, [ValidateRange(-12,0)][double]$PeakDb = -1.5,
    [ValidateSet(1,2)][int]$Channels = 1
)
$ErrorActionPreference = 'Stop'
. "$PSScriptRoot/render.ps1"
$target = Get-NewWavPath $OutFile
$file = (Get-Item -LiteralPath $Audio).FullName
if (!$Timings) {
    $sidecar = [IO.Path]::ChangeExtension($file,'.json')
    if (Test-Path -LiteralPath $sidecar -PathType Leaf) { $Timings = $sidecar }
}
if ($Timings -and !(Test-Path -LiteralPath $Timings -PathType Leaf)) { throw 'Supplied timing file not found.' }
$newTimings = [IO.Path]::ChangeExtension($target,'.json')
if (Test-Path -LiteralPath $newTimings) { throw 'Choose a WAV basename without an existing timing JSON.' }
$review = & "$PSScriptRoot/check-audio.ps1" -Audio $file -Timings $Timings
$row = $review.lines[0]
if (!$row.measured -or $row.errors.Count) { throw "Check the source and timing data. $($row.errors -join ' ') $($row.warnings -join ' ')" }
if ($row.peakDbfs -le -50 -and ($TrimSilence -or $PSBoundParameters.ContainsKey('TargetLufs'))) {
    throw 'Recording stays below the silence threshold. Inspect it before trimming or amplifying.'
}
$start = 0.0
$stop = [double]$row.duration
if ($TrimSilence) {
    $keep = $KeepSilenceMs / 1000.0
    $start = [math]::Max(0.0, $row.leadingSilence - $keep)
    $stop -= [math]::Max(0.0, $row.trailingSilence - $keep)
}
if ($Timings) {
    $doc = Read-ProjectJson $Timings
    foreach ($segment in $doc.segments) {
        if ($segment.end -gt $row.duration + 0.001) { throw 'Alignment exceeds decoded samples. Check that audio and timings match.' }
        if ($segment.text.Trim()) {
            $start = [math]::Min($start,[double]$segment.start)
            $stop = [math]::Max($stop,[double]$segment.end)
        }
    }
}
$left = Get-Samples $start
$right = Get-Samples ([math]::Min($stop,[double]$row.duration))
$samples = [long][math]::Round(($right - $left) / $PlaybackRate,[MidpointRounding]::AwayFromZero)
$duration = $samples / [double]$sampleRate
$filter = Get-VoiceFilter $PlaybackRate $samples $FadeMs $Channels $left $right
$inputs = $mediaOptions + @('-i',$file,'-map','0:a:0')
$goal = if ($PSBoundParameters.ContainsKey('TargetLufs')) { $TargetLufs }
$level = Get-VoiceGain $inputs $filter $goal $PeakDb
$filter += ",volume=$($level.gainDb)dB"
if ($Timings) {
    foreach ($seg in $doc.segments) {
        foreach ($key in 'start','end') {
            $adjusted = ([double]$seg[$key] - $left / [double]$sampleRate) / $PlaybackRate
            $seg[$key] = [math]::Round([math]::Clamp($adjusted,0.0,$duration),7)
        }
    }
    $doc.duration = $duration
}
$temp = Join-Path ([IO.Path]::GetDirectoryName($target)) ('.' + [guid]::NewGuid().ToString('N') + '.wav')
try {
    $null = Invoke-VoiceRender ($inputs + @('-af',$filter,'-map_metadata','-1','-c:a','pcm_s24le',$temp))
    [IO.File]::Move($temp, $target, $false)
} finally {
    if (Test-Path -LiteralPath $temp -PathType Leaf) { Remove-Item -LiteralPath $temp }
}
if ($Timings) { Write-ProjectJson $newTimings $doc }
[pscustomobject]@{
    audio = $target; timings = ($Timings ? $newTimings : $null)
    duration = $duration; sourceDuration = $row.duration; sampleRate = $sampleRate; channels = $Channels
    removedStart = $left / [double]$sampleRate; removedEnd = [math]::Max(0.0, ($row.duration - $right / [double]$sampleRate))
    appliedPlaybackRate = $PlaybackRate; playbackRate = 1; level = $level; warnings = $row.warnings
}

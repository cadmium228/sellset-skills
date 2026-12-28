#Requires -Version 7.3
<#
.SYNOPSIS
Join verified cached assets and a CLI batch manifest without making any TTS requests.
#>
[CmdletBinding()]
param([Parameter(Mandatory)][string]$PlanDir)
$ErrorActionPreference = 'Stop'
. "$PSScriptRoot/project.ps1"

function Test-SegmentTime($Value) {
    $Value -is [ValueType] -and $Value -isnot [bool] -and [double]::IsFinite($Value) -and $Value -ge 0
}

function Get-TimingIssue($Item, $Expected) {
    if (!$Item.timings -or !(Test-Path -LiteralPath $Item.timings -PathType Leaf)) { return 'timings-missing' }
    try {
        $file = Get-Item -LiteralPath $Item.timings
        if ($file.FullName -ne $Expected) { return 'timings-path-mismatch' }
        $doc = Read-ProjectJson $file.FullName
        if ($doc.segments -isnot [array] -or !$doc.segments.Count -or $doc.segments.Count -ne $Item.segmentCount) {
            return 'timings-count-mismatch'
        }
        if ($null -ne $doc.duration -and !(Test-SegmentTime $doc.duration)) { return 'timings-invalid-duration' }
        $last = 0
        $hasText = $false
        foreach ($segment in $doc.segments) {
            if (!(Test-SegmentTime $segment.start) -or !(Test-SegmentTime $segment.end) -or
                $segment.start -lt $last -or $segment.end -lt $segment.start -or $segment.text -isnot [string]) {
                return 'timings-invalid-segment'
            }
            if ($segment.text.Trim()) { $hasText = $true }
            $last = $segment.start
        }
        if (!$hasText) { return 'timings-no-text' }
    } catch { return 'timings-unreadable' }
}

$root = (Get-Item -LiteralPath $PlanDir).FullName
$target = Join-Path $root 'project.json'
if (Test-Path -LiteralPath $target) { throw 'project.json already exists. Keep each revision in its own directory.' }
$plan = Read-ProjectJson (Join-Path $root 'plan.json')
if ($plan.schema -cne 'fish-plan-v1' -or $plan.lines -isnot [array] -or !$plan.lines.Count) {
    throw 'Expected a plan from validate-batch.ps1.'
}
$fresh = @{}
$failedId = $null
$uncertain = [Collections.Generic.HashSet[string]]::new([StringComparer]::OrdinalIgnoreCase)
foreach ($id in $plan.uncertainIds) { $null = $uncertain.Add($id) }
$dir = Join-Path $root 'clips'
$pending = @($plan.lines | Where-Object { !$_.audio })
if ($pending.Count -ne $plan.requests) { throw 'Invalid plan counts.' }
if ($plan.requests) {
    $requestFile = Join-Path $root 'request.json'
    if ((Get-FileHash -LiteralPath $requestFile -Algorithm SHA256).Hash -cne $plan.requestHash) {
        throw 'The request changed after preparation. Inspect the original plan and outputs.'
    }
    $manifest = Join-Path $dir 'manifest.json'
    if (!(Test-Path -LiteralPath $manifest -PathType Leaf)) {
        throw 'No CLI manifest. Inspect stderr, partial results and saved files before any retry.'
    }
    $result = Read-ProjectJson $manifest
    $failedId = $result.failedId
    if ($failedId -and $result.completed -eq 0 -and $null -eq $result.lines) { $result.lines = @() }
    if ($result.dryRun -or $result.requests -ne $pending.Count -or $result.lines -isnot [array] -or
        $result.completed -ne $result.lines.Count -or $result.format -cne $plan.format -or
        $result.completed -gt $pending.Count -or
        ($failedId -and $failedId -cne $pending[$result.completed].id) -or
        (!$failedId -and ($result.incomplete -or $result.completed -ne $pending.Count))) {
        throw 'This CLI manifest is incomplete or belongs to a different batch. Inspect it manually.'
    }
    for ($i = 0; $i -lt $result.completed; $i++) {
        $item = $result.lines[$i]
        $wanted = $pending[$i]
        if ($item.id -cne $wanted.id -or $item.role -cne $wanted.role -or $item.model -cne $plan.model -or
            $item.format -cne $plan.format -or $item.voiceIds.Count -ne 1 -or $item.voiceIds[0] -cne $wanted.voiceId) {
            throw "Model, cast or line mismatch for '$($wanted.id)'. Inspect the CLI manifest."
        }
        $fresh[$wanted.id] = $item
    }
    if ($failedId) { $null = $uncertain.Add($failedId) }
}

$lines = [Collections.Generic.List[object]]::new()
$missing = [Collections.Generic.List[string]]::new()
$audioOnly = [Collections.Generic.List[object]]::new()
$reused = 0
foreach ($row in $plan.lines) {
    $id = $row.id
    $reason = $null
    if ($row.audio) {
        Assert-CachedAudio $row
        if (Test-CachedFile $row timings) { $reused++ }
        else { $reason = 'cached-timings-missing-or-changed' }
    } elseif ($fresh.ContainsKey($id)) {
        $item = $fresh[$id]
        $file = Get-Item -LiteralPath $item.audio
        if ($file -isnot [IO.FileInfo] -or $file.FullName -ne (Join-Path $dir "$id.$($plan.format)") -or
            !$file.Length -or $file.Length -ne $item.bytes) { throw "Unexpected or empty audio for '$id'." }
        $row.audio = $file.FullName
        $row.audioHash = (Get-FileHash -LiteralPath $file.FullName -Algorithm SHA256).Hash
        $expected = Join-Path $dir "$id.json"
        $reason = Get-TimingIssue $item $expected
        if (!$reason) {
            $row.timings = $expected
            $row.timingsHash = (Get-FileHash -LiteralPath $expected -Algorithm SHA256).Hash
        }
    } else {
        $missing.Add($id)
        if ($id -ceq $failedId) {
            $path = Join-Path $dir "$id.$($plan.format)"
            if ((Test-Path -LiteralPath $path -PathType Leaf) -and (Get-Item -LiteralPath $path).Length) {
                $audioOnly.Add([ordered]@{ id = $id; audio = $path; reason = 'failed-line-unverified' })
            }
        }
        continue
    }
    if ($reason) {
        $audioOnly.Add([ordered]@{ id = $id; audio = $row.audio; reason = $reason })
        $missing.Add($id)
        $null = $uncertain.Add($id)
        continue
    }
    $null = $uncertain.Remove($id)
    $null = $row.Remove('audioOnlyReason')
    $lines.Add($row)
}
$project = [ordered]@{
    schema = 'fish-project-v1'; model = $plan.model; format = $plan.format
    completed = $lines.Count; reused = $reused; failedId = $failedId
    missingIds = $missing; uncertainIds = @($uncertain); audioOnly = $audioOnly; lines = $lines
}
Write-ProjectJson $target $project
if ($missing.Count) {
    Write-Warning 'Partial project. Inspect missingIds, audioOnly and uncertainIds. Do not retry automatically.'
}
[pscustomobject]@{
    project = $target; completed = $lines.Count; reused = $reused
    failedId = $failedId; missingIds = @($missing); uncertainIds = @($uncertain); audioOnly = @($audioOnly)
}

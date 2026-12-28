#Requires -Version 7.3
<#
.SYNOPSIS
Check a prepared batch locally. Only -Execute can send pending lines, once per plan.
#>
[CmdletBinding()]
param(
    [Parameter(Mandatory)][string]$PlanDir,
    [string]$Cli, [switch]$Execute,
    [ValidatePattern('\A(?:[0-9]+(?:\.[0-9]+)?(?:ns|us|µs|ms|s|m|h))+\z')][string]$Timeout = '10m',
    [switch]$Srt, [switch]$Vtt
)
$ErrorActionPreference = 'Stop'
. "$PSScriptRoot/project.ps1"
$root = (Get-Item -LiteralPath $PlanDir).FullName
$plan = Read-ProjectJson (Join-Path $root 'plan.json')
if ($plan.schema -cne 'fish-plan-v1' -or $plan.lines -isnot [array] -or !$plan.lines.Count -or
    $plan.model -isnot [string] -or !$plan.castHash) {
    throw 'Expected a plan from the current validate-batch.ps1. Inspect earlier attempts before preparing a new plan.'
}
$null = Get-FreeModelVersion $plan.model
$castFile = Join-Path $root 'cast.json'
if ((Get-FileHash -LiteralPath $castFile -Algorithm SHA256).Hash -cne $plan.castHash) {
    throw 'The cast changed after preparation. Review the assignment and prepare a new plan.'
}
$cast = Read-ProjectJson $castFile
$pending = @($plan.lines | Where-Object { !$_.audio })
if ($cast -isnot [Collections.IDictionary] -or $pending.Count -ne $plan.requests -or
    $pending.Count -ne $plan.pendingReasons.Count) { throw 'Invalid cast or pending line count.' }
foreach ($row in $plan.lines) {
    if ($row.role -isnot [string] -or $row.voiceId -isnot [string] -or $row.voiceId -cne $cast[$row.role]) {
        throw "Unexpected cast for '$($row.id)'. Check the plan before rendering."
    }
    if ($row.audio) {
        Assert-CachedAudio $row
        if (!$row.audioOnlyReason -and !(Test-CachedFile $row timings)) {
            throw "Timing data changed for '$($row.id)'. Inspect the cache before sending any requests."
        }
    }
}
$summary = Get-BatchSummary $root $plan $cast
if (!$pending.Count) {
    if ($Execute) { & "$PSScriptRoot/collect-batch.ps1" -PlanDir $root }
    else { $summary }
    return
}

# Keep the checked request open without write/delete sharing through the CLI read.
$stream = [IO.File]::Open($summary.requestFile, 'Open', 'Read', 'Read')
try {
    if ((Get-FileHash -InputStream $stream -Algorithm SHA256).Hash -cne $plan.requestHash) {
        throw 'The request changed after preparation. Review it and prepare a new plan.'
    }
    $request = Read-ProjectJson $summary.requestFile
    if ($request.model -isnot [string] -or $request.model -cne $plan.model -or $request.format -cne $plan.format -or
        $request.lines -isnot [array] -or $request.lines.Count -ne $pending.Count -or
        $request.cast -isnot [Collections.IDictionary] -or $request.cast.psbase.Count -ne $cast.psbase.Count) {
        throw 'Request model, format, cast or count differs from the reviewed plan.'
    }
    foreach ($role in $cast.psbase.Keys) {
        if ($request.cast[$role] -isnot [string] -or $request.cast[$role] -cne $cast[$role]) {
            throw "Unexpected voice for '$role'. Check the request and cast."
        }
    }
    for ($i = 0; $i -lt $pending.Count; $i++) {
        $row = $pending[$i]
        $line = $request.lines[$i]
        if ($row.model -cne $plan.model -or $row.id -cne $line.id -or $row.role -cne $line.role -or
            $row.id -cne $plan.pendingReasons[$i].id -or ($plan.Contains('onlyIds') -and $row.id -cnotin $plan.onlyIds) -or
            $row.fingerprint -cne (Get-RequestFingerprint $plan.model $plan.format $row.voiceId $line)) {
            throw "Request differs from the reviewed plan at '$($row.id)'."
        }
    }
    if (!$Execute) { return $summary }
    $stderr = Join-Path $root 'batch.stderr.log'
    if ($summary.started -or (Test-Path -LiteralPath $summary.outDir) -or (Test-Path -LiteralPath $stderr) -or
        (Test-Path -LiteralPath (Join-Path $root 'project.json'))) {
        throw 'This plan has already been started or collected. Inspect saved files and use collect-batch.ps1. Never resend this plan.'
    }
    if (!$Cli) {
        $Cli = Join-Path $PSScriptRoot '../bin/fish-audio.exe'
        if (!(Test-Path -LiteralPath $Cli -PathType Leaf)) {
            $Cli = (Get-Command fish-audio -CommandType Application -ErrorAction Stop | Select-Object -First 1).Source
        }
    }
    $options = @('batch', '--input', $summary.requestFile, '--out-dir', $summary.outDir, '--timeout', $Timeout)
    if ($Srt) { $options += '--srt' }
    if ($Vtt) { $options += '--vtt' }
    # CreateNew is atomic. Leave the marker in place even after a timeout or crash.
    Write-ProjectJson (Join-Path $root 'attempt.json') ([ordered]@{
        startedUtc = [DateTimeOffset]::UtcNow.ToString('o')
        model = $plan.model; requestHash = $plan.requestHash; pendingIds = $summary.pendingIds
    })
    $PSNativeCommandUseErrorActionPreference = $false
    $null = & $Cli @options 2>> $stderr
    if ($LASTEXITCODE -ne 0) {
        throw "Batch failed (exit $LASTEXITCODE). Inspect '$stderr' and clips/manifest.json. Collect partial results offline. Do not retry automatically."
    }
} finally {
    $stream.Dispose()
}
& "$PSScriptRoot/collect-batch.ps1" -PlanDir $root

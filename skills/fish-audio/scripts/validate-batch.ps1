#Requires -Version 7.3
<#
.SYNOPSIS
Prepare only the lines needing synthesis. Invokes the CLI only with batch --dry-run.
#>
[CmdletBinding()]
param(
    [Parameter(Mandatory)][string]$ScriptFile,
    [string]$ModelId,
    [Parameter(Mandatory)][string]$PlanDir,
    [string]$Voices, [string[]]$PinnedVoiceId = @(),
    [string]$CastFile, [string]$Previous, [string[]]$RefreshId = @(),
    [switch]$KeepPreviousModelTakes, [string[]]$OnlyIds,
    [string]$Cli, [switch]$ReuseOnly
)
$ErrorActionPreference = 'Stop'
. "$PSScriptRoot/speech.ps1"
$last = $null
if ($Previous) {
    $last = Read-ProjectJson $Previous
    if ($last.schema -cne 'fish-project-v1' -or $last.lines -isnot [array]) {
        throw 'Use project.json from collect-batch.ps1 for -Previous.'
    }
}
if ($ReuseOnly) {
    if (!$Previous -or $RefreshId.Count -or $ModelId) {
        throw 'Use -ReuseOnly with -Previous and omit -ModelId and -RefreshId.'
    }
    $ModelId = $last.model
    $KeepPreviousModelTakes = $true
} elseif (!$ModelId) {
    throw 'Supply -ModelId for a generation plan, or -ReuseOnly with -Previous for a local revision.'
}
$null = Get-FreeModelVersion $ModelId
$root = $ExecutionContext.SessionState.Path.GetUnresolvedProviderPathFromPSPath($PlanDir)
if (Test-Path -LiteralPath $root) { throw 'Choose a new plan directory.' }
$clips = Join-Path $root 'clips'
$scriptData = Read-ProjectJson $ScriptFile
if ($scriptData -isnot [Collections.IDictionary] -or $scriptData.lines -isnot [array] -or !$scriptData.lines.Count) {
    throw 'Expected an object with a nonempty lines array.'
}
foreach ($field in $scriptData.psbase.Keys) {
    if ($field -cnotin 'model','format','cast','lines') { throw "Unknown project field '$field'." }
}
if ($scriptData.Contains('model') -and $scriptData.model -cne $ModelId) {
    throw 'Script model differs from the selected free model. Reconcile it before preparing requests.'
}
$format = $scriptData.format ?? ($ReuseOnly ? $last.format : 'wav')
if ($format -isnot [string] -or $format -cnotin 'wav','mp3','opus','pcm') { throw 'Invalid audio format.' }
$cast = $scriptData.cast
if ($CastFile) {
    if ($scriptData.Contains('cast')) { throw 'Use either the script cast or -CastFile, not both.' }
    $cast = Read-ProjectJson $CastFile
}
if ($cast -isnot [Collections.IDictionary] -or !$cast.psbase.Count) { throw 'Supply a role-to-ID cast object.' }
foreach ($role in $cast.psbase.Keys) {
    $voice = $cast[$role]
    if (!$role.Trim() -or $voice -isnot [string] -or !$voice.Trim() -or $voice -cne $voice.Trim()) {
        throw 'Each cast role needs a nonempty voice ID without surrounding spaces.'
    }
}
$available = [Collections.Generic.HashSet[string]]::new([StringComparer]::Ordinal)
$unready = [Collections.Generic.HashSet[string]]::new([StringComparer]::Ordinal)
if ($Voices) {
    $catalog = Read-ProjectJson $Voices
    if ($catalog -isnot [array]) { throw 'Expected a JSON array of voices from find-voices.ps1.' }
    foreach ($entry in $catalog) {
        if ($entry.id -isnot [string] -or !$entry.id.Trim()) { throw 'Invalid catalog voice.' }
        if ($entry.state -ceq 'trained') { $null = $available.Add($entry.id) }
        elseif (![string]::IsNullOrWhiteSpace($entry.state)) { $null = $unready.Add($entry.id) }
    }
}
$old = @{}
$uncertain = [Collections.Generic.HashSet[string]]::new([StringComparer]::OrdinalIgnoreCase)
if ($Previous) {
    foreach ($clip in $last.lines) {
        if ($clip.id -isnot [string] -or !$clip.id.Trim() -or $old.ContainsKey($clip.id)) {
            throw "Invalid or duplicate line ID '$($clip.id)' in -Previous."
        }
        $old[$clip.id] = $clip
    }
    foreach ($id in (@($last.uncertainIds) + @($last.failedId))) {
        if ($id) { $null = $uncertain.Add($id) }
    }
}
$seen = @{}
$rows = [Collections.Generic.List[object]]::new()
$pending = [Collections.Generic.List[object]]::new()
$pendingReasons = [Collections.Generic.List[object]]::new()
$reused = 0
$unverified = [Collections.Generic.HashSet[string]]::new([StringComparer]::Ordinal)
foreach ($line in $scriptData.lines) {
    if ($line -isnot [Collections.IDictionary]) { throw 'Each line must be an object.' }
    $id = $line.id
    if ($id -isnot [string] -or $id -notmatch '\A[\p{L}\p{N}_-]{1,96}\z' -or
        $id -match '^(manifest|con|prn|aux|nul|com[1-9¹²³]|lpt[1-9¹²³])$' -or $seen.ContainsKey($id)) {
        throw "Invalid, reserved or duplicate line ID '$id'."
    }
    $seen[$id] = $true
    if ($line.role -isnot [string] -or !$cast.Contains($line.role)) { throw "$id has no matching role in cast." }
    if ($line.text -isnot [string] -or !$line.text.Trim() -or $line.text.Contains('<|speaker:')) {
        throw "$id needs single-speaker text."
    }
    $voice = $cast[$line.role]
    $request = [ordered]@{}
    $row = [ordered]@{ id = $id; role = $line.role; voiceId = $voice }
    foreach ($field in $line.psbase.Keys) {
        if ($field -cin 'start','end','playbackRate','speed') {
            $value = $line[$field]
            if ($value -isnot [ValueType] -or $value -is [bool] -or ![double]::IsFinite($value)) {
                throw "$id needs a finite number for $field."
            }
        }
        if ($field -cin 'id','role','text','speed','instructions','start') { $request[$field] = $line[$field] }
        elseif ($field -cnotin 'end','playbackRate','displayText','allowOverlap') { throw "$id has unknown field '$field'." }
        if ($field -cin 'start','end','playbackRate','displayText','allowOverlap') { $row[$field] = $line[$field] }
    }
    if (($line.Contains('instructions') -and $line.instructions -isnot [string]) -or
        ($line.Contains('displayText') -and ($line.displayText -isnot [string] -or !$line.displayText.Trim())) -or
        ($line.Contains('allowOverlap') -and $line.allowOverlap -isnot [bool]) -or
        ($line.Contains('speed') -and ($line.speed -lt 0.5 -or $line.speed -gt 2)) -or
        ($line.Contains('start') -and $line.start -lt 0) -or
        ($line.Contains('end') -and $line.end -le ($line.start ?? 0)) -or
        ($line.Contains('playbackRate') -and $line.playbackRate -le 0)) { throw "Invalid delivery or edit settings for '$id'." }
    $prior = $old[$id]
    if ($uncertain.Contains($id) -and $id -cnotin $RefreshId) {
        throw "Inspect the incomplete or uncertain request '$id'. A deliberate retry requires -RefreshId."
    }
    $row.model = $ModelId
    $row.fingerprint = Get-RequestFingerprint $ModelId $format $voice $line
    $row.speed = [double]($line.speed ?? 1)
    $row.wordCount = Get-SpeechWordCount $line.text
    $row.textHash = Get-StringHash $line.text
    $row.instructionsHash = Get-StringHash ([string]$line.instructions).Trim()
    $candidate = $row.fingerprint
    $priorModel = $prior.model ?? $last.model
    if ($prior -and $KeepPreviousModelTakes) {
        $candidate = Get-RequestFingerprint $priorModel $format $voice $line
    }
    if ($prior -and $prior.fingerprint -ceq $candidate -and $id -cnotin $RefreshId) {
        Assert-CachedAudio $prior
        if (Test-CachedFile $prior timings) { $reused++ }
        elseif ($ReuseOnly) { throw "Missing or changed timings for '$id'. Restore the cached pair for -ReuseOnly." }
        else {
            $row.audioOnlyReason = 'cached-timings-missing-or-changed'
            $null = $uncertain.Add($id)
        }
        $row.model = $priorModel
        $row.fingerprint = $candidate
        foreach ($key in 'audio','timings','audioHash','timingsHash') { $row[$key] = $prior[$key] }
    } else {
        $reasons = @(
            if ($id -cin $RefreshId) { 'explicit-refresh' }
            if (!$prior) {
                if ($uncertain.Contains($id)) { 'uncertain-retry' }
                else { 'no-previous-take' }
            } else {
                if ($priorModel -cne $ModelId) { 'model-changed' }
                if ($last.format -cne $format) { 'format-changed' }
                if ($prior.voiceId -cne $voice) { 'voice-changed' }
                if ($prior.textHash -and $prior.instructionsHash -and $null -ne $prior.speed) {
                    if ($prior.textHash -cne $row.textHash) { 'text-changed' }
                    if ($prior.speed -ne $row.speed) { 'speed-changed' }
                    if ($prior.instructionsHash -cne $row.instructionsHash) { 'instructions-changed' }
                } elseif ($prior.fingerprint -cne (Get-RequestFingerprint $priorModel $last.format $prior.voiceId $line)) {
                    # Older projects kept a combined fingerprint only.
                    'text-speed-or-instructions-changed'
                }
            }
        )
        if (!$reasons.Count) { $reasons = @('fingerprint-changed') }
        if ($ReuseOnly) {
            throw "Cannot reuse '$id' ($($reasons -join ', ')). No requests prepared. Check the script against the saved take."
        }
        if ($PSBoundParameters.ContainsKey('OnlyIds') -and $id -cnotin $OnlyIds) {
            throw "Unexpected request '$id' ($($reasons -join ', ')) outside -OnlyIds. Review the edit and model before proceeding."
        }
        $pendingReasons.Add([ordered]@{ id = $id; reasons = $reasons })
        if ($unready.Contains($voice)) { throw "Voice for '$($line.role)' is not ready." }
        if (!$available.Contains($voice)) {
            if ($voice -cnotin $PinnedVoiceId) { throw "No ready catalog match for '$($line.role)'. Expand the search or check the supplied ID." }
            $null = $unverified.Add($voice)
        }
        $pending.Add($request)
    }
    $rows.Add($row)
}
foreach ($id in $RefreshId) { if ($id -cnotin $seen.psbase.Keys) { throw "Unknown -RefreshId '$id'. Check case." } }
foreach ($id in $OnlyIds) { if ($id -cnotin $seen.psbase.Keys) { throw "Unknown -OnlyIds '$id'." } }
if ($unverified.Count) { Write-Warning 'At least one pinned ID could not be verified against a catalog. See unverifiedIds.' }

$plan = [ordered]@{
    schema = 'fish-plan-v1'; model = $ModelId; format = $format; lines = $rows
    requests = $pending.Count; reused = $reused; pendingReasons = $pendingReasons
    textCharacters = 0; unverifiedIds = @($unverified); uncertainIds = @($uncertain)
}
if ($PSBoundParameters.ContainsKey('OnlyIds')) { $plan.onlyIds = @($OnlyIds) }
if ($Previous) {
    $plan.revision = Compare-ProjectLineIds $last $rows
    if ($plan.revision.omittedIds.Count) {
        Write-Warning "This edit omits $($plan.revision.omittedIds.Count) previous line(s). Review revision.omittedIds. For a retake keep the full script and limit new requests with -OnlyIds."
    }
    if ($plan.revision.orderChanged) {
        Write-Warning 'The order of retained lines changed. Check the script order and any fixed start times.'
    }
}
if ($pending.Count -and !$Cli) {
    $Cli = Join-Path $PSScriptRoot '../bin/fish-audio.exe'
    if (!(Test-Path -LiteralPath $Cli -PathType Leaf)) {
        $Cli = (Get-Command fish-audio -CommandType Application -ErrorAction Stop | Select-Object -First 1).Source
    }
}
$null = New-Item -Path $root -ItemType Directory
$castFilePath = Join-Path $root 'cast.json'
Write-ProjectJson $castFilePath $cast
$plan.castHash = (Get-FileHash -LiteralPath $castFilePath -Algorithm SHA256).Hash
if ($pending.Count) {
    $requestFile = Join-Path $root 'request.json'
    Write-ProjectJson $requestFile ([ordered]@{ model = $ModelId; format = $format; cast = $cast; lines = $pending })
    $plan.requestHash = (Get-FileHash -LiteralPath $requestFile -Algorithm SHA256).Hash
    $raw = & $Cli batch --input $requestFile --out-dir $clips --dry-run
    if ($LASTEXITCODE -ne 0) { throw "CLI rejected the batch. No synthesis attempted. Exit $LASTEXITCODE." }
    $summary = $raw | ConvertFrom-Json
    if (!$summary.dryRun -or $summary.requests -ne $pending.Count -or $summary.format -cne $format -or
        $null -eq $summary.textCharacters -or $summary.textCharacters -lt 0) { throw 'Unexpected dry-run response.' }
    $plan.textCharacters = $summary.textCharacters
}
Write-ProjectJson (Join-Path $root 'plan.json') $plan
Get-BatchSummary $root $plan $cast

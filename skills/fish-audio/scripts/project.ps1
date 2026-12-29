# Shared local operations. No service calls.
function Get-FreeModelVersion([string]$ModelId) {
    if ($ModelId -cnotmatch '\As([0-9]+(?:\.[0-9]+){0,3})(?:-pro)?-free\z') {
        throw "Unknown free model naming scheme ($ModelId). Check model versions before synthesis."
    }
    $parts = $Matches[1].Split('.') + @('0', '0', '0')
    [version]($parts[0..3] -join '.')
}

function Read-ProjectJson([string]$Path) {
    $options = @{ AsHashtable = $true }
    if ($PSVersionTable.PSVersion -ge [version]'7.5') { $options.DateKind = 'String' }
    ConvertFrom-Json -InputObject (Get-Content -LiteralPath $Path -Encoding utf8 -Raw) @options -NoEnumerate
}

function Write-ProjectJson([string]$Path, $Value) {
    $json = ConvertTo-Json -Depth 30 -InputObject $Value
    $absolute = $ExecutionContext.SessionState.Path.GetUnresolvedProviderPathFromPSPath($Path)
    $stream = [IO.File]::Open($absolute, 'CreateNew', 'Write', 'None')
    try {
        $bytes = [Text.Encoding]::UTF8.GetBytes($json + "`n")
        $stream.Write($bytes, 0, $bytes.Length)
    } finally { $stream.Dispose() }
}

function Get-StringHash([string]$Value) {
    [Convert]::ToHexString([Security.Cryptography.SHA256]::HashData([Text.Encoding]::UTF8.GetBytes($Value)))
}

function Get-RequestFingerprint($Model, $Format, $VoiceId, $Line) {
    # Editorial metadata can change without changing any audio.
    $payload = ConvertTo-Json -Compress -InputObject @(
        'fish-batch-v1', $Model, $Format, $VoiceId, $Line.text,
        [double]($Line.speed ?? 1), ([string]$Line.instructions).Trim()
    )
    Get-StringHash $payload
}

function Test-CachedFile($Clip, [string]$Kind) {
    $path = $Clip[$Kind]
    $path -and [IO.Path]::IsPathFullyQualified($path) -and
        (Test-Path -LiteralPath $path -PathType Leaf) -and
        (Get-FileHash -LiteralPath $path -Algorithm SHA256).Hash -ceq $Clip[$Kind + 'Hash']
}

function Assert-CachedAudio($Clip) {
    if (!(Test-CachedFile $Clip audio)) {
        throw "Missing or changed audio for '$($Clip.id)'. Restore it or explicitly request a new take before using -RefreshId."
    }
}

# A truncated manifest may have lost the final line(s) without a failedId.
# Project revisions count all collected lines. A CLI manifest counts its requests.
function Get-ManifestCountIssue($Manifest) {
    $count = $Manifest.lines.Count
    if ($null -ne $Manifest.completed -and $Manifest.completed -ne $count) {
        return "Manifest declares $($Manifest.completed) completed lines but contains $count."
    }
    if ($Manifest.schema -cne 'fish-project-v1' -and $null -ne $Manifest.requests -and
        !$Manifest.failedId -and !$Manifest.partial -and !$Manifest.incomplete -and !$Manifest.dryRun -and
        $Manifest.requests -ne $count) {
        return "Manifest declares $($Manifest.requests) requests but contains $count completed lines."
    }
}

function Compare-ProjectLineIds($Previous, $Rows) {
    # Partial projects store missing IDs separately, without their original positions.
    # Compare the relative order of retained takes only. Insertions are not moves.
    $positions = @{}
    $previousMissing = @($Previous.missingIds | Where-Object { $_ })
    $before = @(
        foreach ($clip in $Previous.lines) {
            $positions[$clip.id] = $positions.psbase.Count
            $clip.id
        }
        foreach ($id in $previousMissing) {
            if (!$positions.ContainsKey($id)) {
                $positions[$id] = $null
                $id
            }
        }
    )
    $current = @{}
    $lastPosition = -1
    $orderChanged = $false
    $added = @(
        foreach ($row in $Rows) {
            $id = $row.id
            $current[$id] = $true
            if (!$positions.ContainsKey($id)) { $id }
            elseif ($null -ne $positions[$id]) {
                if ($positions[$id] -lt $lastPosition) { $orderChanged = $true }
                $lastPosition = $positions[$id]
            }
        }
    )
    [ordered]@{
        addedIds = $added
        omittedIds = @($before | Where-Object { !$current.ContainsKey($_) })
        orderChanged = $orderChanged
        previousMissingIds = $previousMissing
    }
}

function Get-BatchSummary([string]$Root, $Plan, $Cast) {
    $requestFile = if ($Plan.requests) { Join-Path $Root 'request.json' }
    [pscustomobject]@{
        planDir = $Root; model = $Plan.model; cast = $Cast; requests = $Plan.requests
        totalLines = $Plan.lines.Count
        revision = if ($Plan.revision) { [pscustomobject]$Plan.revision }
        audioOnlyIds = @($Plan.lines | Where-Object { $_.audioOnlyReason } | ForEach-Object { $_.id })
        textCharacters = $Plan.textCharacters; reused = $Plan.reused
        reusedIds = @($Plan.lines | Where-Object { $_.audio -and !$_.audioOnlyReason } | ForEach-Object { $_.id })
        pendingIds = @($Plan.lines | Where-Object { !$_.audio } | ForEach-Object { $_.id })
        pendingReasons = @($Plan.pendingReasons | ForEach-Object { [pscustomobject]$_ })
        unverifiedIds = $Plan.unverifiedIds
        uncertainIds = $Plan.uncertainIds; requestFile = $requestFile; outDir = Join-Path $Root 'clips'
        started = Test-Path -LiteralPath (Join-Path $Root 'attempt.json')
    }
}

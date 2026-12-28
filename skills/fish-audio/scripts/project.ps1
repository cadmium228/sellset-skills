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

function Get-BatchSummary([string]$Root, $Plan, $Cast) {
    $requestFile = if ($Plan.requests) { Join-Path $Root 'request.json' }
    [pscustomobject]@{
        planDir = $Root; model = $Plan.model; cast = $Cast; requests = $Plan.requests
        textCharacters = $Plan.textCharacters; reused = $Plan.reused
        reusedIds = @($Plan.lines | Where-Object { $_.audio -and !$_.audioOnlyReason } | ForEach-Object { $_.id })
        pendingIds = @($Plan.lines | Where-Object { !$_.audio } | ForEach-Object { $_.id })
        pendingReasons = @($Plan.pendingReasons | ForEach-Object { [pscustomobject]$_ })
        unverifiedIds = $Plan.unverifiedIds
        uncertainIds = $Plan.uncertainIds; requestFile = $requestFile; outDir = Join-Path $Root 'clips'
        started = Test-Path -LiteralPath (Join-Path $Root 'attempt.json')
    }
}

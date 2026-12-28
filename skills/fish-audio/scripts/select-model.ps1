#requires -Version 7.0
[CmdletBinding(DefaultParameterSetName = 'Live')]
param(
    [Parameter(ParameterSetName = 'Live')][ValidateNotNullOrEmpty()][string]$Cli,
    [Parameter(Mandatory, ParameterSetName = 'Offline')][string]$Catalog
)
$ErrorActionPreference = 'Stop'
. "$PSScriptRoot/project.ps1"

if ($PSCmdlet.ParameterSetName -eq 'Offline') {
    $raw = Get-Content -LiteralPath $Catalog -Raw -Encoding utf8
} else {
    if (!$Cli) {
        $Cli = Join-Path $PSScriptRoot '../bin/fish-audio.exe'
        if (!(Test-Path -LiteralPath $Cli -PathType Leaf)) {
            $Cli = (Get-Command fish-audio -CommandType Application -ErrorAction Stop | Select-Object -First 1).Source
        }
    }
    $previous = [Console]::OutputEncoding
    try {
        [Console]::OutputEncoding = [Text.UTF8Encoding]::new($false)
        $raw = & $Cli models | Out-String
        if ($LASTEXITCODE -ne 0) { throw "Fish Audio model lookup failed (exit $LASTEXITCODE)." }
    } finally {
        [Console]::OutputEncoding = $previous
    }
}

$result = ConvertFrom-Json -InputObject $raw -NoEnumerate
if ($result.items -isnot [array] -or $result -is [array]) { throw 'Expected a models response with an items array.' }

# Compare numeric components. A suffix or list position does not establish recency.
$models = foreach ($entry in $result.items) {
    $id = $entry.id
    if ($id -isnot [string] -or !$id.Trim() -or $id -cne $id.Trim()) { throw 'Invalid ID in model catalog.' }
    if ($id -notlike '*-free') { continue }
    [pscustomobject]@{ id = $id; version = Get-FreeModelVersion $id }
}
if (!$models) { throw 'No free TTS model found. Do not use the API default.' }
$latest = ($models | Sort-Object version -Descending | Select-Object -First 1).version
$choices = @($models | Where-Object version -EQ $latest | Select-Object -ExpandProperty id -Unique)
if ($choices.Count -ne 1) { throw "Ambiguous newest free model: $($choices -join ', ')." }
$choices[0]

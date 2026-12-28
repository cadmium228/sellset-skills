#requires -Version 7.0
[CmdletBinding(DefaultParameterSetName = 'Live')]
param(
    [Parameter(Mandatory)][ValidateNotNullOrEmpty()][ValidatePattern('\S')][string[]]$Language,
    [ValidateSet('public', 'mine', 'liked')][string]$Scope = 'public',
    [ValidateRange(1, 2147483647)][int]$Pages = 2,
    [ValidateRange(1, 2147483647)][int]$StartPage = 1,
    [Alias('Profile')][ValidatePattern('\S')][string]$ProfileId,
    [ValidateSet('official', 'professional', 'safe')][string[]]$Source,
    [ValidatePattern('\S')][string[]]$Tag,
    [ValidatePattern('\S')][string]$Query,
    [switch]$IncludeUnverified,
    [Parameter(ParameterSetName = 'Live')][ValidateNotNullOrEmpty()][string]$Cli,
    [Parameter(Mandatory, ParameterSetName = 'Offline')][string]$Catalog
)
$ErrorActionPreference = 'Stop'
if ($ProfileId -and $Scope -ne 'liked') { throw '-Profile requires -Scope liked.' }
if ($Scope -eq 'mine' -and $Source -contains 'official') { throw 'A personal catalog cannot filter on official voices.' }

function Get-VoiceUsage($Voice) {
    [long]$value = 0
    if ([long]::TryParse([string]$Voice.taskCount, [ref]$value) -and $value -ge 0) { return $value }
    return -1 # Sort missing counts below known zero. Keep the original fields for inspection.
}

$offline = $PSCmdlet.ParameterSetName -eq 'Offline'
if ($offline) {
    # Replay previously filtered CLI pages, in order, without making any requests.
    $saved = @(Get-Content -LiteralPath $Catalog -Raw -Encoding utf8 | ConvertFrom-Json)
} else {
    if (!$Cli) {
        $Cli = Join-Path $PSScriptRoot '../bin/fish-audio.exe'
        if (!(Test-Path -LiteralPath $Cli -PathType Leaf)) {
            $Cli = (Get-Command fish-audio -CommandType Application -ErrorAction Stop | Select-Object -First 1).Source
        }
    }
    $options = @('voices', '--scope', $Scope.ToLowerInvariant(), '--limit', '50', '--ready=true')
    foreach ($lang in $Language) { $options += @('--language', $lang) }
    foreach ($kind in $Source) { $options += @('--source', $kind.ToLowerInvariant()) }
    foreach ($label in $Tag) { $options += @('--tag', $label) }
    if ($ProfileId) { $options += @('--profile', $ProfileId) }
    if ($Query) { $options += @('--query', $Query) }
}

$byId = [Collections.Generic.Dictionary[string,object]]::new([StringComparer]::Ordinal)
$previous = [Console]::OutputEncoding
try {
    if (!$offline) { [Console]::OutputEncoding = [Text.UTF8Encoding]::new($false) }
    for ($i = 0; $i -lt $Pages; $i++) {
        $number = $StartPage + $i
        if ($offline) {
            $page = $saved[$i]
        } else {
            $raw = & $Cli @options --page $number | Out-String
            if ($LASTEXITCODE -ne 0) { throw "Voice search failed on page $number (exit $LASTEXITCODE)." }
            $page = ConvertFrom-Json -InputObject $raw -NoEnumerate
        }
        if ($page.items -isnot [array] -or $page.hasMore -isnot [bool] -or
            ($null -ne $page.page -and $page.page -ne $number)) {
            throw "Expected a Fish Audio voices response for page $number with items and hasMore."
        }
        foreach ($voice in $page.items) {
            if ($voice.id -isnot [string] -or !$voice.id.Trim() -or $voice.id -cne $voice.id.Trim()) { continue }
            if ($null -ne $voice.state -and $voice.state -isnot [string]) { continue }
            $trained = $voice.state -ceq 'trained'
            if (!$trained -and (!$IncludeUnverified -or ![string]::IsNullOrWhiteSpace($voice.state))) { continue }
            $old = $byId[$voice.id]
            $oldTrained = $old.state -ceq 'trained'
            if (!$old -or ($trained -and !$oldTrained) -or
                ($trained -eq $oldTrained -and (Get-VoiceUsage $voice) -gt (Get-VoiceUsage $old))) {
                $byId[$voice.id] = $voice
            }
        }
        Write-Verbose "Page $number, unique candidates $($byId.Count), hasMore $($page.hasMore)"
        if (!$page.hasMore) { break }
    }
} finally {
    if (!$offline) { [Console]::OutputEncoding = $previous }
}
$byId.Values | Sort-Object -Property @{ Expression = { $_.state -ceq 'trained' }; Descending = $true },
    @{ Expression = { Get-VoiceUsage $_ }; Descending = $true }, id

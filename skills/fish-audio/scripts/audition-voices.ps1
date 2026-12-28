#requires -Version 7.3
[CmdletBinding(DefaultParameterSetName = 'Compare')]
param(
    [Parameter(Mandatory, ParameterSetName = 'Compare')][string]$Catalog,
    [Parameter(Mandatory, ParameterSetName = 'Compare')][ValidateCount(1,12)][string[]]$VoiceId,
    [Parameter(Mandatory, ParameterSetName = 'Compare')][ValidatePattern('^\S+$')][string]$Language,
    [Parameter(Mandatory, ParameterSetName = 'Compare')][string]$OutDir,
    [Parameter(ParameterSetName = 'Compare')][string]$CacheDir,
    [Parameter(ParameterSetName = 'Compare')][switch]$Public,
    [Parameter(ParameterSetName = 'Compare')][hashtable]$SampleIndex = @{},
    [Parameter(ParameterSetName = 'Compare')][hashtable]$LocalPreviews,
    [Parameter(Mandatory, ParameterSetName = 'Save')][string]$Report,
    [Parameter(Mandatory, ParameterSetName = 'Save')][ValidateCount(1,12)][string[]]$FavoriteId,
    [Parameter(Mandatory, ParameterSetName = 'Save')][string]$FavoritesFile,
    [Parameter(ParameterSetName = 'Save')][hashtable]$Evidence = @{}
)
$ErrorActionPreference = 'Stop'
. (Join-Path $PSScriptRoot 'project.ps1')

function Resolve-LocalPath([string]$Path) {
    $full = $ExecutionContext.SessionState.Path.GetUnresolvedProviderPathFromPSPath($Path)
    if ($full -match '^[\\/]{2}' -or ![IO.Path]::IsPathFullyQualified($full)) { throw 'Use a local filesystem path.' }
    $full
}

function Assert-Selection([string[]]$Ids, [hashtable]$Mapping) {
    $seen = [Collections.Generic.HashSet[string]]::new([StringComparer]::OrdinalIgnoreCase)
    foreach ($id in $Ids) {
        if ($id -notmatch '\A[^\s\p{Cc}]{1,256}\z' -or !$seen.Add($id)) { throw 'Use distinct, exact voice IDs.' }
    }
    foreach ($key in $Mapping.Keys) {
        if ($key -cnotin $Ids) { throw 'Use exact selected voice IDs as mapping keys.' }
    }
}

if ($PSCmdlet.ParameterSetName -eq 'Save') {
    Assert-Selection $FavoriteId $Evidence
    $doc = Read-ProjectJson (Resolve-LocalPath $Report)
    if ($doc.schema -cne 'fish-audition-v1') { throw 'Expected an audition report.' }
    $favorites = foreach ($id in $FavoriteId) {
        $match = @($doc.voices | Where-Object { $_.id -ceq $id -and $_.status -ceq 'ok' })
        if ($match.Count -ne 1) { throw "No successful preview for $id in this report." }
        [ordered]@{ id = $id; language = $doc.language; sampleIndex = $match[0].sampleIndex
            audioHash = $match[0].audioHash; evidence = [string]$Evidence[$id] }
    }
    $file = Resolve-LocalPath $FavoritesFile
    Write-ProjectJson $file ([ordered]@{ schema = 'fish-favorites-v1'; voices = @($favorites) })
    return [pscustomobject]@{ favorites = $file; ids = $FavoriteId }
}

$local = $PSBoundParameters.ContainsKey('LocalPreviews')
if ($local -and ($Public -or $SampleIndex.Count)) { throw 'Local previews cannot use -Public or -SampleIndex.' }
Assert-Selection $VoiceId $SampleIndex
if ($local) { Assert-Selection $VoiceId $LocalPreviews }
$catalogRows = Read-ProjectJson (Resolve-LocalPath $Catalog)
if ($catalogRows -isnot [array]) { throw 'Expected an array of voices from find-voices.ps1.' }
$ffmpeg = (Get-Command ffmpeg -CommandType Application -ErrorAction Stop | Select-Object -First 1).Source
$root = Resolve-LocalPath $OutDir
$cache = if ($CacheDir) { Resolve-LocalPath $CacheDir } else { Join-Path (Split-Path $root -Parent) '.fish-previews' }
if (Test-Path -LiteralPath $root) { throw 'Choose a new audition directory.' }
$null = [IO.Directory]::CreateDirectory($root)
$null = [IO.Directory]::CreateDirectory($cache)
$limit = 12MB

function Get-PreviewBytes([uri]$Uri) {
    $handler = [Net.Http.HttpClientHandler]::new()
    $handler.AllowAutoRedirect = $false
    $handler.UseCookies = $false
    $handler.UseProxy = $false
    $client = [Net.Http.HttpClient]::new($handler)
    $client.MaxResponseContentBufferSize = $limit
    $client.Timeout = [TimeSpan]::FromSeconds(20)
    try {
        try { $response = $client.GetAsync($Uri).GetAwaiter().GetResult() }
        catch { throw 'Preview request failed, timed out or exceeded 12 MiB.' }
        try {
            if ([int]$response.StatusCode -ne 200) { throw "Preview returned HTTP $([int]$response.StatusCode). Redirects are disabled." }
            return ,$response.Content.ReadAsByteArrayAsync().GetAwaiter().GetResult()
        } finally { $response.Dispose() }
    } finally { $client.Dispose() }
}

function Invoke-PreviewFFmpeg([string]$File, [string]$Filter, [string[]]$OutputArgs) {
    $info = [Diagnostics.ProcessStartInfo]::new($ffmpeg)
    $info.UseShellExecute = $false
    $info.CreateNoWindow = $true
    $info.RedirectStandardError = $true
    $null = $info.Environment.Remove('FISH_AUDIO_API_KEY')
    $arguments = @('-nostdin','-hide_banner','-nostats','-n','-max_alloc','67108864','-threads','1',
        '-filter_threads','1','-protocol_whitelist','file','-format_whitelist','wav,ogg,mp3,flac,aac,mov,matroska,aiff',
        '-t','30','-i',$File,'-map','0:a:0','-vn','-sn','-dn','-map_metadata','-1','-t','30',
        '-af',"aformat=channel_layouts=mono,atrim=duration=30,$Filter") + $OutputArgs
    foreach ($arg in $arguments) { $info.ArgumentList.Add($arg) }
    $proc = [Diagnostics.Process]::Start($info)
    try {
        $log = $proc.StandardError.ReadToEndAsync()
        if (!$proc.WaitForExit(20000)) { $proc.Kill($true); $proc.WaitForExit(); throw 'FFmpeg timed out.' }
        if ($proc.ExitCode) { throw 'FFmpeg failed. Check the preview format and file integrity.' }
        $log.GetAwaiter().GetResult()
    } finally { $proc.Dispose() }
}

# Measure first. Apply one constant gain so listening tests preserve dynamics and noise.
function Convert-Preview([string]$File, [string]$Destination) {
    $log = Invoke-PreviewFFmpeg $File 'loudnorm=I=-18:TP=-2:LRA=11:print_format=json' @('-f','null','-')
    $measurements = [regex]::Matches($log, '\{\s*"input_i"[^{}]*\}')
    if (!$measurements.Count) { throw 'No loudness measurements.' }
    $stats = ConvertFrom-Json -InputObject $measurements[-1].Value
    if ($stats.input_i -notmatch '^-?\d+(\.\d+)?$' -or $stats.input_tp -notmatch '^-?\d+(\.\d+)?$') {
        throw 'The preview is silent or too short for loudness matching.'
    }
    $gain = [math]::Min(-18.0 - [double]$stats.input_i, -2.0 - [double]$stats.input_tp)
    $db = $gain.ToString('F2', [cultureinfo]::InvariantCulture)
    $null = Invoke-PreviewFFmpeg $File "volume=$($db)dB" @('-ar','48000','-ac','1','-c:a','pcm_s16le','-f','wav',$Destination)
    [ordered]@{ inputLUFS = [double]$stats.input_i; gainDB = [double]$db; estimatedLUFS = [math]::Round([double]$stats.input_i + $gain, 2) }
}

$number = 0
$rows = foreach ($id in $VoiceId) {
    $number++
    $name = '{0:D2}.wav' -f $number
    $dest = Join-Path $root $name
    $temp = Join-Path $root ([IO.Path]::GetRandomFileName())
    $row = [ordered]@{ id = $id; status = 'error'; sampleIndex = $null; cached = $false
        evidence = [ordered]@{ sampleLanguage = 'unverified'; listening = 'unverified' } }
    try {
        $found = @($catalogRows | Where-Object { $_.id -is [string] -and $_.id -ceq $id })
        if ($found.Count -ne 1) { throw 'Voice ID is missing or duplicated in the catalog.' }
        $voice = $found[0]
        if ($voice.state -isnot [string] -or $voice.state -cne 'trained') { throw 'Voice is not confirmed trained.' }
        if ($voice.languages -isnot [array] -or $Language -notin $voice.languages) { throw 'Requested language is not listed for this voice.' }
        $row.evidence.catalogLanguage = $Language
        [long]$count = 0
        if ([long]::TryParse([string]$voice.taskCount, [ref]$count) -and $count -ge 0) { $row.evidence.taskCount = $count }
        $row.source = if ($local) { 'local' } else { 'public' }
        if ($local) {
            if ($LocalPreviews[$id] -isnot [string]) { throw 'Supply a local preview for this ID.' }
            $file = Get-Item -LiteralPath (Resolve-LocalPath $LocalPreviews[$id])
            if ($file.PSIsContainer -or $file.LinkType -or !$file.Length -or $file.Length -gt $limit) { throw 'Use a regular local audio file up to 12 MiB.' }
            $source = (Get-FileHash -LiteralPath $file.FullName -Algorithm SHA256).Hash
        } else {
            $index = $SampleIndex[$id] ?? 0
            if ($index -isnot [int] -or $index -lt 0 -or $voice.samples -isnot [array] -or $index -ge $voice.samples.Count) { throw 'Missing sample. Check the zero-based index.' }
            $row.sampleIndex = $index
            $source = $voice.samples[$index].audioUrl
            [uri]$uri = $null
            if ($source -isnot [string] -or $source.Length -gt 4096 -or $source -match '[\s\\#]' -or
                ![uri]::TryCreate($source, [UriKind]::Absolute, [ref]$uri) -or $uri.Scheme -ne 'https' -or
                $uri.UserInfo -or $uri.Port -ne 443 -or $uri.IdnHost -notin 'public-platform.r2.fish.audio','platform.r2.fish.audio') {
                throw 'Unsupported preview URL. Use an explicit local preview.'
            }
        }
        $key = [Convert]::ToHexString([Security.Cryptography.SHA256]::HashData([Text.Encoding]::UTF8.GetBytes("audition-v1|$source")))
        $wave = Join-Path $cache "$key.wav"
        $meta = Join-Path $cache "$key.json"
        if (Test-Path -LiteralPath $meta) {
            $entry = Read-ProjectJson $meta
            $hit = Get-Item -LiteralPath $wave
            if ($hit.LinkType -or $hit.Length -gt 3MB -or (Get-FileHash -LiteralPath $wave).Hash -cne $entry.hash) {
                throw 'Damaged cache. Use a new cache directory.'
            }
            $row.cached = $true
            [IO.File]::Copy($wave, $dest)
        } else {
            if ($local) { [IO.File]::Copy($file.FullName, $temp) }
            elseif ($Public) { [IO.File]::WriteAllBytes($temp, (Get-PreviewBytes $uri)) }
            else { throw 'Cache miss. Use -Public for public previews or -LocalPreviews for local files.' }
            $levels = Convert-Preview $temp $dest
            $entry = [ordered]@{ hash = (Get-FileHash -LiteralPath $dest).Hash; levels = $levels }
            [IO.File]::Copy($dest, $wave)
            Write-ProjectJson $meta $entry
        }
        $row.audio = $dest
        $row.audioHash = $entry.hash
        $row.evidence.levels = $entry.levels
        $row.status = 'ok'
    } catch {
        $row.error = $_.Exception.Message
    } finally {
        if ([IO.File]::Exists($temp)) { [IO.File]::Delete($temp) }
    }
    [pscustomobject]$row
}
$ready = @($rows | Where-Object status -EQ 'ok')
$status = if (!$ready.Count) { 'error' } elseif ($ready.Count -ne $VoiceId.Count) { 'partial' } else { 'ok' }
$playlist = $null
if ($ready.Count) {
    $playlist = Join-Path $root 'compare.m3u8'
    $names = @($ready | ForEach-Object { [IO.Path]::GetFileName($_.audio) })
    [IO.File]::WriteAllLines($playlist, [string[]]$names)
}
$result = [ordered]@{ schema = 'fish-audition-v1'; status = $status; language = $Language
    report = Join-Path $root 'audition.json'; playlist = $playlist; voices = @($rows) }
Write-ProjectJson $result.report $result
[pscustomobject]$result

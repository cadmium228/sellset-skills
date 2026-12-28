# Detect a replaced take even if it has exactly the same running time.
function Get-ClipHash([string]$Path, $Expected, [string]$Id) {
    $actual = (Get-FileHash -LiteralPath $Path -Algorithm SHA256).Hash
    if ($null -ne $Expected -and ($Expected -isnot [string] -or $actual -ne $Expected)) {
        throw "File changed for '$Id': $Path. Restore it or review the replacement and build a fresh edit manifest."
    }
    $actual
}

# Read the same stream/container duration for estimation, placement and final rendering.
function Get-ClipLength([string]$Audio) {
    $file = Get-Item -LiteralPath $Audio
    if ($file -isnot [IO.FileInfo] -or !$file.Length) { throw "Missing or empty audio file: $Audio" }
    if ($file.Extension -eq '.pcm') { throw 'Convert raw PCM to WAV with known sample parameters before measuring.' }
    $probe = (Get-Command ffprobe -CommandType Application -ErrorAction Stop | Select-Object -First 1).Source
    $raw = & $probe -v error -protocol_whitelist file -format_whitelist 'wav,ogg,mp3,flac,mov,matroska,aiff' -select_streams a:0 -show_entries 'stream=index,duration:format=duration' -of json -i $file.FullName 2>$null
    if ($LASTEXITCODE -ne 0) { throw "ffprobe failed: $Audio" }
    $info = $raw | ConvertFrom-Json
    if (!$info.streams.Count) { throw "No audio stream: $Audio" }
    foreach ($candidate in @($info.streams[0].duration, $info.format.duration)) {
        if ($candidate -match '^\d+(\.\d+)?$' -and [double]$candidate -gt 0) { return [double]$candidate }
    }
    throw "No measurable audio duration: $Audio"
}

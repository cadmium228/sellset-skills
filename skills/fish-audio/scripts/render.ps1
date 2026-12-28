# Local speech rendering. Only paths go to FFmpeg inputs. Filters are assembled from validated numbers.
. "$PSScriptRoot/project.ps1"
$PSNativeCommandUseErrorActionPreference = $false
$renderer = (Get-Command ffmpeg -CommandType Application -ErrorAction Stop | Select-Object -First 1).Source
$mediaOptions = @('-protocol_whitelist','file','-format_whitelist','wav,ogg,mp3,flac,mov,matroska,aiff')
$sampleRate = 48000

function Get-NewWavPath([string]$Path) {
    $full = $ExecutionContext.SessionState.Path.GetUnresolvedProviderPathFromPSPath($Path)
    if ([IO.Path]::GetExtension($full) -ne '.wav' -or (Test-Path -LiteralPath $full) -or
        !(Test-Path -LiteralPath ([IO.Path]::GetDirectoryName($full)) -PathType Container)) {
        throw 'Choose a new .wav in an existing directory.'
    }
    $full
}
function Invoke-VoiceRender([string[]]$Options) {
    $log = (& $renderer -hide_banner -nostdin -nostats -xerror -n @Options 2>&1) -join "`n"
    if ($LASTEXITCODE -ne 0) { throw "FFmpeg failed ($LASTEXITCODE). $(($log -split "\r?\n" | Select-Object -Last 5) -join ' ')" }
    $log
}
function Get-Samples([double]$Seconds) {
    [long][math]::Round($Seconds * $sampleRate, [MidpointRounding]::AwayFromZero)
}
function Get-VoiceFilter([double]$Rate, [long]$Samples, [double]$Fade, [int]$Channels, [long]$StartSample = 0, [long]$StopSample = 0) {
    if ($Samples -lt 1 -or ![double]::IsFinite($Rate) -or $Rate -lt 0.5 -or $Rate -gt 2) {
        throw 'Use a nonempty window and a speech playback rate between 0.5 and 2.'
    }
    $layout = ($Channels -eq 2 ? 'stereo' : 'mono')
    $filters = @("aformat=sample_fmts=fltp:sample_rates=$sampleRate`:channel_layouts=$layout")
    if ($StopSample -gt 0) { $filters += "atrim=start_sample=$StartSample`:end_sample=$StopSample" }
    $filters += "asetpts=N/SR/TB"
    if ($Rate -ne 1) { $filters += "apad=pad_dur=0.1,atempo=$Rate" }
    # Bound encoder/atempo rounding to the exact editing window in samples.
    $filters += "apad=whole_len=$Samples,atrim=end_sample=$Samples"
    if ($Fade -gt 0) {
        $n = [long][math]::Min([double](Get-Samples ($Fade / 1000)),[math]::Floor($Samples / 2))
        if ($n -gt 0) { $filters += "afade=t=in:ss=0:ns=$n,afade=t=out:ss=$($Samples - $n):ns=$n" }
    }
    $filters -join ','
}
function Get-VoiceGain([string[]]$Inputs, [string]$Filter, $Target, [double]$Ceiling) {
    # Use loudnorm only for measurement. Constant gain preserves within-line dynamics and sample positions.
    $analysis = $Filter + ',astats=measure_perchannel=none:measure_overall=RMS_level,loudnorm=print_format=json'
    $filterMode = $Filter.StartsWith('[') ? '-filter_complex' : '-af'
    $log = Invoke-VoiceRender ($Inputs + @($filterMode,$analysis,'-f','null','-'))
    $json = [regex]::Match($log,'(?s)\{\s*"input_i"\s*:[^{}]*\}')
    if (!$json.Success) { throw 'FFmpeg did not return loudness statistics.' }
    $stats = $json.Value | ConvertFrom-Json
    if ($stats.input_tp -eq '-inf') { throw 'No audible signal. Inspect the original recording.' }
    $peak = [double]$stats.input_tp
    $metric = 'peak'
    $goal = 0.0
    $level = $null
    if ($null -ne $Target) {
        if ($stats.input_i -ne '-inf' -and [double]$stats.input_i -gt -70) {
            $level = [double]$stats.input_i
            $metric = 'LUFS'
        } elseif ($log -match 'RMS level dB:\s*(-?[0-9.]+)') {
            $level = [double]$Matches[1]
            $metric = 'RMS estimate'
        } else { throw 'Could not measure the clip. Review it without normalization.' }
        $goal = [double]$Target - $level
    }
    $gain = [math]::Min([math]::Min(18.0, $goal), ($Ceiling - $peak))
    [pscustomobject]@{
        metric = $metric; inputLevel = $level; truePeakDb = $peak; gainDb = [math]::Round($gain,3)
        limited = ($gain -lt $goal - 0.01)
    }
}

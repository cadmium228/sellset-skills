#Requires -Version 7.3
<#
.SYNOPSIS
List installed Windows SAPI voices or record plain UTF-8 narration locally.
#>
[CmdletBinding(DefaultParameterSetName='List')]
param(
    [Parameter(ParameterSetName='List')][switch]$List,
    [Parameter(Mandatory, ParameterSetName='Record')][string]$TextFile,
    [Parameter(Mandatory, ParameterSetName='Record')][string]$Voice,
    [Parameter(Mandatory, ParameterSetName='Record')][string]$OutFile,
    [Parameter(ParameterSetName='Record')][ValidateRange(-10,10)][int]$Rate = 0
)
$ErrorActionPreference = 'Stop'
if (!$IsWindows) { throw 'Use a local speech engine available on this computer. SAPI requires Windows.' }
Add-Type -AssemblyName System.Speech
if ($PSCmdlet.ParameterSetName -eq 'List') {
    $speaker = [System.Speech.Synthesis.SpeechSynthesizer]::new()
    try {
        foreach ($item in $speaker.GetInstalledVoices()) {
            if ($item.Enabled) {
                $info = $item.VoiceInfo
                [pscustomobject]@{ Name = $info.Name; Language = $info.Culture.Name }
            }
        }
    } finally { $speaker.Dispose() }
    return
}
$source = (Get-Item -LiteralPath $TextFile).FullName
$text = [IO.File]::ReadAllText($source, [Text.UTF8Encoding]::new($false, $true))
if ([string]::IsNullOrWhiteSpace($text) -or $text.Contains([char]0)) {
    throw 'Provide nonempty plain speech text without NUL characters.'
}
$target = $ExecutionContext.SessionState.Path.GetUnresolvedProviderPathFromPSPath($OutFile)
$parent = [IO.Path]::GetDirectoryName($target)
if ([IO.Path]::GetExtension($target) -ne '.wav' -or (Test-Path -LiteralPath $target) -or
    !(Test-Path -LiteralPath $parent -PathType Container)) {
    throw 'Choose a new WAV file in an existing folder.'
}

$temp = Join-Path $parent ([guid]::NewGuid().ToString('N') + '.wav')
$stream = [IO.File]::Open($temp, [IO.FileMode]::CreateNew, [IO.FileAccess]::ReadWrite)
try {
    try {
        $speaker = [System.Speech.Synthesis.SpeechSynthesizer]::new()
        try {
            $speaker.SelectVoice($Voice)
            if ($speaker.Voice.Name -ne $Voice) { throw 'Choose an exact voice name returned by -List.' }
            $speaker.Rate = $Rate
            $speaker.SetOutputToWaveStream($stream)
            $speaker.Speak($text)
            $speaker.SetOutputToNull()
        } finally { $speaker.Dispose() }
    } finally {
        $stream.Dispose()
    }
    if ((Get-Item -LiteralPath $temp).Length -le 44) { throw 'The local voice returned an empty recording.' }
    [IO.File]::Move($temp, $target)
    [pscustomobject]@{ Audio = $target; Voice = $Voice; Rate = $Rate }
} finally {
    if (Test-Path -LiteralPath $temp -PathType Leaf) { Remove-Item -LiteralPath $temp }
}

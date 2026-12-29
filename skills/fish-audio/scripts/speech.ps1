# Shared settings for local preparation and estimation. WPM are editable planning priors.
. "$PSScriptRoot/project.ps1"

function Get-SpeechProfile([string]$Name) {
    $profiles = @{
        neutral     = @(135, '')
        ad          = @(150, 'Посоветуй продукт знакомому. Подчеркни пользу, цену назови отчётливо.')
        shorts      = @(165, 'Начни с одной короткой мысли на одном дыхании. Затем дай слушателю уловить главное.')
        documentary = @(130, 'Рассказывай спокойно и с интересом. Чуть замедлись перед выводом.')
        audiobook   = @(125, 'Сохраняй нить рассказа. Отделяй смысловые повороты естественными паузами.')
        game        = @(145, 'Реагируй на происходящее в сцене. Обращайся прямо к собеседнику.')
        tutorial    = @(130, 'Объясняй один шаг за раз. Отделяй действие от результата короткой паузой.')
    }
    if (!$profiles.ContainsKey($Name)) { throw "Unknown profile '$Name'. Choose $($profiles.Keys -join ', ')." }
    [pscustomobject]@{ name = $Name; wpm = $profiles[$Name][0]; direction = $profiles[$Name][1] }
}

function Assert-SpeechSettings($Line) {
    foreach ($key in 'speed','playbackRate','start','end') {
        if (!$Line.Contains($key)) { continue }
        $n = $Line[$key]
        if ($n -isnot [ValueType] -or $n -is [bool] -or ![double]::IsFinite($n) -or $n -lt 0 -or
            ($key -eq 'speed' -and ($n -lt 0.5 -or $n -gt 2)) -or ($key -eq 'playbackRate' -and $n -le 0)) {
            throw "Invalid $key for '$($Line.id)'."
        }
    }
    # In PowerShell [bool]'false' is true. Reject it before it can hide a cut conflict.
    if (($Line.Contains('allowOverlap') -and $Line.allowOverlap -isnot [bool]) -or
        ($Line.Contains('end') -and $Line.end -le ($Line.start ?? 0)) -or
        ($Line.Contains('instructions') -and $Line.instructions -isnot [string]) -or
        ($Line.Contains('displayText') -and ($Line.displayText -isnot [string] -or !$Line.displayText.Trim()))) {
        throw "Invalid delivery or edit settings for '$($Line.id)'."
    }
}

function Read-SpeechScript([string]$Path) {
    $data = Read-ProjectJson $Path
    if ($data -isnot [Collections.IDictionary] -or $data.lines -isnot [array] -or !$data.lines.Count) {
        throw 'Expected a script object with a nonempty lines array.'
    }
    if (!$data.Contains('cast')) { $data.cast = [ordered]@{} }
    if ($data.cast -isnot [Collections.IDictionary]) { throw 'Expected a cast object.' }
    $ids = @{}
    foreach ($line in $data.lines) {
        if ($line -isnot [Collections.IDictionary] -or $line.id -isnot [string] -or !$line.id.Trim() -or
            $ids.ContainsKey($line.id) -or $line.role -isnot [string] -or !$line.role.Trim() -or
            $line.text -isnot [string] -or !$line.text.Trim()) { throw 'Each line needs a unique ID, role and spoken text.' }
        $ids[$line.id] = $true
        Assert-SpeechSettings $line
    }
    $data
}

# Version 1 had no marker and split words at combining marks. This is local estimate metadata.
$speechWordCountVersion = 2
function Get-SpeechWordCount([string]$Text) {
    # A combining stress mark inside a word (за́мок) is not a word boundary.
    [regex]::Matches($Text, "[\p{L}\p{N}][\p{L}\p{M}\p{N}]*(?:[-'’\u2010\u2011][\p{L}\p{N}][\p{L}\p{M}\p{N}]*)*").Count
}

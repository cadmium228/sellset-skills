#Requires -Version 7.3
<#
.SYNOPSIS
Prepare a new, editable script locally. Only approved fixed dictionary entries may change speech.
#>
[CmdletBinding()]
param(
    [Parameter(Mandatory)][string]$ScriptFile,
    [Parameter(Mandatory)][string]$OutFile,
    [string]$Characters, [string]$Dictionary, [string]$SaveCharacters, [string]$ReportFile,
    [string]$Language = 'ru', [string]$Profile = 'neutral',
    [switch]$ApplyDictionary, [switch]$Literal
)
$ErrorActionPreference = 'Stop'
. "$PSScriptRoot/speech.ps1"
if ($Literal -and $ApplyDictionary) { throw 'Literal mode preserves text. Omit -ApplyDictionary.' }
$preset = Get-SpeechProfile $Profile
$scriptData = Read-SpeechScript $ScriptFile
$folder = Split-Path -Parent (Get-Item -LiteralPath $ScriptFile).FullName
if (!$Characters -and (Test-Path -LiteralPath "$folder/characters.json" -PathType Leaf)) { $Characters = "$folder/characters.json" }
if (!$Dictionary -and (Test-Path -LiteralPath "$folder/pronunciation.json" -PathType Leaf)) { $Dictionary = "$folder/pronunciation.json" }
$paths = @{}
foreach ($path in $OutFile,$SaveCharacters,$ReportFile) {
    if (!$path) { continue }
    $full = $ExecutionContext.SessionState.Path.GetUnresolvedProviderPathFromPSPath($path)
    if ([IO.Path]::GetExtension($full) -ne '.json' -or $paths.ContainsKey($full) -or (Test-Path -LiteralPath $full)) {
        throw "Choose distinct, new JSON paths. Check '$full'."
    }
    $paths[$full] = $true
}
$memory = if ($Characters) { Read-ProjectJson $Characters } else { [ordered]@{ roles = [ordered]@{} } }
if ($memory.roles -isnot [Collections.IDictionary]) { throw 'characters.json needs a roles object.' }
$lexicon = if ($Dictionary) { Read-ProjectJson $Dictionary } else { @{} }
if ($lexicon -isnot [Collections.IDictionary] -or ($Dictionary -and !$lexicon.Contains('fixed') -and !$lexicon.Contains('review'))) {
    throw 'pronunciation.json needs fixed and/or review objects.'
}
$changes = [Collections.Generic.List[object]]::new()
$issues = [Collections.Generic.List[object]]::new()
$rules = [Collections.Generic.Dictionary[string,object]]::new([StringComparer]::Ordinal)
function Add-SpeechIssue($Id, $Kind, $Token, $Note) {
    $issues.Add([ordered]@{ id = $Id; kind = $Kind; token = $Token; note = $Note })
}
function Add-LexiconTerms($Terms, $Map) {
    if ($null -eq $Terms) { return }
    if ($Terms -isnot [Collections.IDictionary]) { throw 'Each pronunciation list must be an object.' }
    foreach ($key in $Terms.psbase.Keys) {
        $reading = $Terms[$key]
        if (!$key.Trim() -or $key -cne $key.Trim() -or $reading -isnot [string] -or !$reading.Trim() -or
            $reading -match '[\r\n\[\]]|<\|speaker:') { throw "Check plain-text pronunciation for '$key'." }
        $Map[$key] = $reading
    }
}
function Get-RoleRules($RoleData) {
    $fixed = [Collections.Generic.Dictionary[string,string]]::new([StringComparer]::Ordinal)
    $review = [Collections.Generic.Dictionary[string,string]]::new([StringComparer]::Ordinal)
    Add-LexiconTerms $lexicon.fixed $fixed
    Add-LexiconTerms $RoleData.pronunciation $fixed
    Add-LexiconTerms $lexicon.review $review
    $keys = @((@($fixed.Keys) + @($review.Keys)) | Sort-Object -Property Length -Descending)
    $pattern = if ($keys.Count) {
        $alts = ($keys | ForEach-Object { [regex]::Escape($_) }) -join '|'
        [regex]::new('(?<![\p{L}\p{M}\p{N}_])(?:' + $alts + ')(?![\p{L}\p{M}\p{N}_])')
    }
    [pscustomobject]@{ fixed = $fixed; review = $review; pattern = $pattern }
}
$flags = [ordered]@{
    date = '(?<!\d)(?:[0-3]?\d[./-][01]?\d[./-]\d{2,4}|\d{4}-[01]\d-[0-3]\d)(?!\d)'
    number = '\d+(?:[ ,.\u00a0\u202f]\d+)*(?:\s?(?:[%₽€$]|км/ч|кг|мл|см|шт\.?))?'
    abbreviation = '(?<!\p{L})(?:[А-ЯЁA-Z]{2,}|(?:[А-ЯЁа-яё]\.){2,})(?!\p{L})'
    homograph = '(?i)\b(?:замок|мука|атлас|плачу|стоит|дороги|уже|белки|стрелки|потом|передохнуть)\b'
    possibleYo = '(?i)\b(?:все|ее|еще|идет|берет|ведет|ждет|узнает|счет|съемка|ребенок|пойдет|осел|елка|веселый|самолет|ежик)\b'
    markup = '\[[^\]]+\]|<\|[^>]*>|<[^>]+>'
}
foreach ($line in $scriptData.lines) {
    $role = $line.role
    if (!$memory.roles.Contains($role)) { $memory.roles[$role] = [ordered]@{} }
    $person = $memory.roles[$role]
    if ($person -isnot [Collections.IDictionary]) { throw "Expected a profile object for '$role'." }
    $voice = $scriptData.cast[$role]
    if ($voice -and $person.voiceId -and $voice -cne $person.voiceId) {
        throw "Conflicting voice IDs for '$role'. Reconcile the cast and character memory before use."
    }
    if (!$voice) { $voice = $person.voiceId }
    if ($voice) {
        if ($voice -isnot [string] -or !$voice.Trim() -or $voice.Trim() -cne $voice) { throw "Invalid voice ID for '$role'." }
        $scriptData.cast[$role] = $voice
        $person.voiceId = $voice
    } else { Add-SpeechIssue $line.id 'missingVoice' $role 'Cast this role before planning a batch.' }
    if (!$person.language) { $person.language = $Language }
    $isRu = $person.language -match '^ru(?:-|$)'
    if (!$line.Contains('speed') -and $person.Contains('speed')) {
        $rate = $person.speed
        if ($rate -isnot [ValueType] -or $rate -is [bool] -or ![double]::IsFinite($rate) -or $rate -lt 0.5 -or $rate -gt 2) {
            throw "Invalid saved speed for '$role'."
        }
        $line.speed = $rate
    }
    if (!$line.Contains('instructions')) {
        $directions = @()
        if ($person.direction) {
            if ($person.direction -isnot [string] -or $person.direction -match '[\[\]]|<\|speaker:') { throw "Use plain direction for '$role'." }
            $directions += $person.direction.Trim()
        }
        if ($isRu -and $preset.direction) { $directions += $preset.direction }
        if ($directions.Count) { $line.instructions = $directions -join ' ' }
    }
    $original = $line.text
    if (!$rules.ContainsKey($role)) { $rules[$role] = Get-RoleRules $person }
    $rule = $rules[$role]
    if ($rule.pattern) {
        $line.text = $rule.pattern.Replace($original, [Text.RegularExpressions.MatchEvaluator]{
            param($hit)
            $term = $hit.Value
            if ($rule.review.ContainsKey($term)) {
                Add-SpeechIssue $line.id 'review' $term $rule.review[$term]
                return $term
            }
            $spoken = $rule.fixed[$term]
            if (!$ApplyDictionary) {
                Add-SpeechIssue $line.id 'dictionary' $term $spoken
                return $term
            }
            $changes.Add([ordered]@{ id = $line.id; term = $term; spoken = $spoken })
            return $spoken
        })
        if ($line.text -cne $original -and !$line.Contains('displayText')) { $line.displayText = $original }
    }
    foreach ($kind in $flags.Keys) {
        if (!$isRu -and $kind -in 'homograph','possibleYo') { continue }
        $found = [regex]::Matches($line.text, $flags[$kind]) | ForEach-Object Value | Sort-Object -Unique
        foreach ($term in $found) { Add-SpeechIssue $line.id $kind $term 'Check in context. No automatic correction.' }
    }
    if ($line.displayText -and $isRu) {
        $neg = '(?i)\b(?:не|нет|без|никогда|нельзя)\b'
        if ([regex]::Matches($line.displayText,$neg).Count -ne [regex]::Matches($line.text,$neg).Count) {
            Add-SpeechIssue $line.id 'negation' $role 'Compare negations in the spoken and display versions.'
        }
    }
}
$report = [pscustomobject]@{
    scriptFile = $ExecutionContext.SessionState.Path.GetUnresolvedProviderPathFromPSPath($OutFile)
    profile = $Profile; characters = ($SaveCharacters ? $SaveCharacters : $Characters)
    lines = $scriptData.lines.Count; cast = $scriptData.cast; changes = $changes; issues = $issues
}
Write-ProjectJson $report.scriptFile $scriptData
if ($SaveCharacters) { Write-ProjectJson $SaveCharacters $memory }
if ($ReportFile) { Write-ProjectJson $ReportFile $report }
$report

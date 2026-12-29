#requires -Version 7.0
[CmdletBinding()]
param(
    [Parameter(Mandatory)][string]$Manifest,
    [string]$Fps,
    [Parameter(Mandatory)][string]$OutFile,
    [switch]$Sequential, [ValidateRange(0,3600)][double]$GapSeconds = 0,
    [string]$ProjectTiming, [Collections.IDictionary]$StartMarkers = @{},
    [Collections.IDictionary]$SourceOnsets = @{}
)
$ErrorActionPreference = 'Stop'
$target = $ExecutionContext.SessionState.Path.GetUnresolvedProviderPathFromPSPath($OutFile)
if ([IO.Path]::GetExtension($target) -ne '.json' -or (Test-Path -LiteralPath $target)) {
    throw 'Choose a new .json output file.'
}
. "$PSScriptRoot/project.ps1"
. "$PSScriptRoot/clip-duration.ps1"
if ([bool]$Fps -eq [bool]$ProjectTiming) { throw 'Use either -Fps or -ProjectTiming.' }
if (!$ProjectTiming -and $StartMarkers.psbase.Count) { throw '-StartMarkers needs -ProjectTiming.' }
$usedMarkers = [Collections.Generic.Dictionary[string,long]]::new([StringComparer]::Ordinal)
$markerById = [Collections.Generic.Dictionary[string,string]]::new([StringComparer]::Ordinal)
if ($ProjectTiming) {
    $project = Read-ProjectJson $ProjectTiming
    if ($project -isnot [Collections.IDictionary] -or $project.frames -isnot [long] -or $project.frames -le 0) {
        throw 'Expected a timing.json with a positive integer frame count.'
    }
    $Fps = [string]$project.fps
    foreach ($key in $StartMarkers.psbase.Keys) {
        $name = $StartMarkers[$key]
        if ($key -isnot [string] -or !$key.Trim() -or $name -isnot [string] -or !$name.Trim() -or
            $project.markers -isnot [Collections.IDictionary] -or !$project.markers.Contains($name)) {
            throw "Check the line ID and marker '$name' in -StartMarkers."
        }
        $frame = $project.markers[$name]
        if ($frame -isnot [long] -or $frame -lt 0 -or $frame -ge $project.frames) {
            throw "Marker '$name' must be an integer frame inside the project."
        }
        $markerById.Add($key, $name)
        $usedMarkers[$name] = $frame
    }
}
if ($Fps -notmatch '^\d+(?:\.\d+|/[1-9]\d*)?$') { throw 'Use a positive FPS, e.g. 30, 29.97 or 30000/1001.' }
$fraction = $Fps.Split('/')
$rate = [double]$fraction[0]
if ($fraction.Length -eq 2) { $rate /= [double]$fraction[1] }
if (![double]::IsFinite($rate) -or $rate -le 0 -or ($ProjectTiming -and $rate -gt 1000)) { throw 'Invalid frame rate.' }

$projectDuration = if ($ProjectTiming) { $project.frames / $rate }
function Read-Seconds($Value, [string]$Name) {
    if ($Value -isnot [ValueType] -or $Value -is [bool] -or ![double]::IsFinite($Value) -or $Value -lt 0) {
        throw "Expected non-negative seconds at $Name."
    }
    [double]$Value
}
function Get-Frame([double]$Seconds) {
    [long][Math]::Round($Seconds * $rate, [MidpointRounding]::AwayFromZero)
}
$onsets = [Collections.Generic.Dictionary[string,double]]::new([StringComparer]::Ordinal)
foreach ($key in $SourceOnsets.psbase.Keys) {
    if ($key -isnot [string] -or !$markerById.ContainsKey($key)) {
        throw "Each -SourceOnsets ID needs a matching -StartMarkers entry. Check '$key' and its case."
    }
    $onsets[$key] = Read-Seconds $SourceOnsets[$key] "$key.sourceOnset"
}
$source = Read-ProjectJson $Manifest
$missingClips = @($source.failedId; $source.incomplete.id; $source.missingIds; $source.audioOnly.id) |
    Where-Object { $_ } | Select-Object -Unique
if ($source.dryRun -or $source.failedId -or $source.incomplete -or $source.partial -or
    $source.missingIds.Count -or $source.audioOnly.Count -or
    $source.lines -isnot [array] -or !$source.lines.Count) {
    $detail = if ($missingClips) { " Affected IDs: $($missingClips -join ', ')." } else { '' }
    throw "Supply a completed manifest, or select complete clips explicitly in a separate edit manifest.$detail"
}
$countIssue = Get-ManifestCountIssue $source
if ($countIssue) { throw "$countIssue Check the original batch or create a separate edit manifest." }
if (!$Sequential -and $PSBoundParameters.ContainsKey('GapSeconds')) { throw 'Use -GapSeconds with -Sequential.' }
$cursor = 0.0
$seen = @{}
foreach ($line in $source.lines) {
    if ($line -isnot [Collections.IDictionary]) { throw 'Each clip must be an object.' }
    $id = $line.id
    if ($id -isnot [string] -or !$id.Trim() -or $seen.ContainsKey($id)) { throw "Missing or duplicate line id: $id" }
    $seen[$id] = $true
    if ($null -eq $line.playbackRate) { $line.playbackRate = 1 }
    $line.playbackRate = Read-Seconds $line.playbackRate "$id.playbackRate"
    if (!$line.playbackRate) { throw "$id needs a positive playbackRate." }
    if ($markerById.ContainsKey($id)) {
        $name = $markerById[$id]
        $at = $usedMarkers[$name] / $rate
        if ($onsets.ContainsKey($id)) {
            # The onset is measured on the original recording, before local speed changes.
            $at -= $onsets[$id] / $line.playbackRate
            if ($at -lt -1e-9) {
                throw "Aligning '$id' to '$name' would cut off the start. Allow more lead-in or move the marker."
            }
            $at = [Math]::Max(0.0, $at)
        }
        if ($null -ne $line.start -and [Math]::Abs((Read-Seconds $line.start "$id.start") - $at) -gt 1e-9) {
            throw "Start for '$id' conflicts with '$name'. Remove start in an editing copy to follow the marker."
        }
        $line.start = $at
    }
    if ($null -eq $line.start) {
        if ($Sequential) { $line.start = $cursor }
        elseif ($source.lines.Count -eq 1) { $line.start = 0 }
    }
    $line.start = Read-Seconds $line.start "$id.start"
    if ($null -ne $line.end) {
        $line.end = Read-Seconds $line.end "$id.end"
        if ($line.end -le $line.start) { throw "$id has an empty editing window." }
    }
    if ($null -ne $line.allowOverlap -and $line.allowOverlap -isnot [bool]) { throw "$id needs a boolean allowOverlap." }
    if ($null -ne $line.displayText -and ($line.displayText -isnot [string] -or !$line.displayText.Trim())) {
        throw "$id needs non-empty displayText or no override."
    }
    $line.audio = (Get-Item -LiteralPath $line.audio).FullName
    $line.audioHash = Get-ClipHash $line.audio $line.audioHash $id
    $line.sourceDuration = Get-ClipLength $line.audio
    if ($onsets.ContainsKey($id) -and $onsets[$id] -ge $line.sourceDuration) {
        throw "Source onset for '$id' must be inside the original recording. Check seconds and the selected take."
    }
    $line.clipEnd = $line.start + $line.sourceDuration / $line.playbackRate
    $cursor = $line.clipEnd + $GapSeconds
}
foreach ($key in $markerById.psbase.Keys) {
    if ($key -cnotin $seen.psbase.Keys) { throw "Unknown line ID '$key' in -StartMarkers. Check spelling and case." }
}

$lines = @($source.lines | Sort-Object -Stable -Property { $_.start })
$missing = [Collections.Generic.List[string]]::new()
$overruns = [Collections.Generic.List[string]]::new()
$overlaps = [Collections.Generic.List[string]]::new()
$overlapPairs = [Collections.Generic.List[object]]::new()
$clips = for ($i = 0; $i -lt $lines.Count; $i++) {
    $line = $lines[$i]
    $id = $line.id
    $start = $line.start
    $speed = $line.playbackRate
    $length = $line.sourceDuration
    $finish = $line.clipEnd
    $window = $line.end
    if ($ProjectTiming -and ($null -eq $window -or $window -gt $projectDuration)) { $window = $projectDuration }
    $overlap = 0.0
    # Permission applies to just the next clip, even for equal starts.
    $firstBlocked = $i + 1 + [int]$line.allowOverlap
    if ($firstBlocked -lt $lines.Count) {
        $next = $lines[$firstBlocked].start
        if ($null -eq $window -or $next -lt $window) { $window = $next }
        for ($j = $firstBlocked; $j -lt $lines.Count; $j++) {
            $other = $lines[$j]
            if ($other.start -ge $finish - 1e-9) { break }
            $until = [Math]::Min($finish, $other.clipEnd)
            $seconds = $until - $other.start
            if ($seconds -le 1e-9) { continue }
            $overlapPairs.Add([ordered]@{
                id = $id; otherId = $other.id; start = $other.start; end = $until; overlapSeconds = $seconds
            })
            $overlap = [Math]::Max($overlap, $seconds)
        }
        if ($overlap -gt 0) { $overlaps.Add($id) }
    }
    $overrun = 0.0
    $suggested = $null
    if ($null -ne $window -and $finish -gt $window + 1e-9) {
        $overrun = $finish - $window
        $overruns.Add($id)
        # A speed change moves the file start when the word is fixed to a frame.
        $anchor = $start
        $tail = $length
        if ($onsets.ContainsKey($id)) {
            $anchor = $usedMarkers[$markerById[$id]] / $rate
            $tail -= $onsets[$id]
        }
        if ($window -gt $anchor) {
            $suggested = [Math]::Ceiling(10000 * $tail / ($window - $anchor) - 1e-9) / 10000
        }
    }
    $segments = [Collections.Generic.List[object]]::new()
    $timingsHash = $null
    if ($line.timings -and (Test-Path -LiteralPath $line.timings -PathType Leaf)) {
        $line.timings = (Get-Item -LiteralPath $line.timings).FullName
        $timingsHash = Get-ClipHash $line.timings $line.timingsHash $id
        $doc = Read-ProjectJson $line.timings
        if ($doc.segments -isnot [array]) { throw "Expected a segments array for '$id'." }
        $last = 0.0
        foreach ($seg in $doc.segments) {
            $a = Read-Seconds $seg.start "$id segment start"
            $b = Read-Seconds $seg.end "$id segment end"
            if ($a -lt $last -or $b -lt $a -or $b -gt $length + 0.001) {
                throw "$id has unordered or out-of-bounds timing [$a, $b] for a $length s file. Check the audio/timing pair."
            }
            $last = $a
            if ($seg.text -isnot [string]) { throw "$id has a segment without text." }
            if (!$seg.text.Trim()) { continue }
            $from = $start + [Math]::Min($length, $a) / $speed
            $to = $start + [Math]::Min($length, $b) / $speed
            $segments.Add([ordered]@{
                text = $seg.text; start = $from; end = $to
                startFrame = Get-Frame $from; endFrame = Get-Frame $to
            })
        }
    }
    if (!($segments | Where-Object { $_.end -gt $_.start } | Select-Object -First 1)) { $missing.Add($id) }
    $clip = [ordered]@{
        id = $id; role = $line.role; audio = $line.audio; timings = $line.timings
        audioHash = $line.audioHash; timingsHash = $timingsHash
        start = $start; end = $finish; startFrame = Get-Frame $start; endFrame = Get-Frame $finish
        sourceDuration = $length; playbackRate = $speed; windowEnd = $window
        allowOverlap = [bool]$line.allowOverlap; overlapSeconds = $overlap
        overrunSeconds = $overrun; suggestedPlaybackRate = $suggested
        displayText = $line.displayText; segments = $segments
    }
    if ($onsets.ContainsKey($id) -and $onsets[$id] -gt 0) {
        $clip.onsetMarker = $markerById[$id]
        $clip.sourceOnset = $onsets[$id]
    } elseif ($markerById.ContainsKey($id)) { $clip.startMarker = $markerById[$id] }
    $clip
}
$summary = [ordered]@{
    clipCount = $lines.Count; overrunIds = $overruns; overlapIds = $overlaps; missingTimingIds = $missing
    overlapPairs = $overlapPairs
}
$document = [ordered]@{ fps = $rate; fpsInput = $Fps; summary = $summary; lines = @($clips) }
if ($ProjectTiming) {
    $document.projectFrames = $project.frames
    $document.projectMarkers = $usedMarkers
    $summary.projectDuration = $projectDuration
}
$json = ConvertTo-Json -InputObject $document -Depth 12
$stream = [IO.File]::Open($target, [IO.FileMode]::CreateNew, [IO.FileAccess]::Write)
try {
    $bytes = [Text.Encoding]::UTF8.GetBytes($json)
    $stream.Write($bytes, 0, $bytes.Length)
} finally { $stream.Dispose() }
if ($overruns.Count) { Write-Warning "Clips exceed their windows: $($overruns -join ', ')." }
if ($missing.Count) { Write-Warning "Missing usable timings: $($missing -join ', ')." }
[pscustomobject](@{ timeline = $target } + $summary)

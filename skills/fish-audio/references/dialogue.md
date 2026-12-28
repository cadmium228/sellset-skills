# Dialogue and reusable takes

Use PowerShell 7.3+ from the project directory. The examples use `$scripts`, `$cli` and the live `$modelId` from SKILL.md. Work in a new revision directory each time. Keep text, catalog snapshots and unreleased takes local to the project.

## One continuous take

Use `generate` for a single conversation only when the chosen model supports multi-speaker TTS. The models list gives IDs, not a feature matrix. With uncertain support, use separate lines when that fits the request. Explain any limitation that prevents the requested single take.

Read the existing project cast if present. Use an explicit array of role names to assign indices for this take. Keep IDs stable even if a different character speaks first. Include 2–6 distinct voices, use every assigned index and tag each turn in the UTF-8 input.

```powershell
$cast = Get-Content -LiteralPath 'take-01/cast.json' -Raw -Encoding utf8 | ConvertFrom-Json -AsHashtable
$roles = @('guide','player')
$voiceFlags = foreach ($role in $roles) {
    if (!$cast[$role]) { throw "Missing $role" }
    '--voice'
    $cast[$role]
}
# dialogue.txt contains <|speaker:1|>Подожди!<|speaker:0|>Ворота закрываются!
& $cli generate --model $modelId @voiceFlags --input dialogue.txt --out scene.wav
if ($LASTEXITCODE -ne 0) { throw 'Inspect stderr and saved files before any retry.' }
```

## Separate lines, scenes and revisions

Use stable line IDs. Save a UTF-8 project script using the selected IDs. For a later revision, omit the entire `cast` field and supply `-CastFile take-01/cast.json`, or put the updated full mapping in the new script. Keep the same role names and ID casing.

```powershell
$scriptData = [ordered]@{
    format = 'wav'
    cast = [ordered]@{ guide = $guideId; player = $playerId }
    lines = @(
        @{ id = 'gate'; role = 'guide'; start = 2.4; end = 4.1
           text = 'До закрытия пять секунд!'; displayText = 'До закрытия 5 секунд!'
           instructions = 'Срочно предупреди напарника.' }
        @{ id = 'reply'; role = 'player'; start = 4.1; speed = 1.02; text = 'Подожди!' }
    )
}
$null = New-Item -Path script.json -ItemType File -Value (ConvertTo-Json -InputObject $scriptData -Depth 8) -ErrorAction Stop
# If casting already saved voices.json for this selection, reuse it.
if (!(Test-Path -LiteralPath voices.json)) {
    $null = New-Item -Path voices.json -ItemType File -Value (ConvertTo-Json -InputObject $ranked -Depth 10) -ErrorAction Stop
}
```

- The project accepts `model` only when identical to the selected free model. Omit it to let the planner insert the live selection. Formats are wav, mp3, opus or pcm. IDs use 1–96 letters, digits, underscores or hyphens. Avoid reserved Windows names and `manifest`. Give each line one role and plain text. Optional CLI fields are `speed`, `instructions` and `start`.
- The planner strips local `end`, `displayText`, `allowOverlap` and `playbackRate` before the CLI sees them. See [video-sync.md](video-sync.md). A start is a position in seconds. The CLI leaves clips separate without adding silence.
- Only `state: trained` verifies readiness. If a user-pinned ID is absent or lacks a state, pass that exact ID to `-PinnedVoiceId` and disclose the unverified assignment. An explicit unready state blocks synthesis even when pinned. `-Voices` is optional for a fully cached project or exclusively user-pinned IDs.

### Prepare and inspect

```powershell
$plan = & "$scripts/validate-batch.ps1" -ScriptFile script.json -ModelId $modelId -Voices voices.json -PlanDir take-01 -Cli $cli
$preview = & "$scripts/invoke-batch.ps1" -PlanDir $plan.planDir -Cli $cli
$preview | Format-List model, cast, unverifiedIds, requests, textCharacters, reused, reusedIds, pendingIds, uncertainIds, started
$preview.pendingReasons | Format-Table id, reasons -Wrap
```

Review the summary and pending text locally before synthesis. The planner calls offline `batch --dry-run` only for pending lines. The preview verifies the request hash, free model, cast, ordered IDs and fingerprints without sending anything. Neither step verifies balance, model access or voice identity. Keep `plan.json`, `cast.json` and any `request.json` unchanged. Shared summaries omit spoken text and instructions. The local request contains both.

### Render once and collect

Only use `-Execute` for requested speech after review. It repeats the checks, reserves the plan with `attempt.json`, runs the CLI once and collects the result. Zero requests only trigger local collection. Adjust `-Timeout` for the whole sequential batch or split long scripts at scene boundaries. Add `-Srt` or `-Vtt` for spoken-word subtitles on new clips. Use the project timeline for original screen wording.

```powershell
$done = & "$scripts/invoke-batch.ps1" -PlanDir $plan.planDir -Cli $cli -Execute -Timeout 10m
$done | Format-List completed, reused, missingIds, uncertainIds, audioOnly
if ($done.completed) {
    $review = & "$scripts/check-audio.ps1" -Manifest $done.project
    $review.status
}
```

The collector checks manifest identities, counts, files and timing sidecars. It creates `project.json` in script order with absolute paths to new and cached clips. Keep earlier take folders available. Use the assembled project for [quality review](audio-checks.md) and [timeline export](video-sync.md).

### Change only affected lines

```powershell
$plan = & "$scripts/validate-batch.ps1" -ScriptFile revised.json -CastFile take-01/cast.json -ModelId $modelId -Voices voices.json -Previous take-01/project.json -PlanDir take-02 -Cli $cli -OnlyIds reply
```

Use `-OnlyIds reply` or `-OnlyIds gate,reply` to reject any new request outside the named lines. It does not force a retake. Omit it for unrestricted revisions. Inspect `pendingReasons` before executing. For purely local subtitle or timing edits you can edit a copy of `project.json` and go directly to sync without discovering models or contacting Fish Audio.

The cache matches line ID, exact spoken text, voice ID, model, speed, instructions and format. Changing only start, end, display text, local playback speed or overlap policy reuses the audio. The planner checks both file hashes before reuse. Use `-RefreshId` only for explicitly intended new takes. Keep previous files, especially on missing or modified cache entries.

By default a new model invalidates old takes. For targeted edits where existing performances should stay intact, add `-KeepPreviousModelTakes` to reuse unchanged clips under their original model IDs. All new speech still uses the selected model. Note mixed models in the report and check consistency between takes.

Earlier `fish-project-v1` files remain usable with `-Previous`. Without individual text and instruction hashes and speed, the planner reports their changes together as `text-speed-or-instructions-changed`. New projects also record `wordCount` and effective `speed` for local estimates. Old plans can still be collected offline. The guarded launcher needs a current plan.

### Failure recovery

Read `batch.stderr.log` for `partial`, inspect `clips/manifest.json`, `failedId`, `incomplete` and the actual files. A timeout may follow service processing. Never clear the attempt marker or automatically retry a paid or uncertain request. If a manifest exists and no project was collected, run once offline:

```powershell
$done = & "$scripts/collect-batch.ps1" -PlanDir $plan.planDir
$done.audioOnly
```

Only complete lines enter the timeline. Missing or corrupt timing data leaves the audio in place, records `id`, `audio` and `reason` under `audioOnly`, and marks the ID in both `missingIds` and `uncertainIds`. Inspect these files separately, especially an unverified failed line. Recover subtitles offline from valid timings. Continue with `-Previous` and omit uncertain lines to process only unsent lines. An uncertain ID stays blocked until a deliberately authorized `-RefreshId` retry completes. Without a manifest inspect files manually. Report usable, missing and uncertain results.

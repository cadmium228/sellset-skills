# Dialogue and reusable takes

Use PowerShell 7.3+ from the project directory. Set `$scripts` per SKILL.md. Use `$cli` and the selected `$modelId` only when needed. Keep text, catalog snapshots and unreleased takes private. Choose a new revision directory each time.

## Revise an edit without synthesis

For a corrected SRT alone, edit and check a copy. For an existing manifest with new local positions or spelling, go directly to [timeline placement](video-sync.md). If the source of truth is a revised project script, use the local planner. This example supplies the previous cast because `revised.json` omits `cast`.

~~~powershell
$plan = & "$scripts/validate-batch.ps1" -ScriptFile revised.json -CastFile take-01/cast.json -Previous take-01/project.json -ReuseOnly -PlanDir take-02
$plan | Format-List totalLines, reusedIds, requests
$plan.revision | Format-List addedIds, omittedIds, orderChanged, previousMissingIds
~~~

Check any omissions and reordering against the intended cut before local collection. A zero-request plan can still change the edit.

~~~powershell
$done = & "$scripts/collect-batch.ps1" -PlanDir $plan.planDir
~~~

`-ReuseOnly` keeps each unchanged take's own model, inherits the previous format when omitted, verifies audio and timing hashes and never invokes the CLI. Omit `-ModelId` and `-RefreshId`. A new line, changed performance or missing pair stops planning before any request file is written. Check the reported ID and reason. A request to change captions alone permits changing `displayText` while retaining `text`. Reconcile differences before considering any new speech.

## CLI details for synthesis

CLI 0.4.0 returns a JSON object on stdout for operational commands. Keep stderr separate and check `$LASTEXITCODE` before parsing. Use `version`, command-specific `--help` and `languages` for version or language differences. The wrapper tree builds the console executable with `go build -o build/bin/fish-audio.exe ./cmd/fish-audio`. The GUI is `fish-audio-wrapper.exe`. The CLI reads `FISH_AUDIO_API_KEY` or the GUI's saved key. Direct the user to GUI key settings if needed. Never request or display a key in chat or send credentials with previews.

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
$preview | Format-List model, cast, unverifiedIds, totalLines, requests, textCharacters, reused, reusedIds, pendingIds, audioOnlyIds, uncertainIds, started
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

Keep the entire intended cut in `revised.json`, including the unchanged lines in their approved order. A script containing only the replacement produces a one-line project. Preserve the earlier `format` explicitly for synthesis plans, which otherwise default to WAV. The example uses the previous cast and replaces the wording of `reply`.

```powershell
$plan = & "$scripts/validate-batch.ps1" -ScriptFile revised.json -CastFile take-01/cast.json -ModelId $modelId -Voices voices.json -Previous take-01/project.json -PlanDir take-02 -Cli $cli -OnlyIds reply -KeepPreviousModelTakes
$preview = & "$scripts/invoke-batch.ps1" -PlanDir $plan.planDir -Cli $cli
$preview.revision | Format-List addedIds, omittedIds, orderChanged, previousMissingIds
$preview.pendingReasons | Format-Table id, reasons -Wrap
```

Compare `addedIds` and `omittedIds` with the requested edit. The previous ID list includes completed lines and `previousMissingIds`. Check whether those earlier gaps still matter. `orderChanged` compares the relative order of shared, completed lines. Inspect the actual placements separately. Resolve unexpected differences before collection or execution.

| Request | Planner choice | Expected preview |
|---|---|---|
| Change only `displayText`, `start`, `end`, `playbackRate` or `allowOverlap` | Follow [local revision](#revise-an-edit-without-synthesis) | Zero requests |
| Change the spoken wording or direction of `reply` | Use the example above | Only `reply` pending, with the intended change |
| Request another performance of the identical line with identical settings | Add `-RefreshId reply` to that plan command before preparing it | Only `reply` pending with `explicit-refresh` |

`-OnlyIds` restricts requests and never forces them. Spell IDs with their exact case. A cache failure or an uncertain request requires inspection before any explicitly authorized retry. See [failure recovery](#failure-recovery).

The cache matches line ID, spoken text, voice ID, model, synthesis speed, instructions and format. The planner checks both file hashes. `-KeepPreviousModelTakes` preserves unchanged recordings even if the selected model changed. All new speech uses the current selection. Report mixed models and compare the replacement with both neighbors for timbre, pace, room sound and level.

Earlier `fish-project-v1` files remain usable with `-Previous`. Without individual text and instruction hashes and speed, the planner reports their changes together as `text-speed-or-instructions-changed`. New plans record `wordCount`, `wordCountVersion` and effective `speed` for local estimates. A word-count update alone never invalidates a take. Old plans can still be collected offline. The guarded launcher needs a current plan.

### Failure recovery

Read `batch.stderr.log` for `partial`, inspect `clips/manifest.json`, `failedId`, `incomplete` and the actual files. A timeout may follow service processing. Never clear the attempt marker or automatically retry a paid or uncertain request. If a manifest exists and no project was collected, run once offline:

```powershell
$done = & "$scripts/collect-batch.ps1" -PlanDir $plan.planDir
$done.audioOnly
```

Only complete lines enter the timeline. Missing or corrupt timing data leaves the audio in place, records `id`, `audio` and `reason` under `audioOnly`, and marks the ID in both `missingIds` and `uncertainIds`. Inspect these files separately, especially an unverified failed line. Recover subtitles offline from valid timings. Continue with `-Previous` and omit uncertain lines to process only unsent lines. An uncertain ID stays blocked until a deliberately authorized `-RefreshId` retry completes. Without a manifest inspect files manually. Report usable, missing and uncertain results.

# Reuse reviewed layers across edits

Start with the editor's own dependencies, render cache and versioning. For one small correction, use the table directly. For repeated builds without a reliable dependency tracker, use the local helper below. Preserve the old master and approved project before revising files.

| Change | Keep | Rebuild or inspect |
|---|---|---|
| Title text or color | Recordings, word times, music analysis and effects with unchanged cues | Title, affected picture and export. Check text collisions and spelling |
| One spoken line | Unchanged takes and their recordings | Changed line, aligned dialogue, affected words, proofread captions, protected reveals, ducking, mix and export. Check both joins |
| A visual cue moves under an approved line | Source take and verified clip-relative word times | For speech tied to that cue, rebuild the timeline with the same marker and measured `-SourceOnsets` per [voiceover.md](voiceover.md). Check any manually placed lines separately. Update the affected stem, existing captions and ducking. Check the word against the image and adjacent pauses |
| Reordered scenes with the same total duration | Original takes and source transcripts | Recompute the dialogue and picture order, marker positions, subtitles, music accents, sound sync and mix. Check affected transitions |
| Caption spelling or line break | Audio and timed words if alignment still matches | Caption pages, protected SRT and picture or selectable track. Preserve manual corrections |
| New crop or aspect ratio | Identical dialogue, word timings and audio | Layout, caption regions, text wrapping, visibility, output dimensions and review |
| Different music window | Unchanged voice takes | Beat map for the selected window, timing decisions that use it, sync and mix |

## Use existing caches first

- For a known unchanged dialogue track, reuse the proofread transcript directly. If the recording needs checking again, add `--cache-dir work/.scissors/asr` to `gigaam_captions.py` on the first and subsequent passes. Use the same private folder and fresh output names. `--offline` also works when the model is already installed.
- The key covers the exact mono PCM sent to the recognizer, sample rate, pinned code, weights and device option. Identical chunks reuse recognition even after a position change. Boundaries can move around an edit, so several chunks may need fresh recognition. Global word times, silence adjustments and subtitle grouping are regenerated. The cache holds raw word estimates only. Keep corrections in the approved track and carry them over only where the words still match. To force a new read, omit the flag.
- For directed speech reuse takes per `voiceover.md`. For effects use `sync.py` and `sync.py --check` per `sync.md`. Reuse of a layer never certifies the exported file.

## Track repeated builds

For a project with repeated, expensive stages, describe only the work being reused in `src/reuse.json`. Each named stage has project-relative files in `inputs` and `outputs`. Include the settings and source of the real operation, such as the selected audio track, scene files, renderer configuration, fonts and lockfile when relevant. Optional `helpers` lists installed Python filenames from Scissors, including their relevant local imports. Optional `needs` lists other stages, including ones wired together by the editor. Using an output as another stage's input also creates that dependency.

This example tracks transcription and picture separately. The second stage builds captions from the proofread draft and the timed words. A changed title color affects only the final stage here. Add the actual dependencies of your composition.

```json
{
  "words": {
    "inputs": ["work/dialogue.wav"],
    "helpers": ["gigaam_captions.py", "speech_audio.py", "speech_cues.py", "speech_timing.py"],
    "settings": {"track": 0, "device": "cpu"},
    "outputs": ["work/words.json", "work/draft.srt"]
  },
  "captions": {
    "inputs": ["work/words.json", "src/proofread.srt", "src/timing.json", "src/caption-regions.json"],
    "helpers": ["speech_timing.py", "speech_cues.py", "caption_layout.py", "check_captions.py"],
    "settings": {"protect": ["payoff"]},
    "outputs": ["src/speech.json", "src/final.srt"]
  },
  "picture": {
    "needs": ["captions"],
    "inputs": ["src/Root.tsx", "src/CaptionLayer.tsx", "src/theme.ts", "src/timing.json", "package-lock.json"],
    "outputs": ["out/picture.mov"]
  }
}
```

From the edit root with `S` set per `SKILL.md`, use the commands at the corresponding stages.

```bash
# Before building or revising, inspect the work in dependency order
python -I -X utf8 "$S/scripts/reuse.py" .
# Only after actually building and reviewing the named outputs
python -I -X utf8 "$S/scripts/reuse.py" . --record words captions picture
# Optional gate before mixing or publishing
python -I -X utf8 "$S/scripts/reuse.py" . --check
```

- **reuse** means a reviewed set matches the declared inputs, settings and output bytes. **build** means a matching set is absent. **inspect** means output bytes changed for a previously registered recipe. Preserve intentional edits and inspect the files before registering them. **wait** lists missing inputs or upstream stages to resolve first.
- Run only the affected stages with their normal commands. Preserve earlier outputs. Use new paths for new files and update the dependencies in the revised project. After reviewing a stage, record just its name. The helper writes small hash records to `work/.scissors/reuse/`. It never executes a recipe, copies media, regenerates files or verifies creative quality. `--check` exits nonzero if any listed stage cannot be reused.
- Keep inputs, outputs and records local. Use ordinary files in the project, with one owner per generated file. Declare the edit list or ordered dialogue stem when order matters. Paths and settings are part of the recipe. An undeclared dependency cannot invalidate a record. Resolve any uncertainty by reviewing the relevant original and rebuilding the affected layer.
- Exclude `work/.scissors/` and raw transcripts from publication, source control and unrelated handoffs. The ASR cache contains private speech text. In existing projects use a private ignored workspace. Recheck the final cut per `delivery.md`.

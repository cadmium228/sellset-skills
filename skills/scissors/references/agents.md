# Editing with AI agents

One editor is usually faster for a single short clip. If the user requests a **plan**, describe the roles and leave the footage untouched. See `editing.md` for live-action material. If only one agent is available, run the passes in sequence. Never pretend to have delegated a task, watched footage or obtained an independent review.

## Separate search, decisions and execution

1. **The editor sets the brief.** Record the goal, duration, fps, primary track, required and excluded clips, approved changes and success criterion. Specify the timeline version. One editor owns `timing.json`, scene order, the mix and final output. Preserve the user's edits. Only raise choices you cannot resolve, such as two readings that change the meaning of a quote.
2. **Parallelize only independent work.** Divide a large archive by file or by range with a small overlap at the boundaries. Use one pass to find lines and check context, another to find visible action and cutaways. Return to the originals for brief events that sampling may have missed. Send IDs, ranges and the previews each agent needs. Avoid giving everyone the entire archive and transcript. Each agent writes to a separate working directory. Never edit the shared project concurrently. Get approval before sending material to third-party cloud AI services.
3. **Example assignment** — “Find the moment in `A.mov` where we see the lock close. Return up to two options in the format `file | source [in,out) | what you see/hear | why it fits | confidence and risk | how you checked`. Leave the project unchanged. Say so if you find nothing.” Verify model descriptions before reporting them as facts. Deduplicate by ID and range. Resolve disagreements by checking the source instead of taking a vote.
4. **The editor assembles the rough cut** and checks source boundaries, dialogue in context, cause and effect, and available handles. Only then lock the version and assign dependent tasks such as graphics, subtitles and sound selection. For SFX, ask the agent to identify the main audible point of contact and suggest a fitting take or leave a pause. One editor reviews all layers together, including effects outside `cues.json`, and removes duplicates. If the cut already exists in an editing application, use it and avoid keeping a duplicate log.

## Share decisions without a second timeline

For a complex cut built without an editing application, you can store an edit decision list in `edl.json` at the root of `EDIT`. For interviews, `auto-edit.md` covers proposing, selecting and rendering excerpts. Other builds must import the list explicitly. A one-entry array might look like this.

```json
[{"marker":"proof","src":"sources/A.mov","in":12.4,"out":14.8,"speed":1,"transition":"cut","why":"The latch visibly slides into the slot"}]
```

- `in` is inclusive and `out` exclusive, both in seconds from the start of **this source**. Check `0 ≤ in < out ≤ available duration`, file access and handles on both sides. Check PTS for VFR footage. `marker` points to the event start in `src/timing.json` rather than duplicating the output frame number. J- and L-cut audio can have its own boundaries. Avoid trimming every track to the video.
- At a constant positive speed, the clip lasts `(out − in) / speed`. The example above lasts 2.4 s, or 60 frames at 25 fps. For a sequence, sum the exact durations, subtract **actual** overlaps within the same video sequence and account for pauses. Round cumulative boundaries once, then take the differences. Cutaways over dialogue do not shorten the sequence. Use a time map for speed ramps. Compare the result with the allotted interval. Resolve any mismatch by changing the selection or the cut. Never silently freeze the last frame.

For one straight-cut sequence, run `python -I -X utf8 "$S/scripts/check_edl.py" edl.json`. Paths resolve relative to the list. Use a unique marker per selection, a positive constant `speed` (default 1), and optionally `track` for a zero-based audio track (default 0 when audio exists). The checker uses FFprobe to bound each selection by the first non-cover video and selected audio stream, falling back to container duration when a stream length is unavailable. Verify actual availability, handles and editorial context separately.

Add `--timing src/timing.json` once the markers exist. The first marker anchors the sequence, which may cover only part of the edit. Each subsequent marker must agree with the rounded cumulative duration and the sequence must fit the project. Without the flag, only source selections are checked. Use the editor's own timing checks for layered sequences, separate audio edits, nonlinear speed and transitions.

## Review and efficiency

- For an independent story review, give a fresh reviewer only the **render** and neutral questions first. What did the opening lead you to expect? What did you understand by the end? Where, if anywhere, did you lose the thread? Record observations with times before revealing the brief. If the reviewer already knows the plan or cannot play the video, state that limitation. Skip this pass for purely technical checks.
- Then provide the brief, source references for quotes, and any constraints. Compare the first reading with the intended result. If a lighting tutorial reads as “the room got brighter,” look for a shot that shows the lamp moving and the reflection leaving the glasses together. One review suggests an edit, without measuring audience retention. Check facts and sync before style. Request `version | final timecode | observation | requirement affected | smallest fix | recheck`. Report only what the reviewer could inspect.
- Reuse proxies, transcripts and contact sheets only when the sources and settings match per `reuse.md`. If wording or order changes, recalculate affected boundaries, titles, `speech` and dependent effects. A color change alone requires no new transcription or mix. Recheck results from older timeline versions before applying them.
- Review the corrected range with the surrounding frames, then the entire final cut per `delivery.md`. Stop when the brief is met and no confirmed defects remain. If a fix fails, change methods or identify the specific blocker instead of generating endless variants.

## Sources

[LAVE](https://www.dgp.toronto.edu/~bryanw/lave/) covers clip descriptions, action planning and manual corrections. [QuickCut](https://graphics.stanford.edu/projects/quickcut/) connects narration to on-screen actions. [VideoAgent](https://arxiv.org/abs/2403.10517) searches long videos for evidence and **does not** assess editing quality. [OpenTimelineIO](https://opentimelineio.readthedocs.io/en/latest/tutorials/time-ranges.html) distinguishes clip time from parent track time. Anthropic's [workflows](https://www.anthropic.com/research/building-effective-agents) and [on-demand context](https://www.anthropic.com/research/effective-context-engineering-for-ai-agents) describe general engineering practices. The roles and JSON above are local `scissors` conventions. These sources do not require them.

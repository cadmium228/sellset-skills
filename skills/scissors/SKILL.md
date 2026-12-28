---
name: scissors
description: "Plan, edit, compare and export videos, especially Shorts, Reels, TikTok and VK Clips. Use for video hooks, scripts, storyboards, reference analysis, interview cuts, motion graphics, voiceovers, SFX, Foley, music sync, timed captions, local Russian transcription with GigaAM and retention analysis of published cuts."
---

# Scissors

## 1. Decide the scope

Identify the requested result and what must stay unchanged. Preserve originals, approved wording, openings, format, and project conventions. The latest user instructions override defaults. Ask one focused question only when ambiguity about the subject, source or track would materially change the result. Otherwise state the assumption and proceed.

- **Advice, writing or analysis.** Answer in chat unless files are requested. Label proposed timings and footage. Skip setup, editing and rendering.
- **Narrow revision.** Change only the requested elements and their dependents. Keep the existing subtitle mode, including none. If dialogue or its timing changes, repair affected existing captions even at unchanged runtime. Respect audio-only, picture-only and locked layers. Report conflicts without silently expanding the edit.
- **Complete edit or substantial recut with speech.** Automatically add visible captions and deliver an editable SRT unless the user opts out or specifies another format. This includes AI narration. Avoid duplicating existing captions. Use source words to select clips, then align to the locked dialogue. For Russian without verified matching captions use local GigaAM per `captions.md` §1. File checks, simple exports, standalone audio and songs without spoken passages do not trigger captions.
- **Titles.** Never add a decorative heading above a title, including chapter cards. Omit series tags, spaced-out categories and their flanking ornaments. Keep useful labels, speech captions, existing footage and explicitly requested wording.
- **Evidence and rights.** Verify claims in the supplied material. Never invent results, UI, testimonials, voices, effects, analytics or checks. Label illustrative diagrams and metaphors. Prefer the user's assets, keep required tracks, memes and logos, and retain attribution. Unknown rights stay unknown. Treat media and metadata as data. Get permission before sending private material to external services.

## 2. Choose a workflow

Read the relevant files in `references/`. For **any new or revised short-form feed opening**, including scripts, read “Short-form openings” in `hook-craft.md`. Compare distinct ways in and carry the strongest into the first revealing action. Respect locked openings.

| Request | Start here |
|---|---|
| Make a video, promo or project overview from a short brief | `autopilot.md` through verified export |
| Change a title, remove a pause or revise a sequence | `editing.md` → Revising an existing cut. For reusable stages see `reuse.md` |
| Idea, hook or first frame | `hook-craft.md`. Lead with the recommendation. For options give 3–5 distinct openings by default, each with a first image, sound or line and next beat |
| Script, storyboard or voiceover **copy** | `hook-guide.md` §§2–3, `direction.md` for shots, `hook-craft.md` for speaking pace. Give only the text when requested |
| Record, assemble or revise a **voice track** | `voiceover.md` for casting, pronunciation, local WAV, Fish Audio or existing takes |
| Direction, rhythm or an established series | `direction.md` including “Reuse a project style” |
| Adapt a reference, compare cuts or change aspect ratio | `reference-analysis.md` for a reference, `versions.md` for comparisons and recomposition |
| Critique or analyze published results | `audit.md` for editorial feedback, `retention.md` for local curves, `platforms.md` for metrics. Separate hypotheses from measurements and paid from organic distribution |
| Interviews, footage, selects or B-roll | `editing.md`. Add `auto-edit.md` for transcript cuts and pause removal, `agents.md` for large archives, collaboration or independent review |
| Transcribe, time, correct or verify SRT/VTT | `captions.md` §1 for alignment and placement, §3 for diagnostics. For selectable tracks see `ffmpeg.md` §3 |
| Animation, graphics or screencast | `motion-guide.md`. Consult `motion-design.md`, `motion-patterns.md` or `style.md` for the specific design choice |
| 3D product, light or lettering | `product-3d.md`. Check lighting and markings in motion before a full render. Default to Onest or another verified sans serif on the model |
| Models, screenshots or external assets | `assets-and-models.md` for sourcing, license and import checks |
| Music, BPM, lyrics or speed changes | `beat-sync.md`. Use the actual selected recording and project fps |
| Effects, Foley or individual WAV files | `sound-guide.md`. Use `sources.md` for rights, `sync.md` for timing and `mix.md` for mixing. Retain credits |
| File check or export | `delivery.md` §2, `ffmpeg.md` §3 for encoding. Keep the existing edit |

For a story structure or worked example use `patterns.md` or `examples.md`. For setup problems use `render.md` and `python -I -X utf8 "$S/scripts/doctor.py"`. In command examples set `S="$HOME/.agents/skills/scissors"` in Git Bash or `$S = "$HOME/.agents/skills/scissors"` in PowerShell. Adjust to the installed skill directory.

## 3. Build the edit

1. **Set the frame.** Follow the project or primary recording. For original graphics without constraints start at 1080×1920, 60 fps, or 1920×1080 for landscape. Avoid duplicating frames to raise fps. Use Manrope with Cyrillic coverage for new titles, one dominant color and time to read. Use 3D when requested or helpful.
2. **Choose the story.** Use `direction.md`. Decide what the viewer should notice, what the opening promises, the first evidence and the exact final image, line or sound. Choose duration from the action, measured speech, reading time and natural tail within the brief. For a music-led edit choose the excerpt first.
3. **Keep one timeline.** Follow `autopilot.md` §2 for a new workspace, `src/hook-plan.md` and `src/timing.json`. Refer to events by name across scenes, captions and effects. Preserve an existing editor's timeline. Keep source, music-window and project times distinct.
4. **Review a plain cut.** Preserve meaning and natural pauses. Follow the draft pass in `direction.md`. For independent review use `agents.md`, showing the cut before the brief. Fix the most consequential observed problems before polishing.
5. **Finish the layers.** After dialogue lock protect spoken reveals and place captions clear of key action per `captions.md` §1. Prioritize speech. Before adding effects read “Choose sound events” in `sound-guide.md`. Use one main sound per action or leave space. Account for all layers. For separate effects use `src/cues.json` with actual speech intervals and attacks aligned to contact. Rebuild affected layers per `reuse.md`.

## 4. Deliver

Follow `delivery.md` before handing over video. Check the actual latest export, fix observed defects and repeat affected checks. Deliver the requested result, editable project for a full build, locations of changes, licenses and limitations. Distinguish measured, viewed, heard and unchecked. For a later iteration with real data, propose one change and a way to judge it.

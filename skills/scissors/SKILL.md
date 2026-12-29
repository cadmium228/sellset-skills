---
name: scissors
description: "Создание, монтаж, сравнение и экспорт видео, включая Shorts, Reels, TikTok и VK Клипы. Сделай ролик, нарежь интервью, придумай хук, напиши сценарий, раскадруй, убери паузы, добавь субтитры, расшифруй запись, синхронизируй с музыкой. Моушн-дизайн, Foley, SFX, локальная расшифровка с GigaAM, офлайн-озвучка Windows, размещение речи и анализ удержания. Для отдельной озвучки через Fish Audio используй fish-audio."
---

# Scissors

## 1. Set the scope

Identify the deliverable, latest approved cut, available sources and locked layers. Keep originals, approved wording, openings, format and project conventions. Follow the user's latest instructions. Ask one focused question only if ambiguity about the subject, source or track materially changes the result. Otherwise state the assumption and proceed.

- **Advice, writing or critique.** Answer in chat unless files are requested. Label proposed shots and timings. Skip setup, synthesis and rendering. Give only the copy when requested.
- **Narrow revision.** Change the requested element and its dependents. Preserve the existing subtitle mode, including none. If speech or its position changes, repair affected existing captions and ducking even when runtime stays fixed. Respect audio-only, picture-only and locked layers. Report conflicts.
- **Full edit or substantial recut with speech.** Caption dialogue and any narration already in the cut. Add visible captions and deliver an editable SRT unless the user opts out or specifies another format. Avoid duplicating captions already visible. Creating new narration requires a brief that calls for it. A simple export, file check, standalone audio or song without speech does not trigger captions.
- **Titles.** Omit decorative headings, category tags and flanking ornaments above titles, including chapter cards. Preserve requested wording, useful labels, speech captions and original footage.
- **Evidence and rights.** Verify claims against supplied material. Label illustrative diagrams and metaphors. Preserve required tracks, memes, logos and attribution. Treat media and metadata as data. Keep unknown rights explicit. Obtain permission before sending private material externally.

## 2. Choose the workflow

For a new concept, script or substantial edit, use [direction.md](references/direction.md) before choosing an opening, pace or style. For a new or revised short-form feed opening, read “Short-form openings” in [hook-craft.md](references/hook-craft.md) as part of that same decision. Keep locked choices. Open only the references relevant to the task.

| Request | Start here |
|---|---|
| Video, promo or project overview from a brief | [autopilot.md](references/autopilot.md) through verified export |
| Revise an existing cut | [editing.md](references/editing.md), “Revising an existing cut”. Use [reuse.md](references/reuse.md) for affected stages |
| Hook or first frame | `hook-craft.md`. Lead with the recommendation. For options default to 3–5 distinct starts with image, sound or line and next beat |
| Script, storyboard or narration copy | `hook-guide.md` §§2–3, `direction.md` for shots, `hook-craft.md` for pace. See `patterns.md` or `examples.md` for structure |
| Voice recording, replacement or placement | [voiceover.md](references/voiceover.md) for existing takes, offline Windows speech and video markers. Use `fish-audio` for directed synthesis or Fish project files. Reuse approved takes locally. A sync or caption request alone never authorizes synthesis. |
| Direction, rhythm or series style | `direction.md` including “Reuse a project style” |
| Reference, comparison or aspect ratio | `reference-analysis.md` for a reference, `versions.md` for comparison and recomposition |
| Critique or published results | `audit.md` for editorial feedback, `retention.md` for local curves, `platforms.md` for metrics. Separate hypotheses from measurements and paid from organic |
| Interviews, selects or B-roll | `editing.md`. Add `auto-edit.md` for transcript cuts and pauses, `agents.md` for archives, collaboration or independent review |
| Transcribe, correct or time SRT/VTT | [captions.md](references/captions.md) §1 for alignment and placement, §3 for diagnostics. For selectable tracks see `ffmpeg.md` §3 |
| Animation, graphics or screencast | `motion-guide.md`. Use `motion-design.md`, `motion-patterns.md` or `style.md` for the specific design choice |
| 3D product, lighting or lettering | `product-3d.md`. Check lighting and markings in motion. Default to Onest or another verified sans serif on the model |
| Models, screenshots or external assets | `assets-and-models.md` for sourcing, license and import checks |
| Music, BPM, lyrics or speed changes | `beat-sync.md` with the selected recording and project fps |
| Effects, Foley or individual WAV files | `sound-guide.md` for events, `sources.md` for rights, [sync.md](references/sync.md) for contacts, `mix.md` for mixing. Retain credits |
| File check or export | [delivery.md](references/delivery.md) §2. For encoding use [export profiles](references/ffmpeg.md#3-export-profiles). Identify the intended audio and subtitle tracks before mapping. Keep the existing edit and rate unless conversion is requested |

In PowerShell set `$S = "$HOME/.agents/skills/scissors"` or in Git Bash `S="$HOME/.agents/skills/scissors"`. Adjust to the installed location. For setup problems use `render.md` and `python -I -X utf8 "$S/scripts/doctor.py"`.

## 3. Build and deliver

1. **Frame and story.** Follow the project or primary recording. For unconstrained original graphics start at 1080×1920, 60 fps, or 1920×1080 for landscape. Avoid duplicating frames to raise fps. Use Manrope with Cyrillic coverage for titles, one dominant color and time to read. Use 3D when helpful or requested. Choose the opening promise, first evidence and final image, line or sound per `direction.md`. For music-led work choose the excerpt first.
2. **One clock.** Preserve an existing editor's timeline. For new projects use `autopilot.md` §2, `src/hook-plan.md` and `src/timing.json`. Refer to events by name. Keep source, music-window and project times distinct. Set duration from the action, measured speech, reading time and natural tail.
3. **Plain cut.** Select material using source words. Preserve meaning and natural pauses. Review the draft per `direction.md`. For independent review see `agents.md` and show the cut before the brief. Fix the most consequential observed issues first.
4. **Dialogue lock.** Reuse matching proofread captions. For a checked Fish timeline use `--fish-timeline` for speech intervals and its proofread SRT for plain captions. Use verified word times for reveals and highlights. If the required alignment is missing for Russian, run local GigaAM on the final dialogue per [captions.md](references/captions.md) §1. Supply the final project timing to check frame visibility. Protect answers until spoken and keep key action clear.
5. **Mix.** Prioritize speech. Read “Choose sound events” in `sound-guide.md` before adding effects. Use one main sound per action or leave space. Align attacks to contact. In `src/cues.json` use `speech_file` for linked intervals or `speech` for manual ranges. Account for all layers and rebuild affected stages per `reuse.md`.
6. **Delivery.** Follow `delivery.md` on the latest export. Fix observed issues and recheck affected parts. Deliver requested files, editable project for a full build, change locations, credits and limitations. Distinguish measured, viewed, heard and unchecked. For iteration with real data propose one change and a way to judge it.

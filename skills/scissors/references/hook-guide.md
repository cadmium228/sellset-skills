# Story, hooks, and retention

A complete working guide to the story side of the integrated `scissors` skill: the viewer contract, promise, beats, markers, and handoff to visuals and sound.

The goal is an exact match between what the video promises, the value it shows, and what the viewer expects. The first frame starts the story, the middle develops it, and the ending delivers on the promise. Algorithm tricks cannot save an empty or unreliable video: a misleading hook gets an early click and an early exit.

Default structure: **specific result or conflict → early proof → development without repetition → full payoff → brief call to action (CTA) if needed**. This is a sequence of ideas, not a universal timeline or a guarantee of views. Stories, jokes, and experiments may put the parts in a different order, but each part still has a job to do.

## Quick guide

| Request | What to deliver | Files |
|---|---|---|
| Just an idea, a hook, or variations | 3–5 “first frame + opening line” pairs; explain how each works, what changes, and what stays the same | Do not create any |
| Script, storyboard, or voiceover copy | Viewer contract, beats, lines, payoff, rough timing, and one hypothesis to test | Do not create any; suggest markers in the reply or as sample JSON |
| Review or redesign of an existing video | Strengths, the first point where attention drops, minimal edits, and what to check after publishing | Only if asked to fix the project |
| Finished video or edit | Plan → visuals and sound in `scissors` → checks → export | `src/hook-plan.md`, `src/timing.json`, `src/cues.json` |
| Voiceover or subtitles only | Word-for-word copy by beat, at a realistic speaking pace, without inventing visuals | Do not create any |

Choose one response format to match the request. Do not mix formats:
- Script, plan, or storyboard: use the sections from `assets/hook-plan.md` directly in the reply.
- Review or redesign of an existing video: use the report format in `references/audit.md`.
- Just an idea or hook variations: give 3–5 “first frame + opening line” pairs, with the mechanism and a testable hypothesis for each.
- Finished project: provide a completed `src/hook-plan.md`, `src/timing.json`, and the other project files.

For text-only work, do not create files. You can give timing estimates in a table and a JSON example clearly labeled as such. Apply the relevant checks. Mark anything that requires footage or a project as unverified, not complete. Keep the “Role of sound” column brief: natural sound, speech, or “none.” Do not bring in a separate sound module for text-only work.

## 1. Gather the inputs

- Read `references/platforms.md` before choosing a structure or metrics. It distinguishes official information, advertising advice, and observations. Do not present advertising advice as a rule for organic ranking.
- Choose a story pattern from `references/patterns.md`. If none fits the material, build your own sequence using the same principles. Do not force the content into a template.
- Check the topic, source material, script, target viewer, platform, existing edit, and actual analytics. Respect usage rights and preserve strong segments and the project structure. Do not invent results, testimonials, numbers, interface features, or analytics data.
- Verify the central factual claim against the user's material or a reliable source before building the promise around it. An original animation illustrates a model but does not prove a fact on its own. Label it as a diagram, propose a test the viewer can verify, or narrow the claim. If verification is impossible in the current task, say so clearly once rather than scattering caveats throughout the text. If the creator's personal experience is the only source and details and proportions are missing, limit the promise to the visible result. Do not fill in the gaps for the creator.
- If the topic is missing and you cannot infer it from the material, ask one question about the content. If the topic is clear, make a reasonable assumption about platform and format, state it, and continue without a questionnaire. Do not stop just because there is no footage: create suitable graphics you are allowed to use or write a script. Ask for source material when the task truly depends on it.
- For fiction or comedy, use the scene itself, the action on screen, or a clear setup in place of factual proof. Do not invent unnecessary sources for a fictional story.
- Before writing the opening line, read `references/hook-craft.md` for hook mechanisms, “weak → stronger” examples, and requirements for the first frame and speech. To review an existing video, follow `references/audit.md`. See `references/examples.md` for complete worked examples.

## 2. Make a contract with the viewer

Define these points before writing the lines:

1. **Viewer:** Who is watching right now, and what do they already know? “Everyone” is not an answer.
2. **One takeaway:** What will the viewer be able to explain, repeat, recognize, or choose after watching?
3. **Promise:** What specific benefit or resolution does the video offer? Use this structure: “For [viewer], I'll show [observable result] and back it up with [evidence].”
4. **First frame:** Show a familiar object, a result, a mistake, or an action already underway. Do not open with a logo, a greeting, an introduction to the creator, or a long setup.
5. **Early verification:** Show a test, comparison, real screen, source material, or other evidence before asking the viewer to trust you or take action.
6. **Main question:** If useful, leave one question open that the video will actually answer. Do not manufacture suspense when the value is immediately clear.
7. **Payoff:** Give the exact result or answer the opening promised. If the available material cannot deliver on the promise, narrow it or change the presentation format.

The opening line should add information to the image, not repeat what viewers can see just to fill the soundtrack. Cut “Hi, everyone,” “Today I'll tell you,” “Watch till the end,” and “You won't believe this” whenever you can name the subject, stakes, or result instead.

For a new editing project, copy `assets/hook-plan.md` to `src/hook-plan.md` and fill it out without leaving placeholders. For text-only advice, use the same sections directly in the reply without creating files. Do not ask the user to fill in the template themselves.

## 3. Build a progression, not a string of distractions

Use the stages below to check what each segment contributes. Let the time needed to show the proof and the natural pace of speech determine the length. Do not stretch or rush the material to hit a mythical ideal runtime.

| Stage | What the viewer should get | What to cut |
|---|---|---|
| Hook | The subject, specific stakes, and a reason to watch the next action | Greeting, generalities, logo, unsupported teaser |
| Proof | A reason to believe: a result, test, comparison, or source | An unsupported “it works,” someone else's unverified result |
| Development | A new step, mechanism, obstacle, or comparison in every beat | The same point rephrased, decorative cuts |
| Payoff | A full answer to the promise, a visible result, and any necessary qualification | A new main question, a withheld conclusion, a sudden ad |
| Ending | A short close and, if helpful, one relevant next step | Multiple CTAs, a recap of the entire video, a forced loop |

- Add the next beat only if it **proves, illustrates, complicates, or fulfills** the promise. If removing a segment changes nothing, cut it.
- Change the shot, scale, angle, caption, or sound when the point changes or the viewer needs a new detail. Do not prescribe the same cutting frequency for every topic.
- Do not save all the proof for the ending. An early result followed by an explanation is usually clearer than an unsupported “This is going to be amazing.”
- Keep the viewer focused on one thread. Introduce a secondary question only if it helps answer the main one and gets resolved in time.
- Captions help viewers follow the speech and notice the key difference. Do not turn them into a second, out-of-sync script. Check layout and safe margins using the visuals guide (`references/motion-guide.md`).
- Use a loop only when the last action naturally returns to the first frame without misleading the viewer or sacrificing the payoff. Do not cut the answer short just to make the video repeat.
- If a line does not fit the beat, cut words rather than speeding up the speech. See `references/hook-craft.md` for speaking and reading pace guidelines.

## 4. Give editing and sound a shared plan

Follow the practical steps in this section when creating or editing a project. For a text-only script without files, suggest markers directly in the reply or as sample JSON. Do not describe them as a saved `src/timing.json` or pretend to have synchronized the project or run technical checks.

| File | Defined by | Purpose |
|---|---|---|
| `src/hook-plan.md` | `scissors` (story) | Viewer contract, beats, checks, hypothesis |
| `src/timing.json` | `scissors` (story + visuals) | Dimensions, fps, frames, event markers |
| `src/cues.json` | `scissors` (sound) | Sound accents and speech intervals |
| `src/sound-studio.json`, `src/SoundLayer.tsx`, `public/sfx/` | `scissors` (`sync.py`) | Assembled soundtrack for Remotion |
| `out/final.mp4`, `*.review.json` | `scissors` (visuals) | Export and review report |

1. Move to the visuals guide (`references/motion-guide.md`) and follow its project and rendering rules. For a new vertical video, compose for a 1080×1920 frame from the start rather than cropping a finished horizontal video. For an existing project, keep the agreed resolution and frame rate.
2. Translate the beats into observable events in `src/timing.json`. Each marker names an event the viewer can actually see or hear. The required names are `hook`, `payoff`, and `end`. Use `proof` and `development` when the video includes early proof and development. `hook` is usually 0. All values are integer frame numbers in the range `0…frames − 1`, in the order `hook ≤ proof ≤ development < payoff ≤ end`. Store all numeric frame positions here. Refer only to marker names in `src/hook-plan.md` so separate copies of the timing cannot drift apart.

```json
{
  "width": 1080,
  "height": 1920,
  "fps": 30,
  "frames": 720,
  "markers": {
    "hook": 0,
    "proof": 48,
    "development": 150,
    "payoff": 570,
    "end": 660
  }
}
```

These values illustrate only how the files connect, not a recommended duration or rhythm. Add intermediate markers for actual actions and use global frame numbers from the root composition.

Give each marker one unique name in `timing.json`. The required names are `hook`, `payoff`, and `end`. Add `proof` and `development` as the content warrants. If development has several distinct beats, name the additional beats after observable events (`step`, `change`, `check`, `turn`, `development_2`) and add them to `timing.json`. Do not reuse the name `development`.

3. From the project root, check the plan and its links to the timing data:

```bash
python -I -X utf8 "$HOME/.agents/skills/scissors/scripts/check_plan.py" .
```

The script catches unfilled placeholders, empty fields, incomplete checks, missing required markers, markers out of order or outside the timeline, and references in `cues.json` to nonexistent markers. Before exporting, run it with `--strict`: warnings about `hook` not starting at zero or `payoff` and `end` sharing a frame become errors.

4. Move to the sound guide (`references/sound-guide.md`) if the video contains audible actions or needs a separate effects track. Follow its instructions to create `src/cues.json` and tie accents to the same markers. Do not add a hit or whoosh just because a new story beat starts. There must be physical contact or an interface interaction. If effects need ducking under speech, specify actual `speech` intervals using frames or markers. The voice stays in the original project.
5. Use the user's audio track or an available voiceover tool for speech. The sound module selects and edits effects but does not generate narration. Do not claim the voiceover is ready if you only have the lines in writing. Start speech without a musical intro and keep the opening line clear. Duck effects during actual speech intervals, preserve pauses, and do not automatically read every caption aloud. Let the material dictate the use of music and silence, not a “retention” template.
6. After changing markers, rebuild synchronization from the project root:

```bash
python -I -X utf8 "$HOME/.agents/skills/scissors/scripts/sync.py" .
```

Do not adjust frame numbers independently in the animation, plan, and sound. If only a color, some text, or a marker unused by sound has changed, there is no need to rebuild the track.

## 5. Check the video before exporting

First review a short preview of the opening and the hardest part of the proof, then watch the entire video at normal speed. When you can watch and listen, do not substitute reasoning about the script for actual playback.

| Check | If it fails |
|---|---|
| The first frame makes the subject recognizable and the stakes clear without any channel context | Change the image or start with a later action. Do not try to rescue the frame with a large text overlay |
| The opening line is specific and natural to say | Cut the introduction and reduce the line to one idea |
| The main action is clear without sound or captions | Rework visual cause and effect using the visuals guide (`references/motion-guide.md`) |
| The proof supports the exact promise | Show a real test or narrow the wording |
| Each middle beat shows a new state | Remove repetition and decorative transitions |
| Changes in the picture and sound have a reason | Cut metronomic edits and unmotivated accents |
| The payoff comes before the CTA and fulfills the promise | Put the answer back in the video. Remove the second teaser and extra calls to action |
| The longest caption is readable and does not cover the action | Shorten the text or recompose the shot |
| Speech is clear over effects and music, with no dropouts or clicks | Lower or remove the effect and fix the edit point and pause |
| `check_plan.py --strict` passes, `sync.py --check` confirms the sync is current, and exported frames and tracks match the plan | Fix the markers or sound and rebuild. Do not doctor the report |

For an existing video, find the first moment the viewer loses track of the subject, why something happens, or why they should keep watching. Follow `references/audit.md`. Preserve strong evidence and scenes that work. Do not redo everything just for a new style. If asked for hook variations, change the first frame and opening line as a pair while keeping the payoff the same. If you have only a description and no video file, do not pretend to give a frame-by-frame review. Propose a new structure based on the description and flag what needs checking against the actual material.

Before delivery, run the technical checks in the visuals and sound guides (`references/motion-guide.md`, `references/sound-guide.md`): markers, whether the sound plan is current, readability, speech clarity, exported frames, and the tracks actually present. Do not claim to have listened if you only took measurements.

## 6. Iterate using real data

Before publishing, write down a hypothesis, not a view forecast: which segment might lose attention, which available metric you will check, and what **one** change you will make next. Do not invent data when the user controls publishing and analytics.

- Use the metric definitions and availability notes in `references/platforms.md`. Views, retention, completions, return visits, and reactions answer different questions. Do not reduce them all to one percentage.
- For early exits, first check for a mismatch between the first frame, opening line, and expectations set by the traffic source. For a mid-video dip, check for repetition, weak development, or late proof. These are hypotheses, not automatic diagnoses.
- Compare versions carefully: the topic, audience, traffic source, and publication time may also differ. Do not claim causation based on one video.
- Change one variable per iteration: the first frame and opening line as a pair, the order of the proof, a shorter middle, or the ending. Do not change everything at once and conclude that the template guaranteed the result.

## 7. Deliver the result

For an edit, deliver the video or agreed source file, give the path to the editable project, and briefly explain where to change lines (`src/hook-plan.md`), markers (`src/timing.json`), and sound (`src/cues.json`). For a plan, provide the completed viewer contract, opening line, beat sequence, payoff, and one hypothesis to test. For hook variations, provide “first frame + opening line” pairs, explain how each works, and identify what changed from the baseline.

List unverified facts, missing source material, and skipped checks separately. Never promise “a million views,” present advertising advice as an organic ranking rule, or call your chosen structure the best one for every video.

## References

- `references/platforms.md` — what platforms confirm, what to measure, and how to distinguish advertising advice from organic ranking rules.
- `references/patterns.md` — twelve story patterns and how to choose one for the material.
- `references/hook-craft.md` — opening lines, first frames, speaking pace, re-hooks, and endings.
- `references/audit.md` — a procedure for reviewing an existing video and making minimal edits.
- `references/examples.md` — complete worked examples and a redesign of a weak video.
- `assets/hook-plan.md` — plan template for `src/hook-plan.md`.
- `scripts/check_plan.py` — validation of the plan, markers, and sound cues.

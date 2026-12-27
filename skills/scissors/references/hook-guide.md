# Story, hooks, and retention

A complete working guide to the story side of the integrated `scissors` skill: the viewer contract, promise, beats, markers, and handoff to visuals and sound.

The goal is an exact match between what the video promises, the value it shows, and what the viewer expects. The first frame starts the story, the middle develops it, and the ending delivers on the promise. Algorithm tricks cannot save an empty or unreliable video: a misleading hook gets an early click and an early exit.

Default structure: **specific result or conflict → early proof → development without repetition → full payoff → brief call to action (CTA) if needed**. This is a sequence of ideas, not a universal timeline or a guarantee of views. Stories, jokes, and experiments may put the parts in a different order, but each part still has a job to do.

## Choose the level of detail

Follow `SKILL.md` for response format and files. For a text plan, use the sections from `assets/hook-plan.md` in your reply, mark times as estimates and describe the role of sound as “speech,” “natural sound” or “none.” Never claim to have completed checks you did not perform. See `references/captions.md` for timed speech captions and `references/audit.md` for a review.

## 1. Gather the inputs

- Consult `references/platforms.md` for specific metrics or platform claims. Do not present advertising advice as a rule for organic ranking.
- If you need a story pattern, choose one from the contents of `references/patterns.md` or build your own around the material.
- Check the topic, source material, script, target viewer, platform, existing edit, and actual analytics. Respect usage rights and preserve strong segments and the project structure. Do not invent results, testimonials, numbers, interface features, or analytics data.
- Verify the central factual claim against the user's material or a reliable source before building the promise around it. An original animation illustrates a model but does not prove a fact on its own. Label it as a diagram, propose a test the viewer can verify, or narrow the claim. If verification is impossible in the current task, say so clearly once rather than scattering caveats throughout the text. If the creator's personal experience is the only source and details and proportions are missing, limit the promise to the visible result. Do not fill in the gaps for the creator.
- If the topic is missing and you cannot infer it from the material, ask one question about the content. If the topic is clear, make a reasonable assumption about platform and format, state it, and continue without a questionnaire. Do not stop just because there is no footage: create suitable graphics you are allowed to use or write a script. Ask for source material when the task truly depends on it.
- For fiction or comedy, use the scene itself, the action on screen, or a clear setup in place of factual proof. Do not invent unnecessary sources for a fictional story.
- If the opening line falls flat, consult the relevant section of `references/hook-craft.md`. See `references/audit.md` to review an existing video or the relevant genre in `references/examples.md` for a worked example.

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

For a script without files, suggest markers in your reply and never pretend to have synced them. In a new project, `src/hook-plan.md` records the story and `src/timing.json` stores frame numbers. Use `src/cues.json` only for separate effects. Speech itself does not require it.

1. See `references/motion-guide.md` for graphics and `references/editing.md` for recorded footage. Compose a vertical shot in its own right. Preserve the settings of an existing edit.
2. Map observable events to global frame numbers as shown in `SKILL.md`. Strict mode requires `0 = hook ≤ proof ≤ development < payoff < end < frames`. Include `proof` and `development` as the content warrants. Give each additional action its own name (`step`, `change`, `check`, `turn`) instead of repeating `development`. Refer to names in the plan and scenes to avoid duplicating numbers.
3. Check completeness, marker ranges and cue references with `python -I -X utf8 "$S/scripts/check_plan.py" . --strict`. Separately assess the meaning and whether it matches the footage.

4. See `references/sound-guide.md` for synchronized effects. In `src/cues.json`, anchor accents to contact points instead of every beat. Specify actual `speech` intervals for ducking. Keep the voice on its own track.
5. Use an actual recording or an available voiceover tool. SFX cannot generate narration. Keep the opening line clear, preserve pauses and avoid automatically reading every title aloud. Let the material guide the use of music and silence.
6. If using `SoundLayer`, rebuild it after changes to source files, cues, referenced markers, frame rate or duration (`references/sync.md`). Color or text changes alone do not require rebuilding the effects.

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

Before delivery, perform the applicable checks in `references/delivery.md`. Without playback, report only the measurements and frames you actually reviewed.

## 6. Iterate using real data

Before publishing, write down a hypothesis, not a view forecast: which segment might lose attention, which available metric you will check, and what **one** change you will make next. Do not invent data when the user controls publishing and analytics.

- Use the metric definitions and availability notes in `references/platforms.md`. Views, retention, completions, return visits, and reactions answer different questions. Do not reduce them all to one percentage.
- For early exits, first check for a mismatch between the first frame, opening line, and expectations set by the traffic source. For a mid-video dip, check for repetition, weak development, or late proof. These are hypotheses, not automatic diagnoses.
- Compare versions carefully: the topic, audience, traffic source, and publication time may also differ. Do not claim causation based on one video.
- Change one variable per iteration: the first frame and opening line as a pair, the order of the proof, a shorter middle, or the ending. Do not change everything at once and conclude that the template guaranteed the result.

## 7. Deliver the result

Follow the format in `SKILL.md`. For video, follow `references/delivery.md`. Identify unverified facts and limitations. Never promise virality.
- `assets/hook-plan.md` — plan template for `src/hook-plan.md`.
- `scripts/check_plan.py` — validation of the plan, markers, and sound cues.

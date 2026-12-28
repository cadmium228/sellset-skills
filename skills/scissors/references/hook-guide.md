# Story, hooks, and retention

Default to **specific result or conflict → early proof → development → full payoff → brief call to action (CTA) if useful**. Adapt the order to the material. A joke can establish the stakes early and save the punchline.

## Choose the level of detail

Follow `SKILL.md` for response format and files. For a requested full plan, adapt `assets/hook-plan.md` in your reply. Label times as estimates. Keep planning notes internal for finished scripts, boards and voiceover copy. Include a retention hypothesis when the user requests a retention plan or an experiment. Never claim to have completed checks you did not perform. See `references/captions.md` for timed speech captions and `references/audit.md` for a review.

## 1. Gather the inputs

- Consult `references/platforms.md` for specific metrics or platform claims. Do not present advertising advice as a rule for organic ranking.
- If you need a story pattern, choose one from the contents of `references/patterns.md` or build your own around the material.
- Check the topic, source material, script, target viewer, platform, existing edit, and actual analytics. Respect usage rights and preserve strong segments and the project structure. Do not invent results, testimonials, numbers, interface features, or analytics data.
- Verify the central factual claim against the user's material or a reliable source before building the promise around it. An original animation illustrates a model but does not prove a fact on its own. Label it as a diagram, propose a test the viewer can verify, or narrow the claim. If verification is impossible in the current task, say so clearly once rather than scattering caveats throughout the text. If the creator's personal experience is the only source and details and proportions are missing, limit the promise to the visible result. Do not fill in the gaps for the creator.
- If the topic is missing and you cannot infer it from the material, ask one question about the content. If the topic is clear, make a reasonable assumption about platform and format, state it, and continue without a questionnaire. Do not stop just because there is no footage: create suitable graphics you are allowed to use or write a script. Ask for source material when the task truly depends on it.
- For fiction or comedy, use the scene itself, the action on screen, or a clear setup in place of factual proof. Do not invent unnecessary sources for a fictional story.
- See `references/audit.md` to review an existing video or the relevant genre in `references/examples.md` for a worked example.

## 2. Make a contract with the viewer

1. **Viewer.** Name a situation the viewer recognizes and what they expect to happen. Assume someone discovering the creator for the first time unless the brief says otherwise.
2. **Payoff.** Locate the exact shot, line, decision or demonstration worth staying for. What can the viewer do, understand or feel afterward? Narrow the promise to what the material can deliver. Mark proposed shots as such.
3. **Opening.** For a short in a scrolling feed, use “Short-form openings” in `references/hook-craft.md` before scripting. Compare distinct ways into the same payoff privately. Pick the one this viewer can recognize and the next beat can substantiate most directly. Keep a required opening and improve the transition around it.
4. **Continuation.** Write the opening and the next action together. What will the viewer want to see next? Give them part of that answer immediately. If the result opens the video, the payoff can be the missing method, condition or consequence.

Use one selected opening in a script or edit. For hook ideas, offer 3–5 distinct options unless the user specifies a count. Recommend one and say why it fits the material. For a new editing project, fill out `src/hook-plan.md` from `assets/hook-plan.md`. Keep text-only advice in the reply.

## 3. Build a progression, not a string of distractions

Read straight from the hook into the next beat. If the script starts over with a greeting, backstory or a second promise, move the first revealing action forward. With no fixed runtime, follow the material and include time for the final action to register (see “Pace a sequence” in `direction.md`). Write the actual last line, gesture or visible change. A camera operator should know what to capture for the payoff.

**Example TikTok sketch.** A mother snaps a lid onto a full container marked «Среда». From the doorway, «Мам, я во вторник уезжаю». She pauses, peels off the label and writes «В поезд». End on the suitcase already packed with containers. The first label makes the objection understandable, the relabeling answers it, and the wider shot lands the joke. For a sound demonstration see Example 6 in `examples.md`.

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

For a script without files, give markers only if requested. In a new project, `src/hook-plan.md` records the story and `src/timing.json` stores frame numbers. Use `src/cues.json` only for separate effects. Speech itself does not require it.

1. See `references/motion-guide.md` for graphics and `references/editing.md` for recorded footage. Compose a vertical shot in its own right. Preserve the settings of an existing edit.
2. Map observable events to global frame numbers per `autopilot.md` §2. Give each additional action its own name (`step`, `change`, `check`, `turn`). Keep the plan and scenes linked to marker names.
3. Check completeness, marker ranges and cue references with `python -I -X utf8 "$S/scripts/check_plan.py" . --strict`. Separately assess the meaning and whether it matches the footage.

4. See `references/sound-guide.md` for synchronized effects. In `src/cues.json`, anchor accents to contact points instead of every beat. Specify actual `speech` intervals for ducking. Keep the voice on its own track.
5. Use `voiceover.md` for requested narration. Keep the opening line clear, preserve pauses and avoid automatically reading every title aloud. Let the material guide the use of music and silence.
6. If using `SoundLayer`, rebuild it after changes to source files, cues, referenced markers, frame rate or duration (`references/sync.md`). Color or text changes alone do not require rebuilding the effects.

## 5. Check the video before exporting

First review a short preview of the opening and the hardest part of the proof, then watch the entire video at normal speed. When you can watch and listen, do not substitute reasoning about the script for actual playback.

| Check | If it fails |
|---|---|
| The first frame makes the situation recognizable without any channel context | Change the image or start with a later action. Let the first words or sound add the stakes |
| Any opening line is specific and natural to say | Cut the introduction and reduce the line to one idea |
| The next beat rewards the viewer's first expectation | Move the first clue, reaction or demonstration up and remove the second introduction |
| The main action reads on mute. For dialogue or a sound demo, the image and captions establish what to listen for | Reframe the action or clarify the setup with accurate captions |
| The proof supports the exact promise | Show a real test or narrow the wording |
| Each middle beat shows a new state | Remove repetition and decorative transitions |
| Changes in the picture and sound have a reason | Cut metronomic edits and unmotivated accents |
| The payoff comes before the CTA and fulfills the promise | Put the answer back in the video. Remove the second teaser and extra calls to action |
| The longest caption is readable and does not cover the action | Shorten the text or recompose the shot |
| Speech is clear over effects and music, with no dropouts or clicks | Lower or remove the effect and fix the edit point and pause |
| `check_plan.py --strict` passes, `sync.py --check` confirms the sync is current, and exported frames and tracks match the plan | Fix the markers or sound and rebuild. Do not doctor the report |

For an existing video, follow `references/audit.md`. Locate the first likely point of confusion or lost interest. Preserve strong evidence and scenes that work. With a description alone, propose a structure and flag what needs checking against the footage.

Before delivery, perform the applicable checks in `references/delivery.md`. Without playback, report only the measurements and frames you actually reviewed.

## 6. Iterate using real data

Before publishing, write down a hypothesis, not a view forecast: which segment might lose attention, which available metric you will check, and what **one** change you will make next. Do not invent data when the user controls publishing and analytics.

- Use the metric definitions and availability notes in `references/platforms.md`. Views, retention, completions, return visits, and reactions answer different questions. Do not reduce them all to one percentage.
- For an exported retention curve, follow `retention.md` to match observations to the published cut's markers, inspect the passage and choose one change with a measurable prediction.
- For early exits, first check for a mismatch between the first frame, opening line, and expectations set by the traffic source. For a mid-video dip, check for repetition, weak development, or late proof. These are hypotheses, not automatic diagnoses.
- Compare versions carefully: the topic, audience, traffic source, and publication time may also differ. Do not claim causation based on one video.
- Separate creative options from a test. To isolate the opening line, keep the first shot, delivery pace, proof, body and payoff fixed. If both shot and line change, compare only the openings as a whole. For example, if a retention curve is available, check whether more viewers reach the first demonstration when the line names the surprising source of the sound.

## 7. Deliver the result

Follow the format in `SKILL.md`. For video, follow `references/delivery.md`. Identify unverified facts and limitations. Never promise virality.
- `assets/hook-plan.md` — plan template for `src/hook-plan.md`.
- `scripts/check_plan.py` — validation of the plan, markers, and sound cues.

# Reviewing an existing video

Find the first point where viewers lose track of the subject, stop understanding why something happens, or lose their reason to keep watching. Recommend the smallest changes that address it. Do not redo everything for a new look or keep a weak structure just because it is already edited.

## What you need

- **File or project:** Inspect the actual frames, audio, and tracks. If `src/timing.json`, `src/hook-plan.md`, and `src/cues.json` are available, run `scripts/check_plan.py` and the technical picture and sound checks in `scissors`.
- **Link or written description:** Do not pretend to have reviewed the video frame by frame or invent timecodes. Propose a new structure based on the description. Separately list what to confirm against the actual file: the first frame, opening line, order of the evidence, and ending.
- **Script or text only:** Review the message and spoken lines. Flag any claims about the visuals for verification against the footage.
- **Retention table:** Use `retention.md` with the exact published version. Record a first impression before reading the graph when possible. Then inspect the interval and its lead-in. With the table alone, report the observed difference and what to inspect. Leave the cause open.

## If you have neither the file nor a retention curve

Do not present a description as measured data. Rank hypotheses based on the structure and state in one sentence that they are tentative.

1. If the user reports early drop-off or describes a greeting, logo, and preview, inspect the opening first. Low views alone cannot locate a retention problem.
2. If the description specifically identifies a dip in the middle or just before the ending, focus on that section and the order of the beats rather than reworking the opening.
3. If there are no data, offer at most two hypotheses and list what to check in the actual file and the platform’s reports. Do not invent exact times.

## Viewing protocol

Work in order. Record observations before drawing conclusions.

1. **Watch the whole video once at normal speed.** Do not pause or rewind. Note the first moment you felt bored, confused, or tempted to close the video. Record exactly what was on screen and what was being said at that moment.
2. **Inspect frame zero without context.** Pause at the start, mute the audio and hide captions if possible. What can a stranger recognize? What is happening or about to change? This isolates the contribution of the image.
3. **Watch without sound, with the actual captions.** Can you follow the action and its consequences? For dialogue or a sound demonstration, can you tell what is at stake and what to listen for? Check that captions and interface controls leave the decisive detail visible.
4. **Listen without watching.** Is the opening line specific, or is it a greeting and a preview? Listen for repetition, long pauses, unclear speech, or effects masking words. Does the delivery match the promise?
5. **Transcribe the video and map the story beats.** Label each beat by purpose: hook, proof, development, payoff, or ending. Flag beats that prove nothing, show nothing, introduce no complication, and resolve nothing. Consider cutting or merging them.
6. **Compare the promise and payoff.** Summarize the opening promise and the final answer in one sentence each. Are they about the same thing? Does the evidence support that exact promise? Does the payoff come before the call to action (CTA)?
7. **Run technical checks.** For a project, run `check_plan.py` and use `sync.py --check` to check that the sound is up to date. Inspect caption legibility, safe margins, exported frames, and speech intelligibility. Do not claim to have listened if you only took measurements.
8. **Choose one diagnosis and one change.** Identify the earliest likely obstacle and propose one edit. Preserve a strong opening when the problem comes later.

## Short-form openings

Review through the **first useful change**, even if the request mentions only the first line. Stop at the earliest weak link and show the user the exact replacement or cut.

| Moment | Question from someone new to the account | Smallest edit to consider |
|---|---|---|
| First impression | What am I looking at? | Start on the source frame where the detail becomes readable. Keep the line if it works. |
| First phrase or sound | Why would this matter to me? | If the line describes the obvious, replace it with a consequence, choice or constraint grounded in the clip. If the action carries the stakes, let it play. |
| Next beat | Did the clip start answering the question it raised? | Cut the second introduction. Go straight to a revealing step, reaction or clue. Preserve the punchline or final reveal. |
| After that first reward | What remains worth seeing? | If a result is already clear, go directly to the part viewers can use, such as how to reproduce it. End if the promise is complete. |

**Illustrative review in Russian**

«Крупный план расслоившегося крема и „Его ещё можно спасти?“ оставь. На словах „Сейчас покажу, как я спасала крем“ я уже знаю ответ, а в миске пока ничего не происходит. Вырежи эту фразу и сразу перейди к первому движению венчика. Там уже видно, как исчезают крупинки. Ровный завиток на торте оставь на финал».

Use such a cut only when the footage shows the change and the omitted setup contains no essential condition. With only a script, describe the shot as a proposal.

## Symptom → likely cause → smallest fix

| Symptom | Likely cause | Smallest fix |
|---|---|---|
| Viewers leave in the first few seconds | The subject or stakes are hard to recognize, or the opening conflicts with expectations set by the referral source | Fix the unclear image or phrase first. Replace both only if they depend on each other. |
| Viewers leave after the hook but before the proof | The opening makes a promise, but proof comes too late or another claim takes its place | Show the actual experiment, result, or screen earlier. Cut the buildup. |
| Retention dips in the middle | The point repeats, the story stalls, or a decorative cut changes nothing | Cut or merge beats. Add a specific step, obstacle, or comparison. |
| Viewers leave just before the payoff | The answer is withheld for suspense or the explanation runs too long | Move the payoff earlier. Trim the explanation to the essentials. |
| The retention graph spikes | Viewers may have chosen to replay the moment or had to replay it because it was unclear | Watch the segment and the beats around it. Do not automatically count a spike as a success. |
| Viewers finish but rarely react | The video is clear but offers no memorable takeaway, practical benefit, or reason to agree or disagree | Strengthen one takeaway or practical step. Do not add multiple CTAs. |
| Comments dispute a fact or its meaning | The wording is ambiguous, a condition of the experiment is missing, or a promise lacks evidence | Clarify the condition, show the source, or narrow the claim. |
| The setup is unclear on mute | The action is hidden or the captions lack context | Show the change. For a sound demonstration, make the source and what to listen for recognizable. |

These are hypotheses to test. A single graph cannot establish a diagnosis.

## Hook variants

**Creative alternatives.** Give one recommendation by default. When asked for options, give the requested count or 3–5. Follow “Short-form openings” in `hook-craft.md`. Vary the viewer's reason to stay, keeping the evidence and payoff fixed. For each, pair the shot with the exact line or sound, explain its appeal and name the cut back into the existing footage. Pick the best fit for the diagnosed weakness.

**Testing a change.** Isolate one variable, such as the first shot with identical audio and subsequent edit. If both shot and line change, only the whole opening can be compared. State what would weaken the hypothesis. For the cream example, compare retention at the first whisk stroke and through the final swirl, if reported. An early improvement that disappears by the swirl gives little support for better retention through the answer. Align by event when edits differ in length. Account for audience and traffic differences. See `platforms.md` for metric availability. Never infer causation from two posts or promise more views.

## Report format

Keep the review concise and specific:

1. **What already works** — specific moments, evidence, and scenes to keep.
2. **First likely obstacle** — the observed timecode or named beat. Separate what is visible or measured from the suspected reason.
3. **One edit** — specify what to cut, move or replace and where to resume.
4. **Revised story beats** — the markers and what changed.
5. **Next iteration hypothesis** — what to measure and the one change to make next.
6. **Caveats** — what you could not verify from the description or because source material was missing.

If the project files are available, run `scripts/check_plan.py --strict` after editing the plan and markers. Then run the picture and sound checks in `scissors` (`references/motion-guide.md`, `references/sound-guide.md`).

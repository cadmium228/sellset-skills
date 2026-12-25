# Reviewing an existing video

Find the first point where viewers lose track of the subject, stop understanding why something happens, or lose their reason to keep watching. Recommend the smallest changes that address it. Do not redo everything for a new look or keep a weak structure just because it is already edited.

## What you need

- **File or project:** Inspect the actual frames, audio, and tracks. If `src/timing.json`, `src/hook-plan.md`, and `src/cues.json` are available, run `scripts/check_plan.py` and the technical picture and sound checks in `scissors`.
- **Link or written description:** Do not pretend to have reviewed the video frame by frame or invent timecodes. Propose a new structure based on the description. Separately list what to confirm against the actual file: the first frame, opening line, order of the evidence, and ending.
- **Script or text only:** Review the message and spoken lines. Flag any claims about the visuals for verification against the footage.

## If you have neither the file nor a retention curve

Do not present a description as measured data. Rank hypotheses based on the structure and state in one sentence that they are tentative.

1. If the user reports early drop-off or low views, or the video opens with a greeting, logo, and preview, look first at the opening: the first frame and opening line.
2. If the description specifically identifies a dip in the middle or just before the ending, focus on that section and the order of the beats rather than reworking the opening.
3. If there are no data, offer at most two hypotheses and list what to check in the actual file and the platform’s reports. Do not invent exact times.

## Viewing protocol

Work in order. Record observations before drawing conclusions.

1. **Watch the whole video once at normal speed.** Do not pause or rewind. Note the first moment you felt bored, confused, or tempted to close the video. Record exactly what was on screen and what was being said at that moment.
2. **Inspect frame zero without context.** Pause at the very start, mute the audio, and hide captions. What is the subject or situation? What is happening or about to change? Why keep watching? If the frame only makes sense with the channel name or audio, it is not a visual hook.
3. **Watch without sound.** Can you see the main action and its consequences? If the meaning depends entirely on speech or text overlays, the visuals do not establish cause and effect.
4. **Listen without watching.** Is the opening line specific, or is it a greeting and a preview? Listen for repetition, long pauses, unclear speech, or effects masking words. Does the delivery match the promise?
5. **Transcribe the video and map the story beats.** Label each beat by purpose: hook, proof, development, payoff, or ending. Flag beats that prove nothing, show nothing, introduce no complication, and resolve nothing. Consider cutting or merging them.
6. **Compare the promise and payoff.** Summarize the opening promise and the final answer in one sentence each. Are they about the same thing? Does the evidence support that exact promise? Does the payoff come before the call to action (CTA)?
7. **Run technical checks.** For a project, run `check_plan.py` and use `sync.py --check` to check that the sound is up to date. Inspect caption legibility, safe margins, exported frames, and speech intelligibility. Do not claim to have listened if you only took measurements.
8. **Choose one diagnosis and one change.** Identify the first point where attention slips and the smallest change that fixes it. Save everything else for later iterations, not the current edit.

## Symptom → likely cause → smallest fix

| Symptom | Likely cause | Smallest fix |
|---|---|---|
| Viewers leave in the first few seconds | The first frame lacks a clear subject or stakes, or the first frame and opening line do not match the expectations set by the thumbnail or referral source | Replace the first frame and opening line as a pair. Start with an action or result from later in the video. |
| Viewers leave after the hook but before the proof | The opening makes a promise, but proof comes too late or another claim takes its place | Show the actual experience, result, or screen earlier. Cut the buildup. |
| Retention dips in the middle | The point repeats, the story stalls, or a decorative cut changes nothing | Cut or merge beats. Add a specific step, obstacle, or comparison. |
| Viewers leave just before the payoff | The answer is withheld for suspense or the explanation runs too long | Move the payoff earlier. Trim the explanation to the essentials. |
| The retention graph spikes | Viewers may have chosen to replay the moment or had to replay it because it was unclear | Watch the segment and the beats around it. Do not automatically count a spike as a success. |
| Viewers finish but rarely react | The video is clear but offers no memorable takeaway, practical benefit, or reason to agree or disagree | Strengthen one takeaway or practical step. Do not add multiple CTAs. |
| Comments dispute a fact or its meaning | The wording is ambiguous, a condition of the experiment is missing, or a promise lacks evidence | Clarify the condition, show the source, or narrow the claim. |
| The video makes no sense without sound | Only the speech or captions explain cause and effect | Rework the visual action to show the change, the result, and a comparison. |

These are hypotheses to test. A single graph cannot establish a diagnosis.

## Hook variants

When the user asks for alternatives, vary the first frame and opening line as a pair while keeping the payoff fixed. Offer 3–5 variants, using different mechanisms from `references/hook-craft.md` where possible:

1. Show the result on screen.
2. Show a mistake or its consequence.
3. Ask a question or make a comparison.
4. Lead with a specific number or condition.
5. Present a conflict or choice if the topic lends itself to a story.

For each variant, specify:

- **First frame:** What is visible at frame zero.
- **Opening line:** One sentence that sounds natural when spoken.
- **Mechanism:** Why this might hold the viewer’s attention.
- **Change:** Only the opening changes. The proof and payoff stay the same.
- **Hypothesis:** What you expect to happen and what observation would support or disprove it.

Do not label a variant “viral” or promise more views.

## Report format

Keep the review concise and specific:

1. **What already works** — specific moments, evidence, and scenes to keep.
2. **First point of attention loss** — the timecode or beat and the reason identified through the viewing protocol.
3. **Smallest fixes** — 1–3 actions, starting with the earliest point in the video.
4. **Revised story beats** — the markers and what changed.
5. **Next iteration hypothesis** — what to measure and the one change to make next.
6. **Caveats** — what you could not verify from the description or because source material was missing.

If the project files are available, run `scripts/check_plan.py --strict` after editing the plan and markers. Then run the picture and sound checks in `scissors` (`references/motion-guide.md`, `references/sound-guide.md`).

# Viewer retention plan

## Viewer contract

- Topic or working title: [specific subject of the video]
- Platform and viewing surface: [TikTok / YouTube Shorts / Reels / VK Clips / other]
- Format: [vertical 1080×1920 / existing project. Keep fps and frame numbers in src/timing.json only]
- Target viewer: [situation they recognize and what they expect to happen]
- What the viewer will be able to explain or do afterward: [one sentence]
- Desired viewer action: [follow / try a sample / buy / other, if applicable]
- Tone and voice: [conversational / dry / humorous, and what to avoid]
- Direction: [where the viewer looks first, what shifts attention and where to hold. If reusing a profile, name its version, retained decisions and local exceptions]
- Available material: [footage / screencast / animation / graphics / voiceover / idea only]
- Music and tempo: [file, BPM, selected excerpt, source, or “none”]
- Lyrics: [synced / plain / none / unnecessary]
- Sources and evidence: [user materials, firsthand experience, verifiable links]

## Promise and payoff

- Payoff: [exact answer or resolution, the last visible action or spoken line and its source]
- First frame: [what catches the eye and why this viewer cares]
- Opening line: [exact words that add to the picture, or “no speech” and the opening sound or silence]
- On-screen text at the start: [brief optional text beyond speech captions, or “none”]
- Central question: [what the viewer wants to see next, even if never spoken]
- Early proof: [next action, clue or reaction that starts answering it. Identify any proposed footage]
- Fact check: [supporting evidence. Label the creator’s own framework as such]
- Claims to avoid: [unverified outcome, exaggeration, someone else’s result]

## Story beats

Each beat should support, demonstrate, complicate, or fulfill the promise. A decorative cut alone does not count as a new beat. Once planning is complete, keep all numeric timing in `src/timing.json` and use only marker names here. The required markers are `hook`, `payoff`, and `end`. Add `proof` and `development` where relevant. Every marker in the table needs a unique name. If the development spans several beats, name the extra rows after observable events (`step`, `check`, `change`) and add those names to `src/timing.json`. Do not repeat `development`.

| Marker | Purpose | Line or action | Visible proof | Reason to keep watching | Role of sound |
|---|---|---|---|---|---|
| `hook` | Open inside the action | [line or action] | [result / problem] | [question or benefit] | [speech, contact sound if any] |
| `proof` | Reward the first expectation | [next action] | [comparison, source or clue] | [what remains to discover] | [sound that clarifies the action or silence] |
| `development` | Introduce a step or complication | [line] | [change of state] | [what will change next] | [cause and response] |
| `payoff` | Answer the central question | [line] | [result] | [promise fulfilled] | [main contact sound] |
| `end` | Conclude and add a CTA if needed | [short line] | [clean final shot] | [next step] | [silence or natural decay] |

Add or remove intermediate beats as the material warrants. If the reveal closes the story, keep both marker names at the same frame. Describe the finishing hold or sound tail under `end` without adding another shot, duplicate accent or CTA.

## Hook variants (only when requested)

For ideas, use `Variant | First frame | Line or sound | Next action | Why keep watching`. Give 3–5 distinct approaches to the same payoff unless a count is specified. Identify the recommended opening and why. For a controlled comparison, use the hypothesis below and vary one element. Omit this section for a single cut.

## Pre-edit checklist

- [ ] The first frame makes sense without an introduction or knowledge of the channel
- [ ] The next beat begins delivering on the hook without restarting the introduction
- [ ] Titles stand alone, with no decorative category line, spaced-out kicker or flanking ornaments
- [ ] The payoff delivers on the promise
- [ ] Each beat changes what the viewer knows or what is happening
- [ ] The strongest evidence appears early unless there is a reason to hold it back
- [ ] The lines sound natural within the allotted time
- [ ] The action reads on mute. For dialogue or sound demonstrations, the image and captions make the situation clear
- [ ] The CTA follows the benefit and avoids repeating the promise
- [ ] The plan contains no unsupported claims or unfilled placeholders

## Hypothesis for the next version

- Most likely drop-off point: [first frame / proof / middle / ending]
- What to measure after publishing: [available metric and expected direction, e.g. higher retention at the first demonstration if a curve is available]
- One change for the next iteration: [one variable and what stays fixed]
- Results and observations: after publishing, identify the cut, data source, audience and reporting window if known. Link measured changes to markers, distinguish possible explanations, and state what would weaken the hypothesis. Leave unavailable results open.

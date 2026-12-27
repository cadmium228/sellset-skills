# Viewer retention plan

## Viewer contract

- Topic or working title: [specific subject of the video]
- Platform and viewing surface: [TikTok / YouTube Shorts / Reels / VK Clips / other]
- Format: [vertical 1080×1920 / existing project. Keep fps and frame numbers in src/timing.json only]
- Target viewer: [specific viewer and their starting point]
- What the viewer will be able to explain or do afterward: [one sentence]
- Desired viewer action: [follow / try a sample / buy / other, if applicable]
- Tone and voice: [conversational / dry / humorous, and what to avoid]
- Available material: [footage / screencast / animation / graphics / voiceover / idea only]
- Music and tempo: [file, BPM, selected excerpt, source, or “none”]
- Lyrics: [synced / plain / none / unnecessary]
- Sources and evidence: [user materials, firsthand experience, verifiable links]

## Promise and payoff

- Opening line: [specific benefit, observation, or conflict. Skip the greeting]
- First frame: [recognizable object, result, or action already in progress]
- On-screen text at the start: [0–5 words or “none”]
- Early proof: [what the viewer sees or hears that supports the claim]
- Central question: [one question, if the video needs suspense]
- Payoff: [specific answer, result, or demonstration that delivers on the promise]
- Fact check: [supporting evidence. Label the creator’s own framework as such]
- Claims to avoid: [unverified outcome, exaggeration, someone else’s result]

## Story beats

Each beat should support, demonstrate, complicate, or fulfill the promise. A decorative cut alone does not count as a new beat. Once planning is complete, keep all numeric timing in `src/timing.json` and use only marker names here. The required markers are `hook`, `payoff`, and `end`. Add `proof` and `development` where relevant. Every marker in the table needs a unique name. If the development spans several beats, name the extra rows after observable events (`step`, `check`, `change`) and add those names to `src/timing.json`. Do not repeat `development`.

| Marker | Purpose | Line or action | Visible proof | Reason to keep watching | Role of sound |
|---|---|---|---|---|---|
| `hook` | State and show the point | [line] | [result / problem] | [question or benefit] | [speech, contact sound if any] |
| `proof` | Show the promise is credible | [line] | [before and after, experiment, source] | [how the result was achieved] | [no decorative hit] |
| `development` | Introduce a step or complication | [line] | [change of state] | [what will change next] | [cause and response] |
| `payoff` | Answer the central question | [line] | [result] | [promise fulfilled] | [main contact sound] |
| `end` | Conclude and add a CTA if needed | [short line] | [clean final shot] | [next step] | [silence or natural decay] |

Add or remove intermediate beats as the material warrants. Avoid stretching the video to fill the table.

## Hook variants (only when requested)

For variants or an A/B test, add a table headed `Variant | First frame | Opening line | What changes | Hypothesis to test`. Vary the first frame and opening line together and keep the payoff fixed. Otherwise, omit this section.

## Pre-edit checklist

- [ ] The first frame makes sense without an introduction or knowledge of the channel
- [ ] Titles stand alone, with no decorative category line, spaced-out kicker or flanking ornaments
- [ ] The payoff delivers on the promise
- [ ] Each beat changes what the viewer knows or what is happening
- [ ] The strongest evidence appears early unless there is a reason to hold it back
- [ ] The lines sound natural within the allotted time
- [ ] The main cause and effect are clear even on mute
- [ ] The CTA follows the benefit and avoids repeating the promise
- [ ] The plan contains no unsupported claims or unfilled placeholders

## Hypothesis for the next version

- Most likely drop-off point: [first frame / proof / middle / ending]
- What to measure after publishing: [available platform metric]
- One change for the next iteration: [just one]
- Results and observations: complete after publishing using real data. Never invent results.

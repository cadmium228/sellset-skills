# Fully Worked Examples

All examples below are instructional. The people, numbers, results, and names are fictional and illustrate structure only. Use confirmed data in a real video. Frame numbers show how markers relate to the timeline and do not prescribe a required length or rhythm. Marker names in the beat tables are unique: a repeated narrative stage gets its own event name (`check`, `turn`, `escalation`), and that name must appear in `timing.json`.

## Example 1. Screencast tutorial: remove duplicates from a spreadsheet

**Task:** a vertical video for beginner spreadsheet users. You have a screen recording and one test file containing a list with duplicate rows.

- **Viewer:** someone who keeps a small list in a spreadsheet and has already encountered duplicates.
- **Takeaway:** the viewer can find repeated rows and get a clean list while preserving the source file.
- **Promise:** I’ll show beginners how to get a clean list with no duplicates using a single file, then verify the result with a before-and-after comparison.
- **First frame:** a close-up of the same spreadsheet, with duplicate rows highlighted and the cursor on one of them. No logo, desktop, or empty window.
- **First line:** “Each row appears twice.”
- **Early proof:** the real screen and the same file before and after. The row count and absence of duplicates are visible.
- **Main question:** how do you remove duplicates without losing the rows you need?
- **Payoff:** show the clean list again and state the conditions under which the method is appropriate.
- **Do not promise:** “works in every spreadsheet” or “will never delete a row you need” without checking.

| Marker | What happens | Line or action | Visible proof | Why keep watching |
|---|---|---|---|---|
| `hook` | Highlight a pair of identical rows | “Each row appears twice.” | Both item IDs and names match | How to keep one copy |
| `proof` | Show the two sheet tabs | “Here’s the cleaned copy.” | Six rows on the copy | How to protect the original |
| `development` | Replay the steps from the original | “Duplicate the sheet. Select the whole table on the copy.” | A second tab appears and the selection covers both columns | Which fields determine a match |
| `check` | Open Remove Duplicates and apply it | “Select both columns so only identical rows disappear.” | Both columns checked, header excluded | Whether the result matches |
| `payoff` | Switch between tabs at the same zoom | “Twelve rows here. Six on the copy.” | The highlighted ID occurs twice on the original, once on the copy | Promise fulfilled |
| `end` | Hold on the matching rows | “Keep both if they’re separate orders.” | Values remain visible | When to keep repeats |

```json
{
  "width": 1080, "height": 1920, "fps": 30, "frames": 690,
  "markers": {"hook": 0, "proof": 45, "development": 150, "check": 330, "payoff": 520, "end": 600}
}
```

**CTA:** skip it unless the follow-up offers something useful in its own right. If there is a template, add one short step after the payoff.

**Hypothesis.** The duplicate IDs may be too small to spot. Try a closer opening crop with the same audio. Check how many viewers reach the clean list if the retention curve is available.

## Example 2. Visual experiment: light-source size and the shadow edge

**Task:** a vertical video about how the size of a light source affects the edge of a shadow. You can film the same object under two different light sources.

- **Viewer:** a novice creator who films objects at home.
- **Takeaway:** all else being equal, the larger the light source appears relative to the subject, the wider the transition from light to shadow.
- **Promise:** I’ll show new creators how the shadow edge changes on a single object and back it up with footage of a test in which only the size of the light source changes.
- **First frame:** a synchronized side-by-side comparison of both real takes, with matching framing and exposure.
- **First line:** “One object, two shadow edges. We’re changing only the size of the light source.”
- **Early proof:** the experiment itself, not a claim on a title card.
- **Main question:** how does the size of the light source affect the shadow under these conditions?
- **Payoff:** repeat the comparison and state the conditions of the experiment.
- **Do not promise:** a universal result for every lamp and distance without checking.

| Marker | What happens | Line | Visible proof | Why keep watching |
|---|---|---|---|---|
| `hook` | Two shadow edges side by side | “One object, two shadow edges...” | Actual footage of both shadows before the explanation | Why they differ |
| `proof` | Wide shot of the setup | “Here’s the whole setup: object, lamp, screen” | Actual setup on camera | What exactly changes |
| `development` | Replace only the source | “We’re changing the source size. Distance and power stay the same” | One changed element shown close up | How the edge will change |
| `payoff` | Comparison repeated | “The transition is narrower on the left and wider on the right” | Same frame and scale | Conclusion confirmed |
| `end` | Practical conclusion | “For a softer edge, try the larger source.” | Pull back from the soft shadow to the larger panel | How to apply it |

```json
{
  "width": 1080, "height": 1920, "fps": 30, "frames": 810,
  "markers": {"hook": 0, "proof": 30, "development": 120, "payoff": 600, "end": 720}
}
```

**CTA:** not needed if the next step provides no additional benefit.

**Hypothesis.** Aligning the two shadow edges across the split may make the difference easier to see. Keep the voice and cuts fixed. Compare retention into the setup shot if available.

## Example 3. Personal story: failure, choice, result

**Task:** a case-study video about how a creator rebuilt their portfolio after a series of rejections. All events and numbers here are instructional. In a real video, mention only what you can confirm.

- **Viewer:** a freelancer who sends applications and receives rejections.
- **Takeaway:** the viewer sees which single part of the portfolio the creator changed and what came of it.
- **Promise:** I’ll tell freelancers what I changed after ten rejections and show the result with real before-and-after screenshots.
- **First frame:** open rejection emails alongside the original opening screen of the portfolio. The creator points to a specific spot.
- **First line:** “Ten rejections in a row. I changed just one screen in my portfolio. Here’s what happened.”
- **Early proof:** real emails and before/after screenshots with personal data redacted.
- **Main question:** what changed, and did it actually work?
- **Payoff:** what changed in the applications, with an honest caveat that the cause may not have been the portfolio alone.
- **Do not promise:** “clients will come to you after this” or guaranteed numbers.

| Marker | What happens | Line or action | Visible proof | Why keep watching |
|---|---|---|---|---|
| `hook` | Rejections and old screen side by side | “Ten rejections in a row. I changed one screen...” | Emails and old version | What exactly changed |
| `proof` | Close-up of the original opening screen | “This is what the client saw in the first few seconds” | Actual screenshot of the old version | What is wrong here |
| `development` | The creator explains the decision | “I removed the bio and put the result there instead” | Screen edited in real time | Did it get better |
| `turn` | New screen and applications sent | Short line without retelling the process | New screen and subsequent emails | How it ended |
| `payoff` | Result and limitation | “Applications went up, but the wording of the email might have helped too” | The actual trend, with no false guarantees | An honest answer |
| `end` | One piece of advice for the viewer | “Show the result on the first screen” | Final screen | What to do yourself |

```json
{
  "width": 1080, "height": 1920, "fps": 30, "frames": 900,
  "markers": {"hook": 0, "proof": 90, "development": 240, "turn": 510, "payoff": 720, "end": 840}
}
```

**CTA:** one step after the payoff: “Look at your opening screen. Tell me what a client sees in the first two seconds” — if the creator is ready to answer comments.

**Hypothesis.** The setup may take too long. Trim it to one sentence and see whether more viewers reach the new screen, if the data allows.

## Example 4. Humor: a sketch without proof

**Task:** a short sketch about a friend who asks, “Can you help me move? It’ll only take five minutes.” Everything is fictional. No sources or facts are needed.

- **Viewer:** someone who recognizes the situation from their own life.
- **Takeaway:** the viewer recognizes a familiar type of friend and laughs at the twist.
- **Promise:** show a recognizable request, its escalation, and an unexpected resolution.
- **First frame:** the friend is already standing in the doorway with a box and a wide smile. A truck is visible in the background.
- **First line:** “He said it would take five minutes.”
- **Setup:** an ordinary request and the age-old myth that it’ll “only take five minutes.”
- **Main question:** how long will this take, and when will the creator realize they’ve been had?
- **Payoff:** the friend only wants the creator to hold the building door open. Pull back to reveal a whole queue of movers waiting outside.
- **Claims to avoid:** none. This is fiction, not a tutorial or a factual claim.

| Marker | What happens | Line or action | Visible proof | Why keep watching |
|---|---|---|---|---|
| `hook` | Friend with a box in the doorway | “He said it would take five minutes” | Friend's smile and the truck | What happens next |
| `development` | The friend sets down the box | “Just give me a hand.” | A stack of boxes blocks the view outside | How much work is there? |
| `escalation` | Piano wheels squeak into frame | The creator rolls up both sleeves and reaches for the piano | A glance down at the wheels, then back at the friend | How will two people lift it? |
| `payoff` | The friend guides that hand to the door handle | “Just hold this.” Pull back as the piano rolls past | A queue of movers stretches down the block | Why five minutes was optimistic |
| `end` | Hold the wide shot | The creator checks a watch with the free hand | The queue keeps moving through the door | The scale of the favor lands |

```json
{
  "width": 1080, "height": 1920, "fps": 30, "frames": 540,
  "markers": {"hook": 0, "development": 60, "escalation": 210, "payoff": 390, "end": 480}
}
```

**CTA:** not needed. Several calls to action in a row break the ending of a sketch.

**Hypothesis:** if viewers leave before `escalation` (the piano reveal), the first joke may be too predictable. The next version makes the first escalation less predictable without changing the punchline.

## Example 5. Redesigning a weak video

**Original (instructional):** an 18-second video about removing glare from glasses. A four-second greeting and two-second logo lead to a talking head. At 12 seconds a split screen finally shows the lamp rising from the side and the reflection sliding off the lenses from the front.

**What works:** the demonstration itself at the end and the honest result on screen. Keep those.

**First likely obstacle.** The greeting, logo and announcement take up a third of the clip before viewers see what is at stake. The edit suggests a risk of early exits. Actual drop-off is unknown.

**Minimum edits:**

1. Cut the greeting and logo without reshooting the rest.
2. Start with the result frame from the demonstration (the 12-second point of the original) or the first frame of the demonstration itself.
3. Use a new voiceover if authorized. “Same glasses. Watch the reflection.”
4. Replay the full split screen. “I raised the lamp until the reflection cleared the lenses.”
5. Stay on both angles. “That’s the height that worked from this seat.” Let the viewer inspect the lamp and eyes together.

**New beat sequence.** `hook` and `proof` share the close-up of clear lenses. At `development` show the full move from glare to clear lenses. At `payoff` identify the final position. At `end` hold the split screen. Use the original response if recording replacement audio is outside the brief.

```json
{
  "width": 1080, "height": 1920, "fps": 30, "frames": 360,
  "markers": {"hook": 0, "proof": 0, "development": 75, "payoff": 225, "end": 315}
}
```

In this example, `proof` and `hook` can share one frame because the opening frame already shows the result. If the project requires separate events, move `proof` to the first frame of the demonstration rather than stretching the video.

**Hypothesis.** Opening on the result may help viewers recognize the benefit. Several things changed in this recut, including the runtime. To isolate the opening image in the next comparison, vary only that shot and keep the audio, demonstration and duration fixed.

## Example 6. TikTok openings for a sound demonstration

Suppose the creator recorded a bag of starch in their kitchen and has a close shot of boots in snow, a video of the recording and the edited scene. The viewer makes short films at home. The payoff is a repeatable way to recreate a footstep and a chance to judge the finished sound.

| Approach | First image and sound | Next action | Reason to stay |
|---|---|---|---|
| Surprise | A boot sinks into snow. One dry crunch, then «Этот снег я записал на кухне». | On the next crunch, cut to fingers compressing the bag beside a mic. | How can a kitchen sound pass for a winter walk? |
| Prediction | A hand holds a bag of starch next to a mic. A boot hangs mid-step on the monitor. «Когда сжимать пакет?» | Play a silent step. Squeeze the bag in time with the replay. | The viewer can guess the exact moment and check it by ear. |
| No speech | In a vertical split, the boot lands just as fingers squeeze the bag. One shared crunch. | The boot lifts, the grip loosens. On the second step pull back just enough to reveal the starch label and mic. | The synchronized movement makes the trick visible even on mute. |

**Pick for a general feed.** Use the first version if the crunch is clear. The kitchen line changes what the viewer thinks they just heard. Let the speech caption carry that surprise on mute. If words would mask the sound or the brief rules out speech, choose the third version.

**Carry the first version through the cut.** At `proof`, let the viewer hear the bag alone. Once the source is obvious, the remaining question is timing. At `development`, show the hand matching the heel landing on the monitor. At `payoff`, replay two steps full screen with only the finished Foley. At `end`, let the last crunch decay. If the clip only shows the boots, propose recording the missing kitchen shot or drop the kitchen claim.

**One change to test.** Compare «Этот снег я записал на кухне» with «Вот как я озвучил эти шаги» over the same opening. Keep delivery length, caption styling, crunch and reveal fixed. If the kitchen detail sparks curiosity, more viewers may reach the bag reveal. Check retention there and at the finished replay if available. A gain confined to the reveal suggests looking at the transition to the timing lesson.

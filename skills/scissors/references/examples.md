# Fully Worked Examples

All examples below are instructional. The people, numbers, results, and names are fictional and illustrate structure only; use confirmed data in a real video. Frame numbers show how markers relate to the timeline and do not prescribe a required length or rhythm. Marker names in the beat tables are unique: a repeated narrative stage gets its own event name (`check`, `turn`, `escalation`), and that name must appear in `timing.json`.

## Example 1. Screencast tutorial: remove duplicates from a spreadsheet

**Task:** a vertical video for beginner spreadsheet users. You have a screen recording and one test file containing a list with duplicate rows.

- **Viewer:** someone who keeps a small list in a spreadsheet and has already encountered duplicates.
- **Takeaway:** the viewer can find repeated rows and get a clean list while preserving the source file.
- **Promise:** I’ll show beginners how to get a clean list with no duplicates using a single file, then verify the result with a before-and-after comparison.
- **First frame:** a close-up of the same spreadsheet, with duplicate rows highlighted and the cursor on one of them. No logo, desktop, or empty window.
- **First line:** “Here’s a list where every other row is a duplicate. I’ll remove them in one pass and leave the original beside it.”
- **Early proof:** the real screen and the same file before and after; the row count and absence of duplicates are visible.
- **Main question:** how do you remove duplicates without losing the rows you need?
- **Payoff:** show the clean list again and state the conditions under which the method is appropriate.
- **Do not promise:** “works in every spreadsheet” or “will never delete a row you need” without checking.

| Marker | What happens | Line or action | Visible proof | Why keep watching |
|---|---|---|---|---|
| `hook` | Table with highlighted duplicates | “Here’s a list where every other row is a duplicate...” | Original file and problem rows | How to remove them in one pass |
| `proof` | Result shown in the same file or a prepared comparison | “The result is the same list without duplicates” | Row count and clean list | What action produced this |
| `development` | First step: select the required range or column | Short instruction without jargon | Cursor and selection in the interface | What will happen after the command |
| `check` | Apply the action and explain the warning | “It’s important to keep the original here” | Dialog and mode selection | Whether the result will match |
| `payoff` | Compare against the original file again | “Let’s compare: no duplicates, and the original is still here” | Two files side by side, clean list | Promise fulfilled |
| `end` | Condition and a short next step | “If the rows mean different things, don’t delete them” | Final clean list | When this method is not appropriate |

```json
{
  "width": 1080, "height": 1920, "fps": 30, "frames": 690,
  "markers": {"hook": 0, "proof": 45, "development": 150, "check": 330, "payoff": 520, "end": 600}
}
```

**CTA:** skip it unless the follow-up offers something useful in its own right. If there is a template, add one short step after the payoff.

**Hypothesis:** if viewers leave before `proof`, the first frame does not clearly show the difference between the original, messy list and the clean one. The next version changes only the composition of the first frame: use a before-and-after split screen or zoom in on the duplicates.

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
| `development` | Replace only the source | “We’re changing the source size; distance and power stay the same” | One changed element shown close up | How the edge will change |
| `payoff` | Comparison repeated | “The transition is narrower on the left and wider on the right” | Same frame and scale | Conclusion confirmed |
| `end` | Practical conclusion | “This is what changing the source size does” | Final diagram or final take | How to apply it |

```json
{
  "width": 1080, "height": 1920, "fps": 30, "frames": 810,
  "markers": {"hook": 0, "proof": 30, "development": 120, "payoff": 600, "end": 720}
}
```

**CTA:** not needed if the next step provides no additional benefit.

**Hypothesis:** if viewers leave before `proof`, the first frame does not clearly show the difference; in the next version, change only the composition of the comparison.

## Example 3. Personal story: failure, choice, result

**Task:** a case-study video about how a creator rebuilt their portfolio after a series of rejections. All events and numbers here are instructional; in a real video, mention only what you can confirm.

- **Viewer:** a freelancer who sends applications and receives rejections.
- **Takeaway:** the viewer sees which single part of the portfolio the creator changed and what came of it.
- **Promise:** I’ll tell freelancers what I changed after ten rejections and show the result with real before-and-after screenshots.
- **First frame:** open rejection emails alongside the original opening screen of the portfolio; the creator points to a specific spot.
- **First line:** “Ten rejections in a row. I didn’t change the whole portfolio; I changed one screen. Here’s what happened.”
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

**Hypothesis:** if viewers leave in the middle, the setup takes too long. The next version reduces the context to one sentence and shows the new screen earlier.

## Example 4. Humor: a sketch without proof

**Task:** a short sketch about a friend who asks, “Can you help me move? It’ll only take five minutes.” Everything is fictional; no sources or facts are needed.

- **Viewer:** someone who recognizes the situation from their own life.
- **Takeaway:** the viewer recognizes a familiar type of friend and laughs at the twist.
- **Promise:** show a recognizable request, its escalation, and an unexpected resolution.
- **First frame:** the friend is already standing in the doorway with a box and a wide smile; a truck is visible in the background.
- **First line:** “He said it would take five minutes.”
- **Setup:** an ordinary request and the age-old myth that it’ll “only take five minutes.”
- **Main question:** how long will this take, and when will the creator realize they’ve been had?
- **Payoff:** a punchline delivered through a scene, not an explanation.
- **Claims to avoid:** none. This is fiction, not a tutorial or a factual claim.

| Marker | What happens | Line or action | Visible proof | Why keep watching |
|---|---|---|---|---|
| `hook` | Friend with a box in the doorway | “He said it would take five minutes” | Friend's smile and the truck | What happens next |
| `development` | First escalation: more boxes | “Five minutes” repeated with a new detail | Truck and growing pile of boxes | When will it end |
| `escalation` | Second escalation: a piano appears | Creator's wordless reaction or a short line | An object that should not fit | How will they get out of this |
| `payoff` | Punchline | Short line or action | Unexpected resolution of the scene | Joke complete |
| `end` | Brief closing beat | No moral and no explanation | Return to the first frame if the loop feels natural | Laugh or replay |

```json
{
  "width": 1080, "height": 1920, "fps": 30, "frames": 540,
  "markers": {"hook": 0, "development": 60, "escalation": 210, "payoff": 390, "end": 480}
}
```

**CTA:** not needed; several calls to action in a row break the ending of a sketch.

**Hypothesis:** if viewers leave before the second beat of the `development` phase (the piano reveal), the first joke is too obvious too soon. The next version makes the first escalation less predictable without changing the punchline.

## Example 5. Redesigning a weak video

**Original (instructional):** 18 seconds. The first 4 seconds are “Hi everyone, today I’ll explain...”, followed by a 2-second logo shot and a slow talking-head segment; only at the 12-second mark does a useful demonstration with a real result appear.

**What works:** the demonstration itself at the end and the honest result on screen. Keep those.

**Where the viewer is lost:** the opening frame shows neither the subject nor what’s at stake; the greeting, logo, and announcement all come before the first useful information. Viewers start dropping off in the opening seconds, not because of the editing in the middle.

**Minimum edits:**

1. Cut the greeting and logo without reshooting the rest.
2. Start with the result frame from the demonstration (the 12-second point of the original) or the first frame of the demonstration itself.
3. Replace the first line with something specific: “Here’s [result] under [condition]. All you need is [step]” — with no greeting or announcement.
4. Put proof before explanation: result → short demonstration → explanation of the step → result shown again.
5. Reduce the ending to one conclusion; remove the long CTA if the next step provides no benefit.

**New beat sequence:** `hook` (0) — result close-up; `proof` — the same demonstration without an intro; `development` — the one step that changes the result; `payoff` — result shown again and condition stated; `end` — short conclusion.

```json
{
  "width": 1080, "height": 1920, "fps": 30, "frames": 480,
  "markers": {"hook": 0, "proof": 0, "development": 90, "payoff": 330, "end": 420}
}
```

In this example, `proof` and `hook` can share one frame because the opening frame already shows the result. If the project requires separate events, move `proof` to the first frame of the demonstration rather than stretching the video.

**Hypothesis:** if the available metrics show a drop in early exits, the problem was a mismatch between the first frame and the promise, not the length or editing style. The next iteration changes only the first “frame + line” pair and leaves the payoff and demonstration untouched.

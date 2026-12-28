# Direct the performance

Preserve the requested language, accent, delivery and wording. Read the scene once for intent before assigning line-level direction. For long material, keep a small local beat sheet keyed by line ID when it helps consistency. Keep editor notes out of spoken text.

Before casting an open role, identify the hardest moment for this voice. It might be a quiet change of mind, a rapid exchange or a long technical name. If several readings fit, compare them on that moment using the text and available recordings. Favor the reading that makes the listener's next inference or action clear within the available time. No new audition takes are needed.

For example, «Теперь можно» after a safety check gives someone permission to act. Let the check finish and land on «теперь». After a failed attempt finally succeeds, the same words can release tension on «можно». Carry over the speaker's identity across scenes while letting the situation change the delivery.

## Build the performance

1. Identify the listener, the speaker's objective and what changed since the previous line. For dialogue, direct the response to the partner's last action. Compare recurring roles with their approved profile and favorite takes.
2. Mark the one idea that should land, a natural breath point and any emotional turn. Keep a whole thought together. Split at a natural break only for distinct delivery, timing or revision needs.
3. Check the spoken rhythm. If editing is allowed, simplify awkward constructions while keeping names, numbers, negations and meaning. When wording is fixed, use direction and local gaps. For a precise pause, separate the takes and place the next start on the timeline.
4. Choose one or two useful performance cues. Write a specific `instructions` for beats that need more than the default profile. A line-specific instruction replaces all defaults. For a rising threat, the direction might progress from «Сдерживай тревогу, чтобы не напугать напарника» to «Ты услышал щелчок. Резко предупреди его об опасности» and then «Убедись, что он понял. Теперь говори тише».

## Profiles

Use `-Profile` with [preparation and duration estimation](script-preparation.md) when it fits the scene. A format label alone is a poor reason to choose a delivery. During preparation, a Russian profile can append a cue to the role's saved direction. Use `neutral` to keep the role's direction alone, or supply complete line-specific `instructions` to replace both. Estimated words per minute include ordinary phrasing. They do not set the TTS speed.

| Profile | WPM | Direction and review |
|---|---:|---|
| `neutral` | 135 | No automatic instruction. Let the wording carry the intent. |
| `ad` | 150 | Recommend a benefit to one listener. Keep the price and conditions distinct. |
| `shorts` | 165 | Start with one thought in one breath, then give the first visual result room. Avoid rushing numbers. |
| `documentary` | 130 | Controlled curiosity. Slow slightly before the conclusion. |
| `audiobook` | 125 | Preserve narrative continuity. Pause at changes of scene or point of view. |
| `game` | 145 | React to a partner, danger or a change in surroundings. Keep short warnings distinct. |
| `tutorial` | 130 | One action per thought. Separate the button name from its effect. |

## Apply and review

The CLI wraps `--instructions` in square brackets and prepends it to speech. Pass plain directions without brackets. Use one overall direction for continuous conversation, or separate lines for per-speaker control. Do not include labels, camera notes or timecodes in speech. Check model support before relying on special controls.

Start near speed 1 unless the brief or character calls for a different pace. The supported range is 0.5–2. Punctuation cannot guarantee exact pauses. Measure the actual recording. When listening is possible, check the opening, names, numbers, emotional turn and last syllable. Flag any instructions read aloud. Preserve takes and follow the retry policy before requesting new audio.

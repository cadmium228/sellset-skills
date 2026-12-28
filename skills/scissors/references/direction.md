# Directing the edit

Use for an original video, a substantial recut or a requested concept. Keep an approved look or opening. For a single correction, work only on the affected range.

## Decide what the audience should notice

Start with the viewer's reason to watch. Find the decisive gesture, line, sound or contrast in the source and choose the take that conveys it most clearly. With a brief alone, propose a moment that can be produced. What should the viewer understand or feel, and what do they need just beforehand?

When the direction is open, compare different ways to reach that moment in notes. Vary what the viewer discovers first and when the meaning becomes clear. A held shot can let viewers spot a change themselves. Hearing a reaction first can make them look for its cause. Choose the order and pace that best serve the intended effect while preserving context and giving the decisive detail time to register. If swapping in an unrelated subject leaves the whole sequence intact, rebuild it around a specific cue from this material. Preserve approved series conventions.

Put one concrete choice in the direction line of an existing plan, or keep it in the working notes. Example: “Stay with the mechanic’s face while she listens. Move to the loose latch just before her finger stops the rattle. Leave the room tone audible.” A detail shot needs an identifiable location. A reaction must belong to the actual event.

## Pick a starting profile

Use the profiles below as optional techniques after choosing the sequence. A camera move needs footage, framing headroom or an original scene that can support it. No automatic color grade, music or font change on existing projects.

| Profile | Picture and movement | Rhythm and sound |
|---|---|---|
| Documentary | Establish the place and speaker. Cut to a relevant detail while keeping the speaker identifiable. Match skin tone and exposure. | Follow the thought. Leave room tone and hesitation that changes meaning. |
| Cinematic | Use foreground and depth to lead the eye. Move only when a reveal changes the audience's understanding. Let the camera settle before fine detail matters. | Build anticipation, allow the action to land and hold its consequence. Let a source sound bridge the change of angle. |
| Technical | Keep the control, pointer and result in one coordinate system. Use consistent scales for comparisons. Enlarge the decisive value, then restore context. | Separate action, response and reading time. Use real feedback sounds when available. |
| Minimal | Hold a stable composition. Give a single change the strongest contrast. Keep labels close to their objects. | Cut when the comparison is understood. Leave silence around small changes. |
| Fast promo | Start with the benefit in use. Alternate a wide action with the specific feature that makes it possible. Keep the product recognizable through cuts. | Compress repeated setup, vary the spacing of cuts and hold the result long enough to inspect. Reserve the strongest sound for the decisive action. |

For a supplied reference use `reference-analysis.md`. For palettes and motion see `style.md` and `motion-design.md`.

## Reuse a project style

For another episode or revision, look first in the project's theme, previous plan and named profiles in `src/styles/`. Use an explicitly selected profile or the one tied to the approved series and format. File dates alone cannot establish approval. Resolve conflicts in this order: current brief, applicable user decisions, approved project look, then creative defaults. A one-off request applies to that cut.

Keep a reusable look in the project's existing format. When saving a new one, use an unused project path such as `src/styles/workshop.json`. This example illustrates a series whose editor has received specific feedback.

```json
{
  "name": "Workshop",
  "base": "documentary",
  "scope": "Workshop series, portrait repair demos",
  "basedOn": "workshop-03-v2",
  "decisions": [
    {"status": "approved", "field": "camera", "source": "Episode 3, user review of v2"},
    {"status": "avoid", "value": "simulated shake", "source": "Series brief"},
    {"status": "trial", "field": "palette.accent", "value": "#F6A97A", "source": "Editor suggestion for episode 4"}
  ],
  "palette": {"background": "#171B1D", "text": "#FBFAF6", "accent": "#F4BD68"},
  "type": {"family": "Manrope", "weight": 700},
  "camera": "Stable wide shot, cut to hands at contact",
  "pace": "Keep the action in real time and hold its result",
  "sound": "Dialogue and workshop ambience, no music",
  "captions": "Two steady lines clear of the workbench",
  "avoid": ["simulated shake", "decorative headings"]
}
```

- Record only real decisions. Use a short reference to the relevant brief, review or approved cut. Keep explicit prohibitions distinct from aesthetic preferences. An experiment expires with its stated scope until approved. A profile without `decisions` still supplies defaults. Preserve existing fields and avoid inferring approval from silence or analytics.
- For the next episode, apply the chosen values in the theme or editor. In the plan's direction line, name the profile, what carries over and any exception. For example, keep the cut to hands at contact but lift the captions above this episode's workbench. Check font availability, contrast, caption placement and pace in a representative shot.
- If a series decision changes, preserve the old profile with its cut and use a versioned successor. Keep experiments out of the shared theme. When an existing theme rejects extra keys, store decisions alongside the profile in the plan. Share the profile with its licensed dependency names on request. Leave global settings unchanged.

## Pace a sequence

Honor an agreed duration. For an open brief, estimate from the complete action, dialogue and necessary reading or reaction time. Count overlapping speech and action once. Set the final length from the rough cut through the last meaningful frame or sound tail. A demonstration that resolves in 10 seconds and needs a two-second reading hold takes 12 seconds, or 720 frames at 60 fps. A duration from a template is only an example.

- **Recognition.** Find the first readable frame of the detail, then estimate how long it takes to find and interpret it. Motion blur and a moving pointer consume part of the shot. Start the reading hold once the important information is stable.
- **Cause and response.** In a tutorial, retain the initial state, the actual input and the resulting state. If the eye must jump between distant parts of the screen, use a cut-in or a guided move and leave a beat for reorientation. A label, camera move and new line of speech all compete for attention.
- **Emotion.** When an answer changes a character's expression, let the reaction finish. For comedy, compare cutting on the punchline with holding the reaction. If the last line or reveal closes the scene, use the same frame for `payoff` and `end`. Keep the tail needed to hear the last syllable and see the result. Do not create a zero-length scene from their difference.
- **Compression.** Shorten repeated setup first. For long procedures, clearly mark time jumps or speed changes. Preserve any condition that affects the result. Fit speech by removing redundancy before changing delivery speed.

## Draft pass

Review a plain cut before costly finishing. For a short, play through once at 1× including the opening transition. For longer work, cover each changed sequence in context and disclose sampling. Inspect the mute version where the picture carries the promise. Listen separately where dialogue, rhythm or an audible difference is central.

Identify up to three consequential weak moments grounded in the material. For each, note the source or draft time, what the viewer misses, the smallest edit and what must survive. Example: “The number changes while the chart is moving. Finish the move earlier and hold the same value until the sentence ends.” Prioritize incorrect meaning, loss of intelligibility, then pacing. Skip invented problems and speculative retention figures. A still frame can establish an occlusion but cannot establish an audible click.

For an edit, apply the improvements within scope and revisit the joins before locking the cut. For critique alone, give the highest-impact change first and leave files untouched. Follow `delivery.md` for the exported version.

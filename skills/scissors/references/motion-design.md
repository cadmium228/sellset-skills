# Motion design with color, type, rhythm, and sound

Choose techniques to suit the task. If viewers notice the effect before they notice what changed, try removing the effect.

## Color and attention

Use one base color, one dominant color, a supporting accent, and neutrals. Start with a 60/30/10 split across the base, secondary surfaces, and accent. Give only one object the brightest color at any moment. Adapt these palettes to the brand.

| Mood | Base | Dominant | Supporting color / text |
|---|---|---|---|
| Dark tech | `#0A0A0F` | `#7C3AED` | `#22D3EE`, `#F4F4F5` |
| Editorial | `#FAF7F2` | `#D97757` | `#1F1E1B` |
| Warm and dark | `#1A120B` | `#E8A33D` | `#F4E9DA` |
| Light | `#F7F5F2` | Brand accent | `#1A1A1A` |

For a single glowing object, try ``boxShadow: `0 0 60px ${hero}66, 0 0 120px ${hero}33` ``. Remove the glow if it impairs legibility. Never rely on color alone to convey meaning.

## Typography

- Keep a single title level. Leave the space above it empty or let the picture fill it. Never add a decorative category line, series name, all-caps kicker or flanking rules and dots. Do not move the same decoration below the title or into a corner. Keep labels attached to objects they identify.

- Use Manrope with Cyrillic support from `assets/example/public/fonts/` or a verified project font. For headlines, start with a weight of 600–800, `letterSpacing: '-0.03em'`, and `lineHeight: 1.05`. Try 80–140 px at 1080 px wide or 100–160 px for 1920 px landscape video. Check actual dimensions, wrapping, and margins as well as font size.
- Use weights of 400–500 for body text and captions, or heavier weights if the background calls for them. Emphasize a keyword with color, an underline, or a moving background **after** the word appears. Use tabular figures for counters (`motion-patterns.md` §9). Never animate unverified values as facts.

## Rhythm and composition

- Alternate movement, a hold for reading, and the next step. Introduce an element when the idea changes. An entrance usually needs only two or three animated properties and a stagger. Use a shorter motion or a clean cut for the exit. Clamp interpolation outside the active interval. Linear interpolation works for constant speed.
- See `autopilot.md` §3 for a sample 30-second promo structure. For a five-second intro, try a logo at 0–0.8 s → name at 0.6–1.8 s → detail at 2–3.5 s → hold → exit in the final half second. These timings illustrate pacing. Adjust them to the footage.
- A static screenshot can be more effective than a pan. Try Ken Burns moves, parallax, trails, grids, grain, and vignettes individually when they serve a purpose. Compare each with a clean version at phone size. Check margins against the target platform’s interface. No single percentage guarantees a safe area.
- When generating a series of illustrations, keep the lighting, palette, angle, and format consistent and vary the subject. A sample prompt is `[subject], product photography, dark background, [color] rim light, portrait 9:16`. Never substitute generated images for documentary footage.

## Sound and preview

Prioritize clear speech and action over layer count. Try a quiet click on contact, a swell before a state change, a subtle counter tick, or silence. Avoid adding an effect to every entrance. Compensate for the attack of each file individually. Avoid shifting the entire track by a fixed frame count. See `sync.md` for synchronization and `beat-sync.md` for musical accents.

In a busy section, check the main subject’s legibility, the hold, and anchor tracking at 1×. Inspect any jumps at 0.25× and frame by frame. For complex blur or transparency, try `--image-format=png`. See `delivery.md` for export and rechecking after edits.
